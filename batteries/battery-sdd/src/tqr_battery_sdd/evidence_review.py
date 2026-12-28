"""Executable DONE.md, Risk Tiering & 2-Axis Review.

Implements Proof-Before-Diff (`DONE.md`), 7-layer change-driven risk tiering,
voting bug-hunt filter, thread resolution, 3-round rethink ratchet, and
strict two-axis separation (`Standards` vs `Spec` never merged).
"""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from enum import StrEnum
from typing import Any


class RiskTier(StrEnum):
    """Change-driven human review risk tier."""

    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


_CHECK_LINE_RE = re.compile(r"^\s*(\d+)\.\s+(.+?)\s*$")
_HIGH_RISK_PATH_RE = re.compile(
    r"(?i)(?:auth|billing|payment|secret|security|settings\.json|hooks\.json|migration)"
)
_WRITER_PATH_RE = re.compile(r"(?i)(?:accumulate|writer|ingest|persist|store|db|sync)")
_PROSE_ONLY_RE = re.compile(r"^(?:it\s+compiles|looks\s+good|lgtm|done|works)\.?$", re.IGNORECASE)


def normalize_handle_list(raw_text: str) -> list[str]:
    """Parse newline-delimited handles, stripping UTF-8 BOM, comments, whitespace, and leading @."""
    cleaned = raw_text.lstrip("\ufeff")
    handles: list[str] = []
    for raw_line in cleaned.splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        handle = line.lstrip("@").strip().lower()
        if handle:
            handles.append(handle)
    return handles


@dataclass(frozen=True, slots=True)
class DoneCheckItem:
    """Single falsifiable check inside a `DONE.md` finish contract."""

    check_id: int
    description: str
    is_baseline_check: bool = False
    is_test_check: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True, slots=True)
class DoneContract:
    """Falsifiable `DONE.md` finish contract written before implementation."""

    title: str
    checks: tuple[DoneCheckItem, ...]
    scope: str = ""

    @classmethod
    def from_markdown(cls, markdown_text: str) -> DoneContract:
        """Parse `# DONE: ...`, numbered checks, and `Scope:` from Markdown."""
        title = "DONE"
        checks: list[DoneCheckItem] = []
        scope = ""
        for raw_line in markdown_text.lstrip("\ufeff").splitlines():
            line = raw_line.strip()
            if line.startswith("# "):
                title = line.lstrip("# ").strip()
            elif line.lower().startswith("scope:"):
                scope = line.split(":", 1)[1].strip()
            else:
                match = _CHECK_LINE_RE.match(line)
                if match:
                    cid = int(match.group(1))
                    desc = match.group(2).strip()
                    low = desc.lower()
                    is_base = any(
                        k in low for k in ("no ", "empty", "baseline", "identical", "flag off")
                    )
                    is_test = any(k in low for k in ("test", "pytest", "unit", "suite"))
                    checks.append(
                        DoneCheckItem(
                            check_id=cid,
                            description=desc,
                            is_baseline_check=is_base,
                            is_test_check=is_test,
                        )
                    )
        return cls(title=title, checks=tuple(checks), scope=scope)

    def to_markdown(self) -> str:
        """Render contract back to canonical `DONE.md` Markdown."""
        lines = [f"# {self.title}", ""]
        for item in self.checks:
            lines.append(f"{item.check_id}. {item.description}")
        if self.scope:
            lines.append(f"Scope: {self.scope}")
        return "\n".join(lines) + "\n"

    def validate_structure(self) -> dict[str, Any]:
        """Validate that the contract has falsifiable checks, baseline guard, and scope."""
        issues: list[str] = []
        if not self.checks:
            issues.append("DONE.md has zero numbered falsifiable checks.")
        has_baseline = any(c.is_baseline_check for c in self.checks)
        if not has_baseline:
            issues.append("DONE.md missing baseline / empty-config protection check.")
        has_scope = bool(self.scope.strip())
        if not has_scope:
            issues.append("DONE.md missing explicit Scope: boundary line.")
        return {
            "valid": len(issues) == 0,
            "checks_count": len(self.checks),
            "has_baseline_check": has_baseline,
            "has_scope": has_scope,
            "issues": issues,
        }


@dataclass(frozen=True, slots=True)
class CheckEvidenceReceipt:
    """Executed command + output proof for a single `DONE.md` check."""

    check_id: int
    command: str
    exit_code: int
    output_excerpt: str
    test_files_ran: int | None = None


