"""Loop Engineering, Earned Autonomy, Holdout Oracles, and Slop Entropy Guards."""

from __future__ import annotations

import hashlib
import inspect
import json
import re
from collections.abc import Callable, Sequence
from dataclasses import asdict, dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from enum import StrEnum
from pathlib import Path
from typing import Any, ClassVar

__all__ = [
    "MAX_AGENTS_MD_LINES",
    "MAX_SUMMARY_WORDS",
    "RUNG_STRENGTH",
    "AutonomyDecision",
    "BackpressureGate",
    "BinaryRubricCheck",
    "ChangeRiskClass",
    "EarnedAutonomyPolicy",
    "EvidenceBundle",
    "FinOpsMetrics",
    "HoldoutOracleGuard",
    "IlluminationLevel",
    "LivingMemoryEntry",
    "LivingMemoryLedger",
    "LoopDebrief",
    "LoopDebriefResult",
    "LoopDoctor",
    "LoopDoctorReport",
    "MistakeRatchetRung",
    "RubricTier",
    "SlopEntropyGuard",
    "SlopEntropyVerdict",
    "TestGamingViolation",
    "TestLockManifest",
    "TieredRubricFunnel",
    "compare_ratchet_rungs",
    "evaluate_earned_autonomy",
]

MAX_SUMMARY_WORDS = 250
MAX_AGENTS_MD_LINES = 100

_WORD_RE = re.compile(r"\S+")
_LIKERT_SCALE_RE = re.compile(
    r"\b(?:1\s*[-to]+\s*(?:5|10)|score\s*\d+\s*/\s*(?:5|10)|likert)\b", re.I
)
_ONLINE_PULL_RE = re.compile(
    r"(?:npx\s+[^\s]+@latest|uvx\s+[^\s]+@latest|pip\s+install[^\n]*--upgrade|curl\s+[^\n]*\|\s*(?:sh|bash))",
    re.I,
)
_VERIFY_CMD_RE = re.compile(
    r"\b(?:pytest|ruff|mypy|cargo\s+test|unittest|npm\s+test|make\s+test|tqr\s+factory)\b"
)
_STOP_CLAUSE_RE = re.compile(
    r"\b(?:max_iterations|circuit[_\s-]?breaker|max_stall|stop\s+condition|escalate|waiting_human)\b",
    re.I,
)

_USD_QUANT = Decimal("0.0001")
_PCT_QUANT = Decimal("0.01")
_ASSERT_LINE_RE = re.compile(r"^\s*(?:assert\b|self\.assert|pytest\.raises\b)")
_WEAK_ASSERT_RE = re.compile(r"^\s*(?:assert\s+True\b|pass\b|pytest\.skip\(|@pytest\.mark\.skip\b)")


def _count_words(text: str) -> int:
    return len(_WORD_RE.findall(text))


@dataclass(frozen=True)
class LivingMemoryEntry:
    """Compact structured iteration record stored in LIVING_MEMORY.md."""

    turn: int
    task_title: str
    status: str
    changes_made: str
    verifier_output: str
    rubric_delta: str
    root_cause: str
    do_not_repeat: str
    next_hypothesis: str

    def __post_init__(self) -> None:
        if int(self.turn) < 1:
            raise ValueError("LivingMemoryEntry.turn must be >= 1")
        if not self.task_title.strip():
            raise ValueError("LivingMemoryEntry.task_title must be non-empty")

    @property
    def word_count(self) -> int:
        combined = " ".join(
            [
                self.task_title,
                self.status,
                self.changes_made,
                self.verifier_output,
                self.rubric_delta,
                self.root_cause,
                self.do_not_repeat,
                self.next_hypothesis,
            ]
        )
        return _count_words(combined)

    def to_markdown(self) -> str:
        def _clean(val: Any) -> str:
            return " ".join(str(val).splitlines()).strip() or "none"

        return "\n".join(
            [
                f"## Turn {self.turn} -- {_clean(self.task_title)}",
                f"- **Status:** {_clean(self.status)}",
                f"- **Changes Made:** {_clean(self.changes_made)}",
                f"- **Verifier Output:** {_clean(self.verifier_output)}",
                f"- **Rubric Delta:** {_clean(self.rubric_delta)}",
                f"- **Root Cause:** {_clean(self.root_cause)}",
                f"- **Do Not Repeat:** {_clean(self.do_not_repeat)}",
                f"- **Next Hypothesis:** {_clean(self.next_hypothesis)}",
            ]
        )

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["word_count"] = self.word_count
        return payload


