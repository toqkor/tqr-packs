---
type: Skill
title: battery-doc-publishing
description: Classify Diataxis registers, audit dialectical ADR rubrics, lint ASD-STE100 active-voice prose, and run battery_doc_publication_flow under harness-pack/v1.1.
tags: [tqr, battery, documentation, diataxis, adr, ste100]
status: draft
generated: { by: "agent:harness-builder", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
name: battery-doc-publishing
license: MIT
---

# `battery-doc-publishing` Operational Skill

Run `battery-doc-publishing` before publishing pack READMEs, reference guides, or Architecture Decision Records so every document preserves clear register isolation and active-voice prose.

## When to Use

* Classifying Markdown documents into `tutorial`, `howto`, `reference`, or `explanation`.
* Scoring dialectical ADRs across Status, Context, Alternatives, Trade-offs, Decision, and Consequences.
* Linting technical drafts for passive voice, em-dashes, cliché filler, heading jumps, and unapproved ASD-STE100 words.

## When Not to Use

* Auditing non-English poetry or creative prose where ASD-STE100 procedural word limits do not apply.

## Ordered Procedure

1. Call `battery_doc_publish_check` with `text`, optional `expected_register`, and `require_adr`.
2. Review `diataxis.register`, `prose_lint.findings`, and `adr_rubric.missing_sections`.
3. Rewrite flagged passive constructions into active voice, remove em-dashes, and supply missing ADR sections.
4. Confirm `workflows/pack_doc_publication_flow.yaml` parses cleanly and host assets stay at or under `8000` characters.

## Quality Gate Thresholds

| Check | Requirement | Fix on Failure |
| :--- | :--- | :--- |
| **Diataxis Register** | Matches `expected_register` when specified | Separate tutorials, how-tos, specs, and rationale |
| **ASD-STE100 Lint** | Zero critical, high, or medium findings and score `>= 80.0` | Rewrite passive voice, remove filler and em-dashes |
| **ADR Rubric** | All 6 dialectical sections present (`100.0`) | Add missing Status, Alternatives, or Trade-offs |
| **Workflow Spec** | Valid `battery_doc_publication_flow` YAML waves | Verify `waves` DAG order and write sets |

## Verification Command

```bash
python3 examples/01_minimal_fixture.py
pytest -q tests/test_battery.py
```
