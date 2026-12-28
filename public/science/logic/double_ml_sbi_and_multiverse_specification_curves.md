---
type: Reference
title: "Double/Debiased ML, Simulation-Based Inference & Multiverse Specification Curves"
description: "Formal inferential methods for high-dimensional causal estimation (DML), likelihood-free simulation inference (SBI), and analytical fragility quantification (Multiverse & Specification Curves)."
tags: [science, logic, dml, sbi, multiverse, specification-curve, causal-inference]
status: draft
generated: { by: "agent:sci-sota-webgap", at: "2026-12-15T16:05:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: logic
x-tqr-version: "2027.01.03"
---

# Double/Debiased ML, Simulation-Based Inference & Multiverse Specification Curves

## 1. Double/Debiased Machine Learning (DML)
Naively plugging regularized ML estimators (Lasso, Random Forests, Gradient Boosting) into causal equations introduces regularization bias that destroys $\sqrt{N}$ asymptotic normality. Chernozhukov et al. (2018; 2025) resolve this via two conditions:
1. **Neyman Orthogonality:** Construct score functions $\psi(W; \theta, \eta)$ whose Gateaux derivative with respect to nuisance parameters $\eta$ vanishes at the true $\eta_0$: $\partial_\eta \mathbb{E}[\psi(W; \theta_0, \eta_0)] = 0$.
2. **$K$-Fold Cross-Fitting:** Estimate nuisance models $\hat{\eta}_{-k}$ on out-of-fold splits and evaluate $\psi$ on fold $k$, eliminating overfitting bias while retaining full-sample efficiency (`SCI-R151`).

## 2. Simulation-Based Inference (SBI)
When complex mechanistic simulators yield intractable likelihoods $p(x \mid \theta)$:
- **Neural Posterior / Likelihood-Ratio Estimation (NPE / NRE):** Train amortized neural density estimators on simulated $(\theta, x)$ pairs.
- **Simulation-Based Calibration (SBC):** Verify posterior calibration by checking uniformity of rank statistics across prior-predictive draws before reporting credible intervals (`SCI-R152`).

## 3. Multiverse & Specification-Curve Analysis
- **Purpose:** Expose researcher degrees of freedom by evaluating all *defensible, non-redundant* combinations of data exclusions, covariates, functional forms, and estimators (`SCI-R153`).
- **Anti-Pattern Guard:** Exclude nonsensical specifications to prevent *multiverse p-hacking*; report median effect, IQR, and joint permutation/bootstrap p-values across the curve.
