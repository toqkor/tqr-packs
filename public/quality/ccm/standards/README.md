---
type: Reference
title: "CCM Standards Index — Quality Domain"
description: "L3 index of quality standards: edition precedence, robust design (QFD/Kano/Taguchi/AFA), CoQ & EFQM/Baldrige, VIM/GUM/HACCP/GxP, ISO certification, TPS/Six Sigma, Lean, IT delivery, and gates."
tags: [tqr, ccm, quality, standards, index]
status: stable
generated: { by: "agent:qm-standards-gaps", at: "2026-12-15T08:20:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: standards
tqr_version: "2027.01.03"
---

# Quality CCM Standards Index

Load only the L3 standard required for the current task. Local CCM L3 standards enforce hard governance invariants; pillar standards live in [`../../standards/`](../../standards/).

## 1. Local CCM L3 Standards (`ccm/standards/`)

| Standard | Use when |
| :--- | :--- |
| [`standard_edition_precedence_and_migration.md`](standard_edition_precedence_and_migration.md) | Checking active 2015–2024+ ISO/DSTU baseline, Annex SL 2024 Climate Amd 1, pre-2015 migration crosswalk, and `StandardEditionGuard`. |
| [`qfd_kano_taguchi_robust_design.md`](qfd_kano_taguchi_robust_design.md) | Kano VoC classification, Akao QFD 4-phase HoQ math, Taguchi Quadratic Loss & S/N ratios, L4/L8/L9 DOE, Inversion-Based AFA. |
| [`cost_of_quality_and_excellence_models.md`](cost_of_quality_and_excellence_models.md) | Feigenbaum/Campanella PAF CoQ & COPQ iceberg, ISO 10014:2021 ROI, EFQM 2020/2025 RADAR, Baldrige 1,000-pt rubric, Hoshin X-Matrix. |
| [`metrology_gum_haccp_and_gxp_compliance.md`](metrology_gum_haccp_and_gxp_compliance.md) | VIM/GUM JCGM 100 Type A/B uncertainty ($u_c, U$), ISO 10012 & AIAG MSA (%GRR/ndc), Codex HACCP / ISO 22000:2018, GxP ALCOA+ & ICH Q9/Q10. |

## 2. Pillar Standards (`../../standards/`)

| Standard | Use when |
| :--- | :--- |
| [`overview.md`](../../standards/overview.md) | Orienting across industrial, certification, robust design/CoQ, and IT delivery quality. |
| [`iso-standardization-certification.md`](../../standards/iso-standardization-certification.md) | ISO 9001:2015+Amd1:2024, 9004:2018, 10002–10014, 19011:2018, 22000:2018, 45001:2018, accreditation, DSTU harmonization. |
| [`industrial-tps-gm-six-sigma.md`](../../standards/industrial-tps-gm-six-sigma.md) | Manufacturing quality, TPS, GM BIQ, 8D, AIAG-VDA FMEA 2019, QFD/Taguchi, Six Sigma, Office Kaizen. |
| [`lean-production-and-lean-it.md`](../../standards/lean-production-and-lean-it.md) | Lean Production (5 principles, 3M, VSM, OEE, SMED, Kata) & Lean IT (Reinertsen, LITA, Kersten). |
| [`it-phoenix-devops-agile-frameworks.md`](../../standards/it-phoenix-devops-agile-frameworks.md) | Software delivery process, DevOps Three Ways, SRE, Agile, Kanban, CMMI, ITIL 4. |
| [`quality-metrics-and-gates.md`](../../standards/quality-metrics-and-gates.md) | Cp/Cpk, MSA %GRR/ndc, GUM $u_c$/TUR, Taguchi Loss/S/N, CoQ PAF/COPQ, DPMO, AP, Little's Law, DORA, NC gates. |

Back to router: [`../README.md`](../README.md).
