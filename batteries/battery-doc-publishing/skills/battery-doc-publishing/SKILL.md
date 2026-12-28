---
type: Skill
title: battery-doc-publishing-host-skill
description: Host skill guiding AI agents to run Diataxis classification, ADR rubric checks, and ASD-STE100 active-voice prose audits before publication.
tags: [tqr, battery, documentation, host-skill]
status: draft
generated: { by: "agent:harness-builder", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
name: battery-doc-publishing
license: MIT
---

# Host Skill: `battery-doc-publishing`

Audit every public Markdown file through `battery_doc_publish_check` before release, because mixed Diataxis quadrants and passive prose reduce operator comprehension.

## Mandatory Steps

1. Classify each Markdown draft with `classify_diataxis_register()` and isolate tutorials, how-tos, references, and explanations.
2. Run `lint_technical_prose()` and resolve every passive voice, em-dash, heading jump, and cliché filler finding.
3. Run `check_adr_rubric()` with `require_adr=True` on every Architecture Decision Record until all six dialectical sections pass.
4. Keep every host skill and rule file at or below `8000` characters.

## Pass Gate

Ship documentation only when `evaluate_doc_publication(...)["passed"]` returns `true` and `pytest -q tests/test_battery.py` exits `0`.
