---
type: Skill
name: decision-making-architect
title: "Decision Making Architect"
description: "Domain architect skill for TQR decision_making: 15 Constitutional Axioms, Cynefin/Door-Type FSM, BWM/TOPSIS/VIKOR/Choquet MCDA, Conformal/Ergodic/Kelly/CVaR risk control, Pearl do(X), and 4-role Enterprise + EU AI Act governance."
status: draft
tags: [tqr, skill, decision-making]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Decision-Making Architect (`domain:decision_making`)

**L1 Router:** [`domains/decision_making/ccm/README.md`](../../ccm/README.md)

## When to Invoke
- Any non-trivial architectural, strategic, capital-allocation, vendor/negotiation, or multi-agent arbitration decision.
- Classifying `TWO_WAY_DOOR` vs `ONE_WAY_DOOR` actions and routing compute budgets (`B0–B3`).
- Auditing proposals for eristic fallacies, confounded causal claims, tail-risk ruin (`A01`), or missing kill-criteria.

## Core Execution Protocol
1. **JIT Route via L1:** Read [`ccm/README.md`](../../ccm/README.md) and load only the relevant L3 standards (`axioms_and_first_principles.md`, `decision_taxonomy_and_routing_fsm.md`, `mcda_bwm_and_fire_filters_crucible.md`, etc.).
2. **Enforce Constitutional Axioms (`A01–A15`):**
   - Hard-veto any option with $P(\text{ruin}) > \epsilon_{\text{ruin}}$ (`A01`).
   - Require `do(X)` causal framing (`A06`), BATNA (`A11`), and Conformal Abstention when $|C_\alpha(x)| > 1$ (`A05`).
   - Trigger domain Diamond / Invention Bypass (`A03`) before accepting a gray compromise.
3. **Run Quantitative Crucible & Parliament:** Use `tqr-decide` (`tqr-decide demo`, `tqr-decide domain --mode {evpi,wsjf,kt,believability,vroom-yetton,real-option}`, `tqr-decide roman --mode {senate,fabian-caesar,cicero-officiis,stoic-vitruvius}`, `tqr-decide logic --mode {belnap,agm,deontic-ltl,moral-parliament,popper}`, `tqr-decide parliament --topic "<task>" --preset <domain|roman_senate|moral_parliament> --emit-bridges --json`) or `agentic-decision-crucible` / `scripts/run_crucible.py` to compute BWM weights, TOPSIS/VIKOR/Choquet scores, EVPI/WSJF/KT/Real-Options, Shapley-Shubik/Banzhaf coalition power, and $\pm 15\%$ sensitivity.
4. **Emit 5-Layer ADR + Pre-Mortem:** Populate `decision_spec.yaml` and [`decision_adr_5layer_template.md`](../../materials/templates/decision_adr_5layer_template.md). See [`executive_decision_systems.md`](../../ccm/standards/executive_decision_systems.md), `ancient_roman_institutional_and_stoic_decision_systems.md`, [`philosophical_and_formal_logic_decision_systems.md`](../../ccm/standards/philosophical_and_formal_logic_decision_systems.md), `PARLIAMENTARY_DEBATE_ARCHITECTURE.md`, `skills/parliamentary-debate/SKILL.md`, `workflows/parliamentary_factions_crucible/workflow_spec.json`, and [`parliament/README.md`](../../parliament/standing_orders_and_faction_charter.md).
5. **Governance Routing:**
   - `TWO_WAY_DOOR`: Route via 4-role `tqr-enterprise` chain (`corp-ceo-chief-of-staff`, `corp-vp-engineering`, `corp-cpo-product`, `corp-director-pmo` + `corp-vp-qa-reliability`).
   - `ONE_WAY_DOOR`: Pause in `WAITING_HUMAN` with completed Pre-Mortem.

## TQR Package Contract
Use the `tqr` package to resolve TQR home, inspect domain mesh contracts, and verify harness compliance:
```python
from tqr.config import resolve_tqr_home
from tqr.harness.contracts import DriftContractsRunner

contracts = DriftContractsRunner(resolve_tqr_home()).run_all()
```