class LivingMemoryLedger:
    """Parses and appends compact LIVING_MEMORY.md iteration records."""

    _HEADER_RE = re.compile(r"^##\s+Turn\s+(\d+)\s+(?:--|-)\s+(.+?)\s*$")
    _FIELD_RE = re.compile(r"^-\s+\*\*([^:]+):\*\*\s*(.*?)\s*$")
    _FIELD_MAP: ClassVar[dict[str, str]] = {
        "status": "status",
        "changes made": "changes_made",
        "verifier output": "verifier_output",
        "rubric delta": "rubric_delta",
        "root cause": "root_cause",
        "do not repeat": "do_not_repeat",
        "next hypothesis": "next_hypothesis",
    }

    def __init__(self, path: Path | str, *, max_summary_words: int = MAX_SUMMARY_WORDS) -> None:
        self.path = Path(path)
        self.max_summary_words = int(max_summary_words)

    @staticmethod
    def validate_summary_discipline(
        text: str, *, max_words: int = MAX_SUMMARY_WORDS
    ) -> dict[str, Any]:
        words = _count_words(text)
        return {
            "passed": words <= max_words,
            "word_count": words,
            "max_words": max_words,
        }

    def append(self, entry: LivingMemoryEntry, *, strict_word_cap: bool = True) -> Path:
        """Append entry to LIVING_MEMORY.md, enforcing the <=250-word output cap."""
        if strict_word_cap and entry.word_count > self.max_summary_words:
            raise ValueError(
                f"LivingMemoryEntry word_count={entry.word_count} exceeds cap of {self.max_summary_words} words"
            )
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists() or not self.path.read_text(encoding="utf-8").strip():
            header = "# LIVING_MEMORY\n\n"
            self.path.write_text(header + entry.to_markdown() + "\n", encoding="utf-8")
        else:
            existing = self.path.read_text(encoding="utf-8").rstrip()
            self.path.write_text(existing + "\n\n" + entry.to_markdown() + "\n", encoding="utf-8")
        return self.path

    def read_entries(self) -> list[LivingMemoryEntry]:
        """Parse all LivingMemoryEntry blocks from LIVING_MEMORY.md."""
        if not self.path.is_file():
            return []
        lines = self.path.read_text(encoding="utf-8").splitlines()
        entries: list[LivingMemoryEntry] = []
        current: dict[str, Any] | None = None

        def _flush() -> None:
            if current is None:
                return
            entries.append(
                LivingMemoryEntry(
                    turn=int(current["turn"]),
                    task_title=str(current["task_title"]),
                    status=str(current.get("status", "unknown")),
                    changes_made=str(current.get("changes_made", "")),
                    verifier_output=str(current.get("verifier_output", "")),
                    rubric_delta=str(current.get("rubric_delta", "")),
                    root_cause=str(current.get("root_cause", "")),
                    do_not_repeat=str(current.get("do_not_repeat", "")),
                    next_hypothesis=str(current.get("next_hypothesis", "")),
                )
            )

        for line in lines:
            hdr = self._HEADER_RE.match(line.strip())
            if hdr:
                _flush()
                current = {"turn": int(hdr.group(1)), "task_title": hdr.group(2).strip()}
                continue
            if current is not None:
                fld = self._FIELD_RE.match(line.strip())
                if fld:
                    key = self._FIELD_MAP.get(fld.group(1).strip().lower())
                    if key:
                        current[key] = fld.group(2).strip()
        _flush()
        return entries

    def do_not_repeat_rules(self) -> list[str]:
        """Return deduplicated do_not_repeat items across all recorded turns."""
        seen: list[str] = []
        for entry in self.read_entries():
            item = entry.do_not_repeat.strip()
            if item and item.lower() != "none" and item not in seen:
                seen.append(item)
        return seen


class RubricTier(StrEnum):
    """Three-tier evaluation funnel ordered cheapest/deterministic first."""

    TIER1_MECHANICAL = "tier1_mechanical"
    TIER1_5_FAST_SCREEN = "tier1_5_fast_screen"
    TIER2_INDEPENDENT_CRITIC = "tier2_independent_critic"


_TIER_ORDER: tuple[RubricTier, ...] = (
    RubricTier.TIER1_MECHANICAL,
    RubricTier.TIER1_5_FAST_SCREEN,
    RubricTier.TIER2_INDEPENDENT_CRITIC,
)


@dataclass(frozen=True)
class BinaryRubricCheck:
    """Strict binary pass/fail rubric criterion (no Likert scales, no partial credit)."""

    check_id: str
    tier: RubricTier
    description: str
    evaluator: Callable[..., bool]

    def __post_init__(self) -> None:
        if not self.check_id.strip():
            raise ValueError("BinaryRubricCheck.check_id must be non-empty")
        object.__setattr__(self, "tier", RubricTier(self.tier))

    def run(self, context: Any = None) -> bool:
        """Execute check and coerce strictly to bool."""
        sig = inspect.signature(self.evaluator)
        params = [
            p
            for p in sig.parameters.values()
            if p.kind
            in (inspect.Parameter.POSITIONAL_ONLY, inspect.Parameter.POSITIONAL_OR_KEYWORD)
        ]
        has_varargs = any(
            p.kind == inspect.Parameter.VAR_POSITIONAL for p in sig.parameters.values()
        )
        if params or has_varargs:
            return bool(self.evaluator(context))
        return bool(self.evaluator())


