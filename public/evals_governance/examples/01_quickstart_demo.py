"""Quickstart demo for tqr-domain-evals-governance with zero host mutations."""

from __future__ import annotations

import json
import sys
from pathlib import Path

_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from tqr_domain_evals_governance.plugin import (  # noqa: E402
    EvalsGovernancePackPlugin,
    check_canary_drift,
    evaluate_goodhart_and_risk_tier,
    verify_sealed_holdout,
)


def main() -> int:
    cases = [
        {"id": "case-01", "input": "parse manifest", "expected": "valid"},
        {"id": "case-02", "input": "reject self-verify", "expected": "error"},
    ]
    sealed = verify_sealed_holdout("holdout-v2", cases)
    rechecked = verify_sealed_holdout(
        "holdout-v2",
        cases,
        expected_sha256=sealed["computed_sha256"],
    )
    if not rechecked["integrity_verified"]:
        raise RuntimeError("Sealed holdout re-verification failed unexpectedly.")

    canary = check_canary_drift(
        "pass_rate",
        baseline_mean=0.96,
        baseline_std=0.01,
        observed=0.955,
        z_threshold=2.5,
    )
    if not canary["passed"]:
        raise RuntimeError(f"Expected nominal canary reading: {canary}")

    rubric = evaluate_goodhart_and_risk_tier(
        author_id="builder-alpha",
        verifier_id="verifier-beta",
        proxy_score=0.94,
        holdout_score=0.91,
        autonomy_level="semi_autonomous",
    )
    if not rubric["passed"]:
        raise RuntimeError(f"Expected clean governance rubric pass: {rubric}")

    plugin = EvalsGovernancePackPlugin()
    summary = {
        "pack": plugin.name,
        "holdout_sha256": rechecked["computed_sha256"],
        "canary_severity": canary["severity"],
        "risk_tier": rubric["risk_tier"],
        "palace_tunnels": plugin.register_palace_wings()[0]["tunnels"],
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
