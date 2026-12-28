"""Spec Kit: Specification-Driven Development (SDD) Engine for TQR.

Implements the 6-phase SDD lifecycle:
Constitution -> Specify -> Clarify -> Plan -> Tasks -> Converge.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass, field
from itertools import pairwise
from typing import Any

_CRIT_CHECKBOX_RE = re.compile(r"^-\s*\[[ xX]\]\s*")
_VAGUE_CRIT_RES: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (w, re.compile(rf"\b{w}\b"))
    for w in ("fast", "intuitive", "user-friendly", "flexible", "robust", "efficient", "seamless")
)
_RELAY_ROLE_RES: tuple[re.Pattern[str], ...] = tuple(
    re.compile(rf"\b{re.escape(role)}\b")
    for role in ("pm", "product manager", "analyst", "developer", "qa", "reviewer")
)
_WORD_3PLUS_RE = re.compile(r"\b[a-zA-Z_0-9]{3,}\b")

PROPOSAL_RATIONALE_LAYERS: tuple[tuple[str, str, tuple[str, ...]], ...] = (
    (
        "layer_1_fundamentals",
        "CS / OS / Protocol Fundamentals",
        (
            "cs / os / protocol",
            "cs/os/protocol",
            "cs / os fundamentals",
            "computer science",
            "os / protocol",
            "kernel fundamentals",
            "protocol fundamentals",
            "runtime fundamentals",
            "memory architecture fundamentals",
            "systems fundamentals",
            "type-system fundamentals",
            "cryptographic fundamentals",
            "first-principles laws",
            "domain axioms",
            "1. cs / os",
        ),
    ),
    (
        "layer_2_failure_mode",
        "Threat Model / Failure Mode",
        (
            "threat model / failure mode",
            "threat model",
            "failure mode",
            "failure modes",
            "pre-mortem failure",
            "risks & asymmetry",
            "attack vector",
            "exploit chain",
            "race window",
            "silent degradation",
            "2. threat model",
        ),
    ),
    (
        "layer_3_tradeoffs",
        "Engineering Trade-off & Design Choice",
        (
            "engineering trade-off",
            "engineering tradeoff",
            "alternatives matrix",
            "via negativa",
            "reversibility door",
            "trade-off",
            "trade-offs",
            "tradeoff",
            "design choice",
            "chosen solution",
            "rejected alternative",
            "major-version compatibility",
            "major version",
            "3. engineering trade-off",
        ),
    ),
    (
        "layer_4_implementation",
        "Language Runtime & Stdlib Implementation",
        (
            "language runtime & stdlib",
            "runtime & stdlib",
            "cpython & stdlib",
            "cpython / stdlib",
            "stdlib implementation",
            "operational mechanism",
            "ownership bindings",
            "implementation details",
            "implementation mechanics",
            "cpython mechanics",
            "4. language runtime",
            "4. cpython",
            "4. runtime & stdlib",
        ),
    ),
    (
        "layer_5_edge_cases",
        "SDK / Package Use Cases & Edge Cases",
        (
            "sdk / package use cases",
            "package use cases",
            "stress edge cases",
            "falsifiable kill",
            "kill criteria",
            "use cases & edge cases",
            "production use cases",
            "edge cases",
            "5. sdk / package",
        ),
    ),
)

GENERIC_RATIONALE_LAYERS: tuple[tuple[str, str, str], ...] = (
    (
        "First-Principles Laws & Domain Axioms",
        "Explain the physical, economic, legal, or human-behavior invariants governing the problem.",
        "1. First-Principles Laws & Domain Axioms",
    ),
    (
        "Pre-Mortem Failure Modes, Risks & Asymmetry",
        "Assume failure 12 months later; trace the causal failure cascade and downside asymmetry.",
        "2. Pre-Mortem Failure Modes, Risks & Asymmetry",
    ),
    (
        "Alternatives Matrix, Via Negativa & Reversibility Door",
        "Compare >= 2 alternatives (plus Via Negativa subtraction) and classify One-Way vs Two-Way Door.",
        "3. Alternatives Matrix, Via Negativa & Reversibility Door",
    ),
    (
        "Concrete Operational Mechanism & Ownership Bindings",
        "Specify exact workflows, budget caps, SLAs, incentives, and a single-threaded owner.",
        "4. Concrete Operational Mechanism & Ownership Bindings",
    ),
    (
        "Stress Edge Cases, Metrics & Falsifiable Kill Criteria",
        "Define boundary scenarios, leading metrics, and explicit numeric abort/rollback triggers.",
        "5. Stress Edge Cases, Metrics & Falsifiable Kill Criteria",
    ),
)


@dataclass
class ConstitutionRule:
    """A project-level invariant or constraint."""

    id: str
    title: str
    constraint: str
    severity: str = "error"


@dataclass
class Constitution:
    """Project-level rules and invariants that all specifications must obey."""

    rules: list[ConstitutionRule] = field(default_factory=list)

    @classmethod
    def default(cls) -> Constitution:
        return cls(
            rules=[
                ConstitutionRule(
                    id="RULE-01",
                    title="Gate 0 Mandatory",
                    constraint="Agent CLI and all subagents MUST check Gate 0 first on every turn.",
                ),
                ConstitutionRule(
                    id="RULE-03",
                    title="Deterministic Execution Guard",
                    constraint="Never run fragmented probing commands; write deterministic batch scripts.",
                ),
                ConstitutionRule(
                    id="RULE-15",
                    title="Zero shell=True Subprocess",
                    constraint="Never call subprocess with shell=True or unvalidated shell pipes.",
                ),
                ConstitutionRule(
                    id="RULE-20",
                    title="Context-Mode & Zero-Dump",
                    constraint="Never dump raw files or logs into context; return concise derived summaries only.",
                ),
                ConstitutionRule(
                    id="RULE-21",
                    title="Hook Silent Truncation Ceiling",
                    constraint="All agent hooks must adhere to 8,000-character ceiling.",
                ),
                ConstitutionRule(
                    id="RULE-32",
                    title="First-Principles 5-Layer Proposal Rationale",
                    constraint=(
                        "Engineering proposals, migrations, refactorings, and coding blueprints "
                        "must explain key decisions from general to specific across all 5 rationale layers."
                    ),
                ),
            ]
        )

    def check_compliance(self, text: str) -> list[str]:
        """Check if a specification or plan text violates any constitutional rule."""
        violations = []
        lowered = text.lower()
        if "shell=true" in lowered:
            violations.append("Violation of RULE-15: explicit 'shell=True' found in proposal.")
        if "curl | bash" in lowered or "wget -o - | sh" in lowered:
            violations.append("Violation of RULE-15: unvalidated shell pipe detected.")
        if "bypass gate 0" in lowered or "skip gate0" in lowered:
            violations.append("Violation of RULE-01: proposal attempts to bypass Gate 0 invariant.")
        return violations


@dataclass
class Specification:
    """Structured feature specification."""

    title: str
    overview: str
    user_stories: list[str] = field(default_factory=list)
    acceptance_criteria: list[str] = field(default_factory=list)
    non_functional: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Specification:
        return cls(
            title=str(data.get("title", "")),
            overview=str(data.get("overview", "")),
            user_stories=list(data.get("user_stories", [])),
            acceptance_criteria=list(data.get("acceptance_criteria", [])),
            non_functional=list(data.get("non_functional", [])),
        )

    def to_markdown(self) -> str:
        lines = [f"# Specification: {self.title}", "", "## Overview", self.overview, ""]
        if self.user_stories:
            lines.append("## User Stories")
            for story in self.user_stories:
                lines.append(f"- {story}")
            lines.append("")
        if self.acceptance_criteria:
            lines.append("## Acceptance Criteria")
            for crit in self.acceptance_criteria:
                lines.append(f"- [ ] {crit}")
            lines.append("")
        if self.non_functional:
            lines.append("## Non-Functional Requirements")
            for req in self.non_functional:
                lines.append(f"- {req}")
            lines.append("")
        return "\n".join(lines)

    @classmethod
    def from_markdown(cls, text: str) -> Specification:
        title = "Untitled Specification"
        user_stories: list[str] = []
        acceptance_criteria: list[str] = []
        non_functional: list[str] = []
        current_section: str | None = None
        overview_lines: list[str] = []

        for line in text.splitlines():
            line_str = line.strip()
            if line_str.startswith("# Specification:"):
                title = line_str.replace("# Specification:", "").strip()
            elif line_str.startswith("## Overview"):
                current_section = "overview"
            elif line_str.startswith("## User Stories"):
                current_section = "stories"
            elif line_str.startswith("## Acceptance Criteria"):
                current_section = "criteria"
            elif line_str.startswith("## Non-Functional Requirements"):
                current_section = "non_functional"
            elif line_str.startswith("## "):
                current_section = None
            elif current_section == "overview" and line_str:
                overview_lines.append(line_str)
            elif current_section == "stories" and line_str.startswith("-"):
                user_stories.append(line_str.lstrip("- *").strip())
            elif current_section == "criteria" and line_str.startswith("-"):
                crit = _CRIT_CHECKBOX_RE.sub("", line_str).strip()
                if crit:
                    acceptance_criteria.append(crit)
            elif current_section == "non_functional" and line_str.startswith("-"):
                non_functional.append(line_str.lstrip("- *").strip())

        return cls(
            title=title,
            overview=" ".join(overview_lines),
            user_stories=user_stories,
            acceptance_criteria=acceptance_criteria,
            non_functional=non_functional,
        )


@dataclass
class IntentDocument:
    """Phase 0 Intent artifact capturing problem statement, measurable value, and non-goals."""

    title: str
    problem_statement: str
    success_metrics: list[str] = field(default_factory=list)
    non_goals: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_markdown(self) -> str:
        lines = [f"# Intent: {self.title}", "", "## Problem Statement", self.problem_statement, ""]
        if self.success_metrics:
            lines.append("## Success Metrics")
            for metric in self.success_metrics:
                lines.append(f"- {metric}")
            lines.append("")
        if self.non_goals:
            lines.append("## Non-Goals")
            for ng in self.non_goals:
                lines.append(f"- {ng}")
            lines.append("")
        return "\n".join(lines)

    @classmethod
    def from_markdown(cls, text: str) -> IntentDocument:
        title = "Untitled Intent"
        section = ""
        prob_lines: list[str] = []
        metrics: list[str] = []
        non_goals: list[str] = []
        for raw in text.splitlines():
            line = raw.strip()
            if line.startswith("# Intent:"):
                title = line.replace("# Intent:", "").strip()
            elif line.startswith("## Problem Statement"):
                section = "problem"
            elif line.startswith("## Success Metrics"):
                section = "metrics"
            elif line.startswith("## Non-Goals"):
                section = "non_goals"
            elif line.startswith("## "):
                section = ""
            elif section == "problem" and line:
                prob_lines.append(line)
            elif section == "metrics" and line.startswith("-"):
                metrics.append(line.lstrip("- *").strip())
            elif section == "non_goals" and line.startswith("-"):
                non_goals.append(line.lstrip("- *").strip())
        return cls(
            title=title,
            problem_statement=" ".join(prob_lines),
            success_metrics=metrics,
            non_goals=non_goals,
        )


@dataclass
class ClarificationReport:
    """Report generated during the Clarify phase of SDD."""

    is_ready: bool
    ambiguities: list[str] = field(default_factory=list)
    missing_edge_cases: list[str] = field(default_factory=list)
    constitutional_conflicts: list[str] = field(default_factory=list)
    beginner_value_questions: list[str] = field(default_factory=list)

    def summary(self) -> str:
        status = "READY" if self.is_ready else "NEEDS_CLARIFICATION"
        lines = [f"Clarification Status: {status}"]
        for label, items in (
            ("Ambiguities:", self.ambiguities),
            ("Missing Edge Cases:", self.missing_edge_cases),
            ("Constitutional Conflicts:", self.constitutional_conflicts),
            ("Beginner & Value Questions:", self.beginner_value_questions),
        ):
            if items:
                lines.append(label)
                for item in items:
                    lines.append(f"  - {item}")
        return "\n".join(lines)


def _collect_beginner_value_questions(all_text: str) -> list[str]:
    questions: list[str] = []
    if "remove" not in all_text and "delete" not in all_text and "simplif" not in all_text:
        questions.append(
            "Subtract before add: Can this requirement be solved by simplifying or removing existing complexity?"
        )
    if "empty" not in all_text and "zero" not in all_text and "null" not in all_text:
        questions.append(
            "Zero-state check: What is the expected behavior when inputs or state stores are empty?"
        )
    if "metric" not in all_text and "measure" not in all_text and "pass" not in all_text:
        questions.append(
            "Value proof: What deterministic sensor or user outcome proves real value without manual relay?"
        )
    return questions[:3]


def clarify_spec(
    spec: Specification, constitution: Constitution | None = None
) -> ClarificationReport:
    """Analyze a specification for clarity, testability, edge cases, and constitutional compliance."""
    if constitution is None:
        constitution = Constitution.default()

    ambiguities: list[str] = []
    missing_edge_cases: list[str] = []

    if not spec.title.strip() or spec.title == "Untitled Specification":
        ambiguities.append("Specification title is missing or generic.")
    if len(spec.overview.strip()) < 20:
        ambiguities.append("Specification overview is too brief (less than 20 characters).")
    if not spec.acceptance_criteria:
        ambiguities.append("No acceptance criteria defined; cannot verify completion.")

    for crit in spec.acceptance_criteria:
        crit_lower = crit.lower()
        found_vague = [w for w, pat in _VAGUE_CRIT_RES if pat.search(crit_lower)]
        if found_vague:
            ambiguities.append(
                f"Criterion '{crit}' contains vague qualitative terms: {', '.join(found_vague)}. Make it measurable."
            )

    all_text = f"{spec.overview} {' '.join(spec.user_stories)} {' '.join(spec.acceptance_criteria)}".lower()
    if "error" not in all_text and "fail" not in all_text and "invalid" not in all_text:
        missing_edge_cases.append("No error handling or invalid input behavior specified.")
    if "concurrency" not in all_text and "parallel" not in all_text and "race" not in all_text:
        missing_edge_cases.append("Concurrency / race condition handling not addressed.")

    conflicts = constitution.check_compliance(all_text)
    beginner_questions = _collect_beginner_value_questions(all_text)
    is_ready = len(ambiguities) == 0 and len(conflicts) == 0

    return ClarificationReport(
        is_ready=is_ready,
        ambiguities=ambiguities,
        missing_edge_cases=missing_edge_cases,
        constitutional_conflicts=conflicts,
        beginner_value_questions=beginner_questions,
    )


@dataclass
class PlanTask:
    """Actionable unit of work in an implementation plan."""

    id: str
    title: str
    dependencies: list[str] = field(default_factory=list)
    description: str = ""
    status: str = "pending"


@dataclass
class ImplementationPlan:
    """Execution plan generated from a validated specification."""

    spec_title: str
    architecture_summary: str
    components_affected: list[str] = field(default_factory=list)
    tasks: list[PlanTask] = field(default_factory=list)
    handoff_collapse_notes: list[str] = field(default_factory=list)

    def to_markdown(self) -> str:
        lines = [
            f"# Implementation Plan: {self.spec_title}",
            "",
            "## Architecture Summary",
            self.architecture_summary,
            "",
            "## Components Affected",
            ", ".join(self.components_affected) if self.components_affected else "None specified",
            "",
            "## Tasks",
        ]
        for task in self.tasks:
            dep_str = f" (Depends on: {', '.join(task.dependencies)})" if task.dependencies else ""
            lines.append(
                f"- [{'x' if task.status == 'done' else ' '}] **{task.id}**: {task.title}{dep_str}"
            )
            if task.description:
                lines.append(f"  _{task.description}_")
        if self.handoff_collapse_notes:
            lines.extend(["", "## Stage 0 Handoff Collapse Advisories"])
            for note in self.handoff_collapse_notes:
                lines.append(f"- {note}")
        return "\n".join(lines)


def detect_redundant_handoffs(spec: Specification) -> list[str]:
    """Detect multi-hop human/role relay chains suitable for Stage 0 Spec+Harness collapse."""
    combined = " ".join([spec.overview, *spec.user_stories, *spec.acceptance_criteria]).lower()
    notes: list[str] = []
    if "->" in combined or "handoff" in combined or "relay" in combined:
        notes.append(
            "Detected sequential relay/handoff chain: collapse intermediate role handoffs into a single verified Spec + Harness loop."
        )
    relay_roles = sum(1 for pat in _RELAY_ROLE_RES if pat.search(combined))
    if relay_roles >= 3:
        notes.append(
            f"Found {relay_roles} human relay roles in spec: consolidate into Spec -> Code -> Deterministic Sensor."
        )
    return notes


def plan_spec(
    spec: Specification,
    components_affected: list[str] | None = None,
    constitution: Constitution | None = None,
) -> ImplementationPlan:
    """Generate a structured implementation plan with dependency-ordered tasks from a specification."""
    _ = constitution
    if components_affected is None:
        components_affected = ["core", "api", "tests"]

    tasks: list[PlanTask] = [
        PlanTask(
            id="TASK-01",
            title="Pre-flight validation and architectural scaffolding",
            dependencies=[],
            description="Establish data structures and safety boundaries.",
        )
    ]

    prev_id = "TASK-01"
    for idx, crit in enumerate(spec.acceptance_criteria, start=2):
        task_id = f"TASK-{idx:02d}"
        tasks.append(
            PlanTask(
                id=task_id,
                title=f"Implement: {crit[:60]}",
                dependencies=[prev_id],
                description=crit,
            )
        )
        prev_id = task_id

    verify_id = f"TASK-{len(tasks) + 1:02d}"
    tasks.append(
        PlanTask(
            id=verify_id,
            title="Comprehensive unit, property, and fuzz verification",
            dependencies=[prev_id],
            description="Verify test suite passes and formal invariants hold.",
        )
    )

    return ImplementationPlan(
        spec_title=spec.title,
        architecture_summary=f"Plan to deliver '{spec.title}' obeying Gate 0 and SDD convergence.",
        components_affected=components_affected,
        tasks=tasks,
        handoff_collapse_notes=detect_redundant_handoffs(spec),
    )


@dataclass
class ConvergenceReport:
    """Report measuring code convergence against specification acceptance criteria."""

    converged: bool
    confidence_score: float
    passed_criteria: list[str] = field(default_factory=list)
    failed_criteria: list[str] = field(default_factory=list)

    def summary(self) -> str:
        status = "CONVERGED" if self.converged else "DIVERGENT"
        lines = [
            f"Status: {status} (Confidence: {self.confidence_score * 100:.1f}%)",
            f"Passed: {len(self.passed_criteria)}",
            f"Failed / Missing: {len(self.failed_criteria)}",
        ]
        for p in self.passed_criteria:
            lines.append(f"  [PASS] {p}")
        for f in self.failed_criteria:
            lines.append(f"  [FAIL] {f}")
        return "\n".join(lines)


def verify_convergence(spec: Specification, diff_or_code: str) -> ConvergenceReport:
    """Verify if a code diff or implementation satisfies the specification's acceptance criteria."""
    passed: list[str] = []
    failed: list[str] = []
    lowered_code = diff_or_code.lower()
    stopwords = {
        "support",
        "handle",
        "provide",
        "allow",
        "with",
        "from",
        "that",
        "this",
        "must",
        "should",
        "using",
        "when",
    }

    for crit in spec.acceptance_criteria:
        raw_words = list(_WORD_3PLUS_RE.findall(crit.lower()))
        meaningful = [w for w in raw_words if w not in stopwords]
        target_words = meaningful if meaningful else raw_words
        matched_words = [w for w in target_words if w in lowered_code]
        if (
            target_words
            and len(matched_words) >= 1
            and (len(matched_words) / len(target_words)) >= 0.33
        ):
            passed.append(crit)
        else:
            failed.append(crit)

    total = len(spec.acceptance_criteria)
    score = (len(passed) / total) if total > 0 else 1.0
    converged = len(failed) == 0 and total > 0
    return ConvergenceReport(
        converged=converged,
        confidence_score=round(score, 3),
        passed_criteria=passed,
        failed_criteria=failed,
    )


