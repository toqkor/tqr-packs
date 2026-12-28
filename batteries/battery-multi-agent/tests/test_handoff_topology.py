"""Unit, MCP, FastAPI, and CLI tests for v2.4.0 handoff-tax and role-boundary auditing."""

from __future__ import annotations

import argparse
import asyncio
import importlib.metadata
import json
import sys
from dataclasses import replace
from pathlib import Path
from typing import Any
from unittest import mock

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
UMBRELLA_ROOT = REPO_ROOT.parents[2]
CORE_SRC = UMBRELLA_ROOT / "tqr-core" / "src"

for candidate in (SRC_DIR, CORE_SRC):
    if candidate.is_dir() and str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

from tqr.config import load_config  # noqa: E402
from tqr.mcp.server import create_mcp_server  # noqa: E402
from tqr.protocols.okf import validate_okf_document  # noqa: E402
from tqr.sdk.registry import PackRegistry  # noqa: E402

from tqr_battery_multi_agent import (  # noqa: E402
    BatteryMultiAgentPlugin,
    HandoffJustification,
    audit_handoff_topology,
)
from tqr_battery_multi_agent.plugin import _handle_mcp_team_fleet  # noqa: E402

try:
    import httpx as _httpx  # noqa: F401
    from fastapi.testclient import TestClient as _TestClient
    from tqr.server.app import create_app as _create_app

    HAS_FASTAPI = True
except ImportError:
    _TestClient = None  # type: ignore[assignment]
    _create_app = None  # type: ignore[assignment]
    HAS_FASTAPI = False


def test_handoff_justification_enum_values() -> None:
    assert HandoffJustification.PARALLEL_DISJOINT_SLICE == "parallel_disjoint_slice"
    assert HandoffJustification.PERMISSION_BOUNDARY == "permission_boundary"
    assert HandoffJustification.INDEPENDENT_VERIFICATION == "independent_verification"
    assert HandoffJustification.UNJUSTIFIED_ROLE_SILO == "unjustified_role_silo"


def test_single_generalist_and_empty_topologies() -> None:
    empty_res = audit_handoff_topology([])
    assert empty_res["valid"] is True
    assert empty_res["recommended_mode"] == "single_generalist_with_playbook"
    assert empty_res["handoff_tax"]["sequential_handoffs"] == 0
    assert empty_res["handoff_tax"]["context_retention"] == pytest.approx(1.0)
    assert empty_res["handoff_tax"]["latency_overhead_ms"] == pytest.approx(0.0)

    solo_res = audit_handoff_topology(
        [
            {"step_id": "discover", "role": "generalist", "agent_id": "gen-1", "wave": 0},
            {
                "step_id": "implement",
                "role": "generalist",
                "agent_id": "gen-1",
                "wave": 1,
                "write_set": ["src/app.py"],
            },
        ]
    )
    assert solo_res["valid"] is True
    assert solo_res["recommended_mode"] == "single_generalist_with_playbook"
    assert solo_res["handoff_tax"]["sequential_handoffs"] == 0
    assert solo_res["unjustified_hops"] == []


def test_conway_virtual_employee_handoff_detected() -> None:
    steps = [
        {
            "step_id": "plan",
            "role": "planner",
            "agent_id": "agent-planner",
            "wave": 0,
            "write_set": ["docs/plan.md"],
            "permission_scope": "workspace",
        },
        {
            "step_id": "code",
            "role": "coder",
            "agent_id": "agent-coder",
            "wave": 1,
            "write_set": ["src/feature.py"],
            "permission_scope": "workspace",
        },
        {
            "step_id": "qa-fix",
            "role": "tester",
            "agent_id": "agent-tester",
            "wave": 2,
            "write_set": ["tests/test_feature.py"],
            "permission_scope": "workspace",
        },
    ]
    res = audit_handoff_topology(steps)
    assert res["valid"] is False
    assert "CONWAY_VIRTUAL_EMPLOYEE_HANDOFF" in res["flags"]
    assert res["recommended_mode"] == "single_generalist_with_playbook"
    assert len(res["unjustified_hops"]) == 2
    assert res["handoff_tax"]["sequential_handoffs"] == 2
    assert res["handoff_tax"]["context_retention"] == pytest.approx(0.88**2)
    assert res["handoff_tax"]["latency_overhead_ms"] == pytest.approx(3600.0)


