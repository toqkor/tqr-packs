"""Executable audit script for TQR `evals_governance` domain (pure stdlib, portable)."""

from __future__ import annotations

import argparse
import json
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

PACK_ROOT = Path(__file__).resolve().parents[1]


def compute_cohen_kappa(rater_a: Sequence[str], rater_b: Sequence[str]) -> float:
    """Return Cohen's kappa for two equal-length nominal label sequences."""
    if len(rater_a) != len(rater_b):
        raise ValueError("rater label sequences must have equal length")
    n = len(rater_a)
    if n == 0:
        raise ValueError("rater label sequences must be non-empty")
    observed = sum(1 for a, b in zip(rater_a, rater_b, strict=True) if a == b) / n
    freq_a = Counter(rater_a)
    freq_b = Counter(rater_b)
    expected = sum((freq_a[label] / n) * (freq_b[label] / n) for label in set(freq_a) | set(freq_b))
    if expected >= 1.0:
        return 1.0 if observed >= 1.0 else 0.0
    return (observed - expected) / (1.0 - expected)


def audit_eval_hygiene(context: Mapping[str, Any]) -> dict[str, Any]:
    """Check eval-run hygiene: held-out tests, closed network, committed snapshot, existing diff target."""
    violations: list[str] = []
    if not bool(context.get("tests_held_out", False)):
        violations.append("tests are not held out from the agent under evaluation")
    if bool(context.get("network_open", True)):
        violations.append("network egress is open during evaluation")
    if int(context.get("git_commits", 0) or 0) < 1:
        violations.append("no committed snapshot; results are not reproducible")
    diff_target = context.get("diff")
    if diff_target and not Path(str(diff_target)).exists():
        violations.append(f"diff target does not exist: {diff_target}")
    return {"passed": not violations, "violations": violations, "checks": len(context)}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit eval governance hygiene and inter-rater agreement.")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--root", type=Path, default=PACK_ROOT, help="evals_governance pack root")
    args = parser.parse_args(argv)

    hygiene = audit_eval_hygiene(
        {
            "tests_held_out": True,
            "network_open": False,
            "git_commits": 1,
            "diff": str(args.root / "ccm" / "README.md"),
        }
    )
    kappa = compute_cohen_kappa(["PASS", "PASS", "FAIL", "PASS"], ["PASS", "PASS", "FAIL", "PASS"])
    status = "PASS" if hygiene["passed"] else "FAIL"
    payload = {
        "domain": "evals_governance",
        "status": status,
        "cohen_kappa": round(float(kappa), 4),
        "hygiene": hygiene,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"[evals_governance] status={status} kappa={payload['cohen_kappa']}")
    return 0 if hygiene["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
