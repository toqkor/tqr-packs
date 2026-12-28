"""Spec-DAG Wave Planner, Spec Deltas, Bugfix Contracts, PR Merge-Danger & Retro Analyzer."""

from __future__ import annotations

import hashlib
import re
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

_SKILL_CALL_RE = re.compile(
    r'Call\s+the\s+Skill\s+tool\s+with\s+["\']([a-zA-Z0-9_-]+)["\']'
)
_SLASH_CMD_PROSE_RE = re.compile(r"(?i)\brun\s+(?:the\s+)?/[a-z0-9_-]+")


@dataclass(frozen=True, slots=True)
class SpecTicket:
    """Single ticket in a specification DAG."""

    id: str
    title: str
    blocked_by: tuple[str, ...] = ()
    reads: tuple[str, ...] = ()
    writes: tuple[str, ...] = ()
    seam: str = ""


def _bernstein_disjoint(group: Sequence[SpecTicket]) -> bool:
    """Verify pairwise Bernstein non-interference across reads/writes."""
    for idx, left in enumerate(group):
        l_reads, l_writes = set(left.reads), set(left.writes)
        for right in group[idx + 1 :]:
            r_reads, r_writes = set(right.reads), set(right.writes)
            if (l_writes & r_writes) or (l_writes & r_reads) or (l_reads & r_writes):
                return False
    return True


def _split_bernstein_subwaves(wave_tickets: list[SpecTicket]) -> list[list[str]]:
    """Split a topological wave into Bernstein-disjoint parallel sub-waves."""
    remaining = list(wave_tickets)
    subwaves: list[list[str]] = []
    while remaining:
        chosen: list[SpecTicket] = []
        deferred: list[SpecTicket] = []
        for ticket in remaining:
            if _bernstein_disjoint([*chosen, ticket]):
                chosen.append(ticket)
            else:
                deferred.append(ticket)
        if not chosen:
            chosen.append(deferred.pop(0))
        subwaves.append([t.id for t in chosen])
        remaining = deferred
    return subwaves


class SpecDAGWavePlanner:
    """Plans blocker-free parallel worktree waves from a specification ticket graph."""

    @staticmethod
    def plan_waves(tickets: Sequence[SpecTicket]) -> dict[str, Any]:
        by_id = {t.id: t for t in tickets}
        missing_refs = [
            f"{t.id}->{dep}" for t in tickets for dep in t.blocked_by if dep not in by_id
        ]
        if missing_refs:
            return {
                "valid": False,
                "error": f"Missing blocker references: {', '.join(missing_refs)}",
                "waves": [],
            }

        pending = {t.id: set(t.blocked_by) for t in tickets}
        completed: set[str] = set()
        waves: list[list[str]] = []

        while pending:
            ready_ids = sorted(tid for tid, deps in pending.items() if deps.issubset(completed))
            if not ready_ids:
                return {
                    "valid": False,
                    "error": f"Dependency cycle detected among tickets: {sorted(pending.keys())}",
                    "waves": [],
                }
            ready_tickets = [by_id[tid] for tid in ready_ids]
            for subwave in _split_bernstein_subwaves(ready_tickets):
                waves.append(subwave)
                for tid in subwave:
                    completed.add(tid)
                    pending.pop(tid, None)

        worktree_branches = {t.id: f"worktree/{t.id.lower().replace(' ', '-')}" for t in tickets}
        return {
            "valid": True,
            "ticket_count": len(tickets),
            "wave_count": len(waves),
            "waves": waves,
            "worktree_branches": worktree_branches,
            "integration_order": [tid for wave in waves for tid in wave],
        }


@dataclass(frozen=True, slots=True)
class RetroMistakeItem:
    """Mistake observed during a coding session for `/retro` classification."""

    description: str
    is_deterministic: bool = True
    suggested_check: str = ""
    axis: str = "automated_checks"


