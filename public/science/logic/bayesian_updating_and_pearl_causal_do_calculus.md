---
type: Reference
title: "Bayesian Updating and Pearl Causal do-Calculus"
description: "Probabilistic belief revision via Bayes factors and structural causal models across Pearl's three-rung ladder."
tags: [science, logic, bayesian, pearl, causal_inference, do_calculus]
status: stable
generated: { by: "sci-subsystems", at: "2026-12-15T14:00:00Z" }
verified: []
stale_after: "2027-06-15"
---

# Bayesian Updating & Pearl Causal `do`-Calculus

## 1. Bayesian Confirmation & Model Comparison
- **Posterior Updating:** $P(H \mid E) = \frac{P(E \mid H)\,P(H)}{P(E)}$.
- **Bayes Factor ($BF_{10}$):** $BF_{10} = \frac{P(E \mid H_1)}{P(E \mid H_0)}$ measures relative evidential strength independent of prior odds (Kass & Raftery thresholds: $3$–$20$ positive, $20$–$150$ strong, $>150$ decisive).
- **Likelihood Principle & Cromwell's Rule:** Never assign prior $P(H) \in \{0, 1\}$ to contingent empirical hypotheses; penalize model complexity automatically via marginal likelihood (Bayesian Occam's razor).

## 2. Judea Pearl's 3-Rung Causal Hierarchy
| Rung | Operation | Symbolic Form | Typical Question |
| :---: | :--- | :--- | :--- |
| **1. Association** | Seeing / Observing | $P(Y \mid X = x)$ | "If I observe $X$, what is the distribution of $Y$?" |
| **2. Intervention** | Doing / Experimenting | $P(Y \mid \operatorname{do}(X = x))$ | "If I force $X = x$ via intervention, what happens to $Y$?" |
| **3. Counterfactuals** | Imagining / Retrospecting | $P(Y_x \mid X = x', Y = y')$ | "Given $X=x', Y=y'$ occurred, what would $Y$ have been had $X=x$?" |

## 3. Structural Causal Models (SCM) & Identification
- **Back-Door Criterion:** A set $Z$ blocks all non-causal back-door paths from $X$ to $Y$ without containing descendants of $X$, yielding $P(Y \mid \operatorname{do}(x)) = \sum_z P(Y \mid x, z)P(z)$.
- **Collider Bias Warning:** Conditioning on a common effect (collider $X \to C \leftarrow Y$) opens a spurious path (Berkson's paradox); never adjust blindly for post-treatment variables.
- **Front-Door Criterion & IV:** When unmeasured confounding $U$ blocks back-door adjustment, use an observed mediator $M$ ($X \to M \to Y$) or an exogenous instrument $Z$ satisfying relevance, exclusion, and independence.
