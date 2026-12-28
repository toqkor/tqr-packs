---
type: Reference
title: "SCI-EX-03: Pearl do-Calculus Confounding and Collider Audit"
description: "Worked causal DAG audit preventing collider bias in observational treatment-effect estimation."
tags: [science, examples, pearl, do_calculus, collider_bias]
status: stable
generated: { by: "sci-subsystems", at: "2026-12-15T14:00:00Z" }
verified: []
stale_after: "2027-06-15"
---

# SCI-EX-03: Pearl `do`-Calculus Confounding & Collider Audit

- **Scenario:** Estimating causal effect of exposure $X$ on outcome $Y$ using observational EHR data, where $Z$ is a post-treatment hospitalization indicator ($X \to Z \leftarrow U \to Y$).
- **DAG Diagnosis:** $Z$ is a **collider** on the path $X \to Z \leftarrow U \to Y$. Conditioning on $Z$ (e.g., restricting the sample to hospitalized patients) opens a spurious non-causal path between $X$ and $U$, inducing Berkson's bias.
- **Correct Identification:** Do *not* condition on $Z$; instead identify a pre-treatment back-door set $W$ blocking $X \leftarrow W \to Y$, computing $P(Y \mid \operatorname{do}(x)) = \sum_w P(Y \mid x, w)P(w)$.
- **Rung Check:** Report explicitly as Rung 2 interventional estimate conditional on untestable no-unmeasured-confounding assumptions, paired with E-value sensitivity.
