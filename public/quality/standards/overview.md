---
type: Standard
title: Unified Quality Architecture Overview
description: Map of Quality Management pillars — Industrial QMS, Standardization/Certification (2015-2024+ active editions), Robust Design & Quality Economics, and IT Delivery — with shared principles and routing.
tags: [quality, qms, architecture, overview, iso, devops, taguchi, coq, metrology]
status: stable
generated: { by: "agent:qm-standards-gaps", at: "2026-12-15T08:25:00Z" }
verified: []
stale_after: "2027-06-15"
tqr_version: "2027.01.03"
---

# Unified Quality Architecture

Quality = fitness for use + conformity to active requirements + minimal loss to society (Taguchi) + prevention of recurrence, evidenced by calibrated data.

## 1. Quality Pillars & Normative L3 Standards

| Pillar | Scope | Standard |
| :--- | :--- | :--- |
| **Edition Guard & HLS** | Active 2015–2024+ ISO/DSTU baseline, Annex SL 2024 Climate Amd 1, pre-2015 migration crosswalk | [`../ccm/standards/standard_edition_precedence_and_migration.md`](../ccm/standards/standard_edition_precedence_and_migration.md) |
| **Standardization & Certification** | ISO 9001:2015+Amd1, 9004:2018, 10002–10014, 19011:2018, 22000:2018, 45001:2018, 17021/17025/17065, DSTU | [`iso-standardization-certification.md`](iso-standardization-certification.md) |
| **Industrial QMS & Six Sigma** | TPS, GM BIQ, Ford 8D, AIAG-VDA FMEA (2019), Six Sigma DMAIC/DMADV, Office Kaizen, gurus | [`industrial-tps-gm-six-sigma.md`](industrial-tps-gm-six-sigma.md) |
| **Robust Design (QFD/Taguchi)** | Kano VoC + decay law, Akao 4-phase QFD HoQ, Taguchi Loss & S/N, L4/L8/L9 DOE, Inversion-Based AFA | [`../ccm/standards/qfd_kano_taguchi_robust_design.md`](../ccm/standards/qfd_kano_taguchi_robust_design.md) |
| **Quality Economics & Excellence** | Campanella PAF CoQ/COPQ iceberg, ISO 10014:2021, EFQM 2020/2025 RADAR, Baldrige 1000-pt, Hoshin | [`../ccm/standards/cost_of_quality_and_excellence_models.md`](../ccm/standards/cost_of_quality_and_excellence_models.md) |
| **Metrology, HACCP & GxP** | VIM/GUM JCGM 100 uncertainty, ISO 10012:2003 & AIAG MSA, Codex HACCP/ISO 22000:2018, GxP ALCOA+ | [`../ccm/standards/metrology_gum_haccp_and_gxp_compliance.md`](../ccm/standards/metrology_gum_haccp_and_gxp_compliance.md) |
| **Lean Production & Lean IT** | Womack/Jones, 3M, VSM/OEE/SMED/Kata, Reinertsen, LITA, Kersten Flow Framework | [`lean-production-and-lean-it.md`](lean-production-and-lean-it.md) |
| **IT Delivery & Software Quality** | Phoenix Project, DevOps, SRE, Agile, Kanban, XP, CMMI, ITIL 4, ISO/IEC 25010:2023 | [`it-phoenix-devops-agile-frameworks.md`](it-phoenix-devops-agile-frameworks.md) |
| **Quantification & Gates** | Cp/Cpk, MSA %GRR/ndc, GUM $u_c$/TUR, Taguchi S/N, CoQ PAF, DPMO, AP, Little's Law, DORA | [`quality-metrics-and-gates.md`](quality-metrics-and-gates.md) |

## 2. Shared Principles

