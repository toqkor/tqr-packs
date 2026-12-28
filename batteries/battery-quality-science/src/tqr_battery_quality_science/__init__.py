"""Public API for the battery-quality-science harness-pack/v1 starter battery."""

from tqr_battery_quality_science.plugin import (
    BatteryQualitySciencePlugin,
    check_popperian_falsifiability,
    compute_spc_capability,
    evaluate_fmea_action_priority,
)

__all__ = [
    "BatteryQualitySciencePlugin",
    "check_popperian_falsifiability",
    "compute_spc_capability",
    "evaluate_fmea_action_priority",
]