POCOCK_RETRO_AXES: tuple[str, ...] = (
    "navigation",
    "automated_checks",
    "coding_standards",
    "tool_economy",
    "information_access",
)


class RetroSessionAnalyzer:
    """Sorts session mistakes into Mechanical (computer says no) vs Judgment (written rule)."""

    @staticmethod
    def analyze(
        mistakes: Sequence[RetroMistakeItem],
        *,
        has_repo_guardrails: bool = True,
    ) -> dict[str, Any]:
        mechanical: list[dict[str, str]] = []
        judgment: list[dict[str, str]] = []
        by_axis: dict[str, int] = dict.fromkeys(POCOCK_RETRO_AXES, 0)

        for item in mistakes:
            ax = item.axis if item.axis in by_axis else "automated_checks"
            by_axis[ax] += 1
            if item.is_deterministic:
                target = item.suggested_check or "ruff/pre-commit/CI deterministic check"
                mechanical.append(
                    {
                        "description": item.description,
                        "action": "PROMOTE_TO_DETERMINISTIC_CHECK",
                        "target": target,
                        "axis": ax,
                    }
                )
            else:
                judgment.append(
                    {
                        "description": item.description,
                        "action": "KEEP_AS_CONCISE_RULE",
                        "axis": ax,
                    }
                )

        findings: list[str] = []
        if not has_repo_guardrails:
            findings.append(
                "MISSING_REPO_GUARDRAILS: Repo has zero automated guardrails; add pre-commit/CI checks."
            )

        return {
            "mechanical_count": len(mechanical),
            "judgment_count": len(judgment),
            "mechanical_promotions": mechanical,
            "judgment_rules": judgment,
            "by_axis": by_axis,
            "missing_guardrails_finding": not has_repo_guardrails,
            "findings": findings,
        }


@dataclass(frozen=True, slots=True)
class PRMergeDangerReport:
    """Structured 3-part PR description with One-Way vs Two-Way Door merge danger."""

    door_type: str
    risk_level: str
    has_all_three_parts: bool
    missing_parts: tuple[str, ...] = field(default_factory=tuple)
    visual_kind: str = ""
    visual_summary: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def classify_pr_merge_danger(
    *,
    visual_summary: str,
    visual_kind: str,
    before_evidence: str,
    after_evidence: str,
    touches_schema_or_public_api: bool = False,
    reversible_via_revert: bool = True,
    blast_radius_files: int = 1,
) -> PRMergeDangerReport:
    """Classify PR as ONE_WAY_DOOR vs TWO_WAY_DOOR and verify the 3 mandatory PR sections."""
    missing: list[str] = []
    if not visual_summary.strip():
        missing.append("visual_summary")
    if not before_evidence.strip():
        missing.append("before_evidence")
    if not after_evidence.strip():
        missing.append("after_evidence")

    is_one_way = (not reversible_via_revert) or (
        touches_schema_or_public_api and blast_radius_files >= 5
    )
    door_type = "ONE_WAY_DOOR" if is_one_way else "TWO_WAY_DOOR"
    risk_level = "HIGH" if is_one_way else ("MEDIUM" if blast_radius_files >= 5 else "LOW")
    return PRMergeDangerReport(
        door_type=door_type,
        risk_level=risk_level,
        has_all_three_parts=len(missing) == 0,
        missing_parts=tuple(missing),
        visual_kind=visual_kind,
        visual_summary=visual_summary,
    )


def _extract_skill_meta_and_calls(skill_md: Path) -> tuple[bool, list[str], list[str]]:
    raw = skill_md.read_text(encoding="utf-8", errors="replace")
    is_command = False
    body = raw
    if raw.startswith("---"):
        parts = raw.split("---", 2)
        if len(parts) >= 3:
            body = parts[2]
            is_command = "disable-model-invocation: true" in parts[1].lower()

    called = [m.group(1) for m in _SKILL_CALL_RE.finditer(body)]
    prose_warns = [m.group(0) for m in _SLASH_CMD_PROSE_RE.finditer(body)]
    return is_command, called, prose_warns


