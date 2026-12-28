---
type: Standard
title: "2x2 Reversibility x Visibility Action Risk Matrix"
description: "Deterministic classification of agent actions by Reversibility and Visibility to route between auto-execution, human approval, and default-deny."
tags: [decision-making, risk-matrix, governance, two-way-door, one-way-door]
status: stable
generated: { by: "corp-vp-knowledge-editorial_corpus", at: "2026-12-12T22:30:00Z" }
verified: [{ by: "process:sdd-track4", at: "2026-12-12T22:30:00Z" }]
stale_after: "2027-06-12"
x-tqr-domains: ["decision_making"]
---

# 2x2 Reversibility × Visibility Action Risk Matrix

## 1. Decision Matrix
Every state-changing agent action is classified along two orthogonal axes before execution:

| Reversibility \ Visibility | **Internal** (Local workspace / private branch) | **External** (Shared repo, prod API, user-visible) |
| :--- | :--- | :--- |
| **Reversible** (`TWO_WAY_DOOR`) | **`auto`** — Execute with audit log; auto-resolve stalemates via 1-round arbiter. | **`human`** — Require explicit human approval (`WAITING_HUMAN`) before dispatch. |
| **Irreversible** (`ONE_WAY_DOOR`) | **`human`** — Require explicit human approval (`WAITING_HUMAN`) + checkpoint. | **`human + cap`** — Require explicit human approval, blast-radius cap, and pre-action verification. |

## 2. Unknown Classification Invariant
- If either **Reversibility** or **Visibility** is `unknown`, apply **`default-deny`** (block execution and escalate to human classification).
- Aligns with Gate-0 Rule 36: `TWO_WAY_DOOR` decisions proceed autonomously; `ONE_WAY_DOOR` mutations halt at `WAITING_HUMAN`.

## 3. Pre-Action Gate Integration
- Pair with `GROUND` `Check-Before-Act` (`allow` / `hold_and_review` / `block`) so even `auto` actions verify data preconditions before mutating state.
