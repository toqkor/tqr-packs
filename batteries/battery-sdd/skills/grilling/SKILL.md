---
type: Skill
name: grilling
title: "Grilling"
description: "Interactive alignment and requirements elicitation interview protocol to resolve design ambiguity, edge cases, and architectural trade-offs before execution."
status: draft
tags: [tqr, skill, battery-sdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Grilling Interview Protocol

A structured requirements elicitation method that rigorously examines proposals, surfaces hidden edge cases, and aligns decisions prior to code implementation.

---

## 🎯 When to Use

- Before approving or finalizing an SDD specification (`spec.md` / `plan.md`).
- When user requirements are ambiguous, open-ended, or high-risk.
- To prevent wandering and 5-Whys circuit-breaker trips during execution.

---

## 📋 Interview Rules

1. **One Question at a Time:**
   - Never overwhelm the user with a barrage of 5-10 numbered questions in a wall of text.
   - Ask exactly **one** focused question resolving the most critical architectural decision.

2. **Always Provide a Recommended Default:**
   - Formulate options clearly.
   - Mark your recommendation with `(Recommended)` and provide a 1-sentence rationale based on existing codebase patterns.

3. **Check Code First:**
   - Do not ask questions that can be answered by reading the codebase or existing configuration files.
   - Cross-check user assumptions against actual code state; challenge contradictions directly and constructively.

4. **Depth-First Decision Walk:**
   - Walk down the dependency tree of decisions. Once Decision A is resolved, proceed to dependent Decision B.
   - Continue until all core ambiguities (data models, failure modes, rollback plan, verification criteria) are resolved.

5. **Formal Handoff:**
   - Once all key decisions are locked, output the finalized SDD summary into `artifacts/<scope>/spec.md` and request final confirmation to proceed to implementation.

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TQRClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run grilling`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
