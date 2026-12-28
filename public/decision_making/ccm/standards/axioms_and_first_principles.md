---
type: Standard
title: "Constitutional Axioms & First Principles (A01–A15)"
description: "15 non-negotiable constitutional axioms governing all TQR decision-making, arbitration, and autonomous agentic choices."
tags: [tqr, decision_making, axioms, ergodicity, causal, conformal, vsm]
status: stable
generated: { by: "agent:domain-architect", at: "2026-12-11T12:15:00Z" }
verified:
  - { by: "agent:domain-architect", at: "2026-12-11T12:15:00Z" }
stale_after: "2027-06-11"
ccm_layer: standard
tqr_version: "2026.12.11"
---

# 15 Constitutional Axioms (`A01–A15`)

Every decision evaluated by `tqr-decide`, `agentic-decision-crucible`, or `tqr-enterprise` MUST satisfy these 15 invariants:

| ID | Axiom | Formal Invariant / Rule |
| :--- | :--- | :--- |
| **A01** | **Ergodicity & Zero-Ruin** | Never optimize ensemble expected value $\mathbb{E}[X]$ when time-average growth $g = \lim_{T\to\infty}\frac{1}{T}\ln W_T$ faces an absorbing barrier ($W_t \le 0$). Any path with $P(\text{ruin}) > \epsilon_{\text{ruin}}$ is **hard-vetoed** regardless of upside. |
| **A02** | **Reversibility Door Type** | Classify every action as `TWO_WAY_DOOR` (reversible, bounded blast radius $\to$ fast autonomous/4-role execution) or `ONE_WAY_DOOR` (irreversible capital, legal, prod-data, or security commitment $\to$ `WAITING_HUMAN` + pre-mortem). |
| **A03** | **Invention Bypass over Gray Compromise** | When top options trade off critical constraints (false dichotomy), invoke ideation_core Diamond / structured contradiction resolution before settling for a diluted compromise. |
| **A04** | **Ideal Final Result ($I \to \infty$)** | Maximize $\text{Ideality} = \frac{\sum \text{Useful Functions}}{\sum \text{Cost} + \sum \text{Harm}}$; prefer zero-dependency, self-executing mechanisms over coordination-heavy bureaucracy. |
| **A05** | **Conformal Abstention** | When conformal prediction set size $|C_\alpha(x)| > 1$ or predictive entropy exceeds threshold, **abstain and gather evidence** rather than hallucinate false certainty. |
| **A06** | **Causal `do(X)` over Correlation** | Strategic interventions MUST distinguish Pearl L1 association $P(Y\mid X)$ from L2 intervention $P(Y\mid \text{do}(X))$ and L3 counterfactuals; never act on confounded proxies. |
| **A07** | **Calibration & Proper Scoring** | Probabilities MUST be evaluated with strictly proper scoring rules (Brier score, Log loss, ECE) and adjusted for base-rate priors before entering expected-utility calculations. |
| **A08** | **Blind Independent Priors** | In multi-agent tribunals, opening priors and estimates MUST be committed blindly (Sunstein protocol) before cross-exposure to prevent anchoring and cascade bias. |
| **A09** | **Minimax / CFR Regret** | Under Knightian (Level 3–4) uncertainty or adversarial play, minimize worst-case / counterfactual regret ($\min_a \max_s R(a,s)$) rather than brittle point-estimate optimization. |
| **A10** | **Active Inference EFE** | Balance pragmatic value (goal attainment) and epistemic value (information gain) via Expected Free Energy: $G(\pi) = D_{\text{KL}}(q(o\mid\pi)\|p(o)) + \mathbb{E}_{q(s\mid\pi)}[H(p(o\mid s))]$. |
| **A11** | **BATNA Non-Neediness** | Never enter negotiation or vendor commitment without a quantified, verified BATNA and reservation price; walk-away power is a hard prerequisite for ZOPA capture. |
| **A12** | **Eristic Immunity** | Strip rhetorical framing, ad-hominem, strawman, equivocation, and motte-and-bailey moves (Schopenhauer/Povarnin) into canonical ASPIC+/Dung claims before scoring. |
| **A13** | **OODA & Kairos Tempo** | Match decision latency to environment tempo: fast OODA loops on `TWO_WAY_DOOR` operational bets; deliberate Kairos timing on `ONE_WAY_DOOR` strategic windows. |
| **A14** | **VSM `S1–S5` Subsidiarity** | Resolve operational choices at `S1` (local unit) with `S2` anti-oscillation and `S3` audit; escalate to `S4` (strategy) / `S5` (identity/policy) only when local bounds are exceeded. |
| **A15** | **EU AI Act Provenance & Pre-Mortem** | Every high-stakes decision emits an immutable audit trail (Art. 12 logging, Art. 14 human oversight, Art. 15 robustness) plus explicit Pre-Mortem failure modes and kill-criteria. |
