---
type: Reference
title: Eloquence Governance Rule
description: Mandatory prose clarity, active voice, anti-AI-slop, ASD-STE100, and QUIPU witness receipt gates for public documentation.
trigger: model_decision
globs: "**/*.md, docs/**/*.md"
status: draft
generated: { by: "agent:w4-packs-gov", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
tags: [eloquence, governance, rule]
---

# Eloquence Governance Rule

Enforce deterministic clarity and anti-slop standards across public documentation through `tqr-domain-eloquence`.

Unedited prose weakens trust in technical specifications. Instead, require passing scores and verifiable receipts on every published Markdown file.

## Mandatory Invariants

1. **Minimum Score:** Reach `score >= 80.0` with `passed == true` on every public Markdown document.
2. **Zero Passive Voice:** Keep `passive_voice_hits == 0` across prose sections.
3. **Zero AI Slop and Zero Em-Dashes:** Keep all 21 slop categories and `em_dashes` at `0`.
4. **QUIPU Witness Receipt:** Record `quipu_receipt.knot_id` and `sha256` during `eloquence_doc_publication_flow`.
5. **Hook Ceiling:** Keep every host asset at or below `8000` characters.
6. **Verbatim Citation Title Integrity:** Never alter published paper, book, or statute titles to evade passive-voice checks. Wrap verbatim cited titles in inline code backticks so bibliographic metadata stays exact.
