"""Tests for battery-factory-flows v2.3.0 MEOW engine and loop/autonomy guards."""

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

from tqr_battery_factory_flows import (  # noqa: E402
    BinaryRubricCheck,
    ChangeRiskClass,
    FactoryFlowsBatteryPlugin,
    HoldoutOracleGuard,
    IlluminationLevel,
    LoopDoctor,
    MatterState,
    RubricTier,
    SlopEntropyGuard,
    TestGamingViolation,
    TestLockManifest,
    TieredRubricFunnel,
    advance_molecule,
    burn_wisp,
    evaluate_earned_autonomy,
    freeze_protomolecule,
    gc_wisps,
    get_molecule,
    list_molecules,
    pour_molecule,
)


class TestFactoryFlowsV230(unittest.TestCase):
    def test_meow_lifecycle_and_gc(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "meow.sqlite3"
            proto = freeze_protomolecule("core_harness_governance", {"target": "demo"}, db_path=db)
            self.assertEqual(proto.matter_state, MatterState.PROTOMOLECULE.value)

            mol = pour_molecule(proto.proto_id, db_path=db)
            self.assertEqual(mol.matter_state, MatterState.MOLECULE.value)
            done = advance_molecule(mol.instance_id, db_path=db)
            self.assertEqual(done.status, "completed")
            self.assertTrue(len(done.checkpoints) >= 2)
            self.assertTrue(bool(done.receipt_sha256))

            fetched = get_molecule(mol.instance_id, db_path=db)
            self.assertIsNotNone(fetched)
            self.assertEqual(len(list_molecules(db_path=db)), 1)

            wisp = burn_wisp("core_harness_governance", rig_id="rig-a", db_path=db)
            self.assertEqual(wisp.matter_state, MatterState.WISP.value)
            self.assertEqual(wisp.status, "completed")

            gc = gc_wisps(db_path=db)
            self.assertEqual(gc["purged_wisps"], 1)
            self.assertEqual(gc["remaining_molecules"], 1)

    def test_loop_and_autonomy_guards(self) -> None:
        dec_dark = evaluate_earned_autonomy(
            ChangeRiskClass.BOUNDED_FEATURE,
            clean_runs=20,
            recent_incidents=0,
            loc_changed=80,
            holdout_passed=True,
        )
        self.assertEqual(dec_dark.level, IlluminationLevel.DARK)
        self.assertTrue(dec_dark.auto_merge_allowed)

        dec_door = evaluate_earned_autonomy(
            ChangeRiskClass.BOUNDED_FEATURE,
            clean_runs=20,
            loc_changed=80,
            is_one_way_door=True,
        )
        self.assertEqual(dec_door.level, IlluminationLevel.DIM)
        self.assertTrue(dec_door.requires_human_approval)

        funnel = TieredRubricFunnel(
            [
                BinaryRubricCheck("t1", RubricTier.TIER1_MECHANICAL, "t1", lambda: False),
                BinaryRubricCheck("t2", RubricTier.TIER2_INDEPENDENT_CRITIC, "t2", lambda: True),
            ]
        )
        res = funnel.evaluate()
        self.assertFalse(res["passed"])
        self.assertEqual(res["short_circuited_at_tier"], "tier1_mechanical")
        self.assertEqual(res["tier_calls"]["tier2_independent_critic"], 0)

        slop = SlopEntropyGuard().evaluate(
            loc_added=40, loc_deleted=10, ears_criteria_count=2, assertion_count=3, duplicate_blocks=0, repair_iteration=0
        )
        self.assertEqual(slop.status, "PASS")

        with tempfile.TemporaryDirectory() as tmp:
            tfile = Path(tmp) / "test_locked.py"
            tfile.write_text("assert 1 == 1\n", encoding="utf-8")
            manifest = TestLockManifest.from_paths(Path(tmp), ["test_locked.py"])
            tfile.write_text("assert True\n", encoding="utf-8")
            guard = HoldoutOracleGuard()
            with self.assertRaises(TestGamingViolation):
                guard.check_manifest(Path(tmp), manifest)

            doc_rep = LoopDoctor().audit(Path(tmp))
            self.assertFalse(doc_rep.healthy)

    def test_mcp_and_cli_registration(self) -> None:
        plugin = FactoryFlowsBatteryPlugin()
        tools = {t["name"]: t for t in plugin.register_mcp_tools()}
        self.assertIn("factory_meow", tools)
        self.assertLessEqual(len("factory_meow"), 32)
        self.assertLessEqual(len(tools["factory_meow"]["description"]), 90)

        with tempfile.TemporaryDirectory() as tmp:
            db = str(Path(tmp) / "mcp_meow.sqlite3")
            out = tools["factory_meow"]["handler"]({"action": "burn_wisp", "db_path": db})
            self.assertEqual(out["status"], "ok")
            self.assertEqual(out["molecule"]["status"], "completed")

        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="cmd")
        cmds = plugin.register_cli_commands(sub)
        self.assertIn("meow", cmds)
        self.assertIn("loop-doctor", cmds)


if __name__ == "__main__":
    unittest.main()
