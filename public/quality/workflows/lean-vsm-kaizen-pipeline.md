---
type: Reference
title: "Workflow: Lean Value Stream Mapping & Kaizen Pipeline"
description: "End-to-end 7-stage pipeline for VSM current-state capture, 3M waste/Kingman analysis, future-state design, A3/Kata execution, and PCE/%C&A/OEE verification."
tags: [quality, lean, vsm, kaizen, workflow, a3, kata, oee]
status: stable
generated: { by: "agent:tqr", at: "2026-12-14T09:20:00Z" }
verified: []
stale_after: "2027-06-14"
---

# Workflow: Lean VSM & Kaizen Pipeline

## 1. Stage 0 — Scope & Value Definition
- Define customer, product/service family, and Value (VoC / CTQ).
- Set start/end boundaries (e.g., *Order to Cash* or *Commit to Prod*).
- Assign Value Stream Manager and cross-functional Gemba team.

## 2. Stage 1 — Gemba Walk & Current-State VSM
- Walk the actual process backward (downstream $\to$ upstream) to observe real queues, handoffs, and workarounds.
- Capture per-step: Process Time (PT), Lead Time (LT), %C&A, WIP/Inventory, Batch Size, and Utilization ($\rho$).
- Compute baseline **PCE** ($\sum \text{PT} / \text{LT}$) and **RTY** ($\prod \text{\%C\&A}_i$).

## 3. Stage 2 — 3M Waste & Constraint Diagnosis
- Classify wastes using **DOWNTIME** (production) or **7 Software Wastes** (IT).
- Flag **Mura** (batching/unevenness) and **Muri** (Kingman utilization $\rho > 0.85$).
- Identify the system constraint (Goldratt TOC / Yamazumi bottleneck).

## 4. Stage 3 — Future-State VSM Design
- Target Takt Time (production) or Flow Time / CD3 (IT).
- Introduce **Pull / Kanban** (WIP limits, supermarket sizing), **SMED** (changeover/deploy speed), and **Poka-Yoke / Jidoka** (built-in quality).
- Re-calculate projected PCE, RTY, and OEE (if equipment-bound).

## 5. Stage 4 — Kaizen Plan & A3 / Kata Execution
- Draft **A3** (Background, Current State, Goal, Root Cause, Countermeasures, Plan, Follow-up).
- Execute rapid PDCA experiments using **Toyota Kata** (Target Condition $\to$ Obstacle $\to$ Experiment).

## 6. Stage 5 — Verify & Standardize
- Re-measure PCE, %C&A, RTY, OEE, or Flow Efficiency after stabilization window.
- Lock gains into **Standard Work** / CI/CD gates and **Kamishibai** layered audits.
- Exit Gate: PCE improved, $\rho \le 0.85$, no regression in %C&A or safety.
