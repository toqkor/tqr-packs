"""Pytest suite for battery-enterprise-hub."""

from __future__ import annotations

import asyncio
import dataclasses
import importlib.util
import sys
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))
if importlib.util.find_spec("tqr") is None:
    CORE_SRC = REPO_ROOT.parents[2] / "tqr-core" / "src"
    if CORE_SRC.is_dir() and str(CORE_SRC) not in sys.path:
        sys.path.insert(0, str(CORE_SRC))

from tqr.config import load_config  # noqa: E402
from tqr.mcp.server import create_mcp_server  # noqa: E402
from tqr.protocols.okf import validate_okf_document  # noqa: E402
from tqr.sdk.pack_manifest import load_pack_manifest  # noqa: E402
from tqr.sdk.registry import PackRegistry  # noqa: E402
from tqr.server.app import create_app  # noqa: E402
from tqr.server.workbench_ui import collect_workbench_views  # noqa: E402

from tqr_battery_enterprise_hub import (  # noqa: E402
    EnterpriseHubBatteryPlugin,
    validate_council_signoff,
)


def test_manifest_and_okf_skill() -> None:
    info = load_pack_manifest(REPO_ROOT / "pack.toml")
    assert info.name == "battery-enterprise-hub"
    assert info.tier == "battery"
    assert info.protocol == "harness-pack/v1.1"
    assert info.allow_public_release is True
    assert info.max_hook_chars <= 8000

    for doc_rel in (
        "SKILL.md",
        "skills/battery-enterprise-hub/SKILL.md",
        "rules/battery-enterprise-hub.md",
        "ccm/README.md",
    ):
        okf = validate_okf_document((REPO_ROOT / doc_rel).read_text(encoding="utf-8"))
        assert okf.valid is True, f"{doc_rel}: {okf.errors}"
        assert okf.frontmatter.get("status") != "stable"

    rule_fm = validate_okf_document(
        (REPO_ROOT / "rules/battery-enterprise-hub.md").read_text(encoding="utf-8")
    ).frontmatter
    assert rule_fm.get("trigger") == "model_decision"
    assert isinstance(rule_fm.get("globs"), str) and len(rule_fm["globs"].strip()) >= 1
    assert bool(rule_fm.get("description"))


def test_pack_registry_workbench_fastapi_routes_and_mcp() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        cfg_dir = Path(tmp) / "config"
        cfg = dataclasses.replace(
            load_config(config_dir=cfg_dir),
            packs_search_paths=[REPO_ROOT],
            enabled_batteries=["battery-enterprise-hub"],
        )
        registry = PackRegistry.discover(cfg)
        assert registry.load_errors == []
        assert registry.get_pack("battery-enterprise-hub") is not None

        # Verify distinct pack view coexists cleanly alongside core's enterprise-hub tab.
        views = collect_workbench_views(cfg, registry)
        view_map = {v.id: v for v in views}
        assert "enterprise-hub" in view_map
        assert "pack-enterprise-hub-board" in view_map
        assert view_map["pack-enterprise-hub-board"].route == "#view=pack-enterprise-hub-board"
        assert (
            view_map["pack-enterprise-hub-board"].endpoint
            == "/api/v1/packs/battery-enterprise-hub/status"
        )

        app = create_app(config=cfg, registry=registry)
        client = TestClient(app)

        resp_status = client.get("/api/v1/packs/battery-enterprise-hub/status")
        assert resp_status.status_code == 200
        assert resp_status.json()["boards_count"] == 2
        assert resp_status.json()["councils_count"] == 2

        resp_boards = client.get("/api/v1/packs/battery-enterprise-hub/boards")
        assert resp_boards.status_code == 200
        assert resp_boards.json()["total"] == 2

        resp_councils = client.get("/api/v1/packs/battery-enterprise-hub/councils")
        assert resp_councils.status_code == 200
        assert resp_councils.json()["total"] == 2

        resp_inbox = client.get("/api/v1/packs/battery-enterprise-hub/inbox")
        assert resp_inbox.status_code == 200
        assert resp_inbox.json()["pending_count"] == 1

        resp_wf = client.get("/api/v1/packs/battery-enterprise-hub/workforce")
        assert resp_wf.status_code == 200
        assert resp_wf.json()["total_pods"] == 6
        assert resp_wf.json()["total_agent_capacity"] == 156

        resp_pods = client.get("/api/v1/packs/battery-enterprise-hub/pods")
        assert resp_pods.status_code == 200
        assert len(resp_pods.json()["pods"]) == 6

        resp_kb = client.get("/api/v1/packs/battery-enterprise-hub/kanban")
        assert resp_kb.status_code == 200
        assert resp_kb.json()["workforce_agent_capacity"] == 156

        assert "pack-enterprise-workforce-hub" in view_map

        mcp = create_mcp_server(config=cfg, registry=registry)
        assert "battery_enterprise_hub_status" in mcp.tool_names()
        mcp_resp = asyncio.run(
            mcp.handle_jsonrpc(
                {
                    "jsonrpc": "2.0",
                    "id": 61,
                    "method": "tools/call",
                    "params": {
                        "name": "battery_enterprise_hub_status",
                        "arguments": {"section": "councils"},
                    },
                }
            )
        )
        assert isinstance(mcp_resp, dict)
        assert mcp_resp["result"]["isError"] is False
        assert len(mcp_resp["result"]["structuredContent"]["councils"]) == 2


