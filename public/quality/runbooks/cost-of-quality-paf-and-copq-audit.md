---
type: Reference
title: "Runbook — Cost of Quality (PAF) & COPQ Iceberg Audit"
description: "Operational step-by-step runbook for conducting a Feigenbaum/Campanella PAF Cost of Quality & COPQ iceberg audit reconciled with Finance per ISO 10014:2021."
tags: [quality, runbook, coq, copq, paf, iso-10014, finance, audit]
status: stable
generated: { by: "agent:qm-standards-gaps", at: "2026-12-15T08:35:00Z" }
verified: []
stale_after: "2027-06-15"
tqr_version: "2027.01.03"
---

# Cost of Quality (PAF) & COPQ Iceberg Audit Runbook

Normative standard: [`../ccm/standards/cost_of_quality_and_excellence_models.md`](../ccm/standards/cost_of_quality_and_excellence_models.md) · Skill: [`../skills/quality-economics-and-excellence/SKILL.md`](../skills/quality-economics-and-excellence/SKILL.md).

## Trigger
Quarterly Management Review (ISO 9001:2015 cl. 9.3), margin erosion, recurring warranty/incident spikes, or justifying a Prevention/Automation investment under **ISO 10014:2021**.

## Procedure

1. **Charter & Finance Alignment (Pre-Flight):** Pair Quality Lead with a Finance controller (`author != verifier`). Agree on reporting period (quarter/FY), revenue/COGS base, and GL accounts so outputs are P&L-credible (not unverified QA estimates).
2. **Map GL & Operational Accounts into PAF Buckets:**
   - **Prevention ($P$):** quality engineering, QFD/FMEA, poka-yoke, TDD/CI automation design, supplier audits/qualification, training.
   - **Appraisal ($A$):** inspection, lab testing, calibration/MSA, internal/external audits, QA regression, security/code review.
   - **Internal Failure ($IF$):** scrap, rework, re-test, MRB downtime, failed CI/staging rollbacks, yield loss, expedited internal rework.
   - **External Failure ($EF$):** warranty claims, recalls, RMA, SLA penalties, support surge, customer-incident war rooms, concessions, legal claims.
3. **Quantify the Hidden COPQ Iceberg:** Estimate conservatively (and label separately as *imputed hidden COPQ*) lost-margin churn, engineering firefighting hours diverted from roadmap, excess safety-stock carrying cost, and expedited freight.
4. **Compute Deterministic PAF Scorecard:** Run `tqr quality coq` or `qualitas coq` to compute:
   - Total CoQ, CoQ % of Revenue, Cost of Conformance ($P+A$), COPQ ($IF+EF$), COPQ % of Total CoQ, Prevention Share ($P/\text{CoQ}$), External Failure Share ($EF/\text{CoQ}$).
5. **Evaluate Hard Gates:**
   - **Healthy:** Total CoQ $\le 5\text{–}8\%$ revenue, $P/\text{CoQ} \ge 25\%$, $EF/\text{CoQ} \le 10\%$.
   - **Warning:** Total CoQ $8\text{–}15\%$ revenue or $P/\text{CoQ} < 15\%$.
   - **Critical (`ESCALATE`):** COPQ $> 15\%$ revenue or $EF$ trending upward for 2 consecutive quarters.
6. **Pareto Top-3 Failure Drivers & 1-10-100 enterprise Case:** Rank $IF+EF$ line items by Pareto (80/20). For top 3, draft a Prevention countermeasure (poka-yoke, Taguchi parameter design, CI gate, supplier CAPA) showing CAPEX/OPEX, expected COPQ reduction, payback months, and ISO 10014:2021 QMP linkage.
7. **Executive Review & Hoshin Integration:** Present Finance-signed PAF ledger at Management Review (cl. 9.3); promote approved projects onto the Hoshin Kanri X-Matrix with quarterly bowling-chart tracking.
8. **Effectiveness Re-Audit:** Verify actual GL drop in $IF+EF$ after 1–2 quarters; never claim savings from projected hours without hard P&L or freed-capacity proof.

## Pitfalls
Counting appraisal labor as prevention; excluding engineering bug-fixing time in IT organizations; reporting unvalidated "soft savings" without Finance sign-off; cutting Prevention/Appraisal blindly to lower short-term CoQ (causes delayed $EF$ explosion).
