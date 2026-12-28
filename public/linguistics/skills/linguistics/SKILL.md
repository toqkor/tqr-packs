---
type: Skill
title: Linguistics Host Skill
name: linguistics
description: Run English orthography, ASCII typography, CNL sentence bounds, and Markov terminology-drift checks via linguistics_check and linguistics_drift.
license: MIT
status: draft
generated: { by: "agent:w4-packs-gov", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
tags: [linguistics, orthography, cnl, mcp, skill]
---

# Linguistics Host Skill

Invoke `linguistics_check` and `linguistics_drift` before publishing technical guides, schemas, or glossaries.

Small punctuation inconsistencies and creeping synonym drift confuse downstream parsers and readers. Therefore, enforce deterministic orthography rules and bigram stability on every documentation update.

## Steps

1. Run `linguistics_check` (or `tqr orthography check --json`) on updated English documentation.
2. Run `tqr orthography cnl --max-words 20 --json` to enforce short active procedural instructions.
3. Compare updated specifications against baseline phrasing with `linguistics_drift`.
4. Fix all `ORTHO-001` through `ORTHO-006` findings before committing.
