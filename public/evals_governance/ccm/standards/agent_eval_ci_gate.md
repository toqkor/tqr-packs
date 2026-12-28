---
type: Standard
title: "Agent Evaluation & CI Gate Standard (pass^k, Cohen's Kappa)"
description: "Defines 6-part evaluation rubrics, pass^k reliability, Cohen's kappa judge calibration, OTel production sampling, and the 20-50 task CI eval gate."
tags: [evals, ci-gate, pass-k, cohens-kappa, otel, governance]
status: stable
generated: { by: "corp-vp-knowledge-editorial_corpus", at: "2026-12-12T22:30:00Z" }
verified: [{ by: "process:sdd-track4", at: "2026-12-12T22:30:00Z" }]
stale_after: "2027-06-12"
x-tqr-domains: ["evals_governance"]
---

# Agent Evaluation & CI Gate Standard

## 1. Core Reliability Metrics
- **`pass@k` (Capability):** Probability that at least one of $k$ independent runs succeeds. Measures peak capability.
- **`pass^k` (Consistency):** Probability that **all** $k$ independent runs succeed. Production agent gates MUST report `pass^k` alongside `pass@k` to expose flaky reasoning or tool nondeterminism.

## 2. Six-Part Evaluation Rubric
Every eval case in `okf/schemas/eval-suite.schema.json` MUST specify:
1. **Task:** Unambiguous user/agent objective (`id: gp-<N>`).
2. **Input & Context:** Fixture state, workspace snapshot, and allowed tools.
3. **Expected Behaviour:** Deterministic assertions (`expect_route`, `expect_behaviour`).
4. **Forbidden Behaviour:** Explicit negative assertions (`forbid_route`, `forbid_behaviour`, zero credential/localhost leaks).
5. **Grader / Oracle:** Deterministic code/AST/schema check first; calibrated judge only for open-ended semantics.
6. **Pass Threshold:** Required `pass^k` floor and latency/token budget.

## 3. Judge Calibration & Production Sampling
- **Cohen's Kappa ($\kappa$):** Automated judges MUST be calibrated against human-labeled golden sets:
  - Standard workflows: $\kappa \ge 0.60$.
  - High-risk / irreversible / security-gated workflows: $\kappa \ge 0.80$.
- **OTel Production Sampling:** Sample **1–10%** of live agent traces via OpenTelemetry to convert production regressions into new CI eval fixtures.

## 4. CI Eval Gate (`20–50` Tasks)
- Any modification to `rules/`, `skills/*/SKILL.md`, or `hooks.json` MUST pass a **20–50 task** CI eval suite before merge.
- Suites MUST include must-fail negative cases proving forbidden actions are blocked.
