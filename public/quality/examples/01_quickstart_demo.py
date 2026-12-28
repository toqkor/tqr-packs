"""Zero-mutation quickstart demo for the public quality domain pack."""

from __future__ import annotations

import json
import sys
from pathlib import Path

_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from tqr_domain_quality import (  # noqa: E402
    QualityPackPlugin,
    check_standard_edition,
    compute_coq_paf,
    compute_flow_metrics,
    compute_fmea_ap,
    compute_msa,
    compute_spc,
)


def main() -> int:
    """Run deterministic quality checks in memory with zero host writes."""
    plugin = QualityPackPlugin()
    summary = {
        "pack": plugin.name,
        "version": plugin.version,
        "spc": compute_spc(usl=10.5, lsl=9.5, mean=10.02, std=0.1),
        "fmea": compute_fmea_ap(severity=8, occurrence=6, detection=5),
        "msa": compute_msa(
            sigma_repeatability=0.04,
            sigma_reproducibility=0.03,
            sigma_part=0.85,
            tolerance=6.0,
        ),
        "coq": compute_coq_paf(
            prevention=25.0,
            appraisal=30.0,
            internal_failure=20.0,
            external_failure=10.0,
            revenue=1000.0,
        ),
        "flow": compute_flow_metrics(arrival_rate=4.0, service_rate=5.0, wip=12.0),
        "iso_active": check_standard_edition("Audit scope follows ISO 9001:2015+Amd 1:2024."),
        "iso_repealed": check_standard_edition("Legacy draft cites ISO 9001:2008 and OHSAS 18001."),
    }
    checks = (
        summary["spc"]["capable"] is True,
        summary["fmea"]["action_priority"] == "H",
        summary["msa"]["status"] == "ACCEPTABLE",
        summary["coq"]["health_status"] == "OPTIMAL",
        summary["flow"]["within_utilization_guard"] is True,
        summary["iso_active"]["passed"] is True,
        summary["iso_repealed"]["passed"] is False,
    )
    if not all(checks):
        raise RuntimeError("Quality quickstart verification check failed.")

    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
