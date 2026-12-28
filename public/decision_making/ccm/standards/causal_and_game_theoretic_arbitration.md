---
type: Reference
title: "Causal and Game-Theoretic Arbitration Standard"
description: "L3 standard uniting Pearl SCM do-calculus, Bayesian updating, Nash/Stackelberg equilibria, Counterfactual Regret Minimization, and Dung hypothesis adjudication."
tags: [tqr, decision-making, causality, game-theory, bayes, dung, pearl]
status: draft
generated: { by: "agent:w11-pub-corpora-b", at: "2026-12-25T12:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Causal and Game-Theoretic Arbitration Standard

## 1. Pearl Structural Causal Models (`do(X)`)

Before recommending any operational or architectural intervention, distinguish passive observation from causal effect:

- Construct an explicit directed acyclic graph (DAG) identifying treatment $X$, outcome $Y$, confounders $Z$, mediators $M$, and colliders $C$.
- Satisfy the backdoor criterion by blocking all non-causal paths from $X$ to $Y$ without conditioning on descendants of $X$.
- Update posterior probabilities sequentially via Bayes' rule as interventional probe evidence arrives.

## 2. Game-Theoretic Equilibrium and Regret Control

1. **Sequential Backward Induction:** Model multi-stage strategic interactions using extensive-form game trees to locate credible subgame-perfect equilibria.
2. **Counterfactual Regret Minimization:** In repeated uncertain environments, favor policies that bound cumulative worst-case regret against hindsight benchmarks.
3. **Dung Hypothesis Adjudication:** Encode competing causal explanations and empirical refutations as an argumentation framework $(A, R)$ and extract the unique conflict-free grounded extension via `solve_dung_grounded()`.
