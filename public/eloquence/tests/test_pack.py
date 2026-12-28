"""Comprehensive unit and integration tests for eloquence pack."""

from __future__ import annotations

import asyncio
import io
import json
import sys
import tempfile
import tomllib
from contextlib import redirect_stdout
from pathlib import Path
from typing import Any

PACK_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PACK_ROOT / "src"
CORE_SRC = PACK_ROOT.parents[2] / "tqr-core" / "src"

for candidate in (SRC_DIR, CORE_SRC):
    if candidate.is_dir() and str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

from tqr_domain_eloquence.plugin import (  # noqa: E402
    MAX_HOOK_CHARS,
    PACK_NAME,
    PACK_PROTOCOL,
    PACK_VERSION,
    EloquencePackPlugin,
    analyze_williams_cohesion_and_passive,
    audit_eloquence,
    audit_eloquence_with_bridge,
    classify_diataxis_register,
    lint_anti_slop_21,
    probe_eloquence_bridges,
    query_eloquence_vault,
    score_ste100_clarity,
)


def test_pack_manifest_and_assets_within_ceiling() -> None:
    manifest = tomllib.loads((PACK_ROOT / "pack.toml").read_text(encoding="utf-8"))
    assert manifest["pack_protocol"] == PACK_PROTOCOL
    assert manifest["name"] == PACK_NAME
    assert manifest["version"] == PACK_VERSION
    assert manifest["tier"] == "public"
    assert manifest["private_quarantined"] is False
    assert manifest["allow_public_release"] is True
    assert manifest["max_hook_chars"] <= MAX_HOOK_CHARS

    plugin = EloquencePackPlugin()
    assets = plugin.register_host_assets()
    assert {"pack", "skills", "rules", "agents", "workflows", "hooks"}.issubset(assets.keys())
    for rel_path in assets["skills"] + assets["rules"]:
        full = PACK_ROOT / rel_path
        assert full.is_file(), f"Missing host asset: {rel_path}"
        assert len(full.read_text(encoding="utf-8")) <= MAX_HOOK_CHARS

    ccm_text = (PACK_ROOT / "ccm" / "README.md").read_text(encoding="utf-8")
    assert len(ccm_text) <= 2500


def test_diataxis_williams_antislop_and_ste100() -> None:
    clean_text = (
        "Step 1: Verify the configuration file before deployment. "
        "Step 2: Run the verification suite to confirm clean outputs."
    )
    diataxis = classify_diataxis_register(clean_text)
    assert diataxis["quadrant"] == "tutorial"

    cohesion = analyze_williams_cohesion_and_passive(clean_text)
    assert cohesion["passive_voice_hits"] == 0
    assert cohesion["williams_cohesion_index"] >= 0.0

    noisy = (
        "In today's fast-paced world, let us delve into this cutting-edge tapestry"
        + "\u2014"
        + "it was written seamlessly."
    )
    slop = lint_anti_slop_21(noisy)
    assert slop["categories_checked"] == 21
    assert slop["em_dash_count"] == 1
    assert slop["total_slop_hits"] >= 4

    noisy_audit = audit_eloquence(noisy)
    assert noisy_audit["passed"] is False
    assert noisy_audit["passive_voice_hits"] >= 1
    assert len(noisy_audit["quipu_receipt"]["sha256"]) == 64

    banner_audit = audit_eloquence("# Reference\n\n*Diataxis register: Reference.*\n\nClear prose.\n")
    assert banner_audit["passed"] is False
    assert banner_audit["ai_slop_hits"] >= 1
    assert "cat15_meta_commentary" in banner_audit["anti_slop"]["hits_by_category"]

    ste_bad = score_ste100_clarity(
        "Operators must utilize the module and then commence diagnostics immediately.",
        mode="procedural",
    )
    assert len(ste_bad["vocabulary_flags"]) >= 2
    assert ste_bad["multi_action_count"] >= 1


