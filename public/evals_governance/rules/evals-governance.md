---
type: Reference
title: Evals Governance Policy Rule
description: Mandatory independent verification (author != verifier), holdout SHA-256 integrity, canary z-score bounds, and Goodhart ceiling gates.
trigger: model_decision
globs: "**/evals/**/*, **/benchmarks/**/*, **/tests/**/*.py"
status: draft
generated: { by: "agent:w4-packs-gov", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
tags: [evals-governance, policy, rule]
---

# Evals Governance Policy Rule

Enforce independent verification, holdout immutability, and canary drift gates through `tqr-domain-evals-governance`.

Self-review hides blind spots and undermines benchmark credibility. Instead, require cryptographic holdout integrity and independent sign-off on every release.

## Mandatory Invariants

1. **Strict Actor Separation:** Keep `author_id != verifier_id` across every evaluation receipt.
2. **Holdout SHA-256 Integrity:** Verify `integrity_verified == true` and `tampered == false` before citing holdout pass rates.
3. **Canary Z-Score Bound:** Investigate every metric exceeding `|z_score| >= 2.5` before shipping.
4. **Goodhart Ceiling:** Block releases whenever `proxy_score - holdout_score` exceeds `max_divergence`.
5. **Hook Ceiling:** Keep every host skill and rule file at or below `8000` characters.