@dataclass
class ProposalRationaleReport:
    """Verification report for the 5-layer General-to-Specific proposal rationale standard."""

    passed: bool
    score: float
    proposal_type: str
    sections_evaluated: int
    present_layers: list[str] = field(default_factory=list)
    missing_layers: list[str] = field(default_factory=list)
    order_preserved: bool = True
    order_violations: list[str] = field(default_factory=list)
    shallow_warnings: list[str] = field(default_factory=list)
    constitutional_conflicts: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def summary(self) -> str:
        status = "PASS" if self.passed else "NEEDS_RATIONALE"
        lines = [
            f"Proposal Rationale Status: {status} (Score: {self.score:.1f}/100.0, Type: {self.proposal_type})",
            f"Present Layers ({len(self.present_layers)}/{len(PROPOSAL_RATIONALE_LAYERS)}): {', '.join(self.present_layers) or 'None'}",
        ]
        if self.missing_layers:
            lines.append(f"Missing Layers: {', '.join(self.missing_layers)}")
        if self.order_violations:
            lines.append("Order Violations:")
            for v in self.order_violations:
                lines.append(f"  - {v}")
        if self.shallow_warnings:
            lines.append("Shallow Content Warnings:")
            for w in self.shallow_warnings:
                lines.append(f"  - {w}")
        if self.constitutional_conflicts:
            lines.append("Constitutional Conflicts:")
            for c in self.constitutional_conflicts:
                lines.append(f"  - {c}")
        return "\n".join(lines)


