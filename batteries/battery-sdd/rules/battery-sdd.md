---
type: Rule
title: Spec-Driven Development and EARS Gate Rule
description: Enforce 5-ON/4-OFF Spec-Driven Development gating and ISO-29148 EARS acceptance criteria before non-trivial implementation edits.
trigger: model_decision
globs: "specs/**/*.md, **/spec.md, **/plan.md, **/tasks.md, **/SKILL.md"
status: draft
tags: [rule, battery, sdd, ears, iso-29148]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Spec-Driven Development and EARS Gate (`battery-sdd`)

1. **Enforce 5-ON Spec Gating:** Author `spec.md`, `plan.md`, and `tasks.md` before coding whenever a task introduces a new feature, changes a public API, alters a schema, modifies a security boundary, or refactors multiple files.
2. **Allow 4-OFF Fast-Track Strictly on Low-Risk Edits:** Bypass full spec drafting only when a change touches solely typos, comments, formatting, or single-line logs with zero 5-ON triggers.
3. **Require ISO-29148 EARS Criteria:** Express every testable requirement as `THE <system> SHALL <action>` optionally prefixed by `WHEN`, `WHILE`, `WHERE`, or `IF ... THEN`.
4. **Eliminate Vague Modals:** Replace `should`, `may`, and `might` with testable `SHALL` statements and explicit failure responses.
5. **Respect the 8000-Character Ceiling:** Keep host rule payloads and SDD summaries concise so hook envelopes stay at or below `8000` characters.