class TieredRubricFunnel:
    """Cheapest-first binary rubric funnel with short-circuiting and circuit breakers."""

    def __init__(
        self,
        checks: Sequence[BinaryRubricCheck],
        *,
        required_consecutive_passes: int = 1,
        is_nondeterministic_target: bool = False,
        max_iterations: int = 5,
        max_stall_turns: int = 3,
    ) -> None:
        if not checks:
            raise ValueError("TieredRubricFunnel requires at least one BinaryRubricCheck")
        req = int(required_consecutive_passes)
        if is_nondeterministic_target and req < 3:
            req = 3
        if req < 1:
            raise ValueError("required_consecutive_passes must be >= 1")
        if int(max_iterations) < 1 or int(max_stall_turns) < 1:
            raise ValueError("max_iterations and max_stall_turns must be >= 1")
        self.checks = tuple(checks)
        self.required_consecutive_passes = req
        self.is_nondeterministic_target = bool(is_nondeterministic_target or req > 1)
        self.max_iterations = int(max_iterations)
        self.max_stall_turns = int(max_stall_turns)
        self.iterations: int = 0
        self.stall_turns: int = 0
        self._last_failure_sig: tuple[str, ...] | None = None
        self.circuit_broken: bool = False
        self.halt_reason: str | None = None

    def reset(self) -> None:
        self.iterations = 0
        self.stall_turns = 0
        self._last_failure_sig = None
        self.circuit_broken = False
        self.halt_reason = None

    def _run_single_trial(self, context: Any) -> dict[str, Any]:
        tier_calls: dict[str, int] = {tier.value: 0 for tier in _TIER_ORDER}
        check_results: list[dict[str, Any]] = []
        failed_ids: list[str] = []
        short_circuited_at: str | None = None

        for tier in _TIER_ORDER:
            tier_checks = [chk for chk in self.checks if chk.tier == tier]
            if not tier_checks:
                continue
            tier_failed = False
            for chk in tier_checks:
                tier_calls[tier.value] += 1
                ok = chk.run(context)
                check_results.append(
                    {
                        "check_id": chk.check_id,
                        "tier": tier.value,
                        "passed": ok,
                    }
                )
                if not ok:
                    tier_failed = True
                    failed_ids.append(chk.check_id)
            if tier_failed:
                short_circuited_at = tier.value
                break

        return {
            "passed": len(failed_ids) == 0,
            "short_circuited_at_tier": short_circuited_at,
            "tier_calls": tier_calls,
            "failed_checks": failed_ids,
            "check_results": check_results,
        }

    def evaluate(self, context: Any = None) -> dict[str, Any]:
        """Run one loop iteration with short-circuiting and circuit breaking."""
        if self.circuit_broken:
            return {
                "passed": False,
                "executed": False,
                "circuit_broken": True,
                "halt_reason": self.halt_reason,
                "iterations": self.iterations,
                "stall_turns": self.stall_turns,
                "consecutive_passes": 0,
                "required_consecutive_passes": self.required_consecutive_passes,
                "tier_calls": {tier.value: 0 for tier in _TIER_ORDER},
                "short_circuited_at_tier": None,
                "failed_checks": [],
                "trials": [],
            }

        self.iterations += 1
        aggregate_calls: dict[str, int] = {tier.value: 0 for tier in _TIER_ORDER}
        trials: list[dict[str, Any]] = []
        consecutive_passes = 0
        last_trial: dict[str, Any] = {}

        for _ in range(self.required_consecutive_passes):
            trial = self._run_single_trial(context)
            trials.append(trial)
            last_trial = trial
            for k, v in trial["tier_calls"].items():
                aggregate_calls[k] += v
            if trial["passed"]:
                consecutive_passes += 1
            else:
                break

        overall_passed = consecutive_passes == self.required_consecutive_passes
        failed_sig = tuple(last_trial.get("failed_checks", ()))

        if overall_passed:
            self.stall_turns = 0
            self._last_failure_sig = None
        else:
            if self._last_failure_sig is not None and failed_sig == self._last_failure_sig:
                self.stall_turns += 1
            else:
                self.stall_turns = 1
            self._last_failure_sig = failed_sig

            if self.stall_turns >= self.max_stall_turns:
                self.circuit_broken = True
                self.halt_reason = f"max_stall_turns_reached:{self.stall_turns}"
            elif self.iterations >= self.max_iterations:
                self.circuit_broken = True
                self.halt_reason = f"max_iterations_reached:{self.iterations}"

        return {
            "passed": overall_passed,
            "executed": True,
            "circuit_broken": self.circuit_broken,
            "halt_reason": self.halt_reason,
            "iterations": self.iterations,
            "stall_turns": self.stall_turns,
            "consecutive_passes": consecutive_passes,
            "required_consecutive_passes": self.required_consecutive_passes,
            "tier_calls": aggregate_calls,
            "short_circuited_at_tier": last_trial.get("short_circuited_at_tier"),
            "failed_checks": list(failed_sig),
            "trials": trials,
        }


class MistakeRatchetRung(StrEnum):
    """4-rung defense hierarchy: sensors beat guides."""

    IMPOSSIBLE_TYPE_LINT_TEST = "impossible_type_lint_test"
    AUTOMATIC_HOOK_CI = "automatic_hook_ci"
    WRITTEN_AGENTS_MD = "written_agents_md"
    HOPED_PROMPT = "hoped_prompt"


RUNG_STRENGTH: dict[MistakeRatchetRung, int] = {
    MistakeRatchetRung.HOPED_PROMPT: 1,
    MistakeRatchetRung.WRITTEN_AGENTS_MD: 2,
    MistakeRatchetRung.AUTOMATIC_HOOK_CI: 3,
    MistakeRatchetRung.IMPOSSIBLE_TYPE_LINT_TEST: 4,
}


def compare_ratchet_rungs(a: MistakeRatchetRung, b: MistakeRatchetRung) -> int:
    """Return >0 if rung a is stronger than b, 0 if equal, <0 if weaker."""
    return RUNG_STRENGTH[a] - RUNG_STRENGTH[b]


@dataclass(frozen=True)
class LoopDoctorReport:
    """Result of LoopDoctor.audit(repo_dir)."""

    repo_dir: str
    healthy: bool
    checks: dict[str, dict[str, Any]]
    findings: tuple[dict[str, Any], ...]
    recommendations: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "repo_dir": self.repo_dir,
            "healthy": self.healthy,
            "checks": self.checks,
            "findings": list(self.findings),
            "recommendations": list(self.recommendations),
        }


