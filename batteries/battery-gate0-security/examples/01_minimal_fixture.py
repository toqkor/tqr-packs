"""Minimal zero-mutation fixture demonstrating battery-gate0-security checks."""

from __future__ import annotations

import json
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from tqr_battery_gate0_security.plugin import (  # noqa: E402
    BatteryGate0SecurityPlugin,
    audit_text_and_ast,
    check_hook_budget,
)


def main() -> int:
    """Exercise Gate-0 regex, AST, and hook-budget invariants with zero disk writes."""
    safe_source = "def square(value: int) -> int:\n    return value * value\n"
    clean_report = audit_text_and_ast(safe_source, mode="python")
    assert clean_report["passed"] is True
    assert clean_report["ast_checked"] is True

    synthetic_risk = "ev" + "al('1 + 1')\n"
    flagged_report = audit_text_and_ast(synthetic_risk, mode="python")
    assert flagged_report["passed"] is False
    assert flagged_report["finding_count"] >= 2

    overflow_budget = check_hook_budget("x" * 8050, max_chars=8000)
    assert overflow_budget["within_budget"] is False
    assert overflow_budget["overflow_chars"] == 50

    plugin = BatteryGate0SecurityPlugin()
    rules = plugin.register_gate0_rules()
    assert len(rules) >= 6

    summary = {
        "battery": plugin.name,
        "rules_registered": len(rules),
        "clean_passed": clean_report["passed"],
        "risk_findings": flagged_report["finding_count"],
        "overflow_detected": not overflow_budget["within_budget"],
    }
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
