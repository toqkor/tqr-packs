"""Automated test suite for battery-sdd (harness-pack/v1)."""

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

from tqr_battery_sdd.plugin import (  # noqa: E402
    BatterySddPlugin,
    evaluate_sdd_gate,
    render_sdd_template,
    validate_ears_criterion,
    validate_ears_spec,
)


def test_pack_manifest_and_schema() -> None:
    manifest_path = REPO_ROOT / "pack.toml"
    info = load_pack_manifest(manifest_path)
    assert info.name == "battery-sdd"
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
        enabled_batteries=["battery-sdd"],
    )
    registry = PackRegistry.discover(cfg)
    assert registry.load_errors == []

    mounted = registry.get_pack("battery-sdd")
    assert mounted is not None
    assert mounted.tier == "battery"

    hub = PackBridgeHub(registry)
    assert any(tool["name"] == "battery_sdd_validate_ears" for tool in hub.mcp_tools())
    assert len(hub.host_assets()) >= 1
    lines = hub.factory_lines()
    assert len(lines) >= 1
    sdd_lines = [line for line in lines if line.get("line_id") == "battery-sdd-line"]
    assert len(sdd_lines) == 1
    sdd_line = sdd_lines[0]
    assert sdd_line["pack"] == "battery-sdd"
    assert sdd_line["factory_spec"] == "factory.yaml"
    assert len(sdd_line["stages"]) == 7
    assert sdd_line["archetype"] == "harness-battery-public"

    mcp = create_mcp_server(config=cfg, registry=registry)
    assert "battery_sdd_validate_ears" in mcp.tool_names()

    response: Any = asyncio.run(
        mcp.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {
                    "name": "battery_sdd_validate_ears",
                    "arguments": {
                        "text": "WHEN tests run, THE SYSTEM SHALL report deterministic receipts.",
                        "change_profile": {"new_feature": True},
                    },
                },
            }
        )
    )
    assert isinstance(response, dict)
    assert response["result"]["isError"] is False
    structured = response["result"]["structuredContent"]
    assert structured["valid"] is True
    assert structured["ears"]["pattern"] == "event_driven"
    assert structured["sdd_gate"]["sdd_required"] is True


def test_ears_validation_patterns_and_rejections() -> None:
    batch = validate_ears_spec(
        [
            "THE SYSTEM SHALL enforce UTF-8 encoding.",
            "WHEN a commit lands, THE SYSTEM SHALL verify tests.",
            "WHILE safe_mode holds, THE SYSTEM SHALL block external writes.",
            "WHERE Rust loads, THE SYSTEM SHALL run native Merkle hashing.",
            "IF checksum mismatches, THEN THE SYSTEM SHALL roll back atomically.",
            "WHILE offline, WHEN audit runs, THE SYSTEM SHALL scan local files.",
        ]
    )
    assert batch["valid"] is True
    assert batch["valid_count"] == 6

    bad_modal = validate_ears_criterion("WHEN invoked, THE SYSTEM SHOULD return fast.")
    assert bad_modal["valid"] is False
    assert "missing_shall_clause" in bad_modal["errors"]
    assert "ambiguous_modal_verb" in bad_modal["errors"]

    empty = validate_ears_criterion("   ")
    assert empty["valid"] is False
    assert "empty_criterion" in empty["errors"]


def test_sdd_gate_and_templates() -> None:
    assert evaluate_sdd_gate({"security_boundary": True, "typo_only": True})["sdd_required"] is True
    assert evaluate_sdd_gate({"typo_only": True})["sdd_required"] is False
    assert evaluate_sdd_gate({})["sdd_required"] is True

    for name in ("spec", "plan", "tasks"):
        rendered = render_sdd_template(name, title="Demo")
        assert "Demo" in rendered

    with pytest.raises(ValueError, match="Unknown SDD template"):
        render_sdd_template("unknown")


