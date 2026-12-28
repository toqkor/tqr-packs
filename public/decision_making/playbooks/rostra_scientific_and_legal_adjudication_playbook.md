---
type: Guide
title: "Playbook: Rostra Scientific & Legal Adjudication"
description: "Operational playbook for adjudicating competing scientific hypotheses, legal/regulatory interpretations, and behavioral-evidence disputes using rostra Dung AF, ASPIC+, Walton schemes, and Reference Class Forecasting."
tags: [tqr, decision_making, playbook, rostra, scientific-adjudication, legal-reasoning, dung-af, walton]
status: stable
generated: { by: "agent:sci-cross-domains", at: "2026-12-15T16:20:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: playbooks
x-tqr-domain: decision_making
---

# Playbook: Rostra Scientific & Legal Adjudication

> **Scope:** Standardized multi-agent adjudication protocol when `domain:decision_making` arbitrates competing scientific hypotheses, edition/provenance conflicts, or legal/regulatory obligations via `tqr.decision.bridge.solve_dung_raw` (`rostra`).

---

## 1. When to Trigger This Playbook
- **Scientific Hypothesis Conflict:** Two or more plausible causal models, empirical interpretations, or scholarly editions contradict each other (`TWO_WAY_DOOR` or `ONE_WAY_DOOR`).
- **Legal / Regulatory Ambiguity:** Statutory rules, licensing constraints, or compliance obligations permit rival readings with asymmetric tail risk.
- **Forensic / Behavioral Evidence Dispute:** Stakeholder testimony, historical attribution, or observational logs exhibit potential cognitive bias (hindsight, anchoring, base-rate neglect).

---

## 2. Five-Stage Adjudication Pipeline

| Stage | Action | Tool / Standard | Gate / Output |
| :---: | :--- | :--- | :--- |
| **1. Frame & Lock** | Freeze the exact **Thesis (`T`)**, **Status Controversiae**, and Door Type (`TWO_WAY_DOOR` vs `ONE_WAY_DOOR`). | `eristic_defense_and_computational_argument_mining.md` | Written `Status Controversiae`; zero goalpost shifting. |
| **2. Evidence & Edition Triage** | Verify primary sources, edition freshness/provenance, and base-rate priors (**Reference Class Forecasting**). | `behavioral_psychology_and_ethological_game_theory.md` · `ScientificEditionAndFreshnessGuard` | Tier-1 primary witness attached; cognitive-bias check passed. |
| **3. Walton Scheme & Stasis Decomposition** | Classify each competing claim into Walton schemes (*Expert Opinion*, *Causal*, *Analogy*, *Consequences*) and Stasis (*Conjecture / Definition / Quality / Jurisdiction*). | `eristic_defense_and_computational_argument_mining.md` | Mandatory **Critical Questions (`CQ_1..CQ_k`)** answered or marked defeated. |
| **4. Rostra Dung AF Computation** | Encode arguments and verified `Support`/`Attack` edges; compute **Grounded**, **Preferred**, and **Stable** extensions via `solve_dung_raw`. | `tqr.decision.bridge.solve_dung_raw` · `rostra-debate` | Deterministic Dung extension + explicit undefeated argument set. |
| **5. Verdict & Attestation** | Emit 5-layer rationale (`L1–L5`), falsification/re-open trigger, and `QUIPU/2.0` receipt (`WAITING_HUMAN` if `ONE_WAY_DOOR`). | `enterprise_governance_and_eu_ai_act.md` | Signed ADR / adjudication receipt with zero unaddressed `CQ`. |

---

## 3. Mandatory Safeguards
1. **No Single-Source Dominance:** An argument resting solely on authority (`Argument from Expert Opinion`) is automatically defeated if `CQ` (field relevance, primary evidence, conflict of interest) fails.
2. **Symmetric Framing Check:** Restate legal or scientific risk in both gain and loss frames; if preference flips under Prospect Theory ($\lambda \approx 2.25$), escalate to quantitative expected-value / CVaR modeling.
3. **Falsifiability Lock (Popper / Lakatos):** Every winning scientific hypothesis MUST specify one concrete observation that would overturn it and trigger re-adjudication.

---

## 4. Cross-Domain References
- [`../ccm/standards/behavioral_psychology_and_ethological_game_theory.md`](../ccm/standards/behavioral_psychology_and_ethological_game_theory.md)
- [`../ccm/standards/eristic_defense_and_computational_argument_mining.md`](../ccm/standards/eristic_defense_and_computational_argument_mining.md)
- [`../library/COGNITIVE_PSYCHOLOGY_LAW_AND_ETHOLOGY_CATALOG.md`](../library/COGNITIVE_PSYCHOLOGY_LAW_AND_ETHOLOGY_CATALOG.md)
