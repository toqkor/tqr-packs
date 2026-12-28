---
type: Rule
title: "Quality Governance Full Normative Reference"
description: "Complete normative reference for domain:quality enforcing StandardEditionGuard, Active Edition Precedence, PAF CoQ/COPQ, Taguchi/QFD, AIAG MSA %GRR/ndc, VIM/GUM, HACCP/ISO 22000:2018/GxP, ISO/TPS/Lean/DevOps gates, and independence."
tags: [tqr, quality, rule, governance, standard-edition-guard, msa, coq, taguchi, haccp, gxp]
status: stable
generated: { by: "agent:qm-skills-plugin", at: "2026-12-15T08:15:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain-rule-full
tqr_version: "2027.01.03"
---

# Quality Governance — Full Normative Reference (`domain:quality`)

This document is the full normative specification backing the budget-capped pointers in [`../../rules/quality-governance.md`](../../rules/quality-governance.md) and [`../../../../rules/quality-governance.md`](../../../../rules/quality-governance.md).

## 1. StandardEditionGuard & Active Edition Precedence

Agents MUST NEVER cite pre-2015/pre-2018 repealed clauses (e.g., ISO 9001:2008 cl. 5.5.2 Management Representative or cl. 8.5.3 Preventive Action) as active normative requirements. Verify every standard edition via `tqr enterprise quality-library --check-edition "<standard>"`.

| Standard Family | Active Normative Edition (Use) | Superseded / Historical (Tag `historical_superseded` Only) |
| :--- | :--- | :--- |
| **QMS Requirements** | **ISO 9001:2015 + Amd 1:2024** (`DSTU EN ISO 9001:2018`, Climate Action cl. 4.1/4.2) | ISO 9001:1994 / 2000 / 2008; DSTU ISO 9001:2009 |
| **QMS Vocabulary** | **ISO 9000:2015** (`DSTU ISO 9000:2016`) | ISO 9000:2000 / 2005; DSTU ISO 9000:2007 |
| **Sustained Success** | **ISO 9004:2018** | ISO 9004:2000 / 2009 |
| **Management Auditing** | **ISO 19011:2018** | ISO 19011:2002 / 2003 / 2011 |
| **Financial Benefits** | **ISO 10014:2021** | ISO 10014:2006 |
| **Environmental** | **ISO 14001:2015 + Amd 1:2024** | ISO 14001:1996 / 2004 / 2006 |
| **OH&S Management** | **ISO 45001:2018 + Amd 1:2024** | OHSAS 18001:1999 / 2007 |
| **Food Safety / HACCP** | **ISO 22000:2018 + Amd 1:2024** + Codex HACCP 7 Principles | ISO 22000:2005; STB YSO 22000-2006 |
| **Information Security** | **ISO/IEC 27001:2022 + Amd 1:2024** | ISO/IEC 27001:2005 / 2013 |
| **Lab Competence** | **ISO/IEC 17025:2017** | ISO/IEC 17025:1999 / 2005 / 2006 |
| **Automotive QMS** | **IATF 16949:2016** + **AIAG-VDA FMEA (2019)** | ISO/TS 16949:2002 / 2009 |
| **Software Quality** | **ISO/IEC 25010:2023** | ISO/IEC 9126; ISO/IEC 25010:2011 |

## 2. Quantitative Quality, Economics, Robust Design & Metrology Gates

Compute all indices deterministically with `qualitas` (`tqr quality ...`); never hand-compute capability, CoQ, Taguchi, or MSA metrics.

1. **Measurement-First Gate (AIAG MSA 4th Ed. & VIM/GUM `JCGM 100`):**
   - Validate gages via `qualitas msa` before SPC, DOE, or KPI conclusions: `%GRR < 10%` and `ndc >= 5` (**PASS**); `10%..30%` (**CONDITIONAL**); `%GRR > 30%` or `ndc < 5` (**HARD STOP**).
   - Report combined standard uncertainty $u_c$ (Type A + Type B) and expanded uncertainty $U = k \cdot u_c$ ($k=2$) with unbroken ISO/IEC 17025:2017 / ISO 10012:2003 calibration traceability.
2. **SPC Capability & Risk Gates:**
   - Process capability: `Cp / Cpk >= 1.33` (safety/critical `>= 1.67`); verify statistical control before capability estimation.
   - AIAG-VDA FMEA: Action Priority **`H`** blocks release until mitigated and verified; prefer AP over raw RPN.
   - Deming's 4 Funnel Rules: forbid point-by-point tampering on common-cause noise; require SPC special-cause proof before reactive adjustment.
3. **Cost of Quality (Campanella PAF / COPQ) & Excellence Gates:**
   - Compute `Prevention + Appraisal` (CoGQ) vs `Internal + External Failure` (COPQ) via `qualitas coq` reconciled to GL accounts.
   - Flag `CoQ > 15%` of revenue, `COPQ > 70%` of CoQ, or `Prevention < 10%` of CoQ; back capital_allocation with ISO 10014:2021 ROI.
   - EFQM 2020/2025 (RADAR) & Malcolm Baldrige (ADLI/LeTCI, 1,000 pts) scores require `>= 3` trend periods and objective records.
4. **Robust Design (Kano, QFD & Taguchi):**
   - Never trade away Kano Must-Be requirements; resolve negative HoQ roof correlations via structured contradiction resolution or Taguchi Parameter Design (`qualitas taguchi` for $L(y)=k(y-m)^2$ and S/N ratios across L4/L8/L9 arrays) before tightening tolerances.
5. **Food Safety (HACCP / ISO 22000:2018) & Pharma (GxP / GMP):**
   - Separate PRPs, OPRPs, and CCPs with validated critical limits, monitoring, and corrective actions.
   - Enforce **ALCOA+** data integrity (Attributable, Legible, Contemporaneous, Original, Accurate + Complete, Consistent, Enduring, Available) and ICH Q9/Q10 risk controls.
6. **ISO Certification, Lean Production, Office Kaizen & IT Delivery Gates:**
   - **ISO Audits:** Major nonconformity blocks certification/release until root-cause CAPA effectiveness is verified.
   - **Lean & Office Kaizen:** Flag `OEE < 85%` (critical `< 65%`), `PCE / Flow Efficiency < 25%`, or Kingman utilization `rho > 0.80` (hard cap `rho <= 0.85`); eliminate administrative approval/rework waste before scaling.
   - **DevOps / DORA:** Keep DORA metrics team-level only; pair speed with stability (Goodhart guard); enforce blameless system analysis.

## 3. Evidence, Independence, Privacy & Door Types

1. **Evidence & Corpus:** Every conformity, capability, or maturity claim cites a concrete record, measurement, active clause, or FTS5 corpus source (`tqr enterprise quality-library --search "<query>"`).
2. **Independence (`author != verifier`):** Agents always leave `verified: []` and NEVER fabricate human attestations, auditor sign-offs, or certification claims.
3. **Door Types:** Certification/accreditation commitments, recalls, safety/regulatory sign-offs, release freezes, and org-wide framework rollouts are `ONE_WAY_DOOR -> WAITING_HUMAN`.
4. **Copyright & Privacy:** Paraphrase copyrighted standards; mask PII and customer names as `[REDACTED_*]`.
