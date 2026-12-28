"""Tests for battery-enterprise-hub v2.3.0 org/FSM and governance store."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from tqr_battery_enterprise_hub import (  # noqa: E402
    MAX_SPAN_OF_CONTROL,
    EnterpriseHubBatteryPlugin,
    GovernanceStore,
    compose_enterprise_topology,
    evaluate_approval_request,
    get_org_chart,
    verify_7_org_fsm_laws,
    verify_org_fsm_resilience,
)


class TestEnterpriseHubV230(unittest.TestCase):
    def test_org_chart_elastic_pod_and_fsm(self) -> None:
        chart = get_org_chart()
        self.assertEqual(chart["span_limit"], MAX_SPAN_OF_CONTROL)
        self.assertLessEqual(chart["max_span_of_control"], MAX_SPAN_OF_CONTROL)

        pod = compose_enterprise_topology("Scale to 156", headcount=156)
        self.assertEqual(len(pod.members), 156)
        max_span = max((len(v) for v in pod.span_map.values()), default=0)
        self.assertLessEqual(max_span, MAX_SPAN_OF_CONTROL)

        laws, errs = verify_7_org_fsm_laws()
        self.assertEqual(len(laws), 7)
        self.assertTrue(all(laws.values()), errs)

        res = verify_org_fsm_resilience(trials=100, seed=7)
        self.assertTrue(res["passed"])
        self.assertEqual(res["states_count"], 11)

        one_way = evaluate_approval_request(door_type="ONE_WAY_DOOR", scope="release_gate")
        self.assertFalse(one_way.approved)
        self.assertTrue(one_way.escalation_required)

    def test_governance_store_crud_and_decimal_ledger(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            store = GovernanceStore(Path(tmp) / "gov.sqlite3")
            store.upsert_board("b1", "Architecture Board")
            self.assertEqual(len(store.list_boards()), 1)

            store.upsert_council("c1", "Security Council")
            self.assertEqual(len(store.list_councils()), 1)

            item = store.create_inbox_item("Ship v2.3", door_type="ONE_WAY_DOOR", author="agent:builder")
            with self.assertRaises(ValueError):
                store.resolve_inbox_item(item["id"], verifier="agent:builder", decision="approved", human_approved=True)
            with self.assertRaises(ValueError):
                store.resolve_inbox_item(item["id"], verifier="agent:qa", decision="approved", human_approved=False)

            resolved = store.resolve_inbox_item(item["id"], verifier="agent:qa", decision="approved", human_approved=True)
            self.assertEqual(resolved["decision"], "approved")

            store.upsert_process("p1", "Release Gate")
            self.assertEqual(len(store.list_processes()), 1)
            store.upsert_okr("o1", "Zero leakage", progress_pct=95)
            self.assertEqual(len(store.list_okrs()), 1)

            store.record_ledger_entry("ops", "credit", "100.10")
            store.record_ledger_entry("ops", "debit", "25.05")
            store.record_ledger_entry("ops", "merit", "10.00")
            summary = store.get_treasury_summary(account="ops")
            self.assertEqual(summary["net_balance_decimal"], "75.05")
            self.assertEqual(summary["merit_decimal"], "10.00")

    def test_mcp_tool(self) -> None:
        plugin = EnterpriseHubBatteryPlugin()
        tools = {t["name"]: t for t in plugin.register_mcp_tools()}
        self.assertIn("ent_governance", tools)
        self.assertLessEqual(len("ent_governance"), 32)
        self.assertLessEqual(len(tools["ent_governance"]["description"]), 90)
        out = tools["ent_governance"]["handler"]({"action": "fsm_verify", "trials": 10})
        self.assertTrue(out["resilience"]["passed"])


if __name__ == "__main__":
    unittest.main()
