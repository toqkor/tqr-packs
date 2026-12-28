"""Minimal zero-mutation fixture demonstrating battery-coding-tdd verification."""

from __future__ import annotations

import json
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from tqr_battery_coding_tdd.plugin import (  # noqa: E402
    BatteryCodingTddPlugin,
    analyze_python_ast_metrics,
    check_rust_defensive_rules,
    validate_tdd_ledger,
)


def main() -> int:
    """Exercise TDD ledger, Python AST metrics, and safe Rust rules with zero disk writes."""
    ledger = validate_tdd_ledger(
        [
            {"phase": "plan", "note": "Define pure helper contract"},
            {"phase": "red", "tests_passed": False, "exit_code": 1},
            {"phase": "green", "tests_passed": True, "exit_code": 0},
            {"phase": "refactor", "tests_passed": True, "exit_code": 0},
        ]
    )
    assert ledger["valid"] is True
    assert ledger["completed_cycles"] == 1

    py_src = "def clamp(val: int, lo: int, hi: int) -> int:\n    return max(lo, min(hi, val))\n"
    py_report = analyze_python_ast_metrics(py_src)
    assert py_report["passed"] is True

    rs_src = "#![forbid(unsafe_code)]\npub fn add(a: i32, b: i32) -> i32 { a + b }\n"
    rs_report = check_rust_defensive_rules(rs_src)
    assert rs_report["passed"] is True

    plugin = BatteryCodingTddPlugin()
    summary = {
        "battery": plugin.name,
        "ledger_valid": ledger["valid"],
        "completed_cycles": ledger["completed_cycles"],
        "python_ast_passed": py_report["passed"],
        "rust_rules_passed": rs_report["passed"],
    }
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
