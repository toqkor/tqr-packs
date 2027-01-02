"""Comprehensive tests for the public software_factory harness-pack/v1 domain pack."""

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

from tqr_domain_software_factory import (  # noqa: E402
    OFS_CONVEYOR_STAGES,
    SOFTWARE_FACTORY_PALACE_TUNNELS,
    AndonQuarantineStore,
    DurableLogbook,
    OrbitLedger,
    SoftwareFactoryPackPlugin,
    analyze_orbit_drift,
    coordinate_elastic_pod,
    evaluate_conveyor,
    evaluate_egress_gate,
    route_prototype_catalog,
    score_portfolio_health,
    search_factory_vault,
    validate_forge_stage,
)


def test_pack_manifest_and_schema() -> None:
    from tqr.sdk.pack_manifest import load_pack_manifest

    manifest_path = PACK_ROOT / "pack.toml"
    info = load_pack_manifest(manifest_path)
    assert info.name == "software_factory"
    assert info.version == "2.6.0"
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


def test_conveyor_egress_forge_orbit_portfolio_prototypes_and_pod(tmp_path: Path) -> None:
    all_pass_stages = dict.fromkeys(OFS_CONVEYOR_STAGES, True)
    ok_conv = evaluate_conveyor(all_pass_stages, target="packs-public-fleet")
    assert ok_conv["passed"] is True
    assert ok_conv["stages_order"] == list(OFS_CONVEYOR_STAGES)
    assert ok_conv["andon_quarantine"]["quarantined"] is False

    # Partial dict missing required stages must fail closed.
    partial_conv = evaluate_conveyor({"intake": True}, target="packs-public-fleet")
    assert partial_conv["passed"] is False
    assert partial_conv["halted_at_stage"] == "spec"

    fail_stages = dict(all_pass_stages)
    fail_stages["holdout-qa"] = False
    fail_conv = evaluate_conveyor(fail_stages, target="packs-public-fleet")
    assert fail_conv["passed"] is False
    assert fail_conv["halted_at_stage"] == "holdout-qa"
    assert fail_conv["andon_quarantine"]["quarantined"] is True

    # Default evaluate_egress_gate() must fail closed when required gates are omitted.
    egress_default_deny = evaluate_egress_gate(target="pack-a")
    assert egress_default_deny["passed"] is False
    assert egress_default_deny["decision"] == "DENY_EGRESS"

    egress_pass = evaluate_egress_gate(
        allowlist_ok=True,
        secrets_ok=True,
        clean_room_ok=True,
        docs_receipt_ok=True,
        allow_public_release=True,
        private_quarantined=False,
        target="pack-a",
    )
    assert egress_pass["passed"] is True
    assert egress_pass["decision"] == "ALLOW_EGRESS"

    egress_deny = evaluate_egress_gate(
        allowlist_ok=True,
        secrets_ok=True,
        clean_room_ok=False,
        docs_receipt_ok=True,
        allow_public_release=True,
        target="pack-a",
    )
    assert egress_deny["passed"] is False
    assert egress_deny["decision"] == "DENY_EGRESS"
    assert "clean_room" in egress_deny["failed_surfaces"]

    egress_quar = evaluate_egress_gate(
        allowlist_ok=True,
        secrets_ok=True,
        clean_room_ok=True,
        docs_receipt_ok=True,
        allow_public_release=False,
        private_quarantined=True,
        target="pack-priv",
    )
    assert egress_quar["passed"] is False
    assert "quarantine_policy" in egress_quar["failed_surfaces"]

    forge_ok = validate_forge_stage("tqr-packs-public", "software_factory")
    assert forge_ok["valid"] is True
    forge_bad = validate_forge_stage(
        "tqr-packs-public",
        "software_factory",
        visibility="public",
        allow_public_release=False,
    )
    assert forge_bad["valid"] is False

    drift_ok = analyze_orbit_drift({"a": "111"}, {"a": "111"})
    assert drift_ok["in_sync"] is True
    drift_bad = analyze_orbit_drift({"a": "111", "b": "222"}, {"a": "999", "c": "333"})
    assert drift_bad["in_sync"] is False
    assert drift_bad["drifted"] == ["a"]
    assert drift_bad["missing"] == ["b"]
    assert drift_bad["extra"] == ["c"]

    health = score_portfolio_health(
        [
            {
                "name": "repo-1",
                "tests_passed": True,
                "lint_clean": True,
                "types_clean": True,
                "audit_passed": True,
                "docs_score": 88.0,
            },
            {
                "name": "repo-2",
                "tests_passed": False,
                "lint_clean": True,
                "types_clean": False,
                "audit_passed": True,
                "docs_score": 70.0,
            },
        ]
    )
    assert health["healthy_count"] == 1
    assert health["at_risk_repos"] == ["repo-2"]

    routed = route_prototype_catalog(
        [
            {"id": "p1", "title": "Gate Tool", "category": "qa", "tags": ["egress"]},
            {"id": "p2", "title": "Wave Tool", "category": "dag", "tags": ["waves"]},
        ],
        query="egress",
    )
    assert routed["match_count"] == 1
    assert routed["matches"][0]["id"] == "p1"

    pod_ok = coordinate_elastic_pod(
        [
            {"task_id": "t1", "write_set": ["a/"]},
            {"task_id": "t2", "write_set": ["b/"]},
            {"task_id": "t3", "depends_on": ["t1", "t2"], "read_set": ["a/", "b/"], "write_set": ["c/"]},
        ]
    )
    assert pod_ok["valid"] is True
    assert pod_ok["waves"] == [["t1", "t2"], ["t3"]]

    pod_conflict = coordinate_elastic_pod(
        [
            {"task_id": "t1", "write_set": ["shared.py"]},
            {"task_id": "t2", "write_set": ["shared.py"]},
        ]
    )
    assert pod_conflict["valid"] is False
    assert pod_conflict["bernstein_disjoint"] is False

    # Parent directory vs child file overlap must be detected; sibling prefix must NOT conflict.
    pod_dir_child = coordinate_elastic_pod(
        [
            {"task_id": "t1", "write_set": ["src/"]},
            {"task_id": "t2", "write_set": ["src/pkg/plugin.py"]},
        ]
    )
    assert pod_dir_child["valid"] is False
    assert pod_dir_child["bernstein_disjoint"] is False

    pod_sibling_ok = coordinate_elastic_pod(
        [
            {"task_id": "t1", "write_set": ["src/"]},
            {"task_id": "t2", "write_set": ["src_extra/plugin.py"]},
        ]
    )
    assert pod_sibling_ok["valid"] is True
    assert pod_sibling_ok["bernstein_disjoint"] is True

    # Empty directory fails closed under real manifest evaluation.
    empty_dir = tmp_path / "empty-repo"
    empty_dir.mkdir()
    empty_conv = evaluate_conveyor(repo_path=str(empty_dir), target="empty-repo")
    assert empty_conv["passed"] is False
    assert empty_conv["halted_at_stage"] == "intake"