def _find_first_layer_offset(lowered_text: str, aliases: tuple[str, ...]) -> int | None:
    best_pos: int | None = None
    for alias in aliases:
        idx = lowered_text.find(alias)
        if idx != -1 and (best_pos is None or idx < best_pos):
            best_pos = idx
    return best_pos


def _extract_layer_body_chars(text: str, start_idx: int, next_idx: int) -> int:
    segment = text[start_idx:next_idx]
    first_nl = segment.find("\n")
    if first_nl != -1:
        head = segment[:first_nl]
        tail = segment[first_nl + 1 :]
    else:
        head = segment
        tail = ""

    inline_after_colon = head.split(":", 1)[1].strip() if ":" in head else ""
    body_lines = [
        ln.strip() for ln in tail.splitlines() if ln.strip() and not ln.strip().startswith("#")
    ]
    combined = " ".join([part for part in (inline_after_colon, *body_lines) if part])
    return len(combined)


def verify_proposal_rationale(
    markdown_text: str,
    *,
    strict_order: bool = True,
    proposal_type: str = "general",
    constitution: Constitution | None = None,
    variant: str = "auto",
    door_type: str = "auto",
    require_kill_criteria: bool = False,
    backend: str = "auto",
) -> ProposalRationaleReport:
    """Audit a Markdown proposal/rationale against the 5-layer General-to-Specific standard."""
    _ = (variant, door_type, require_kill_criteria, backend)
    if constitution is None:
        constitution = Constitution.default()

    stripped = markdown_text.strip()
    if not stripped:
        return ProposalRationaleReport(
            passed=False,
            score=0.0,
            proposal_type=proposal_type,
            sections_evaluated=0,
            present_layers=[],
            missing_layers=[title for _, title, _ in PROPOSAL_RATIONALE_LAYERS],
            order_preserved=True,
            shallow_warnings=["Empty proposal rationale document."],
        )

    lowered = markdown_text.lower()
    conflicts = constitution.check_compliance(markdown_text)
    matched: list[tuple[int, int, str]] = []
    present_layers: list[str] = []
    missing_layers: list[str] = []

    for order_idx, (_layer_id, title, aliases) in enumerate(PROPOSAL_RATIONALE_LAYERS):
        pos = _find_first_layer_offset(lowered, aliases)
        if pos is None:
            missing_layers.append(title)
        else:
            present_layers.append(title)
            matched.append((order_idx, pos, title))

    order_preserved = True
    order_violations: list[str] = []
    for prev_item, curr_item in pairwise(matched):
        if prev_item[1] >= curr_item[1]:
            order_preserved = False
            order_violations.append(
                f"General-to-Specific order inverted: '{curr_item[2]}' appears before '{prev_item[2]}'."
            )

    shallow_warnings: list[str] = []
    non_heading_body = "\n".join(
        ln.strip()
        for ln in markdown_text.splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    )
    if len(non_heading_body) < 120:
        shallow_warnings.append(
            f"Proposal rationale body is too brief ({len(non_heading_body)} < 120 non-heading chars)."
        )
    if re.search(r"\b(?:todo|tbd)\b|<\s*todo\s*>", lowered):
        shallow_warnings.append("Unresolved TODO/TBD placeholder detected in proposal rationale.")

    sorted_by_pos = sorted(matched, key=lambda item: item[1])
    for idx, (_order_idx, pos, title) in enumerate(sorted_by_pos):
        next_pos = sorted_by_pos[idx + 1][1] if idx + 1 < len(sorted_by_pos) else len(markdown_text)
        if _extract_layer_body_chars(markdown_text, pos, next_pos) < 15:
            shallow_warnings.append(f"Layer '{title}' lacks substantive explanation after heading.")

    raw_score = (
        len(present_layers) * 20.0
        - len(order_violations) * 10.0
        - len(shallow_warnings) * 10.0
        - len(conflicts) * 20.0
    )
    score = round(max(0.0, min(100.0, raw_score)), 1)
    passed = (
        len(missing_layers) == 0
        and (order_preserved or not strict_order)
        and len(shallow_warnings) == 0
        and len(conflicts) == 0
    )

    return ProposalRationaleReport(
        passed=passed,
        score=score,
        proposal_type=proposal_type,
        sections_evaluated=len(matched),
        present_layers=present_layers,
        missing_layers=missing_layers,
        order_preserved=order_preserved,
        order_violations=order_violations,
        shallow_warnings=shallow_warnings,
        constitutional_conflicts=conflicts,
    )