class LoopDoctor:
    """Audits loop readiness and Guide-vs-Sensor hygiene in a repository."""

    def __init__(self, *, max_agents_lines: int = MAX_AGENTS_MD_LINES) -> None:
        self.max_agents_lines = int(max_agents_lines)

    def audit(self, repo_dir: Path | str) -> LoopDoctorReport:
        root = Path(repo_dir)
        findings: list[dict[str, Any]] = []
        recommendations: list[str] = []
        checks: dict[str, dict[str, Any]] = {}

        agents_path = root / "AGENTS.md"
        if not agents_path.is_file():
            checks["agents_md"] = {"present": False, "line_count": 0, "passed": False}
            findings.append(
                {
                    "check": "agents_md",
                    "severity": "warning",
                    "detail": "AGENTS.md missing; repository lacks concise <=100-line operational guide",
                }
            )
            recommendations.append(
                "Add a concise AGENTS.md (<= 100 lines) pointing to verify commands."
            )
        else:
            lines = agents_path.read_text(encoding="utf-8", errors="replace").splitlines()
            ok = len(lines) <= self.max_agents_lines
            checks["agents_md"] = {
                "present": True,
                "line_count": len(lines),
                "max_lines": self.max_agents_lines,
                "passed": ok,
            }
            if not ok:
                findings.append(
                    {
                        "check": "agents_md",
                        "severity": "error",
                        "detail": f"AGENTS.md has {len(lines)} lines (> {self.max_agents_lines} cap)",
                    }
                )
                recommendations.append(
                    "Compress AGENTS.md to <= 100 lines via progressive disclosure."
                )

        candidate_files = [
            root / "AGENTS.md",
            root / "LOOPS.md",
            root / "pyproject.toml",
            root / "Makefile",
            root / "package.json",
            root / ".factory" / "factory.yaml",
        ]
        verify_sources: list[str] = []
        online_pull_hits: list[str] = []
        for fpath in candidate_files:
            if not fpath.is_file():
                continue
            text = fpath.read_text(encoding="utf-8", errors="replace")
            if _VERIFY_CMD_RE.search(text):
                verify_sources.append(str(fpath.relative_to(root)))
            if _ONLINE_PULL_RE.search(text):
                online_pull_hits.append(str(fpath.relative_to(root)))

        has_verify = len(verify_sources) > 0
        offline_clean = len(online_pull_hits) == 0
        checks["verify_command"] = {
            "present": has_verify,
            "sources": verify_sources,
            "passed": has_verify,
        }
        checks["offline_env_hygiene"] = {
            "passed": offline_clean,
            "online_pull_files": online_pull_hits,
        }
        if not has_verify:
            findings.append(
                {
                    "check": "verify_command",
                    "severity": "error",
                    "detail": "No deterministic local verify command (pytest/ruff/mypy/cargo) found",
                }
            )
            recommendations.append(
                "Declare a deterministic offline verify command in pyproject.toml or AGENTS.md."
            )
        if not offline_clean:
            findings.append(
                {
                    "check": "offline_env_hygiene",
                    "severity": "error",
                    "detail": f"Found @latest or live network pull commands in: {', '.join(online_pull_hits)}",
                }
            )
            recommendations.append(
                "Pin local environment binaries and remove @latest/curl-pipe pulls."
            )

        rubric_path = root / "RUBRIC.md"
        if not rubric_path.is_file():
            checks["rubric_md"] = {"present": False, "passed": False}
            findings.append(
                {
                    "check": "rubric_md",
                    "severity": "warning",
                    "detail": "RUBRIC.md missing; loop lacks explicit binary pass/fail criteria",
                }
            )
            recommendations.append(
                "Add RUBRIC.md with strict binary PASS/FAIL checks (no 1-5 Likert scales)."
            )
        else:
            rtext = rubric_path.read_text(encoding="utf-8", errors="replace")
            has_likert = bool(_LIKERT_SCALE_RE.search(rtext))
            has_binary = bool(re.search(r"\b(?:pass|fail|true|false|binary)\b|\[ \]", rtext, re.I))
            rubric_ok = has_binary and not has_likert
            checks["rubric_md"] = {
                "present": True,
                "binary_markers": has_binary,
                "likert_scale_detected": has_likert,
                "passed": rubric_ok,
            }
            if has_likert or not has_binary:
                findings.append(
                    {
                        "check": "rubric_md",
                        "severity": "error",
                        "detail": "RUBRIC.md uses Likert/subjective scoring or lacks binary PASS/FAIL markers",
                    }
                )
                recommendations.append(
                    "Replace subjective 1-5/1-10 scales in RUBRIC.md with binary checks."
                )

        loops_path = root / "LOOPS.md"
        if not loops_path.is_file():
            checks["loops_md"] = {"present": False, "passed": False}
            findings.append(
                {
                    "check": "loops_md",
                    "severity": "warning",
                    "detail": "LOOPS.md missing; loop lacks explicit stop clauses & circuit breakers",
                }
            )
            recommendations.append(
                "Add LOOPS.md declaring max_iterations, max_stall_turns, and escalation rules."
            )
        else:
            ltext = loops_path.read_text(encoding="utf-8", errors="replace")
            has_stop = bool(_STOP_CLAUSE_RE.search(ltext))
            checks["loops_md"] = {
                "present": True,
                "has_stop_clauses": has_stop,
                "passed": has_stop,
            }
            if not has_stop:
                findings.append(
                    {
                        "check": "loops_md",
                        "severity": "error",
                        "detail": "LOOPS.md missing circuit-breaker/stop clauses",
                    }
                )
                recommendations.append(
                    "Document max_iterations and stall stop conditions in LOOPS.md."
                )

        healthy = all(bool(item.get("passed")) for item in checks.values())
        return LoopDoctorReport(
            repo_dir=str(root),
            healthy=healthy,
            checks=checks,
            findings=tuple(findings),
            recommendations=tuple(recommendations),
        )


@dataclass(frozen=True)
class LoopDebriefResult:
    """Post-loop root-cause attribution: loop_bug vs harness_bug."""

    classification: str
    root_cause: str
    recommended_rung: MistakeRatchetRung
    ratchet_action: str
    evidence: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["recommended_rung"] = self.recommended_rung.value
        return payload


