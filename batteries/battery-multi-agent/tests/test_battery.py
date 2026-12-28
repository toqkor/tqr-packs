"""Automated test suite for battery-multi-agent (harness-pack/v1)."""

from __future__ import annotations

import asyncio
import json
import sys
import tomllib
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
UMBRELLA_ROOT = REPO_ROOT.parents[2]
CORE_SRC = UMBRELLA_ROOT / "tqr-core" / "src"
SCHEMA_PATH = UMBRELLA_ROOT / "tqr-genesis" / "schemas" / "pack_manifest.schema.json"

for candidate in (SRC_DIR, CORE_SRC):
    if candidate.is_dir() and str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

from tqr.config import load_config  # noqa: E402
from tqr.mcp.server import create_mcp_server  # noqa: E402
from tqr.protocols.okf import validate_okf_document  # noqa: E402
from tqr.sdk.bridges import PackBridgeHub  # noqa: E402
from tqr.sdk.pack_manifest import load_pack_manifest  # noqa: E402
from tqr.sdk.registry import PackRegistry  # noqa: E402

from tqr_battery_multi_agent.plugin import (  # noqa: E402
    BatteryMultiAgentPlugin,
    detect_write_set_conflicts,
    validate_yaml_summary_contract,
    verify_author_verifier_separation,
)


def test_pack_manifest_and_schema() -> None:
    manifest_path = REPO_ROOT / "pack.toml"
    info = load_pack_manifest(manifest_path)
    assert info.name == "battery-multi-agent"
    assert info.tier == "battery"
    assert info.protocol == "harness-pack/v1.1"
    assert info.private_quarantined is False
    assert info.allow_public_release is True
    assert info.max_hook_chars == 8000

    if SCHEMA_PATH.is_file():
        jsonschema = pytest.importorskip("jsonschema")
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        manifest_data = tomllib.loads(manifest_path.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator(schema).validate(manifest_data)


def test_pack_registry_discovery_and_mcp_tool(tmp_path: Path) -> None:
    cfg = replace(
        load_config(config_dir=tmp_path / "config"),
        packs_search_paths=[REPO_ROOT],
        enabled_batteries=["battery-multi-agent"],
    )
    registry = PackRegistry.discover(cfg)
    assert registry.load_errors == []

    hub = PackBridgeHub(registry)
    assert any(tool["name"] == "battery_multi_agent_check" for tool in hub.mcp_tools())

    mcp = create_mcp_server(config=cfg, registry=registry)
    response: Any = asyncio.run(
        mcp.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 5,
                "method": "tools/call",
                "params": {
                    "name": "battery_multi_agent_check",
                    "arguments": {
                        "assignments": [
                            {"agent": "a", "wave": 0, "write_set": ["src/a.py"]},
                            {"agent": "b", "wave": 0, "write_set": ["src/b.py"]},
                        ],
                        "author": "agent:a",
                        "verifier": "agent:qa",
                    },
                },
            }
        )
    )
    assert isinstance(response, dict)
    assert response["result"]["isError"] is False
    assert response["result"]["structuredContent"]["valid"] is True


def test_bernstein_conflicts_and_separation_failures() -> None:
    overlap = detect_write_set_conflicts(
        [
            {"agent": "a", "wave": 1, "write_set": ["src/core/"], "read_set": []},
            {"agent": "b", "wave": 1, "write_set": ["src/core/util.py"], "read_set": []},
        ]
    )
    assert overlap["disjoint"] is False
    assert overlap["conflicts"][0]["conflict_type"] == "write_write"

    wr_overlap = detect_write_set_conflicts(
        [
            {"agent": "writer", "wave": 1, "write_set": ["docs/spec.md"], "read_set": []},
            {"agent": "reader", "wave": 1, "write_set": [], "read_set": ["docs/"]},
        ]
    )
    assert wr_overlap["disjoint"] is False
    assert wr_overlap["conflicts"][0]["conflict_type"] in {"write_read", "read_write"}

    self_check = verify_author_verifier_separation("Builder-1", "builder-1")
    assert self_check["valid"] is False
    assert "self_verification_forbidden" in self_check["errors"]


def test_yaml_summary_contract_validation() -> None:
    bad_summary = (
        "task_id: T-9\n"
        "author: worker-x\n"
        "verifier: worker-x\n"
        "status: unknown_state\n"
        "files_changed: [src/a.py]\n"
    )
    res = validate_yaml_summary_contract(bad_summary)
    assert res["valid"] is False
    assert "invalid_status:unknown_state" in res["errors"]
    assert "separation:self_verification_forbidden" in res["errors"]


