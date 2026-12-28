"""Public harness-pack/v1.1 domain pack for sealed evals and AI risk governance."""

from __future__ import annotations

from tqr_domain_evals_governance.eval_pipeline import (
    RUBRIC_JUDGE_TEMPLATES,
    EvalRunnerFn,
    EvalSampleResult,
    compare_case_level_regressions,
    compute_cohens_kappa,
    compute_pass_at_k,
    compute_pass_power_k,
    convert_failed_trace_to_eval_case,
    evaluate_rolling_trace_alert,
    run_eval_suite,
)
from tqr_domain_evals_governance.plugin import (
    EVALS_GOVERNANCE_PALACE_TUNNELS,
    PACK_NAME,
    PACK_PROTOCOL,
    PACK_VERSION,
    EvalsGovernancePackPlugin,
    check_canary_drift,
    compute_merkle_root,
    evaluate_goodhart_and_risk_tier,
    search_evals_vault,
    verify_sealed_holdout,
)

__all__ = [
    "EVALS_GOVERNANCE_PALACE_TUNNELS",
    "PACK_NAME",
    "PACK_PROTOCOL",
    "PACK_VERSION",
    "RUBRIC_JUDGE_TEMPLATES",
    "EvalRunnerFn",
    "EvalSampleResult",
    "EvalsGovernancePackPlugin",
    "check_canary_drift",
    "compare_case_level_regressions",
    "compute_cohens_kappa",
    "compute_merkle_root",
    "compute_pass_at_k",
    "compute_pass_power_k",
    "convert_failed_trace_to_eval_case",
    "evaluate_goodhart_and_risk_tier",
    "evaluate_rolling_trace_alert",
    "run_eval_suite",
    "search_evals_vault",
    "verify_sealed_holdout",
]
