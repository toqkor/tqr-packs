---
type: Reference
title: "SOP: Experimental Design, Causal DAG & Power Audit"
description: "Step-by-step SOP for auditing causal identification, statistical power, SESOI/TOST equivalence, multiplicity, and sensitivity analysis."
tags: [science, runbook, sop, causality, dag, power, tost]
status: stable
generated: { by: "agent:sci-domain-core", at: "2026-12-15T14:20:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: runbooks
x-tqr-version: "2027.01.03"
---

# SOP: Experimental Design & Power Audit

1. **Causal Structure (`DAG`):** Map treatment, outcome, confounders, mediators, and colliders; verify backdoor criterion and ban collider conditioning (`SCI-R003..R007`).
2. **Pre-Registration & SESOI:** Confirm locked primary endpoint, $\alpha$, target power ($1 - \beta \ge 0.80$), and Smallest Effect Size of Interest (`SCI-R021..R023`).
3. **Equivalence & Multiplicity:** Replace `p > 0.05` null claims with `TOST` against `[-\Delta, +\Delta]`; verify Holm-Bonferroni or Benjamini-Hochberg adjustments (`SCI-R024`, `SCI-R027`).
4. **Missingness & Estimators:** Classify `MCAR`/`MAR`/`MNAR`; verify ITT primary analysis, cluster-robust SEs, and parametric assumptions (`SCI-R031..R036`).
5. **Sensitivity Check:** Compute `E-value` or Rosenbaum bounds for observational estimates and verify exact sample denominators (`SCI-R013`, `SCI-R040`).
