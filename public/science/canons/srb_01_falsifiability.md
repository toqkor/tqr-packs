---
type: Knowledge
kind: canon-rulebook
rulebook_id: SRB-01
title: "SRB-01: Epistemic Falsification & Causality (SCI-R001..SCI-R020)"
status: draft
verified: []
---

# SRB-01: Epistemic Falsification & Causality

- `SCI-R001` [error]: State explicit falsification criteria (`modus tollens`) for every empirical hypothesis.
- `SCI-R002` [error]: Distinguish core theoretical axioms from auxiliary assumptions (Lakatos).
- `SCI-R003` [error]: Separate associational `P(Y|X)` from interventional `P(Y|do(X))` claims.
- `SCI-R004` [error]: Construct an explicit DAG before selecting adjustment covariates.
- `SCI-R005` [error]: Satisfy the backdoor criterion by blocking all non-causal paths without descendants of exposure.
- `SCI-R006` [error]: Never condition on a collider or post-treatment descendant of exposure and outcome.
- `SCI-R007` [error]: Separate total effect from direct effect when mediators lie on the causal path.
- `SCI-R008` [error]: Verify positivity (overlap) across covariate strata before estimating ATE/ATT.
- `SCI-R009` [error]: State consistency and SUTVA (no interference, well-defined treatment) explicitly.
- `SCI-R010` [error]: Require parallel pre-trends and no anticipation for Difference-in-Differences (DiD).
- `SCI-R011` [error]: Verify IV relevance (`F > 10`), exclusion restriction, and monotonicity.
- `SCI-R012` [error]: Test running-variable density continuity (McCrary) and covariate balance in RDD.
- `SCI-R013` [error]: Quantify unmeasured confounding sensitivity via VanderWeele `E-value` or Rosenbaum bounds.
- `SCI-R014` [error]: Reject reverse-causality ambiguity when temporal ordering is unverified.
- `SCI-R015` [error]: Flag ecological fallacy when group-level correlations are projected onto individuals.
- `SCI-R016` [error]: Flag Simpson's paradox by checking stratified vs. pooled associations.
- `SCI-R017` [error]: Guard against immortal-time bias in longitudinal survival cohorts.
- `SCI-R018` [error]: Avoid Table 2 fallacy by not interpreting adjustment covariates as causal effects.
- `SCI-R019` [error]: Abstain from counterfactual attribution without structural equation justification.
- `SCI-R020` [error]: Treat predictive ML feature importance (SHAP/Gini) as associational, never causal.
