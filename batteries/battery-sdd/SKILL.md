---
type: Skill
name: battery-sdd
title: Battery SDD Operational Skill
description: Validate ISO-29148 EARS acceptance criteria, evaluate 5-ON/4-OFF Spec-Driven Development gates, and render spec.md, plan.md, and tasks.md templates via battery_sdd_validate_ears.
tags: [tqr, battery, sdd, ears, iso-29148]
status: draft
generated: { by: "agent:w4-batteries-a", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
pack_protocol: harness-pack/v1.1
license: MIT
---

# `battery-sdd` Operational Guide (`v2.0.0`)

Use `battery-sdd` before writing production code whenever a change modifies public APIs, schemas, security boundaries, new features, or multi-file modules.

## Core Capabilities

1. **ISO-29148 EARS Validation (`validate_ears_criterion`, `validate_ears_spec`):** Parses Ubiquitous, Event-Driven (`WHEN`), State-Driven (`WHILE`), Optional (`WHERE`), Unwanted (`IF ... THEN`), and Complex patterns. Rejects vague modals (`SHOULD`, `MAY`, `MIGHT`) when `SHALL` disappears.
2. **5-ON / 4-OFF SDD Gating (`evaluate_sdd_gate`):** Requires a written specification whenever any of five high-impact triggers (`new_feature`, `public_api_change`, `schema_migration`, `security_boundary`, `multi_file_refactor`) holds true. Grants a fast-track bypass only for pure 4-OFF maintenance edits (`typo_only`, `comment_only`, `format_only`, `single_line_log`).
3. **Deterministic SDD Blueprints (`render_sdd_template`):** Generates clean `spec.md`, `plan.md`, and `tasks.md` skeletons carrying EARS checklists and 5-layer rationale sections.

## Ordered Workflow

1. Evaluate change impact through `battery_sdd_validate_ears` with `change_profile`.
2. Draft `spec.md`, `plan.md`, and `tasks.md` whenever `sdd_required` returns `true`.
3. Validate every requirement line with `validate_ears_spec()` until `invalid_count` hits `0`.
4. Hand the approved specification to implementation and independent verification agents.

## Operational Invariants

- Never skip `spec.md` when any 5-ON trigger fires, even if a 4-OFF flag also appears.
- Write one testable action per EARS sentence using `THE <system> SHALL <action>`.
- Keep every skill and rule document strictly at or below `8000` characters.

Read [docs/REFERENCE_AND_TROUBLESHOOTING.md](docs/REFERENCE_AND_TROUBLESHOOTING.md) for full MCP input schemas and remediation tables.
