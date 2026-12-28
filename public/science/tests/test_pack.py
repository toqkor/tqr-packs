"""Comprehensive tests for the public science harness-pack/v1 domain pack."""

from __future__ import annotations

import asyncio
import dataclasses
import json
import math
import sys
import tomllib
from pathlib import Path
from typing import Any

import pytest

PACK_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PACK_ROOT / "src"
CORE_SRC_DIR = PACK_ROOT.parents[2] / "tqr-core" / "src"
SCHEMA_PATH = PACK_ROOT.parents[2] / "tqr-genesis" / "schemas" / "pack_manifest.schema.json"

for _p in (SRC_DIR, CORE_SRC_DIR):
    if _p.is_dir() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from tqr_domain_science import (  # noqa: E402
    SciencePackPlugin,
    check_falsifiability,
    check_scientific_edition,
    compute_evalue,
    evaluate_tost_and_abstention,
    query_science_vault,
)


def test_pack_manifest_and_schema() -> None:
    from tqr.sdk.pack_manifest import load_pack_manifest

    manifest_path = PACK_ROOT / "pack.toml"
    info = load_pack_manifest(manifest_path)
    assert info.name == "science"
    assert info.version == "2.3.0"
    assert info.protocol == "harness-pack/v1.1"
    assert info.tier == "public"
    assert info.private_quarantined is False
    assert info.allow_public_release is True
    assert info.max_hook_chars <= 8000

    if SCHEMA_PATH.is_file():
        import jsonschema

        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        raw = tomllib.loads(manifest_path.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator(schema).validate(raw)


def test_falsifiability_evalue_editions_and_tost() -> None:
    good = check_falsifiability(
        hypothesis="Treatment reduces median recovery time by at least two days.",
        falsifier="Refuted if difference stays below 2 days or p >= 0.05.",
        observable="recovery days",
        threshold="p < 0.05",
    )
    assert good["passed"] is True
    assert good["epistemic_status"] == "VERIFIED"

    bad = check_falsifiability(hypothesis="This doctrine is always true and cannot be disproved.")
    assert bad["passed"] is False
    assert bad["epistemic_status"] == "QUARANTINED"

    rr = 2.5
    ev = compute_evalue(rr=rr, ci_low=1.5)
    expected = rr + math.sqrt(rr * (rr - 1.0))
    assert ev["e_value"] == pytest.approx(expected, rel=1e-4)
    assert ev["e_value_ci"] == pytest.approx(1.5 + math.sqrt(1.5 * 0.5), rel=1e-4)

    prot = compute_evalue(rr=0.5, ci_low=0.8)
    assert prot["protective_inverted"] is True
    assert prot["e_value"] == pytest.approx(2.0 + math.sqrt(2.0), rel=1e-4)

    active = check_scientific_edition("Study uses ICD-11, DSM-5-TR, PRISMA 2020, and CONSORT 2025.")
    assert active["passed"] is True
    assert active["status"] == "ACTIVE"

    superseded = check_scientific_edition("Old report uses ICD-10, DSM-IV, and PRISMA 2009.")
    assert superseded["passed"] is False
    assert superseded["status"] == "SUPERSEDED"
    flagged = {item["standard"] for item in superseded["superseded_findings"]}
    assert {"ICD-10", "DSM-IV", "PRISMA 2009"}.issubset(flagged)

    eq = evaluate_tost_and_abstention(diff=0.01, se=0.04, lower_bound=-0.2, upper_bound=0.2, primary_sources=2)
    assert eq["equivalent"] is True
    assert eq["verdict"] == "VERIFIED"

    unv = evaluate_tost_and_abstention(diff=0.01, se=0.04, lower_bound=-0.2, upper_bound=0.2, primary_sources=0)
    assert unv["verdict"] == "UNVERIFIED"

    inc = evaluate_tost_and_abstention(diff=0.1, se=0.15, lower_bound=-0.2, upper_bound=0.2, primary_sources=2)
    assert inc["verdict"] == "INCONCLUSIVE"

    qua = evaluate_tost_and_abstention(
        diff=0.01,
        se=0.04,
        lower_bound=-0.2,
        upper_bound=0.2,
        edition_valid=False,
    )
    assert qua["verdict"] == "QUARANTINED"


def test_registry_cli_mcp_fastapi_and_wings(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    from fastapi.testclient import TestClient
    from tqr.cli.main import build_parser
    from tqr.cli.main import main as cli_main
    from tqr.config import load_config
    from tqr.mcp.server import create_mcp_server
    from tqr.sdk.registry import PackRegistry
    from tqr.server.app import create_app

    cfg = load_config(config_dir=tmp_path / "config")
    cfg = dataclasses.replace(cfg, packs_search_paths=(PACK_ROOT,))
    registry = PackRegistry.discover(cfg)
    assert registry.load_errors == []
    assert registry.get_pack("science") is not None

    parser, _cfg, _reg = build_parser(config=cfg, registry=registry)
    assert parser is not None
    rc = cli_main(["science", "causal", "--rr", "3.0", "--json"], config=cfg, registry=registry)
    assert rc == 0
    cli_out = json.loads(capsys.readouterr().out)
    assert cli_out["e_value"] == pytest.approx(3.0 + math.sqrt(6.0), rel=1e-4)

    mcp = create_mcp_server(config=cfg, registry=registry)
    assert {"science_verify", "science_evalue"}.issubset(set(mcp.tool_names()))
    mcp_resp: Any = asyncio.run(
        mcp.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {"name": "science_evalue", "arguments": {"rr": 2.0}},
            }
        )
    )
    assert mcp_resp["result"]["isError"] is False
    assert mcp_resp["result"]["structuredContent"]["e_value"] == pytest.approx(2.0 + math.sqrt(2.0), rel=1e-4)

    app = create_app(config=cfg, registry=registry)
    client = TestClient(app)

    st = client.get("/api/v1/packs/science/status")
    assert st.status_code == 200
    assert st.json()["pack"] == "science"

    ver = client.post(
        "/api/v1/packs/science/verify",
        json={
            "hypothesis": "Intervention improves cognitive score.",
            "falsifier": "Refuted if p >= 0.05 in trial.",
            "observable": "composite score",
            "threshold": "p < 0.05",
            "standard": "CONSORT 2025",
        },
    )
    assert ver.status_code == 200
    assert ver.json()["verdict"] == "VERIFIED"

    ev_res = client.post("/api/v1/packs/science/evalue", json={"rr": 2.5})
    assert ev_res.status_code == 200
    assert ev_res.json()["e_value"] > 4.4

    wings_res = client.get("/api/v1/palace/wings")
    assert wings_res.status_code == 200
    wings = {w["id"]: w for w in wings_res.json()["wings"]}
    assert "science" in wings

    tunnels_res = client.get("/api/v1/palace/tunnels")
    assert tunnels_res.status_code == 200
    tunnels = tunnels_res.json()["tunnels"]
    assert len(tunnels) == 9
    required_keys = {
        "id",
        "domain_a",
        "domain_b",
        "type",
        "hall",
        "weight",
        "bidirectional",
        "corpus_lending",
        "boundary_object",
        "node_a",
        "node_b",
    }
    for tunnel in tunnels:
        assert required_keys.issubset(tunnel.keys())
        assert tunnel["bidirectional"] is True

    os_html = client.get("/os")
    assert os_html.status_code == 200
    assert "pack-science" in os_html.text


