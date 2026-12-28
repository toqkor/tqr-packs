---
type: Standard
title: "Metrology (VIM/GUM), MSA, HACCP/ISO 22000:2018 & GxP/ALCOA+ Standard"
description: "L3 standard for VIM/GUM JCGM 100 Type A/B & expanded uncertainty, ISO 10012 & AIAG MSA %GRR/ndc gates, Codex HACCP 7 principles + ISO 22000:2018 CCP vs OPRP, and GxP/GMP ALCOA+ & ICH Q9/Q10."
tags: [tqr, quality, standard, metrology, gum, vim, msa, haccp, iso-22000, gxp, alcoa]
status: stable
generated: { by: "agent:qm-standards-gaps", at: "2026-12-15T08:15:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: standards
tqr_version: "2027.01.03"
---

# Metrology (VIM/GUM), MSA, HACCP & GxP Compliance

**Spine:** Unverified measurements invalidate every SPC/Cpk claim; unvalidated food/pharma hazard controls create irreversible safety hazards (`ONE_WAY_DOOR`).

## 1. VIM (JCGM 200:2012) & GUM (JCGM 100:2008) Measurement Uncertainty

**Core VIM Distinctions:** *Trueness* = closeness of mean to reference value (systematic bias); *Precision* = closeness of replicate readings (repeatability = same operator/instrument; reproducibility = across operators/conditions); *Accuracy* = trueness + precision; *Metrological Traceability* = unbroken calibration chain to SI units, each link carrying stated uncertainty.

**GUM Uncertainty Budget Procedure:**
1. **Model measurand:** $Y = f(X_1, X_2, \dots, X_N)$ with sensitivity coefficients $c_i = \partial f / \partial X_i$.
2. **Type A standard uncertainty (statistical):** $u_A = s / \sqrt{n}$ from $n$ repeated observations.
3. **Type B standard uncertainty (non-statistical — certs, specs, drift, resolution):**
   - Rectangular (uniform $\pm a$): $u_B = a / \sqrt{3}$ · Triangular ($\pm a$): $u_B = a / \sqrt{6}$ · Calibration cert ($U_{\text{cert}}$ at $k_{\text{cert}}$): $u_B = U_{\text{cert}} / k_{\text{cert}}$.
4. **Combined standard uncertainty (uncorrelated inputs):** $u_c(y) = \sqrt{\sum_{i=1}^N [c_i u(x_i)]^2}$.
5. **Expanded uncertainty:** $U = k \cdot u_c(y)$ (typically $k = 2$ for ~95.45% coverage assuming normal effective degrees of freedom $\nu_{\text{eff}}$ via Welch-Satterthwaite).
6. **Conformity Decision Rules (ISO/IEC 17025:2017 cl. 7.8.6 & ILAC-G8):** Define guard band $w$ before testing (simple acceptance vs binary guard-banded acceptance $T - U$); prefer Test Uncertainty Ratio $\text{TUR} = \frac{\text{Tolerance}}{2U} \ge 4:1$.

## 2. ISO 10012:2003 & AIAG MSA (4th Ed.) Hard Gates

**ISO 10012:2003** governs measurement management systems (metrological confirmation = calibration + verification against metrological requirements, equipment status control, OOT impact investigation).

| MSA Metric | Pass Gate | Conditional Gate | Fail (Block SPC/PPAP) |
| :--- | :---: | :---: | :---: |
| **%GRR** ($\%$ Study Var / $\%$ Tol) | $\le 10\%$ | $10\% < \text{\%GRR} \le 30\%$ (cost/risk justified) | $> 30\%$ |
| **ndc** (Number of Distinct Categories) | $\ge 5$ | $3\text{–}4$ (rough screening only) | $< 5$ for SPC control |
| **Resolution (Discrimination)** | $\le 1/10$ of tolerance or $6\sigma$ | — | $> 1/10$ (masks variation) |
| **Attribute Agreement ($\kappa$)** | $\kappa \ge 0.90$ (or $\ge 0.75$ min) | $0.75 \le \kappa < 0.90$ | $\kappa < 0.75$ |

Compute ANOVA Gage R&R and `ndc` via `qualitas msa` / `tqr quality msa`.

## 3. Codex HACCP (7 Principles) & ISO 22000:2018 (+ Amd 1:2024)

**Codex Alimentarius HACCP (CXC 1-1969, rev. 2020/2022) — 7 Principles** (after 5 preliminary steps: team, product description, intended use, flow diagram, on-site verification):
1. Conduct **Hazard Analysis** (biological, chemical, physical, allergens, radiological).
2. Determine **Critical Control Points (CCPs)** via structured decision tree.
3. Establish validated **Critical Limits** (measurable, absolute pass/fail).
4. Establish **Monitoring System** for each CCP (real-time/continuous preferred).
5. Establish **Corrective Actions** when monitoring shows deviation (hold, segregate, disposition, root cause).
6. Establish **Verification & Validation** procedures (calibration, swab/lab tests, internal audit).
7. Establish **Documentation & Record-Keeping** (traceable batch-to-CCP logs).

**ISO 22000:2018 3-Tier Hazard Control Hierarchy (Dual PDCA):**
- **PRP (Prerequisite Programs — ISO/TS 22002):** Baseline hygiene/GMP environment (sanitation, pest control, zoning).
- **OPRP (Operational PRP):** Targeted control for significant hazards with an *action criterion* (measurable or observable); breach triggers review/correction but not automatic lot destruction.
- **CCP (Critical Control Point):** Essential step with a validated measurable *critical limit*; breach triggers mandatory quarantine and food-safety disposition (`ONE_WAY_DOOR`).

## 4. GxP / GMP Compliance, ALCOA+ Data Integrity & ICH Q9/Q10

Applies to pharmaceutical, biotech, and medical device systems (**EU GMP / Annex 11**, **FDA 21 CFR Part 11/211**, **ISO 13485:2016**):
- **ALCOA+ Data Integrity Invariants:** Every GxP record (electronic or paper) MUST be **A**ttributable (unique user ID, no shared logins), **L**egible, **C**ontemporaneous (recorded at time of action), **O**riginal (true source/certified copy), **A**ccurate — plus **Complete** (including audit trail & failed runs), **Consistent** (synchronized timestamps), **Enduring**, and **Available** across retention period.
- **ICH Q9 (R1) Quality Risk Management:** Formal science-based risk assessment (FMEA, FTA, HACCP, Risk Ranking) with formality scaled to patient risk; mitigates subjectivity.
- **ICH Q10 Pharmaceutical Quality System:** Lifecycle QMS spanning Process Performance Monitoring, CAPA, Change Management, and Management Review.
- **Computerized System Validation (GAMP 5 2nd Ed.):** Risk-based V-model / CSA (IQ Installation, OQ Operational, PQ Performance Qualification), immutable audit trails, dual sign-off on batch release.

## 5. Cross-References

- Execution runbook: [`../../runbooks/haccp-iso22000-and-gxp-audit-runbook.md`](../../runbooks/haccp-iso22000-and-gxp-audit-runbook.md) · Metrology guide: [`../../methodologies/standardization-conformity-certification.md`](../../methodologies/standardization-conformity-certification.md).
- Risk & decision gating: [`../../../decision_making/ccm/README.md`](../../../decision_making/ccm/README.md).
