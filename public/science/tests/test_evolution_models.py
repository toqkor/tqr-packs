"""Unit tests for evolutionary genetics, biology, ethology, and cybernetics models."""

from __future__ import annotations

import argparse
import contextlib
import importlib.util
import io
import json
import math
import sqlite3
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PACK_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from tqr_domain_science.evolution_models import (  # noqa: E402
    CURATED_EVOLUTION_AXIOMS,
    EVOLUTION_MODELS_CATALOG,
    compute_ashby_variety_balance,
    compute_epistasis_landscape,
    compute_ess_signaling_game,
    compute_fisher_geometric_model,
    compute_may_ecosystem_stability,
    evaluate_ecosystem_evolution_policy,
    query_evolutionary_corpus,
    run_evolution_model,
)
from tqr_domain_science.plugin import SciencePackPlugin  # noqa: E402


class TestEvolutionModels(unittest.TestCase):
    """Deterministic mathematical verification for all quantitative evolution models."""

    def test_fisher_geometric_model(self) -> None:
        zero_step = compute_fisher_geometric_model(0.0, pleiotropy_dims=9, distance_to_optimum=1.0)
        self.assertEqual(zero_step["model"], "fisher_geometric_model")
        self.assertAlmostEqual(zero_step["p_beneficial"], 0.5, places=6)
        self.assertAlmostEqual(zero_step["p_deleterious"], 0.5, places=6)
        self.assertAlmostEqual(zero_step["recommended_safe_step_radius"], 1.0 / 3.0, places=6)
        self.assertTrue(zero_step["within_safe_radius"])

        small = compute_fisher_geometric_model(0.2, pleiotropy_dims=4, distance_to_optimum=1.0)
        expected_x = (0.2 * math.sqrt(4)) / 2.0
        expected_p = 0.5 * math.erfc(expected_x)
        self.assertAlmostEqual(small["scaled_step_x"], expected_x, places=6)
        self.assertAlmostEqual(small["p_beneficial"], expected_p, places=6)
        self.assertAlmostEqual(small["p_deleterious"], 1.0 - expected_p, places=6)
        self.assertTrue(small["within_safe_radius"])

        large = compute_fisher_geometric_model(1.5, pleiotropy_dims=16, distance_to_optimum=1.0)
        self.assertLess(large["p_beneficial"], small["p_beneficial"])
        self.assertFalse(large["within_safe_radius"])
        self.assertEqual(large["risk_tier"], "HIGH_SALTATION_RISK")

        with self.assertRaises(ValueError):
            compute_fisher_geometric_model(-0.1, pleiotropy_dims=4)
        with self.assertRaises(ValueError):
            compute_fisher_geometric_model(0.1, pleiotropy_dims=0)
        with self.assertRaises(ValueError):
            compute_fisher_geometric_model(0.1, pleiotropy_dims=4, distance_to_optimum=0.0)

    def test_epistasis_landscape_types_and_synthetic_lethality(self) -> None:
        additive = compute_epistasis_landscape(1.0, 1.2, 1.3, 1.5)
        self.assertAlmostEqual(additive["additive_epistasis"], 0.0, places=6)
        self.assertAlmostEqual(additive["multiplicative_epistasis"], 1.5 - 1.56, places=6)
        self.assertFalse(additive["sign_epistasis"])
        self.assertFalse(additive["reciprocal_sign_epistasis"])
        self.assertFalse(additive["synthetic_lethality"])
        self.assertEqual(additive["epistasis_type"], "NONE_ADDITIVE")

        synergy = compute_epistasis_landscape(1.0, 1.1, 1.1, 1.5)
        self.assertGreater(synergy["additive_epistasis"], 0.0)
        self.assertEqual(synergy["epistasis_type"], "POSITIVE_SYNERGISTIC")

        sign_ep = compute_epistasis_landscape(1.0, 1.2, 0.9, 0.8)
        self.assertTrue(sign_ep["sign_epistasis"])
        self.assertFalse(sign_ep["reciprocal_sign_epistasis"])
        self.assertEqual(sign_ep["epistasis_type"], "SIGN")

        recip = compute_epistasis_landscape(1.0, 0.7, 0.8, 1.4)
        self.assertTrue(recip["sign_epistasis"])
        self.assertTrue(recip["reciprocal_sign_epistasis"])
        self.assertEqual(recip["epistasis_type"], "RECIPROCAL_SIGN")

        lethal = compute_epistasis_landscape(1.0, 0.9, 0.85, 0.0)
        self.assertTrue(lethal["synthetic_lethality"])
        self.assertEqual(lethal["epistasis_type"], "SYNTHETIC_LETHALITY")

        with self.assertRaises(ValueError):
            compute_epistasis_landscape(0.0, 1.0, 1.0, 1.0)

    def test_ess_signaling_game(self) -> None:
        bourgeois = compute_ess_signaling_game(benefit_v=2.0, conflict_cost_c=5.0)
        self.assertAlmostEqual(bourgeois["hawk_eq_freq"], 0.4, places=6)
        self.assertAlmostEqual(bourgeois["dove_eq_freq"], 0.6, places=6)
        self.assertTrue(bourgeois["bourgeois_ess"])
        self.assertEqual(bourgeois["dominant_ess"], "BOURGEOIS_RITUALIZED_PRIORITY")

        pure_hawk = compute_ess_signaling_game(benefit_v=6.0, conflict_cost_c=4.0)
        self.assertAlmostEqual(pure_hawk["hawk_eq_freq"], 1.0, places=6)
        self.assertAlmostEqual(pure_hawk["dove_eq_freq"], 0.0, places=6)
        self.assertFalse(pure_hawk["bourgeois_ess"])
        self.assertEqual(pure_hawk["dominant_ess"], "PURE_HAWK_ESCALATION")

        with self.assertRaises(ValueError):
            compute_ess_signaling_game(benefit_v=0.0, conflict_cost_c=5.0)
        with self.assertRaises(ValueError):
            compute_ess_signaling_game(benefit_v=2.0, conflict_cost_c=-1.0)

    def test_may_ecosystem_stability(self) -> None:
        stable = compute_may_ecosystem_stability(
            num_species=16,
            connectance=0.25,
            interaction_sd=0.3,
            self_damping=1.0,
        )
        expected_term = 0.3 * math.sqrt(16 * 0.25)
        self.assertAlmostEqual(stable["complexity_term"], expected_term, places=6)
        self.assertAlmostEqual(stable["stability_margin"], 1.0 - expected_term, places=6)
        self.assertTrue(stable["stable"])
        self.assertAlmostEqual(stable["max_safe_connectance"], 1.0 / (16 * 0.09), places=6)

        unstable = compute_may_ecosystem_stability(
            num_species=25,
            connectance=0.8,
            interaction_sd=0.5,
            self_damping=1.0,
        )
        self.assertFalse(unstable["stable"])
        self.assertLess(unstable["stability_margin"], 0.0)
        self.assertLess(unstable["max_safe_connectance"], 0.8)

        zero_sd = compute_may_ecosystem_stability(10, 0.5, 0.0, self_damping=1.0)
        self.assertTrue(zero_sd["stable"])
        self.assertEqual(zero_sd["max_safe_connectance"], 1.0)

        with self.assertRaises(ValueError):
            compute_may_ecosystem_stability(0, 0.2, 0.1)
        with self.assertRaises(ValueError):
            compute_may_ecosystem_stability(5, 1.5, 0.1)
        with self.assertRaises(ValueError):
            compute_may_ecosystem_stability(5, 0.2, -0.1)
        with self.assertRaises(ValueError):
            compute_may_ecosystem_stability(5, 0.2, 0.1, self_damping=0.0)

    def test_ashby_variety_balance(self) -> None:
        ok = compute_ashby_variety_balance(regulator_states=16, disturbance_states=8)
        self.assertAlmostEqual(ok["regulator_bits"], 4.0, places=6)
        self.assertAlmostEqual(ok["disturbance_bits"], 3.0, places=6)
        self.assertAlmostEqual(ok["variety_ratio"], 2.0, places=6)
        self.assertAlmostEqual(ok["variety_deficit_bits"], 0.0, places=6)
        self.assertTrue(ok["sufficient"])

        deficit = compute_ashby_variety_balance(regulator_states=4, disturbance_states=16)
        self.assertAlmostEqual(deficit["regulator_bits"], 2.0, places=6)
        self.assertAlmostEqual(deficit["disturbance_bits"], 4.0, places=6)
        self.assertAlmostEqual(deficit["variety_ratio"], 0.25, places=6)
        self.assertAlmostEqual(deficit["variety_deficit_bits"], 2.0, places=6)
        self.assertFalse(deficit["sufficient"])

        with self.assertRaises(ValueError):
            compute_ashby_variety_balance(0, 4)
        with self.assertRaises(ValueError):
            compute_ashby_variety_balance(4, 0)

    def test_query_evolutionary_corpus_builtin_and_fts5_readonly(self) -> None:
        authors_text = " ".join(str(ax["author"]) for ax in CURATED_EVOLUTION_AXIOMS)
        for scientist in (
            "Darwin",
            "Fisher",
            "Kimura",
            "Wright",
            "Waddington",
            "Tinbergen",
            "Lorenz",
            "Barnard",
            "Hinde",
            "Ashby",
            "Deming",
            "Taguchi",
            "May",
            "Maynard Smith",
        ):
            self.assertIn(scientist, authors_text)

        with tempfile.TemporaryDirectory(prefix="tqr_evo_corpus_") as tmp:
            tmp_dir = Path(tmp)
            fb = query_evolutionary_corpus("fisher canalization ashby", indexes_dir=tmp_dir, limit=4)
            self.assertTrue(fb["fallback_used"])
            self.assertEqual(fb["source"], "builtin_axioms")
            self.assertEqual(fb["mounted_databases"], [])
            self.assertEqual(len(fb["hits"]), 3)
            authors_hit = " ".join(hit["author"] for hit in fb["hits"])
            self.assertIn("Fisher", authors_hit)
            self.assertIn("Waddington", authors_hit)
            self.assertIn("Ashby", authors_hit)
            for hit in fb["hits"]:
                self.assertTrue(hit["title"].isascii())
                self.assertTrue(hit["snippet"].isascii())

            broad_fb = query_evolutionary_corpus(
                "evolution genetics ethology cybernetics", indexes_dir=tmp_dir, limit=4
            )
            self.assertTrue(broad_fb["fallback_used"])
            self.assertEqual(len(broad_fb["hits"]), 4)

            sci_db = tmp_dir / "science_library_fts.db"
            with contextlib.closing(sqlite3.connect(sci_db)) as conn:
                conn.execute("CREATE VIRTUAL TABLE docs_fts USING fts5(title, body)")
                conn.execute(
                    "INSERT INTO docs_fts(title, body) VALUES (?, ?)",
                    (
                        "Waddington Canalization Note",
                        "Developmental buffering stabilizes phenotype under mutation shock.",
                    ),
                )
                conn.commit()

            qual_db = tmp_dir / "quality_library_fts.db"
            with contextlib.closing(sqlite3.connect(qual_db)) as conn:
                conn.execute("CREATE VIRTUAL TABLE quality_fts USING fts5(title, body)")
                conn.execute(
                    "INSERT INTO quality_fts(title, body) VALUES (?, ?)",
                    (
                        "Taguchi Quadratic Loss",
                        "Tolerance design limits canalization drift around setpoints.",
                    ),
                )
                conn.commit()

            live = query_evolutionary_corpus("canalization", indexes_dir=tmp_dir, limit=5)
            self.assertFalse(live["fallback_used"])
            self.assertEqual(live["source"], "sqlite_fts5")
            self.assertEqual(live["mounted_databases"], ["science_library_fts.db", "quality_library_fts.db"])
            self.assertEqual(live["count"], 2)

    def test_evaluate_ecosystem_evolution_policy_and_plugin_wiring(self) -> None:
        healthy = evaluate_ecosystem_evolution_policy(
            {
                "mutation_radius": 0.1,
                "pleiotropy_dims": 4,
                "num_species": 10,
                "connectance": 0.15,
                "interaction_sd": 0.2,
                "self_damping": 1.0,
                "regulator_states": 16,
                "disturbance_states": 6,
            }
        )
        self.assertTrue(healthy["passed"])
        self.assertGreater(healthy["score"], 0.6)
        self.assertEqual(healthy["findings"], [])
        self.assertIn("fisher", healthy["metrics"])
        self.assertIn("may", healthy["metrics"])
        self.assertIn("ashby", healthy["metrics"])

        stressed = evaluate_ecosystem_evolution_policy(
            {
                "mutation": {"shock_index": 0.9, "pleiotropy_index": 16},
                "may": {"symbiont_count": 30, "coupling_density": 0.8, "interaction_strength": 0.6},
                "ashby": {"regulator_variety": 2, "disturbance_variety": 12},
            }
        )
        self.assertFalse(stressed["passed"])
        self.assertEqual(len(stressed["findings"]), 3)

        plugin = SciencePackPlugin()
        policies = plugin.register_evolution_policies()
        self.assertEqual(len(policies), 1)
        pol = policies[0]
        self.assertEqual(pol["policy_id"], "science:fisher-may-ashby")
        self.assertEqual(pol["source"], "science")
        self.assertTrue(callable(pol["evaluate_fn"]))
        pol_res = pol["evaluate_fn"]({"mutation_radius": 0.05, "pleiotropy_dims": 2})
        self.assertTrue(pol_res["passed"])

        # CLI `science-evolve` smoke test across all 6 models
        parser = argparse.ArgumentParser(prog="tqr")
        sub = parser.add_subparsers(dest="cmd")
        cmds = plugin.register_cli_commands(sub)
        self.assertIn("science-evolve", cmds)
        for model_name in ("fisher", "epistasis", "ess", "may", "ashby", "corpus"):
            ns = parser.parse_args(["science-evolve", "--model", model_name, "--json"])
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = ns.func(ns)
            self.assertEqual(rc, 0)
            parsed = json.loads(buf.getvalue())
            self.assertIn("model", parsed)

        # MCP `science_evolution_model`
        tools = {t["name"]: t for t in plugin.register_mcp_tools()}
        self.assertIn("science_evolution_model", tools)
        self.assertLessEqual(len("science_evolution_model"), 48)
        mcp_out = tools["science_evolution_model"]["handler"](
            {"model": "ashby", "regulator_states": 12, "disturbance_states": 4}
        )
        self.assertEqual(mcp_out["pack"], "science")
        self.assertTrue(mcp_out["sufficient"])

        # Catalog & dispatcher check
        self.assertEqual(len(EVOLUTION_MODELS_CATALOG), 6)
        with self.assertRaises(ValueError):
            run_evolution_model("unknown_model")

        # Strict ASCII verification
        evo_src = (SRC_DIR / "tqr_domain_science" / "evolution_models.py").read_text(encoding="utf-8")
        plug_src = (SRC_DIR / "tqr_domain_science" / "plugin.py").read_text(encoding="utf-8")
        self.assertTrue(evo_src.isascii())
        self.assertTrue(plug_src.isascii())

    @unittest.skipUnless(
        importlib.util.find_spec("fastapi") is not None,
        "fastapi not installed in bare stdlib python3",
    )
    def test_fastapi_evolution_routes(self) -> None:
        from fastapi import FastAPI
        from fastapi.testclient import TestClient

        plugin = SciencePackPlugin()
        routers = plugin.register_fastapi_routers()
        self.assertEqual(len(routers), 1)
        _slug, router = routers[0]
        app = FastAPI()
        app.include_router(router, prefix="/api/v1/packs/science")
        with TestClient(app) as client:
            catalog_res = client.get("/api/v1/packs/science/evolution-models")
            self.assertEqual(catalog_res.status_code, 200)
            self.assertEqual(len(catalog_res.json()["models"]), 6)

            eval_res = client.post(
                "/api/v1/packs/science/evolution-model",
                json={"model": "may", "num_species": 8, "connectance": 0.2, "interaction_sd": 0.2},
            )
            self.assertEqual(eval_res.status_code, 200)
            self.assertTrue(eval_res.json()["stable"])


if __name__ == "__main__":
    unittest.main()
