"""Comprehensive tests for the public quality harness-pack/v1 domain pack."""

from __future__ import annotations

import asyncio
import dataclasses
import json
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

from tqr_domain_quality import (  # noqa: E402
    QualityPackPlugin,
    check_standard_edition,
    compute_coq_paf,
    compute_flow_metrics,
    compute_fmea_ap,
    compute_msa,
    compute_spc,
    compute_spc_with_bridge,
    probe_quality_bridge,
    query_quality_vault,
)


def test_pack_manifest_and_schema() -> None:
    from tqr.sdk.pack_manifest import load_pack_manifest

    manifest_path = PACK_ROOT / "pack.toml"
    info = load_pack_manifest(manifest_path)
    assert info.name == "quality"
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


def test_deterministic_algorithms() -> None:
    spc = compute_spc(usl=10.5, lsl=9.5, mean=10.0, std=0.1)
    assert spc["cp"] == pytest.approx(1.6667, rel=1e-3)
    assert spc["cpk"] == pytest.approx(1.6667, rel=1e-3)
    assert spc["capable"] is True

    fmea_high = compute_fmea_ap(severity=9, occurrence=5, detection=5)
    assert fmea_high["action_priority"] == "H"
    assert fmea_high["blocks_release"] is True

    fmea_low = compute_fmea_ap(severity=2, occurrence=2, detection=2)
    assert fmea_low["action_priority"] == "L"
    assert fmea_low["blocks_release"] is False

    msa = compute_msa(sigma_repeatability=0.04, sigma_reproducibility=0.03, sigma_part=0.9, tolerance=6.0)
    assert msa["pct_grr"] < 10.0
    assert msa["ndc"] >= 5
    assert msa["status"] == "ACCEPTABLE"

    coq = compute_coq_paf(
        prevention=20.0,
        appraisal=30.0,
        internal_failure=40.0,
        external_failure=10.0,
        revenue=1000.0,
    )
    assert coq["coq_pct"] == pytest.approx(10.0)
    assert coq["copq_pct"] == pytest.approx(5.0)
    assert coq["health_status"] == "OPTIMAL"

    flow = compute_flow_metrics(arrival_rate=4.0, service_rate=5.0, wip=12.0)
    assert flow["rho"] == pytest.approx(0.8)
    assert flow["little_lead_time"] == pytest.approx(3.0)
    assert flow["within_utilization_guard"] is True
    assert flow["kingman_queue_wait"] == pytest.approx(0.8)


def test_standard_edition_guard() -> None:
    active = check_standard_edition("Policy aligns with ISO 9001:2015+Amd 1:2024 and ISO 19011:2018.")
    assert active["passed"] is True
    assert active["status"] == "ACTIVE"
    assert active["climate_amd1_reminder"] is False

    repealed = check_standard_edition("Legacy SOP references ISO 9001:2008, ISO 19011:2003, and OHSAS 18001.")
    assert repealed["passed"] is False
    assert repealed["status"] == "REPEALED"
    flagged = {item["standard"] for item in repealed["repealed_findings"]}
    assert {"ISO 9001:2008", "ISO 19011:2003", "OHSAS 18001"}.issubset(flagged)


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
    assert registry.get_pack("quality") is not None

    # CLI subcommand mounting and execution.
    parser, _cfg, _reg = build_parser(config=cfg, registry=registry)
    assert parser is not None
    rc = cli_main(["quality", "spc", "--usl", "10.5", "--lsl", "9.5", "--mean", "10.0", "--std", "0.1", "--json"], config=cfg, registry=registry)
    assert rc == 0
    cli_out = json.loads(capsys.readouterr().out)
    assert cli_out["capable"] is True

    # MCP tool registration and JSON-RPC call.
    mcp = create_mcp_server(config=cfg, registry=registry)
    assert {"quality_compute", "quality_edition_check"}.issubset(set(mcp.tool_names()))
    mcp_resp: Any = asyncio.run(
        mcp.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {"name": "quality_edition_check", "arguments": {"text": "ISO 9001:2008"}},
            }
        )
    )
    assert mcp_resp["result"]["isError"] is False
    assert mcp_resp["result"]["structuredContent"]["passed"] is False

    # FastAPI routes, Workbench view, and Palace wings.
    app = create_app(config=cfg, registry=registry)
    client = TestClient(app)

    st = client.get("/api/v1/packs/quality/status")
    assert st.status_code == 200
    assert st.json()["pack"] == "quality"

    spc_res = client.post("/api/v1/packs/quality/spc", json={"usl": 10.5, "lsl": 9.5, "mean": 10.0, "std": 0.1})
    assert spc_res.status_code == 200
    assert spc_res.json()["capable"] is True

    iso_res = client.post("/api/v1/packs/quality/iso", json={"text": "OHSAS 18001"})
    assert iso_res.status_code == 200
    assert iso_res.json()["passed"] is False

    wings_res = client.get("/api/v1/palace/wings")
    assert wings_res.status_code == 200
    wings = {w["id"]: w for w in wings_res.json()["wings"]}
    assert "quality" in wings

    tunnels_res = client.get("/api/v1/palace/tunnels")
    assert tunnels_res.status_code == 200
    tunnels = tunnels_res.json()["tunnels"]
    assert len(tunnels) == 7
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
    assert "pack-quality" in os_html.text


