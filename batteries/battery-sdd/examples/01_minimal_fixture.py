"""Minimal zero-mutation fixture demonstrating battery-sdd EARS and 5-ON/4-OFF checks."""

from __future__ import annotations

import json
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from tqr_battery_sdd.plugin import (  # noqa: E402
    BatterySddPlugin,
    evaluate_sdd_gate,
    render_sdd_template,
    validate_ears_spec,
)


def main() -> int:
    """Run deterministic EARS, gate, and template checks with zero disk writes."""
    criteria = [
        "WHEN a user submits a manifest, THE SYSTEM SHALL validate pack.toml against the schema.",
        "WHILE dry_run mode holds, THE SYSTEM SHALL avoid mutating workspace files.",
        "IF validation fails, THEN THE SYSTEM SHALL return exit code 1.",
    ]
    ears_report = validate_ears_spec(criteria)
    assert ears_report["valid"] is True
    assert ears_report["valid_count"] == 3

    gate_on = evaluate_sdd_gate({"public_api_change": True})
    gate_off = evaluate_sdd_gate({"typo_only": True})
    assert gate_on["sdd_required"] is True
    assert gate_off["sdd_required"] is False

    spec_preview = render_sdd_template("spec", title="Battery SDD Fixture")
    assert "## 2. ISO-29148 EARS Acceptance Criteria" in spec_preview

    plugin = BatterySddPlugin()
    tools = plugin.register_mcp_tools()
    assert tools[0]["name"] == "battery_sdd_validate_ears"

    summary = {
        "battery": plugin.name,
        "ears_valid": ears_report["valid"],
        "criteria_checked": ears_report["total"],
        "gate_on_required": gate_on["sdd_required"],
        "gate_off_required": gate_off["sdd_required"],
        "mcp_tool": tools[0]["name"],
    }
    print(json.dumps(summary, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