def test_justified_multi_agent_patterns() -> None:
    # 1. Generalist + independent READ_ONLY verifier
    gen_qa = audit_handoff_topology(
        [
            {
                "step_id": "impl",
                "role": "generalist",
                "agent_id": "gen-1",
                "wave": 0,
                "write_set": ["src/mod.py"],
                "permission_scope": "workspace",
            },
            {
                "step_id": "verify",
                "role": "verifier",
                "agent_id": "qa-ro",
                "wave": 1,
                "read_set": ["src/mod.py"],
                "permission_scope": "workspace",
                "read_only": True,
                "justification": "independent_verification",
            },
        ]
    )
    assert gen_qa["valid"] is True
    assert gen_qa["unjustified_hops"] == []
    assert gen_qa["recommended_mode"] == "justified_multi_agent"
    assert gen_qa["handoff_tax"]["sequential_handoffs"] == 1
    assert gen_qa["handoff_tax"]["context_retention"] == pytest.approx(0.88)

    # 2. Parallel disjoint slices + fan-in integration
    fan_in = audit_handoff_topology(
        [
            {
                "step_id": "slice-a",
                "agent_id": "worker-a",
                "wave": 0,
                "write_set": ["src/a.py"],
                "permission_scope": "workspace",
            },
            {
                "step_id": "slice-b",
                "agent_id": "worker-b",
                "wave": 0,
                "write_set": ["src/b.py"],
                "permission_scope": "workspace",
            },
            {
                "step_id": "integrate",
                "agent_id": "integrator",
                "wave": 1,
                "write_set": ["src/index.py"],
                "read_set": ["src/a.py", "src/b.py"],
                "permission_scope": "workspace",
            },
        ]
    )
    assert fan_in["valid"] is True
    assert fan_in["bernstein"]["disjoint"] is True
    assert fan_in["unjustified_hops"] == []
    assert fan_in["recommended_mode"] == "justified_multi_agent"

    # 3. Distinct permission_scope boundary
    perm = audit_handoff_topology(
        [
            {
                "step_id": "build",
                "agent_id": "builder",
                "wave": 0,
                "write_set": ["dist/pkg.whl"],
                "permission_scope": "build-sandbox",
            },
            {
                "step_id": "release",
                "agent_id": "release-bot",
                "wave": 1,
                "write_set": ["release/manifest.json"],
                "permission_scope": "prod-signing",
                "justification": "permission_boundary",
            },
        ]
    )
    assert perm["valid"] is True
    assert perm["unjustified_hops"] == []
    assert perm["recommended_mode"] == "justified_multi_agent"


def test_bernstein_conflict_and_validation_errors() -> None:
    conflict_res = audit_handoff_topology(
        [
            {"step_id": "w1", "agent_id": "a", "wave": 0, "write_set": ["src/shared/"]},
            {"step_id": "w2", "agent_id": "b", "wave": 0, "write_set": ["src/shared/x.py"]},
        ]
    )
    assert conflict_res["valid"] is False
    assert conflict_res["bernstein"]["disjoint"] is False
    assert "BERNSTEIN_WRITE_CONFLICT" in conflict_res["flags"]
    assert conflict_res["recommended_mode"] == "single_generalist_with_playbook"

    explicit_silo = audit_handoff_topology(
        [
            {"step_id": "s1", "agent_id": "a", "wave": 0, "permission_scope": "scope-1"},
            {
                "step_id": "s2",
                "agent_id": "b",
                "wave": 1,
                "permission_scope": "scope-2",
                "justification": "unjustified_role_silo",
            },
        ]
    )
    assert explicit_silo["valid"] is False
    assert "CONWAY_VIRTUAL_EMPLOYEE_HANDOFF" in explicit_silo["flags"]

    with pytest.raises(ValueError):
        audit_handoff_topology([], context_loss_per_hop=1.5)
    with pytest.raises(ValueError):
        audit_handoff_topology([], latency_ms_per_hop=-10.0)


