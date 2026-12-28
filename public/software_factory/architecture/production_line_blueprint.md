---
type: Architecture
title: "AI Software Factory — Design Bureau + Industrial Conveyor Blueprint"
description: "7-stage production conveyor synthesizing Design Bureau (AI-DLC two-tier rules, SFF RFCs) and Industrial Conveyor (SQLite durable logbook, OpenSpec deltas, L2/L4/L5 isolation, Orbit drift) for ~/src/projects and 15 TQR domains."
tags: [software_factory, architecture, conveyor, design-bureau, aidlc, sff, durable-logbook, orbit]
status: stable
generated: { by: "corp-cto-architect", at: "2026-12-12T22:55:00Z" }
verified:
  - { by: "corp-cto-architect", at: "2026-12-12T22:55:00Z" }
stale_after: "2027-06-12"
x-tqr-ccm-layer: architecture
x-tqr-version: "2026.12.12"
---

# AI Software Factory — Design Bureau + Industrial Conveyor Blueprint

This blueprint defines the canonical **Design Bureau + Industrial Conveyor** architecture of `domain:software_factory`. It governs external product tracks (`~/src/projects/oss`, `~/src/projects/prototypes`, `~/src/projects/enterprise`) and internal capability upgrades across TQR's 15 federated domains.

## 1. Two-Half Architecture: Design Bureau vs. Industrial Conveyor

| Layer | Responsibility | Core Standards & Engines |
| :--- | :--- | :--- |
| **Design Bureau** (Intent -> Contract) | Adaptive two-tier rules (`core-workflow.md` + `*.opt-in.md`), decoupled `approve` vs `continue` gates, SFF envelopes (`ARIF`, `MR-ADR`, `UTRE`, `SROS`, `OpenLineage`), OpenSpec brownfield deltas (`>= 3` files) | `okf/standards/aidlc/`, `okf/standards/sff/`, `domain:okf`, `domain:decision_making` |
| **Industrial Conveyor** (Execution -> Orbit) | Crash-recoverable SQLite `DurableLogbook` (`kill -9` + `WAITING_HUMAN`), `L1–L9` Triage Tree, 3-gate structural backpressure, `L2/L4/L5` fresh-context isolation, DORA `CFR/DRR/DFR` + `git diff` honesty, `1σ/2σ/3σ` orbit drift reconciliation | `conveyor/durable_logbook.py`, `standards/triage_l1_l9.md`, `tqr orbit`, `oss-portfolio-upgrader` |

## 2. Conveyor Stages (1 -> 7)

1. **Stage 1 — enterprise / Portfolio Intake (`enterprise` + `tqr.portfolio`):** Market signals, `~/src/projects` backlogs, unit-economics gate.
2. **Stage 2 — ideation_core / writing_studio Invention (`ideation` + `~/src/ideation_os`):** IFR, Diamond Protocol, 11 Fire Filters.
3. **Stage 3 — Rationale / MCDA / Rostra (`decision_making`):** 15 Axioms `A01–A15`, `TWO_WAY_DOOR` vs `ONE_WAY_DOOR`, 5-Layer `MR-ADR`.
4. **Stage 4 — Spec-Kit / OpenSpec / AI-DLC / QUIPU (`okf` + `aidlc`):** Two-tier steering (`core-workflow.md` + `*.opt-in.md`), EARS `spec.md`, brownfield OpenSpec delta (`ADDED/MODIFIED/REMOVED` when `>= 3` files), sealed `.quipu`.
5. **Stage 5 — Taxis / Roster / QLOOM / Swarm (`L2 | L4 | L5` Isolation):** Disjoint write-sets (`W_i ∩ W_j = ∅`), fresh context windows between Planner (`L2`), Implementer (`L4`), and Reviewer (`L5`) with `author != verifier`.
6. **Stage 6 — Durable Conveyor / 3-Gate Backpressure / QA:** SQLite `DurableLogbook` (`idempotency_key`, `INTERRUPTED` marking, `WAITING_HUMAN` durable pause, hard USD budget cap), `statefuzz`, `semver-gate`, `ruff`, `mypy --strict`, `bandit`, `git diff` worker honesty check.
7. **Stage 7 — Portfolio / Orbit Multi-Repo Release (`tqr orbit`):** `1σ/2σ/3σ` drift reconciliation across `oss` (30+), `prototypes` (67+), and `enterprise` (30+) repos; DORA `CFR`, `DRR`, and `DFR` tracking; `oss-portfolio-upgrader`.

## 3. Governance Matrix

| Scope | Governing Stages | Primary Verification |
| :--- | :--- | :--- |
| **`~/src/projects/oss/`** | Stages 2 -> 7 | `pytest` + `semver-gate` + `tqr orbit status` + DORA `CFR/DRR/DFR` |
| **`~/src/projects/prototypes/`** | Stages 1 -> 6 | `ideation_os` Fire Filters + `DurableLogbook` Crash Lab + `REGISTRY.json` |
| **`~/src/projects/enterprise/`** | Stages 1 -> 7 | Unit-Economics Gate + `tqr portfolio` + Docker QA |
| **15 TQR Domains** | Stages 3 -> 7 | `tqr audit --json` + `qloom verify` + `quipu verify` |