def test_host_assets_budget_and_okf_frontmatter() -> None:
    plugin = BatterySddPlugin()
    assets = plugin.register_host_assets()
    assert assets["pack"] == "battery-sdd"
    assert "battery" not in assets
    for key in ("skills", "rules", "agents", "workflows", "hooks"):
        assert isinstance(assets[key], list)
    for rel in [*assets["skills"], *assets["rules"]]:
        asset_path = REPO_ROOT / rel
        assert asset_path.is_file()
        content = asset_path.read_text(encoding="utf-8")
        assert len(content) <= 8000

    for doc_rel in ("SKILL.md", "skills/battery-sdd/SKILL.md", "rules/battery-sdd.md", "ccm/README.md"):
        parsed = validate_okf_document((REPO_ROOT / doc_rel).read_text(encoding="utf-8"))
        assert parsed.valid is True, f"{doc_rel}: {parsed.errors}"
        assert parsed.frontmatter.get("verified") == []
        assert parsed.frontmatter.get("status") != "stable"

    rule_fm = validate_okf_document((REPO_ROOT / "rules/battery-sdd.md").read_text(encoding="utf-8")).frontmatter
    assert rule_fm.get("trigger") == "model_decision"
    assert isinstance(rule_fm.get("globs"), str) and len(rule_fm["globs"].strip()) >= 1
    assert bool(rule_fm.get("description"))


def test_sdd_ported_engines_and_surfaces(tmp_path: Path) -> None:
    from tqr_battery_sdd.evidence_review import (
        CheckEvidenceReceipt,
        DoneContract,
        ProofBeforeDiffGate,
        SevenLayerReviewGate,
        classify_change_risk,
        evaluate_two_axis_review,
    )
    from tqr_battery_sdd.spec_dag import (
        BugfixSpecContract,
        RequirementBlock,
        RetroMistakeItem,
        RetroSessionAnalyzer,
        SpecDAGWavePlanner,
        SpecDeltaAmendment,
        SpecDeltaEngine,
        SpecTicket,
        classify_pr_merge_danger,
        split_spec_to_tickets,
    )
    from tqr_battery_sdd.speckit import (
        IntentDocument,
        Specification,
        detect_redundant_handoffs,
        render_proposal_rationale_template,
        verify_proposal_rationale,
    )
    from tqr_battery_sdd.transportive import build_context_map_from_goal

    intent = IntentDocument(title="Test", problem_statement="Fix drift", success_metrics=["0 errors"])
    assert "Fix drift" in intent.to_markdown()

    spec = Specification(
        title="Relay",
        overview="PM -> developer -> qa handoff chain.",
        acceptance_criteria=["THE SYSTEM SHALL emit receipts."],
    )
    assert len(detect_redundant_handoffs(spec)) >= 1

    tpl = render_proposal_rationale_template("Demo")
    rep = verify_proposal_rationale(tpl)
    assert rep.passed is True

    waves = SpecDAGWavePlanner.plan_waves(
        [
            SpecTicket(id="T1", title="A", reads=("a.py",), writes=("a.py",)),
            SpecTicket(id="T2", title="B", reads=("b.py",), writes=("b.py",)),
            SpecTicket(id="T3", title="C", blocked_by=("T1", "T2")),
        ]
    )
    assert waves["valid"] is True and waves["waves"] == [["T1", "T2"], ["T3"]]
    assert len(split_spec_to_tickets("Demo", ["auth"])["tickets"]) == 1

    req = RequirementBlock(name="R1", text="Original", scenarios=("s1",))
    engine = SpecDeltaEngine({"R1": req})
    assert engine.apply(
        SpecDeltaAmendment(op="MODIFIED", requirement_name="R1", base_sha256="bad")
    )["error_code"] == "ISSUE_1387_STALE_BASE"

    bug = BugfixSpecContract(
        title="Fix null",
        current_behavior="WHEN x is None THEN crash",
        expected_behavior="THE SYSTEM SHALL return 0",
        unchanged_behavior="THE SYSTEM SHALL CONTINUE TO log",
        regression_test="tests/test_x.py",
    )
    assert bug.validate()["valid"] is True
    assert classify_pr_merge_danger(
        visual_summary="chart",
        visual_kind="ascii",
        before_evidence="err",
        after_evidence="ok",
    ).door_type == "TWO_WAY_DOOR"
    assert RetroSessionAnalyzer.analyze([RetroMistakeItem(description="lint")] )["mechanical_count"] == 1

    gmap = build_context_map_from_goal("deploy release")
    assert len(gmap.category.objects) >= 2

    contract = DoneContract.from_markdown("# DONE\n1. Empty input returns ok.\nScope: src/\n")
    proof = ProofBeforeDiffGate.verify(
        contract,
        [CheckEvidenceReceipt(check_id=1, command="pytest", exit_code=0, output_excerpt="1 passed")],
    )
    assert proof["passed"] is True
    assert classify_change_risk(["auth/login.py"])["tier"] == "HIGH"
    assert evaluate_two_axis_review([], [{"id": "S1"}]).overall_passed is False
    assert SevenLayerReviewGate.evaluate(
        proof_passed=True,
        fresh_diff_reviewed=True,
        voted_bugs_count=0,
        threads_resolved=True,
        security_and_ci_green=True,
        required_humans=0,
        actual_humans=0,
    )["merge_ready"] is True

    cfg = replace(
        load_config(config_dir=tmp_path / "config"),
        packs_search_paths=[REPO_ROOT],
        enabled_batteries=["battery-sdd"],
    )
    registry = PackRegistry.discover(cfg)
    mcp = create_mcp_server(config=cfg, registry=registry)
    assert "sdd_spec_toolkit" in mcp.tool_names()
    resp: Any = asyncio.run(
        mcp.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 99,
                "method": "tools/call",
                "params": {
                    "name": "sdd_spec_toolkit",
                    "arguments": {"action": "transport", "goal": "ship release"},
                },
            }
        )
    )
    assert resp["result"]["structuredContent"]["morphisms_count"] >= 1