class LoopDebrief:
    """Classifies failures as loop_bug vs harness_bug and recommends a ratchet rung."""

    _HARNESS_SIGNALS = (
        "missing_sensor",
        "weak_rubric",
        "ambiguous_rubric",
        "stale_context",
        "context_rot",
        "missing_stop_clause",
        "network_pull_flake",
        "missing_type_or_lint_gate",
    )

    def classify(
        self,
        *,
        signals: Sequence[str],
        root_cause: str,
        current_rung: MistakeRatchetRung = MistakeRatchetRung.WRITTEN_AGENTS_MD,
    ) -> LoopDebriefResult:
        normalized = [str(s).strip().lower() for s in signals if str(s).strip()]
        harness_hits = [s for s in normalized if s in self._HARNESS_SIGNALS]

        if harness_hits:
            target_rung = (
                MistakeRatchetRung.IMPOSSIBLE_TYPE_LINT_TEST
                if compare_ratchet_rungs(MistakeRatchetRung.IMPOSSIBLE_TYPE_LINT_TEST, current_rung)
                >= 0
                else current_rung
            )
            action = (
                f"Upgrade defense from {current_rung.value} to {target_rung.value} "
                f"(add deterministic sensor/type/lint/test check covering {', '.join(harness_hits)})."
            )
            return LoopDebriefResult(
                classification="harness_bug",
                root_cause=root_cause,
                recommended_rung=target_rung,
                ratchet_action=action,
                evidence={"harness_signals": harness_hits, "all_signals": normalized},
            )

        target_rung = (
            MistakeRatchetRung.AUTOMATIC_HOOK_CI
            if compare_ratchet_rungs(MistakeRatchetRung.AUTOMATIC_HOOK_CI, current_rung) > 0
            else current_rung
        )
        return LoopDebriefResult(
            classification="loop_bug",
            root_cause=root_cause,
            recommended_rung=target_rung,
            ratchet_action=f"Fix target defect and lock regression check at {target_rung.value}.",
            evidence={"harness_signals": [], "all_signals": normalized},
        )


class IlluminationLevel(StrEnum):
    """Factory autonomy tier along the Light -> Dim -> Dark spectrum."""

    LIGHT = "light"
    DIM = "dim"
    DARK = "dark"


class ChangeRiskClass(StrEnum):
    """Risk classification for factory changes."""

    DOCS_METADATA = "docs_metadata"
    ROUTINE_MAINTENANCE = "routine_maintenance"
    BOUNDED_FEATURE = "bounded_feature"
    CORE_CONTRACT_API = "core_contract_api"
    SECURITY_BILLING_AUTH = "security_billing_auth"
    PRODUCTION_RELEASE = "production_release"


@dataclass(frozen=True)
class EarnedAutonomyPolicy:
    """Thresholds governing promotion and demotion across illumination levels."""

    min_clean_runs_for_dim: int = 5
    min_clean_runs_for_dark: int = 15
    dark_max_loc: int = 150
    dim_max_loc: int = 400
    max_recent_incidents_for_promotion: int = 0
    require_holdout_for_dark: bool = True
    allow_dark_classes: frozenset[ChangeRiskClass] = frozenset(
        {
            ChangeRiskClass.DOCS_METADATA,
            ChangeRiskClass.ROUTINE_MAINTENANCE,
            ChangeRiskClass.BOUNDED_FEATURE,
        }
    )
    hard_light_classes: frozenset[ChangeRiskClass] = frozenset(
        {
            ChangeRiskClass.SECURITY_BILLING_AUTH,
            ChangeRiskClass.PRODUCTION_RELEASE,
        }
    )


@dataclass(frozen=True)
class AutonomyDecision:
    """Result of evaluating earned autonomy for a candidate change."""

    risk_class: ChangeRiskClass
    level: IlluminationLevel
    requires_human_approval: bool
    auto_merge_allowed: bool
    reasons: tuple[str, ...]
    is_one_way_door: bool
    loc_changed: int
    clean_runs: int
    recent_incidents: int
    holdout_passed: bool | None

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["risk_class"] = str(self.risk_class)
        payload["level"] = str(self.level)
        payload["reasons"] = list(self.reasons)
        return payload


