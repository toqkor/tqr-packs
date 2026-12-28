---
type: Reference
title: "Experimental & Causal Inference Methodology"
description: "Deep methodology for RCTs, quasi-experiments, Pearlian SCM/DAGs, power analysis, equivalence testing, and sensitivity analysis in domain:science."
tags: [science, methodology, causality, experimental-design, scm, rct, power-analysis]
status: stable
generated: { by: "agent:sci-domain-core", at: "2026-12-15T14:00:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: methodologies
x-tqr-memory-class: semantic
x-tqr-version: "2027.01.03"
---

# Experimental & Causal Inference Methodology

## 1. Epistemic Foundation: Ladder of Causation
1. **Association ($P(Y|X)$):** Descriptive or predictive correlation; insufficient for policy or intervention claims.
2. **Intervention ($P(Y|do(X))$):** Requires randomization or explicit identification (backdoor, frontdoor, instrumental variable, regression discontinuity, or difference-in-differences).
3. **Counterfactual ($P(Y_x|X', Y')$):** Individual-level causal attribution requiring structural equation assumptions.

## 2. Identification & DAG Discipline
- **Backdoor Criterion:** Select adjustment set $Z$ that blocks all backdoor paths from treatment $X$ to outcome $Y$ without containing descendants of $X$.
- **Collider & Mediator Guard:** Never condition on a common effect (collider) or post-treatment mediator when estimating total effect; doing so induces Berkson's bias or overcontrol bias.
- **Quasi-Experimental Assumptions:**
  - *DiD:* Verify parallel pre-trends and absence of anticipation effects.
  - *IV:* Verify relevance ($F > 10$ / weak-IV robust CIs), exclusion restriction, and monotonicity.
  - *RDD:* Verify continuity of running variable density (McCrary test) and covariate balance at cutoff.

## 3. Experimental Design & Statistical Power
- **Pre-Registration:** Lock primary endpoint, alpha ($\alpha$), target power ($1 - \beta \ge 0.80$), smallest effect size of interest (SESOI), and stopping rules before data collection.
- **Equivalence & Non-Inferiority:** Use Two One-Sided Tests (`TOST`) against SESOI bounds $[-\Delta, +\Delta]$ rather than interpreting $p > 0.05$ as evidence of no effect.
- **Multiplicity & Uncertainty:** Control FWER (Holm-Bonferroni) or FDR (Benjamini-Hochberg) across confirmatory endpoints; report effect sizes with 95% CI alongside exact $p$-values.
- **Sensitivity Analysis:** Compute Rosenbaum bounds or VanderWeele's `E-value` for observational studies to quantify how strong an unmeasured confounder would need to be to nullify the estimate.
