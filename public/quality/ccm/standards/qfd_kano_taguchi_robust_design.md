---
type: Standard
title: "QFD, Kano Model, Taguchi Robust Design & Inversion-Based AFA Standard"
description: "L3 standard for Kano 5-category VoC + decay law, Akao 4-phase QFD & House of Quality math, Taguchi System-Parameter-Tolerance Design, Quadratic Loss, S/N ratios, Orthogonal Arrays (L4/L8/L9), and Inversion-Based Anticipatory Failure Analysis (AFA)."
tags: [tqr, quality, standard, qfd, kano, taguchi, robust-design, doe, failure-inversion-afa]
status: stable
generated: { by: "agent:qm-standards-gaps", at: "2026-12-15T08:15:00Z" }
verified: []
stale_after: "2027-06-15"
ccm_layer: standards
tqr_version: "2027.01.03"
---

# QFD, Kano Model, Taguchi Robust Design & Inversion-Based AFA

**Spine:** Design quality in upstream (offline quality engineering) so products remain insensitive to uncontrollable noise, rather than fighting defects downstream by inspection or tight tolerances.

## 1. Kano Customer Satisfaction Model & Decay Law

Classify every Voice of Customer (VoC) requirement using paired functional/dysfunctional survey questions into 5 substantive categories (+ `Q` Questionable):

| Code | Category | Absent Behavior | Present Behavior | Design Priority |
| :---: | :--- | :--- | :--- | :--- |
| **M** | **Must-be (Basic)** | Severe dissatisfaction | Neutral (expected) | Non-negotiable gate; failure = market exit |
| **O** | **One-dimensional (Performance)** | Dissatisfaction | Linear satisfaction | Compete on spec/benchmark (QFD targets) |
| **A** | **Attractive (Delighter)** | Neutral (unmissed) | Nonlinear delight | Differentiation wedge & premium margin |
| **I** | **Indifferent** | Neutral | Neutral | Cut scope (Via Negativa; avoid waste) |
| **R** | **Reverse** | Satisfaction | Dissatisfaction | Remove or make opt-in |

- **Kano Decay Law:** Delighters migrate downward over time (`Attractive → One-dimensional → Must-be`). Re-survey VoC on every major release cycle.
- **Satisfaction Coefficients:** $\text{Better} = \frac{A+O}{A+O+M+I}$, $\text{Worse} = -\frac{O+M}{A+O+M+I}$.

## 2. Akao QFD 4-Phase Cascade & House of Quality (HoQ) Math

Quality Function Deployment (Yoji Akao) translates VoC into shop-floor/CI controls across **4 linked phases**:
1. **Phase 1 — Product Planning (HoQ):** Customer Requirements (*WHATs*) → Engineering Characteristics (*HOWs*).
2. **Phase 2 — Part / Component Deployment:** Critical *HOWs* → Part/Module Specifications.
3. **Phase 3 — Process Planning:** Part Specs → Manufacturing/Delivery Process Parameters.
4. **Phase 4 — Production / Control Planning:** Process Parameters → Control Plan, Poka-Yoke, SPC, SOPs.

**House of Quality Quantitative Mechanics:**
- Relationship weights $r_{ij} \in \{0, 1\text{ (weak)}, 3\text{ (moderate)}, 9\text{ (strong)}\}$ between customer need $i$ (importance $w_i \in [1..5]$) and engineering characteristic $j$.
- **Improvement Ratio:** $IR_i = \text{Target Rating}_i / \text{Current Rating}_i$; **Adjusted Weight:** $w_i^* = w_i \cdot IR_i \cdot SP_i$ (sales point $SP_i \in \{1.0, 1.2, 1.5\}$).
- **Technical Importance Rating:** $T_j = \sum_i w_i^* \cdot r_{ij}$ and relative weight $\%T_j = 100 \cdot T_j / \sum_k T_k$.
- **Correlation Roof:** Marks positive (`+`/`++`) synergies and negative (`-`/`--`) trade-offs between *HOWs*. Every `--` cell is an explicit **Technical Contradiction** — solve via structured contradiction resolution rather than accepting compromise.

## 3. Taguchi Offline Quality Engineering (3-Stage Design)