def audit_command_discipline_graph(skills_dir: Path | str) -> dict[str, Any]:
    """Verify Command skills (`disable-model-invocation: true`) never invoke other Commands."""
    root = Path(skills_dir).resolve()
    roles: dict[str, str] = {}
    edges: dict[str, list[str]] = {}
    prose_warnings: list[dict[str, str]] = []

    if root.is_dir():
        for skill_md in sorted(root.glob("*/SKILL.md")):
            name = skill_md.parent.name
            is_cmd, calls, p_warns = _extract_skill_meta_and_calls(skill_md)
            roles[name] = "COMMAND" if is_cmd else "DISCIPLINE"
            edges[name] = calls
            for pw in p_warns:
                prose_warnings.append({"skill": name, "snippet": pw})

    violations: list[dict[str, str]] = []
    for caller, targets in edges.items():
        if roles.get(caller) != "COMMAND":
            continue
        for target in targets:
            if roles.get(target) == "COMMAND":
                violations.append(
                    {
                        "caller": caller,
                        "target": target,
                        "rule": "COMMAND_CANNOT_CALL_COMMAND",
                    }
                )

    return {
        "passed": len(violations) == 0,
        "skills_scanned": len(roles),
        "commands_count": sum(1 for r in roles.values() if r == "COMMAND"),
        "disciplines_count": sum(1 for r in roles.values() if r == "DISCIPLINE"),
        "violations": violations,
        "prose_invocation_warnings": prose_warnings,
    }


def check_smart_zone_budget(estimated_tokens: int, *, limit: int = 150_000) -> dict[str, Any]:
    """Warn when planning/grilling session exceeds ~150k smart-zone ceiling."""
    return {
        "estimated_tokens": estimated_tokens,
        "limit": limit,
        "within_smart_zone": estimated_tokens <= limit,
    }


def split_spec_to_tickets(
    spec_title: str,
    features: Sequence[str],
    *,
    mode: str = "tracer_bullet",
) -> dict[str, Any]:
    """Decompose a spec into tracer-bullet vertical slices or expand-and-contract steps."""
    tickets: list[dict[str, Any]] = []
    if mode == "expand_and_contract":
        for idx, feat in enumerate(features, start=1):
            base = f"T{idx}"
            tickets.extend(
                [
                    {
                        "id": f"{base}-EXP",
                        "title": f"{feat}: expand dual-write/schema",
                        "phase": "expand",
                        "blocked_by": [],
                    },
                    {
                        "id": f"{base}-MIG",
                        "title": f"{feat}: backfill and switch reads",
                        "phase": "backfill_and_migrate",
                        "blocked_by": [f"{base}-EXP"],
                    },
                    {
                        "id": f"{base}-CON",
                        "title": f"{feat}: contract legacy path",
                        "phase": "contract",
                        "blocked_by": [f"{base}-MIG"],
                    },
                ]
            )
    else:
        for idx, feat in enumerate(features, start=1):
            tickets.append(
                {
                    "id": f"T{idx}",
                    "title": f"{spec_title} -- {feat} (vertical slice)",
                    "slice_type": "vertical_tracer_bullet",
                    "layers": ["schema", "domain", "api", "test"],
                    "blocked_by": [],
                }
            )
    return {"spec_title": spec_title, "mode": mode, "tickets": tickets}


def route_pocock_workflow(task: str) -> dict[str, Any]:
    """Route task to full_spec_flow, medium_scoped_flow, or tiny_direct_flow."""
    lower = task.lower()
    if any(k in lower for k in ("architecture", "multi-tenant", "billing", "migration", "design")):
        return {
            "route": "full_spec_flow",
            "skills": [
                "grill-with-docs",
                "to-spec",
                "to-tickets",
                "implement-spec",
                "code-review",
                "retro",
            ],
        }
    if any(k in lower for k in ("typo", "rename", "docstring", "readme", "small", "tiny")):
        return {"route": "tiny_direct_flow", "skills": ["tdd", "code-review"]}
    return {"route": "medium_scoped_flow", "skills": ["grilling", "tdd", "code-review", "retro"]}