def test_host_assets_budget_and_okf_frontmatter() -> None:
    plugin = BatteryMultiAgentPlugin()
    assets = plugin.register_host_assets()
    assert assets["pack"] == "battery-multi-agent"
    assert "battery" not in assets
    for key in ("skills", "rules", "agents", "workflows", "hooks"):
        assert isinstance(assets[key], list)
    for rel in [*assets["skills"], *assets["rules"]]:
        asset_path = REPO_ROOT / rel
        assert asset_path.is_file()
        assert len(asset_path.read_text(encoding="utf-8")) <= 8000

    lines = plugin.register_factory_lines()
    assert lines[0]["line_id"] == "battery-multi-agent-line"
    assert lines[0]["pack"] == "battery-multi-agent"
    assert lines[0]["factory_spec"] == "factory.yaml"

    for doc_rel in (
        "SKILL.md",
        "skills/battery-multi-agent/SKILL.md",
        "rules/battery-multi-agent.md",
        "ccm/README.md",
    ):
        parsed = validate_okf_document((REPO_ROOT / doc_rel).read_text(encoding="utf-8"))
        assert parsed.valid is True, f"{doc_rel}: {parsed.errors}"
        assert parsed.frontmatter.get("verified") == []
        assert parsed.frontmatter.get("status") != "stable"

    rule_fm = validate_okf_document(
        (REPO_ROOT / "rules/battery-multi-agent.md").read_text(encoding="utf-8")
    ).frontmatter
    assert rule_fm.get("trigger") == "model_decision"
    assert isinstance(rule_fm.get("globs"), str) and len(rule_fm["globs"].strip()) >= 1
    assert bool(rule_fm.get("description"))


def test_50_specialist_agents_skill_chains_and_rules() -> None:
    plugin = BatteryMultiAgentPlugin()
    agents = plugin.register_agents()
    assert len(agents) == 54
    agent_ids = [str(a["agent_id"]) for a in agents]
    assert len(set(agent_ids)) == 54
    for expected_id in (
        "apex-champion",
        "contradiction-inventor",
        "code-skeptic",
        "dialectical-arbiter",
        "eloquence-rhetor",
        "goldfish-critic",
        "knowledge-encyclopedist",
        "robust-design-taguchi-engineer",
        "architect",
        "code-simplifier",
        "harness-auditor",
        "test-engineer",
    ):
        assert expected_id in agent_ids

    assets = plugin.register_host_assets()
    assert len(assets["agents"]) == 54
    assert len(assets["rules"]) == 4

    for agent_rel in assets["agents"]:
        agent_path = REPO_ROOT / agent_rel
        assert agent_path.is_file(), f"Missing specialist agent file: {agent_rel}"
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
    gated = [c for c in chains if c.get("eloquence_gate") is True]
    assert len(gated) == 2
    for chain in gated:
        skills = chain["skills"]
        assert skills[-2] == "rostra-debate"
        assert str(skills[-1]).startswith("eloquence-")


def test_v250_tripwire_supervisor_adversarial_and_isolation() -> None:
    from tqr_battery_multi_agent import (
        build_adversarial_review_and_rescue,
        classify_workspace_isolation_tier,
        evaluate_parallel_tripwire_guardrails,
        plan_edge_supervisor_handoff,
    )

    tw = evaluate_parallel_tripwire_guardrails(
        [
            {"name": "pii", "tripwire_triggered": False, "latency_ms": 40},
            {"name": "injection", "tripwire_triggered": True, "latency_ms": 55, "reason": "prompt override"},
        ]
    )
    assert tw["passed"] is False
    assert tw["cancel_primary_task"] is True
    assert tw["latency_saved_ms"] == 40.0

    edge_ok = plan_edge_supervisor_handoff({"edge_confidence": 0.92})
    assert edge_ok["route"] == "edge_direct"
    edge_esc = plan_edge_supervisor_handoff({"requires_tool_call": True, "allowed_tools": ["order_lookup"]})
    assert edge_esc["route"] == "supervisor_escalation"
    assert edge_esc["supervisor_packet"] is not None

    adv_bad = build_adversarial_review_and_rescue(
        {"mode": "adversarial_review", "author_id": "a1", "reviewer_id": "a1"}
    )
    assert adv_bad["valid"] is False
    adv_ok = build_adversarial_review_and_rescue(
        {
            "mode": "adversarial_review",
            "author_id": "author-agent",
            "reviewer_id": "reviewer-agent",
            "author_model": "model-alpha",
            "reviewer_model": "model-beta",
        }
    )
    assert adv_ok["valid"] is True
    assert adv_ok["cross_model_diversity"] is True

    iso_bad = classify_workspace_isolation_tier(
        {"runs_untrusted_code": True, "handles_secrets": True, "requested_tier": "tier_1_git_worktree"}
    )
    assert iso_bad["required_tier"] == "tier_3_microvm_ephemeral"
    assert iso_bad["compliant"] is False

