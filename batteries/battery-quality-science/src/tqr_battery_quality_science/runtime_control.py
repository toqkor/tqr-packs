"""Runtime Harness Control: Loop Breaker, Whitelisted Checks, PIV State & Trace Evals."""

from __future__ import annotations

import json
import re
import statistics
import subprocess
import sys
from collections.abc import Sequence
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

_ISO_TS_RE = re.compile(r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?Z?")
_TMP_PATH_RE = re.compile(r"/(?:tmp|var/folders)/[^\s:]+")
_HEX_ADDR_RE = re.compile(r"0x[0-9a-fA-F]+")
_LINE_NO_RE = re.compile(r":\d+\b")

ALLOWED_NAMED_CHECKS: dict[str, tuple[str, ...]] = {
    "lint": ("ruff", "check", "."),
    "typecheck": ("mypy", "src"),
    "test": ("-m", "pytest", "-q"),
}


def normalize_failure_fingerprint(check_id: str, raw_error: str) -> str:
    """Normalize ephemeral timestamps, temp paths, line numbers, and hex addresses."""
    norm = _ISO_TS_RE.sub("<TS>", raw_error)
    norm = _TMP_PATH_RE.sub("<TMP>", norm)
    norm = _HEX_ADDR_RE.sub("<HEX>", norm)
    norm = _LINE_NO_RE.sub(":<LINE>", norm)
    compact = " ".join(norm.split())[:180]
    return f"{check_id.strip()}::{compact}"


class FailureFingerprintTracker:
    """Track normalized failure fingerprints to halt infinite self-repair loops."""

    def __init__(self, *, max_consecutive: int = 3, max_attempts: int = 5) -> None:
        self.max_consecutive = max(1, max_consecutive)
        self.max_attempts = max(1, max_attempts)
        self.last_failure: str | None = None
        self.consecutive_count: int = 0
        self.attempts: int = 0

    def record_failure(self, fingerprint: str) -> str:
        """Record a failed validation fingerprint and return continuation verdict."""
        if fingerprint == self.last_failure:
            self.consecutive_count += 1
        else:
            self.last_failure = fingerprint
            self.consecutive_count = 1
        self.attempts += 1

        if self.consecutive_count >= self.max_consecutive:
            return "stop_repeated_failure"
        if self.attempts >= self.max_attempts:
            return "stop_attempt_limit"
        return "retry"


def _run_safe_cmd(
    cmd: list[str], *, cwd: Path | None = None, timeout: float = 60.0
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd is not None else None,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=timeout,
        shell=False,
        check=False,
    )


def run_named_check(
    name: str,
    cwd: Path | str,
    *,
    timeout: float = 60.0,
    python_executable: str | None = None,
) -> dict[str, Any]:
    """Execute a strictly whitelisted named check (`lint`, `typecheck`, `test`) with trimmed logs."""
    if name not in ALLOWED_NAMED_CHECKS:
        raise ValueError(f"Unknown check: '{name}'. Allowed: {sorted(ALLOWED_NAMED_CHECKS)}")

    spec = ALLOWED_NAMED_CHECKS[name]
    cmd = [python_executable or sys.executable, *spec] if name == "test" else list(spec)
    try:
        res = _run_safe_cmd(cmd, cwd=Path(cwd), timeout=timeout)
        return {
            "check": name,
            "exit_code": res.returncode,
            "passed": res.returncode == 0,
            "stdout": res.stdout[-4000:],
            "stderr": res.stderr[-2000:],
        }
    except subprocess.TimeoutExpired:
        return {
            "check": name,
            "exit_code": None,
            "passed": False,
            "error": "Command timed out",
            "stdout": "",
            "stderr": "",
        }


def build_runtime_git_context(repo: Path | str) -> dict[str, Any]:
    """Build compact runtime Git + test-file context summary for task start."""
    root = Path(repo).resolve()
    branch_res = _run_safe_cmd(["git", "-C", str(root), "branch", "--show-current"], timeout=10.0)
    head_res = _run_safe_cmd(["git", "-C", str(root), "rev-parse", "--short", "HEAD"], timeout=10.0)
    status_res = _run_safe_cmd(["git", "-C", str(root), "status", "--short"], timeout=10.0)

    tests_dir = root / "tests"
    test_files: list[str] = []
    if tests_dir.is_dir():
        test_files = [
            p.relative_to(root).as_posix() for p in sorted(tests_dir.rglob("test_*.py"))[:20]
        ]

    return {
        "repo": str(root),
        "branch": branch_res.stdout.strip() if branch_res.returncode == 0 else "",
        "head_sha": head_res.stdout.strip() if head_res.returncode == 0 else "",
        "status": status_res.stdout.strip() if status_res.returncode == 0 else "",
        "tests": test_files,
    }


_PIV_STAGES: tuple[str, ...] = ("plan", "implement", "validate", "complete")


@dataclass
class ResumableTaskState:
    """Durable PIV task-state snapshot anchored to Git branch and HEAD SHA."""

    task_id: str
    stage: str = "init"
    status: str = "pending"
    plan_file: str = ""
    branch: str = ""
    head_sha: str = ""
    completed_stages: list[str] = field(default_factory=list)
    failed_check: str = ""
    attempts: int = 0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ResumableTaskState:
        return cls(
            task_id=str(data.get("task_id", "task-default")),
            stage=str(data.get("stage", "init")),
            status=str(data.get("status", "pending")),
            plan_file=str(data.get("plan_file", "")),
            branch=str(data.get("branch", "")),
            head_sha=str(data.get("head_sha", "")),
            completed_stages=list(data.get("completed_stages", [])),
            failed_check=str(data.get("failed_check", "")),
            attempts=int(data.get("attempts", 0)),
        )


class PIVStageController:
    """Enforce Plan -> Implement -> Validate -> Complete ordering with JSON & QLOOM persistence."""

    def __init__(self, state_file: Path | str, task_id: str = "piv-task") -> None:
        self.state_file = Path(state_file)
        if self.state_file.is_file():
            self.state = ResumableTaskState.from_dict(
                json.loads(self.state_file.read_text(encoding="utf-8"))
            )
        else:
            self.state = ResumableTaskState(task_id=task_id)

    def _validate_stage_transition(self, target_stage: str, *, validation_passed: bool) -> None:
        if target_stage not in _PIV_STAGES:
            raise ValueError(f"Unknown PIV stage '{target_stage}'.")
        prereqs = {"implement": "plan", "validate": "implement"}
        req = prereqs.get(target_stage)
        if req and req not in self.state.completed_stages:
            raise RuntimeError(
                f"PIV gate blocked: cannot '{target_stage}' before '{req}' completes."
            )
        if target_stage == "complete" and (
            "validate" not in self.state.completed_stages or not validation_passed
        ):
            raise RuntimeError("PIV gate blocked: cannot 'complete' without passing 'validate'.")

    def advance(
        self,
        target_stage: str,
        *,
        branch: str = "",
        head_sha: str = "",
        plan_file: str = "",
        validation_passed: bool = False,
    ) -> ResumableTaskState:
        self._validate_stage_transition(target_stage, validation_passed=validation_passed)
        self.state.stage = target_stage
        self.state.status = "completed" if target_stage == "complete" else "in_progress"
        self.state.plan_file = plan_file or self.state.plan_file
        self.state.branch = branch or self.state.branch
        self.state.head_sha = head_sha or self.state.head_sha
        if target_stage not in self.state.completed_stages:
            self.state.completed_stages.append(target_stage)
        self.save()
        return self.state

    def save(self) -> None:
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        self.state_file.write_text(
            json.dumps(self.state.to_dict(), indent=2) + "\n",
            encoding="utf-8",
        )

    def export_qloom(self) -> str:
        """Export current PIV state as a QLOOM/2.0 handoff packet."""
        actions = ", ".join(self.state.completed_stages) or self.state.stage
        return (
            "QLOOM/2.0\n"
            f"id: piv-{self.state.task_id}\n"
            f"tier: L1\n"
            f"state: {self.state.stage.upper()}\n"
            f"charter.goal: PIV stage={self.state.stage} status={self.state.status} "
            f"branch={self.state.branch or 'unknown'} head={self.state.head_sha or 'unknown'}\n"
            f"pulse.focus: {self.state.stage}\n"
            f"pulse.next: [{actions}]\n"
        )


def verify_resume_against_repo(
    state: ResumableTaskState,
    live_git_context: dict[str, Any],
) -> dict[str, Any]:
    """Re-verify saved task state against live Git branch, HEAD SHA, and dirty tree."""
    drift_flags: list[str] = []
    live_branch = str(live_git_context.get("branch", ""))
    live_head = str(live_git_context.get("head_sha", ""))
    live_status = str(live_git_context.get("status", "")).strip()

    if state.branch and live_branch and state.branch != live_branch:
        drift_flags.append("STALE_BRANCH_DRIFT")
    if state.head_sha and live_head and state.head_sha != live_head:
        drift_flags.append("STALE_HEAD_DRIFT")
    if live_status:
        drift_flags.append("DIRTY_TREE_INVALIDATION")

    return {
        "safe_to_resume": len(drift_flags) == 0,
        "drift_flags": drift_flags,
        "saved_branch": state.branch,
        "live_branch": live_branch,
        "saved_head": state.head_sha,
        "live_head": live_head,
    }


@dataclass(frozen=True, slots=True)
class ExecutionTraceLog:
    """Compact execution trace summary for harness-vs-harness evaluation."""

    task_id: str
    completed: bool
    repeated_failures: int = 0
    tool_calls: int = 0
    elapsed_s: float = 0.0
    tokens: int = 0


class ExecutionTraceEvaluator:
    """Compare baseline vs candidate harness execution traces across representative tasks."""

    @staticmethod
    def compare_harness_runs(
        baseline_runs: Sequence[ExecutionTraceLog],
        candidate_runs: Sequence[ExecutionTraceLog],
    ) -> dict[str, Any]:
        if not baseline_runs or not candidate_runs:
            return {"verdict": "INCONCLUSIVE", "completion_delta": 0.0, "token_delta": 0.0}

        base_rate = sum(1 for r in baseline_runs if r.completed) / len(baseline_runs)
        cand_rate = sum(1 for r in candidate_runs if r.completed) / len(candidate_runs)
        base_tok = statistics.mean(r.tokens for r in baseline_runs)
        cand_tok = statistics.mean(r.tokens for r in candidate_runs)
        base_rep = statistics.mean(r.repeated_failures for r in baseline_runs)
        cand_rep = statistics.mean(r.repeated_failures for r in candidate_runs)

        return {
            "baseline_completion_rate": round(base_rate, 4),
            "candidate_completion_rate": round(cand_rate, 4),
            "completion_delta": round(cand_rate - base_rate, 4),
            "token_delta": round(cand_tok - base_tok, 2),
            "repeated_failure_delta": round(cand_rep - base_rep, 2),
            "improved": cand_rate >= base_rate and cand_rep <= base_rep,
        }


def validate_piv_plan_markdown(plan_md: str) -> dict[str, Any]:
    """Validate that a PIV plan defines Scope, Constraints, and Acceptance criteria."""
    low = plan_md.lower()
    required = ("## scope", "## constraints", "## acceptance criteria")
    missing = [sec for sec in required if sec not in low]
    return {"valid": len(missing) == 0, "missing_sections": missing}


class ExecutionTraceRecorder:
    """Record compact timestamped harness lifecycle events for failure-pattern diagnosis."""

    def __init__(self) -> None:
        self.events: list[tuple[str, str]] = []

    def record(self, event_name: str, *, timestamp: str = "") -> None:
        ts = timestamp or datetime.now(UTC).strftime("%H:%M:%S")
        self.events.append((ts, event_name.strip()))

    def format_log(self) -> str:
        return "\n".join(f"{ts}  {ev}" for ts, ev in self.events)


SANDBOX_TIER_SOFTWARE_KERNEL = "software-kernel"
SANDBOX_TIER_HARDWARE_MICROVM = "hardware-microvm"

_SECRET_ENV_RE = re.compile(
    r"(?i)(?:token|secret|passw(?:or)?d|api[_-]?key|credential|private[_-]?key|session|cookie|auth)"
)
_ENV_ALLOW: frozenset[str] = frozenset(
    {"PATH", "HOME", "LANG", "LC_ALL", "TERM", "TZ", "TMPDIR", "PWD", "USER", "SHELL"}
)


@dataclass(frozen=True)
class SandboxPolicy:
    """Vendor-neutral sandbox decision. Credentials never enter the sandbox."""

    tier: str
    network: str
    credentials: str
    writable_paths: tuple[str, ...]
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def scrub_credentials_env(env: dict[str, str]) -> dict[str, str]:
    """Return a copy of `env` with every secret-like variable removed."""
    return {
        k: v
        for k, v in env.items()
        if k in _ENV_ALLOW
        or (not _SECRET_ENV_RE.search(k) and not k.startswith(("AWS_", "GCP_", "AZURE_")))
    }


def select_sandbox_tier(
    *,
    untrusted_code: bool = False,
    multi_tenant: bool = False,
    needs_network: bool = False,
    writable_paths: Sequence[str] = (),
) -> SandboxPolicy:
    """Choose software-kernel or hardware-microvm isolation."""
    hardware = bool(untrusted_code or multi_tenant)
    tier = SANDBOX_TIER_HARDWARE_MICROVM if hardware else SANDBOX_TIER_SOFTWARE_KERNEL
    reason = (
        "untrusted code or multi-tenant workload: hypervisor boundary required"
        if hardware
        else "trusted single-tenant workload: user-space kernel isolation is enough"
    )
    return SandboxPolicy(
        tier=tier,
        network="egress-allowlist" if needs_network else "none",
        credentials="none",
        writable_paths=tuple(writable_paths),
        reason=reason,
    )


class SelfRecoveryCircuitBreaker:
    """Failure-fingerprint circuit breaker for agent self-repair loops."""

    def __init__(self, *, max_consecutive: int = 3, max_attempts: int = 5) -> None:
        self._tracker = FailureFingerprintTracker(
            max_consecutive=max_consecutive, max_attempts=max_attempts
        )
        self.state = "closed"
        self.history: list[str] = []

    def record_failure(self, check_id: str, raw_error: str) -> dict[str, Any]:
        if self.state == "open":
            return {"state": "open", "verdict": "stopped", "escalate": True}
        fp = normalize_failure_fingerprint(check_id, raw_error)
        self.history.append(fp)
        verdict = self._tracker.record_failure(fp)
        if verdict != "retry":
            self.state = "open"
        return {
            "state": self.state,
            "verdict": verdict,
            "fingerprint": fp,
            "escalate": self.state == "open",
        }

    def record_success(self) -> None:
        self._tracker = FailureFingerprintTracker(
            max_consecutive=self._tracker.max_consecutive,
            max_attempts=self._tracker.max_attempts,
        )
        self.state = "closed"

    def half_open(self) -> None:
        """Allow exactly one probe after an operator intervenes."""
        if self.state == "open":
            self._tracker.consecutive_count = self._tracker.max_consecutive - 1
            self._tracker.attempts = min(self._tracker.attempts, self._tracker.max_attempts - 1)
            self.state = "half_open"
