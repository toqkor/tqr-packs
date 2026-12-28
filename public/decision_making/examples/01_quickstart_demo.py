"""Quickstart demo for tqr-domain-decision-making with zero host mutations."""

from __future__ import annotations

import json
import sys
from pathlib import Path

_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from tqr_domain_decision_making.plugin import (  # noqa: E402
    DecisionMakingPackPlugin,
    classify_door_reversibility,
    score_mcda_topsis_vikor,
    solve_dung_grounded,
)


def main() -> int:
    dung = solve_dung_grounded(
        arguments=["proposal_a", "objection_b", "rebuttal_c", "independent_d"],
        attacks=[("objection_b", "proposal_a"), ("rebuttal_c", "objection_b")],
    )
    if dung["accepted"] != ["independent_d", "proposal_a", "rebuttal_c"]:
        raise RuntimeError(f"Unexpected Dung grounded extension: {dung}")

    mcda = score_mcda_topsis_vikor(
        alternatives=["modular_pack", "monolith_script", "external_service"],
        criteria=[
            {"name": "reliability", "weight": 0.5, "direction": "benefit"},
            {"name": "latency_ms", "weight": 0.3, "direction": "cost"},
            {"name": "maintenance_cost", "weight": 0.2, "direction": "cost"},
        ],
        matrix=[
            [9.5, 18.0, 2.0],
            [6.0, 12.0, 7.0],
            [8.5, 95.0, 6.0],
        ],
    )
    if mcda["recommended_alternative"] != "modular_pack":
        raise RuntimeError(f"Unexpected MCDA recommendation: {mcda}")

    door = classify_door_reversibility(
        "Rotate production signing key",
        reversible=False,
        rollback_hours=48.0,
        blast_radius="public",
        affects_external_state=True,
        compliance_impact=True,
    )
    if door["door_type"] != "ONE_WAY_DOOR":
        raise RuntimeError(f"Unexpected door classification: {door}")

    plugin = DecisionMakingPackPlugin()
    summary = {
        "pack": plugin.name,
        "dung_accepted": dung["accepted"],
        "mcda_winner": mcda["recommended_alternative"],
        "door_type": door["door_type"],
        "mcp_tools": [tool["name"] for tool in plugin.register_mcp_tools()],
        "palace_wings": [wing["id"] for wing in plugin.register_palace_wings()],
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
