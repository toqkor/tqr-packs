"""Vendor-neutral evaluation runner, pass@k/pass^k estimators, judge calibration, and trace-to-eval."""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

_INLINE_SECRET_RE = re.compile(
    r"\b(?:sk-[A-Za-z0-9]{12,}|gh[po]_[A-Za-z0-9]{12,}|AIza[A-Za-z0-9_-]{20,}|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})\b"
)


@dataclass(frozen=True, slots=True)
class EvalSampleResult:
    """Typed single-trial result returned by an evaluation runner."""

    output: str
    passed: bool
    score: float = 1.0
    latency_ms: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "output": self.output,
            "passed": self.passed,
            "score": round(float(self.score), 6),
            "latency_ms": round(max(0.0, float(self.latency_ms)), 3),
            "metadata": dict(self.metadata),
        }


EvalRunnerFn = Callable[[Mapping[str, Any]], EvalSampleResult | Mapping[str, Any] | str]

RUBRIC_JUDGE_TEMPLATES: dict[str, dict[str, Any]] = {
    "closed_qa": {
        "id": "closed_qa",
        "choices": ["A", "B"],
        "passing_choices": ["A"],
        "instruction": (
            "Compare candidate output strictly against the reference answer. "
            "Respond A if factually equivalent and complete, else B."
        ),
    },
    "factual_grounding": {
        "id": "factual_grounding",
        "choices": ["SUPPORTED", "CONTRADICTED", "UNSUPPORTED"],
        "passing_choices": ["SUPPORTED"],
        "instruction": (
            "Verify every claim in the candidate output against provided evidence. "
            "Return SUPPORTED only when zero unsupported or contradicted claims exist."
        ),
    },
    "criteria_rubric": {
        "id": "criteria_rubric",
        "choices": ["PASS", "PARTIAL", "FAIL"],
        "passing_choices": ["PASS"],
        "instruction": (
            "Grade candidate output against explicit binary rubric criteria; "
            "return PASS only when every mandatory invariant is satisfied."
        ),
    },
}


def compute_pass_at_k(n: int, c: int, k: int) -> float:
    """Compute unbiased pass@k capability estimator: 1 - comb(n - c, k) / comb(n, k)."""
    if n <= 0 or k <= 0 or k > n:
        raise ValueError(f"Require 1 <= k <= n, got n={n}, k={k}.")
    if c < 0 or c > n:
        raise ValueError(f"Require 0 <= c <= n, got n={n}, c={c}.")
    if n - c < k:
        return 1.0
    return round(1.0 - (math.comb(n - c, k) / math.comb(n, k)), 6)


def compute_pass_power_k(n: int, c: int, k: int) -> dict[str, Any]:
    """Compute pass^k reliability metric alongside pass@k and consistent-wrong detection."""
    pass_at_k = compute_pass_at_k(n, c, k)
    p = c / n
    pass_power_k = round(p**k, 6)
    gap = round(pass_at_k - pass_power_k, 6)
    consistent_wrong = (n >= 2 and k >= 2 and c == 0) or (gap >= 0.35)
    return {
        "n": n,
        "c": c,
        "k": k,
        "single_trial_rate": round(p, 6),
        "pass_at_k": pass_at_k,
        "pass_power_k": pass_power_k,
        "reliability_gap": gap,
        "consistent_wrong_detected": consistent_wrong,
    }


def _coerce_sample_result(
    raw: EvalSampleResult | Mapping[str, Any] | str,
    expected: Any,
) -> EvalSampleResult:
    if isinstance(raw, EvalSampleResult):
        return raw
    if isinstance(raw, Mapping):
        output = str(raw.get("output", ""))
        passed = bool(raw["passed"]) if "passed" in raw else (
            expected is not None and output.strip() == str(expected).strip()
        )
        score = float(raw.get("score", 1.0 if passed else 0.0))
        latency = float(raw.get("latency_ms", 0.0))
        meta = dict(raw["metadata"]) if isinstance(raw.get("metadata"), Mapping) else {}
        return EvalSampleResult(output=output, passed=passed, score=score, latency_ms=latency, metadata=meta)
    output_str = str(raw)
    passed = expected is not None and output_str.strip() == str(expected).strip()
    return EvalSampleResult(output=output_str, passed=passed, score=1.0 if passed else 0.0)