def test_vaults_bridges_manual_and_anchors(tmp_path: Path) -> None:
    plugin = QualityPackPlugin()
    vaults = plugin.register_data_vaults()
    assert len(vaults) == 1
    assert vaults[0]["vault_id"] == "quality_library_fts"
    assert vaults[0]["relative_path"] == "vaults/quality"
    assert vaults[0]["source_index"] == "quality_library_fts"
    assert vaults[0]["tier"] == "public"
    assert vaults[0]["read_only"] is True

    from tqr.config import load_config as _load_cfg
    _empty_cfg = _load_cfg(config_dir=tmp_path / "absent_cfg")
    _empty_cfg.data_dir = tmp_path / "absent_data"
    empty_res = query_quality_vault(
        "ISO 9001",
        legacy_root=tmp_path / "absent_legacy",
        indexes_dir=tmp_path / "absent_indexes",
        config=_empty_cfg,
    )
    assert empty_res["mounted"] is False
    assert empty_res["hits"] == []

    br_fallback = probe_quality_bridge(force_fallback=True)
    assert br_fallback["available"] is False
    assert br_fallback["backend"] == "stdlib_fallback"

    spc_br = compute_spc_with_bridge(10.5, 9.5, 10.0, 0.1, force_fallback=True)
    assert spc_br["capable"] is True
    assert spc_br["bridge_backend"] == "stdlib_fallback"

    manual = PACK_ROOT / "methodologies" / "agent_instructions_quality.md"
    manual_text = manual.read_text(encoding="utf-8")
    assert "status: draft" in manual_text
    assert "verified: []" in manual_text
    for idx in range(1, 9):
        assert f"## {idx}." in manual_text

    for rel in (
        "ccm/README.md",
        "ccm/rules_full/quality-governance-full.md",
        "ccm/standards/cost_of_quality_and_excellence_models.md",
        "ccm/standards/metrology_gum_haccp_and_gxp_compliance.md",
        "ccm/standards/qfd_kano_taguchi_robust_design.md",
        "ccm/standards/standard_edition_precedence_and_migration.md",
        "methodologies/agent_instructions_quality.md",
        "standards/overview.md",
        "standards/quality-metrics-and-gates.md",
    ):
        assert (PACK_ROOT / rel).is_file(), f"Missing quality anchor {rel}"


def test_host_asset_size_ceilings() -> None:
    plugin = QualityPackPlugin()
    assets = plugin.register_host_assets()
    assert {"pack", "skills", "rules", "agents", "workflows", "hooks"}.issubset(assets.keys())
    for rel in assets["skills"] + assets["rules"]:
        target = PACK_ROOT / rel
        assert target.is_file(), f"Missing host asset {rel}"
        assert len(target.read_text(encoding="utf-8")) <= 8000

    ccm = PACK_ROOT / "ccm" / "README.md"
    assert ccm.is_file()
    assert len(ccm.read_text(encoding="utf-8")) <= 2500
