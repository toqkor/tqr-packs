"""Minimal zero-mutation fixture demonstrating SPC, FMEA, and SCI-R001 checks."""

from __future__ import annotations

import json
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from tqr_battery_quality_science.plugin import (  # noqa: E402
    BatteryQualitySciencePlugin,
    check_popperian_falsifiability,
    compute_spc_capability,
    evaluate_fmea_action_priority,
)


def main() -> int:
    """Exercise SPC Cp/Cpk, FMEA Action Priority, and SCI-R001 with zero disk mutations."""
    spc = compute_spc_capability([9.96, 10.0, 10.02, 9.98, 10.01, 10.03], lsl=9.5, usl=10.5)
    assert spc["capable"] is True
    assert spc["cpk"] is not None and spc["cpk"] >= 1.67

    fmea = evaluate_fmea_action_priority(severity=4, occurrence=3, detection=2)
    assert fmea["action_priority"] == "LOW"
    assert fmea["rpn"] == 24

    sci = check_popperian_falsifiability(
        {
            "hypothesis": "Pre-compiled regex caching cuts scan latency by at least 20 percent.",
            "metric": "median scan duration in milliseconds",
            "falsification_criterion": "Median latency decreases by less than 20 percent over 30 trials.",
            "test_procedure": "Compare cold and cached runs on identical fixtures.",
        }
    )
    assert sci["falsifiable"] is True

    plugin = BatteryQualitySciencePlugin()
    summary = {
        "battery": plugin.name,
        "spc_cpk": spc["cpk"],
        "spc_tier": spc["tier"],
        "fmea_priority": fmea["action_priority"],
        "sci_r001_falsifiable": sci["falsifiable"],
    }
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
