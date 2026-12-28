"""Tests for battery-os-dashboard v2.3.0 operations_panel and XSS-safe controls."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from tqr_battery_os_dashboard import (  # noqa: E402
    ProcessRegistry,
    build_flows_summary,
    build_interactive_controls,
    build_kanban_summary,
    sanitize_control_text,
)


class TestOsDashboardV230(unittest.TestCase):
    def test_process_registry_kanban_flows_and_xss_safety(self) -> None:
        reg = ProcessRegistry()
        initial = reg.list_processes()
        self.assertGreaterEqual(len(initial), 3)

        created = reg.register_process(
            "proc-xss-test",
            "<script>alert(1)</script>",
            stage="implement",
            status="running",
            owner='op" onclick="evil()',
        )
        self.assertNotIn("<script>", created["name"])
        self.assertIn("&lt;script&gt;", created["name"])
        self.assertNotIn('"', created["owner"])

        updated = reg.update_process_state("proc-xss-test", stage="holdout-qa", status="completed")
        self.assertEqual(updated["stage"], "holdout-qa")
        self.assertEqual(updated["status"], "completed")

        kb = build_kanban_summary(reg)
        self.assertEqual(kb["column_count"], 7)
        self.assertEqual(len(kb["kanban_lanes"]), 7)
        self.assertTrue(len(kb["actions"]) >= 1)

        flows = build_flows_summary(reg)
        self.assertEqual(len(flows["flows"]), 3)

        escaped = sanitize_control_text("<img src=x onerror=alert(1)>")
        self.assertNotIn("<", escaped)
        self.assertTrue(all(c["xss_escaped"] for c in build_interactive_controls()))


if __name__ == "__main__":
    unittest.main()
