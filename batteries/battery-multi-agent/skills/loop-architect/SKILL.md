---
type: Skill
name: loop-architect
title: "Loop Architect"
description: "Design well-structured agent loops with best-practice coaching and cross-model review gates before you run them. Use when the user wants to design, build, or set up an agent loop, iterative agent workflow, self-review loop, LLM-as-judge loop, multi-model council, reviewer/judge g"
status: draft
tags: [tqr, skill, battery-multi-agent]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Loop Architect

A loop design coach and verification architect for TQR and Antigravity agents. Interviews you, critiques your design against built-in best-practice rubrics, wires in cross-model reviewers or judges, shows the loop flow preview, and writes portable artifacts you can run immediately or schedule via TQR harness.

---

## 🧭 Why This Exists

TQR and Antigravity provide execution primitives (`/goal`, `manage_task`, `omega_continuous_loop.py`, `concurrency_gate.py`). These **execute** loops. **Loop Architect** helps you **design** loops worth executing — with a refined goal, typed verification, cross-model adversarial gates, and explicit 5-Whys circuit breakers.

| Dimension | `/goal` / Ad-hoc Loop | Subagent Pipeline | **Loop Architect** |
| :--- | :--- | :--- | :--- |
| **Layer** | Execution | Execution | **Design & Harness Pre-flight** |
| **Goal Coaching** | No | No | **Yes (Outcome, Scope, Invariants)** |
| **Verification** | Self-reported | Output review | **Typed (Programmatic + Judge + Human)** |
| **Reviewer Model** | Same model | Configurable | **Adversarial / Cross-Model Council** |
| **Termination Guards** | Step limit only | Manual kill | **Anti-wandering circuit breaker + Pareto** |
| **Artifacts** | Raw transcript | Transient logs | **`loop.yaml` + closable verification tasks** |

---

## 🔄 7-Stage Architectural Workflow

1. **Stage 1 — Goal Refinement:**
   - Probe: Outcome, scope, boundary constraints, and non-negotiables.
   - Critique: Reject vague instructions ("refactor code", "test thoroughly"). Push towards closable definitions of done (e.g. "pass pytest suite with 0 regressions, exit code 0").

2. **Stage 2 — Typed Verification Criteria:**
   - Hierarchy of verification:
     1. *Programmatic Checks:* Exit codes, linter runs, unit tests, regex matchers.
     2. *LLM-as-a-Judge Rubrics:* Structured consensus scorecards (`consensus_rubric.py`).
     3. *Human Signoff:* Interactive prompt checkpoint (`ask_question`).

3. **Stage 3 — Host Model & Execution Boundary:**
   - Define context memory boundaries and token budget.
   - Workspace isolation: `Workspace: "branch"` or hermetic WSL container sandbox.

4. **Stage 4 — Reviewer / Judge Council:**
   - Separate **Reviewers** (generate critique and suggestions) from **Judges** (make binary pass/fail determinations).
   - Use cross-model evaluation (e.g. Gemini Pro judge for Flash generation, or Claude Code reviewer) to eliminate self-preference bias.

5. **Stage 5 — Control & Circuit Breakers:**
   - Wire in TQR 5-Whys circuit breaker: stop immediately after 3 non-progress iterations.
   - Max iterations bound and timeout.

6. **Stage 6 — Flow Preview:**
   - Render ASCII or Mermaid workflow diagram illustrating stages, feedback branches, and termination conditions.

7. **Stage 7 — Artifact Emission:**
   - Emit `artifacts/<scope>/loop.yaml` containing the declarative configuration.
   - Emit execution script or harness trigger.

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TQRClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run loop-architect`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
