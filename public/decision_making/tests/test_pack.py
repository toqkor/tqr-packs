"""Comprehensive unit and integration tests for decision_making pack."""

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

import pytest

PACK_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PACK_ROOT / "src"
CORE_SRC = PACK_ROOT.parents[2] / "tqr-core" / "src"

for candidate in (SRC_DIR, CORE_SRC):
    if candidate.is_dir() and str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

from tqr_domain_decision_making.plugin import (  # noqa: E402
    MAX_HOOK_CHARS,
    PACK_NAME,
    PACK_PROTOCOL,
    PACK_VERSION,
    DecisionMakingPackPlugin,
    adjudicate_with_bridge,
    classify_door_reversibility,
    probe_rostra_bridge,
    query_decision_vault,
    run_decision_crucible,
    score_mcda_topsis_vikor,
    solve_dung_grounded,
    validate_pdd_rationale,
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

    plugin = DecisionMakingPackPlugin()
    assets = plugin.register_host_assets()
    assert {"pack", "skills", "rules", "agents", "workflows", "hooks"}.issubset(assets.keys())
    for rel_path in assets["skills"] + assets["rules"]:
        full = PACK_ROOT / rel_path
        assert full.is_file(), f"Missing host asset: {rel_path}"
        assert len(full.read_text(encoding="utf-8")) <= MAX_HOOK_CHARS

    ccm_text = (PACK_ROOT / "ccm" / "README.md").read_text(encoding="utf-8")
    assert len(ccm_text) <= 2500


def test_dung_grounded_fixed_point_and_cycles() -> None:
    chain = solve_dung_grounded(
        arguments=["a", "b", "c"],
        attacks=[("c", "b"), ("b", "a")],
    )
    assert chain["accepted"] == ["a", "c"]
    assert chain["rejected"] == ["b"]
    assert chain["undecided"] == []
    assert chain["conflict_free"] is True
    assert len(chain["receipt_sha256"]) == 64

    cycle = solve_dung_grounded(
        arguments=["x", "y", "z"],
        attacks=[("x", "y"), ("y", "x")],
    )
    assert cycle["accepted"] == ["z"]
    assert cycle["rejected"] == []
    assert cycle["undecided"] == ["x", "y"]
    assert cycle["conflict_free"] is True

    with pytest.raises(ValueError, match="undeclared"):
        solve_dung_grounded(["a"], [("a", "missing")])


def test_mcda_topsis_and_vikor_ranking() -> None:
    res = score_mcda_topsis_vikor(
        alternatives=["alpha", "beta", "gamma"],
        criteria=[
            {"name": "quality", "weight": 0.6, "direction": "benefit"},
            {"name": "cost", "weight": 0.4, "direction": "cost"},
        ],
        matrix=[
            [9.0, 2.0],
            [5.0, 8.0],
            [7.0, 5.0],
        ],
    )
    assert res["recommended_alternative"] == "alpha"
    assert res["vikor_best_alternative"] == "alpha"
    assert res["rankings"][0]["topsis_rank"] == 1
    assert res["rankings"][0]["vikor_rank"] == 1
    assert res["rankings"][-1]["alternative"] == "beta"
    assert len(res["receipt_sha256"]) == 64


def test_door_reversibility_classifier() -> None:
    two_way = classify_door_reversibility(
        "Adjust local cache TTL",
        reversible=True,
        rollback_hours=0.5,
        blast_radius="local",
        affects_external_state=False,
        compliance_impact=False,
    )
    assert two_way["door_type"] == "TWO_WAY_DOOR"
    assert two_way["requires_human_approval"] is False

    one_way = classify_door_reversibility(
        "Delete archival schema permanently",
        reversible=False,
        rollback_hours=72.0,
        blast_radius="organization",
        affects_external_state=True,
        compliance_impact=True,
    )
    assert one_way["door_type"] == "ONE_WAY_DOOR"
    assert one_way["requires_human_approval"] is True


def test_registry_discovery_mcp_and_fastapi_routes() -> None:
    from fastapi.testclient import TestClient
    from tqr.config import load_config
    from tqr.mcp.server import create_mcp_server
    from tqr.sdk.registry import PackRegistry
    from tqr.server.app import create_app

    with tempfile.TemporaryDirectory(prefix="tqr_dm_test_") as tmp:
        cfg = load_config(config_dir=Path(tmp) / "cfg")
        cfg.packs_search_paths = [PACK_ROOT]
        registry = PackRegistry.discover(cfg)
        assert registry.load_errors == []
        discovered = registry.get_pack(PACK_NAME)
        assert discovered is not None
        assert discovered.tier == "public"

        mcp = create_mcp_server(config=cfg, registry=registry)
        assert "decision_adjudicate" in mcp.tool_names()
        assert "decision_mcda_rank" in mcp.tool_names()

        adj_resp = asyncio.run(
            mcp.handle_jsonrpc(
                {
                    "jsonrpc": "2.0",
                    "id": 1,
                    "method": "tools/call",
                    "params": {
                        "name": "decision_adjudicate",
                        "arguments": {
                            "arguments": ["a", "b"],
                            "attacks": [["b", "a"]],
                            "action": "Update schema",
                            "reversible": False,
                        },
                    },
                }
            )
        )
        assert isinstance(adj_resp, dict)
        assert adj_resp["result"]["isError"] is False
        structured: dict[str, Any] = adj_resp["result"]["structuredContent"]
        assert structured["adjudication"]["accepted"] == ["b"]
        assert structured["door"]["door_type"] == "ONE_WAY_DOOR"

        app = create_app(config=cfg, registry=registry)
        client = TestClient(app)

        status_res = client.get("/api/v1/packs/decision-making/status")
        assert status_res.status_code == 200
        assert status_res.json()["pack"] == PACK_NAME

        adj_http = client.post(
            "/api/v1/packs/decision-making/adjudicate",
            json={"arguments": ["p1", "p2"], "attacks": [["p2", "p1"]]},
        )
        assert adj_http.status_code == 200
        assert adj_http.json()["adjudication"]["accepted"] == ["p2"]

        mcda_http = client.post(
            "/api/v1/packs/decision-making/mcda",
            json={
                "alternatives": ["opt1", "opt2"],
                "criteria": [{"name": "score", "weight": 1.0, "direction": "benefit"}],
                "matrix": [[10.0], [4.0]],
            },
        )
        assert mcda_http.status_code == 200
        assert mcda_http.json()["mcda"]["recommended_alternative"] == "opt1"

        wings = client.get("/api/v1/palace/wings").json()["wings"]
        wing_ids = {w["id"] for w in wings}
        assert PACK_NAME in wing_ids

        tunnels = client.get("/api/v1/palace/tunnels").json()["tunnels"]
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

        # CLI commands: decision, crucible, pdd
        from tqr.cli.main import main as cli_main

        for argv, expected_key in (
            (["decision", "argue", "--json"], "accepted"),
            (["decision", "mcda", "--json"], "recommended_alternative"),
            (["decision", "door", "--json"], "door_type"),
            (["crucible", "evaluate", "--json"], "verdict"),
            (["pdd", "rationale", "--json"], "passed"),
        ):
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = cli_main(argv, config=cfg, registry=registry)
            assert rc == 0
            parsed_cli = json.loads(buf.getvalue())
            assert expected_key in parsed_cli


def test_crucible_pdd_bridges_vaults_manual_and_anchors(tmp_path: Path) -> None:
    cruc = run_decision_crucible(
        "Deploy speculative change",
        ruin_probability=0.05,
        max_tolerable_ruin=0.01,
    )
    assert cruc["zero_ruin_passed"] is False
    assert cruc["verdict"] == "VETOED_ZERO_RUIN"

    pdd_ok = validate_pdd_rationale("Approve modular API", door_type="TWO_WAY_DOOR")
    assert pdd_ok["passed"] is True

    pdd_bad = validate_pdd_rationale(
        "Drop table",
        door_type="ONE_WAY_DOOR",
        layers=["L1", "L2"],
        has_kill_criteria=False,
    )
    assert pdd_bad["passed"] is False
    assert pdd_bad["missing_layers"] == ["L3", "L4", "L5"]

    br = probe_rostra_bridge(force_fallback=True)
    assert br["available"] is False
    adj = adjudicate_with_bridge(["a", "b"], [["b", "a"]], force_fallback=True)
    assert adj["accepted"] == ["b"]
    assert adj["bridge_backend"] == "stdlib_fallback"

    plugin = DecisionMakingPackPlugin()
    vaults = plugin.register_data_vaults()
    assert len(vaults) == 1
    assert vaults[0]["relative_path"] == "vaults/decision_making"
    assert vaults[0]["read_only"] is True

    from tqr.config import load_config as _load_cfg
    _empty_cfg = _load_cfg(config_dir=tmp_path / "absent_cfg")
    _empty_cfg.data_dir = tmp_path / "absent_data"
    empty_res = query_decision_vault(
        "ergodicity",
        legacy_root=tmp_path / "absent_legacy",
        indexes_dir=tmp_path / "absent_indexes",
        config=_empty_cfg,
    )
    assert empty_res["mounted"] is False
    assert empty_res["hits"] == []

    manual = PACK_ROOT / "methodologies" / "agent_instructions_decision_making.md"
    manual_text = manual.read_text(encoding="utf-8")
    assert "status: draft" in manual_text
    assert "verified: []" in manual_text
    for idx in range(1, 9):
        assert f"## {idx}." in manual_text

    for rel in (
        "ccm/standards/axioms_and_first_principles.md",
        "ccm/standards/executive_decision_systems.md",
        "ccm/standards/causal_and_game_theoretic_arbitration.md",
        "ccm/standards/decision_taxonomy_and_routing_fsm.md",
        "ccm/standards/deming_variation_tampering_and_msa_gates.md",
        "ccm/standards/dialectical_argumentation_and_negotiation.md",
        "ccm/standards/enterprise_governance_and_eu_ai_act.md",
        "ccm/standards/mcda_bwm_and_fire_filters_crucible.md",
        "ccm/standards/philosophical_and_formal_logic_decision_systems.md",
        "ccm/standards/skin_in_the_game_checklists_and_strategic_negotiation.md",
        "ccm/standards/uncertainty_ergodicity_and_tail_risk.md",
        "materials/templates/decision_adr_5layer_template.md",
        "parliament/standing_orders_and_faction_charter.md",
    ):
        assert (PACK_ROOT / rel).is_file(), f"Missing decision_making anchor {rel}"


def test_vault_and_bridge_error_narrowing(monkeypatch: pytest.MonkeyPatch) -> None:
    import importlib
    import types

    def _raise_import_error(name: str) -> Any:
        raise ImportError(name)

    monkeypatch.setattr(importlib, "import_module", _raise_import_error)
    import_fallback = query_decision_vault("ergodicity")
    assert import_fallback["mounted"] is False
    assert import_fallback["fallback"] is True
    assert "status" not in import_fallback

    class _ExplodingVault:
        def __init__(self, **kwargs: Any) -> None:
            pass

        def search_index(self, index_id: str, query: str, limit: int = 10) -> dict[str, Any]:
            raise OSError("vault unreadable")

    monkeypatch.setattr(
        importlib,
        "import_module",
        lambda name: types.SimpleNamespace(VaultMountService=_ExplodingVault),
    )
    err_vault = query_decision_vault("ergodicity")
    assert err_vault["mounted"] is False
    assert err_vault["fallback"] is True
    assert err_vault["status"] == "error"
    assert "vault unreadable" in err_vault["error"]

    def _broken_probe(*, force_fallback: bool = False) -> dict[str, Any]:
        raise RuntimeError("bridge probe failed")

    def _broken_adj(arguments: list[str], attacks: list[list[str]]) -> dict[str, Any]:
        raise RuntimeError("bridge adjudicate failed")

    monkeypatch.setattr(
        importlib,
        "import_module",
        lambda name: types.SimpleNamespace(
            probe_sibling_bridges=_broken_probe,
            bridge_rostra_adjudicate=_broken_adj,
        ),
    )
    probed = probe_rostra_bridge(force_fallback=False)
    assert probed["status"] == "error"
    assert "bridge probe failed" in probed["error"]

    adj = adjudicate_with_bridge(["a", "b"], [["b", "a"]], force_fallback=False)
    assert adj["accepted"] == ["b"]
    assert adj["bridge_status"] == "error"
    assert "bridge adjudicate failed" in adj["bridge_error"]
