---
type: Standard
title: Causal Inference and Falsification Gates Standard
description: Normative standard enforcing Judea Pearl's 3-rung Causal Hierarchy (do(X)), Bradford Hill viewpoints, and strict falsification gates.
tags: [science, causality, pearl, do-calculus, bradford-hill, falsification]
status: draft
generated: { by: "antigravity:sci-deep-research", at: "2026-12-15T14:00:00Z" }
verified: []
stale_after: "2027-06-15"
tqr_version: "2027.01.03"
---

# Causal Inference and Falsification Gates Standard

## 1. Principle
Correlational evidence cannot establish intervention effects without explicit structural assumptions. All causal claims in `domain:science` MUST be gated by **Judea Pearl's 3-Rung Causal Hierarchy** (`DOI:10.1145/3241036`) and **Bradford Hill's causal viewpoints** (`DOI:10.1177/003591576505800503`).

## 2. Judea Pearl's 3-Rung Causal Hierarchy
1. **Rung 1 — Association (`P(y|x)`):** Passive observation, correlation, and predictive modeling. *Gate:* Never phrase Rung-1 findings as causal ("X causes Y", "X reduces Y"). Use associational language ("X correlates with Y", "X predicts Y").
2. **Rung 2 — Intervention (`P(y|do(x))`):** Experimental manipulation (RCTs) or observational causal identification via Directed Acyclic Graphs (DAGs), back-door/front-door adjustment, instrumental variables, or difference-in-differences. *Gate:* Must state the identification strategy and unmeasured-confounding assumptions.
3. **Rung 3 — Counterfactuals (`P(y_x | x', y')`):** Individual-level retrospective queries requiring a fully specified Structural Causal Model (SCM) and functional equations. *Gate:* Flag as model-dependent unless structural equations are empirically validated.

## 3. Bradford Hill Viewpoints (Observational Triage)
When evaluating non-randomized epidemiological or observational evidence, assess all 9 Bradford Hill viewpoints:
1. **Temporality** (mandatory: cause must precede effect)
2. **Strength** of association (and absence of trivial confounding)
3. **Consistency** across independent populations and methods
4. **Biological Gradient** (dose-response relationship)
5. **Plausibility** & **Coherence** with established mechanisms
6. **Specificity**, **Experiment** (natural/quasi-experiments), and **Analogy**

## 4. Mandatory Falsification & Bias Gates
- **Pre-Specified Null & Alternative:** Every confirmatory claim must state what empirical observation would falsify the hypothesis.
- **Collider & Selection Bias Check:** Verify that conditioning on post-treatment variables or selection nodes does not induce spurious associations (Berkson's paradox).
- **Sensitivity Analysis:** Quantify how strong an unmeasured confounder would need to be (e.g., E-value) to explain away an observational Rung-2 estimate.
- **Multiple-Testing Control:** Require FDR (Benjamini-Hochberg) or FWER correction whenever testing multiple endpoints without prior registration.

## 5. Verification Gate
- Any draft upgrading a Rung-1 correlation to a Rung-2 causal claim without an RCT, natural experiment, or explicit DAG identification is **BLOCKED** until downgraded or properly identified.
- Require explicit separation between *confirmatory* (preregistered) and *exploratory* (hypothesis-generating) analyses in all statistical summaries.
- Reject causal graphs that omit plausible common causes (confounders) or condition on mediators when estimating total causal effects.

## 6. Epistemic Language Rules
- **Rung 1 (Association):** Use *"is associated with"*, *"correlates with"*, *"predicts"*.
- **Rung 2 (Intervention):** Use *"increases/reduces under intervention"*, *"causes"* (only when identification assumptions hold).
- **Rung 3 (Counterfactual):** State explicit structural model assumptions before making *"would have"* claims.