def test_vaults_manual_and_anchors(tmp_path: Path) -> None:
    plugin = SciencePackPlugin()
    vaults = plugin.register_data_vaults()
    assert len(vaults) == 1
    assert vaults[0]["vault_id"] == "science_library_fts"
    assert vaults[0]["relative_path"] == "vaults/science"
    assert vaults[0]["source_index"] == "science_library_fts"
    assert vaults[0]["tier"] == "public"
    assert vaults[0]["read_only"] is True

    from tqr.config import load_config as _load_cfg
    _empty_cfg = _load_cfg(config_dir=tmp_path / "absent_cfg")
    _empty_cfg.data_dir = tmp_path / "absent_data"
    empty_res = query_science_vault(
        "causality",
        legacy_root=tmp_path / "absent_legacy",
        indexes_dir=tmp_path / "absent_indexes",
        config=_empty_cfg,
    )
    assert empty_res["mounted"] is False
    assert empty_res["hits"] == []

    manual = PACK_ROOT / "methodologies" / "agent_instructions_science.md"
    manual_text = manual.read_text(encoding="utf-8")
    assert "status: draft" in manual_text
    assert "verified: []" in manual_text
    for idx in range(1, 9):
        assert f"## {idx}." in manual_text

    for rel in (
        "ccm/README.md",
        "ccm/rules_full/science-governance-full.md",
        "methodologies/agent_instructions_science.md",
        "standards/overview.md",
    ):
        assert (PACK_ROOT / rel).is_file(), f"Missing science anchor {rel}"


def test_host_asset_size_ceilings() -> None:
    plugin = SciencePackPlugin()
    assets = plugin.register_host_assets()
    assert {"pack", "skills", "rules", "agents", "workflows", "hooks"}.issubset(assets.keys())
    for rel in assets["skills"] + assets["rules"]:
        target = PACK_ROOT / rel
        assert target.is_file(), f"Missing host asset {rel}"
        assert len(target.read_text(encoding="utf-8")) <= 8000

    ccm = PACK_ROOT / "ccm" / "README.md"
    assert ccm.is_file()
    assert len(ccm.read_text(encoding="utf-8")) <= 2500