def run_eval_suite(
    cases: Sequence[Mapping[str, Any]],
    runner_fn: EvalRunnerFn,
    *,
    k_trials: int = 1,
) -> dict[str, Any]:
    """Execute an evaluation suite over a vendor-neutral EvalRunnerFn with pass@k/pass^k metrics."""
    trials = max(1, int(k_trials))
    case_reports: list[dict[str, Any]] = []
    total_passes = 0
    total_runs = 0
    consistent_wrong_cases: list[str] = []

    for idx, case in enumerate(cases):
        case_id = str(case.get("id") or f"case-{idx}").strip()
        expected = case.get("expected")
        trial_results: list[EvalSampleResult] = []
        for _ in range(trials):
            res = _coerce_sample_result(runner_fn(case), expected)
            trial_results.append(res)
        c_pass = sum(1 for r in trial_results if r.passed)
        total_passes += c_pass
        total_runs += trials
        k_metrics = compute_pass_power_k(trials, c_pass, trials)
        if k_metrics["consistent_wrong_detected"]:
            consistent_wrong_cases.append(case_id)
        case_reports.append(
            {
                "id": case_id,
                "passed": c_pass == trials,
                "passes": c_pass,
                "trials": trials,
                "mean_score": round(sum(r.score for r in trial_results) / trials, 6),
                "pass_at_k": k_metrics["pass_at_k"],
                "pass_power_k": k_metrics["pass_power_k"],
                "consistent_wrong_detected": k_metrics["consistent_wrong_detected"],
                "samples": [r.to_dict() for r in trial_results],
            }
        )

    pass_rate = round(total_passes / total_runs, 6) if total_runs > 0 else 0.0
    return {
        "total_cases": len(cases),
        "k_trials": trials,
        "total_runs": total_runs,
        "overall_pass_rate": pass_rate,
        "consistent_wrong_cases": consistent_wrong_cases,
        "cases": case_reports,
    }


