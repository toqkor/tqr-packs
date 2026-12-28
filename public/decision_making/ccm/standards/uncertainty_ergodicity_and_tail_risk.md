---
type: Reference
title: "Uncertainty, Ergodicity, and Tail-Risk Control Standard"
description: "L3 standard governing Ole Peters time-average growth, Fractional Kelly sizing, CVaR_95 tail bounds, Barbell allocation, and Conformal Risk Control abstention."
tags: [tqr, decision-making, ergodicity, kelly, cvar, tail-risk, conformal]
status: draft
generated: { by: "agent:w11-pub-corpora-b", at: "2026-12-25T12:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Uncertainty, Ergodicity, and Tail-Risk Control Standard

## 1. Non-Ergodic Time-Average Growth

Under multiplicative dynamics, ensemble expected value diverges from single-trajectory time-average compounding:

$$g_{time} = \lim_{T \to \infty} \frac{1}{T} \ln\left(\frac{W(T)}{W(0)}\right)$$

- Any bet with an absorbing zero state produces $g_{time} = -\infty$ over repeated cycles regardless of positive single-step expectation.
- Enforce Axiom A01 Zero-Ruin Veto prior to optimizing return or speed.

## 2. Fractional Kelly Sizing and `CVaR_95` Tail Bounds

- Cap position or capacity sizing strictly below full Kelly (typically `0.25x` to `0.50x` Fractional Kelly) to absorb parameter estimation error.
- Measure Conditional Value at Risk (`CVaR_95`) across the worst 5% outcome tail rather than relying solely on Gaussian variance.
- Favor Barbell structures: combine high-stability core reserves with small, strictly bounded convex experiments.

## 3. Conformal Risk Control Abstention

Track prediction-set coverage empirically against calibration sets. Whenever non-conformity scores breach coverage bounds or distribution shift occurs, trigger mandatory abstention rather than issuing overconfident point estimates.
