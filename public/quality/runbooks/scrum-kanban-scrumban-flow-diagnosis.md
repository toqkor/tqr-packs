---
type: Reference
title: "Runbook — Scrum / Kanban / Scrumban Flow Diagnosis"
description: "Diagnose delivery flow using cycle time, WIP, CFD, Little's Law and pick Scrum, Kanban or Scrumban adjustments."
tags: [quality, runbook, kanban, scrum, scrumban, flow]
status: stable
generated: { by: "agent:domain-arch", at: "2026-12-14T08:00:00Z" }
verified: []
stale_after: "2027-06-14"
---

# Flow Diagnosis (Scrum / Kanban / Scrumban)

Frameworks: [`../standards/it-phoenix-devops-agile-frameworks.md`](../standards/it-phoenix-devops-agile-frameworks.md).

1. **Gather (last 8-12 weeks):** per item start, finish, stage timestamps, type (feature, defect, unplanned), blocked time.
2. **Compute:** throughput/week, cycle-time percentiles (50/85/95), average WIP, flow efficiency, share of unplanned work.
3. **Check Little's Law:** avg WIP / throughput ≈ avg cycle time. Large gap → data errors or unrecorded work.
4. **Read CFD:** widening band = bottleneck at that stage; flat departures = blocked or stalled delivery.
5. **Diagnose:**

| Symptom | Likely cause | Remedy |
| :--- | :--- | :--- |
| WIP > team size x 2 | Multitasking, no limits | Set WIP limits, finish before starting |
| High 95th percentile tail | Blocked/aging items | Aging-item review daily, swarm |
| Sprint spillover each time | Overcommit, interrupts | Use capacity for unplanned, Scrumban buffer |
| Unplanned work > 30% | Production instability | Error-budget policy, reduce failure demand |
| Queue before test | Test constraint | Shift-left, automate, TOC elevate |
| Flow efficiency < 10% | Wait states, handoffs | Value stream map, cut approvals |

6. **Select adjustment:** interrupt-driven → Kanban/Scrumban; goal-driven product work → Scrum with WIP awareness.
7. **Experiment:** one change, two-week review, compare cycle-time percentile and throughput; keep or revert.
