---
type: Reference
title: Decision Making Governance Rule
description: Mandatory conflict-free Dung grounded semantics, paired TOPSIS/VIKOR MCDA reporting, and ONE_WAY_DOOR halt gates.
trigger: model_decision
globs: "**/adr/**/*.md, **/decisions/**/*.md, **/spec.md, **/plan.md"
status: draft
generated: { by: "agent:w4-packs-gov", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
tags: [decision-making, governance, rule]
---

# Decision Making Governance Rule

Enforce deterministic adjudication and reversibility gating across all agent-assisted decisions using `tqr-domain-decision-making`.

High-impact actions create permanent damage if teams skip reversibility checks. Instead, classify every non-trivial change before executing mutations.

## Mandatory Invariants

1. **Conflict-Free Grounded Semantics:** Accept only arguments inside the unique Dung grounded fixed point (`conflict_free == true`).
2. **Paired MCDA Consensus:** Report both `topsis_closeness` and `vikor_q` when ranking options so reviewers detect high single-criterion regret.
3. **One-Way Door Halt:** Halt immediately at `WAITING_HUMAN` when `classify_door_reversibility()` returns `ONE_WAY_DOOR` (`requires_human_approval == true`).
4. **Hook Ceiling Compliance:** Keep every host rule and skill artifact at or below `8000` characters.
