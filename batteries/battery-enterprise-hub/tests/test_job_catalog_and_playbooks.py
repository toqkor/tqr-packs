"""Tests for battery-enterprise-hub v2.4.0 Outcome-First Job Catalog & SIPOC Playbooks."""

from __future__ import annotations

import asyncio
import dataclasses
import importlib.util
import sys
import tempfile
from pathlib import Path
from typing import Any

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
from tqr.sdk.registry import PackRegistry  # noqa: E402
from tqr.server.app import create_app  # noqa: E402

from tqr_battery_enterprise_hub import (  # noqa: E402
    BATTERY_VERSION,
    BoundaryJustification,
    EnterpriseHubBatteryPlugin,
    GovernanceStore,
    JobAutomationTier,
    JobSpec,
    JobWorkHorizon,
    PlaybookSpec,
    SipocContract,
    audit_job_catalog,
    audit_job_catalog_inefficiencies,
    build_enterprise_hub_status,
    compile_job_automation_plan,
    default_job_catalog_snapshot,
    resolve_job_execution_mode,
    validate_playbook_spec,
)


def _sample_playbook(job_id: str = "job-sample", playbook_id: str = "pb-sample") -> PlaybookSpec:
    return PlaybookSpec(
        playbook_id=playbook_id,
        job_id=job_id,
        title="Sample Operational Playbook",
        outcome="Produce a deterministic audit summary artifact",
        success_criteria=["Artifact passes schema check", "Zero unresolved findings"],
        sipoc=SipocContract(
            suppliers=["corp-pmo-director"],
            inputs=["status snapshot"],
            process_steps=["Validate schema", "Emit summary"],
            outputs=["audit report"],
            customers=["corp-qa-director"],
        ),
        required_skills=["job-catalog-architect"],
        permitted_tools=["read_file", "ent_governance"],
        decision_rules=["Escalate ONE_WAY_DOOR items to human operator"],
        exception_handling=["Fail closed on invalid inputs"],
        permission_boundary_role="corp-pmo-director",
        required_approvals=["two_way_consensus"],
        escalation_conditions=["Schema validation failure"],
        output_format="JSON report",
        validation_tests=["pytest -q tests/test_job_catalog_and_playbooks.py"],
        accountable_owner="corp-pmo-director",
    )


def test_enums_and_playbook_validation() -> None:
    assert JobAutomationTier.TYPE_I_TRIVIAL == "type_i_trivial"
    assert JobAutomationTier.TYPE_II_SUPERVISED == "type_ii_supervised"
    assert JobAutomationTier.TYPE_III_COMPLEX == "type_iii_complex"
    assert JobAutomationTier.TYPE_IV_HUMAN_ONLY == "type_iv_human_only"

    assert JobWorkHorizon.ESTABLISHED == "established"
    assert JobWorkHorizon.DEFERRED_LONG_TAIL == "deferred_long_tail"
    assert JobWorkHorizon.SYSTEM_EVOLUTION == "system_evolution"

    assert BoundaryJustification.NONE == "none"
    assert BoundaryJustification.PERMISSION_OR_DATA_BOUNDARY == "permission_or_data_boundary"
    assert BoundaryJustification.HOLDOUT_VERIFICATION == "holdout_verification"
    assert BoundaryJustification.PARALLEL_DISJOINT_THROUGHPUT == "parallel_disjoint_throughput"

    valid_pb = _sample_playbook()
    res_ok = validate_playbook_spec(valid_pb)
    assert res_ok["valid"] is True
    assert res_ok["errors"] == []

    incomplete_pb = PlaybookSpec(
        playbook_id="pb-bad",
        job_id="job-bad",
        title="Incomplete",
        outcome="Missing SIPOC and tests",
        sipoc=SipocContract(suppliers=["only-supplier"]),
    )
    res_bad = validate_playbook_spec(incomplete_pb)
    assert res_bad["valid"] is False
    assert any("sipoc.inputs" in err for err in res_bad["errors"])
    assert any("validation_tests" in err for err in res_bad["errors"])
    assert any("accountable_owner" in err for err in res_bad["errors"])


