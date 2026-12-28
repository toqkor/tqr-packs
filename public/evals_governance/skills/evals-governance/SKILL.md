---
type: Skill
title: Evals Governance Host Skill
name: evals-governance
description: Run sealed holdout SHA-256 verification, canary drift checks, and Goodhart/AI risk-tier audits via evals_audit and evals_canary_check.
license: MIT
status: draft
generated: { by: "agent:w4-packs-gov", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
tags: [evals-governance, mcp, skill]
---

# Evals Governance Host Skill

Run `evals_audit` and `evals_canary_check` before promoting any prompt, agent workflow, or model configuration to production.

Unverified benchmarks invite silent proxy overfitting. Therefore, verify holdout digests, canary z-scores, and actor separation together before approving changes.

## Steps

1. Run `evals_audit` with holdout `cases`, expected SHA-256 digest, distinct `author_id` and `verifier_id`, and proxy versus holdout scores.
2. Run `evals_canary_check` with baseline mean, positive standard deviation, and live observed metric.
3. Halt deployment if `tampered`, `goodhart_gaming_detected`, or `drift_detected` evaluates to `true`.
4. Escalate `high` risk tiers for human oversight and reject `unacceptable` tiers outright.