@dataclass(frozen=True, slots=True)
class SDDPatternChoice:
    """Recommended SDD pattern family with evidence provenance."""

    change_type: str
    pattern_family: str
    provenance: str
    noise_band_pp: int = 10
    rationale: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def select_sdd_pattern_family(
    *,
    change_type: str,
    has_failing_test: bool = False,
    team_size: str = "team",
    high_compliance: bool = False,
) -> SDDPatternChoice:
    """Select SDD pattern by change type first, then compliance and team size."""
    ct = change_type.strip().lower()
    if ct == "bug_fix":
        return SDDPatternChoice(
            change_type=ct,
            pattern_family="bugfix_template",
            provenance="measured" if has_failing_test else "recommendation",
            rationale="Bounded bug fixes match full-spec merge rates (~90% within +/-10pp) with 3-heading regression protection.",
        )
    if ct == "brownfield_feature":
        return SDDPatternChoice(
            change_type=ct,
            pattern_family="spec_delta",
            provenance="recommendation",
            rationale="Brownfield features gain +20-30pp over unspec'd control; deltas keep 2nd-change edits maintainable.",
        )
    if ct == "cross_component":
        return SDDPatternChoice(
            change_type=ct,
            pattern_family="spec_delta" if not high_compliance else "full_application",
            provenance="docs",
            rationale="Multi-repo coordination requires explicit linked versioned deltas + stale-base guards.",
        )
    if team_size == "solo" and not high_compliance:
        return SDDPatternChoice(
            change_type=ct,
            pattern_family="lean_single_file",
            provenance="recommendation",
            rationale="Solo low-compliance greenfield avoids 2-3x token overhead of full multi-artifact ceremony.",
        )
    return SDDPatternChoice(
        change_type=ct,
        pattern_family="full_application",
        provenance="measured",
        rationale="Fluid greenfield/high-compliance benefits from Constitution + Specify + Plan + Tasks gates.",
    )


@dataclass(frozen=True, slots=True)
class BugfixSpecContract:
    """Kiro-style 3-heading bugfix contract preserving unchanged legacy behavior."""

    title: str
    current_behavior: str
    expected_behavior: str
    unchanged_behavior: str
    regression_test: str

    def validate(self) -> dict[str, Any]:
        errors: list[str] = []
        if "WHEN" not in self.current_behavior or "THEN" not in self.current_behavior:
            errors.append("current_behavior must follow 'WHEN <cond> THEN <wrong>' format.")
        if "SHALL" not in self.expected_behavior:
            errors.append("expected_behavior must contain 'SHALL'.")
        if "SHALL CONTINUE TO" not in self.unchanged_behavior:
            errors.append("unchanged_behavior must contain 'SHALL CONTINUE TO'.")
        if not self.regression_test.strip():
            errors.append("regression_test path is required.")
        return {"valid": len(errors) == 0, "errors": errors}

    def to_markdown(self) -> str:
        return (
            f"**Bugfix:** {self.title}\n"
            f"Current behavior:    {self.current_behavior}\n"
            f"Expected:            {self.expected_behavior}\n"
            f"Unchanged:           {self.unchanged_behavior}\n"
            f"Regression test:     {self.regression_test}\n"
        )

    @classmethod
    def from_markdown(cls, text: str) -> BugfixSpecContract:
        fields: dict[str, str] = {
            "title": "",
            "current_behavior": "",
            "expected_behavior": "",
            "unchanged_behavior": "",
            "regression_test": "",
        }
        prefixes = {
            "**Bugfix:**": "title",
            "Current behavior:": "current_behavior",
            "Expected:": "expected_behavior",
            "Unchanged:": "unchanged_behavior",
            "Regression test:": "regression_test",
        }
        for line in text.splitlines():
            stripped = line.strip()
            for pre, key in prefixes.items():
                if stripped.startswith(pre):
                    fields[key] = stripped[len(pre) :].strip()
        return cls(**fields)