def test_resolve_job_execution_mode_and_conway_guard() -> None:
    pb = _sample_playbook(job_id="job-triage", playbook_id="pb-triage")

    # Type II without boundary justification collapses to single generalist
    job_single = JobSpec(
        job_id="job-triage",
        title="Triage Queue",
        outcome="Produce a deterministic audit summary artifact",
        automation_tier=JobAutomationTier.TYPE_II_SUPERVISED,
        playbook_id="pb-triage",
        proposed_role_chain=["corp-pmo-director"],
    )
    mode_single = resolve_job_execution_mode(job_single, pb)
    assert mode_single["execution_mode"] == "single_generalist_with_playbook"
    assert mode_single["conway_role_silo_detected"] is False
    assert mode_single["playbook_valid"] is True

    # Unjustified multi-role chain triggers Conway role-silo finding
    job_silo = JobSpec(
        job_id="job-triage",
        title="Over-Split Triage",
        outcome="Produce a deterministic audit summary artifact",
        automation_tier=JobAutomationTier.TYPE_I_TRIVIAL,
        playbook_id="pb-triage",
        boundary_justifications=[BoundaryJustification.NONE],
        proposed_role_chain=["corp-domain-analyst", "corp-program-manager", "corp-delivery-lead"],
    )
    mode_silo = resolve_job_execution_mode(job_silo, pb)
    assert mode_silo["execution_mode"] == "single_generalist_with_playbook"
    assert mode_silo["conway_role_silo_detected"] is True
    assert any("Conway role-silo" in f for f in mode_silo["findings"])

    # Justified multi-agent boundary is allowed
    job_justified = JobSpec(
        job_id="job-triage",
        title="Holdout Triage",
        outcome="Produce a deterministic audit summary artifact",
        automation_tier=JobAutomationTier.TYPE_III_COMPLEX,
        playbook_id="pb-triage",
        boundary_justifications=[BoundaryJustification.HOLDOUT_VERIFICATION],
        proposed_role_chain=["corp-staff-python", "corp-qa-director"],
    )
    mode_justified = resolve_job_execution_mode(job_justified, pb)
    assert mode_justified["execution_mode"] == "bounded_multi_agent"
    assert mode_justified["conway_role_silo_detected"] is False

    # Type IV stays human_owned and requires human approval
    job_human = JobSpec(
        job_id="job-human",
        title="Board Approval",
        outcome="Approve irreversible release",
        automation_tier=JobAutomationTier.TYPE_IV_HUMAN_ONLY,
        door_type="ONE_WAY_DOOR",
    )
    mode_human = resolve_job_execution_mode(job_human)
    assert mode_human["execution_mode"] == "human_owned"
    assert mode_human["requires_human_approval"] is True


def test_audit_job_catalog_default_and_negative_cases() -> None:
    snap = default_job_catalog_snapshot()
    audit = snap["audit"]
    assert audit["passed"] is True
    assert audit["dag_valid"] is True
    assert audit["conway_role_silo_findings"] == []
    assert audit["missing_playbook_findings"] == []
    assert audit["duplicate_outcomes"] == []
    assert audit["automation_sweet_spot_ratio"] > 0.5
    assert len(audit["deferred_long_tail_candidates"]) == 1
    assert audit["deferred_long_tail_candidates"][0]["job_id"] == "job-legacy-archive-migration"

    # Negative: cycle + duplicate outcome + missing playbook + Conway silo
    pb_a = _sample_playbook(job_id="j-a", playbook_id="pb-a")
    jobs = [
        JobSpec(
            job_id="j-a",
            title="Job A",
            outcome="Ship verified package",
            automation_tier=JobAutomationTier.TYPE_I_TRIVIAL,
            playbook_id="pb-a",
            depends_on=["j-b"],
            proposed_role_chain=["corp-staff-python", "corp-delivery-lead"],
        ),
        JobSpec(
            job_id="j-b",
            title="Job B",
            outcome="  ship   verified PACKAGE ",
            automation_tier=JobAutomationTier.TYPE_II_SUPERVISED,
            playbook_id="",
            depends_on=["j-a"],
        ),
    ]
    bad_audit = audit_job_catalog(jobs, [pb_a])
    assert bad_audit["passed"] is False
    assert bad_audit["dag_valid"] is False
    assert set(bad_audit["dag_cycle_nodes"]) == {"j-a", "j-b"}
    assert len(bad_audit["conway_role_silo_findings"]) == 1
    assert len(bad_audit["missing_playbook_findings"]) == 1
    assert len(bad_audit["duplicate_outcomes"]) == 1
    assert bad_audit["duplicate_outcomes"][0]["job_ids"] == ["j-a", "j-b"]


