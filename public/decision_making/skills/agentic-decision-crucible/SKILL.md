---
type: Skill
name: agentic-decision-crucible
title: "Agentic Decision Crucible"
description: "Run the end-to-end TQR Decision Crucible: validate decision_spec.yaml, enforce Zero-Ruin & domain Fire Filters, compute BWM/TOPSIS/VIKOR MCDA, check Conformal/Kelly/CVaR tail-risk, and emit a 5-Layer ADR draft."
status: draft
tags: [tqr, skill, decision-making]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Agentic Decision Crucible

Executable workflow skill for [`end_to_end_decision_crucible_sop.md`](../../runbooks/end-to-end-decision-crucible.md).

## Quick Usage
Run the bundled crucible runner on any `decision_spec.yaml`:

```bash
python3 scripts/run_crucible.py /path/to/decision_spec.yaml
```

Or invoke the domain CLI directly (once `tqr-decide` is installed):
```bash
tqr decision demo
```

## Crucible Stages
1. **Gate 0 — Spec & Door Classification:** Verify `cynefin_domain`, `uncertainty_level`, `door_type`, `causal_model.intervention_do`, and `batna`.
2. **Gate 1 — Non-Compensatory Vetoes:** Reject options failing `A01` Zero-Ruin (`ruin_probability_estimate > max_tolerable_ruin`) or `fire_filters_passed: false`.
3. **Gate 2 — MCDA & Sensitivity:** Rank surviving options and flag rank reversals under weight perturbation.
4. **Gate 3 — Pre-Mortem & Governance:** Verify `premortem.failure_modes` and route `TWO_WAY_DOOR` vs `ONE_WAY_DOOR` (`WAITING_HUMAN`).

## TQR Package Contract
Use the `tqr` package to resolve harness paths and verify decision contracts programmatically:
```python
from tqr.config import resolve_tqr_home
from tqr.harness.contracts import DriftContractsRunner

contracts = DriftContractsRunner(resolve_tqr_home()).run_all()
```
