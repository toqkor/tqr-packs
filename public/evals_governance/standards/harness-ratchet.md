---
type: Standard
title: "Permanent Harness Error Ratchet Standard (Evals Mirror)"
description: "Evals-wing mirror of the error-ratchet standard converting diagnosed evaluation failures into permanent deterministic regression checks."
tags: [tqr, evals-governance, standard, ratchet, regression]
status: draft
generated: { by: "agent:w11-pub-corpora-a", at: "2026-12-25T12:45:00Z" }
verified: []
stale_after: "2027-06-25"
x-tqr-ccm-layer: standards
---

# Permanent Harness Error Ratchet Standard (Evals Mirror)

## Ratchet Rules

1. Every production or canary regression produces a deterministic test case or invariant check before the incident closes.
2. Confirm the new regression test fails on the defective snapshot and passes on the remediated code.
3. Never delete or relax an active regression floor without an approved One-Way Door ADR.
