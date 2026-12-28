"""Tests for Formula v2 compilation, Automation Orders, Bounded Convergence, and v2.4.0 wiring."""

from __future__ import annotations

import dataclasses
import json
from argparse import ArgumentParser
from pathlib import Path

from fastapi.testclient import TestClient
from tqr.config import load_config
from tqr.sdk.registry import PackRegistry
from tqr.server.app import create_app

from tqr_battery_factory_flows import (
    BATTERY_VERSION,
    ConvergencePolicy,
    FactoryFlowsBatteryPlugin,
    FormulaStepSpec,
    OrderSpec,
    OrderTriggerKind,
    compile_formula_v2_graph,
    evaluate_convergence_step,
    evaluate_order_dispatch,
    verify_formula_fsm_statefuzz,
)


def test_battery_version_is_250() -> None:
    assert BATTERY_VERSION == "2.5.0"


def test_compile_formula_v2_graph_waves_and_fsm() -> None:
    steps = [
        FormulaStepSpec(
            step_id="step_a",
            title="Parse schema",
            write_set=("src/a.py",),
            read_set=("docs/spec.md",),
            pool_archetype="worker",
            skill_chain="factory-conveyor-gate-internal",
            max_retries=1,
            check_gate="pytest",
        ),
        FormulaStepSpec(
            step_id="step_b",
            title="Parse CLI",
            write_set=("src/b.py",),
            read_set=("docs/spec.md",),
            pool_archetype="worker",
            max_retries=0,
        ),
        FormulaStepSpec(
            step_id="step_c",
            title="Verify integration",
            needs=("step_a", "step_b"),
            write_set=("tests/test_ab.py",),
            read_set=("src/a.py", "src/b.py"),
            pool_archetype="verifier",
            max_retries=2,
            check_gate="ruff",
        ),
    ]
    graph = compile_formula_v2_graph("release_formula", steps)
    assert graph["valid"] is True
    assert graph["cycle_detected"] is False
    assert graph["wave_count"] == 2
    assert graph["bernstein_disjoint"] is True
    assert graph["fsm_verification"]["valid"] is True
    kinds = {n["kind"] for n in graph["nodes"]}
    assert {"scope_check", "fan_out", "work", "check", "retry", "tally", "drain"} <= kinds


def test_compile_formula_v2_graph_detects_cycle_and_bernstein_conflict() -> None:
    cyclic = [
        {"step_id": "a", "title": "A", "needs": ["b"]},
        {"step_id": "b", "title": "B", "needs": ["a"]},
    ]
    cyc_res = compile_formula_v2_graph("cyclic", cyclic)
    assert cyc_res["valid"] is False
    assert cyc_res["cycle_detected"] is True

    conflicting = [
        {"step_id": "w1", "title": "W1", "write_set": ["src/shared.py"]},
        {"step_id": "w2", "title": "W2", "read_set": ["src/shared.py"]},
    ]
    conf_res = compile_formula_v2_graph("conflict", conflicting)
    assert conf_res["valid"] is False
    assert conf_res["bernstein_disjoint"] is False
    assert len(conf_res["bernstein_conflicts"]) == 1


def test_verify_formula_fsm_statefuzz_fallback() -> None:
    res = verify_formula_fsm_statefuzz(
        ["scope", "work", "drain"],
        [["scope", "work"], ["work", "drain"]],
        "scope",
        force_fallback=True,
    )
    assert res["valid"] is True
    assert res["backend"] == "stdlib"