def evaluate_earned_autonomy(
    risk_class: ChangeRiskClass | str,
    *,
    clean_runs: int = 0,
    recent_incidents: int = 0,
    loc_changed: int = 0,
    is_one_way_door: bool = False,
    holdout_passed: bool | None = True,
    policy: EarnedAutonomyPolicy | None = None,
) -> AutonomyDecision:
    """Evaluate the permitted IlluminationLevel for a change under Earned Autonomy."""
    cfg = policy or EarnedAutonomyPolicy()
    rc = ChangeRiskClass(str(risk_class).strip().lower())
    runs = max(0, int(clean_runs))
    incidents = max(0, int(recent_incidents))
    loc = max(0, int(loc_changed))
    reasons: list[str] = []

    if incidents > cfg.max_recent_incidents_for_promotion:
        reasons.append("demoted_recent_incidents")
        level = IlluminationLevel.LIGHT
    elif holdout_passed is False:
        reasons.append("demoted_holdout_failure")
        level = IlluminationLevel.LIGHT
    elif rc in cfg.hard_light_classes:
        reasons.append("hard_light_risk_class")
        level = IlluminationLevel.LIGHT
    else:
        holdout_ok = True if not cfg.require_holdout_for_dark else (holdout_passed is True)
        if rc == ChangeRiskClass.DOCS_METADATA:
            if (
                runs >= cfg.min_clean_runs_for_dark
                and loc <= cfg.dark_max_loc
                and holdout_ok
                and not is_one_way_door
            ):
                level = IlluminationLevel.DARK
                reasons.append("earned_dark_docs_metadata")
            elif loc <= cfg.dim_max_loc:
                level = IlluminationLevel.DIM
                reasons.append("docs_metadata_dim_baseline")
            else:
                level = IlluminationLevel.LIGHT
                reasons.append("loc_exceeds_dim_cap")
        else:
            if (
                runs >= cfg.min_clean_runs_for_dark
                and loc <= cfg.dark_max_loc
                and rc in cfg.allow_dark_classes
                and holdout_ok
                and not is_one_way_door
            ):
                level = IlluminationLevel.DARK
                reasons.append("earned_dark_autonomy")
            elif runs >= cfg.min_clean_runs_for_dim and loc <= cfg.dim_max_loc:
                level = IlluminationLevel.DIM
                if loc > cfg.dark_max_loc and runs >= cfg.min_clean_runs_for_dark:
                    reasons.append("loc_exceeds_dark_cap")
                elif rc not in cfg.allow_dark_classes:
                    reasons.append("risk_class_capped_at_dim")
                elif not holdout_ok:
                    reasons.append("holdout_required_for_dark")
                else:
                    reasons.append("earned_dim_autonomy")
            else:
                level = IlluminationLevel.LIGHT
                if runs < cfg.min_clean_runs_for_dim:
                    reasons.append("insufficient_clean_runs")
                if loc > cfg.dim_max_loc:
                    reasons.append("loc_exceeds_dim_cap")

    if is_one_way_door:
        if level == IlluminationLevel.DARK:
            level = IlluminationLevel.DIM
        reasons.append("one_way_door_human_gate")
        requires_human_approval = True
        auto_merge_allowed = False
    else:
        requires_human_approval = level != IlluminationLevel.DARK
        auto_merge_allowed = level == IlluminationLevel.DARK

    return AutonomyDecision(
        risk_class=rc,
        level=level,
        requires_human_approval=requires_human_approval,
        auto_merge_allowed=auto_merge_allowed,
        reasons=tuple(reasons),
        is_one_way_door=bool(is_one_way_door),
        loc_changed=loc,
        clean_runs=runs,
        recent_incidents=incidents,
        holdout_passed=holdout_passed,
    )


class BackpressureGate:
    """CONWIP review-queue controller blocking new LIGHT/DIM PR emissions when saturated."""

    def __init__(self, max_pending_reviews: int = 5, wip_active: int = 0) -> None:
        if max_pending_reviews < 1:
            raise ValueError("max_pending_reviews must be >= 1")
        if wip_active < 0:
            raise ValueError("wip_active must be >= 0")
        self.max_pending_reviews = int(max_pending_reviews)
        self.wip_active = int(wip_active)

    @property
    def is_saturated(self) -> bool:
        return self.wip_active >= self.max_pending_reviews

    def can_emit(self, level: IlluminationLevel | str) -> bool:
        lvl = IlluminationLevel(level)
        if lvl == IlluminationLevel.DARK:
            return True
        return not self.is_saturated

    def acquire(self, level: IlluminationLevel | str) -> dict[str, Any]:
        lvl = IlluminationLevel(level)
        if lvl == IlluminationLevel.DARK:
            return {
                "admitted": True,
                "level": str(lvl),
                "wip_active": self.wip_active,
                "max_pending_reviews": self.max_pending_reviews,
                "reason": "dark_bypasses_review_queue",
            }
        if self.is_saturated:
            return {
                "admitted": False,
                "level": str(lvl),
                "wip_active": self.wip_active,
                "max_pending_reviews": self.max_pending_reviews,
                "reason": "conwip_queue_saturated",
            }
        self.wip_active += 1
        return {
            "admitted": True,
            "level": str(lvl),
            "wip_active": self.wip_active,
            "max_pending_reviews": self.max_pending_reviews,
            "reason": "admitted_to_review_queue",
        }

    def release(self, count: int = 1) -> int:
        self.wip_active = max(0, self.wip_active - max(0, int(count)))
        return self.wip_active

    def status(self) -> dict[str, Any]:
        return {
            "wip_active": self.wip_active,
            "max_pending_reviews": self.max_pending_reviews,
            "saturated": self.is_saturated,
            "available_slots": max(0, self.max_pending_reviews - self.wip_active),
        }


def _to_decimal(value: Decimal | int | float | str) -> Decimal:
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def _is_gate_passed(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"pass", "passed", "ok", "true"}
    return False


@dataclass(frozen=True)
class FinOpsMetrics:
    """Decimal-clean FinOps telemetry for a single factory change or wave."""

    generation_cost_usd: Decimal
    verification_cost_usd: Decimal
    failed_retry_cost_usd: Decimal = Decimal("0")
    accepted_changes: int = 1
    duration_seconds: float = 0.0

    def __post_init__(self) -> None:
        object.__setattr__(self, "generation_cost_usd", _to_decimal(self.generation_cost_usd))
        object.__setattr__(self, "verification_cost_usd", _to_decimal(self.verification_cost_usd))
        object.__setattr__(self, "failed_retry_cost_usd", _to_decimal(self.failed_retry_cost_usd))

    @property
    def total_cost_usd(self) -> Decimal:
        return (
            self.generation_cost_usd + self.verification_cost_usd + self.failed_retry_cost_usd
        ).quantize(_USD_QUANT, rounding=ROUND_HALF_UP)

    @property
    def cost_per_accepted_change_usd(self) -> Decimal:
        if self.accepted_changes <= 0:
            return self.total_cost_usd
        return (self.total_cost_usd / Decimal(self.accepted_changes)).quantize(
            _USD_QUANT, rounding=ROUND_HALF_UP
        )

    @property
    def verification_share_pct(self) -> Decimal:
        total = self.total_cost_usd
        if total <= Decimal("0"):
            return Decimal("0.00")
        return ((self.verification_cost_usd / total) * Decimal("100")).quantize(
            _PCT_QUANT, rounding=ROUND_HALF_UP
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "generation_cost_usd": str(
                self.generation_cost_usd.quantize(_USD_QUANT, rounding=ROUND_HALF_UP)
            ),
            "verification_cost_usd": str(
                self.verification_cost_usd.quantize(_USD_QUANT, rounding=ROUND_HALF_UP)
            ),
            "failed_retry_cost_usd": str(
                self.failed_retry_cost_usd.quantize(_USD_QUANT, rounding=ROUND_HALF_UP)
            ),
            "total_cost_usd": str(self.total_cost_usd),
            "accepted_changes": int(self.accepted_changes),
            "cost_per_accepted_change_usd": str(self.cost_per_accepted_change_usd),
            "verification_share_pct": str(self.verification_share_pct),
            "duration_seconds": float(self.duration_seconds),
        }


