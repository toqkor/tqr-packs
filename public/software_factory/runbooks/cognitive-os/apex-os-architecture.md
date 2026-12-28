---
type: Runbook
title: "Runbook: APEX-OS Cognitive Architecture"
description: "The Four Pillars (The Spine), Cascade execution protocol, and core axioms."
tags: [cognitive-os, architecture, apex, cascade]
status: stable
generated: { by: "process:tqr-import-pipeline", at: "2026-10-20T07:40:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-10-20T07:40:00Z" }
stale_after: "2027-04-20"
ccm_layer: runbooks
domain: coding
subdomain: cognitive-os
tqr_version: "2026.10.20"
---

# APEX-OS: Autonomous Multi-Agent Cognitive Operating System & Engineering Framework

> **Specification & Runtime Standard for Frontier AI Agents**  
> **Release:** v1.0.0 (Universal Single-File Export)  
> **Architecture:** Context Cascade + Contract-Driven Execution + Deterministic Verification Harness + Zero-Dependency Runtime  
> **Execution Runtime:** Python 3.10+ Standard Library Only (Zero external packages, zero pip dependencies)  
> **Design Philosophy:** Ideal Final Result (IFR) — Maximum cognitive power, zero runtime bloat.

---

## 📑 Table of Contents
1. [Executive Summary & Core Architectural Axioms](#1-executive-summary--core-architectural-axioms)
2. [Root Router & The Cascade Protocol (L0 to L4 Execution)](#2-root-router--the-cascade-protocol-l0-to-l4-execution)
3. [Autonomous Decision-Making Core & Cognitive Reasoning Engines](#3-autonomous-decision-making-core--cognitive-reasoning-engines)
4. [Memory Hierarchy, Context Dynamics & Caching](#4-memory-hierarchy-context-dynamics--caching)
5. [Harness Infrastructure, Resilience & Safety Gates](#5-harness-infrastructure-resilience--safety-gates)
6. [Core Operational Skills & Protocols](#6-core-operational-skills--protocols)
7. [Complete Python Standard Library Harness Tooling (Production Code)](#7-complete-python-standard-library-harness-tooling-production-code)
8. [Zero-Leakage Attestation & Verification Certificate](#8-zero-leakage-attestation--verification-certificate)

---

## 1. Executive Summary & Core Architectural Axioms

APEX-OS is an industrial-grade, deterministic operating framework designed for autonomous AI agents, multi-agent swarms, and human-agent pair programming.

While common agent frameworks suffer from context degradation ("context rot"), non-deterministic tool looping, double-spend side effects, and brittle external dependencies, APEX-OS enforces mathematical rigor, transactional safety, and epistemic honesty across every turn.

### The Four Pillars (The Spine):
1. **Engineered Context:** Strict JIT (Just-In-Time) progressive disclosure prevents context bloat. Agents load only what is relevant to the active turn via the Cascade Protocol.
2. **Validated Contracts:** Every agent, subagent, skill, and domain exports a formal contract defining preconditions, postconditions, and blast-radius boundaries.
3. **Closable Verification:** Claiming completion without an explicit, machine-readable proof receipt (`[RECEIPT]`) is strictly prohibited.
4. **Measured Harness:** Automated sensors continuously audit token consumption, link integrity, cryptographic hash trees, and invariant defenses.

### Core Architectural Invariants:
- **Zero-Dependency Mandate (The IFR Principle):** The entire operating harness, validation sensors, state engines, and cryptographic verification suites operate exclusively using the **Python Standard Library**. No third-party pip dependencies, no server daemons, no external lock-in.
- **Negative Knowledge Registry:** Explicit anti-patterns (e.g. speculative destructive writes, runaway polling, tabular database abuse) are actively blocked at runtime before code execution.
- **Epistemic Abstention:** When an agent's confidence falls below calibrated certainty thresholds, it must explicitly abstain and request targeted clarification rather than confabulating.
- **Bernstein Concurrency Isolation:** Subtasks with independent read/write sets execute concurrently in isolated workspaces (`Workspace: "branch"`), guaranteeing zero race conditions and zero file collisions.

---

## 2. Root Router & The Cascade Protocol (L0 to L4 Execution)

The **Cascade Protocol** is the fundamental execution harness of APEX-OS. To prevent context saturation, the agent NEVER loads all instructions or codebase files at once. Every interaction resolves context through a 5-tier sequential funnel:

```
L0 Startup          Root Router & Safety Invariants (~/.agent-os/AGENTS.md)
                        │  (Token budget strictly < 2,000 tokens)
L1 Task Route       Domain Index Router (e.g. domains/decision_making/ccm/README.md)
                        │
L2 JIT Selection    Primary Active Skill OR Spec Artifact (artifacts/<scope>/)
                        │
L3 JIT Concept      Load specific standards, schemas, or contracts as directed
                        │
L4 Work & Verify    Targeted search → implementation → machine-receipt verification
```

### Root Router Specification:
```markdown
---
type: Reference
title: APEX-OS Root Router
description: L0 entry point for the APEX-OS framework, defining Cascade rule and registered domains.
tags: [apex, context-cascade, routing, ssot]
status: stable
generated: { by: "human:architect", at: "2026-09-06T08:48:00Z" }
verified:
  - { by: "human:architect", at: "2026-09-06T08:48:00Z" }
stale_after: "2027-03-06"
ccm_layer: root-router
apex_version: "1.0.0"
---

# APEX-OS Framework — Single Source of Truth (`~/.config/tqr`)

**Spine:** engineered context + validated spec + closable verification + measured harness.

---

## 🛡️ Mandatory Framework Policy
agent-runner CLI and all subagents MUST ALWAYS operate under the APEX-OS framework as a mandatory operating tool and harness for every turn and every task without exception.

---

## 🧭 The Cascade Rule (Execution Protocol)

To prevent context explosion and rule conflicts, the AI agent MUST NOT load all project files at once. Always resolve context sequentially:

```
L0 Startup          AGENTS.md / GEMINI.md + context-cascade/README.md
                        │
L1 Task Route       domains/<domain>/context-cascade/README.md (e.g. domains/core-system/context-cascade/README.md)
                        │
L2 JIT Selection    Primary skill (SKILL.md) OR active artifacts/<scope>/
                        │
L3 JIT Concept      Load specific standards, commands, or rules as directed
                        │
L4 Work & Verify    targeted search → implementation → verification
```

---

## 🔀 Registered Domains

| Domain | Index Router | Entry Point / Skill | Description |
| :--- | :--- | :--- | :--- |
| **coding** | [domains/coding/context-cascade/README.md](file://~/.agent-os/domains/coding/context-cascade/README.md) | `domains/coding/` | Software engineering, Python playbooks, security, refactoring, CI/CD. |
| **ideation** | [domains/ideation/context-cascade/README.md](file://~/.agent-os/domains/ideation/context-cascade/README.md) | `.ai/skills/cognitive-decision-architect/` | Systems invention, COGNITIVE-DECISION v45.0, IFR discovery, and Diamond Protocol synthesis. |
| **open-spec** | [open-spec/index.md](file://~/.agent-os/open-spec/index.md) | `.ai/skills/open-knowledge-format/` | Concept schemas, standard profile, and validation rules. |
| **artifacts** | [artifacts/README.md](file://~/.agent-os/artifacts/README.md) | `artifacts/<scope>/` | Active epic trackers, plans, specs, and status logs. |

---

## ✍️ Authoring & SDD Policy

*   **Layer Map:** Refer to [open-spec/index.md](file://~/.agent-os/open-spec/index.md) to check where new concepts should be placed.
*   **SDD Epics:** Active work lives in [artifacts/<scope>/](file://~/.agent-os/artifacts/README.md).
*   **Approval Checkpoint:** Approved `spec.md` + `plan.md` + `tasks.md` before implementation.

**Do not load playbooks, full ledgers, or command dumps at session start.**

## ⚡ Reasoning Effort & Model Guidelines (v1.1.27+)

*   **Startup & Routing (L0–L1):** Use `low` effort (`flash` model) to minimize latency and token usage.
*   **JIT Selection & Reference (L2–L3):** Use `default` effort.
*   **Implementation & Verification (L4):** Use `high` effort (`--effort high` or single-turn `/model <name> <prompt>`) for zero hallucination, strict schema validation, and test verification without disturbing session defaults.

---

## 🧩 Declarative Agent & Subagent Scoping (v1.1.27+)

Custom agents defined in Markdown declare scoped dependencies via frontmatter to eliminate context bloat:
*   `rules:` list of specific rule files required by the agent (prevents global rule pollution).
*   `agents:` list of explicit subagent dependencies (relative or absolute paths).
*   `inheritCustomizations: false` when a specialized worker must run isolated from ambient skills.
---

## ⚡ Concurrency & Parallel Subagents (v1.1.27+)

When subtasks are independent (disjoint read/write sets satisfying Bernstein conditions), invoke subagents **concurrently** in a single `invoke_subagent` batch call:
*   `Workspace: "inherit"` for read-only parallel research/analysis.
*   `Workspace: "branch"` for parallel code modifications to guarantee zero file collisions.
*   Run `harness/concurrency_gate.py` to verify conflict-free parallel partitioning.

```

---
