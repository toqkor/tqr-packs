---
type: Skill
name: battery-sdd
title: SDD and ISO-29148 EARS Host Skill
description: Enforce Spec-Driven Development 5-ON/4-OFF gates and validate ISO-29148 EARS acceptance criteria before coding.
tags: [tqr, battery, sdd, ears]
status: draft
generated: { by: "agent:w4-batteries-a", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
pack_protocol: harness-pack/v1.1
---

# Battery SDD Host Skill

Run this workflow before implementing non-trivial changes.

## Steps

1. Call `battery_sdd_validate_ears` with `change_profile` to check the 5-ON / 4-OFF SDD gate.
2. When `sdd_required` returns `true`, generate `spec.md`, `plan.md`, and `tasks.md` using `template: "spec" | "plan" | "tasks"`.
3. Write each acceptance requirement in ISO-29148 EARS syntax (`WHEN/WHILE/WHERE/IF ... THE SYSTEM SHALL ...`).
4. Pass all criteria lines to `battery_sdd_validate_ears` and resolve every diagnostic before coding begins.

## Guardrails

- Reject requirements containing ambiguous words (`should`, `might`, `probably`, `etc.`).
- Keep `spec.md` concise and traceable to automated test cases.
- Pair every implementation pass with an independent verifier (`author != verifier`).