def compare_case_level_regressions(
    baseline_cases: Sequence[Mapping[str, Any]],
    candidate_cases: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    """Detect case-level regressions even when aggregate pass rates appear flat or improved."""
    base_map = {str(c.get("id", "")).strip(): bool(c.get("passed", False)) for c in baseline_cases if str(c.get("id", "")).strip()}
    cand_map = {str(c.get("id", "")).strip(): bool(c.get("passed", False)) for c in candidate_cases if str(c.get("id", "")).strip()}

    regressions: list[str] = []
    improvements: list[str] = []
    unchanged = 0
    for cid in sorted(set(base_map) & set(cand_map)):
        b_ok, c_ok = base_map[cid], cand_map[cid]
        if b_ok and not c_ok:
            regressions.append(cid)
        elif not b_ok and c_ok:
            improvements.append(cid)
        else:
            unchanged += 1

    base_rate = round(sum(base_map.values()) / len(base_map), 6) if base_map else 0.0
    cand_rate = round(sum(cand_map.values()) / len(cand_map), 6) if cand_map else 0.0
    masked = bool(regressions) and cand_rate >= base_rate
    return {
        "passed": len(regressions) == 0,
        "baseline_pass_rate": base_rate,
        "candidate_pass_rate": cand_rate,
        "regressions": regressions,
        "improvements": improvements,
        "unchanged_count": unchanged,
        "masked_by_aggregate_average": masked,
    }


def compute_cohens_kappa(
    rater_a: Sequence[int | str | bool],
    rater_b: Sequence[int | str | bool],
) -> dict[str, Any]:
    """Compute inter-rater Cohen's kappa for rubric judge calibration against human labels."""
    if not rater_a or len(rater_a) != len(rater_b):
        raise ValueError("rater_a and rater_b must be non-empty sequences of equal length.")
    n = len(rater_a)
    labels = sorted({str(x) for x in rater_a} | {str(x) for x in rater_b})
    po = sum(1 for a, b in zip(rater_a, rater_b, strict=True) if str(a) == str(b)) / n
    pe = 0.0
    for lbl in labels:
        pa = sum(1 for a in rater_a if str(a) == lbl) / n
        pb = sum(1 for b in rater_b if str(b) == lbl) / n
        pe += pa * pb

    if abs(1.0 - pe) < 1e-12:
        kappa = 1.0 if abs(po - 1.0) < 1e-12 else 0.0
    else:
        kappa = (po - pe) / (1.0 - pe)

    if kappa >= 0.80:
        band = "almost_perfect"
    elif kappa >= 0.60:
        band = "substantial"
    elif kappa >= 0.40:
        band = "moderate"
    else:
        band = "poor"

    return {
        "n": n,
        "observed_agreement": round(po, 6),
        "expected_agreement": round(pe, 6),
        "kappa": round(kappa, 6),
        "band": band,
        "calibrated": kappa >= 0.60,
    }


def evaluate_rolling_trace_alert(
    window_scores: Sequence[float],
    *,
    floor: float = 0.80,
    max_drop: float = 0.10,
    baseline_mean: float | None = None,
) -> dict[str, Any]:
    """Evaluate rolling production trace scores against quality floor and drift drop alerts."""
    values = [float(s) for s in window_scores]
    if not values or any(not math.isfinite(v) for v in values):
        raise ValueError("window_scores must contain at least one finite score.")
    mean_score = sum(values) / len(values)
    alerts: list[str] = []
    if mean_score < float(floor):
        alerts.append(f"ROLLING_SCORE_BELOW_FLOOR:{mean_score:.4f}<{float(floor):.4f}")
    drop: float | None = None
    if baseline_mean is not None:
        drop = float(baseline_mean) - mean_score
        if drop > float(max_drop):
            alerts.append(f"ROLLING_SCORE_DROP_EXCEEDED:{drop:.4f}>{float(max_drop):.4f}")
    return {
        "passed": len(alerts) == 0,
        "window_size": len(values),
        "window_mean": round(mean_score, 6),
        "floor": round(float(floor), 6),
        "drop_from_baseline": round(drop, 6) if drop is not None else None,
        "alerts": alerts,
    }


def _redact_text(text: str) -> str:
    return _INLINE_SECRET_RE.sub("[REDACTED]", text)


def convert_failed_trace_to_eval_case(trace: Mapping[str, Any]) -> dict[str, Any]:
    """Convert a sanitized failed execution trace into a deterministic holdout regression case."""
    trace_id = str(trace.get("trace_id") or trace.get("id") or "trace-unknown").strip()
    raw_input = _redact_text(str(trace.get("input", "")).strip())
    raw_failure = _redact_text(str(trace.get("failure_reason") or trace.get("error") or "").strip())
    raw_expected = _redact_text(str(trace.get("expected_invariant") or trace.get("expected") or "").strip())
    if not raw_input:
        raise ValueError("Failed trace requires a non-empty 'input' field.")
    if not raw_failure:
        raise ValueError("Failed trace requires a non-empty 'failure_reason' or 'error' field.")
    return {
        "id": f"reg-{trace_id}",
        "source_trace_id": trace_id,
        "input": raw_input,
        "expected_invariant": raw_expected or f"Must not fail with: {raw_failure}",
        "failure_reason": raw_failure,
        "severity": str(trace.get("severity", "high")).strip().lower(),
        "sanitized": True,
    }
