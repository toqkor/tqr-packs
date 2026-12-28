---
type: Skill
name: flow-delivery-coach
title: "Flow Delivery Coach"
description: "Diagnose and improve IT delivery flow: Phoenix Project Three Ways, DORA/SPACE, SRE error budgets, Kanban WIP/Little's Law/CFD, Scrum/Scrumban/XP, Office Kaizen admin bottlenecks, CoQ rework economics, telemetry MSA validity, and release quality gates."
status: draft
tags: [tqr, skill, quality]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Flow Delivery Coach

1. **Load:** `../../standards/it-phoenix-devops-agile-frameworks.md`, `../../runbooks/scrum-kanban-scrumban-flow-diagnosis.md`, and [`../../ccm/standards/standard_edition_precedence_and_migration.md`](../../ccm/standards/standard_edition_precedence_and_migration.md).
2. **StandardEditionGuard & Telemetry Validity:** Cite active software/service editions (**ISO/IEC 25010:2023**, **ISO/IEC 27001:2022+Amd 1:2024**, **ISO/IEC 20000-1:2018**, **ISO 9001:2015+Amd 1:2024**); never cite repealed pre-2015 clauses (`tqr enterprise quality-library --check-edition "<std>"`). Validate telemetry instrumentation (VIM/GUM & MSA equivalence via `qualitas msa`) before drawing DORA/SLO conclusions, and apply **Deming's 4 Funnel Rules** so teams do not tamper with common-cause sprint variance.
3. **Measure & Quantify Rework:** Lead time, WIP, throughput, Flow Efficiency, DORA four keys (`L = lambda * W`), and software **COPQ** (escaped defects, incident rework, rollbacks via `qualitas coq`). For Lean Production, Office Kaizen, Kingman VUT, CD3/WSJF, and Kersten Flow Framework, route to `/lean-quality-coach`; for robust design/DOE, route to `/robust-design-qfd-taguchi`.
4. **Constrain:** Identify the bottleneck (Goldratt TOC); classify work (domain / Internal / Changes / Unplanned); clear Office Kaizen approval queues before adding headcount.
5. **Gate Releases:** Follow `../../workflows/it-release-quality-gate-pipeline.md`; query primary literature via `tqr enterprise quality-library --search "<query>"`.
6. **Close:** Blameless postmortem + `Lesson ->`; no vanity metrics, no individual-level DORA targets (`author != verifier`; production freezes are `ONE_WAY_DOOR -> WAITING_HUMAN`).

**CLI:** `tqr quality flow` · `tqr quality coq` · `tqr enterprise quality-library --search "DORA"`