def test_governance_store_jobs_and_playbooks_crud() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        store = GovernanceStore(Path(tmp) / "gov.sqlite3")
        job = store.upsert_job(
            "job-1",
            "Compile Digest",
            "Emit release summary",
            automation_tier="type_i_trivial",
            work_horizon="established",
            playbook_id="pb-1",
            depends_on=[],
            boundary_justifications=[],
            proposed_role_chain=["corp-vp-knowledge-docs"],
        )
        assert job["job_id"] == "job-1"
        assert store.get_job("job-1") is not None
        assert len(store.list_jobs(automation_tier="type_i_trivial")) == 1
        assert len(store.list_jobs(work_horizon="deferred_long_tail")) == 0

        pb = _sample_playbook(job_id="job-1", playbook_id="pb-1")
        saved_pb = store.upsert_playbook(
            pb.playbook_id,
            pb.job_id,
            pb.title,
            pb.outcome,
            success_criteria=pb.success_criteria,
            sipoc=pb.sipoc,
            required_skills=pb.required_skills,
            permitted_tools=pb.permitted_tools,
            decision_rules=pb.decision_rules,
            exception_handling=pb.exception_handling,
            permission_boundary_role=pb.permission_boundary_role,
            required_approvals=pb.required_approvals,
            escalation_conditions=pb.escalation_conditions,
            output_format=pb.output_format,
            validation_tests=pb.validation_tests,
            accountable_owner=pb.accountable_owner,
        )
        assert saved_pb["playbook_id"] == "pb-1"
        assert saved_pb["sipoc"]["suppliers"] == ["corp-pmo-director"]
        assert store.get_playbook("pb-1") is not None
        assert len(store.list_playbooks(job_id="job-1")) == 1

        assert store.delete_playbook("pb-1") is True
        assert store.get_playbook("pb-1") is None
        assert store.delete_job("job-1") is True
        assert store.get_job("job-1") is None