def test_mcp_and_cli_handoff_topology(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    cfg = replace(
        load_config(config_dir=tmp_path / "config"),
        packs_search_paths=[REPO_ROOT],
        enabled_batteries=["battery-multi-agent"],
    )
    registry = PackRegistry.discover(cfg)
    assert registry.load_errors == []

    mcp = create_mcp_server(config=cfg, registry=registry)
    good_resp: Any = asyncio.run(
        mcp.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 21,
                "method": "tools/call",
                "params": {
                    "name": "battery_multi_agent_check",
                    "arguments": {
                        "handoff_steps": [
                            {"step_id": "impl", "agent_id": "dev", "wave": 0, "write_set": ["src/a.py"]},
                            {"step_id": "qa", "agent_id": "qa", "wave": 1, "read_only": True},
                        ]
                    },
                },
            }
        )
    )
    assert good_resp["result"]["isError"] is False
    assert good_resp["result"]["structuredContent"]["valid"] is True
    assert good_resp["result"]["structuredContent"]["handoff_topology"]["recommended_mode"] == "justified_multi_agent"

    bad_resp: Any = asyncio.run(
        mcp.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 22,
                "method": "tools/call",
                "params": {
                    "name": "battery_multi_agent_check",
                    "arguments": {
                        "handoff_steps": [
                            {"step_id": "plan", "agent_id": "p", "wave": 0, "permission_scope": "same"},
                            {"step_id": "code", "agent_id": "c", "wave": 1, "permission_scope": "same"},
                        ]
                    },
                },
            }
        )
    )
    assert bad_resp["result"]["isError"] is False
    assert bad_resp["result"]["structuredContent"]["valid"] is False
    assert "CONWAY_VIRTUAL_EMPLOYEE_HANDOFF" in bad_resp["result"]["structuredContent"]["handoff_topology"]["flags"]

    fl_resp = _handle_mcp_team_fleet(
        {
            "action": "audit_topology",
            "steps": [
                {"step_id": "plan", "agent_id": "p", "wave": 0},
                {"step_id": "code", "agent_id": "c", "wave": 1},
            ],
        }
    )
    assert fl_resp["status"] == "ok"
    assert fl_resp["valid"] is False

    # CLI test
    plugin = BatteryMultiAgentPlugin()
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd")
    plugin.register_cli_commands(sub)

    steps_file = tmp_path / "steps.json"
    steps_file.write_text(
        json.dumps(
            [
                {"step_id": "impl", "agent_id": "gen", "wave": 0, "write_set": ["src/x.py"]},
                {"step_id": "qa", "agent_id": "ro-qa", "wave": 1, "read_only": True},
            ]
        ),
        encoding="utf-8",
    )
    parsed = parser.parse_args(["team-fleet", "audit-topology", "--steps-file", str(steps_file), "--json"])
    rc = parsed.func(parsed)
    assert rc == 0
    cli_out = json.loads(capsys.readouterr().out)
    assert cli_out["status"] == "ok"
    assert cli_out["valid"] is True
    assert cli_out["recommended_mode"] == "justified_multi_agent"


@pytest.mark.skipif(not HAS_FASTAPI, reason="fastapi is not installed")
def test_fastapi_topology_audit_route(tmp_path: Path) -> None:
    assert _create_app is not None and _TestClient is not None
    real_ep = importlib.metadata.entry_points

    def _isolated_ep(*args: Any, **kwargs: Any) -> Any:
        if kwargs.get("group") in {"harness.packs.v1", "tqr.packs.v1"}:
            return ()
        return real_ep(*args, **kwargs)

    cfg = replace(
        load_config(config_dir=tmp_path / "config"),
        packs_search_paths=[REPO_ROOT],
        enabled_batteries=["battery-multi-agent"],
    )
    with mock.patch.object(importlib.metadata, "entry_points", side_effect=_isolated_ep):
        registry = PackRegistry.discover(cfg)
        app = _create_app(config=cfg, registry=registry)
        with _TestClient(app) as client:
            resp = client.post(
                "/api/v1/packs/battery-multi-agent/topology/audit",
                json={
                    "steps": [
                        {"step_id": "plan", "agent_id": "p", "wave": 0},
                        {"step_id": "code", "agent_id": "c", "wave": 1},
                    ]
                },
            )
            assert resp.status_code == 200
            body = resp.json()
            assert body["status"] == "ok"
            assert body["valid"] is False
            assert "CONWAY_VIRTUAL_EMPLOYEE_HANDOFF" in body["flags"]


def test_new_rule_and_law3_okf_hygiene() -> None:
    for rel in (
        "rules/handoff-tax-and-role-boundaries.md",
        "skills/parallel-agent-orchestration/SKILL.md",
        "skills/battery-multi-agent/SKILL.md",
    ):
        text = (REPO_ROOT / rel).read_text(encoding="utf-8")
        assert len(text) <= 8000
        assert text.isascii(), f"{rel} must be 7-bit ASCII"
        okf = validate_okf_document(text)
        assert okf.valid is True, f"{rel}: {okf.errors}"
        assert okf.frontmatter.get("status") == "draft"
        assert okf.frontmatter.get("verified") == []

    rule_fm = validate_okf_document(
        (REPO_ROOT / "rules/handoff-tax-and-role-boundaries.md").read_text(encoding="utf-8")
    ).frontmatter
    assert rule_fm.get("trigger") == "model_decision"
    assert isinstance(rule_fm.get("globs"), str) and len(rule_fm["globs"].strip()) >= 1
