---
type: Reference
title: "MCDA Best-Worst Method and Fire-Filters Crucible Standard"
description: "L3 standard governing Rezaei BWM weight elicitation (2n-3), paired TOPSIS/VIKOR compromise ranking, and deterministic multi-stage Fire-Filter screening."
tags: [tqr, decision-making, mcda, bwm, topsis, vikor, crucible]
status: draft
generated: { by: "agent:w11-pub-corpora-b", at: "2026-12-25T12:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# MCDA Best-Worst Method and Fire-Filters Crucible Standard

## 1. Pre-Ranking Fire-Filter Screening

Eliminate non-viable alternatives before computing weighted rankings:

1. **Zero-Ruin Gate:** Reject options with unacceptable absorbing-barrier downside.
2. **Feasibility & Compliance Gate:** Reject options violating hard legal, security, or resource constraints.
3. **Measurement Validity Gate:** Require verified criterion scales and explicit `benefit` vs. `cost` directions.

## 2. Best-Worst Method (`2n - 3` Comparisons)

For $n$ decision criteria, anchor on the single Best criterion and single Worst criterion, eliciting Best-to-Others ($n - 1$) and Others-to-Worst ($n - 2$) preference ratios to derive normalized weights summing to `1.0` with high consistency.

## 3. Paired TOPSIS and VIKOR Scoring

Execute `score_mcda_topsis_vikor()` to evaluate every surviving alternative along two complementary axes:

- **TOPSIS Closeness ($C_i \in [0, 1]$, higher is better):** Vector-normalized Euclidean distance to the positive-ideal and negative-ideal solutions.
- **VIKOR Compromise ($Q_i \in [0, 1]$, lower is better):** Balances maximum group utility ($S_i$) against minimum individual regret ($R_i$) using strategy weight $v \in [0, 1]$ (default `0.5`).
- Whenever TOPSIS rank #1 and VIKOR rank #1 diverge, inspect individual criterion regret $R_i$ before approving selection.