def test_registry_cli_mcp_fastapi_wings_and_vaults(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    from fastapi.testclient import TestClient
    from tqr.cli.main import build_parser
    from tqr.cli.main import main as cli_main
    from tqr.config import load_config
    from tqr.mcp.server import create_mcp_server
    from tqr.sdk.bridges import PackBridgeHub
    from tqr.sdk.registry import PackRegistry
    from tqr.server.app import create_app

    cfg = load_config(config_dir=tmp_path / "config")
    cfg = dataclasses.replace(
        cfg,
        packs_search_paths=[PACK_ROOT],
        data_dir=tmp_path / "data",
        state_dir=tmp_path / "state",
        cache_dir=tmp_path / "cache",
    )
    registry = PackRegistry.discover(cfg)
    assert registry.load_errors == []
    assert registry.get_pack("software_factory") is not None

    hub = PackBridgeHub(registry)
    vaults = hub.data_vaults()
    assert len(vaults) == 3
    vault_sources = {v["source_index"] for v in vaults}
    assert {"factory_quarantine", "factory_work_orders", "skill_mesh"} == vault_sources
    assert all(v["read_only"] is True and v["tier"] == "public" and v["relative_path"] for v in vaults)
    assert any(line.get("id") == "packs-public-fleet" for line in hub.factory_lines())
    assert any(wf.get("id") == "software_factory_pack_conveyor" for wf in hub.workflows())

    fallback = search_factory_vault("work order", legacy_root=tmp_path, config=cfg, registry=registry)
    assert fallback["mounted"] is False
    assert fallback["hits"] == []

    parser, _cfg, _reg = build_parser(config=cfg, registry=registry)
    assert parser is not None
    for cmd in ("factory", "forge", "orbit", "portfolio"):
        rc = cli_main([cmd, "status", "--json"], config=cfg, registry=registry)
        assert rc == 0
        parsed = json.loads(capsys.readouterr().out)
        assert isinstance(parsed, dict)

    mcp = create_mcp_server(config=cfg, registry=registry)
    expected_tools = {
        "factory_conveyor_status",
        "forge_stage_check",
        "factory_egress_gate",
        "factory_pod_check",
    }
    assert expected_tools.issubset(set(mcp.tool_names()))
    mcp_resp: Any = asyncio.run(
        mcp.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "factory_egress_gate", "arguments": {"target": "software_factory"}},
            }
        )
    )
    assert mcp_resp["result"]["isError"] is False
    assert mcp_resp["result"]["structuredContent"]["decision"] == "ALLOW_EGRESS"

    app = create_app(config=cfg, registry=registry)
    client = TestClient(app)

    st = client.get("/api/v1/packs/software-factory/status")
    assert st.status_code == 200
    assert st.json()["pack"] == "software_factory"

    # Real manifest evaluation passes on verified software_factory pack, fails closed on missing target.
    conv_get = client.get("/api/v1/packs/software-factory/conveyor")
    assert conv_get.status_code == 200
    assert conv_get.json()["passed"] is True
    assert conv_get.json()["manifest_evaluated"] is True

    conv_missing = client.get("/api/v1/packs/software-factory/conveyor", params={"target": "missing-pack"})
    assert conv_missing.status_code == 200
    assert conv_missing.json()["passed"] is False

    egr_get = client.get("/api/v1/packs/software-factory/egress")
    assert egr_get.status_code == 200
    assert egr_get.json()["decision"] == "ALLOW_EGRESS"

    egr_missing = client.get("/api/v1/packs/software-factory/egress", params={"target": "missing-pack"})
    assert egr_missing.status_code == 200
    assert egr_missing.json()["decision"] == "DENY_EGRESS"

    conv = client.post("/api/v1/packs/software-factory/conveyor", json={"target": "software_factory"})
    assert conv.status_code == 200
    assert conv.json()["passed"] is True

    egr = client.post("/api/v1/packs/software-factory/egress", json={"target": "software_factory"})
    assert egr.status_code == 200
    assert egr.json()["decision"] == "ALLOW_EGRESS"

    pod_http = client.post(
        "/api/v1/packs/software-factory/pod-check",
        json={
            "tasks": [
                {"task_id": "a", "write_set": ["src/"]},
                {"task_id": "b", "write_set": ["src/app.py"]},
            ]
        },
    )
    assert pod_http.status_code == 200
    assert pod_http.json()["valid"] is False
    assert pod_http.json()["bernstein_disjoint"] is False

    wings_res = client.get("/api/v1/palace/wings")
    assert wings_res.status_code == 200
    wings = {w["id"]: w for w in wings_res.json()["wings"]}
    assert "software_factory" in wings

    tunnels_res = client.get("/api/v1/palace/tunnels")
    assert tunnels_res.status_code == 200
    tunnel_ids = {t["id"] for t in tunnels_res.json()["tunnels"]}
    assert {t["id"] for t in SOFTWARE_FACTORY_PALACE_TUNNELS}.issubset(tunnel_ids)

    os_html = client.get("/os")
    assert os_html.status_code == 200
    assert "pack-software-factory" in os_html.text