def render_proposal_rationale_template(
    title: str = "Engineering Proposal",
    *,
    proposal_type: str = "refactoring",
    decisions: Sequence[str] | None = None,
    variant: str = "software-engineering",
    door_type: str = "two_way",
    backend: str = "auto",
) -> str:
    """Render a reusable 5-layer General-to-Specific Markdown rationale blueprint."""
    _ = backend
    decision_list = (
        [str(d).strip() for d in decisions if str(d).strip()] if decisions else ["Primary Decision"]
    )
    if variant in {"generic", "general", "product", "research"}:
        lines = [
            f"# Proposal Rationale: {title}",
            "",
            f"> **Variant:** `{variant}` | **Proposal Type:** `{proposal_type}` | **Door:** `{door_type}`",
            "",
        ]
        for idx, decision in enumerate(decision_list, start=1):
            lines.append(f"## Decision {idx}: {decision}")
            lines.append("")
            for _layer_title, prompt, heading in GENERIC_RATIONALE_LAYERS:
                lines.append(f"### {heading}")
                lines.append(f"- {prompt}")
                lines.append("")
        return "\n".join(lines).rstrip() + "\n"

    prompts = (
        "Explain the underlying computer science, POSIX/OS kernel, memory, type-system, or wire-protocol principles.",
        "Identify the concrete CWE attack vector, race window, resource-exhaustion math, or silent failure mode.",
        "Contrast alternatives evaluated across safety, latency, and complexity; state how major-version compatibility is preserved.",
        "Document language runtime and stdlib mechanics (syscalls, flags, descriptors, memory layout, and exact package/SDK symbols).",
        "Specify real production workloads, deployment topologies, concurrency conditions, and boundary edge cases.",
    )
    lines = [
        f"# Engineering Rationale: {title}",
        "",
        f"> **Proposal Type:** `{proposal_type}` | **Standard:** `OKF Proposal Rationale (5-Layer General-to-Specific)`",
        "",
    ]
    for idx, decision in enumerate(decision_list, start=1):
        lines.append(f"## Decision {idx}: {decision}")
        lines.append("")
        for layer_idx, ((_id, layer_title, _aliases), prompt) in enumerate(
            zip(PROPOSAL_RATIONALE_LAYERS, prompts, strict=True), start=1
        ):
            lines.append(f"### {layer_idx}. {layer_title}")
            lines.append(f"- {prompt}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


_EARS_REQ_ID_RE = re.compile(
    r"^(?:\*\*|\[)?((?:REQ|FR|NFR|EARS|AC|US)-\d+(?:\.\d+)*)(?:\*\*|\])?(?:\s*[:\-]\s*|\s+)(.+)$",
    re.IGNORECASE,
)
_EARS_LIST_PREFIX_RE = re.compile(r"^(?:[-*]\s*(?:\[[ xX]\]\s*)?|\d+[.)]\s+)")
_EARS_VAGUE_RE = re.compile(
    r"\b(?:fast|intuitive|user-friendly|flexible|robust|efficient|seamless|"
    r"properly|efficiently|seamlessly|appropriately|adequately|etc|tbd|todo)\b",
    re.IGNORECASE,
)
_EARS_KEYWORD_START_RE = re.compile(r"^(while|when|where|if|the)\b", re.IGNORECASE)
_EARS_CLAUSE_RES: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (kw, re.compile(rf"\b{kw}\b")) for kw in ("while", "when", "where", "if")
)
_EARS_MODAL_RE = re.compile(r"\b(?:shall|must|should|will)\b", re.IGNORECASE)
_EARS_COND_START_RE = re.compile(r"^(?:when|while|where|if)\b", re.IGNORECASE)
_SPEC_ID_SCAN_RE = re.compile(r"\b(?:REQ|FR|NFR|AC|SPEC|EARS|US)-\d+(?:\.\d+)*\b")