def test_registry_cli_mcp_and_fastapi_integration() -> None:
    from fastapi.testclient import TestClient
    from tqr.cli.main import build_parser
    from tqr.cli.main import main as cli_main
    from tqr.config import load_config
    from tqr.mcp.server import create_mcp_server
    from tqr.sdk.registry import PackRegistry
    from tqr.server.app import create_app

    with tempfile.TemporaryDirectory(prefix="tqr_eloq_test_") as tmp:
        cfg = load_config(config_dir=Path(tmp) / "cfg")
        cfg.packs_search_paths = [PACK_ROOT]
        registry = PackRegistry.discover(cfg)
        assert registry.load_errors == []

        parser, _cfg, _reg = build_parser(config=cfg, registry=registry)
        parsed = parser.parse_args(["eloquence", "audit", "--text", "Run checks now.", "--json"])
        assert parsed.command == "eloquence"
        assert parsed.eloquence_action == "audit"

        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli_main(
                ["eloquence", "ste100", "--text", "Check logs daily.", "--json"],
                config=cfg,
                registry=registry,
            )
        assert rc == 0
        cli_json = json.loads(buf.getvalue())
        assert cli_json["standard"] == "ASD-STE100"
        assert cli_json["passed"] is True

        mcp = create_mcp_server(config=cfg, registry=registry)
        assert "eloquence_audit" in mcp.tool_names()
        assert "eloquence_ste100" in mcp.tool_names()

        mcp_resp = asyncio.run(
            mcp.handle_jsonrpc(
                {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "tools/call",
                    "params": {
                        "name": "eloquence_audit",
                        "arguments": {"text": "Run the test suite before merging changes."},
                    },
                }
            )
        )
        assert isinstance(mcp_resp, dict)
        assert mcp_resp["result"]["isError"] is False
        structured: dict[str, Any] = mcp_resp["result"]["structuredContent"]
        assert structured["passed"] is True

        app = create_app(config=cfg, registry=registry)
        client = TestClient(app)

        assert client.get("/api/v1/packs/eloquence/status").status_code == 200
        audit_http = client.post(
            "/api/v1/packs/eloquence/audit",
            json={"text": "Review every metric carefully before release."},
        )
        assert audit_http.status_code == 200
        assert audit_http.json()["passed"] is True

        ste_http = client.post(
            "/api/v1/packs/eloquence/ste100",
            json={"text": "Open the configuration file.", "mode": "procedural"},
        )
        assert ste_http.status_code == 200
        assert ste_http.json()["passed"] is True

        wings = client.get("/api/v1/palace/wings").json()["wings"]
        assert any(w["id"] == PACK_NAME for w in wings)

        tunnels = client.get("/api/v1/palace/tunnels").json()["tunnels"]
        assert len(tunnels) == 6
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

        wfs = client.get("/api/v1/workflows").json()["workflows"]
        assert any(w["id"] == "eloquence_doc_publication_flow" for w in wfs)


def test_vaults_bridges_manual_and_anchors(tmp_path: Path) -> None:
    plugin = EloquencePackPlugin()
    vaults = plugin.register_data_vaults()
    assert len(vaults) == 1
    assert vaults[0]["vault_id"] == "eloquence_library_fts"
    assert vaults[0]["relative_path"] == "vaults/eloquence"
    assert vaults[0]["source_index"] == "eloquence_library_fts"
    assert vaults[0]["tier"] == "public"
    assert vaults[0]["read_only"] is True

    from tqr.config import load_config as _load_cfg
    _empty_cfg = _load_cfg(config_dir=tmp_path / "absent_cfg")
    _empty_cfg.data_dir = tmp_path / "absent_data"
    empty_res = query_eloquence_vault(
        "clarity",
        legacy_root=tmp_path / "absent_legacy",
        indexes_dir=tmp_path / "absent_indexes",
        config=_empty_cfg,
    )
    assert empty_res["mounted"] is False
    assert empty_res["hits"] == []

    probes = probe_eloquence_bridges(force_fallback=True)
    assert probes["eloquence_engine"]["backend"] == "stdlib_fallback"
    assert probes["rostra"]["backend"] == "stdlib_fallback"

    audited = audit_eloquence_with_bridge(
        "Run verification before release.", force_fallback=True
    )
    assert audited["passed"] is True
    assert audited["bridge_backend"] == "stdlib_fallback"

    manual = PACK_ROOT / "methodologies" / "agent_instructions_eloquence.md"
    manual_text = manual.read_text(encoding="utf-8")
    assert "status: draft" in manual_text
    assert "verified: []" in manual_text
    for idx in range(1, 9):
        assert f"## {idx}." in manual_text

    for rel in (
        "architecture/human_presentation_and_formatting_laws.md",
        "architecture/master_taxonomy_and_routing_matrix.md",
        "ccm/README.md",
        "delivery/README.md",
        "linguistics/README.md",
        "logic/README.md",
        "memory/README.md",
        "references/anderson_ted_talks_distilled_guide.md",
        "references/human_writing_and_anti_ai_skills_guide.md",
        "rules/living-speech-and-persuasion.md",
        "workflows/inbound_executive_storytelling_funnel.md",
    ):
        assert (PACK_ROOT / rel).is_file(), f"Missing eloquence anchor {rel}"