def test_durable_logbook_andon_orbit_and_templates(tmp_path: Path) -> None:
    logbook_db = tmp_path / "logbook.sqlite3"
    logbook_jsonl = tmp_path / "logbook.jsonl"
    lb1 = DurableLogbook(logbook_db, jsonl_path=logbook_jsonl)
    evt = lb1.record_event("run-001", "intake", "passed", payload={"ok": True})
    assert evt["seq"] == 1
    assert len(evt["sha256"]) == 64

    # Re-open from disk to prove SQLite WAL persistence across restarts.
    lb2 = DurableLogbook(logbook_db, jsonl_path=logbook_jsonl)
    events = lb2.list_events("run-001")
    assert len(events) == 1
    assert events[0]["event_id"] == evt["event_id"]
    assert lb2.summary()["event_count"] == 1
    assert len(logbook_jsonl.read_text(encoding="utf-8").splitlines()) == 1

    andon_db = tmp_path / "andon.sqlite3"
    store1 = AndonQuarantineStore(andon_db)
    hold = store1.open_hold("demo-pack", "holdout-qa", "pytest failure", blocked_surfaces=["tests"])
    assert hold["active"] is True
    store2 = AndonQuarantineStore(andon_db)
    assert len(store2.list_holds(active_only=True)) == 1
    released = store2.release_hold(hold["hold_id"], release_note="fixed")
    assert released is not None and released["active"] is False
    assert store2.list_holds(active_only=True) == []

    orbit_db = tmp_path / "orbit.sqlite3"
    orbit1 = OrbitLedger(orbit_db)
    snap = OrbitLedger.snapshot_directory(PACK_ROOT / "templates", suffixes=(".yaml",))
    assert "compose.yaml" in snap
    orbit1.record_baseline("templates", snap)
    orbit2 = OrbitLedger(orbit_db)
    assert orbit2.check_drift("templates", snap)["in_sync"] is True
    drifted = orbit2.check_drift("templates", {"compose.yaml": "0" * 64})
    assert drifted["in_sync"] is False
    assert drifted["drifted"] == ["compose.yaml"]

    for tmpl in ("Dockerfile", "compose.yaml", "Makefile"):
        tmpl_path = PACK_ROOT / "templates" / tmpl
        assert tmpl_path.is_file(), f"Missing template {tmpl}"
        assert len(tmpl_path.read_text(encoding="utf-8")) > 50

    manual = PACK_ROOT / "methodologies" / "agent_instructions_software_factory.md"
    assert manual.is_file()
    text = manual.read_text(encoding="utf-8")
    assert "status: draft" in text and "verified: []" in text
    for section in range(1, 9):
        assert f"## {section}." in text

    for tunnel in SOFTWARE_FACTORY_PALACE_TUNNELS:
        for node_key in ("node_a", "node_b"):
            node = str(tunnel[node_key])
            if node.startswith("domains/software_factory/"):
                rel = node[len("domains/software_factory/") :]
                assert (PACK_ROOT / rel).is_file(), f"Missing software_factory anchor: {rel}"


