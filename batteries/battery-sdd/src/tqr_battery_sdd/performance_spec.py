"""Quantitative performance specification validator and staged feature-ledger auditor."""

from __future__ import annotations

import math
import re
from collections.abc import Mapping, Sequence
from typing import Any

VALID_TRAFFIC_MODELS: frozenset[str] = frozenset({"open", "closed"})
VALID_CACHE_STATES: frozenset[str] = frozenset({"cold", "warm", "mixed"})

_HEX_SHA_RE = re.compile(r"^[0-9a-fA-F]{7,40}$")
_STALE_DOC_REF_RE = re.compile(r"(?:^|/)(?:import/20\d\d-|TODO|TBD)(?:$|/|\b)")


def _is_positive_number(value: Any) -> bool:
    return (
        not isinstance(value, bool)
        and isinstance(value, (int, float))
        and math.isfinite(float(value))
        and float(value) > 0.0
    )


def _is_positive_int(value: Any) -> bool:
    return not isinstance(value, bool) and isinstance(value, int) and value >= 1


def validate_performance_spec(spec: Mapping[str, Any]) -> dict[str, Any]:
    """Validate a quantitative agent performance specification.

    Enforces dual dataset sizing (typical + max), concurrency, open/closed traffic model,
    cache state, hardware/environment pinning, absolute baseline + commit SHA, p95/p99 latency SLO,
    peak memory ceiling, control-set equivalence, error-rate ceiling, and statistical rigor
    (>= 10 interleaved repetitions with uncertainty interval reporting).
    """
    violations: list[dict[str, str]] = []
    missing_fields: list[str] = []

    def _fail(code: str, field: str, message: str, *, missing: bool = False) -> None:
        if missing:
            missing_fields.append(field)
        violations.append({"code": code, "field": field, "message": message})

    typical = spec.get("typical_dataset_size")
    max_expected = spec.get("max_expected_dataset_size")
    if not _is_positive_int(typical):
        _fail(
            "PERF_MISSING_TYPICAL_DATASET_SIZE",
            "typical_dataset_size",
            "Declare positive integer typical_dataset_size.",
            missing=typical is None,
        )
    if not _is_positive_int(max_expected):
        _fail(
            "PERF_MISSING_MAX_DATASET_SIZE",
            "max_expected_dataset_size",
            "Declare positive integer max_expected_dataset_size for tail-scale verification.",
            missing=max_expected is None,
        )
    if (
        isinstance(typical, int)
        and not isinstance(typical, bool)
        and typical > 0
        and isinstance(max_expected, int)
        and not isinstance(max_expected, bool)
        and max_expected > 0
        and max_expected < typical
    ):
        _fail(
            "PERF_MAX_SMALLER_THAN_TYPICAL",
            "max_expected_dataset_size",
            "max_expected_dataset_size must be >= typical_dataset_size.",
        )

    concurrency = spec.get("concurrency")
    if not _is_positive_int(concurrency):
        _fail(
            "PERF_INVALID_CONCURRENCY",
            "concurrency",
            "Declare integer concurrency >= 1.",
            missing=concurrency is None,
        )

    traffic_model = str(spec.get("traffic_model", "")).strip().lower()
    if traffic_model not in VALID_TRAFFIC_MODELS:
        _fail(
            "PERF_INVALID_TRAFFIC_MODEL",
            "traffic_model",
            "traffic_model must be 'open' or 'closed'.",
            missing="traffic_model" not in spec,
        )

    cache_state = str(spec.get("cache_state", "")).strip().lower()
    if cache_state not in VALID_CACHE_STATES:
        _fail(
            "PERF_INVALID_CACHE_STATE",
            "cache_state",
            "cache_state must be 'cold', 'warm', or 'mixed'.",
            missing="cache_state" not in spec,
        )

    env = spec.get("environment")
    if not (
        (isinstance(env, str) and bool(env.strip()))
        or (isinstance(env, Mapping) and len(env) > 0)
    ):
        _fail(
            "PERF_MISSING_ENVIRONMENT",
            "environment",
            "Pin CPU/RAM/runtime environment baseline.",
            missing=env is None,
        )

    p95 = spec.get("p95_ms_slo")
    p99 = spec.get("p99_ms_slo")
    if not (_is_positive_number(p95) or _is_positive_number(p99)):
        _fail(
            "PERF_MISSING_LATENCY_SLO",
            "p95_ms_slo",
            "Specify positive p95_ms_slo or p99_ms_slo in milliseconds.",
            missing=(p95 is None and p99 is None),
        )

    baseline_ms = spec.get("baseline_ms")
    if not _is_positive_number(baseline_ms):
        _fail(
            "PERF_MISSING_ABSOLUTE_BASELINE",
            "baseline_ms",
            "Specify positive numeric baseline_ms rather than relative percentages alone.",
            missing=baseline_ms is None,
        )

    commit_sha = str(spec.get("baseline_commit_sha", "")).strip()
    if not _HEX_SHA_RE.fullmatch(commit_sha):
        _fail(
            "PERF_MISSING_BASELINE_COMMIT_SHA",
            "baseline_commit_sha",
            "Pin baseline_commit_sha (7..40 hex chars) for reproducible comparison.",
            missing="baseline_commit_sha" not in spec,
        )

    peak_mem = spec.get("peak_memory_mb_limit")
    if not _is_positive_number(peak_mem):
        _fail(
            "PERF_MISSING_MEMORY_CEILING",
            "peak_memory_mb_limit",
            "Specify positive peak_memory_mb_limit in MB.",
            missing=peak_mem is None,
        )

    control_eq = spec.get("control_set_equivalence")
    control_ok = (control_eq is True) or (isinstance(control_eq, str) and bool(control_eq.strip()))
    if not control_ok:
        _fail(
            "PERF_MISSING_CONTROL_EQUIVALENCE",
            "control_set_equivalence",
            "Require control_set_equivalence proof so optimization cannot alter semantics.",
            missing="control_set_equivalence" not in spec,
        )

    err_ceiling = spec.get("error_rate_ceiling")
    err_ok = (
        not isinstance(err_ceiling, bool)
        and isinstance(err_ceiling, (int, float))
        and math.isfinite(float(err_ceiling))
        and 0.0 <= float(err_ceiling) <= 1.0
    )
    if not err_ok:
        _fail(
            "PERF_INVALID_ERROR_RATE_CEILING",
            "error_rate_ceiling",
            "Specify error_rate_ceiling in [0.0, 1.0].",
            missing=err_ceiling is None,
        )

    repetitions = spec.get("repetitions")
    if isinstance(repetitions, bool) or not isinstance(repetitions, int) or repetitions < 10:
        _fail(
            "PERF_INSUFFICIENT_REPETITIONS",
            "repetitions",
            "Require repetitions >= 10 for stable tail-latency estimation.",
            missing=repetitions is None,
        )

    if spec.get("interleaved_runs") is not True:
        _fail(
            "PERF_NON_INTERLEAVED_RUNS",
            "interleaved_runs",
            "Set interleaved_runs=True to cancel thermal and background drift.",
            missing="interleaved_runs" not in spec,
        )

    if spec.get("uncertainty_interval_reported") is not True:
        _fail(
            "PERF_MISSING_UNCERTAINTY_INTERVAL",
            "uncertainty_interval_reported",
            "Set uncertainty_interval_reported=True (bootstrap CI or IQR required).",
            missing="uncertainty_interval_reported" not in spec,
        )

    total_checks = 14
    passed_checks = max(0, total_checks - len(violations))
    return {
        "valid": len(violations) == 0,
        "score": round((passed_checks / total_checks) * 100.0, 2),
        "missing_fields": sorted(set(missing_fields)),
        "violations": violations,
    }