def _classify_ears_line(body: str) -> tuple[str | None, list[str]]:
    issues: list[str] = []
    lowered = body.lower()
    has_shall = bool(re.search(r"\bshall\b", lowered))
    if not has_shall:
        issues.append("Missing mandatory EARS modal 'shall'.")
    vague_hits = sorted({m.group(0).lower() for m in _EARS_VAGUE_RE.finditer(body)})
    if vague_hits:
        issues.append(f"Contains vague/placeholder terms: {', '.join(vague_hits)}.")
    if has_shall:
        before_shall, after_shall = re.split(r"\bshall\b", body, maxsplit=1, flags=re.IGNORECASE)
        if not before_shall.strip():
            issues.append("Missing system/actor subject before 'shall'.")
        if len(after_shall.strip()) < 3:
            issues.append("Missing system response after 'shall'.")
    clauses = [kw for kw, pat in _EARS_CLAUSE_RES if pat.search(lowered)]
    if re.match(r"^\s*if\b", lowered) and not re.search(r"\bthen\b", lowered):
        issues.append("Unwanted-behavior EARS pattern starting with 'IF' must include 'THEN'.")
    if issues:
        return None, issues
    lead = _EARS_KEYWORD_START_RE.match(body.strip())
    lead_kw = lead.group(1).lower() if lead else ""
    if len(clauses) > 1 and lead_kw in {"while", "when", "where", "if"}:
        return "complex", []
    if lead_kw == "while":
        return "state_driven", []
    if lead_kw == "when":
        return "event_driven", []
    if lead_kw == "if":
        return "unwanted_behavior", []
    if lead_kw == "where":
        return "optional_feature", []
    if re.search(r"\bthe\s+\S+", lowered) or has_shall:
        return "ubiquitous", []
    return None, ["Does not match any recognized EARS pattern."]


