"""Tests for software_factory v2.3.0 Forge CRM, AST delta, and formal interleaving checks."""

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

from tqr_domain_software_factory import (  # noqa: E402
    ConcurrencyRaceRiskDetector,
    DesignBureau,
    ForgeDatabase,
    SoftwareFactoryPackPlugin,
    build_openlineage_event,
    build_sros_envelope,
    build_utre_envelope,
    classify_file_intent,
    extract_diff_ast_deltas,
    run_demo_race_check,
)


class TestSoftwareFactoryV230(unittest.TestCase):
    def test_forge_crm_kanban_littles_law_and_envelopes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            db = ForgeDatabase(Path(tmp) / "forge.sqlite3")
            card = db.create_kanban_card("Implement MEOW", column="backlog", repo_slug="software_factory")
            self.assertEqual(card.column, "backlog")
            moved = db.move_kanban_card(card.id, "done")
            self.assertEqual(moved.column, "done")

            metrics = db.compute_littles_law_metrics(window_days=5.0)
            self.assertEqual(metrics["done_count"], 1)
            self.assertGreater(metrics["throughput_per_day"], 0.0)

            iss = db.create_issue("software_factory", "Add AST delta", kind="feature", priority="P1")
            self.assertEqual(iss.number, 1)
            pr = db.create_pull_request("software_factory", "PR #1", author="agent:dev")
            rev = db.submit_pr_review(pr.id, "agent:qa", "APPROVE", "Looks good")
            self.assertEqual(rev["pr_status"], "approved")

            ms = db.create_milestone("software_factory", "v2.3.0")
            rel = db.create_release("software_factory", "v2.3.0-rc1", "RC1", milestone_id=ms.id)
            self.assertTrue(bool(rel.witness_digest))

        utre = build_utre_envelope("run-1", "spec-1", "passed")
        self.assertEqual(utre["envelope"], "UTRE")
        sros = build_sros_envelope("qa", [{"file": "a.py", "line": 1, "severity": "low"}], run_id="run-1", spec_id="spec-1")
        self.assertEqual(sros["envelope"], "SROS")
        ol = build_openlineage_event("COMPLETE", "run-1", "build", spec_id="spec-1")
        self.assertEqual(ol["eventType"], "COMPLETE")

    def test_ast_and_formal_interleaving(self) -> None:
        self.assertEqual(classify_file_intent("tests/test_app.py"), "tests_witnesses")
        deltas = extract_diff_ast_deltas(
            "src/mod.py",
            "def greet(name):\n    return name\n",
            "def greet(name, title):\n    return title + name\n",
            "",
        )
        self.assertTrue(deltas["has_breaking_change"])
        self.assertIn("greet", deltas["modified_symbols"])

        bureau = DesignBureau()
        self.assertEqual(len(bureau.list_lines()), 6)
        plan = bureau.plan_waves(
            [
                {"id": "a", "write_set": ["src/x.py"]},
                {"id": "b", "write_set": ["src/x.py"]},
            ]
        )
        self.assertEqual(plan["bernstein_splits"], 1)

        risk = ConcurrencyRaceRiskDetector().assess(
            shared_mutable_state=True,
            concurrent_actors=2,
            interleaving_gap_between_check_and_write=True,
            high_price_invariant=True,
        )
        self.assertTrue(risk.requires_formal_model)

        demo = run_demo_race_check()
        self.assertFalse(demo["racy"]["passed"])
        self.assertTrue(demo["fixed"]["passed"])

    def test_mcp_and_cli_registration(self) -> None:
        plugin = SoftwareFactoryPackPlugin()
        tools = {t["name"]: t for t in plugin.register_mcp_tools()}
        self.assertIn("sf_forge_kanban", tools)
        for name, tool in tools.items():
            self.assertLessEqual(len(name), 32)
            self.assertLessEqual(len(tool["description"]), 90)

        parser = argparse.ArgumentParser()
        sub = parser.add_subparsers(dest="cmd")
        cmds = plugin.register_cli_commands(sub)
        self.assertIn("forge", cmds)
        self.assertIn("factory", cmds)

    def test_v250_event_storming_board_and_facilitator(self) -> None:
        from tqr_domain_software_factory import (
            EVENT_STORMING_PHASES,
            evaluate_facilitator_autonomy_trigger,
            validate_event_storming_board,
        )

        self.assertEqual(len(EVENT_STORMING_PHASES), 7)
        valid_board = validate_event_storming_board(
            {
                "phase": "bounded_contexts",
                "events": [
                    {"id": "E1", "label": "OrderPlaced", "order": 1, "pivotal": True},
                    {"id": "E2", "label": "PaymentSettled", "order": 2, "pivotal": False},
                ],
                "commands": [
                    {"id": "C1", "actor": "Customer", "emits_event": "E1"},
                    {"id": "C2", "actor": "PaymentWorker", "emits_event": "E2"},
                ],
                "policies": [{"id": "P1", "when_event": "E1", "then_command": "C2"}],
                "bounded_contexts": [
                    {"name": "Ordering", "aggregates": ["Order"]},
                    {"name": "Billing", "aggregates": ["Payment"]},
                ],
            }
        )
        self.assertTrue(valid_board["valid"])

        bad_board = validate_event_storming_board(
            {
                "phase": "bounded_contexts",
                "events": [{"id": "E1", "label": "OrderPlaced", "order": 2}],
                "bounded_contexts": [
                    {"name": "Ordering", "aggregates": ["Order"]},
                    {"name": "Shipping", "aggregates": ["Order"]},
                ],
            }
        )
        self.assertFalse(bad_board["valid"])
        self.assertTrue(any("ES_DUPLICATE_AGGREGATE_OWNER" in v for v in bad_board["violations"]))

        silent = evaluate_facilitator_autonomy_trigger(
            {"idle_seconds": 90, "seconds_since_last_ai_turn": 10, "min_cooldown_seconds": 60}
        )
        self.assertEqual(silent["action"], "silent_observer")
        esc = evaluate_facilitator_autonomy_trigger({"unresolved_critical_hotspots": 1})
        self.assertEqual(esc["action"], "hotspot_escalation")


if __name__ == "__main__":
    unittest.main()