class ProofBeforeDiffGate:
    """Verifies runnable command+output evidence for every `DONE.md` check before diff review."""

    @staticmethod
    def _verify_single_check(
        item: DoneCheckItem,
        rec: CheckEvidenceReceipt | None,
    ) -> str | None:
        if rec is None:
            return f"Check {item.check_id}: missing evidence receipt."
        if not rec.command.strip():
            return f"Check {item.check_id}: missing executed command."
        excerpt = rec.output_excerpt.strip()
        if not excerpt or _PROSE_ONLY_RE.match(excerpt):
            return f"Check {item.check_id}: prose-only claim ('{excerpt}') is not evidence."
        if rec.exit_code != 0:
            return f"Check {item.check_id}: non-zero exit_code={rec.exit_code}."
        if item.is_test_check and (rec.test_files_ran is None or rec.test_files_ran <= 0):
            return f"Check {item.check_id}: test check must report test_files_ran > 0."
        return None

    @classmethod
    def verify(
        cls,
        contract: DoneContract,
        receipts: Sequence[CheckEvidenceReceipt],
    ) -> dict[str, Any]:
        by_id = {r.check_id: r for r in receipts}
        failures: list[str] = []
        verified_ids: list[int] = []

        for item in contract.checks:
            err = cls._verify_single_check(item, by_id.get(item.check_id))
            if err is not None:
                failures.append(err)
            else:
                verified_ids.append(item.check_id)

        return {
            "passed": len(failures) == 0 and len(contract.checks) > 0,
            "verified_count": len(verified_ids),
            "total_checks": len(contract.checks),
            "verified_ids": verified_ids,
            "failures": failures,
        }


def classify_change_risk(
    changed_files: Sequence[str],
    *,
    behind_flag: bool = False,
    touches_money_or_auth: bool = False,
    touches_data_writer: bool = False,
) -> dict[str, Any]:
    """Assign risk tier by the change itself (escalating dynamically on sensitive/writer files)."""
    files = [str(f).strip() for f in changed_files if str(f).strip()]
    high_hit = touches_money_or_auth or any(_HIGH_RISK_PATH_RE.search(f) for f in files)
    writer_hit = touches_data_writer or any(_WRITER_PATH_RE.search(f) for f in files)

    if high_hit:
        tier = RiskTier.HIGH
        humans = 2
    elif writer_hit or (not behind_flag and len(files) > 2):
        tier = RiskTier.MEDIUM
        humans = 1
    else:
        tier = RiskTier.LOW
        humans = 0

    return {
        "tier": tier.value,
        "required_human_approvals": humans,
        "agent_approvals_counted_as_human": 0,
        "escalated_from_low": tier != RiskTier.LOW and behind_flag,
        "files_evaluated": files,
    }


@dataclass(frozen=True, slots=True)
class BugHuntCandidate:
    """Bug candidate surfaced by parallel review agents before consensus voting."""

    finding_id: str
    summary: str
    votes: int = 1
    severity: str = "medium"
    file_ref: str = ""


def vote_bug_hunt_findings(
    candidates: Sequence[BugHuntCandidate],
    *,
    min_votes: int = 2,
) -> list[BugHuntCandidate]:
    """Filter parallel bug-hunt findings to those meeting voting consensus threshold."""
    return [c for c in candidates if c.votes >= min_votes]


