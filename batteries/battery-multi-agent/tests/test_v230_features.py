"""Tests for battery-multi-agent v2.4.0 coord_db and Fleet orchestrator."""

from __future__ import annotations

import argparse
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from tqr_battery_multi_agent import (  # noqa: E402
    AgentTeamCoordinator,
    BatteryMultiAgentPlugin,
    ControlUnitKind,
    FleetOrchestrator,
    WorkUnitScope,
    audit_agents_directory,
    evaluate_task_completed,
    evaluate_teammate_idle,
    format_work_unit_id,
    parse_agent_markdown,
    verify_fleet_fsm_statefuzz,
)
from tqr_battery_multi_agent.plugin import _handle_mcp_team_fleet  # noqa: E402


class TestMultiAgentV240(unittest.TestCase):
    def test_coord_db_and_fleet_lifecycle(self) -> None:
        self.assertEqual(format_work_unit_id(WorkUnitScope.FLEET, "ws1", "sprint-1"), "hq-sprint-1")
        self.assertEqual(format_work_unit_id(WorkUnitScope.WORKSPACE, "ws1", "task-1"), "ws1-task-1")

        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "coord.db"
            coord = AgentTeamCoordinator(db_path=db)
            fl = FleetOrchestrator(coordinator=coord)

            coord.create_team("t1", "Alpha Team")
            coord.register_teammate("t1", "worker-1", role_id="ephemeral_worker")
            coord.add_task("t1", "task-a", "Build A", owned_paths=["src/a.py"])
            coord.add_task("t1", "task-b", "Build B", depends_on=["task-a"], owned_paths=["src/b.py"])

            idle_resp = evaluate_teammate_idle(coord, "t1", "worker-1")
            self.assertEqual(idle_resp["decision"], "continue")

            convoy = fl.create_convoy("t1", "conv-1", "Release Convoy", task_ids=["task-a", "task-b"])
            self.assertEqual(convoy.work_unit_id, "hq-conv-1")

            lease = fl.assign_work("t1", "worker-1", "task-a", convoy_id="conv-1", lease_seconds=1.0)
            self.assertEqual(lease.work_unit_id, "default-task-a")

            cp1 = fl.record_idempotency_checkpoint("t1", "task-a", "worker-1", "step-1", state={"ok": True})
            self.assertFalse(cp1.already_completed)
            cp2 = fl.record_idempotency_checkpoint("t1", "task-a", "worker-1", "step-1")
            self.assertTrue(cp2.already_completed)

            gate = evaluate_task_completed(coord, "t1", "task-a", "worker-1", witness="ok")
            self.assertTrue(gate["allowed"])

            completed = coord.complete_task("t1", "task-a", "worker-1", witness="ok")
            self.assertEqual(completed.status, "completed")

            cap = fl.handoff("t1", "worker-1", "worker-2", task_id="task-a", summary="done")
            self.assertEqual(cap.status, "pending")

            pool = fl.configure_pool("t1", "workers", min_active=1, max_active=4)
            self.assertEqual(pool.max_active, 4)
            cu = fl.enqueue_control_unit("t1", ControlUnitKind.WORK, target_id="task-b")
            self.assertEqual(cu.kind, "work")
            units = fl.list_control_units("t1")
            self.assertEqual(len(units), 1)
            dec = fl.reconcile_pool("t1", "workers", current_active=0, pending_units=2)
            self.assertEqual(dec.action, "scale_up")
            self.assertEqual(dec.desired_active, 2)

            mr1 = fl.enqueue_merge_request("t1", "task-a", owned_paths=["src/a.py"])
            self.assertIsNotNone(mr1.mr_id)
            mr2 = fl.enqueue_merge_request("t1", "task-b", owned_paths=["src/a.py"])
            batch = fl.process_merge_queue("t1")
            self.assertEqual(len(batch.merged_mrs), 1)
            self.assertEqual(len(batch.rejected_mrs), 1)
            self.assertEqual(batch.rejected_mrs[0]["mr_id"], mr2.mr_id)

            ledger_ok = fl.verify_capability_ledger("t1")
            self.assertTrue(ledger_ok["valid"])

            fsm = verify_fleet_fsm_statefuzz(force_fallback=True)
            self.assertTrue(fsm["valid"])
            self.assertEqual(fsm["unreachable_states"], [])

    def test_agent_markdown_audit(self) -> None:
        agents_dir = REPO_ROOT / "agents"
        if agents_dir.is_dir():
            first_md = sorted(agents_dir.glob("*.md"))[0]
            spec = parse_agent_markdown(first_md)
            self.assertTrue(bool(spec.name))
            audit = audit_agents_directory(agents_dir)
            self.assertEqual(audit["total_agents"], 54)

    def test_mcp_and_cli(self) -> None:
        plugin = BatteryMultiAgentPlugin()
        tools = {t["name"]: t for t in plugin.register_mcp_tools()}
        self.assertIn("team_fleet", tools)
        self.assertLessEqual(len("team_fleet"), 32)
        self.assertLessEqual(len(tools["team_fleet"]["description"]), 90)

        fsm_res = _handle_mcp_team_fleet({"action": "verify_fsm", "force_fallback": True})
        self.assertTrue(fsm_res["valid"])

        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="cmd")
        cmds = plugin.register_cli_commands(sub)
        self.assertIn("team-fleet", cmds)


if __name__ == "__main__":
    unittest.main()
