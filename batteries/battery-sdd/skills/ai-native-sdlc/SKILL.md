---
type: Skill
name: ai-native-sdlc
title: "Ai Native Sdlc"
description: "AI-Native Software Development Life Cycle (SDLC) playbook based on Anthropic's paradigm and Level-2 harness engineering. Enforces the 6-phase artifact loop (intent.md -> spec.md -> plan.md -> test-locked build -> gated deploy -> maintain loop)."
status: draft
tags: [tqr, skill, battery-sdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# AI-Native SDLC Playbook (Anthropic & L2 Harness Synthesis)

In AI-Native development, build time has collapsed from weeks to minutes, but governance, reviews, and handoffs remain bottlenecks.
This skill aligns engineering workflows with the AI-Native SDLC paradigm: **documents in git are the API between humans and AI agents**.

```mermaid
flowchart TD
    A["1. PLAN<br/>intent.md (User Pain & Outcome)"] --> B["2. DESIGN<br/>spec.md (Policy Binds at Write-Time)"]
    B --> C["3. BUILD<br/>plan.md (Review the Plan, Not the Code)"]
    C --> D["4. TEST<br/>Test-Locked Reproduction & Verification"]
    D --> E["5. DEPLOY<br/>Gated Promotion (AI Walks Up to Gate)"]
    E --> F["6. MAINTAIN<br/>1σ/2σ/3σ Graduated Watchdogs & Rollbacks"]
    F -->|Postmortem / New Incident| A
```

---

## 1. Plan: Start with `intent.md`

Every non-trivial initiative begins with an `intent.md` draft:
* **Problem:** What user friction or system breakdown is occurring?
* **Proposed Outcome:** What observable result proves success?
* **Affected Users & Systems:** Boundaries and blast radius.
* **Constraints:** Security, privacy (Zero PII), budget, zero server mutation.
* **Open Questions:** Explicit list of ambiguities to resolve before design.

> **Role Shift:** Humans focus on intent and risk; AI shapes and clarifies the document.

---

## 2. Design: Policy Binds at Write Time (`spec.md`)

* Prototype and requirements design collapse into a single session.
* Architectural rules, compliance, and security invariants (e.g. CWE-79 DOM escaping, CWE-78 zero shell=True) bind **at write-time** through skills.
* Conflicting requirements are surfaced immediately as risks before code is written.

---

## 3. Build: Review the Plan, Not the Code (`plan.md`)

* **Strict Bar:** An engineer who never sat in on the discussion could implement the change from `plan.md` alone.
* Specify:
  1. Exact files to touch.
  2. Ordering of edits.
  3. Edge cases and failure modes.
  4. Exact verification commands to prove completeness.
* Once the plan is approved, implementation executes deterministically in one pass.

---

## 4. Test: The AI Checks Itself First (Test-Locking Discipline)

* **Done = Implementation + Evidence:** Never claim completion without test execution and observable proof.
* **Bug-Fix Discipline:**
  1. Reproduce the bug as a **failing test** first.
  2. Commit or lock the test file (so the agent cannot rewrite or weaken the assertion).
  3. Implement the fix until the locked test passes green.
* **Config Regression Suite:** Eval suites test agent prompts, skills, and hooks against historical test cases to prevent harness drift.

---

## 5. Deploy: Gated Promotion

* **Principle:** The agent walks up to the production gate — it does NOT walk through.
* **Two Human Judgment Questions:**
  1. *Is this change what the plan called for?*
  2. *Is the risk acceptable?*
* Automated promotion across dev/staging; hard cryptographic/manual gates for production.

---

## 6. Maintain: Graduated Authority Loop

Deterministic watchdogs trigger AI diagnosis with strictly tiered permissions:
* **1σ Deviation:** Passive logging and telemetry capture.
* **2σ Deviation:** Read-only diagnosis and root-cause analysis (Zero Mutation).
* **3σ Incident:** Automated rollback trigger (best-rehearsed path) and draft PR creation.
* Incident postmortems feed directly into a fresh `intent.md`, closing the loop.

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TQRClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run ai-native-sdlc`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
