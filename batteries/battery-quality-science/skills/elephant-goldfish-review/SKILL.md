---
type: Skill
name: elephant-goldfish-review
title: "Elephant Goldfish Review"
description: "Enforce Elephant Builder vs Goldfish Reviewer cold specs, 5-arm ablation minimalism, >= 80 confidence PR gates, and durable always-on loops. Do NOT trigger when making trivial one-file typo fixes."
status: draft
tags: [tqr, skill, battery-quality-science]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Elephant-Goldfish Review & Lean Execution

Use this skill for design-driven engineering, PR gates, and always-on agent loops.
Keep specs clear before coding and reject unmeasured complexity.

## Rule 1: Elephant Builder vs Goldfish Reviewer

Separate the context-rich builder from the stateless reviewer.
The Elephant session holds full architectural context and follows a strict No-Code rule during design.
Once a codebase exceeds 15k LOC, run a zero-context Goldfish review before implementation.
Run the three-step cold validation sequence in fresh stateless sessions.

1. **Comprehension Check:** A cold Goldfish reads the design doc and restates the architecture and intent. If the summary misses key behavior, refine the spec first.
2. **Antagonistic Review:** Skeptical Goldfish reviewers probe the spec for edge cases, hidden dependencies, and logic gaps. Send all critique back to the Elephant for resolution.
3. **Implementation Readiness Check:** A final Goldfish verifies exact file paths, data structures, and function signatures before coding starts.

## Rule 2: Refusal to Over-Engineer (5-Arm Ablation Proof)

Write the minimum complete code and reject speculative abstractions.
Follow the implementation ladder in strict order and stop at the first working rung.
Pick nothing, existing code, stdlib, platform primitive, installed package, one expression, or new code.
Do not add abstract base classes with one subclass or factories for one type.
Keep only mechanisms proven by 5-arm ablation: the ladder, the check nudge, the critic, and never-cut guards.
Never cut input validation, data-loss protection, security checks, accessibility, or explicit user requirements.

## Rule 3: High-Confidence PR Gate (`>= 80`)

Score every review finding from 0 to 100 based on verified code evidence.
Report only findings with confidence `>= 80` to eliminate noisy false positives.
Verify every reported bug against the actual diff and call chain before posting.

## Rule 4: Durable Always-On Loop

Run persistent agents through four decoupled, crash-safe components.

1. **Event Inbox:** Acknowledge incoming events fast and process one item at a time. Move items from `inbox/pending/` to `inbox/done/` only after completion. Deduplicate retries after crashes.
2. **External Timers:** Store scheduled wake-ups in a dedicated persistent timer table separate from the inbox. Do not rely on ephemeral session timers that expire on restart.
3. **Memory & Permissions:** Enforce explicit permission tiers for autonomous actions, human-approval actions, and blocked actions.
4. **Paced Outbox:** Batch outbound updates and suppress duplicate alerts so humans receive actionable summaries without noise.

## Verification Checklist

1. Confirm zero-context 3-step Goldfish pass on specs for codebases over 15k LOC.
2. Confirm solution uses the lowest valid ladder rung and no unverified scaffolding.
3. Filter PR review comments to confidence `>= 80`.
4. Confirm inbox durability, external timers, and paced outbox delivery on daemon tasks.

## AI-Era Code Review Gates (T3.1–T3.7)

Enforce machine-checked gates in `tqr.review` (`domains/coding/standards/ai_era_code_review.md`):
- **Diff Slice Ceiling (T3.1):** Keep each PR/slice `<= 700` non-test LOC (`estimate_pre_impl_loc`, `check_diff_slice_gate`).
- **AST & Blast-Radius Gate (T3.2, T3.7):** Run `check_ast_semantic_invariants` to catch hallucinated imports/symbols, signature breaks, dead `ABC` abstractions (`<= 1` subclass), and `SQLiteCodeGraph` multi-hop blast radius.
- **Undo-the-Fix & Scope Audit (T3.3):** Prove new tests fail when the fix is reverted (`verify_undo_fix_witness`) and audit diffs for unasked files or loosened assertions (`audit_unasked_scope`).
