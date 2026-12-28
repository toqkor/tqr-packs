---
type: Reference
title: "Playbook — Framework Decision Matrix"
description: "Weighted decision matrix for choosing among Waterfall, V-Model, Scrum, Kanban, Scrumban, XP, SAFe, LeSS, CMMI, ITIL 4, TPS/Six Sigma, QFD/Taguchi, EFQM/Baldrige, and HACCP/GxP."
tags: [quality, playbook, decision, frameworks, agile, efqm, baldrige, taguchi, haccp]
status: stable
generated: { by: "agent:qm-standards-gaps", at: "2026-12-15T08:40:00Z" }
verified: []
stale_after: "2027-06-15"
tqr_version: "2027.01.03"
---

# Framework Decision Matrix

Score each context factor 1–5, then match. Details: [`../methodologies/phoenix-devops-agile-delivery.md`](../methodologies/phoenix-devops-agile-delivery.md) · [`excellence-models-efqm-baldrige-tqm-playbook.md`](excellence-models-efqm-baldrige-tqm-playbook.md).

## 1. Context Factors

Requirement volatility (V), regulatory/traceability burden (R), interrupt/unplanned load (U), team count (T), safety/irreversibility (S), process repeatability (P).

## 2. Fit Matrix (H high, M medium, L low)

| Framework | High V | High R | High U | High T | High S | High P |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Waterfall | L | H | L | M | M | H |
| V-Model | L | H | L | M | H | H |
| Scrum | H | M | L | L | M | L |
| Kanban | H | M | H | M | M | H |
| Scrumban | H | M | H | M | M | M |
| XP | H | L | M | L | M | L |
| SAFe | M | H | M | H | M | M |
| LeSS | H | M | L | H | M | L |
| CMMI | n/a | H | n/a | H | H | H |
| ITIL 4 | n/a | H | H | H | M | H |
| TPS / Six Sigma (DMAIC) | L | H | L | M | H | H |
| QFD / Kano / Taguchi (DFSS) | M | M | L | M | H | H |
| Lean Production & Office Kaizen | L | M | L | M | H | H |
| Lean Software Development | H | L | M | M | M | M |
| Lean IT (LITA) | M | M | H | H | M | H |
| Lean Product Flow (Reinertsen) | H | L | M | M | M | M |
| EFQM 2020/2025 / Baldrige / Hoshin | M | M | M | H | M | M |
| ISO 22000:2018 (HACCP) / GxP (ALCOA+) | L | H | L | M | H | H |

## 3. Procedure

1. Run `StandardEditionGuard` (`tqr enterprise quality-library --check-edition`) if any ISO/regulatory standard is in scope.
2. Score factors V/R/U/T/S/P with empirical evidence (tickets, incidents, COPQ ledger, regulatory obligations, org chart).
3. Shortlist the top two; run a pre-mortem on each (consult [`../../decision_making/ccm/README.md`](../../decision_making/ccm/README.md) for MCDA weighting).
4. Pilot with one value stream for 6–8 weeks; measure DORA/flow, COPQ, or Cpk before and after.
5. Decide: adopt, adapt, reject. Adopting an org-wide framework, QMS certification scope, or GxP/HACCP baseline is `ONE_WAY_DOOR` → human approval; team-level experiments are `TWO_WAY_DOOR`.

## 4. Combos That Work

- **Product software teams:** Scrum + XP + DevOps + Kano/QFD VoC.
- **Ops & platform teams:** Kanban + ITIL 4 practices + SRE error budgets.
- **Regulated software / MedTech / Pharma:** V-Model / GAMP 5 outer shell + Agile increments + ISO 13485:2016 + GxP ALCOA+.
- **Industrial & hardware R&D:** TPS/Lean + Six Sigma DMAIC + QFD/Taguchi Robust Design + AIAG-VDA FMEA (2019).
- **Enterprise governance:** ISO 9001:2015 (+ Amd 1:2024) conformity floor + PAF CoQ (ISO 10014:2021) + EFQM/Baldrige + Hoshin Kanri X-Matrix.