1. **System Design:** Select architecture, physics, materials, or software topology.
2. **Parameter Design (Core Leverage):** Choose nominal settings of controllable **Control Factors** that minimize sensitivity to uncontrollable **Noise Factors** (ambient wear, input drift, load spikes) at *zero* extra unit cost.
3. **Tolerance Design (Last Resort):** Tighten tolerances on high-sensitivity factors *only* when Parameter Design cannot meet the target loss budget, justified by the Quadratic Loss equation.

### Quadratic Loss Function
Traditional goalpost thinking treats any value inside $[LSL, USL]$ as zero loss. Taguchi defines continuous societal/economic loss around target $m$:
- **Nominal-is-Best:** $L(y) = k(y - m)^2$, where $k = A_0 / \Delta_0^2$ ($A_0$ = failure/repair cost at functional tolerance limit $\Delta_0$).
- **Expected Loss over a distribution:** $E[L(y)] = k\left[\sigma^2 + (\mu - m)^2\right]$ — proves centering ($\mu \to m$) and variance reduction ($\sigma \to 0$) directly cut financial loss.
- **Smaller-is-Better:** $L(y) = k y^2$; **Larger-is-Better:** $L(y) = k / y^2$.

### Signal-to-Noise (S/N) Ratios (Always Maximize $\eta$ in dB)

| Objective | Formula (dB) | Use Case |
| :--- | :--- | :--- |
| **Nominal-is-Best (NB)** | $\eta_{NB} = 10 \log_{10}\!\left(\frac{\bar{y}^2}{s^2}\right)$ (or $10\log_{10}(\frac{1}{s^2})$ when mean is tuned via adjustment factor) | Dimension, latency SLA target, voltage |
| **Smaller-is-Better (SB)** | $\eta_{SB} = -10 \log_{10}\!\left(\frac{1}{n}\sum_{i=1}^n y_i^2\right)$ | Defect rate, wear, p99 latency, scrap, emissions |
| **Larger-is-Better (LB)** | $\eta_{LB} = -10 \log_{10}\!\left(\frac{1}{n}\sum_{i=1}^n \frac{1}{y_i^2}\right)$ | Strength, MTBF, throughput, battery life |

### Orthogonal Arrays (Fractional Factorial DOE)
- **$L_4(2^3)$:** 4 runs, up to 3 two-level factors (main-effect screening).
- **$L_8(2^7)$:** 8 runs, up to 7 two-level factors (or 4 factors + 3 interactions).
- **$L_9(3^4)$:** 9 runs, up to 4 three-level factors (captures nonlinear curvature without $3^4=81$ runs).
- **Crossed Array Protocol:** Inner array (control factors) × outer array (compounded extreme noise levels $N_1, N_2$). Select factor levels maximizing mean $\eta$ (Step 1: reduce variance), then shift mean $\bar{y}$ onto target $m$ using an adjustment factor (Step 2). **Mandatory Confirmation Run:** predicted $\hat{\eta}_{\text{opt}}$ must match observed confirmation $\eta$ within confidence bounds before locking specs.

## 4. Inversion-Based Anticipatory Failure Analysis (AFA)

Unlike standard FMEA (which asks *"what could fail?"* and misses coupled rare modes), **Inversion-Based AFA** inverts the question:
1. Formulate the **Inverted Problem:** *"How can we deliberately guarantee this product/service fails catastrophically using only existing system resources?"*
2. Exhaust hidden failure mechanisms (energy, material, timing, software race conditions) and verify via experiments or simulation.
3. Re-invert to eliminate root mechanisms via structured contradiction-resolution principles, constraint separation principles, and Poka-Yoke.

## 5. Tooling & Gates

- Compute Loss Function, S/N ratios, and orthogonal main-effect tables via `qualitas taguchi` / `tqr quality taguchi`.
- Execution guide: [`../../runbooks/qfd-kano-and-taguchi-doe-runbook.md`](../../runbooks/qfd-kano-and-taguchi-doe-runbook.md) · Skill: [`../../skills/robust-design-qfd-taguchi/SKILL.md`](../../skills/robust-design-qfd-taguchi/SKILL.md).
- Cross-domain trade-off synthesis / IFR synthesis: [`../../../ideation/ccm/README.md`](../../../ideation/ccm/README.md).
