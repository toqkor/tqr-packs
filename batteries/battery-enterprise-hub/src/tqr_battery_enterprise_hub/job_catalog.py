"""Outcome-First Agent Job Catalog, 4-Tier Automation Triage, and SIPOC Playbooks."""

from __future__ import annotations

from collections import deque
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

VALID_DOOR_TYPES: frozenset[str] = frozenset({"ONE_WAY_DOOR", "TWO_WAY_DOOR"})


class JobAutomationTier(StrEnum):
    """Four-tier automation classification for outcome-first agent jobs."""

    TYPE_I_TRIVIAL = "type_i_trivial"
    TYPE_II_SUPERVISED = "type_ii_supervised"
    TYPE_III_COMPLEX = "type_iii_complex"
    TYPE_IV_HUMAN_ONLY = "type_iv_human_only"


class JobWorkHorizon(StrEnum):
    """Prioritization horizon distinguishing established work from long-tail deferral."""

    ESTABLISHED = "established"
    DEFERRED_LONG_TAIL = "deferred_long_tail"
    SYSTEM_EVOLUTION = "system_evolution"


class BoundaryJustification(StrEnum):
    """Architectural justifications permitting multi-agent role boundaries."""

    NONE = "none"
    PERMISSION_OR_DATA_BOUNDARY = "permission_or_data_boundary"
    HOLDOUT_VERIFICATION = "holdout_verification"
    PARALLEL_DISJOINT_THROUGHPUT = "parallel_disjoint_throughput"


def _coerce_str_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        cleaned = value.strip()
        return [cleaned] if cleaned else []
    if isinstance(value, Sequence):
        out: list[str] = []
        for item in value:
            cleaned = str(item).strip()
            if cleaned:
                out.append(cleaned)
        return out
    cleaned = str(value).strip()
    return [cleaned] if cleaned else []


def _coerce_automation_tier(value: Any) -> JobAutomationTier:
    if isinstance(value, JobAutomationTier):
        return value
    return JobAutomationTier(str(value).strip().lower())


def _coerce_work_horizon(value: Any) -> JobWorkHorizon:
    if isinstance(value, JobWorkHorizon):
        return value
    return JobWorkHorizon(str(value).strip().lower())


def _coerce_boundary_justifications(value: Any) -> list[BoundaryJustification]:
    if value is None:
        return []
    raw_items: Sequence[Any]
    if isinstance(value, (str, BoundaryJustification)):
        raw_items = [value]
    elif isinstance(value, Sequence):
        raw_items = value
    else:
        raw_items = [value]

    out: list[BoundaryJustification] = []
    seen: set[BoundaryJustification] = set()
    for item in raw_items:
        enum_val = (
            item
            if isinstance(item, BoundaryJustification)
            else BoundaryJustification(str(item).strip().lower())
        )
        if enum_val not in seen:
            seen.add(enum_val)
            out.append(enum_val)
    return out


