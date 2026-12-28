---
type: Reference
title: "Standardization, Conformity Assessment, Metrology & Certification Guide"
description: "End-to-end guide to StandardEditionGuard, drafting SOPs under ISO 9001:2015+Amd1, ISO/IEC 17000 conformity assessment, VIM/GUM uncertainty & ISO 10012 metrology, Stage-1/Stage-2 audits, HACCP/GxP, and CAPA."
tags: [quality, standardization, certification, sop, metrology, gum, calibration, capa, audit, edition-guard]
status: stable
generated: { by: "agent:qm-standards-gaps", at: "2026-12-15T08:30:00Z" }
verified: []
stale_after: "2027-06-15"
tqr_version: "2027.01.03"
---

# Standardization, Conformity Assessment & Certification Guide

Normative baselines: [`../standards/iso-standardization-certification.md`](../standards/iso-standardization-certification.md) · [`../ccm/standards/standard_edition_precedence_and_migration.md`](../ccm/standards/standard_edition_precedence_and_migration.md) · [`../ccm/standards/metrology_gum_haccp_and_gxp_compliance.md`](../ccm/standards/metrology_gum_haccp_and_gxp_compliance.md).

## 1. Pre-Flight `StandardEditionGuard` & Drafting Standards/SOPs

1. **Edition Check First:** Run `tqr enterprise quality-library --check-edition "<std>"` before authoring any SOP, policy, or audit checklist. Never embed pre-2015 ISO 9001:2008 clause numbers or repealed roles (*Management Representative*, mandatory *Quality Manual*, standalone *Preventive Action*).
2. **Structure:** purpose, scope (incl. applicability per ISO 9001:2015 cl. 4.3), normative active-edition references, terms (aligned to [`../references/terminology-lexicon-en-uk.md`](../references/terminology-lexicon-en-uk.md)), responsibilities (RACI), procedure steps, records/ALCOA+ controls, revision history.
3. **Controlled language:** one instruction per sentence (ASD-STE100 style); imperative verbs; *"shall"* (mandatory), *"should"* (recommended), *"may"* (permitted), *"can"* (capability).
4. **Process first:** map SIPOC and risks (cl. 6.1) + climate-change relevance where applicable (Annex SL 2024 Amd 1 cl. 4.1/4.2), then document only what controls risk (ISO 9001:2015 cl. 7.5 *documented information*, plus ISO 10005:2018 for quality plans & ISO 10006:2017 for project QMS).
5. **Document control & validation:** unique ID, version, owner, approval, effective date, obsolete marking, retention; validate by operator walkthrough at gemba before release; review annually or on change.

## 2. Conformity Assessment Toolbox (ISO/IEC 17000 Family)

| Activity | Governed Standard (Active Edition) | Done by | Output |
| :--- | :--- | :--- | :--- |
| Supplier's declaration (1st party) | **ISO/IEC 17050-1:2004** | Manufacturer | Declaration of Conformity (DoC) |
| Second-party audit | **ISO 19011:2018** | Customer | Supplier rating, SCAR |
| Management system certification | **ISO/IEC 17021-1:2015** | Accredited CB | 3-yr MS Certificate (9001/14001/22000/27001/45001) |
| Product / process certification | **ISO/IEC 17065:2012** | Product CB | Product Certificate / Mark |
| Testing & calibration | **ISO/IEC 17025:2017** (DSTU EN ISO/IEC 17025:2019) | Accredited Lab | Test/Calibration cert with GUM $U$ & decision rule |
| Inspection | **ISO/IEC 17020:2012** | Inspection Body | Inspection report |
| Accreditation of CABs | **ISO/IEC 17011:2017** | National AB (e.g., **NAAU**) | Accreditation certificate (EA / IAF / ILAC MLA) |

## 3. Metrology (VIM/GUM), ISO 10012:2003 & Calibration Traceability

