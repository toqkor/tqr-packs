#!/usr/bin/env python3
"""run_crucible.py -- Lightweight deterministic Decision Crucible runner for decision_spec.yaml."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import yaml


def run_crucible(spec_path: Path) -> dict[str, Any]:
    """Validate a decision_spec.yaml against A01-A15 invariants and return structured report."""
    data = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return {"status": "error", "reason": "Spec must be a YAML mapping."}

    findings: list[str] = []
    cls = data.get("classification", {})
    door_type = cls.get("door_type", "UNKNOWN")
    if door_type not in {"TWO_WAY_DOOR", "ONE_WAY_DOOR"}:
        findings.append("Invalid or missing classification.door_type")

    risk = data.get("ergodicity_and_tail_risk", {})
    ruin_est = float(risk.get("ruin_probability_estimate", 1.0))
    max_ruin = float(risk.get("max_tolerable_ruin", 0.01))
    if ruin_est > max_ruin:
        findings.append(f"A01 Zero-Ruin VETO: ruin_probability_estimate ({ruin_est}) > max_tolerable_ruin ({max_ruin})")

    causal = data.get("causal_model", {})
    if not causal.get("intervention_do"):
        findings.append("A06 Missing causal_model.intervention_do")
    if not causal.get("batna"):
        findings.append("A11 Missing causal_model.batna")

    options = data.get("options", [])
    surviving = [o for o in options if isinstance(o, dict) and o.get("fire_filters_passed", False)]
    if len(surviving) < 2:
        findings.append("A03/MCDA Warning: fewer than 2 options pass Fire Filters")

    premortem = data.get("premortem", {})
    if not premortem.get("failure_modes"):
        findings.append("A15 Missing premortem.failure_modes")

    verdict = "PASS" if not findings else "VETO_OR_INCOMPLETE"
    next_gate = "WAITING_HUMAN" if door_type == "ONE_WAY_DOOR" else "TQR_ENTERPRISE_4_ROLE"
    return {
        "decision_id": data.get("decision_id", "UNKNOWN"),
        "verdict": verdict,
        "door_type": door_type,
        "next_gate": next_gate,
        "surviving_options": [o.get("id") for o in surviving],
        "findings": findings,
    }


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(json.dumps({"status": "error", "usage": "run_crucible.py <decision_spec.yaml>"}))
        return 2
    spec_path = Path(argv[1])
    if not spec_path.is_file():
        print(json.dumps({"status": "error", "reason": f"File not found: {spec_path}"}))
        return 2
    report = run_crucible(spec_path)
    print(json.dumps(report, indent=2))
    return 0 if report["verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
