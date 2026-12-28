---
type: Reference
title: "5-Layer Architecture and Strategic Decision ADR Template"
description: "Canonical 5-layer (L1-L5) First-Principles Decision ADR template with Door Type, Ergodic Zero-Ruin screen, MCDA weights, and Kill-Criteria."
tags: [tqr, decision-making, adr, template, rationale, kill-criteria]
status: draft
generated: { by: "agent:w11-pub-corpora-b", at: "2026-12-25T12:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Decision ADR Template (5-Layer First-Principles Rationale)

- **ADR ID:** `ADR-YYYY-NNN`
- **Door Type:** `TWO_WAY_DOOR` | `ONE_WAY_DOOR`
- **Cynefin Context:** `Clear` | `Complicated` | `Complex` | `Chaotic`
- **Status:** `proposed` (`verified: []` until independent review)

## L1 - Context, Problem Statement & Invariants

State the problem, hard constraints, affected stakeholders, and measurable objective.

## L2 - First-Principles Mechanism & Causal Model (`do(X)`)

Explain the underlying causal mechanism, key assumptions, outside-view base rates, and `BATNA`.

## L3 - Alternatives, Ergodic Zero-Ruin Filter & MCDA Scoring

Compare at least three options (including Status Quo / Do Nothing), confirm zero-ruin compliance (`A01`), and record paired TOPSIS/VIKOR rankings plus Dung grounded argumentation receipts.

## L4 - Trade-Offs, Pre-Mortem & Kill-Criteria

Assume catastrophic failure 12 months out (Klein Pre-Mortem) and list top failure modes:

- **Kill-Switch 1:** Objective metric threshold and automatic rollback action.
- **Kill-Switch 2:** Reconsider trigger and escalation owner (`WAITING_HUMAN` for `ONE_WAY_DOOR`).

## L5 - Verification Receipt & Brier Forecast Log

Record numerical predictions (`p in [0.01, 0.99]`), SHA-256 receipts from `tqr decision`, and independent verifier sign-off criteria.