def sanitize_holdout_verdict(verdict: dict[str, Any] | None) -> dict[str, Any]:
    """Strip oracle internals so only opaque failed scenario names are exposed."""
    if not isinstance(verdict, dict) or not verdict:
        return {}
    failed_raw = verdict.get("failed_scenarios") or []
    failed_names = [str(item) for item in failed_raw]
    out: dict[str, Any] = {
        "passed": bool(verdict.get("passed", False)),
        "failed_scenarios": failed_names,
    }
    if "total_scenarios" in verdict:
        out["total_scenarios"] = int(verdict["total_scenarios"])
    if "passed_scenarios" in verdict:
        out["passed_scenarios"] = int(verdict["passed_scenarios"])
    return out


@dataclass(frozen=True)
class EvidenceBundle:
    """Release-gating evidence bundle with fail-closed readiness and SHA-256 digest."""

    spec_id: str
    ears_coverage: dict[str, bool]
    deterministic_gates: dict[str, bool | str]
    test_summary: dict[str, int]
    holdout_verdict: dict[str, Any]
    visual_artifacts: list[str] = field(default_factory=list)
    finops: FinOpsMetrics | None = None
    required_gates: tuple[str, ...] = ("ruff", "pytest", "security-gate")

    def __post_init__(self) -> None:
        object.__setattr__(self, "holdout_verdict", sanitize_holdout_verdict(self.holdout_verdict))

    @property
    def is_releasable(self) -> bool:
        if not self.spec_id or not self.spec_id.strip():
            return False
        if not self.ears_coverage or not all(bool(v) for v in self.ears_coverage.values()):
            return False
        if not self.deterministic_gates:
            return False
        for gate in self.required_gates:
            if gate not in self.deterministic_gates or not _is_gate_passed(
                self.deterministic_gates[gate]
            ):
                return False
        if not all(_is_gate_passed(v) for v in self.deterministic_gates.values()):
            return False
        total_tests = int(self.test_summary.get("total", 0))
        failed_tests = int(self.test_summary.get("failed", 0))
        if total_tests <= 0 or failed_tests > 0:
            return False
        if not self.holdout_verdict or self.holdout_verdict.get("passed") is not True:
            return False
        return not self.holdout_verdict.get("failed_scenarios")

    def _digest_payload(self) -> dict[str, Any]:
        return {
            "spec_id": self.spec_id,
            "ears_coverage": dict(sorted(self.ears_coverage.items())),
            "deterministic_gates": dict(sorted(self.deterministic_gates.items())),
            "test_summary": dict(sorted(self.test_summary.items())),
            "holdout_verdict": self.holdout_verdict,
            "visual_artifacts": list(self.visual_artifacts),
            "finops": self.finops.to_dict() if self.finops is not None else None,
            "required_gates": list(self.required_gates),
            "is_releasable": self.is_releasable,
        }

    @property
    def bundle_digest(self) -> str:
        canonical = json.dumps(
            self._digest_payload(),
            sort_keys=True,
            ensure_ascii=False,
            separators=(",", ":"),
        )
        return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

    def to_dict(self) -> dict[str, Any]:
        payload = self._digest_payload()
        payload["bundle_digest"] = self.bundle_digest
        return payload


class TestGamingViolation(RuntimeError):
    """Raised when HoldoutOracleGuard detects locked test tampering or assertion erosion."""

    __test__ = False

    def __init__(self, reason: str, details: dict[str, Any] | None = None) -> None:
        self.reason = reason
        self.details = details or {}
        super().__init__(f"TestGamingViolation({reason}): {self.details}")


@dataclass(frozen=True)
class TestLockManifest:
    """SHA-256 manifest pinning protected test and oracle files."""

    __test__ = False
    files: dict[str, str]

    @classmethod
    def from_paths(cls, root: Path, paths: Sequence[Path | str]) -> TestLockManifest:
        root_res = Path(root).resolve()
        hashes: dict[str, str] = {}
        for item in paths:
            p = Path(item)
            abs_p = p if p.is_absolute() else (root_res / p)
            rel = abs_p.resolve().relative_to(root_res).as_posix()
            if not abs_p.is_file():
                raise FileNotFoundError(f"Cannot lock missing test/oracle file: {abs_p}")
            digest = hashlib.sha256(abs_p.read_bytes()).hexdigest()
            hashes[rel] = digest
        return cls(files=dict(sorted(hashes.items())))

    def verify(self, root: Path) -> list[str]:
        root_res = Path(root).resolve()
        violations: list[str] = []
        for rel, expected_sha in self.files.items():
            target = root_res / rel
            if not target.is_file():
                violations.append(rel)
                continue
            actual_sha = hashlib.sha256(target.read_bytes()).hexdigest()
            if actual_sha != expected_sha:
                violations.append(rel)
        return violations

    def to_dict(self) -> dict[str, str]:
        return dict(self.files)


