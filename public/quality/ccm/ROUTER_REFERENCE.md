---
type: Reference
title: "CCM — Quality Domain Router (QMS, Standardization, Robust Design, CoQ, IT Delivery)"
description: "L1 Cascade Context Mapping router for domain:quality: ISO 2015-2024+ & Edition Guard, QFD/Kano/Taguchi/AFA, CoQ PAF & EFQM/Baldrige, VIM/GUM/MSA/HACCP/GxP, TPS/Six Sigma, Lean, DevOps/SRE."
tags: [tqr, ccm, domain, quality, qms, iso, tps, six-sigma, devops, agile, taguchi, coq, efqm, haccp]
status: stable
generated: { by: "agent:qm-standards-gaps", at: "2026-12-15T08:20:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain
tqr_version: "2027.01.07"
---

# Quality Domain Router (`domain:quality`)

**Spine:** Prevention over inspection + `StandardEditionGuard` (2015–2024+ active editions) + PDCA/PDSA + statistical & financial evidence + flow + auditable conformity.

> **Cascade:** `L0 (AGENTS.md / GEMINI.md)` → `L1 (domains/quality/ccm/README.md)` → `L2 (methodologies / skills / workflows / runbooks / playbooks)` → `L3 (ccm/standards/*, standards/*)` → `L4 (okf_ccm_lint.py + qualitas / tqr quality + FTS5 corpus)`

## 🧭 Task ↔ JIT File Routing Matrix

| Intent / Task | Target File (JIT) | Layer | Focus |
| :--- | :--- | :---: | :--- |
| **Agent Methodology** | [`../methodologies/agent_instructions_quality.md`](../methodologies/agent_instructions_quality.md) | L2 | 8-section agent contract, `StandardEditionGuard`, triage, gates, CLI/FTS5. |
| **Edition Guard & HLS 2024** | [`standards/standard_edition_precedence_and_migration.md`](standards/standard_edition_precedence_and_migration.md) | L3 | Active 2015–2024+ ISO/DSTU baseline, Climate Amd 1, pre-2015 migration crosswalk. |
| **QFD / Kano / Taguchi / AFA** | [`standards/qfd_kano_taguchi_robust_design.md`](standards/qfd_kano_taguchi_robust_design.md) | L3 | Kano decay, Akao 4-phase QFD HoQ, Taguchi Loss & S/N, L4/L8/L9 DOE, Inversion-Based AFA. |
| **CoQ PAF & Excellence** | [`standards/cost_of_quality_and_excellence_models.md`](standards/cost_of_quality_and_excellence_models.md) | L3 | Campanella PAF/COPQ iceberg, ISO 10014:2021, EFQM 2020/2025 RADAR, Baldrige, Hoshin. |
| **Metrology / HACCP / GxP** | [`standards/metrology_gum_haccp_and_gxp_compliance.md`](standards/metrology_gum_haccp_and_gxp_compliance.md) | L3 | VIM/GUM $u_c$/$U$, ISO 10012 & MSA %GRR/ndc, Codex HACCP/ISO 22000:2018, GxP ALCOA+. |
| **Unified Architecture** | [`../standards/overview.md`](../standards/overview.md) | L3 | Industrial QMS + Standardization + Robust Design/CoQ + IT delivery map. |
| **ISO & Certification** | [`../standards/iso-standardization-certification.md`](../standards/iso-standardization-certification.md) | L3 | ISO 9001:2015+Amd1, 9004:2018, 10002–10014, 19011:2018, 22000:2018, 45001:2018, DSTU. |
| **TPS / GM / Six Sigma** | [`../standards/industrial-tps-gm-six-sigma.md`](../standards/industrial-tps-gm-six-sigma.md) | L3 | TPS, GM BIQ, Ford 8D, AIAG-VDA 2019, QFD/Taguchi, DMAIC, Office Kaizen. |
| **Lean Production & IT** | [`../standards/lean-production-and-lean-it.md`](../standards/lean-production-and-lean-it.md) | L3 | Womack/Jones, 3M, VSM/OEE/SMED/Kata, Reinertsen, LITA, Kersten Flow. |
| **Phoenix / DevOps / Agile** | [`../standards/it-phoenix-devops-agile-frameworks.md`](../standards/it-phoenix-devops-agile-frameworks.md) | L3 | Three Ways, DORA, SRE, Waterfall/V, Scrum/Kanban/XP, CMMI, ITIL 4. |
| **Metrics & Gates** | [`../standards/quality-metrics-and-gates.md`](../standards/quality-metrics-and-gates.md) | L3 | Cp/Cpk, MSA/GUM, Taguchi S/N, CoQ PAF, DPMO, AP, Little's Law, DORA, NC gates. |
| **Deep-Dive Manuals** | [`../methodologies/toyota-gm-industrial-excellence.md`](../methodologies/toyota-gm-industrial-excellence.md) · [`../methodologies/phoenix-devops-agile-delivery.md`](../methodologies/phoenix-devops-agile-delivery.md) · [`../methodologies/lean-production-operational-manual.md`](../methodologies/lean-production-operational-manual.md) · [`../methodologies/lean-it-and-software-flow-manual.md`](../methodologies/lean-it-and-software-flow-manual.md) · [`../methodologies/standardization-conformity-certification.md`](../methodologies/standardization-conformity-certification.md) | L2 | Industrial, IT delivery, Lean Production/IT, SOP/Metrology/Conformity manuals. |
| **Standards (L3 index)** | [`standards/README.md`](standards/README.md) | L3 | Full CCM + Pillar standards index. |
| **Workflows (index)** | [`workflows/README.md`](workflows/README.md) · [`../workflows/README.md`](../workflows/README.md) | L2 | QMS certification, 8D/CAPA, Lean VSM, IT release gate pipelines. |
| **Runbooks (8 operational)** | [`../runbooks/README.md`](../runbooks/README.md) · [`../runbooks/cost-of-quality-paf-and-copq-audit.md`](../runbooks/cost-of-quality-paf-and-copq-audit.md) · [`../runbooks/qfd-kano-and-taguchi-doe-runbook.md`](../runbooks/qfd-kano-and-taguchi-doe-runbook.md) · [`../runbooks/haccp-iso22000-and-gxp-audit-runbook.md`](../runbooks/haccp-iso22000-and-gxp-audit-runbook.md) | L2 | Audit prep, 8D, SPC/FMEA, Flow, Lean VSM, CoQ/COPQ, QFD/Taguchi DOE, HACCP/GxP. |
| **Playbooks (4 decision)** | [`../playbooks/framework-decision-matrix.md`](../playbooks/framework-decision-matrix.md) · [`../playbooks/excellence-models-efqm-baldrige-tqm-playbook.md`](../playbooks/excellence-models-efqm-baldrige-tqm-playbook.md) · [`../playbooks/industrial-to-software-mapping.md`](../playbooks/industrial-to-software-mapping.md) · [`../playbooks/lean-production-vs-lean-it-playbook.md`](../playbooks/lean-production-vs-lean-it-playbook.md) | L2 | Framework selection, EFQM/Baldrige/TQM excellence, industrial & Lean → IT maps. |
| **References & Lexicon** | [`../references/classical-and-modern-literature.md`](../references/classical-and-modern-literature.md) · [`../references/terminology-lexicon-en-uk.md`](../references/terminology-lexicon-en-uk.md) | L2 | Expanded literature canon; EN↔UK & pre-2015 RU/UA → modern DSTU EN ISO crosswalk. |
| **Governance Rule** | [`../rules/quality-governance.md`](../rules/quality-governance.md) | L3 | Non-negotiable quality & `StandardEditionGuard` gates. |
| **Skills (7 executable)** | [`../skills/quality-management-architect/SKILL.md`](../skills/quality-management-architect/SKILL.md) · [`../skills/iso-certification-auditor/SKILL.md`](../skills/iso-certification-auditor/SKILL.md) · [`../skills/lean-quality-coach/SKILL.md`](../skills/lean-quality-coach/SKILL.md) · [`../skills/flow-delivery-coach/SKILL.md`](../skills/flow-delivery-coach/SKILL.md) · [`../skills/qualitas/SKILL.md`](../skills/qualitas/SKILL.md) · [`../skills/robust-design-qfd-taguchi/SKILL.md`](../skills/robust-design-qfd-taguchi/SKILL.md) · [`../skills/quality-economics-and-excellence/SKILL.md`](../skills/quality-economics-and-excellence/SKILL.md) | L2 | Architecture, ISO audit, Lean, IT flow, `qualitas`, QFD/Taguchi, CoQ/EFQM/Baldrige. |
| **Library & offline_intake FTS5** | [`../library/README.md`](../library/README.md) · [`../library/offline_intake_QUALITY_CATALOG_DUAL_LEDGER.md`](../library/offline_intake_QUALITY_CATALOG_DUAL_LEDGER.md) | L2/L3 | Wave-1/2 + offline_intake curated corpus (`tqr enterprise quality-library --search`). |
| **Compute Engine** | `qualitas` (`coq`, `taguchi`, `msa`, `spc`, `fmea`) · `tqr quality` | L4 | Deterministic quality computation engine & CLI witnesses. |

## 🔗 Cross-Domain Semantic Tunnels

| Linked Domain | Target Router | Integration Boundary |
| :--- | :--- | :--- |
| **`enterprise`** | [`../../enterprise/ccm/README.md`](../../enterprise/ccm/README.md) | CoQ PAF/COPQ P&L impact, ISO 10014:2021 ROI, EFQM/Baldrige, Hoshin Kanri, TQM. |
| **`ideation`** | [`../../ideation/ccm/README.md`](../../ideation/ccm/README.md) | Taguchi Robust Design, QFD HoQ roof → structured contradictions, Kano delighters, AFA, Poka-Yoke. |
| **`decision_making`** | [`../../decision_making/ccm/README.md`](../../decision_making/ccm/README.md) | Deming 4 Funnel Rules / variation, SPC/FMEA/HACCP risk trees, GUM uncertainty, Door-Type triage, MCDA. |
| **`coding`** | [`../../coding/ccm/README.md`](../../coding/ccm/README.md) | Testing pyramid, CI gates, TDD, refactoring, ISO/IEC 25010:2023. |
| **`software_factory`** | [`../../software_factory/ccm/README.md`](../../software_factory/ccm/README.md) | Conveyor, Docker/WSL delivery, release pipelines. |
| **`evals_governance`** | [`../../evals_governance/ccm/README.md`](../../evals_governance/ccm/README.md) | Sealed evals, canaries, audit evidence, ALCOA+ data integrity. |
| **`linguistics`** | [`../../linguistics/ccm/README.md`](../../linguistics/ccm/README.md) | Controlled language (ASD-STE100) for SOPs, modern DSTU EN↔UK terminology. |
| **`okf`** | [`../../../okf/index.md`](../../../okf/index.md) | Frontmatter vocab, lint, provenance, `verified: []` author != verifier. |
