---
type: Reference
title: "Runbook: Lean VSM, OEE, and IT Flow Diagnosis"
description: "Step-by-step operational runbook for calculating Takt, PCE, RTY, OEE, Kanban sizing, Kingman utilization, and Flow Efficiency."
tags: [quality, lean, runbook, vsm, oee, flow, kingman, kanban]
status: stable
generated: { by: "agent:tqr", at: "2026-12-14T09:20:00Z" }
verified: []
stale_after: "2027-06-14"
---

# Runbook: Lean VSM, OEE, and IT Flow Diagnosis

## 1. Pre-Flight Check
- Confirm scope: **Production** (Takt, OEE, Kanban, SMED) or **IT/Software** (Flow Time, %C&A, Kingman $\rho$, CD3/WSJF).
- Verify data integrity: timestamps, shift schedules, and defect/rework counts are from actual Gemba/telemetry, not estimates.

## 2. Production Calculations
1. **Takt Time:** $\text{Takt} = \frac{\text{Net Available Time}}{\text{Customer Demand}}$. Flag any station with Cycle Time $> \text{Takt}$.
2. **OEE:** $\text{OEE} = A \times P \times Q$.
   - Gate: World-class $\ge 85\%$; $< 65\%$ requires immediate **Six Big Losses** Pareto.
3. **Kanban Supermarket:** $N = \lceil \frac{D \cdot LT \cdot (1 + SS)}{C} \rceil$.
4. **SMED Target:** Separate internal vs. external setup; target $> 50\%$ reduction in internal changeover time.

## 3. VSM & IT Flow Calculations
1. **PCE / Flow Efficiency:** $\text{PCE} = \frac{\sum \text{VAT}}{\text{Total LT}} \times 100\%$.
   - Gate: $< 10\%$ indicates severe queue/wait waste; target $> 25\%$.
2. **RTY:** $\text{RTY} = \prod \text{\%C\&A}_i$.
   - Gate: Low RTY with high final yield indicates hidden rework loops.
3. **Kingman Utilization ($\rho$):** $\rho = \frac{\text{Arrival Rate}}{\text{Service Rate}}$.
   - Gate: $\rho > 0.85$ triggers mandatory WIP cap or capacity relief (queueing explosion).
4. **CD3 Prioritization:** $\text{CD3} = \frac{\text{Cost of Delay}}{\text{Duration}}$. Sort backlog descending by CD3.

## 4. Escalation & Output
- Present inputs, formulas, computed values, and gate verdicts.
- If $\rho > 0.85$ or $\text{OEE} < 65\%$ or $\text{PCE} < 10\%$, trigger [`../workflows/lean-vsm-kaizen-pipeline.md`](../workflows/lean-vsm-kaizen-pipeline.md).
