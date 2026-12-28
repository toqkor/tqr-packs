---
type: Skill
title: Decision Making Host Skill
name: decision-making
description: Apply Dung grounded argumentation, TOPSIS and VIKOR multi-criteria scoring, and ONE_WAY_DOOR vs TWO_WAY_DOOR checks via the decision_making pack.
license: MIT
status: draft
generated: { by: "agent:w4-packs-gov", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
tags: [decision-making, mcp, skill]
---

# Decision Making Host Skill

Invoke `decision_adjudicate` and `decision_mcda_rank` before committing high-impact architectural or operational choices.

Informal consensus breaks down when multiple criteria conflict. Therefore, express objections as directed attack pairs and score alternatives quantitatively before choosing a path.

## Steps

1. List candidate claims in `arguments` and explicit counter-arguments as `[attacker, target]` pairs in `attacks`.
2. Run `decision_adjudicate` with optional `action`, `reversible`, `rollback_hours`, and `blast_radius` flags.
3. Score candidate designs with `decision_mcda_rank` using positive weights and explicit `benefit` or `cost` directions.
4. Pause for human approval whenever `door_type` returns `ONE_WAY_DOOR`.

## Constraints

* Keep every accepted extension strictly conflict-free.
* Record the returned `receipt_sha256` alongside the decision log.
