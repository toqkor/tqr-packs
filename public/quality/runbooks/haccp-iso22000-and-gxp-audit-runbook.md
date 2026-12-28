---
type: Reference
title: "Runbook — HACCP / ISO 22000:2018 & GxP (ALCOA+) Compliance Audit"
description: "Operational audit and verification runbook for Codex HACCP 7 principles, ISO 22000:2018 PRP/OPRP/CCP control hierarchies, and GxP/GMP ALCOA+ data integrity & ICH Q9/Q10."
tags: [quality, runbook, haccp, iso-22000, gxp, gmp, alcoa, food-safety, audit]
status: stable
generated: { by: "agent:qm-standards-gaps", at: "2026-12-15T08:35:00Z" }
verified: []
stale_after: "2027-06-15"
tqr_version: "2027.01.03"
---

# HACCP / ISO 22000:2018 & GxP (ALCOA+) Compliance Audit Runbook

Normative standard: [`../ccm/standards/metrology_gum_haccp_and_gxp_compliance.md`](../ccm/standards/metrology_gum_haccp_and_gxp_compliance.md) · Edition guard: [`../ccm/standards/standard_edition_precedence_and_migration.md`](../ccm/standards/standard_edition_precedence_and_migration.md).

## Trigger
Pre-certification readiness for **ISO 22000:2018 + Amd 1:2024**, food-safety CCP deviation, pharmaceutical/medical **GxP / ISO 13485:2016** internal audit, or electronic-record data-integrity review (EU GMP Annex 11 / FDA 21 CFR Part 11).

> **Safety Gate (`ONE_WAY_DOOR`):** Any breached CCP Critical Limit, unvalidated GxP system, or ALCOA+ data-integrity falsification halts batch/lot release immediately and escalates to qualified human QA/QP (`WAITING_HUMAN`).

## Track A — Codex HACCP & ISO 22000:2018 Audit

1. **Edition & Context Pre-Flight:** Confirm active **ISO 22000:2018 + Amd 1:2024** (never ISO 22000:2005); verify cl. 4.1/4.2 climate-change determination and PRP foundation (ISO/TS 22002 sanitation, zoning, allergen & pest controls).
2. **Verify 5 Preliminary Steps:** Cross-functional food-safety team charter, product specs, intended use/vulnerable consumers, process flow diagram, and **signed on-site gemba verification** of the flow diagram.
3. **Audit Hazard Analysis & Control Categorization:** Check biological, chemical, physical, allergen, and radiological hazards. Verify crisp separation:
   - **PRP:** general hygiene environment.
   - **OPRP:** targeted control with measurable/observable *action criterion*.
   - **CCP:** essential step with validated, measurable *critical limit* (temperature, pH, $a_w$, metal-detector sensitivity).
4. **Verify Monitoring & Calibration:** Check monitoring frequency, sensor calibration traceability to SI (ISO 10012:2003 / GUM uncertainty), and alarm/interlock poka-yoke tests.
5. **Trace Deviation, Quarantine & Mock Recall:** Sample $\ge 2$ past CCP/OPRP deviations for documented hold, segregation, disposition, root cause, and corrective action; verify traceability mock recall (forward + backward mass balance within target time, typically $\le 4$ hours).
6. **Verify Dual-PDCA Verification & Validation:** Confirm initial validation of every critical limit (scientific study/challenge test) + periodic verification (microbiological swabs, internal audit, management review).

## Track B — GxP / GMP ALCOA+ & ICH Q9/Q10 Audit

1. **ALCOA+ Electronic & Paper Record Audit:** Sample batch records, lab chromatograms/LIMS, and audit trails against all 9 invariants:
   - **Attributable** (unique login; zero shared accounts) · **Legible** · **Contemporaneous** (no backdating) · **Original** (raw data retained, not summary spreadsheets) · **Accurate** · **Complete** (failed/aborted runs & audit trails intact) · **Consistent** (NTP-synced clocks) · **Enduring** · **Available** (tested backup restore).
2. **Computerized System Validation (GAMP 5 2nd Ed.):** Confirm risk-based IQ/OQ/PQ evidence, change-control authorization, role-based access separation (QA vs IT Admin), and disabled delete/overwrite permissions on audit logs.
3. **ICH Q9 (R1) Risk & ICH Q10 PQS Check:** Verify formal risk assessments justify sampling plans, deviations, and change controls; verify CAPA effectiveness, annual Product Quality Review (PQR), and Management Review escalation.
4. **Issue Findings & Close (`author != verifier`):** Classify Critical/Major/Minor findings; require immediate containment on Critical/Major safety or ALCOA+ gaps; verify empirical closure before releasing quarantine.

## Pitfalls
Over-classifying routine hygiene steps as CCPs (dilutes focus on real safety limits); treating OPRPs and CCPs as interchangeable; reviewing only final PDF printouts instead of underlying raw electronic data and audit trails; shared operator accounts on GxP terminals.