@dataclass
class SipocContract:
    """Suppliers-Inputs-Process-Outputs-Customers contract for an agent playbook."""

    suppliers: list[str] = field(default_factory=list)
    inputs: list[str] = field(default_factory=list)
    process_steps: list[str] = field(default_factory=list)
    outputs: list[str] = field(default_factory=list)
    customers: list[str] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.suppliers = _coerce_str_list(self.suppliers)
        self.inputs = _coerce_str_list(self.inputs)
        self.process_steps = _coerce_str_list(self.process_steps)
        self.outputs = _coerce_str_list(self.outputs)
        self.customers = _coerce_str_list(self.customers)

    def to_dict(self) -> dict[str, list[str]]:
        return {
            "suppliers": list(self.suppliers),
            "inputs": list(self.inputs),
            "process_steps": list(self.process_steps),
            "outputs": list(self.outputs),
            "customers": list(self.customers),
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> SipocContract:
        return cls(
            suppliers=_coerce_str_list(data.get("suppliers")),
            inputs=_coerce_str_list(data.get("inputs")),
            process_steps=_coerce_str_list(data.get("process_steps")),
            outputs=_coerce_str_list(data.get("outputs")),
            customers=_coerce_str_list(data.get("customers")),
        )


@dataclass
class PlaybookSpec:
    """Self-contained operational playbook bound to one outcome-first job."""

    playbook_id: str
    job_id: str
    title: str
    outcome: str
    success_criteria: list[str] = field(default_factory=list)
    sipoc: SipocContract = field(default_factory=SipocContract)
    required_skills: list[str] = field(default_factory=list)
    permitted_tools: list[str] = field(default_factory=list)
    decision_rules: list[str] = field(default_factory=list)
    exception_handling: list[str] = field(default_factory=list)
    permission_boundary_role: str = ""
    required_approvals: list[str] = field(default_factory=list)
    escalation_conditions: list[str] = field(default_factory=list)
    output_format: str = ""
    validation_tests: list[str] = field(default_factory=list)
    accountable_owner: str = ""

    def __post_init__(self) -> None:
        self.playbook_id = self.playbook_id.strip()
        self.job_id = self.job_id.strip()
        self.title = self.title.strip()
        self.outcome = self.outcome.strip()
        self.success_criteria = _coerce_str_list(self.success_criteria)
        if isinstance(self.sipoc, Mapping):
            self.sipoc = SipocContract.from_dict(self.sipoc)
        self.required_skills = _coerce_str_list(self.required_skills)
        self.permitted_tools = _coerce_str_list(self.permitted_tools)
        self.decision_rules = _coerce_str_list(self.decision_rules)
        self.exception_handling = _coerce_str_list(self.exception_handling)
        self.permission_boundary_role = self.permission_boundary_role.strip()
        self.required_approvals = _coerce_str_list(self.required_approvals)
        self.escalation_conditions = _coerce_str_list(self.escalation_conditions)
        self.output_format = self.output_format.strip()
        self.validation_tests = _coerce_str_list(self.validation_tests)
        self.accountable_owner = self.accountable_owner.strip()

    def to_dict(self) -> dict[str, Any]:
        return {
            "playbook_id": self.playbook_id,
            "job_id": self.job_id,
            "title": self.title,
            "outcome": self.outcome,
            "success_criteria": list(self.success_criteria),
            "sipoc": self.sipoc.to_dict(),
            "required_skills": list(self.required_skills),
            "permitted_tools": list(self.permitted_tools),
            "decision_rules": list(self.decision_rules),
            "exception_handling": list(self.exception_handling),
            "permission_boundary_role": self.permission_boundary_role,
            "required_approvals": list(self.required_approvals),
            "escalation_conditions": list(self.escalation_conditions),
            "output_format": self.output_format,
            "validation_tests": list(self.validation_tests),
            "accountable_owner": self.accountable_owner,
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> PlaybookSpec:
        raw_sipoc = data.get("sipoc")
        sipoc = (
            raw_sipoc
            if isinstance(raw_sipoc, SipocContract)
            else SipocContract.from_dict(raw_sipoc if isinstance(raw_sipoc, Mapping) else {})
        )
        return cls(
            playbook_id=str(data.get("playbook_id") or ""),
            job_id=str(data.get("job_id") or ""),
            title=str(data.get("title") or ""),
            outcome=str(data.get("outcome") or ""),
            success_criteria=_coerce_str_list(data.get("success_criteria")),
            sipoc=sipoc,
            required_skills=_coerce_str_list(data.get("required_skills")),
            permitted_tools=_coerce_str_list(data.get("permitted_tools")),
            decision_rules=_coerce_str_list(data.get("decision_rules")),
            exception_handling=_coerce_str_list(data.get("exception_handling")),
            permission_boundary_role=str(data.get("permission_boundary_role") or ""),
            required_approvals=_coerce_str_list(data.get("required_approvals")),
            escalation_conditions=_coerce_str_list(data.get("escalation_conditions")),
            output_format=str(data.get("output_format") or ""),
            validation_tests=_coerce_str_list(data.get("validation_tests")),
            accountable_owner=str(data.get("accountable_owner") or ""),
        )


def validate_playbook_spec(playbook: PlaybookSpec | Mapping[str, Any]) -> dict[str, Any]:
    """Validate that a SIPOC playbook is complete, bounded, and verifiable."""
    spec = playbook if isinstance(playbook, PlaybookSpec) else PlaybookSpec.from_dict(playbook)
    errors: list[str] = []

    required_strs: tuple[tuple[str, str], ...] = (
        ("playbook_id", spec.playbook_id),
        ("job_id", spec.job_id),
        ("title", spec.title),
        ("outcome", spec.outcome),
        ("permission_boundary_role", spec.permission_boundary_role),
        ("output_format", spec.output_format),
        ("accountable_owner", spec.accountable_owner),
    )
    for field_name, val in required_strs:
        if not val:
            errors.append(f"{field_name} must be non-empty.")

    required_lists: tuple[tuple[str, list[str]], ...] = (
        ("success_criteria", spec.success_criteria),
        ("required_skills", spec.required_skills),
        ("permitted_tools", spec.permitted_tools),
        ("decision_rules", spec.decision_rules),
        ("exception_handling", spec.exception_handling),
        ("escalation_conditions", spec.escalation_conditions),
        ("validation_tests", spec.validation_tests),
    )
    for field_name, items in required_lists:
        if not items:
            errors.append(f"{field_name} must contain at least one entry.")

    sipoc_fields: tuple[tuple[str, list[str]], ...] = (
        ("sipoc.suppliers", spec.sipoc.suppliers),
        ("sipoc.inputs", spec.sipoc.inputs),
        ("sipoc.process_steps", spec.sipoc.process_steps),
        ("sipoc.outputs", spec.sipoc.outputs),
        ("sipoc.customers", spec.sipoc.customers),
    )
    for field_name, items in sipoc_fields:
        if not items:
            errors.append(f"{field_name} must contain at least one entry.")

    return {
        "valid": len(errors) == 0,
        "playbook_id": spec.playbook_id,
        "job_id": spec.job_id,
        "errors": errors,
    }


@dataclass
class JobSpec:
    """Outcome-first job specification with automation tier and boundary justifications."""

    job_id: str
    title: str
    outcome: str
    automation_tier: JobAutomationTier = JobAutomationTier.TYPE_II_SUPERVISED
    work_horizon: JobWorkHorizon = JobWorkHorizon.ESTABLISHED
    playbook_id: str = ""
    depends_on: list[str] = field(default_factory=list)
    boundary_justifications: list[BoundaryJustification] = field(default_factory=list)
    proposed_role_chain: list[str] = field(default_factory=list)
    door_type: str = "TWO_WAY_DOOR"

    def __post_init__(self) -> None:
        self.job_id = self.job_id.strip()
        self.title = self.title.strip()
        self.outcome = self.outcome.strip()
        self.automation_tier = _coerce_automation_tier(self.automation_tier)
        self.work_horizon = _coerce_work_horizon(self.work_horizon)
        self.playbook_id = self.playbook_id.strip()
        self.depends_on = _coerce_str_list(self.depends_on)
        self.boundary_justifications = _coerce_boundary_justifications(self.boundary_justifications)
        self.proposed_role_chain = _coerce_str_list(self.proposed_role_chain)
        self.door_type = self.door_type.strip().upper() or "TWO_WAY_DOOR"
        if self.door_type not in VALID_DOOR_TYPES:
            raise ValueError(
                f"Invalid door_type {self.door_type!r}; expected one of {sorted(VALID_DOOR_TYPES)}."
            )

    def to_dict(self) -> dict[str, Any]:
        return {
            "job_id": self.job_id,
            "title": self.title,
            "outcome": self.outcome,
            "automation_tier": self.automation_tier.value,
            "work_horizon": self.work_horizon.value,
            "playbook_id": self.playbook_id,
            "depends_on": list(self.depends_on),
            "boundary_justifications": [b.value for b in self.boundary_justifications],
            "proposed_role_chain": list(self.proposed_role_chain),
            "door_type": self.door_type,
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> JobSpec:
        return cls(
            job_id=str(data.get("job_id") or ""),
            title=str(data.get("title") or ""),
            outcome=str(data.get("outcome") or ""),
            automation_tier=JobAutomationTier(
                str(data.get("automation_tier") or JobAutomationTier.TYPE_II_SUPERVISED.value)
                .strip()
                .lower()
            ),
            work_horizon=JobWorkHorizon(
                str(data.get("work_horizon") or JobWorkHorizon.ESTABLISHED.value).strip().lower()
            ),
            playbook_id=str(data.get("playbook_id") or ""),
            depends_on=_coerce_str_list(data.get("depends_on")),
            boundary_justifications=_coerce_boundary_justifications(
                data.get("boundary_justifications")
            ),
            proposed_role_chain=_coerce_str_list(data.get("proposed_role_chain")),
            door_type=str(data.get("door_type") or "TWO_WAY_DOOR"),
        )


def resolve_job_execution_mode(
    job: JobSpec | Mapping[str, Any],
    playbook: PlaybookSpec | Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Resolve execution mode for a job, flagging unjustified Conway role-silo chains."""
    job_spec = job if isinstance(job, JobSpec) else JobSpec.from_dict(job)
    pb_spec: PlaybookSpec | None
    if playbook is None:
        pb_spec = None
    elif isinstance(playbook, PlaybookSpec):
        pb_spec = playbook
    else:
        pb_spec = PlaybookSpec.from_dict(playbook)

    effective_justifications = [
        b.value for b in job_spec.boundary_justifications if b != BoundaryJustification.NONE
    ]
    multi_role_chain = len(job_spec.proposed_role_chain) > 1
    conway_role_silo_detected = False
    findings: list[str] = []

    if job_spec.automation_tier == JobAutomationTier.TYPE_IV_HUMAN_ONLY:
        execution_mode = "human_owned"
        rationale = (
            "Type IV jobs require human accountability and cannot be delegated to autonomous agents."
        )
        if multi_role_chain:
            findings.append(
                f"Job {job_spec.job_id!r} is Type IV human_only but defines a multi-role chain; "
                "retain human-owned execution."
            )
    elif not effective_justifications:
        execution_mode = "single_generalist_with_playbook"
        rationale = (
            "No permission, holdout-verification, or parallel-disjoint boundary justification; "
            "collapse handoffs into one generalist guided by a SIPOC playbook."
        )
        if multi_role_chain:
            conway_role_silo_detected = True
            findings.append(
                f"Conway role-silo finding: job {job_spec.job_id!r} proposes "
                f"{len(job_spec.proposed_role_chain)} virtual-employee roles without a boundary "
                "justification."
            )
    else:
        execution_mode = "bounded_multi_agent"
        rationale = (
            "Bounded multi-agent split justified by: " + ", ".join(effective_justifications) + "."
        )

    playbook_attached = pb_spec is not None
    playbook_valid = False
    playbook_errors: list[str] = []
    if pb_spec is not None:
        pb_check = validate_playbook_spec(pb_spec)
        playbook_valid = bool(pb_check["valid"])
        playbook_errors = list(pb_check["errors"])
        if pb_spec.job_id != job_spec.job_id:
            playbook_valid = False
            playbook_errors.append(
                f"playbook job_id {pb_spec.job_id!r} does not match job_id {job_spec.job_id!r}."
            )
        if job_spec.playbook_id and pb_spec.playbook_id != job_spec.playbook_id:
            playbook_valid = False
            playbook_errors.append(
                f"playbook_id {pb_spec.playbook_id!r} does not match job.playbook_id "
                f"{job_spec.playbook_id!r}."
            )
    elif job_spec.automation_tier != JobAutomationTier.TYPE_IV_HUMAN_ONLY and not job_spec.playbook_id:
        findings.append(f"Job {job_spec.job_id!r} is missing playbook_id.")

    requires_human_approval = (
        job_spec.door_type == "ONE_WAY_DOOR"
        or job_spec.automation_tier == JobAutomationTier.TYPE_IV_HUMAN_ONLY
    )

    return {
        "job_id": job_spec.job_id,
        "automation_tier": job_spec.automation_tier.value,
        "work_horizon": job_spec.work_horizon.value,
        "door_type": job_spec.door_type,
        "execution_mode": execution_mode,
        "rationale": rationale,
        "effective_boundary_justifications": effective_justifications,
        "conway_role_silo_detected": conway_role_silo_detected,
        "requires_human_approval": requires_human_approval,
        "playbook_attached": playbook_attached,
        "playbook_valid": playbook_valid,
        "playbook_errors": playbook_errors,
        "findings": findings,
    }


def _kahn_dag_check(
    job_map: Mapping[str, JobSpec],
) -> tuple[bool, list[str], list[str], list[dict[str, str]]]:
    """Run Kahn topological sort on job dependencies to detect cycles and missing refs."""
    adjacency: dict[str, list[str]] = {jid: [] for jid in job_map}
    in_degree: dict[str, int] = dict.fromkeys(job_map, 0)
    missing_deps: list[dict[str, str]] = []

    for jid, job in job_map.items():
        seen_deps: set[str] = set()
        for dep in job.depends_on:
            if dep in seen_deps:
                continue
            seen_deps.add(dep)
            if dep not in job_map:
                missing_deps.append({"job_id": jid, "missing_dependency": dep})
                continue
            adjacency[dep].append(jid)
            in_degree[jid] += 1

    queue: deque[str] = deque(sorted(jid for jid, deg in in_degree.items() if deg == 0))
    topo_order: list[str] = []
    while queue:
        cur = queue.popleft()
        topo_order.append(cur)
        for nxt in sorted(adjacency[cur]):
            in_degree[nxt] -= 1
            if in_degree[nxt] == 0:
                queue.append(nxt)

    visited = set(topo_order)
    cycle_nodes = sorted(jid for jid in job_map if jid not in visited)
    return len(cycle_nodes) == 0, cycle_nodes, topo_order, missing_deps


def audit_job_catalog(
    jobs: Sequence[JobSpec | Mapping[str, Any]],
    playbooks: Sequence[PlaybookSpec | Mapping[str, Any]],
) -> dict[str, Any]:
    """Audit a job catalog and its SIPOC playbooks for sweet-spot ratio, silos, duplicates, and DAG cycles."""
    job_specs = [j if isinstance(j, JobSpec) else JobSpec.from_dict(j) for j in jobs]
    pb_specs = [p if isinstance(p, PlaybookSpec) else PlaybookSpec.from_dict(p) for p in playbooks]

    job_map: dict[str, JobSpec] = {}
    duplicate_job_ids: list[str] = []
    for j in job_specs:
        if j.job_id in job_map:
            duplicate_job_ids.append(j.job_id)
        job_map[j.job_id] = j

    pb_map: dict[str, PlaybookSpec] = {}
    invalid_playbook_findings: list[dict[str, Any]] = []
    for p in pb_specs:
        pb_map[p.playbook_id] = p
        val = validate_playbook_spec(p)
        if not val["valid"]:
            invalid_playbook_findings.append(
                {
                    "playbook_id": p.playbook_id,
                    "job_id": p.job_id,
                    "errors": val["errors"],
                }
            )

    tier_breakdown: dict[str, int] = {t.value: 0 for t in JobAutomationTier}
    horizon_breakdown: dict[str, int] = {h.value: 0 for h in JobWorkHorizon}
    deferred_long_tail_candidates: list[dict[str, Any]] = []
    conway_role_silo_findings: list[dict[str, Any]] = []
    missing_playbook_findings: list[dict[str, Any]] = []
    outcome_groups: dict[str, list[str]] = {}
    execution_modes: dict[str, dict[str, Any]] = {}

    for j in job_specs:
        tier_breakdown[j.automation_tier.value] += 1
        horizon_breakdown[j.work_horizon.value] += 1

        if j.work_horizon == JobWorkHorizon.DEFERRED_LONG_TAIL:
            deferred_long_tail_candidates.append(
                {
                    "job_id": j.job_id,
                    "title": j.title,
                    "automation_tier": j.automation_tier.value,
                    "work_horizon": j.work_horizon.value,
                }
            )

        norm_outcome = " ".join(j.outcome.lower().split())
        if norm_outcome:
            outcome_groups.setdefault(norm_outcome, []).append(j.job_id)

        attached_pb = pb_map.get(j.playbook_id) if j.playbook_id else None
        if j.automation_tier != JobAutomationTier.TYPE_IV_HUMAN_ONLY:
            if not j.playbook_id:
                missing_playbook_findings.append(
                    {
                        "job_id": j.job_id,
                        "playbook_id": "",
                        "reason": "Non-Type-IV job is missing playbook_id.",
                    }
                )
            elif attached_pb is None:
                missing_playbook_findings.append(
                    {
                        "job_id": j.job_id,
                        "playbook_id": j.playbook_id,
                        "reason": f"Referenced playbook {j.playbook_id!r} was not found.",
                    }
                )
            elif attached_pb.job_id != j.job_id:
                missing_playbook_findings.append(
                    {
                        "job_id": j.job_id,
                        "playbook_id": j.playbook_id,
                        "reason": (
                            f"Playbook {j.playbook_id!r} targets job {attached_pb.job_id!r}, "
                            f"not {j.job_id!r}."
                        ),
                    }
                )

        mode_res = resolve_job_execution_mode(j, attached_pb)
        execution_modes[j.job_id] = mode_res
        if mode_res["conway_role_silo_detected"]:
            conway_role_silo_findings.append(
                {
                    "job_id": j.job_id,
                    "title": j.title,
                    "automation_tier": j.automation_tier.value,
                    "proposed_role_chain": list(j.proposed_role_chain),
                    "reason": "; ".join(mode_res["findings"]),
                }
            )

    duplicate_outcomes = [
        {"outcome": outcome, "job_ids": sorted(jids)}
        for outcome, jids in sorted(outcome_groups.items())
        if len(jids) > 1
    ]

    sweet_spot_count = (
        tier_breakdown[JobAutomationTier.TYPE_I_TRIVIAL.value]
        + tier_breakdown[JobAutomationTier.TYPE_II_SUPERVISED.value]
    )
    automation_sweet_spot_ratio = round(sweet_spot_count / len(job_specs), 4) if job_specs else 0.0

    dag_valid, dag_cycle_nodes, dag_topological_order, missing_dependencies = _kahn_dag_check(
        job_map
    )

    passed = (
        not duplicate_job_ids
        and not invalid_playbook_findings
        and not missing_playbook_findings
        and not conway_role_silo_findings
        and not duplicate_outcomes
        and not missing_dependencies
        and dag_valid
    )

    return {
        "passed": passed,
        "total_jobs": len(job_specs),
        "total_playbooks": len(pb_specs),
        "duplicate_job_ids": sorted(set(duplicate_job_ids)),
        "tier_breakdown": tier_breakdown,
        "horizon_breakdown": horizon_breakdown,
        "automation_sweet_spot_ratio": automation_sweet_spot_ratio,
        "deferred_long_tail_candidates": deferred_long_tail_candidates,
        "conway_role_silo_findings": conway_role_silo_findings,
        "missing_playbook_findings": missing_playbook_findings,
        "invalid_playbook_findings": invalid_playbook_findings,
        "duplicate_outcomes": duplicate_outcomes,
        "dag_valid": dag_valid,
        "dag_cycle_nodes": dag_cycle_nodes,
        "dag_topological_order": dag_topological_order,
        "missing_dependencies": missing_dependencies,
        "execution_modes": execution_modes,
    }


def default_job_catalog_snapshot() -> dict[str, Any]:
    """Build deterministic domain-neutral outcome-first job catalog and SIPOC playbooks."""
    jobs: list[JobSpec] = [
        JobSpec(
            job_id="job-release-notes-digest",
            title="Compile Release Changelog Digest",
            outcome="Publish a verified ASCII release changelog summary per version bump",
            automation_tier=JobAutomationTier.TYPE_I_TRIVIAL,
            work_horizon=JobWorkHorizon.ESTABLISHED,
            playbook_id="pb-release-notes-digest",
            depends_on=[],
            boundary_justifications=[],
            proposed_role_chain=["corp-vp-knowledge-docs"],
            door_type="TWO_WAY_DOOR",
        ),
        JobSpec(
            job_id="job-board-inbox-triage",
            title="Triage Governance Door-Type Inbox",
            outcome="Classify pending governance inbox items into ONE_WAY_DOOR and TWO_WAY_DOOR queues",
            automation_tier=JobAutomationTier.TYPE_II_SUPERVISED,
            work_horizon=JobWorkHorizon.ESTABLISHED,
            playbook_id="pb-board-inbox-triage",
            depends_on=[],
            boundary_justifications=[],
            proposed_role_chain=["corp-pmo-director"],
            door_type="TWO_WAY_DOOR",
        ),
        JobSpec(
            job_id="job-parallel-pack-checks",
            title="Run Disjoint Pack Quality Gates",
            outcome="Execute lint, strict type-checking, and unit tests across disjoint module partitions",
            automation_tier=JobAutomationTier.TYPE_II_SUPERVISED,
            work_horizon=JobWorkHorizon.ESTABLISHED,
            playbook_id="pb-parallel-pack-checks",
            depends_on=["job-release-notes-digest"],
            boundary_justifications=[BoundaryJustification.PARALLEL_DISJOINT_THROUGHPUT],
            proposed_role_chain=["corp-qa-automation-lead", "corp-perf-engineer"],
            door_type="TWO_WAY_DOOR",
        ),
        JobSpec(
            job_id="job-holdout-conformance-audit",
            title="Execute Independent Holdout Conformance Audit",
            outcome="Attest release artifacts via an independent read-only verifier separate from authors",
            automation_tier=JobAutomationTier.TYPE_III_COMPLEX,
            work_horizon=JobWorkHorizon.ESTABLISHED,
            playbook_id="pb-holdout-conformance-audit",
            depends_on=["job-board-inbox-triage", "job-parallel-pack-checks"],
            boundary_justifications=[
                BoundaryJustification.HOLDOUT_VERIFICATION,
                BoundaryJustification.PERMISSION_OR_DATA_BOUNDARY,
            ],
            proposed_role_chain=["corp-staff-python", "corp-qa-director"],
            door_type="TWO_WAY_DOOR",
        ),
        JobSpec(
            job_id="job-one-way-release-signoff",
            title="Approve Irreversible Public Release Gate",
            outcome="Grant explicit human operator approval before public release tagging",
            automation_tier=JobAutomationTier.TYPE_IV_HUMAN_ONLY,
            work_horizon=JobWorkHorizon.ESTABLISHED,
            playbook_id="",
            depends_on=["job-holdout-conformance-audit"],
            boundary_justifications=[],
            proposed_role_chain=["human:operator"],
            door_type="ONE_WAY_DOOR",
        ),
        JobSpec(
            job_id="job-legacy-archive-migration",
            title="Migrate Rare Legacy Archive Metadata",
            outcome="Normalize infrequent historical archive metadata formats on operator demand",
            automation_tier=JobAutomationTier.TYPE_II_SUPERVISED,
            work_horizon=JobWorkHorizon.DEFERRED_LONG_TAIL,
            playbook_id="pb-legacy-archive-migration",
            depends_on=[],
            boundary_justifications=[],
            proposed_role_chain=["corp-data-governance-lead"],
            door_type="TWO_WAY_DOOR",
        ),
    ]

    playbooks: list[PlaybookSpec] = [
        PlaybookSpec(
            playbook_id="pb-release-notes-digest",
            job_id="job-release-notes-digest",
            title="Release Changelog Digest Playbook",
            outcome="Publish a verified ASCII release changelog summary per version bump",
            success_criteria=[
                "Changelog uses Keep a Changelog headings and 7-bit ASCII text",
                "Version matches pack.toml and pyproject.toml",
            ],
            sipoc=SipocContract(
                suppliers=["corp-release-coordinator", "git-diff-log"],
                inputs=["pack.toml", "merged feature summaries"],
                process_steps=[
                    "Collect release entries for target version",
                    "Format Keep a Changelog Added/Changed sections",
                    "Verify 7-bit ASCII compliance and version parity",
                ],
                outputs=["Updated CHANGELOG.md entry"],
                customers=["corp-pmo-director", "human:operator"],
            ),
            required_skills=["battery-enterprise-hub", "job-catalog-architect"],
            permitted_tools=["read_file", "edit_file"],
            decision_rules=["Group entries by Added, Changed, Fixed; omit speculative future items"],
            exception_handling=["If version mismatch exists between manifests, halt and report"],
            permission_boundary_role="corp-vp-knowledge-docs",
            required_approvals=[],
            escalation_conditions=["Missing manifest version or non-ASCII characters detected"],
            output_format="Markdown Keep a Changelog section",
            validation_tests=["pytest -q tests/test_battery.py"],
            accountable_owner="corp-vp-knowledge-docs",
        ),
        PlaybookSpec(
            playbook_id="pb-board-inbox-triage",
            job_id="job-board-inbox-triage",
            title="Governance Inbox Triage Playbook",
            outcome="Classify pending governance inbox items into ONE_WAY_DOOR and TWO_WAY_DOOR queues",
            success_criteria=[
                "Every pending item has explicit door_type and council_id",
                "ONE_WAY_DOOR items have requires_human_approval=True",
            ],
            sipoc=SipocContract(
                suppliers=["corp-program-manager", "ent_inbox"],
                inputs=["Pending governance inbox queue"],
                process_steps=[
                    "Read pending items from GovernanceStore",
                    "Classify reversibility as TWO_WAY_DOOR or ONE_WAY_DOOR",
                    "Route irreversible items to human approval queue",
                ],
                outputs=["Triaged inbox queue with door classifications"],
                customers=["security-council", "quality-council"],
            ),
            required_skills=["battery-enterprise-hub", "corp-boardroom"],
            permitted_tools=["ent_governance"],
            decision_rules=["Default ambiguous irreversibility to ONE_WAY_DOOR"],
            exception_handling=["Quarantine items missing author identifier"],
            permission_boundary_role="corp-pmo-director",
            required_approvals=["two_way_council_consensus"],
            escalation_conditions=["Any ONE_WAY_DOOR item or author==verifier conflict"],
            output_format="JSON inbox triage summary",
            validation_tests=["pytest -q tests/test_v230_features.py"],
            accountable_owner="corp-pmo-director",
        ),
        PlaybookSpec(
            playbook_id="pb-parallel-pack-checks",
            job_id="job-parallel-pack-checks",
            title="Disjoint Pack Quality Gates Playbook",
            outcome="Execute lint, strict type-checking, and unit tests across disjoint module partitions",
            success_criteria=[
                "Ruff, mypy strict, and pytest exit 0",
                "Zero cache directories remain after run",
            ],
            sipoc=SipocContract(
                suppliers=["corp-staff-python", "src/"],
                inputs=["Updated source and test modules"],
                process_steps=[
                    "Run ruff check with cache disabled",
                    "Run mypy --strict --warn-unreachable",
                    "Run pytest with cacheprovider disabled",
                ],
                outputs=["Deterministic lint, type, and test verdict"],
                customers=["corp-qa-director", "corp-release-coordinator"],
            ),
            required_skills=["battery-enterprise-hub", "corp-squad-dispatch"],
            permitted_tools=["run_command"],
            decision_rules=["Halt promotion on any nonzero exit code"],
            exception_handling=["Report failing file and line range to owning author"],
            permission_boundary_role="corp-qa-automation-lead",
            required_approvals=["independent_qa_pass"],
            escalation_conditions=["Flaky test or mypy strict regression"],
            output_format="Structured pass/fail counts report",
            validation_tests=["pytest -q tests/test_job_catalog_and_playbooks.py"],
            accountable_owner="corp-qa-automation-lead",
        ),
        PlaybookSpec(
            playbook_id="pb-holdout-conformance-audit",
            job_id="job-holdout-conformance-audit",
            title="Independent Holdout Conformance Audit Playbook",
            outcome="Attest release artifacts via an independent read-only verifier separate from authors",
            success_criteria=[
                "author != verifier strictly enforced",
                "publish-audit reports zero findings",
            ],
            sipoc=SipocContract(
                suppliers=["corp-staff-python", "PUBLISH_ALLOWLIST.toml"],
                inputs=["Pack manifest, genome bundle, allowlist, and test results"],
                process_steps=[
                    "Inspect allowlist and receipt completeness",
                    "Verify strict author != verifier separation",
                    "Execute publish-audit in strict allowlist mode",
                ],
                outputs=["Signed conformance attestation and receipt"],
                customers=["security-council", "human:operator"],
            ),
            required_skills=["battery-enterprise-hub", "job-catalog-architect"],
            permitted_tools=["read_file", "ent_governance"],
            decision_rules=["Block release if author matches verifier or any finding > 0"],
            exception_handling=["Trigger ANDON_SECURITY_STOP on clean-room or allowlist violation"],
            permission_boundary_role="corp-qa-director",
            required_approvals=["corp-qa-director", "corp-ciso"],
            escalation_conditions=["Any strict publish-audit finding or missing receipt"],
            output_format="JSON conformance audit report",
            validation_tests=["pytest -q tests/test_core_integration.py"],
            accountable_owner="corp-qa-director",
        ),
        PlaybookSpec(
            playbook_id="pb-legacy-archive-migration",
            job_id="job-legacy-archive-migration",
            title="Legacy Archive Metadata Migration Playbook",
            outcome="Normalize infrequent historical archive metadata formats on operator demand",
            success_criteria=[
                "Schema fields validate against current JSON schema",
                "Original archive checksum preserved in audit log",
            ],
            sipoc=SipocContract(
                suppliers=["corp-data-governance-lead"],
                inputs=["Historical archive metadata records"],
                process_steps=[
                    "Parse legacy metadata fields",
                    "Map fields to normalized schema",
                    "Verify record counts and checksums",
                ],
                outputs=["Normalized metadata records"],
                customers=["corp-vp-data-ai"],
            ),
            required_skills=["job-catalog-architect"],
            permitted_tools=["read_file"],
            decision_rules=["Defer batch automation until volume justifies maintenance cost"],
            exception_handling=["Skip malformed record and log manual review item"],
            permission_boundary_role="corp-data-governance-lead",
            required_approvals=["corp-vp-data-ai"],
            escalation_conditions=["Checksum mismatch or schema ambiguity"],
            output_format="Normalized JSON metadata record",
            validation_tests=["pytest -q tests/test_job_catalog_and_playbooks.py"],
            accountable_owner="corp-data-governance-lead",
        ),
    ]

    return {
        "jobs": [j.to_dict() for j in jobs],
        "playbooks": [p.to_dict() for p in playbooks],
        "audit": audit_job_catalog(jobs, playbooks),
    }


def _select_pod_for_job(
    job: JobSpec,
    playbook: PlaybookSpec | None,
    pods: Sequence[Mapping[str, Any]],
) -> str:
    """Select one of the 6 workforce pods deterministically for a job."""
    pod_ids = {str(p.get("pod_id") or "") for p in pods}
    owner = (
        playbook.accountable_owner
        if playbook is not None and playbook.accountable_owner
        else (job.proposed_role_chain[0] if job.proposed_role_chain else "")
    ).lower()

    if (
        job.automation_tier == JobAutomationTier.TYPE_IV_HUMAN_ONLY
        or job.door_type == "ONE_WAY_DOOR"
    ) and "pod-01-executive-strategy" in pod_ids:
        return "pod-01-executive-strategy"
    if (
        job.automation_tier == JobAutomationTier.TYPE_III_COMPLEX
        and "pod-04-security-firewall" in pod_ids
    ):
        return "pod-04-security-firewall"
    if (
        "knowledge" in owner or "docs" in owner or "design" in owner
    ) and "pod-05-knowledge-eloquence" in pod_ids:
        return "pod-05-knowledge-eloquence"
    if (
        "pmo" in owner or "release" in owner or "delivery" in owner
    ) and "pod-06-delivery-pmo-flow" in pod_ids:
        return "pod-06-delivery-pmo-flow"
    if (
        "ciso" in owner or "security" in owner or "legal" in owner or "privacy" in owner
    ) and "pod-04-security-firewall" in pod_ids:
        return "pod-04-security-firewall"
    if "pod-02-platform-engineering" in pod_ids:
        return "pod-02-platform-engineering"
    return next((str(p.get("pod_id") or "") for p in pods if p.get("pod_id")), "pod-02-platform-engineering")


def compile_job_automation_plan(
    jobs: Sequence[JobSpec | Mapping[str, Any]],
    playbooks: Sequence[PlaybookSpec | Mapping[str, Any]],
    workforce_pods: Sequence[Mapping[str, Any]] | None = None,
) -> dict[str, Any]:
    """Map Jobs and SIPOC Playbooks to 6 Workforce Pods (span <= 7) with typed execution orders."""
    from .plugin import default_workforce_pods_snapshot

    job_specs = [j if isinstance(j, JobSpec) else JobSpec.from_dict(j) for j in jobs]
    pb_specs = [p if isinstance(p, PlaybookSpec) else PlaybookSpec.from_dict(p) for p in playbooks]
    pb_by_id = {p.playbook_id: p for p in pb_specs}

    pods: list[dict[str, Any]] = (
        [dict(p) for p in workforce_pods]
        if workforce_pods is not None
        else [dict(p) for p in default_workforce_pods_snapshot()["pods"]]
    )
    max_span = max((int(p.get("max_span_of_control", 7)) for p in pods), default=7)
    verifier_pod_id = "pod-03-quality-holdout-qa"

    orders: list[dict[str, Any]] = []
    autonomous_count = 0
    supervised_count = 0
    council_gate_count = 0
    human_blocked_count = 0

    for job in job_specs:
        pb = pb_by_id.get(job.playbook_id) if job.playbook_id else None
        pod_id = _select_pod_for_job(job, pb, pods)
        author = (
            pb.accountable_owner
            if pb is not None and pb.accountable_owner
            else (job.proposed_role_chain[0] if job.proposed_role_chain else "corp-staff-python")
        )

        if job.automation_tier == JobAutomationTier.TYPE_IV_HUMAN_ONLY or job.door_type == "ONE_WAY_DOOR":
            human_blocked_count += 1
            orders.append(
                {
                    "job_id": job.job_id,
                    "playbook_id": job.playbook_id,
                    "pod_id": pod_id,
                    "automation_tier": job.automation_tier.value,
                    "door_type": job.door_type,
                    "orchestration_kind": "human_gate",
                    "autonomous_order_allowed": False,
                    "requires_human_approval": True,
                    "order_spec": None,
                    "elastic_pool": None,
                    "formula": None,
                    "council_gate": {
                        "required": True,
                        "council_id": "release-board",
                        "door_type": job.door_type,
                    },
                }
            )
        elif job.automation_tier == JobAutomationTier.TYPE_I_TRIVIAL and job.door_type == "TWO_WAY_DOOR":
            autonomous_count += 1
            orders.append(
                {
                    "job_id": job.job_id,
                    "playbook_id": job.playbook_id,
                    "pod_id": pod_id,
                    "automation_tier": job.automation_tier.value,
                    "door_type": job.door_type,
                    "orchestration_kind": "autonomous_order",
                    "autonomous_order_allowed": True,
                    "requires_human_approval": False,
                    "order_spec": {
                        "order_id": f"order-{job.job_id}",
                        "job_id": job.job_id,
                        "playbook_id": job.playbook_id,
                        "pod_id": pod_id,
                        "mode": "autonomous",
                    },
                    "elastic_pool": {"min_active": 0, "max_active": 2, "scale_policy": "on_demand"},
                    "formula": None,
                    "council_gate": None,
                }
            )
        elif job.automation_tier == JobAutomationTier.TYPE_II_SUPERVISED and job.door_type == "TWO_WAY_DOOR":
            supervised_count += 1
            verifier = (
                "corp-qa-holdout-auditor"
                if author.casefold() == "corp-qa-director"
                else "corp-qa-director"
            )
            orders.append(
                {
                    "job_id": job.job_id,
                    "playbook_id": job.playbook_id,
                    "pod_id": pod_id,
                    "verifier_pod_id": verifier_pod_id,
                    "automation_tier": job.automation_tier.value,
                    "door_type": job.door_type,
                    "orchestration_kind": "supervised_formula",
                    "autonomous_order_allowed": True,
                    "requires_human_approval": False,
                    "order_spec": None,
                    "elastic_pool": {"min_active": 0, "max_active": 2, "scale_policy": "supervised"},
                    "formula": {
                        "formula_id": f"formula-{job.job_id}",
                        "job_id": job.job_id,
                        "playbook_id": job.playbook_id,
                        "author": author,
                        "verifier": verifier,
                        "verifier_pod_id": verifier_pod_id,
                        "author_verifier_strict": True,
                    },
                    "council_gate": None,
                }
            )
        else:
            council_gate_count += 1
            orders.append(
                {
                    "job_id": job.job_id,
                    "playbook_id": job.playbook_id,
                    "pod_id": pod_id,
                    "verifier_pod_id": verifier_pod_id,
                    "automation_tier": job.automation_tier.value,
                    "door_type": job.door_type,
                    "orchestration_kind": "council_gate",
                    "autonomous_order_allowed": False,
                    "requires_human_approval": False,
                    "order_spec": None,
                    "elastic_pool": None,
                    "formula": None,
                    "council_gate": {
                        "required": True,
                        "council_id": "security-council",
                        "verifier_pod_id": verifier_pod_id,
                        "author_verifier_strict": True,
                    },
                }
            )

    return {
        "status": "ok",
        "total_jobs": len(job_specs),
        "total_pods": len(pods),
        "max_span_of_control": max_span,
        "span_compliant": max_span <= 7,
        "autonomous_orders_count": autonomous_count,
        "supervised_formulas_count": supervised_count,
        "council_gates_count": council_gate_count,
        "human_only_blocked_count": human_blocked_count,
        "orders": orders,
        "pods": pods,
    }


def audit_job_catalog_inefficiencies(
    jobs: Sequence[JobSpec | Mapping[str, Any]],
    playbooks: Sequence[PlaybookSpec | Mapping[str, Any]] = (),
) -> dict[str, Any]:
    """Audit job catalogs for paved-over manual inefficiencies before AI automation."""
    job_specs: list[JobSpec] = []
    for raw_job in jobs:
        if isinstance(raw_job, JobSpec):
            job_specs.append(raw_job)
        elif hasattr(raw_job, "to_dict") and callable(raw_job.to_dict):
            job_specs.append(JobSpec.from_dict(raw_job.to_dict()))
        else:
            job_specs.append(JobSpec.from_dict(raw_job))

    pb_map: dict[str, PlaybookSpec] = {}
    for pb in playbooks:
        if isinstance(pb, PlaybookSpec):
            spec = pb
        elif hasattr(pb, "to_dict") and callable(pb.to_dict):
            spec = PlaybookSpec.from_dict(pb.to_dict())
        else:
            spec = PlaybookSpec.from_dict(pb)
        pb_map[spec.playbook_id] = spec

    findings: list[dict[str, str]] = []
    seen_outcomes: dict[str, str] = {}

    for job in job_specs:
        norm_outcome = " ".join(job.outcome.lower().split())
        if not norm_outcome:
            findings.append(
                {
                    "job_id": job.job_id,
                    "code": "INEFF_MISSING_MEASURABLE_OUTCOME",
                    "message": "Job lacks a concrete outcome; define target metric before automating.",
                }
            )
        elif norm_outcome in seen_outcomes:
            findings.append(
                {
                    "job_id": job.job_id,
                    "code": "INEFF_DUPLICATE_OUTCOME_SHADOW_PROCESS",
                    "message": f"Outcome duplicates job '{seen_outcomes[norm_outcome]}'; merge redundant workflows.",
                }
            )
        else:
            seen_outcomes[norm_outcome] = job.job_id

        mode = resolve_job_execution_mode(job, pb_map.get(job.playbook_id))
        if mode["conway_role_silo_detected"]:
            findings.append(
                {
                    "job_id": job.job_id,
                    "code": "INEFF_PAVED_OVER_ROLE_HANDOFF",
                    "message": "Unjustified multi-role chain mirrors manual org silos; collapse to one generalist.",
                }
            )

        pb_spec = pb_map.get(job.playbook_id)
        if job.automation_tier in {
            JobAutomationTier.TYPE_I_TRIVIAL,
            JobAutomationTier.TYPE_II_SUPERVISED,
        } and (pb_spec is None or not pb_spec.validation_tests):
            findings.append(
                {
                    "job_id": job.job_id,
                    "code": "INEFF_MISSING_DETERMINISTIC_VALIDATION",
                    "message": "Type I/II automatable job lacks deterministic validation tests.",
                }
            )
        if job.door_type == "ONE_WAY_DOOR" and pb_spec is not None and not pb_spec.escalation_conditions:
            findings.append(
                {
                    "job_id": job.job_id,
                    "code": "INEFF_ONE_WAY_DOOR_MISSING_ESCALATION",
                    "message": "ONE_WAY_DOOR job playbook omits explicit human escalation conditions.",
                }
            )

    return {
        "passed": len(findings) == 0,
        "total_jobs": len(job_specs),
        "inefficiency_count": len(findings),
        "findings": findings,
    }


__all__ = [
    "VALID_DOOR_TYPES",
    "BoundaryJustification",
    "JobAutomationTier",
    "JobSpec",
    "JobWorkHorizon",
    "PlaybookSpec",
    "SipocContract",
    "audit_job_catalog",
    "audit_job_catalog_inefficiencies",
    "compile_job_automation_plan",
    "default_job_catalog_snapshot",
    "resolve_job_execution_mode",
    "validate_playbook_spec",
]
