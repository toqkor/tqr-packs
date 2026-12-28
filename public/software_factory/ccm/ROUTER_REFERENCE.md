---
type: Reference
title: "CCM — AI Software Factory Domain Router"
description: "OKF v0.3 L1 router for domain:software_factory: Design Bureau + Industrial Conveyor."
tags: [tqr, ccm, domain, software_factory, bureau, conveyor, aidlc, sff, orbit]
status: stable
generated: { by: "agent:doc-learn-author", at: "2026-12-18T12:12:00Z" }
verified: []
stale_after: "2027-06-18"
x-tqr-version: "2027.01.07"
x-tqr-domain: "software_factory"
x-tqr-aliases: ["software-factory"]
x-tqr-ccm-layer: "domain"
---

# AI Software Factory Domain Router (`domain:software_factory`)

**Spine:** Design Bureau (`tqr.factory.bureau`, `AI-DLC`/`SFF`) + Industrial Conveyor (`tqr.factory.conveyor`, `DurableLogbook`, `AndonQuarantine`, `Orbit`).

> **Cascade:** `L0 (AGENTS.md)` -> `L1 (ccm/README.md)` -> `L2 (skills)` -> `L3 (arch/standards/bureau/conveyor)` -> `L4 (pytest + cargo + quipu/qloom)`

## 7-Stage Conveyor

| Stage | Department | Core Engines | Primary Gate |
| :---: | :--- | :--- | :--- |
| **1** | **Portfolio Intake** | `domain:enterprise` · `tqr.portfolio` | Charter & Budget |
| **2** | **ideation_core Invention** | `domain:ideation` · `~/src/ideation_os` | 11 Fire Filters & IFR |
| **3** | **Rationale / Rostra** | `domain:decision_making` · `rostra` | `MR-ADR` & Door FSM |
| **4** | **Design Bureau** | `tqr.factory.bureau` · `aidlc` · `sff` | `bureau validate` & OpenSpec |
| **5** | **Taxis / DAG / Swarm** | `tqr_core_rs::factory_dag` · `qloom` | Kahn DAG & $W_i \cap W_j = \emptyset$ |
| **6** | **Conveyor QA** | `tqr.factory.conveyor` · `DurableLogbook` | Holdouts & `UTRE`/`SROS` |
| **7** | **Orbit Release** | `tqr.orbit` · `AndonQuarantine` | `drift == 0` · DORA |

## Task <-> JIT File Routing Matrix

| Intent / Task | Target File (JIT) | Layer |
| :--- | :--- | :---: |
| **Agent Instructions** | [agent_instructions](../methodologies/agent_instructions_software_factory.md) · [bssn-sdd](../skills/bssn-sdd-architect/SKILL.md) | L2/L3 |
| **Master Blueprint** | [ai_software_factory_blueprint](../architecture/ai_software_factory_blueprint.md) | L3 |
| **DOU #64134 Matrix** | [dou_64134_35_principles](../architecture/dou_64134_35_principles_and_cross_industry_matrix.md) | L3 |
| **Adapters & Tunnels** | [bridges_tunnels_adapters](../architecture/bridges_tunnels_adapters_topology.md) | L3 |
| **Formal Loops & PR** | [formal_loops_and_unbundled_pr](../architecture/formal_loops_and_unbundled_pr.md) | L3 |
| **Live Server & OAS 3.1** | [live_server_sync](../architecture/live_server_sync_and_openapi_31_portal.md) · `spec` | L2/L3 |
| **TQR OS 2027 & Self-Healing** | `TQR_OS_2027_ARCHITECTURE` · `EXP-121` | L2/L3 |
| **Forge 2027 Platform** | [forge_2027_workbench_wiki_and_reconciler](../architecture/forge_2027_workbench_wiki_and_reconciler.md) · `FORGE_2027_PLATFORM_ARCHITECTURE` | L2/L3 |
| **2027 Spec & Plan** | `sf-2027 spec` · `plan` | L2 |
| **Universal Release** | `forge-release-conveyor` · [spec](../specs/forge-release-conveyor-spec.md) · [runbook](../runbooks/staging-to-forge-to-github-release-conveyor.md) | L2 |
| **7-Stage Line** | [production_line](../architecture/production_line_blueprint.md) | L3 |
| **L1–L9 Triage** | [triage_l1_l9](../standards/triage_l1_l9.md) | L3 |
| **Logbook** | [durable_logbook.py](../conveyor/durable_logbook.py) | L3 |
| **QUIPU & QLOOM** | [lines.quipu](../registries/factory_lines.quipu) · [pipeline.qloom](../workflows/software_factory_pipeline.qloom) | L3 |
| **AI-DLC & SFF** | `core-workflow` · `sff` | L3 |
