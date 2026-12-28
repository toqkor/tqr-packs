---
type: Skill
name: pstack-skill
title: "Pstack Skill"
description: "Rigorous engineering orchestrator ported from Lauren Tan''s pstack (poteto-mode): reads your task, picks one of 23 playbooks (bug fix, feature, refactoring, perf, investigation, prototype, babysit, shipping, autonomous run, orchestrate, and more), routes to bundled procedures, an"
status: draft
tags: [tqr, skill, battery-multi-agent]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Pstack — High-Rigor Engineering Orchestrator

An orchestrator for high-rigor engineering work, distilled from Lauren Tan's pstack architecture. It transforms the AI agent into a disciplined engineering team: **deep before fast, evidence before claims, small verified units before big bets.**

---

## 🎯 Core Operating Policy: Evidence Over Claims

1. **Claiming work is complete without verification is dishonesty.** Every change must have closable proof: terminal output, exit code 0, test pass, or receipt.
2. **Scientific Debugging:** When investigating bugs, never try random fixes. Formulate a testable hypothesis, design a minimal probe to isolate the cause, prove the failure, patch, and verify the fix.
3. **Model the Domain First:** Before writing domain logic, define data types, invariants, and schemas.
4. **Throwaway Probing:** If an approach's feasibility can be tested with a 5-line script, run the experiment instead of guessing or asking the user hypothetical questions.

---

## 📚 23 Core Playbooks Index

1. **Bug Fix:** Reproduce → Isolate → Minimal failing test → Surgical patch → Verify regression-free.
2. **Feature:** SDD spec (`spec.md`) → Phased plan (`plan.md`) → Task list (`tasks.md`) → Implement → Attest.
3. **Refactoring:** Invariant verification → Automated tests pre-check → Semantic preserve transform → Test check.
4. **Performance:** Profile first (`cProfile` / benchmark) → Identify hotspot → Optimize algorithm/IO → Profile after.
5. **Investigation:** Bounded search → Log analysis → Root cause identification (5-Whys).
6. **Prototype:** Rapid disposable spike to answer a technical question; throw away and implement cleanly.
7. **Adversarial Review:** Multi-agent critique with red-teaming perspective before merge/ship.
8. **Shipping / Release:** Changelog update (`keep-a-changelog`) → Version bump → Clean git commit.

---

## ⚡ Execution Invariants in TQR

* **Non-Negotiable:** Begin nontrivial multi-step engineering with an explicit checklist.
* **Degradation Contract:** Never skip verification because a specific tool is missing — downgrade the execution mechanism, never the rigor.
* **Batch Over Probing:** Write single deterministic verification scripts instead of micro-probing command chains.

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TQRClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run pstack-skill`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