- **Traceability chain (VIM JCGM 200:2012):** working instrument → reference standard → national metrology institute → SI units; every link carries documented uncertainty.
- **Measurement Management System (ISO 10012:2003 & ISO 9001:2015 cl. 7.1.5):** unique asset ID, metrological confirmation (calibration + verification), risk-based interval, status label; Out-of-Tolerance (OOT) triggers immediate impact assessment on all product measured since last valid calibration (`ONE_WAY_DOOR`).
- **GUM Uncertainty Budget (JCGM 100:2008):** combine Type A ($u_A = s/\sqrt{n}$) and Type B (rectangular $a/\sqrt{3}$, calibration cert $U_{\text{cert}}/k$) into $u_c = \sqrt{\sum(c_i u_i)^2}$ and expanded uncertainty $U = k \cdot u_c$ ($k=2$ for ~95%).
- **Conformity Decision Rules (ISO/IEC 17025:2017 cl. 7.8.6 & ILAC-G8):** agree guard-banding rule with customer before testing; target $\text{TUR} = \text{Tolerance}/(2U) \ge 4:1$.
- **MSA Pre-Check:** run ANOVA Gage R&R via `tqr quality msa` / `qualitas msa` (`%GRR <= 10%`, `ndc >= 5`) before any SPC capability study.

## 4. Certification Audit Lifecycle (ISO 19011:2018 & ISO/IEC 17021-1:2015)

1. **Pre-assessment:** gap audit against active clauses (including **2024 Climate Action Amd 1** cl. 4.1/4.2), internal audit of every process (cl. 9.2), management review (cl. 9.3) with CoQ/KPIs (ISO 10014:2021) and complaints (ISO 10002:2018).
2. **Stage 1 (Readiness):** confirm scope/applicability, review documented information, check Annex SL Amd 1 determination, verify site readiness; resolve areas of concern before Stage 2.
3. **Stage 2 (Effectiveness):** risk-based process audit (turtle diagrams), end-to-end order/batch trace, gemba interviews, sampling of calibrated records and CAPA effectiveness.
4. **Closing meeting & Decision:** classify Major NC / Minor NC / OFI; independent CB reviewer grants 3-yr certificate; publish scope accurately.
5. **Surveillance (Yr 1 & 2) & Recertification (Yr 3):** verify internal audits, management review, complaints, changes, continual improvement, prior NCs, and IAF MD rules for transfers/multi-site sampling.
6. **Sector Extensions:** Food safety audits add **ISO 22000:2018** CCP/OPRP verification; pharma/medical add **ISO 13485:2016** & **GxP ALCOA+** data integrity ([`../runbooks/haccp-iso22000-and-gxp-audit-runbook.md`](../runbooks/haccp-iso22000-and-gxp-audit-runbook.md)).

## 5. Nonconformity & Corrective Action (ISO 9001:2015 cl. 10.2 / GxP CAPA)

| Step | Control & Evidence |
| :--- | :--- |
| Identify & log | Source (audit, complaint ISO 10002:2018, SPC/OOT signal, CCP/GxP deviation), severity |
| Contain | Protect customer/patient, quarantine affected lots/releases, notify stakeholders |
| Investigate | 5 Whys, Ishikawa, IS/IS-NOT; separate occurrence cause from detection/escape cause |
| Correct | Fix immediate nonconforming output (rework, recall, disposition cl. 8.7) |
| Corrective action | Eliminate root cause; update FMEA (AP), Control Plan, SOP, poka-yoke, training |
| Systemic risk update | Update risk/opportunity register (cl. 6.1) across analogous processes (replaces legacy "preventive action") |
| Verify effectiveness | Re-measure KPI/defect rate over defined window; independent verifier (`author != verifier`) |
| Close | Retain documented evidence (ALCOA+ where GxP); feed Management Review (cl. 9.3) |

Track CAPA age, overdue %, recurrence rate, and effectiveness verification pass rate.

## 6. Common Pitfalls

Citing withdrawn pre-2015 editions or mandatory Quality Manuals; over-documentation; internal auditors auditing their own processes; unreviewed calibration certificates missing OOT flags or decision rules; closing CAPA without effectiveness evidence; omitting Climate Amd 1 (2024) context determination.

## 7. Sources

- [ISO CASCO Toolbox](https://www.iso.org/conformity-assessment.html) · [BIPM VIM / GUM](https://www.bipm.org/en/committees/jc/jcgm/publications) · [ILAC Traceability & G8](https://ilac.org/publications-and-resources/ilac-policy-series/) · [IAF Documents](https://iaf.nu/en/iaf-documents/)