def test_evaluate_order_dispatch_rules() -> None:
    one_way = OrderSpec(
        order_id="ord-1",
        formula_id="f-1",
        trigger_kind=OrderTriggerKind.EVENT,
        event_match="release.tagged",
        door_type="ONE_WAY_DOOR",
    )
    blocked = evaluate_order_dispatch(one_way, now_ts=100.0, event_type="release.tagged")
    assert blocked["dispatch"] is False
    assert blocked["reason"] == "one_way_door_blocked"

    cond_order = OrderSpec(
        order_id="ord-2",
        formula_id="f-2",
        trigger_kind=OrderTriggerKind.CONDITION,
        cooldown_seconds=60,
        condition_expr="tests_passed == True",
        door_type="TWO_WAY_DOOR",
    )
    cool = evaluate_order_dispatch(
        cond_order,
        now_ts=120.0,
        last_fired_at=100.0,
        context={"tests_passed": True},
    )
    assert cool["dispatch"] is False
    assert cool["reason"] == "cooldown_active"

    ok = evaluate_order_dispatch(
        cond_order,
        now_ts=200.0,
        last_fired_at=100.0,
        context={"tests_passed": True},
    )
    assert ok["dispatch"] is True
    assert ok["reason"] == "dispatched"


def test_evaluate_convergence_step_verdicts() -> None:
    pol = ConvergencePolicy(max_iterations=5, max_stall_turns=3, circuit_breaker_strikes=3)
    assert (
        evaluate_convergence_step(
            pol,
            iteration=1,
            gate_passed=True,
            progress_delta=1.0,
            consecutive_failures=0,
        )["verdict"]
        == "converged"
    )
    assert (
        evaluate_convergence_step(
            pol,
            iteration=2,
            gate_passed=False,
            progress_delta=0.5,
            consecutive_failures=1,
        )["verdict"]
        == "retry_refine"
    )
    assert (
        evaluate_convergence_step(
            pol,
            iteration=3,
            gate_passed=False,
            progress_delta=0.0,
            consecutive_failures=3,
        )["verdict"]
        == "halt_andon_quarantine"
    )


def test_mcp_routes_cli_and_skill_chain_wiring(tmp_path: Path) -> None:
    plugin = FactoryFlowsBatteryPlugin()
    tools = {t["name"]: t for t in plugin.register_mcp_tools()}
    assert len(tools["factory_meow"]["description"]) <= 90

    chains = {c["chain_id"]: c for c in plugin.register_skill_chains()}
    assert "fleet-formula-conveyor-internal" in chains
    assert chains["fleet-formula-conveyor-internal"]["skills"] == [
        "battery-factory-flows",
        "git-cortex",
        "forge-release-conveyor",
    ]

    parser = ArgumentParser()
    sub = parser.add_subparsers(dest="cmd")
    plugin.register_cli_commands(sub)
    args = parser.parse_args(
        [
            "meow",
            "compile-formula",
            "--formula-id",
            "cli_f",
            "--steps-json",
            json.dumps([{"step_id": "s1", "title": "S1"}]),
            "--json",
        ]
    )
    assert args.meow_action == "compile-formula"

    pack_root = Path(__file__).resolve().parents[1]
    cfg = dataclasses.replace(
        load_config(config_dir=tmp_path / "config"),
        packs_search_paths=[pack_root],
        enabled_batteries=["battery-factory-flows"],
    )
    registry = PackRegistry.discover(cfg)
    app = create_app(config=cfg, registry=registry)
    client = TestClient(app)

    r_f = client.post(
        "/api/v1/packs/battery-factory-flows/formulas/compile",
        json={"formula_id": "api_f", "steps": [{"step_id": "s1", "title": "S1"}]},
    )
    assert r_f.status_code == 200
    assert r_f.json()["graph"]["valid"] is True

    r_o = client.post(
        "/api/v1/packs/battery-factory-flows/orders/evaluate",
        json={"order": {"order_id": "o1", "formula_id": "api_f", "door_type": "ONE_WAY_DOOR"}, "now_ts": 10},
    )
    assert r_o.status_code == 200
    assert r_o.json()["decision"]["dispatch"] is False

    r_c = client.post(
        "/api/v1/packs/battery-factory-flows/convergence/evaluate",
        json={"iteration": 1, "gate_passed": True, "progress_delta": 1.0, "consecutive_failures": 0},
    )
    assert r_c.status_code == 200
    assert r_c.json()["result"]["verdict"] == "converged"
