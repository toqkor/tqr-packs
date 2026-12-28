---
type: Standard
title: "Skin in the Game, Waltzing-with-Bears Risk, Checklists & Strategic Negotiation"
description: "14th L3 standard for domain:decision_making uniting Taleb Skin-in-the-Game risk symmetry, DeMarco-Lister probabilistic project risk & transition indicators, Gawande DO-CONFIRM/READ-DO checklists, Dixit-Nalebuff backward induction, and Camp/Kennedy/Patterson STATE high-stakes negotiation mapped to tqr-decide and decision_gate_hook."
tags: [tqr, decision_making, skin_in_the_game, checklists, negotiation, game_theory, risk_management, camp, kennedy]
status: stable
generated: { by: "agent:cross-domain-plugin", at: "2026-12-15T00:12:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: standard
x-tqr-version: "2027.01.03"
---

# Skin in the Game, Project Risk, Checklists & Strategic Negotiation

## 1. Taleb Skin in the Game, Via Negativa & Lindy Filter (`F500-59`, Axiom `A01`)
No recommendation, architecture, or capital bet passes `domain:decision_making` if the proposer transfers tail risk onto another actor while retaining upside asymmetry (*Bob Rubin Trade* veto):
- **Symmetry Invariant:** Every `ONE_WAY_DOOR` ADR names the accountable owner bearing operational rollback cost, SLA budget, or capital drawdown. Agents stay at `verified: []` (`author != verifier`) and route irreversible commitments strictly to `WAITING_HUMAN`.
- **Ergodic & Absorbing-Barrier Screen:** Reject positive-EV ensemble bets with absorbing ruin (`ruin_probability_estimate > max_tolerable_ruin`, `g_time <= 0`) via `./bin/tqr-decide ergodic --json` ([`uncertainty_ergodicity_and_tail_risk.md`](uncertainty_ergodicity_and_tail_risk.md)).
- **Via Negativa & Lindy Heuristic:** For non-perishable protocols, formats, and institutions, expected remaining survival scales with age; subtract fragile dependencies before adding novel moving parts.

## 2. DeMarco & Lister — *Waltzing with Bears* Project Riskology (`F500-62`)
Replace deterministic single-point "nanopercent" date commitments (zero probability of finishing earlier, 100% exposure to slippage) with explicit risk reserves and early-warning tripwires:
- **5 Canonical Software/Venture Core Risks:** (1) Inherent schedule flaw; (2) Requirements/scope inflation; (3) Staff/context turnover; (4) Specification breakdown (ambiguous stakeholder trade-offs); (5) Technical under-performance.
- **Uncertainty Ranges & Exposure Budget:** Quantify delivery and cashflow distributions (`p10 / p50 / p90`, Brier-auditable probabilities $p \in [0.01, 0.99]$) and compute $\text{Risk Exposure} = \sum P(\text{risk}_i) \times \text{Loss}_i$ to size time/capital contingency reserves.
- **Transition Indicators:** Every top risk in `premortem_kill_sheet.md` requires a measurable, non-subjective **Transition Indicator** (tripwire metric + deadline) that triggers containment or kill-switch execution *before* sunk-cost escalation.

## 3. Atul Gawande — *The Checklist Manifesto* (`DO-CONFIRM` vs `READ-DO`) (`F500-60`)
Under *Complicated* and *Complex* cognitive load, expert failures stem predominantly from **Errors of Ineptitude** (skipping known critical steps under pressure) rather than ignorance:
- **`READ-DO` Checklists:** Step-by-step execution recipes for deterministic `Clear` / hotfix / release procedures where sequence fidelity is mandatory.
- **`DO-CONFIRM` Pause-Point Checklists:** 5–9 "killer items" (`< 90\text{s}` audit at natural workflow pause points: pre-spec lock, pre-PR merge, pre-launch) allowing autonomous execution followed by explicit stop-and-verify confirmation.
- **Activation & Authority Inversion:** Any `READ_ONLY` QA verifier (`corp-vp-qa-reliability`, `@biz-verifier`) or `harness/lint/decision_gate_hook.py` blocker holds unconditional authority to halt deployment when a killer item fails (missing `door_type`, `ruin_probability_estimate`, `intervention_do`, `batna`, `premortem.failure_modes`, or `L1–L5` Kill-Criteria).

## 4. Dixit & Nalebuff — Game-Theoretic Backward Induction (`F500-61`, Axiom `A10`)
In multi-agent, competitor, or counterparty interactions, never optimize a single move in isolation:
1. **Look Forward, Reason Backward:** Map the sequential decision tree to terminal payoffs, deduce rational counterparty responses at final nodes, and prune dominated branches backward to Move 1 (`./bin/tqr-decide causal --json` & `regret --json`).
2. **Credible Commitments vs Real Options:** Distinguish where burning bridges / public SLA guarantees shift equilibrium in your favor vs where staged `TWO_WAY_DOOR` Real Options (`tqr-decide enterprise --mode real-option`) preserve abandonment value.
3. **Screening & Signaling:** Require costly/verifiable behavioral signals (Mom Test pre-orders, escrow, LOI data access) rather than cheap talk; design self-selecting tier menus (`Apache-2.0 <200` vs Enterprise SLA) to screen buyer willingness-to-pay.

## 5. Strategic Negotiation Triad: Camp, Kennedy & Patterson `STATE` (`F500-69..71`, `A11`)
Integrate three complementary negotiation engines with Voss tactical empathy ([`dialectical_argumentation_and_negotiation.md`](dialectical_argumentation_and_negotiation.md)):
- **Jim Camp (*Start with No*, `F500-69`):** Eliminate *neediness* (the #1 negotiation vulnerability). Invite `"No"` early to create safety and surface real blockers; anchor on a customer-centric Mission & Purpose; control the 4 budgets ($\text{Time} + \text{Energy} + \text{Money} + \text{Emotion}$); ask open-ended vision questions (`"What happens to X if you don't solve this?"`).
- **Gavin Kennedy (*Everything Is Negotiable*, `F500-70`):** **Zero unilateral concessions.** Enforce strict conditional trading:
  $$\text{"IF you commit to [Condition X: annual prepay / scope cap], THEN we can grant [Concession Y: tier discount]."}$$
  Trade variables of asymmetric cost/value across parties while holding hard `BATNA` / `ZOPA` walk-away floors (`A11`).
- **Patterson et al. (*Crucial Conversations* `STATE`, `F500-71`):** When stakes are high, opinions diverge, and emotions run strong, restore psychological safety (Mutual Purpose + Mutual Respect) and execute **`STATE`**: **S**hare objective facts first $\to$ **T**ell your causal interpretation tentatively $\to$ **A**sk for others' paths $\to$ **T**alk tentatively (no absolutes) $\to$ **E**ncourage testing (`tqr-decide argue` / `parliament`).

## 6. Operational Gate Matrix & Corpus Wiring

| Mechanism | Trigger / Decision Context | Deterministic TQR Tool / Artifact | Hard Blocker / Floor |
| :--- | :--- | :--- | :--- |
| **Skin in the Game (`F500-59`)** | Capital, architecture, or `ONE_WAY_DOOR` bet | `tqr-decide ergodic` + `decision_gate_hook.py` | Asymmetric ruin transfer or `g_time <= 0` -> VETO |
| **Waltzing Risks (`F500-62`)** | Roadmap, MVP launch, or vendor dependency | `premortem_kill_sheet.md` + `p10/p50/p90` Brier log | Missing Transition Indicator -> block `ONE_WAY_DOOR` |
| **Gawande Checklists (`F500-60`)** | Pre-spec, pre-merge, or release pause point | `decision_gate_hook.py` (`DO-CONFIRM` 5–9 killer items) | Non-empty hook output != `{}` -> HALT |
| **Backward Induction (`F500-61`)** | Pricing, competitor response, or contract terms | `tqr-decide regret` / `enterprise --mode real-option` | Dominated sequential branch or cheap-talk reliance |
| **Camp + Kennedy + STATE (`F500-69..71`)** | B2B deal desk, procurement, or faction deadlock | `tqr-decide argue` / `parliament --preset enterprise` | Unilateral concession or violated `BATNA` (`A11`) |

## 7. Cross-Domain References & Primary Literature
- **Decision & enterprise Corpus:** [`../README.md`](../README.md) · [`enterprise_and_executive_decision_systems.md`](enterprise_and_executive_decision_systems.md) · [`dialectical_argumentation_and_negotiation.md`](dialectical_argumentation_and_negotiation.md) · [`../../library/enterprise_ops_STRATEGY_DECISION_CORPUS_CATALOG.md`](../../library/enterprise_ops_STRATEGY_DECISION_CORPUS_CATALOG.md) (`tqr enterprise library --domain decision_making`).
- **Primary Sources:** Nassim Nicholas Taleb, *Skin in the Game* (2018); Tom DeMarco & Timothy Lister, *Waltzing with Bears* (2003); Atul Gawande, *The Checklist Manifesto* (2009); Avinash K. Dixit & Barry J. Nalebuff, *The Art of Strategy* (2008); Jim Camp, *Start with No* (2002); Gavin Kennedy, *Everything Is Negotiable* (4th ed., 2008); Kerry Patterson et al., *Crucial Conversations* (3rd ed., 2021).
