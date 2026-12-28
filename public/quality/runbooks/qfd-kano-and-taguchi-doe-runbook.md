---
type: Reference
title: "Runbook — QFD, Kano VoC & Taguchi Robust Design (DOE) Execution"
description: "Step-by-step operational runbook for Kano VoC classification, Akao House of Quality math, Inversion-Based AFA contradiction resolution, and Taguchi L4/L8/L9 Parameter Design with confirmation run."
tags: [quality, runbook, qfd, kano, taguchi, doe, robust-design, failure-inversion-afa]
status: stable
generated: { by: "agent:qm-standards-gaps", at: "2026-12-15T08:35:00Z" }
verified: []
stale_after: "2027-06-15"
tqr_version: "2027.01.03"
---

# QFD, Kano VoC & Taguchi Robust Design (DOE) Runbook

Normative standard: [`../ccm/standards/qfd_kano_taguchi_robust_design.md`](../ccm/standards/qfd_kano_taguchi_robust_design.md) · Skill: [`../skills/robust-design-qfd-taguchi/SKILL.md`](../skills/robust-design-qfd-taguchi/SKILL.md).

## Trigger
New product/service architecture (DMADV/DFSS), chronic field sensitivity to uncontrollable noise (temperature, load, user variance), or persistent engineering trade-offs in ISO 9001:2015 cl. 8.3 design reviews.

## Procedure

1. **Voice of Customer (VoC) & Kano Survey:** Collect raw customer statements; convert to paired functional/dysfunctional Kano questions. Classify each need as **M** (Must-be), **O** (One-dimensional), **A** (Attractive), **I** (Indifferent), or **R** (Reverse). Cut **I/R**; lock **M** as non-negotiable gates; check Kano Decay Law on prior **A** features.
2. **Build Phase-1 House of Quality (HoQ):**
   - List prioritized *WHATs* with customer weight $w_i \in [1..5]$, Improvement Ratio $IR_i$, and Sales Point $SP_i$ ($w_i^* = w_i \cdot IR_i \cdot SP_i$).
   - Translate into measurable *HOWs* (Engineering Characteristics with units & direction of improvement).
   - Score relationships $r_{ij} \in \{0, 1, 3, 9\}$; compute Technical Importance $T_j = \sum_i w_i^* r_{ij}$ and relative $\%T_j$.
3. **Inspect HoQ Roof & Run Inversion-Based AFA:** For every strong negative correlation (`--`) on the HoQ roof, formulate a **Technical Contradiction** (do not blindly compromise). Run **Inversion-Based Anticipatory Failure Analysis (AFA)**: ask *"how can we guarantee this design fails?"*, enumerate hidden failure modes, and inject Poka-Yoke and structured contradiction-resolution countermeasures before prototyping.
4. **Define P-Diagram & Quadratic Loss Target:** For the top CTQ *HOW*, list Signal ($M$), Control Factors ($A, B, C, \dots$), uncontrollable Noise Factors ($N_1, N_2$), target $m$, tolerance $\Delta_0$, failure cost $A_0$, and loss constant $k = A_0 / \Delta_0^2$. Verify MSA (`%GRR <= 10%`, `ndc >= 5`) via `tqr quality msa` before running trials.
5. **Select Orthogonal Array & Compound Noise:**
   - Choose **$L_4(2^3)$** (3 two-level factors), **$L_8(2^7)$** (up to 7 two-level factors), or **$L_9(3^4)$** (up to 4 three-level factors for curvature).
   - Compound noise into two extreme outer-array conditions ($N_{\text{low}}, N_{\text{high}}$) to keep trial count lean while exposing robustness.
6. **Execute Randomized Trials & Compute S/N Ratios:** Run trials in randomized order; record response $y_{ij}$. Compute **Nominal-is-Best**, **Smaller-is-Better**, or **Larger-is-Better** S/N ratio $\eta$ (dB) and expected loss $E[L(y)] = k[\sigma^2 + (\mu - m)^2]$ via `tqr quality taguchi` / `qualitas taguchi`.
7. **Two-Step Parameter Optimization:**
   - **Step 1 (Maximize $\eta$):** Pick control-factor levels with highest mean S/N ratio to minimize sensitivity to noise.
   - **Step 2 (Tune Mean $\mu \to m$):** Use an adjustment factor (affects mean, weak effect on S/N) to center $\bar{y}$ onto target $m$.
   - Apply **Tolerance Design** *only* if predicted $E[L(y)]$ still exceeds cost-justified target.
8. **Mandatory Confirmation Run & QFD Phase 2–4 Cascade:** Run $\ge 3\text{–}5$ confirmation replicates at optimal settings under extreme noise. Verify observed $\eta_{\text{confirm}}$ agrees with additive model prediction $\hat{\eta}_{\text{opt}}$ (if large discrepancy, strong unmodeled interaction exists → run follow-up factorial). Cascade verified settings into QFD Phases 2–4 (Part Specs, Process Parameters, Control Plan/SPC).

## Pitfalls
Skipping MSA before DOE; failing to randomize trial run order; optimizing mean before maximizing S/N; skipping the confirmation run (hiding factor interactions); jumping straight to expensive Tolerance Design instead of zero-cost Parameter Design.