def test_author_verifier_signoff_and_assets_ceiling() -> None:
    self_approve = validate_council_signoff("agent:builder", "agent:builder", "approved")
    assert self_approve["valid"] is False

    bad_decision = validate_council_signoff("agent:builder", "agent:qa", "ship_it")
    assert bad_decision["valid"] is False

    valid = validate_council_signoff("agent:builder", "agent:qa", "approved")
    assert valid["valid"] is True

    plugin = EnterpriseHubBatteryPlugin()
    views = plugin.register_workbench_views()
    assert len(views) == 3
    assert views[0]["id"] == "enterprise-hub"
    assert views[0]["route"] == "#view=enterprise-hub"
    assert views[0]["endpoint"] == "/api/v1/os/overview"
    assert views[0]["pack"] == "battery-enterprise-hub"
    assert views[0]["order"] == 30
    assert {v["id"] for v in views} == {
        "enterprise-hub",
        "pack-enterprise-hub-board",
        "pack-enterprise-workforce-hub",
    }

    assets = plugin.register_host_assets()
    assert assets["pack"] == "battery-enterprise-hub"
    assert "battery" not in assets
    for key in ("skills", "rules", "agents", "workflows", "hooks"):
        assert isinstance(assets[key], list)

    lines = plugin.register_factory_lines()
    assert lines[0]["line_id"] == "battery-enterprise-hub-line"
    assert lines[0]["pack"] == "battery-enterprise-hub"
    assert lines[0]["factory_spec"] == "factory.yaml"

    for rel in ("skills/battery-enterprise-hub/SKILL.md", "rules/battery-enterprise-hub.md"):
        content = (REPO_ROOT / rel).read_text(encoding="utf-8")
        assert 0 < len(content) <= 8000


def test_68_enterprise_agents_skill_chains_and_rules() -> None:
    plugin = EnterpriseHubBatteryPlugin()
    agents = plugin.register_agents()
    assert len(agents) == 68
    agent_ids = [str(a["agent_id"]) for a in agents]
    assert len(set(agent_ids)) == 68
    assert all(aid.startswith("corp-") for aid in agent_ids)
    for required_safe in (
        "corp-domain-analyst",
        "corp-ideation-designer",
        "corp-ideation-manager",
        "corp-vp-knowledge-docs",
    ):
        assert required_safe in agent_ids

    assets = plugin.register_host_assets()
    assert len(assets["agents"]) == 68
    assert len(assets["rules"]) == 3

    for agent_rel in assets["agents"]:
        agent_path = REPO_ROOT / agent_rel
        assert agent_path.is_file(), f"Missing enterprise agent file: {agent_rel}"
        text = agent_path.read_text(encoding="utf-8")
        assert 0 < len(text) <= 8000
        okf = validate_okf_document(text)
        assert okf.valid is True, f"{agent_rel}: {okf.errors}"
        assert okf.frontmatter.get("status") == "draft"
        assert okf.frontmatter.get("verified") == []
        for field in ("name", "role", "pack", "model_tier", "read_only", "tools", "skills"):
            assert field in okf.frontmatter, f"{agent_rel} missing {field}"

    for rule_rel in assets["rules"]:
        rule_path = REPO_ROOT / rule_rel
        assert rule_path.is_file()
        okf = validate_okf_document(rule_path.read_text(encoding="utf-8"))
        assert okf.valid is True, f"{rule_rel}: {okf.errors}"
        assert okf.frontmatter.get("trigger") == "model_decision"
        assert isinstance(okf.frontmatter.get("globs"), str) and len(okf.frontmatter["globs"].strip()) >= 1

    chains = plugin.register_skill_chains()
    assert len(chains) == 4
    for chain in chains:
        assert chain["eloquence_gate"] is True
        skills = chain["skills"]
        assert skills[-2] == "rostra-debate"
        assert str(skills[-1]).startswith("eloquence-")

    topology = plugin.register_org_topology()
    assert len(topology) == 1
    assert topology[0]["max_span_of_control"] <= 7