def test_v250_performance_spec_and_staged_feature_ledger() -> None:
    from tqr_battery_sdd import audit_staged_feature_ledger, validate_performance_spec

    good_spec = {
        "typical_dataset_size": 1000,
        "max_expected_dataset_size": 100000,
        "concurrency": 8,
        "traffic_model": "open",
        "cache_state": "warm",
        "environment": {"cpu": "8-core x86_64", "ram_gb": 16},
        "p95_ms_slo": 45.0,
        "baseline_ms": 120.0,
        "baseline_commit_sha": "a1b2c3d4",
        "peak_memory_mb_limit": 256,
        "control_set_equivalence": "pytest -q tests/test_equivalence.py",
        "error_rate_ceiling": 0.001,
        "repetitions": 12,
        "interleaved_runs": True,
        "uncertainty_interval_reported": True,
    }
    ok_perf = validate_performance_spec(good_spec)
    assert ok_perf["valid"] is True
    assert ok_perf["score"] == 100.0

    bad_perf = validate_performance_spec({"typical_dataset_size": 100, "repetitions": 3})
    assert bad_perf["valid"] is False
    codes = {v["code"] for v in bad_perf["violations"]}
    assert {
        "PERF_MISSING_MAX_DATASET_SIZE",
        "PERF_INSUFFICIENT_REPETITIONS",
        "PERF_NON_INTERLEAVED_RUNS",
    } <= codes

    ok_ledger = audit_staged_feature_ledger(
        [
            {
                "id": "F-1",
                "description": "Index graph",
                "passes": True,
                "verification_evidence": "pytest -q -> 10 passed",
                "required_hook": "pre-commit-verify",
            }
        ],
        plan_text="## Plan\n1. Write test.\n2. Implement.",
        registered_hooks=("pre-commit-verify",),
        referenced_docs=("docs/SPECIFICATION.md",),
    )
    assert ok_ledger["valid"] is True

    bad_ledger = audit_staged_feature_ledger(
        [{"id": "F-1", "description": "Skip", "passes": True, "deleted": True}],
        plan_text="",
        referenced_docs=("import/2026-12-13/old.md",),
        auto_push_before_review=True,
    )
    assert bad_ledger["valid"] is False
    ledger_codes = {v["code"] for v in bad_ledger["violations"]}
    assert {
        "LEDGER_MUTATED_FEATURE_CONTRACT",
        "LEDGER_UNVERIFIED_PASS",
        "LEDGER_UNREVIEWED_AUTO_PUSH",
        "LEDGER_MISSING_PLAN",
        "LEDGER_STALE_DOC_REF",
    } <= ledger_codes

