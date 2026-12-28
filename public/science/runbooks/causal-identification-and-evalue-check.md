---
type: Reference
title: "Runbook - Causal Identification and VanderWeele E-Value Check"
description: "Step-by-step runbook for verifying causal DAG identification assumptions and computing VanderWeele E-values."
tags: [tqr, science, runbook, causality, e-value, dag]
status: draft
generated: { by: "agent:w11-pub-corpora-b", at: "2026-12-25T12:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Runbook: Causal Identification and VanderWeele E-Value Check

## Procedure

1. **Audit hypothesis falsifiability (`SCI-R001`):**
   ```bash
   tqr science falsifiability \
     --hypothesis "Structured dosing reduces 12-month relapse rate relative to standard care." \
     --falsifier "Refuted if risk difference stays below 5% or p >= 0.05." \
     --observable "12-month relapse rate" \
     --threshold "p < 0.05" --json
   ```
2. **Verify causal DAG rules:** Confirm backdoor paths are closed without conditioning on colliders or post-treatment mediators.
3. **Compute VanderWeele E-value for point estimate and CI bound:**
   ```bash
   tqr science causal --rr 2.5 --ci-low 1.5 --json
   ```
4. **Interpret sensitivity tier:** Flag `HIGH_CONFOUNDING_SENSITIVITY` (`e_value < 1.5`) as insufficient for strong causal claims without experimental replication.