def test_fastapi_mcp_and_okf_assets_v240() -> None:
    assert BATTERY_VERSION == "2.5.0"
    status = build_enterprise_hub_status()
    assert status["version"] == "2.5.0"
    assert status["jobs_catalog_count"] == 6
    assert status["playbooks_count"] == 5

    plugin = EnterpriseHubBatteryPlugin()
    tools = {t["name"]: t for t in plugin.register_mcp_tools()}
    assert len(tools["ent_governance"]["description"]) <= 90

    for doc_rel in (
        "rules/outcome-job-catalog-and-playbooks.md",
        "rules/enterprise-swarm-approval-and-doors.md",
        "skills/job-catalog-architect/SKILL.md",
        "skills/corp-squad-dispatch/SKILL.md",
        "skills/corp-boardroom/SKILL.md",
        "skills/battery-enterprise-hub/SKILL.md",
    ):
        text = (REPO_ROOT / doc_rel).read_text(encoding="utf-8")
        assert 0 < len(text) <= 8000
        assert text.isascii(), f"Non-ASCII content in {doc_rel}"
        okf = validate_okf_document(text)
        assert okf.valid is True, f"{doc_rel}: {okf.errors}"
        assert okf.frontmatter.get("status") == "draft"
        assert okf.frontmatter.get("verified") == []

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        db_path = str(tmp_path / "ent_v240.sqlite3")
        cfg_dir = tmp_path / "config"
        cfg = dataclasses.replace(
            load_config(config_dir=cfg_dir),
            packs_search_paths=[REPO_ROOT],
            enabled_batteries=["battery-enterprise-hub"],
        )
        registry = PackRegistry.discover(cfg)
        assert registry.load_errors == []

        app = create_app(config=cfg, registry=registry)
        client = TestClient(app)

        resp_status = client.get("/api/v1/packs/battery-enterprise-hub/status")
        assert resp_status.status_code == 200
        assert resp_status.json()["jobs_catalog_count"] == 6
        assert resp_status.json()["playbooks_count"] == 5

        resp_jobs = client.get("/api/v1/packs/battery-enterprise-hub/jobs")
        assert resp_jobs.status_code == 200
        assert resp_jobs.json()["total"] == 6

        resp_pbs = client.get("/api/v1/packs/battery-enterprise-hub/playbooks")
        assert resp_pbs.status_code == 200
        assert resp_pbs.json()["total"] == 5

        resp_audit = client.get("/api/v1/packs/battery-enterprise-hub/jobs/audit")
        assert resp_audit.status_code == 200
        assert resp_audit.json()["passed"] is True

        pb = _sample_playbook(job_id="job-api-1", playbook_id="pb-api-1").to_dict()
        post_pb = client.post(
            "/api/v1/packs/battery-enterprise-hub/playbooks",
            json={**pb, "db_path": db_path},
        )
        assert post_pb.status_code == 200
        assert post_pb.json()["playbook"]["playbook_id"] == "pb-api-1"

        post_job = client.post(
            "/api/v1/packs/battery-enterprise-hub/jobs",
            json={
                "db_path": db_path,
                "job_id": "job-api-1",
                "title": "API Job",
                "outcome": "Produce a deterministic audit summary artifact",
                "automation_tier": "type_i_trivial",
                "work_horizon": "established",
                "playbook_id": "pb-api-1",
                "proposed_role_chain": ["corp-pmo-director"],
            },
        )
        assert post_job.status_code == 200
        assert post_job.json()["job"]["job_id"] == "job-api-1"

        get_jobs_db = client.get("/api/v1/packs/battery-enterprise-hub/jobs", params={"db_path": db_path})
        assert get_jobs_db.status_code == 200
        assert get_jobs_db.json()["total"] == 1

        get_audit_db = client.get(
            "/api/v1/packs/battery-enterprise-hub/jobs/audit", params={"db_path": db_path}
        )
        assert get_audit_db.status_code == 200
        assert get_audit_db.json()["passed"] is True

        mcp = create_mcp_server(config=cfg, registry=registry)

        def call_gov(args: dict[str, Any], req_id: int) -> dict[str, Any]:
            resp = asyncio.run(
                mcp.handle_jsonrpc(
                    {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "method": "tools/call",
                        "params": {"name": "ent_governance", "arguments": args},
                    }
                )
            )
            assert isinstance(resp, dict)
            assert resp["result"]["isError"] is False
            return dict(resp["result"]["structuredContent"])

        list_jobs_res = call_gov({"action": "list_jobs", "db_path": db_path}, 101)
        assert list_jobs_res["total"] == 1

        list_pbs_res = call_gov({"action": "list_playbooks", "db_path": db_path}, 102)
        assert list_pbs_res["total"] == 1

        mode_res = call_gov({"action": "resolve_job_mode", "job_id": "job-api-1", "db_path": db_path}, 103)
        assert mode_res["execution_mode"] == "single_generalist_with_playbook"
        assert mode_res["playbook_valid"] is True

        audit_res = call_gov({"action": "audit_job_catalog", "db_path": db_path}, 104)
        assert audit_res["passed"] is True

        orders_mcp = call_gov({"action": "plan_workforce_orders"}, 105)
        assert orders_mcp["status"] == "ok"
        assert orders_mcp["total_pods"] == 6
        assert orders_mcp["span_compliant"] is True
        assert orders_mcp["autonomous_orders_count"] >= 1
        assert orders_mcp["supervised_formulas_count"] >= 1
        assert orders_mcp["council_gates_count"] >= 1
        assert orders_mcp["human_only_blocked_count"] >= 1

        resp_orders = client.get("/api/v1/packs/battery-enterprise-hub/workforce/orders")
        assert resp_orders.status_code == 200
        orders_json = resp_orders.json()
        assert orders_json["status"] == "ok"
        assert orders_json["total_pods"] == 6
        assert len(orders_json["orders"]) == 6

        chains = {c["chain_id"]: c for c in plugin.register_skill_chains()}
        assert "enterprise-job-orders-public" in chains
        assert chains["enterprise-job-orders-public"]["eloquence_gate"] is True


