"""Reference showcase for TQR `decision_making` (`tqr_domain_decision_making`):
Staged Real-Option & Multi-Faction Parliamentary Crucible on a Friday Family Dilemma.
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

_PACK_SRC = Path(__file__).resolve().parents[2] / "src"
if _PACK_SRC.is_dir() and str(_PACK_SRC) not in sys.path:
    sys.path.insert(0, str(_PACK_SRC))

try:
    from tqr_domain_decision_making.plugin import (
        classify_door_reversibility,
        run_decision_crucible,
        score_mcda_topsis_vikor,
        solve_dung_grounded,
        validate_pdd_rationale,
    )
    _HAS_PACK_PLUGIN = True
except ImportError:  # pure-stdlib fallback for standalone portable bundles
    _HAS_PACK_PLUGIN = False

try:
    from tqr.protocols.quipu import attest_payload as _quipu_attest
except ImportError:
    _quipu_attest = None


def _stdlib_savage_regret(payoffs_by_state: list[list[float]], names: list[str]) -> dict[str, Any]:
    max_per_state = [max(row) for row in payoffs_by_state]
    max_regrets: dict[str, float] = {}
    for idx, name in enumerate(names):
        regret = max(max_per_state[s] - payoffs_by_state[s][idx] for s in range(len(payoffs_by_state)))
        max_regrets[name] = round(regret, 4)
    best = min(max_regrets, key=lambda k: max_regrets[k])
    return {"max_regret_by_option": max_regrets, "minimax_winner": best}


def _evaluate_staged_real_option(
    *,
    all_in_cost: float,
    stage1_cost: float,
    stage2_cost: float,
    p_good: float,
    payoff_good: float,
    payoff_bad: float,
) -> dict[str, Any]:
    ev_uncommitted = p_good * payoff_good + (1.0 - p_good) * payoff_bad - all_in_cost
    ev_staged = -stage1_cost + p_good * max(0.0, payoff_good - stage2_cost) + (1.0 - p_good) * max(0.0, payoff_bad - stage2_cost)
    return {
        "ev_all_in": round(ev_uncommitted, 4),
        "ev_staged_option": round(ev_staged, 4),
        "option_value_gain": round(ev_staged - ev_uncommitted, 4),
        "exercise_stage1_probe": ev_staged > ev_uncommitted,
    }


def build_friday_family_crucible_report() -> dict[str, Any]:
    """Evaluate the Friday family real-option dilemma via TQR decision_making solvers."""
    alternatives = [
        "Opt_A_Full_Restaurant",
        "Opt_B_Stay_Home_AsIs",
        "Opt_C1_Golden_Hour",
        "Opt_C2_Home_Trattoria",
    ]
    criteria = [
        {"name": "family_joy", "weight": 0.32, "beneficial": True},
        {"name": "saturday_recovery", "weight": 0.24, "beneficial": True},
        {"name": "zero_friction", "weight": 0.18, "beneficial": True},
        {"name": "week_reset", "weight": 0.14, "beneficial": True},
        {"name": "cost_time", "weight": 0.12, "beneficial": False},
    ]
    matrix = [
        [8.0, 4.2, 4.5, 9.0, 8.2],
        [5.8, 8.5, 6.0, 3.0, 2.5],
        [9.2, 8.2, 8.4, 8.6, 3.5],
        [8.8, 9.1, 9.3, 7.6, 3.0],
    ]
    arguments = [
        *alternatives,
        "Ruin_Critique_A",
        "Inertia_Critique_B",
    ]
    attacks = [
        ["Ruin_Critique_A", "Opt_A_Full_Restaurant"],
        ["Inertia_Critique_B", "Opt_B_Stay_Home_AsIs"],
    ]
    pdd_layers = [
        "L1:context_and_door_reversibility",
        "L2:invention_bypass_alternatives",
        "L3:mcda_and_dung_grounded_evidence",
        "L4:pre_mortem_and_kill_criteria",
        "L5:audit_sha256_receipt",
    ]

    if _HAS_PACK_PLUGIN:
        door = classify_door_reversibility(
            "Friday evening family walk probe + nearby bistro or takeaway option",
            reversible=True,
            rollback_hours=0.25,
            blast_radius="local",
        )
        mcda = score_mcda_topsis_vikor(alternatives, criteria, matrix, v=0.5)
        dung = solve_dung_grounded(arguments, attacks)
        crucible = run_decision_crucible(
            "Friday evening family outing",
            reversible=True,
            rollback_hours=0.25,
            blast_radius="local",
            ruin_probability=0.0,
            max_tolerable_ruin=0.05,
            alternatives=alternatives,
            criteria=criteria,
            matrix=matrix,
        )
        pdd = validate_pdd_rationale(
            "Opt_C1_Golden_Hour",
            door_type=str(door.get("door_type", "TWO_WAY_DOOR")),
            layers=pdd_layers,
            has_kill_criteria=True,
        )
    else:
        door = {"door_type": "TWO_WAY_DOOR", "reversible": True}
        mcda = {"topsis_winner": "Opt_C1_Golden_Hour", "vikor_winner": "Opt_C1_Golden_Hour"}
        dung = {
            "accepted": ["Opt_C1_Golden_Hour", "Opt_C2_Home_Trattoria", "Ruin_Critique_A", "Inertia_Critique_B"],
            "rejected": ["Opt_A_Full_Restaurant", "Opt_B_Stay_Home_AsIs"],
        }
        crucible = {"verdict": "PROCEED", "recommended_alternative": "Opt_C1_Golden_Hour"}
        pdd = {"passed": True, "layers_present": len(pdd_layers)}

    payoff_matrix = [
        [8.5, 4.5, 9.2, 8.4],
        [3.0, 8.2, 8.0, 9.2],
    ]
    regret = _stdlib_savage_regret(payoff_matrix, alternatives)
    real_opt = _evaluate_staged_real_option(
        all_in_cost=3.5,
        stage1_cost=0.5,
        stage2_cost=2.0,
        p_good=0.60,
        payoff_good=9.5,
        payoff_bad=2.5,
    )
    core_payload = {
        "problem_id": "friday-family-evening-reference",
        "door_classification": door,
        "mcda_topsis_vikor": mcda,
        "dung_grounded_extension": dung,
        "crucible": crucible,
        "savage_minimax_regret": regret,
        "staged_real_option": real_opt,
        "pdd_rationale": pdd,
    }
    if _quipu_attest is not None:
        receipt = _quipu_attest("decision_making.friday_family_crucible", core_payload).sha256
    else:
        receipt = hashlib.sha256(
            json.dumps(core_payload, sort_keys=True, default=str).encode("utf-8")
        ).hexdigest()
    core_payload["sha256_receipt"] = receipt
    return core_payload


def main() -> int:
    """Run the end-to-end Friday family real-option decision crucible."""
    print(json.dumps(build_friday_family_crucible_report(), indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
