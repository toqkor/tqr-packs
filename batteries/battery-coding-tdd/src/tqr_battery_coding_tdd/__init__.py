"""Public API for the battery-coding-tdd harness-pack/v1 starter battery."""

from tqr_battery_coding_tdd.plugin import (
    DEFAULT_MAX_CYCLOMATIC,
    DEFAULT_MAX_FUNCTION_LINES,
    BatteryCodingTddPlugin,
    analyze_python_ast_metrics,
    audit_minimal_diff_and_ui_slop,
    check_rust_defensive_rules,
    validate_tdd_ledger,
)

__version__ = "2.6.0"

__all__ = [
    "DEFAULT_MAX_CYCLOMATIC",
    "DEFAULT_MAX_FUNCTION_LINES",
    "BatteryCodingTddPlugin",
    "__version__",
    "analyze_python_ast_metrics",
    "audit_minimal_diff_and_ui_slop",
    "check_rust_defensive_rules",
    "validate_tdd_ledger",
]
