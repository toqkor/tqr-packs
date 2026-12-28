---
type: Reference
title: Linguistics Governance Rule
description: Mandatory English ASCII orthography, CNL/ASD-STE100 sentence clarity, and Markov terminology-drift gates for public documentation.
trigger: model_decision
globs: "**/*.md, **/*.txt, docs/**/*.md"
status: draft
generated: { by: "agent:w4-packs-gov", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
tags: [linguistics, orthography, governance, rule]
---

# Linguistics Governance Rule

Enforce 100% English ASCII orthography, CNL clarity, and Markov terminology stability through `tqr-domain-linguistics`.

Typographic inconsistencies and unmanaged term drift erode specification precision across repositories. Instead, gate every public document with deterministic linguistic rules.

## Mandatory Invariants

1. **100% English ASCII Surface:** Keep public prose free of non-ASCII punctuation, em-dashes, and non-English scripts.
2. **Zero Orthography Findings:** Resolve every `ORTHO-001` through `ORTHO-006` finding before release.
3. **CNL Active Voice:** Keep procedural sentences within `20` words and `passive_voice_hits == 0`.
4. **Terminology Drift Ceiling:** Review any revision whose bigram `js_divergence` reaches `0.35` or higher.
5. **Hook Ceiling:** Keep every host skill and rule file at or below `8000` characters.