def audit_staged_feature_ledger(
    features: Sequence[Mapping[str, Any]],
    *,
    plan_text: str = "",
    registered_hooks: Sequence[str] = (),
    referenced_docs: Sequence[str] | None = None,
    auto_push_before_review: bool = False,
) -> dict[str, Any]:
    """Audit a staged plan-before-code feature ledger for contract integrity and verification proof."""
    violations: list[dict[str, Any]] = []
    passing_count = 0
    total_count = len(features)

    if not features:
        violations.append(
            {
                "code": "LEDGER_EMPTY_FEATURE_LIST",
                "feature_id": None,
                "message": "Staged feature ledger must declare at least one immutable feature check.",
            }
        )

    seen_ids: set[str] = set()
    for idx, item in enumerate(features):
        fid = str(item.get("id", "")).strip() or f"feature-{idx}"
        if fid in seen_ids:
            violations.append(
                {
                    "code": "LEDGER_DUPLICATE_FEATURE_ID",
                    "feature_id": fid,
                    "message": f"Duplicate feature id '{fid}' in feature ledger.",
                }
            )
        seen_ids.add(fid)

        if item.get("deleted") is True or str(item.get("status", "")).strip().lower() == "removed":
            violations.append(
                {
                    "code": "LEDGER_MUTATED_FEATURE_CONTRACT",
                    "feature_id": fid,
                    "message": f"Feature '{fid}' may not be deleted or weakened to fake green status.",
                }
            )

        desc = str(item.get("description", "")).strip()
        if not desc:
            violations.append(
                {
                    "code": "LEDGER_MISSING_DESCRIPTION",
                    "feature_id": fid,
                    "message": f"Feature '{fid}' is missing a testable description.",
                }
            )

        passes = item.get("passes")
        if not isinstance(passes, bool):
            violations.append(
                {
                    "code": "LEDGER_NON_BOOLEAN_PASS_FLAG",
                    "feature_id": fid,
                    "message": f"Feature '{fid}' passes flag must be a boolean.",
                }
            )
        elif passes is True:
            passing_count += 1
            evidence = str(item.get("verification_evidence", "")).strip()
            if not evidence:
                violations.append(
                    {
                        "code": "LEDGER_UNVERIFIED_PASS",
                        "feature_id": fid,
                        "message": f"Feature '{fid}' marked passes=True without verification_evidence.",
                    }
                )

    if auto_push_before_review:
        violations.append(
            {
                "code": "LEDGER_UNREVIEWED_AUTO_PUSH",
                "feature_id": None,
                "message": "auto_push_before_review violates ONE_WAY_DOOR human review gate.",
            }
        )

    plan_clean = plan_text.strip()
    if not plan_clean:
        violations.append(
            {
                "code": "LEDGER_MISSING_PLAN",
                "feature_id": None,
                "message": "Staged workflow requires a written Plan phase before Code execution.",
            }
        )
    elif "## " not in plan_clean and "1." not in plan_clean:
        violations.append(
            {
                "code": "LEDGER_UNSTRUCTURED_PLAN",
                "feature_id": None,
                "message": "Plan text must contain structured sections ('## ') or numbered steps ('1.').",
            }
        )

    hook_set = {str(h).strip() for h in registered_hooks if str(h).strip()}
    for item in features:
        req_hook = str(item.get("required_hook", "")).strip()
        if req_hook and req_hook not in hook_set:
            violations.append(
                {
                    "code": "LEDGER_UNREGISTERED_HOOK",
                    "feature_id": str(item.get("id", "")).strip() or None,
                    "message": f"Required verification hook '{req_hook}' is not registered.",
                }
            )

    if referenced_docs is not None:
        for doc in referenced_docs:
            doc_str = str(doc).strip()
            if not doc_str or _STALE_DOC_REF_RE.search(doc_str):
                violations.append(
                    {
                        "code": "LEDGER_STALE_DOC_REF",
                        "feature_id": None,
                        "message": f"Stale or placeholder documentation reference detected: {doc_str!r}.",
                    }
                )

    return {
        "valid": len(violations) == 0,
        "total_features": total_count,
        "passing_features": passing_count,
        "completion_ratio": round(passing_count / total_count, 4) if total_count > 0 else 0.0,
        "violations": violations,
    }