def validate_ears_requirements(spec_text: str) -> dict[str, Any]:
    """Validate requirements in `spec_text` against EARS (Easy Approach to Requirements Syntax)."""
    records: list[dict[str, Any]] = []
    violations: list[dict[str, Any]] = []
    pattern_counts: dict[str, int] = {
        "ubiquitous": 0,
        "event_driven": 0,
        "state_driven": 0,
        "unwanted_behavior": 0,
        "optional_feature": 0,
        "complex": 0,
    }
    in_fence = False
    for line_no, raw_line in enumerate(spec_text.splitlines(), start=1):
        stripped = raw_line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence or not stripped or stripped.startswith(("#", ">", "---", "|")):
            continue
        candidate = _EARS_LIST_PREFIX_RE.sub("", stripped).strip()
        req_id: str | None = None
        id_match = _EARS_REQ_ID_RE.match(candidate)
        if id_match:
            req_id = id_match.group(1).upper()
            candidate = id_match.group(2).strip()
        is_candidate = bool(
            req_id
            or _EARS_MODAL_RE.search(candidate)
            or _EARS_COND_START_RE.match(candidate)
        )
        if not is_candidate:
            continue
        pattern, issues = _classify_ears_line(candidate)
        record = {
            "line": line_no,
            "id": req_id,
            "text": candidate,
            "pattern": pattern,
            "valid": pattern is not None and not issues,
            "issues": issues,
        }
        records.append(record)
        if record["valid"] and pattern is not None:
            pattern_counts[pattern] += 1
        else:
            violations.append(record)

    if not records:
        violations.append(
            {
                "line": 0,
                "id": None,
                "text": "",
                "pattern": None,
                "valid": False,
                "issues": ["No EARS requirement statements found in specification."],
            }
        )
    valid_count = sum(1 for r in records if r["valid"])
    passed = bool(records) and valid_count == len(records)
    return {
        "valid": passed,
        "passed": passed,
        "total_requirements": len(records),
        "valid_count": valid_count,
        "invalid_count": len(violations),
        "pattern_counts": pattern_counts,
        "requirements": records,
        "violations": violations,
    }