def test_compile_job_automation_plan_tiers_and_doors() -> None:
    pb_1 = _sample_playbook(job_id="j-t1", playbook_id="pb-t1")
    pb_2 = _sample_playbook(job_id="j-t2", playbook_id="pb-t2")
    pb_3 = _sample_playbook(job_id="j-t3", playbook_id="pb-t3")
    pb_1way = _sample_playbook(job_id="j-1way", playbook_id="pb-1way")

    jobs = [
        JobSpec(
            job_id="j-t1",
            title="Trivial Two-Way",
            outcome="Automate trivial task",
            automation_tier=JobAutomationTier.TYPE_I_TRIVIAL,
            playbook_id="pb-t1",
            door_type="TWO_WAY_DOOR",
        ),
        JobSpec(
            job_id="j-t2",
            title="Supervised Two-Way",
            outcome="Run supervised task",
            automation_tier=JobAutomationTier.TYPE_II_SUPERVISED,
            playbook_id="pb-t2",
            door_type="TWO_WAY_DOOR",
        ),
        JobSpec(
            job_id="j-t3",
            title="Complex Two-Way",
            outcome="Gate complex task",
            automation_tier=JobAutomationTier.TYPE_III_COMPLEX,
            playbook_id="pb-t3",
            door_type="TWO_WAY_DOOR",
        ),
        JobSpec(
            job_id="j-t4",
            title="Human Only",
            outcome="Human decision",
            automation_tier=JobAutomationTier.TYPE_IV_HUMAN_ONLY,
            door_type="TWO_WAY_DOOR",
        ),
        JobSpec(
            job_id="j-1way",
            title="Irreversible One-Way",
            outcome="Irreversible change",
            automation_tier=JobAutomationTier.TYPE_I_TRIVIAL,
            playbook_id="pb-1way",
            door_type="ONE_WAY_DOOR",
        ),
    ]
    plan = compile_job_automation_plan(jobs, [pb_1, pb_2, pb_3, pb_1way])
    assert plan["status"] == "ok"
    assert plan["total_pods"] == 6
    assert plan["max_span_of_control"] <= 7
    assert plan["span_compliant"] is True
    assert plan["autonomous_orders_count"] == 1
    assert plan["supervised_formulas_count"] == 1
    assert plan["council_gates_count"] == 1
    assert plan["human_only_blocked_count"] == 2

    by_id = {o["job_id"]: o for o in plan["orders"]}
    assert by_id["j-t1"]["orchestration_kind"] == "autonomous_order"
    assert by_id["j-t1"]["autonomous_order_allowed"] is True
    assert by_id["j-t1"]["order_spec"] is not None
    assert by_id["j-t1"]["elastic_pool"] == {"min_active": 0, "max_active": 2, "scale_policy": "on_demand"}

    assert by_id["j-t2"]["orchestration_kind"] == "supervised_formula"
    assert by_id["j-t2"]["verifier_pod_id"] == "pod-03-quality-holdout-qa"
    assert by_id["j-t2"]["formula"]["author"] != by_id["j-t2"]["formula"]["verifier"]

    assert by_id["j-t3"]["orchestration_kind"] == "council_gate"
    assert by_id["j-t3"]["council_gate"]["required"] is True

    assert by_id["j-t4"]["autonomous_order_allowed"] is False
    assert by_id["j-1way"]["autonomous_order_allowed"] is False


def test_v250_audit_job_catalog_inefficiencies() -> None:
    inefficient_jobs = [
        JobSpec(
            job_id="j-silo",
            title="Siloed Flow",
            outcome="Publish report",
            automation_tier=JobAutomationTier.TYPE_I_TRIVIAL,
            playbook_id="pb-missing",
            proposed_role_chain=["pm", "analyst", "writer"],
        ),
        JobSpec(
            job_id="j-dup",
            title="Duplicate Flow",
            outcome="Publish report",
            automation_tier=JobAutomationTier.TYPE_II_SUPERVISED,
            playbook_id="pb-missing",
        ),
    ]
    report = audit_job_catalog_inefficiencies(inefficient_jobs)
    assert report["passed"] is False
    codes = {f["code"] for f in report["findings"]}
    assert {
        "INEFF_PAVED_OVER_ROLE_HANDOFF",
        "INEFF_DUPLICATE_OUTCOME_SHADOW_PROCESS",
        "INEFF_MISSING_DETERMINISTIC_VALIDATION",
    } <= codes

