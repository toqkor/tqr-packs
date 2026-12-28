---
type: Reference
title: "Classic TDD & Systematic Debugging Runbook"
description: "Operational runbook for Red -> Minimal Green -> AST/CRAP Refactor cycles and Zeller scientific delta debugging."
tags: [tqr, coding, runbook, tdd, debugging, crap]
status: draft
generated: { by: "agent:w11-pub-corpora-a", at: "2026-12-25T12:35:00Z" }
verified: []
stale_after: "2027-06-25"
x-tqr-ccm-layer: runbook
---

# Classic TDD & Systematic Debugging Runbook

## Cycle 1 — Classic TDD (`Red -> Minimal Green -> Refactor`)

1. **Red:** Author a failing test in `tests/` capturing both nominal behavior and unhappy-path boundaries (`None`/empty, invalid types, missing I/O).
2. **Minimal Green:** Write the smallest clean implementation satisfying the failing test without mocking the SUT.
3. **Refactor:** Run `tqr coding analyze <file.py> --json` and `tqr coding refactor-check <before> <after> --json` to confirm `CC <= 10`, `CRAP <= 15`, and preserved signatures.

## Cycle 2 — Scientific Debugging

1. Inspect the terminal traceback line first and trace backward to the root invariant violation.
2. List `>= 3` ranked hypotheses before editing any source file.
3. Reduce the failing input to a 1-minimal reproduction (`ddmin`) and lock it as a permanent regression test.
4. If `3` consecutive edit cycles fail without new diagnostic evidence, trip the 5-Whys Breaker and reassess the specification.
