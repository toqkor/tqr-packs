# Usage and Examples

This guide demonstrates practical Python, MCP, and FastAPI recipes for running holdout verification, canary checks, and Goodhart audits.

Testing each evaluator independently confirms your alert thresholds before wiring automated release gates into CI pipelines.

## Recipe 1: Seal and Re-Verify a Holdout Suite in Python

```python
from tqr_domain_evals_governance.plugin import verify_sealed_holdout

holdout_cases = [
    {"id": "eval-01", "task": "parse_toml", "expected": "valid"},
    {"id": "eval-02", "task": "block_secret", "expected": "deny"},
]
baseline = verify_sealed_holdout("release-holdout-v2", holdout_cases)
check = verify_sealed_holdout(
    "release-holdout-v2",
    holdout_cases,
    expected_sha256=baseline["computed_sha256"],
)
print(check["integrity_verified"], check["merkle_root"])
```

If any character inside `holdout_cases` changes later, `check["tampered"]` flips immediately to `true`.

## Recipe 2: Monitor Canary Drift and Goodhart Proxy Gaps

```python
from tqr_domain_evals_governance.plugin import (
    check_canary_drift,
    evaluate_goodhart_and_risk_tier,
)

canary = check_canary_drift(
    "citation_accuracy",
    baseline_mean=0.94,
    baseline_std=0.015,
    observed=0.89,
    z_threshold=2.5,
)
rubric = evaluate_goodhart_and_risk_tier(
    author_id="builder-node",
    verifier_id="independent-qa",
    proxy_score=0.95,
    holdout_score=0.91,
    autonomy_level="semi_autonomous",
)
print(canary["severity"], rubric["risk_tier"], rubric["passed"])
```

## Recipe 3: Call HTTP Endpoints Under OS Workbench

Send JSON requests against `<bind_host>:8010/api/v1/packs/evals-governance/verify`:

```json
{
  "suite_id": "nightly-holdout",
  "cases": [{"id": "c1", "expected": "ok"}],
  "author_id": "builder-01",
  "verifier_id": "verifier-02",
  "proxy_score": 0.92,
  "holdout_score": 0.90
}
```

Inspect [examples/01_quickstart_demo.py](../examples/01_quickstart_demo.py) for an executable script with zero host writes.