1. **Customer-defined value & VoC:** trace requirements via Kano/QFD to stakeholder needs (ISO 9001:2015 cl. 4.2, 8.2).
2. **Active-edition rigor (`StandardEditionGuard`):** cite only active 2015–2024+ ISO/DSTU editions; never revive repealed clauses.
3. **Process approach + PDCA/PDSA:** every process has inputs, outputs, owner, metric, and a falsifiable improvement loop.
4. **Build quality in upstream:** Taguchi parameter design, Jidoka, shift-left testing, poka-yoke, automated CI gates.
5. **Variation & metrology first:** verify MSA/GUM uncertainty before SPC; distinguish common vs. special cause (Deming Funnel Rules).
6. **Economic & evidence-based decisions:** report CoQ/COPQ (ISO 10014:2021) and statistical evidence (ISO 9001:2015 cl. 9.1, 10.3).
7. **Flow and small batches:** cap WIP and lead time (Lean, Kanban, Reinertsen, DevOps First Way).
8. **Learn from failure & risk-based thinking:** 8D/CAPA, blameless postmortems, AIAG-VDA FMEA, HACCP/ISO 31000:2018, error budgets.

## 3. Concept Crosswalk

| Industrial / Design | Certification (ISO 9001:2015+Amd1) | IT Delivery |
| :--- | :--- | :--- |
| Jidoka / Andon | Nonconformity control (cl. 8.7) | CI red build stops the line; incident declaration |
| Poka-Yoke / Taguchi | Risk-based thinking & operational control (cl. 6.1, 8.5) | Type systems, linters, pre-commit & schema gates |
| 8D / CAPA | Nonconformity & corrective action (cl. 10.2) | Blameless postmortem + verified action items |
| SPC / Cpk / MSA / GUM | Monitoring, measurement & traceability (cl. 7.1.5, 9.1) | Calibrated SLIs/SLOs, DORA trends, telemetry audit |
| FMEA / Inversion-Based AFA / HACCP | Actions to address risks & opportunities (cl. 6.1) | Threat model, pre-mortem, failure-mode review |
| CoQ PAF / ISO 10014:2021 | Management review & resource allocation (cl. 7.1, 9.3) | FinOps / reliability budget / incident cost accounting |
| Kaizen / Hoshin / EFQM | Continual improvement & sustained success (cl. 10.3, ISO 9004:2018) | Retrospectives, OKR catchball, Third Way |
| PPAP / QFD Phase 4 | Release of products and services (cl. 8.6) | Release readiness, production readiness review |

## 4. Quality Cascade

`Context + Climate (cl. 4.1–4.2)` → `Policy (cl. 5.2)` → `Objectives / Hoshin (cl. 6.2)` → `Processes (cl. 4.4)` → `Controls / Gates` → `Measurement (MSA/GUM)` → `Management Review + CoQ (cl. 9.3)` → `Improvement (cl. 10)`.

## 5. Routing & Tooling

- Formulas & gates: [`quality-metrics-and-gates.md`](quality-metrics-and-gates.md) · CLI compute: `tqr quality {coq|taguchi|msa|spc}` & `qualitas`.
- Corpus FTS5 & edition check: `tqr enterprise quality-library --search "<query>"` · `--check-edition "<standard>"`.
- Pipelines & runbooks: [`../workflows/README.md`](../workflows/README.md) · [`../runbooks/README.md`](../runbooks/README.md).
- Framework selection & excellence: [`../playbooks/framework-decision-matrix.md`](../playbooks/framework-decision-matrix.md) · [`../playbooks/excellence-models-efqm-baldrige-tqm-playbook.md`](../playbooks/excellence-models-efqm-baldrige-tqm-playbook.md).
- Agent contract: [`../methodologies/agent_instructions_quality.md`](../methodologies/agent_instructions_quality.md).

## 6. Sources

- [ISO 9001:2015 + Amd 1:2024 (ISO.org)](https://www.iso.org/standard/62085.html)
- [ASQ Quality Resources](https://asq.org/quality-resources)
- [DORA Research](https://dora.dev/research/)
