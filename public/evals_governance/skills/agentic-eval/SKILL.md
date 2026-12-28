---
type: Skill
name: agentic-eval
title: "Agentic Eval"
description: "Rubric-based Generate -> Evaluate -> Critique -> Refine self-improvement and LLM-as-judge evaluation patterns for quality-critical outputs."
status: draft
tags: [tqr, skill, evals-governance]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Agentic Evaluation & Refinement Loop

Moves quality-critical generation beyond single-shot output using a bounded **Generate → Evaluate → Critique → Refine** loop integrated with `tqr.harness` and `harness/evals/golden-path.yaml`.

## Protocol

1. **Generate:** Produce initial candidate output against explicit acceptance criteria.
2. **Evaluate:** Score against deterministic checks (tests, linters, schemas via `tqr.harness.schema_validator`) plus rubric dimensions (`correctness`, `completeness`, `safety`, `conciseness`).
3. **Critique:** List concrete, line-referenced defects; abstain (`epistemic_abstention`) when evidence is missing.
4. **Refine (Max 3 iterations):** Fix all defects in one pass; stop when all deterministic gates pass (5-Whys circuit breaker if 3 iterations fail to converge).