def validate_adr_reconsider_gate(adr_text: str) -> dict[str, Any]:
    """Verify ADR structural completeness and an explicit, falsifiable reconsider gate."""
    lowered = adr_text.lower()
    missing_sections: list[str] = []
    warnings: list[str] = []
    status_match = re.search(r"(?im)^(?:##\s*status\b|status\s*:)\s*(.*)$", adr_text)
    detected_status = status_match.group(1).strip() if status_match else ""
    if not status_match:
        missing_sections.append("status")
    if not re.search(r"(?im)^(?:##\s*decision\b|decision\s*:)", adr_text):
        missing_sections.append("decision")
    has_alternatives = any(
        marker in lowered
        for marker in (
            "rejected alternative",
            "alternatives considered",
            "## alternatives",
            "## rejected",
        )
    )
    if not has_alternatives:
        missing_sections.append("rejected_alternatives")

    gate_header_re = re.compile(
        r"(?im)^(?:#{1,4}\s*.*?(?:reconsider|revisit|review\s+(?:trigger|gate|date)|"
        r"kill\s+criteria|exit\s+criteria|reversal|re-evaluate).*|"
        r"(?:reconsider(?:\s+when|\s+triggers?)?|revisit(?:\s+when|\s+gate)?|"
        r"review\s+trigger|kill\s+criteria|exit\s+criteria)\s*:\s*(.*))$"
    )
    lines = adr_text.splitlines()
    gate_body_lines: list[str] = []
    has_reconsider_gate = False
    for idx, line in enumerate(lines):
        m = gate_header_re.match(line.strip())
        if not m:
            continue
        has_reconsider_gate = True
        if m.lastindex and m.group(1) and m.group(1).strip():
            gate_body_lines.append(m.group(1).strip())
        for sub in lines[idx + 1 :]:
            s_strip = sub.strip()
            if s_strip.startswith("#"):
                break
            if s_strip:
                gate_body_lines.append(s_strip)
        break
    if not has_reconsider_gate:
        missing_sections.append("reconsider_gate")

    gate_body = " ".join(gate_body_lines).strip()
    is_placeholder = bool(re.fullmatch(r"(?i)(?:tbd|todo|n/?a|none|-|\.)+", gate_body))
    has_substantive_triggers = has_reconsider_gate and len(gate_body) >= 15 and not is_placeholder
    if has_reconsider_gate and not has_substantive_triggers:
        warnings.append("Reconsider gate section lacks substantive triggers (>= 15 chars).")
    has_measurable_cue = bool(
        re.search(
            r"(?i)(?:\b(?:when|if|exceeds?|drops?|above|below|after|before|until|days?|weeks?|months?|quarters?|years?)\b|[<>]=?|%|\d{4}-\d{2}-\d{2})",
            gate_body,
        )
    )
    if has_substantive_triggers and not has_measurable_cue:
        warnings.append("Reconsider triggers lack a concrete condition, threshold, or date cue.")

    extracted_triggers = [
        _EARS_LIST_PREFIX_RE.sub("", ln).strip() for ln in gate_body_lines if ln.strip()
    ]
    passed = (
        not missing_sections
        and has_reconsider_gate
        and has_substantive_triggers
        and has_measurable_cue
    )
    return {
        "passed": passed,
        "valid": passed,
        "has_reconsider_gate": has_reconsider_gate,
        "has_substantive_triggers": has_substantive_triggers,
        "has_rejected_alternatives": has_alternatives,
        "status": detected_status,
        "triggers": extracted_triggers,
        "missing_sections": missing_sections,
        "warnings": warnings,
    }


