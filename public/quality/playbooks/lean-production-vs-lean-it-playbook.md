---
type: Reference
title: "Playbook: Lean Production vs. Lean IT Mapping & Anti-Patterns"
description: "20-row Production-to-IT Lean translation table and Lean cargo-cult anti-patterns with root-cause remedies."
tags: [quality, lean, lean-it, playbook, mapping, anti-patterns]
status: stable
generated: { by: "agent:tqr", at: "2026-12-14T09:20:00Z" }
verified: []
stale_after: "2027-06-14"
---

# Playbook: Lean Production vs. Lean IT

## 1. 20-Row Production ↔ IT Translation Matrix

| # | Lean Production | Lean IT / Software Delivery |
| :---: | :--- | :--- |
| 1 | **Customer Value** | Working software / resolved user outcome |
| 2 | **Value Stream** | Idea $\to$ Code $\to$ CI/CD $\to$ Prod $\to$ Telemetry |
| 3 | **Takt Time** | Release cadence / SLA response target |
| 4 | **One-Piece Flow** | Single-item WIP, trunk-based development, small PRs |
| 5 | **Pull / Kanban** | WIP-limited Kanban board, pull-based deployment |
| 6 | **Heijunka (Leveling)** | Smooth sprint/release flow, avoiding big-bang merges |
| 7 | **Jidoka** | Automated CI/CD halt on test/canary failure |
| 8 | **Andon** | Build-broken alert + immediate team swarm |
| 9 | **Poka-Yoke** | Type systems, linters, pre-commit hooks, schema gates |
| 10 | **SMED** | IaC, containers, ephemeral envs, feature flags |
| 11 | **5S / 6S** | Clean repo, dead-code removal, clear docs, security |
| 12 | **Standard Work** | Engineering playbook, PR/runbook templates, DoD |
| 13 | **Gemba** | Live debugging, pairing, reading prod telemetry/logs |
| 14 | **Obeya** | War room / unified observability & delivery dashboard |
| 15 | **A3 Problem Solving** | RFC / Blameless Postmortem / Architecture Decision Record |
| 16 | **PCE (VAT / LT)** | Flow Efficiency (Active Time / Flow Time) |
| 17 | **%C&A & RTY** | First-pass CI/PR pass rate & escaped-defect-free flow |
| 18 | **OEE** | Service Availability $\times$ Throughput $\times$ Error-free Rate |
| 19 | **Hoshin Kanri** | OKRs / North Star aligned via Catchball |
| 20 | **Toyota Kata** | Hypothesis-driven experiments / A/B testing |

## 2. Lean Cargo-Cult Anti-Patterns

| Anti-Pattern | Symptom | Root-Cause Remedy |
| :--- | :--- | :--- |
| **100% Utilization Trap** | Everyone "busy", Lead Time explodes | Cap $\rho \le 0.85$ (Kingman's Law); add slack for Kaizen |
| **Kanban Without WIP Limits** | Board is just a visual task list | Enforce explicit WIP limits per column; stop starting, start finishing |
| **Local Optimization** | Dev velocity up, QA/Ops drowned | Measure end-to-end Flow Time & %C&A; optimize the constraint |
| **5S as "Clean Desk"** | Tidy office, broken CI & messy code | Apply 5S to repos, pipelines, and incident runbooks |
| **Andon Ignored** | Red builds left broken for days | Digital Jidoka: freeze merges until red build is fixed |
| **Feature Factory** | 100% Features, 0% Debt/Risk | Track Kersten Flow Distribution; allocate capacity to Debt/Risk |