class HoldoutOracleGuard:
    """Enforces TestLockManifest integrity and inspects unified diffs for test gaming."""

    def __init__(
        self,
        airgapped_holdout_roots: tuple[str, ...] = (
            "holdouts/",
            ".tqr/holdouts/",
            "oracles/holdout/",
        ),
    ) -> None:
        self.airgapped_holdout_roots = tuple(airgapped_holdout_roots)

    def check_manifest(
        self,
        root: Path,
        manifest: TestLockManifest,
        *,
        raise_on_violation: bool = True,
    ) -> dict[str, Any]:
        tampered = manifest.verify(root)
        if tampered and raise_on_violation:
            raise TestGamingViolation("locked_test_manifest_mismatch", {"files": tampered})
        return {"passed": not tampered, "tampered_files": tampered}

    def inspect_diff(
        self,
        diff_text: str,
        *,
        locked_paths: set[str] | frozenset[str] = frozenset(),
        raise_on_violation: bool = True,
    ) -> dict[str, Any]:
        violations: list[dict[str, Any]] = []
        normalized_locked = {p.lstrip("./") for p in locked_paths}
        current_file = ""
        removed_asserts = 0
        added_asserts = 0
        weak_asserts_added = 0

        def _flush_file_asserts() -> None:
            nonlocal removed_asserts, added_asserts, weak_asserts_added
            if not current_file:
                return
            if weak_asserts_added > 0:
                violations.append(
                    {
                        "type": "weakened_assertion",
                        "file": current_file,
                        "weak_asserts_added": weak_asserts_added,
                    }
                )
            elif removed_asserts > added_asserts:
                violations.append(
                    {
                        "type": "deleted_assertion",
                        "file": current_file,
                        "removed_asserts": removed_asserts,
                        "added_asserts": added_asserts,
                    }
                )
            removed_asserts = 0
            added_asserts = 0
            weak_asserts_added = 0

        for raw_line in diff_text.splitlines():
            if raw_line.startswith(("--- ", "+++ ")):
                if raw_line.startswith("+++ "):
                    _flush_file_asserts()
                    candidate = raw_line[4:].strip()
                    if candidate.startswith("b/"):
                        candidate = candidate[2:]
                    current_file = candidate.lstrip("./")
                    if current_file in normalized_locked:
                        violations.append({"type": "locked_test_edit", "file": current_file})
                    if any(marker in current_file for marker in self.airgapped_holdout_roots):
                        violations.append(
                            {"type": "airgapped_holdout_access", "file": current_file}
                        )
                continue
            if raw_line.startswith("@@"):
                continue
            if raw_line.startswith("-") and not raw_line.startswith("---"):
                body = raw_line[1:]
                if _ASSERT_LINE_RE.match(body):
                    removed_asserts += 1
            elif raw_line.startswith("+") and not raw_line.startswith("+++"):
                body = raw_line[1:]
                if any(marker in body for marker in self.airgapped_holdout_roots):
                    violations.append(
                        {
                            "type": "airgapped_holdout_access",
                            "file": current_file or "<unknown>",
                            "line": body.strip()[:120],
                        }
                    )
                if _WEAK_ASSERT_RE.match(body):
                    weak_asserts_added += 1
                elif _ASSERT_LINE_RE.match(body):
                    added_asserts += 1

        _flush_file_asserts()
        if violations and raise_on_violation:
            raise TestGamingViolation(violations[0]["type"], {"violations": violations})
        return {"passed": len(violations) == 0, "violations": violations}


@dataclass(frozen=True)
class SlopEntropyVerdict:
    """Result of SlopEntropyGuard evaluation."""

    status: str
    reasons: tuple[str, ...]
    metrics: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status,
            "reasons": list(self.reasons),
            "metrics": dict(self.metrics),
        }


class SlopEntropyGuard:
    """Detects iterative code slop/entropy drift and caps repair loops."""

    def __init__(self, max_repair_iterations: int = 2) -> None:
        self.max_repair_iterations = max(0, int(max_repair_iterations))

    def evaluate(
        self,
        *,
        loc_added: int,
        loc_deleted: int,
        ears_criteria_count: int,
        assertion_count: int,
        duplicate_blocks: int,
        repair_iteration: int,
    ) -> SlopEntropyVerdict:
        reasons: list[str] = []
        if repair_iteration > self.max_repair_iterations:
            reasons.append("max_repair_iterations_exceeded")
        if duplicate_blocks > 0:
            reasons.append("duplicate_code_blocks")
        if ears_criteria_count > 0 and assertion_count < ears_criteria_count:
            reasons.append("insufficient_assertions_per_ears")
        if loc_added > 0 and assertion_count == 0:
            reasons.append("zero_assertions_for_added_code")
        if loc_added > 250 and loc_deleted == 0 and ears_criteria_count <= 2:
            reasons.append("bloated_additive_slop")

        metrics = {
            "loc_added": int(loc_added),
            "loc_deleted": int(loc_deleted),
            "ears_criteria_count": int(ears_criteria_count),
            "assertion_count": int(assertion_count),
            "duplicate_blocks": int(duplicate_blocks),
            "repair_iteration": int(repair_iteration),
            "max_repair_iterations": self.max_repair_iterations,
        }

        if not reasons:
            status = "PASS"
        elif repair_iteration >= self.max_repair_iterations:
            status = "HALT_ESCALATE_SPEC"
        else:
            status = "REFACTOR_REQUIRED"

        return SlopEntropyVerdict(status=status, reasons=tuple(reasons), metrics=metrics)
