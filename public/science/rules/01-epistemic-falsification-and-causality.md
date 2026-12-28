---
type: Rule
trigger: "On any empirical hypothesis, causal claim, or observational inference in domain:science"
description: "SRB-01: 20 rules (SCI-R001..SCI-R020) enforcing Popperian falsifiability, Pearlian SCM/DAG discipline, and causal identification."
tags: [science, rules, falsification, causality, dag, scm]
status: stable
generated: { by: "agent:sci-domain-core", at: "2026-12-15T14:15:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: rules
x-tqr-version: "2027.01.03"
---

# SRB-01: Epistemic Falsification & Causality (`SCI-R001..SCI-R020`)

- `SCI-R001`: State explicit falsification criteria (`modus tollens`) for every empirical hypothesis.
- `SCI-R002`: Distinguish core theoretical axioms from auxiliary assumptions (Lakatos).
- `SCI-R003`: Separate associational `P(Y|X)` from interventional `P(Y|do(X))` claims.
- `SCI-R004`: Construct an explicit DAG before selecting adjustment covariates.
- `SCI-R005`: Satisfy the backdoor criterion by blocking all non-causal paths without descendants of exposure.
- `SCI-R006`: Never condition on a collider or post-treatment descendant of exposure and outcome.
- `SCI-R007`: Separate total effect from direct effect when mediators lie on the causal path.
- `SCI-R008`: Verify positivity (overlap) across covariate strata before estimating ATE/ATT.
- `SCI-R009`: State consistency and SUTVA (no interference, well-defined treatment) explicitly.
- `SCI-R010`: Require parallel pre-trends and no anticipation for Difference-in-Differences (DiD).
- `SCI-R011`: Verify IV relevance (`F > 10`), exclusion restriction, and monotonicity.
- `SCI-R012`: Test running-variable density continuity (McCrary) and covariate balance in RDD.
- `SCI-R013`: Quantify unmeasured confounding sensitivity via VanderWeele `E-value` or Rosenbaum bounds.
- `SCI-R014`: Reject reverse-causality ambiguity when temporal ordering is unverified.
- `SCI-R015`: Flag ecological fallacy when group-level correlations are projected onto individuals.
- `SCI-R016`: Flag Simpson's paradox by checking stratified vs. pooled associations.
- `SCI-R017`: Guard against immortal-time bias in longitudinal survival cohorts.
- `SCI-R018`: Avoid Table 2 fallacy by not interpreting adjustment covariates as causal effects.
- `SCI-R019`: Abstain from counterfactual attribution without structural equation justification.
- `SCI-R020`: Treat predictive ML feature importance (SHAP/Gini) as associational, never causal.