@dataclass(frozen=True, slots=True)
class RequirementBlock:
    """Consolidated spec requirement block with content hash for optimistic concurrency."""

    name: str
    text: str
    scenarios: tuple[str, ...] = ()

    @property
    def sha256(self) -> str:
        payload = f"{self.name}\n{self.text}\n" + "\n".join(self.scenarios)
        return hashlib.sha256(payload.encode()).hexdigest()


@dataclass(frozen=True, slots=True)
class SpecDeltaAmendment:
    """OpenSpec-style ADDED / MODIFIED / REMOVED amendment delta."""

    op: str
    requirement_name: str
    base_sha256: str = ""
    new_text: str = ""
    new_scenarios: tuple[str, ...] = ()


class SpecDeltaEngine:
    """Applies spec deltas while enforcing OpenSpec Issue #1246 and #1387 guards."""

    def __init__(self, requirements: dict[str, RequirementBlock] | None = None) -> None:
        self.requirements: dict[str, RequirementBlock] = dict(requirements or {})

    def apply(self, delta: SpecDeltaAmendment) -> dict[str, Any]:
        op = delta.op.upper()
        cur = self.requirements.get(delta.requirement_name)
        if op == "ADDED":
            if cur is not None:
                return {"applied": False, "error_code": "ALREADY_EXISTS"}
            self.requirements[delta.requirement_name] = RequirementBlock(
                name=delta.requirement_name,
                text=delta.new_text,
                scenarios=delta.new_scenarios,
            )
            return {"applied": True, "op": op}

        if cur is None:
            return {"applied": False, "error_code": "MISSING_REQUIREMENT"}
        if delta.base_sha256 != cur.sha256:
            return {
                "applied": False,
                "error_code": "ISSUE_1387_STALE_BASE",
                "detail": "Delta base_sha256 does not match current consolidated requirement.",
            }
        if op == "REMOVED":
            del self.requirements[delta.requirement_name]
            return {"applied": True, "op": op}

        missing_scenarios = set(cur.scenarios) - set(delta.new_scenarios)
        if missing_scenarios:
            return {
                "applied": False,
                "error_code": "ISSUE_1246_SCENARIO_LOSS",
                "missing_scenarios": sorted(missing_scenarios),
            }
        self.requirements[delta.requirement_name] = RequirementBlock(
            name=delta.requirement_name,
            text=delta.new_text,
            scenarios=delta.new_scenarios,
        )
        return {"applied": True, "op": op}


_IMPL_LEAK_RE = re.compile(
    r"(?:src/[a-zA-Z0-9_./]+\.py|\bdef\s+[a-zA-Z_][a-zA-Z0-9_]*\s*\(|\bline\s+\d+\b)"
)


def detect_spec_decay_and_drift(
    *,
    spec_text: str,
    spec_commits: int,
    code_commits_since_spec: int,
    tests_passing: bool,
) -> dict[str, Any]:
    """Classify Spec Decay vs Implementation Drift."""
    impl_leaks = len(_IMPL_LEAK_RE.findall(spec_text))
    if code_commits_since_spec > 0 and tests_passing and (spec_commits <= 1 or impl_leaks > 0):
        classification = "SPEC_DECAY"
    elif not tests_passing and code_commits_since_spec == 0:
        classification = "IMPLEMENTATION_DRIFT"
    else:
        classification = "ALIGNED"
    return {
        "classification": classification,
        "spec_commits": spec_commits,
        "code_commits_since_spec": code_commits_since_spec,
        "impl_detail_leaks": impl_leaks,
    }