def verify_diff_to_spec_traceability(
    spec_ids: Sequence[str],
    changed_files_or_notes: str | Sequence[str] | Mapping[str, Any],
    *,
    strict_no_orphans: bool = False,
) -> dict[str, Any]:
    """Verify that every declared specification ID is traced in diff/notes and detect orphan IDs."""
    expected_ids: list[str] = []
    seen_expected: set[str] = set()
    for raw_id in spec_ids:
        sid = str(raw_id).strip()
        if sid and sid.upper() not in seen_expected:
            expected_ids.append(sid)
            seen_expected.add(sid.upper())

    if isinstance(changed_files_or_notes, str):
        corpus = changed_files_or_notes
    elif isinstance(changed_files_or_notes, Mapping):
        corpus = "\n".join(f"{k}\n{v}" for k, v in changed_files_or_notes.items())
    else:
        corpus = "\n".join(str(item) for item in changed_files_or_notes)

    covered_ids: list[str] = []
    uncovered_ids: list[str] = []
    if expected_ids:
        alt = "|".join(re.escape(sid) for sid in sorted(expected_ids, key=len, reverse=True))
        expected_scan_re = re.compile(
            rf"(?<![A-Za-z0-9_])(?:{alt})(?![A-Za-z0-9_])",
            re.IGNORECASE,
        )
        found_upper = {m.group(0).upper() for m in expected_scan_re.finditer(corpus)}
        for sid in expected_ids:
            if sid.upper() in found_upper:
                covered_ids.append(sid)
            else:
                uncovered_ids.append(sid)

    orphan_ids: list[str] = []
    seen_orphans: set[str] = set()
    for match in _SPEC_ID_SCAN_RE.finditer(corpus):
        found_id = match.group(0)
        key = found_id.upper()
        if key not in seen_expected and key not in seen_orphans:
            seen_orphans.add(key)
            orphan_ids.append(found_id)

    coverage = round(len(covered_ids) / len(expected_ids), 4) if expected_ids else 0.0
    passed = bool(expected_ids) and not uncovered_ids and (not strict_no_orphans or not orphan_ids)
    return {
        "passed": passed,
        "traceable": passed,
        "coverage": coverage,
        "expected_ids": expected_ids,
        "covered_ids": covered_ids,
        "uncovered_ids": uncovered_ids,
        "missing_ids": uncovered_ids,
        "orphan_ids": orphan_ids,
        "scope_creep_detected": bool(orphan_ids),
    }