def test_host_asset_size_ceilings() -> None:
    plugin = SoftwareFactoryPackPlugin()
    assets = plugin.register_host_assets()
    assert {"pack", "skills", "rules", "agents", "workflows", "hooks"}.issubset(assets.keys())
    for rel in assets["skills"] + assets["rules"]:
        target = PACK_ROOT / rel
        assert target.is_file(), f"Missing host asset {rel}"
        assert len(target.read_text(encoding="utf-8")) <= 8000

    ccm = PACK_ROOT / "ccm" / "README.md"
    assert ccm.is_file()
    assert len(ccm.read_text(encoding="utf-8")) <= 2500


def test_unified_durable_logbook_and_vault_error_status(tmp_path: Path, monkeypatch: Any) -> None:
    import importlib
    import types

    monkeypatch.syspath_prepend(str(PACK_ROOT))
    runtime_helpers = importlib.import_module("tqr_domain_software_factory.runtime_helpers")
    from conveyor.durable_logbook import (
        BudgetExceededError,
        RunStatus,
        validate_openspec_delta,
    )
    from conveyor.durable_logbook import (
        DurableLogbook as ConveyorDurableLogbook,
    )

    assert ConveyorDurableLogbook is runtime_helpers.DurableLogbook
    db = tmp_path / "unified.sqlite3"
    lb = ConveyorDurableLogbook(db)
    run = lb.start_run("run-u1", "software_factory", budget_usd=1.0)
    assert run["status"] == RunStatus.RUNNING.value
    assert lb.check_budget("run-u1", 0.5) is True
    assert lb.record_spend("run-u1", 0.5) == 0.5
    with pytest.raises(BudgetExceededError):
        lb.record_spend("run-u1", 0.6)

    step1 = lb.execute_idempotent_step("run-u1", "s1", "k1", lambda: {"ok": 1}, station="qa")
    assert step1["cached"] is False
    step2 = lb.execute_idempotent_step("run-u1", "s1", "k1", lambda: {"ok": 2}, station="qa")
    assert step2["cached"] is True
    assert step2["result"] == {"ok": 1}

    gate = lb.pause_waiting_human("run-u1", "gate-1", prompt="Ship?")
    assert gate["status"] == "PENDING"
    rec = lb.recover_run("run-u1")
    assert len(rec["pending_gates"]) == 1
    resolved = lb.resolve_human_gate("gate-1", "approved")
    assert resolved["decision"] == "approved"

    delta = validate_openspec_delta(["a.py", "b.py", "c.py"], "## ADDED\n- Added unified DurableLogbook.")
    assert delta["valid"] is True

    class _FailingVaultService:
        def __init__(self, **_kwargs: Any) -> None:
            pass

        def search_index(self, _index_id: str, _query: str, limit: int = 10) -> dict[str, Any]:
            raise RuntimeError("boom-vault")

    fake_mod = types.SimpleNamespace(VaultMountService=_FailingVaultService)
    import importlib

    orig_import = importlib.import_module
    monkeypatch.setattr(
        importlib,
        "import_module",
        lambda name, package=None: fake_mod if name == "tqr.vaults.service" else orig_import(name, package),
    )
    err_res = search_factory_vault("needle")
    assert err_res["mounted"] is False
    assert err_res["status"] == "error"
    assert "boom-vault" in err_res["error"]


