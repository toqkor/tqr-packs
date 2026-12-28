---
type: Skill
title: Coding Host Asset Skill
name: coding
description: Measure Python and Rust AST complexity, compute CRAP risk scores, guard refactorings, and query cs-lexicon.
status: draft
tags: [coding, ast, crap, lexicon, host-asset]
generated: { by: "agent:w4-packs-eng", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
---

# Coding Host Skill

Run `coding_ast_metrics` and `tqr cs-lexicon` during implementation and code review.

## Checklist

1. Keep cyclomatic complexity `<= 10` and CRAP score `<= 15.0` on core functions.
2. Eliminate `MUTABLE_DEFAULT_ARG`, `BARE_EXCEPT`, and `UNSAFE_BLOCK` findings before merge.
3. Verify `check_refactoring_safety()` returns `safe: true` on refactoring slices.

Read [../../docs/SPECIFICATION.md](../../docs/SPECIFICATION.md) for formulas and thresholds.
