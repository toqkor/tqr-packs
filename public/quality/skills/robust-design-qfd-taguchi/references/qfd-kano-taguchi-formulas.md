---
type: Reference
title: "QFD, Kano, Taguchi Robust Design & MSA Mathematical Reference"
description: "Canonical formulas, orthogonal array layouts (L4/L8/L9), S/N ratios, Taguchi quadratic loss equations, Kano evaluation matrix, and AIAG MSA acceptance thresholds."
tags: [tqr, quality, reference, qfd, kano, taguchi, msa, formulas]
status: stable
generated: { by: "agent:qm-skills-plugin", at: "2026-12-15T08:15:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: domain-reference
tqr_version: "2027.01.03"
---

# QFD, Kano, Taguchi & MSA Mathematical Reference

## 1. Kano Evaluation Matrix (Functional vs. Dysfunctional)

| Functional (Present) \ Dysfunctional (Absent) | Like | Expect | Neutral | Live With | Dislike |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Like** | Q | A | A | A | O |
| **Expect** | R | I | I | I | M |
| **Neutral** | R | I | I | I | M |
| **Live With** | R | I | I | I | M |
| **Dislike** | R | R | R | R | Q |

- **M** = Must-Be (dissatisfier if absent) · **O** = One-Dimensional (linear satisfaction) · **A** = Attractive (delighter) · **I** = Indifferent · **R** = Reverse · **Q** = Questionable.
- **Berger Satisfaction Coefficients:**
  - Extent of Satisfaction (Better): $SI = \frac{A + O}{A + O + M + I}$
  - Extent of Dissatisfaction (Worse): $DI = -\frac{O + M}{A + O + M + I}$

## 2. QFD House of Quality (HoQ) Scoring

For customer requirement $i$ with priority weight $w_i \in [1, 5]$ and relationship strength $r_{ij} \in \{0, 1, 3, 9\}$ to engineering characteristic $j$:

- **Technical Importance:** $T_j = \sum_i w_i \cdot r_{ij}$
- **Relative Technical Weight:** $RT_j = \frac{T_j}{\sum_k T_k} \times 100\%$
- **Improvement Ratio (Competitive Benchmark):** $IR_i = \frac{\text{Target Rating}_i}{\text{Current Rating}_i}$, yielding Adjusted Weight $W_i^* = w_i \cdot IR_i \cdot SP_i$ (where $SP_i \in \{1.0, 1.2, 1.5\}$ is sales point).

## 3. Taguchi Quality Loss Function

- **Nominal-the-Best (Target $m$, functional tolerance $\Delta_0$, failure cost $A_0$):**
  $$k = \frac{A_0}{\Delta_0^2}, \qquad L(y) = k(y - m)^2, \qquad E[L(Y)] = k\left[\sigma^2 + (\mu - m)^2\right]$$
- **Smaller-the-Better ($m = 0$):**
  $$L(y) = k y^2, \qquad E[L(Y)] = k(\sigma^2 + \mu^2)$$
- **Larger-the-Better ($m \to \infty$):**
  $$L(y) = \frac{k}{y^2}, \qquad E[L(Y)] \approx k \cdot \frac{1}{\mu^2}\left(1 + \frac{3\sigma^2}{\mu^2}\right)$$

## 4. Taguchi Signal-to-Noise (S/N) Ratios (dB)

| Objective | Formula ($\eta$ in dB) | Optimization Rule |
| :--- | :--- | :--- |
| **Nominal-the-Best (NTB)** | $\eta = 10 \log_{10}\!\left(\frac{\bar{y}^2}{s^2}\right)$ | Maximize $\eta$, then shift $\bar{y} \to m$ via scaling factor |
| **Smaller-the-Better (STB)** | $\eta = -10 \log_{10}\!\left(\frac{1}{n}\sum_{i=1}^n y_i^2\right)$ | Maximize $\eta$ (drives $\sum y_i^2 \to 0$) |
| **Larger-the-Better (LTB)** | $\eta = -10 \log_{10}\!\left(\frac{1}{n}\sum_{i=1}^n \frac{1}{y_i^2}\right)$ | Maximize $\eta$ (drives $\sum y_i^{-2} \to 0$) |

- **Predicted Confirmation S/N:** $\hat{\eta}_{\text{opt}} = \bar{\eta} + \sum_{f=1}^{p} (\bar{\eta}_{f,\text{opt}} - \bar{\eta})$.

## 5. Standard Orthogonal Arrays (L4, L8, L9)

- **`L4(2^3)`:** 4 runs, up to 3 two-level factors (`(1,1,1), (1,2,2), (2,1,2), (2,2,1)`). Screening main effects only (col 3 aliases $A \times B$).
- **`L8(2^7)`:** 8 runs, up to 7 two-level factors (Resolution III saturated, or Resolution IV with 4 factors isolating main effects from 2-factor interactions).
- **`L9(3^4)`:** 9 runs, up to 4 three-level factors (captures quadratic curvature across 3 levels: low / mid / high).

## 6. AIAG MSA 4th Ed. Gage R&R & GUM Uncertainty Gates

- **Gage Repeatability & Reproducibility:**
  $$\sigma_{GRR} = \sqrt{EV^2 + AV^2}, \qquad TV = \sqrt{\sigma_{GRR}^2 + PV^2}$$
  $$\%GRR_{SV} = \frac{\sigma_{GRR}}{TV} \times 100\%, \qquad \%GRR_{Tol} = \frac{6\sigma_{GRR}}{USL - LSL} \times 100\%, \qquad ndc = \left\lfloor 1.41 \frac{PV}{\sigma_{GRR}} \right\rfloor$$
- **Decision Gates:**
  - `%GRR < 10%` and `ndc >= 5`: **PASS** (acceptable).
  - `10% <= %GRR <= 30%`: **CONDITIONAL** (risk-based waiver + remediation).
  - `%GRR > 30%` or `ndc < 5`: **FAIL** (block DOE / SPC decisions).
- **JCGM 100 (GUM) Combined & Expanded Uncertainty:**
  $$u_c(y) = \sqrt{\sum_i \left(\frac{\partial f}{\partial x_i} u(x_i)\right)^2}, \qquad U = k \cdot u_c(y) \quad (k = 2 \approx 95\%\text{ confidence})$$