def test_v240_workspace_fsm_skill_chains_and_palace_tunnel() -> None:
    from tqr_domain_software_factory import (
        FORGE_RELEASE_FSM_STATES,
        OFS_FSM_STATES,
        WorkspaceTargetSpec,
        validate_workspace_target,
        verify_conveyor_fsm_statefuzz,
    )
    from tqr_domain_software_factory.plugin import _tool_sf_forge_kanban

    spec = WorkspaceTargetSpec(
        workspace_id="ws-sf-01",
        repo_slug="software_factory",
        repo_path="tqr-packs/public/software_factory",
        track="oss",
        isolation_mode="worktree",
        ofs_manifest="factory.yaml",
        local_only=False,
        federated_store="sqlite://local/forge.db",
    )
    val_ok = validate_workspace_target(spec)
    assert val_ok["valid"] is True
    assert val_ok["errors"] == []

    val_bad = validate_workspace_target(
        {
            "workspace_id": "",
            "repo_slug": "bad",
            "repo_path": "../escape",
            "track": "invalid-track",
            "isolation_mode": "unknown",
            "local_only": True,
            "federated_store": "https://remote.example.com",
        }
    )
    assert val_bad["valid"] is False
    assert len(val_bad["errors"]) >= 4

    fsm_res = verify_conveyor_fsm_statefuzz()
    assert fsm_res["valid"] is True
    assert fsm_res["ofs_conveyor_fsm"]["total_states"] == len(OFS_FSM_STATES) == 8
    assert fsm_res["forge_release_fsm"]["total_states"] == len(FORGE_RELEASE_FSM_STATES) == 14
    assert fsm_res["ofs_conveyor_fsm"]["unreachable_states"] == []
    assert fsm_res["forge_release_fsm"]["unreachable_states"] == []

    fsm_fallback = verify_conveyor_fsm_statefuzz(force_fallback=True)
    assert fsm_fallback["valid"] is True
    assert fsm_fallback["ofs_conveyor_fsm"]["backend"] == "stdlib"

    kb_ws = _tool_sf_forge_kanban({"action": "register_workspace", "target": spec.to_dict()})
    assert kb_ws["status"] == "ok"
    assert kb_ws["valid"] is True

    kb_fsm = _tool_sf_forge_kanban({"action": "verify_conveyor_fsm"})
    assert kb_fsm["status"] == "ok"
    assert kb_fsm["valid"] is True

    plugin = SoftwareFactoryPackPlugin()
    tools = {t["name"]: t for t in plugin.register_mcp_tools()}
    assert len(tools["sf_forge_kanban"]["description"]) <= 90

    chains = {c["chain_id"]: c for c in plugin.register_skill_chains()}
    assert "forge-conveyor-statefuzz-internal" in chains
    assert "forge-release-dossier-public" in chains
    pub_chain = chains["forge-release-dossier-public"]
    assert pub_chain["eloquence_gate"] is True
    assert pub_chain["skills"][-2:] == ["rostra-debate", "eloquence-plain-language-ia"]

    tunnel_ids = {t["id"] for t in SOFTWARE_FACTORY_PALACE_TUNNELS}
    assert "tunnel_software_factory_okf_git_cortex_fleet_memory" in tunnel_ids

    import argparse

    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd")
    plugin.register_cli_commands(sub)
    args = parser.parse_args(["factory", "fsm-check", "--json"])
    assert hasattr(args, "func")

    from fastapi import FastAPI
    from fastapi.testclient import TestClient

    app = FastAPI()
    for prefix, router in plugin.register_fastapi_routers():
        app.include_router(router, prefix=f"/api/v1/packs/{prefix}")
    client = TestClient(app)

    ws_http = client.post("/api/v1/packs/software-factory/workspaces/validate", json=spec.to_dict())
    assert ws_http.status_code == 200
    assert ws_http.json()["valid"] is True

    fsm_http = client.get("/api/v1/packs/software-factory/conveyor/fsm")
    assert fsm_http.status_code == 200
    assert fsm_http.json()["valid"] is True
