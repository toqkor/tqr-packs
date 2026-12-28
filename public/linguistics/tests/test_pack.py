"""Comprehensive unit and integration tests for linguistics pack."""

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

from tqr_domain_linguistics.plugin import (  # noqa: E402
    MAX_HOOK_CHARS,
    PACK_NAME,
    PACK_PROTOCOL,
    PACK_VERSION,
    LinguisticsPackPlugin,
    check_cnl_ste100,
    check_orthography_and_typography,
    check_orthography_with_bridge,
    detect_markov_terminology_drift,
    normalize_convergence_text,
    probe_orthography_bridge,
    query_linguistics_vault,
    verify_convergence,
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

    plugin = LinguisticsPackPlugin()
    assets = plugin.register_host_assets()
    assert {"pack", "skills", "rules", "agents", "workflows", "hooks"}.issubset(assets.keys())
    for rel_path in assets["skills"] + assets["rules"]:
        full = PACK_ROOT / rel_path
        assert full.is_file(), f"Missing host asset: {rel_path}"
        assert len(full.read_text(encoding="utf-8")) <= MAX_HOOK_CHARS

    ccm_text = (PACK_ROOT / "ccm" / "README.md").read_text(encoding="utf-8")
    assert len(ccm_text) <= 2500


def test_orthography_cnl_and_markov_drift() -> None:
    bad_text = "Run teh the check  now" + "\u2014" + "errors were found."
    ortho = check_orthography_and_typography(bad_text)
    assert ortho["passed"] is False
    rule_ids = {f["rule_id"] for f in ortho["findings"]}
    assert "ORTHO-002" in rule_ids
    assert "ORTHO-004" in rule_ids
    assert "ORTHO-005" in rule_ids

    cnl = check_cnl_ste100(bad_text, max_sentence_words=20)
    assert cnl["passed"] is False
    assert cnl["passive_voice_hits"] >= 1

    drift = detect_markov_terminology_drift(
        "pack registry loads plugins and validates schema fields",
        "quantum turbine computes plasma trajectories and magnetic flux",
        threshold=0.35,
    )
    assert drift["drift_detected"] is True
    assert drift["js_divergence"] >= 0.35
    assert drift["passed"] is False


def test_registry_cli_mcp_and_fastapi_integration() -> None:
    from fastapi.testclient import TestClient
    from tqr.cli.main import build_parser
    from tqr.cli.main import main as cli_main
    from tqr.config import load_config
    from tqr.mcp.server import create_mcp_server
    from tqr.sdk.registry import PackRegistry
    from tqr.server.app import create_app

    with tempfile.TemporaryDirectory(prefix="tqr_ling_test_") as tmp:
        cfg = load_config(config_dir=Path(tmp) / "cfg")
        cfg.packs_search_paths = [PACK_ROOT]
        registry = PackRegistry.discover(cfg)
        assert registry.load_errors == []

        parser, _cfg, _reg = build_parser(config=cfg, registry=registry)
        parsed = parser.parse_args(["orthography", "check", "--text", "Run tests now.", "--json"])
        assert parsed.command == "orthography"
        assert parsed.orthography_action == "check"

        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = cli_main(
                ["orthography", "cnl", "--text", "Keep sentences short.", "--json"],
                config=cfg,
                registry=registry,
            )
        assert rc == 0
        cli_json = json.loads(buf.getvalue())
        assert cli_json["standard"] == "CNL/ASD-STE100"
        assert cli_json["passed"] is True

        buf_drift = io.StringIO()
        with redirect_stdout(buf_drift):
            rc_drift = cli_main(
                ["orthography", "drift", "--json"],
                config=cfg,
                registry=registry,
            )
        assert rc_drift == 0
        drift_cli_json = json.loads(buf_drift.getvalue())
        assert drift_cli_json["model"] == "first_order_markov_bigram"

        mcp = create_mcp_server(config=cfg, registry=registry)
        assert "linguistics_check" in mcp.tool_names()
        assert "linguistics_drift" in mcp.tool_names()

        mcp_resp = asyncio.run(
            mcp.handle_jsonrpc(
                {
                    "jsonrpc": "2.0",
                    "id": 4,
                    "method": "tools/call",
                    "params": {
                        "name": "linguistics_check",
                        "arguments": {"text": "Write clear English specifications."},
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

        assert client.get("/api/v1/packs/linguistics/status").status_code == 200

        ortho_http = client.post(
            "/api/v1/packs/linguistics/orthography",
            json={"text": "Verify clean ASCII prose daily."},
        )
        assert ortho_http.status_code == 200
        assert ortho_http.json()["passed"] is True

        drift_http = client.post(
            "/api/v1/packs/linguistics/drift",
            json={
                "baseline_text": "alpha beta gamma delta",
                "target_text": "alpha beta gamma epsilon",
                "threshold": 0.9,
            },
        )
        assert drift_http.status_code == 200
        assert drift_http.json()["passed"] is True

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

        # CLI commands: linguistics and convergence
        for argv, expected_key in (
            (["linguistics", "status", "--json"], "commands"),
            (["linguistics", "check", "--text", "Keep sentences short.", "--json"], "passed"),
            (["convergence", "normalize", "--text", "Run teh check  now.", "--json"], "idempotent"),
            (["convergence", "verify", "--json"], "exception_depth_preserved"),
        ):
            buf_cmd = io.StringIO()
            with redirect_stdout(buf_cmd):
                rc_cmd = cli_main(argv, config=cfg, registry=registry)
            assert rc_cmd == 0
            parsed_cmd = json.loads(buf_cmd.getvalue())
            assert expected_key in parsed_cmd


def test_convergence_bridge_vault_manual_and_anchors(tmp_path: Path) -> None:
    norm = normalize_convergence_text("Run teh check  now" + "\u2014" + "cleanly.")
    assert norm["idempotent"] is True
    assert norm["cycle_length"] == 1

    conv_ok = verify_convergence(
        "Operators MUST verify receipts unless an emergency halt applies.",
        "Operators MUST verify receipts unless an emergency halt applies.",
    )
    assert conv_ok["passed"] is True
    assert conv_ok["exception_depth_preserved"] is True

    conv_bad = verify_convergence(
        "Operators MUST verify receipts unless an emergency halt applies.",
        "Operators MUST verify receipts always.",
    )
    assert conv_bad["passed"] is False
    assert conv_bad["exception_depth_preserved"] is False

    # Escape-safe non-ASCII script handling check (zero literal Cyrillic in source).
    sample_escaped = "Check term \u043f\u0440\u043e\u0454\u043a\u0442 clearly."
    bridged = check_orthography_with_bridge(sample_escaped, force_fallback=True)
    assert bridged["bridge_backend"] == "stdlib_fallback"
    assert bridged["passed"] is True

    probe = probe_orthography_bridge(force_fallback=True)
    assert probe["available"] is False

    plugin = LinguisticsPackPlugin()
    vaults = plugin.register_data_vaults()
    assert len(vaults) == 1
    assert vaults[0]["relative_path"] == "vaults/linguistics"
    assert vaults[0]["read_only"] is True

    from tqr.config import load_config as _load_cfg
    _empty_cfg = _load_cfg(config_dir=tmp_path / "absent_cfg")
    _empty_cfg.data_dir = tmp_path / "absent_data"
    empty_res = query_linguistics_vault(
        "terminology",
        legacy_root=tmp_path / "absent_legacy",
        indexes_dir=tmp_path / "absent_indexes",
        config=_empty_cfg,
    )
    assert empty_res["mounted"] is False
    assert empty_res["hits"] == []

    manual = PACK_ROOT / "methodologies" / "agent_instructions_linguistics.md"
    manual_text = manual.read_text(encoding="utf-8")
    assert "status: draft" in manual_text
    assert "verified: []" in manual_text
    for idx in range(1, 9):
        assert f"## {idx}." in manual_text

    for rel in (
        "ccm/README.md",
        "ccm/standards/overview.md",
        "ccm/workflows/README.md",
    ):
        assert (PACK_ROOT / rel).is_file(), f"Missing linguistics anchor {rel}"