def resolve_review_threads(threads: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Ensure every review thread is either `fixed` or `resolved_with_reason`."""
    unresolved: list[str] = []
    for idx, thread in enumerate(threads):
        tid = str(thread.get("id", f"thread_{idx}"))
        status = str(thread.get("status", "open")).strip().lower()
        reason = str(thread.get("reason", "")).strip()
        if status == "fixed":
            continue
        if status == "resolved_with_reason" and reason:
            continue
        unresolved.append(tid)

    return {
        "all_resolved": len(unresolved) == 0,
        "total_threads": len(threads),
        "unresolved_ids": unresolved,
    }


@dataclass(frozen=True, slots=True)
class TwoAxisReviewReport:
    """Strictly unmerged two-axis review report (`Standards` vs `Spec`)."""

    standards_passed: bool
    spec_passed: bool
    overall_passed: bool
    standards_findings: tuple[dict[str, Any], ...] = field(default_factory=tuple)
    spec_findings: tuple[dict[str, Any], ...] = field(default_factory=tuple)

    def to_dict(self) -> dict[str, Any]:
        return {
            "standards_passed": self.standards_passed,
            "spec_passed": self.spec_passed,
            "overall_passed": self.overall_passed,
            "standards_findings": list(self.standards_findings),
            "spec_findings": list(self.spec_findings),
        }


def evaluate_two_axis_review(
    standards_findings: Sequence[dict[str, Any]],
    spec_findings: Sequence[dict[str, Any]],
) -> TwoAxisReviewReport:
    """Keep Standards and Spec findings separate so one clean axis never masks the other."""
    std_list = tuple(dict(f) for f in standards_findings)
    spec_list = tuple(dict(f) for f in spec_findings)
    std_ok = len(std_list) == 0
    spec_ok = len(spec_list) == 0
    return TwoAxisReviewReport(
        standards_passed=std_ok,
        spec_passed=spec_ok,
        overall_passed=std_ok and spec_ok,
        standards_findings=std_list,
        spec_findings=spec_list,
    )


class Step5ReviewRatchet:
    """Caps review rounds (default 3 -> rethink_approach) and promotes escaped findings to DONE.md."""

    def __init__(self, max_rounds: int = 3) -> None:
        self.max_rounds = max(1, max_rounds)
        self.round_history: dict[int, list[str]] = {}

    def record_round(self, round_num: int, findings: Sequence[str]) -> dict[str, Any]:
        """Record findings for `round_num` and signal `rethink_approach` at cap."""
        self.round_history[round_num] = [str(f) for f in findings]
        at_cap = round_num >= self.max_rounds and len(findings) > 0
        return {
            "round": round_num,
            "max_rounds": self.max_rounds,
            "findings_count": len(findings),
            "action": "rethink_approach" if at_cap else "continue",
        }

    @staticmethod
    def promote_finding_to_done_check(check_id: int, finding_summary: str) -> str:
        """Convert an escaped review finding into a new falsifiable `DONE.md` check."""
        clean = finding_summary.strip().rstrip(".")
        return f"{check_id}. {clean}. A deterministic test covers it."

    def arbitrate_stalemate(
        self,
        proposal: str,
        findings: Sequence[str],
        *,
        door_type: str = "TWO_WAY_DOOR",
    ) -> dict[str, Any]:
        """Resolve review stalemates: auto-resolve TWO_WAY_DOOR, escalate ONE_WAY_DOOR to human."""
        clean_findings = [str(f) for f in findings if str(f).strip()]
        is_one_way = door_type.strip().upper() == "ONE_WAY_DOOR"
        if not clean_findings:
            verdict = "ACCEPTED"
        elif is_one_way:
            verdict = "ESCALATE_TO_HUMAN"
        else:
            verdict = "AUTO_RESOLVED_TWO_WAY"
        return {
            "proposal": proposal,
            "door_type": "ONE_WAY_DOOR" if is_one_way else "TWO_WAY_DOOR",
            "verdict": verdict,
            "objections_count": len(clean_findings),
        }


class SevenLayerReviewGate:
    """Evaluates the 7-layer AI code review pipeline end-to-end."""

    @staticmethod
    def evaluate(
        *,
        proof_passed: bool,
        fresh_diff_reviewed: bool,
        voted_bugs_count: int,
        threads_resolved: bool,
        security_and_ci_green: bool,
        required_humans: int,
        actual_humans: int,
        gradual_release_ready: bool = True,
        fast_rollback_ready: bool = True,
    ) -> dict[str, Any]:
        layers = {
            "L1_proof_before_pr": bool(proof_passed),
            "L2_fresh_diff_review": bool(fresh_diff_reviewed),
            "L3_voted_bug_hunt_resolved": (voted_bugs_count == 0 or threads_resolved),
            "L4_security_and_ci_green": bool(security_and_ci_green),
            "L5_risk_tiered_human_signoff": actual_humans >= required_humans,
            "L6_gradual_release": bool(gradual_release_ready),
            "L7_fast_rollback": bool(fast_rollback_ready),
        }
        passed = sum(1 for v in layers.values() if v)
        return {
            "merge_ready": passed == 7,
            "layers_passed": passed,
            "layers": layers,
        }


def detect_self_comparison_baseline_trap(test_code: str) -> dict[str, Any]:
    """Detect tests comparing a function against itself instead of baseline/master."""
    m = re.search(r"assert\s+([a-zA-Z0-9_]+\([^)]*\))\s*==\s*\1(?:\s|$|#)", test_code)
    return {
        "self_comparison_suspected": m is not None,
        "matched_expression": m.group(0).strip() if m else "",
    }


def audit_second_opinion_reviewer(
    *,
    model_differs_from_author: bool,
    can_execute_tests: bool,
) -> dict[str, Any]:
    """Flag diff-only second opinions that lack test-execution capability."""
    warnings: list[str] = []
    if not model_differs_from_author:
        warnings.append("SAME_MODEL_SECOND_OPINION")
    if not can_execute_tests:
        warnings.append("DIFF_ONLY_DEGRADED_REVIEW")
    return {
        "degraded": not can_execute_tests,
        "warnings": warnings,
    }
