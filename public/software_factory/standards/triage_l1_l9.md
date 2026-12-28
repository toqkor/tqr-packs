---
type: Reference
title: "L1-L9 Factory Floor, Deterministic Triage Tree & 3-Gate Backpressure"
description: "9-loop SDLC taxonomy, deterministic risk triage tree, 3-gate structural backpressure, and L2/L4/L5 context isolation."
tags: [tqr, software_factory, triage, l1-l9, backpressure, governance]
status: stable
generated: { by: "corp-cto-architect", at: "2026-12-12T22:55:00Z" }
verified:
  - { by: "corp-cto-architect", at: "2026-12-12T22:55:00Z" }
stale_after: "2027-06-12"
x-tqr-domains: ["software_factory", "coding"]
x-tqr-borrow-policy: "ideas_and_principles_only"
---

# L1–L9 Factory Floor & Deterministic Triage Tree

## 1. Nine-Loop Factory Floor (`L1–L9`)

| Loop | Stage | Empirical ROI | Gate / Owner |
| :--- | :--- | :--- | :--- |
| **L1 Decide** | Strategy & PRD | Thin | Executive `approve` gate |
| **L2 Plan** | Specs, EARS, ADRs, `PLAN.md` | Med-High | Tech Lead `approve` gate |
| **L3 Queue** | Dependency graph dispatch | Medium | Scheduler / PMO |
| **L4 Build** | Sandboxed code + pre-commit tests | **Strongest** | Automated `continue` sensors |
| **L5 Review** | Multi-agent verification & DoD | **Strong** | Independent reviewer + Human merge |
| **L6 Release** | SLSA provenance & canary rollout | Medium | Release Manager `approve` gate |
| **L7 Support** | Telemetry correlation & hotfixes | Med-Low | SRE on-call `approve` gate |
| **L8 Maintain** | AST-guided migrations & bumps | **Highest ROI** | Automated tests + Triage tree |
| **L9 Improve** | Prune stale rules + incident evals | Medium | Harness ratchet |

**Rollout Rule:** Deploy **L5 (Review) & L8 (Maintain)** before activating **L2/L4** generation.

## 2. Deterministic Triage Governance Tree

1. Does the diff touch **Auth/IAM, financial logic, secrets, or DB schemas**? -> **Mandatory Human Gate (`WAITING_HUMAN`)**.
2. Does the diff modify **specifications (`spec.md`, `plan.md`) or test assertions**? -> **Mandatory Human Gate** (prevents reward-hacking).
3. Is it a **deterministic AST dependency bump or docs formatting with 100% green tests**? -> **Auto-Approve (`continue` gate)**.

## 3. Three-Gate Structural Backpressure & Context Isolation

- **Gate 1 (Syntax/Static):** `ruff`, AST/symbol checks, `security-gate` (reject loop -> generator).
- **Gate 2 (Tests/Compliance):** `pytest`, `mypy --strict`, `semver-gate` (reject loop -> generator, max 3 tries).
- **Gate 3 (Queue/Throttle):** Disjoint wave cap (`W_i ∩ W_j = ∅`) and `git diff` worker honesty check.
- **Context Isolation:** Merge `Implementer + Verifier + Fixer` *inside* **L4** for fast compiler backpressure, but strictly separate **L2 (Planner) | L4 (Implementer) | L5 (Reviewer)** across fresh context windows (`author != verifier`).
