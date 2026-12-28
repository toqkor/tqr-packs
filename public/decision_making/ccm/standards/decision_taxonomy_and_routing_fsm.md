---
type: Standard
title: "Decision Taxonomy & Routing FSM"
description: "Cynefin x Uncertainty Levels 1-4 x Door Type x Compute Budget finite-state machine routing decisions to tqr-decide modes."
tags: [tqr, decision_making, cynefin, fsm, uncertainty, routing]
status: stable
generated: { by: "agent:domain-architect", at: "2026-12-11T12:15:00Z" }
verified:
  - { by: "agent:domain-architect", at: "2026-12-11T12:15:00Z" }
stale_after: "2027-06-11"
ccm_layer: standard
tqr_version: "2026.12.11"
---

# Decision Taxonomy & Routing FSM

## 1. Classification Axes

1. **Cynefin Domain:**
   - **Clear:** Known cause-effect $\to$ Sense–Categorize–Respond (SOP / deterministic rule).
   - **Complicated:** Knowable via expert analysis $\to$ Sense–Analyze–Respond (MCDA + `do(X)`).
   - **Complex:** Emergent, non-linear $\to$ Probe–Sense–Respond (`TWO_WAY_DOOR` safe-to-fail experiments + MCTS/EFE).
   - **Chaotic:** Crisis / no stable pattern $\to$ Act–Sense–Respond (zero-ruin containment first).
2. **Uncertainty Level (Courtney–Kirkland–Viguerie):**
   - **L1 (Clear Enough Future):** Single forecast + sensitivity band.
   - **L2 (Alternate Futures):** Discrete scenarios $S_1 \dots S_k$ with probabilities.
   - **L3 (Range of Futures):** Bounded interval, no reliable distribution $\to$ Minimax Regret / Conformal.
   - **L4 (True Ambiguity):** Unbounded unknowns $\to$ Barbell, optionality, probe-only.
3. **Door Type:** `TWO_WAY_DOOR` (reversible) vs `ONE_WAY_DOOR` (irreversible).
4. **Compute Budget (`B0–B3`):**
   - `B0`: Deterministic heuristic / single-pass rule (`<1s`).
   - `B1`: MCDA + Fire Filters (`tqr-decide` fast crucible).
   - `B2`: Multi-agent Tribunal + Sensitivity (`rostra` + BWM/TOPSIS/VIKOR).
   - `B3`: Deep Search (LATS/MCTS + Causal `do(X)` + Conformal + 4-Role Enterprise Gate).

## 2. Routing FSM (`tqr-decide`)

```text
[Input: decision_spec.yaml]
   │
   ├─► Check A01 (Zero-Ruin) & Fire Filters ──► FAIL ──► [HARD_VETO / ABSTAIN]
   │
   ├─► Cynefin=Clear & L1 & TWO_WAY_DOOR ────► Budget B0 ──► [FAST_SOP_EXECUTE]
   │
   ├─► Cynefin=Complicated & L1-L2 ──────────► Budget B1/B2 ► [MCDA_CRUCIBLE (BWM+TOPSIS+VIKOR)]
   │
   ├─► Cynefin=Complex & L3-L4 & TWO_WAY ────► Budget B2/B3 ► [PROBE_EFE_MCTS (Safe-to-Fail)]
   │
   └─► ONE_WAY_DOOR OR High Stakes ──────────► Budget B3 ──► [TRIBUNAL + PREMORTEM + WAITING_HUMAN]
```
