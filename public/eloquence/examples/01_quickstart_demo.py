"""Quickstart demo for tqr-domain-eloquence with zero host mutations."""

from __future__ import annotations

import json
import sys
from pathlib import Path

_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from tqr_domain_eloquence.plugin import (  # noqa: E402
    EloquencePackPlugin,
    audit_eloquence,
    score_ste100_clarity,
)


def main() -> int:
    sample_doc = (
        "Architecture decisions require clear evidence because hidden assumptions break production. "
        "Evidence tables record each benchmark score beside the exact command. "
        "Therefore, engineers review clear metrics before approving any release."
    )
    audit = audit_eloquence(sample_doc, mode="descriptive")
    if not audit["passed"] or audit["score"] < 80.0:
        raise RuntimeError(f"Expected clean sample to pass eloquence audit: {audit}")

    procedure = "Run the linter before committing changes. Check every warning output."
    ste = score_ste100_clarity(procedure, mode="procedural")
    if not ste["passed"]:
        raise RuntimeError(f"Expected procedural sample to pass STE-100: {ste}")

    plugin = EloquencePackPlugin()
    summary = {
        "pack": plugin.name,
        "audit_score": audit["score"],
        "diataxis_quadrant": audit["diataxis"]["quadrant"],
        "ste100_score": ste["score"],
        "quipu_knot": audit["quipu_receipt"]["knot_id"],
        "workflows": [wf["id"] for wf in plugin.register_workflows()],
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
