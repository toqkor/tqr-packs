"""Zero-mutation quickstart demo for the public science domain pack."""

from __future__ import annotations

import json
import sys
from pathlib import Path

_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from tqr_domain_science import (  # noqa: E402
    SciencePackPlugin,
    check_falsifiability,
    check_scientific_edition,
    compute_evalue,
    evaluate_tost_and_abstention,
)


def main() -> int:
    """Run deterministic epistemic and causal checks in memory with zero host writes."""
    plugin = SciencePackPlugin()
    summary = {
        "pack": plugin.name,
        "version": plugin.version,
        "falsifiability_ok": check_falsifiability(
            hypothesis="Protocol A lowers 30-day readmission relative to Protocol B.",
            falsifier="Refuted if absolute difference fails p < 0.05 or stays below 3%.",
            observable="30-day readmission proportion",
            threshold="p < 0.05",
        ),
        "evalue": compute_evalue(rr=2.5, ci_low=1.6),
        "edition_active": check_scientific_edition(
            "Protocol follows PRISMA 2020, CONSORT 2025, ICD-11, and DSM-5-TR."
        ),
        "edition_superseded": check_scientific_edition(
            "Legacy review cites ICD-10, DSM-IV, and PRISMA 2009."
        ),
        "tost_equivalent": evaluate_tost_and_abstention(
            diff=0.01,
            se=0.04,
            lower_bound=-0.15,
            upper_bound=0.15,
            alpha=0.05,
            primary_sources=3,
        ),
    }
    checks = (
        summary["falsifiability_ok"]["epistemic_status"] == "VERIFIED",
        summary["evalue"]["e_value"] > 4.4,
        summary["edition_active"]["passed"] is True,
        summary["edition_superseded"]["passed"] is False,
        summary["tost_equivalent"]["equivalent"] is True,
        summary["tost_equivalent"]["verdict"] == "VERIFIED",
    )
    if not all(checks):
        raise RuntimeError("Science quickstart verification check failed.")

    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
