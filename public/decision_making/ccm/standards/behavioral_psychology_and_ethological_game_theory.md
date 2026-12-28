---
type: Standard
title: "Behavioral Psychology & Ethological Game Theory"
description: "L3 standard integrating Kahneman-Tversky prospect theory, Gigerenzer ecological rationality, Maynard Smith ESS ethology, and forensic cognitive debiasing."
tags: [decision_making, behavioral-psychology, prospect-theory, gigerenzer, ethology, game-theory, ess]
status: stable
generated: { by: "agent:sci-cross-domains", at: "2026-12-15T16:20:00Z" }
verified: []
stale_after: "2027-06-15"
x-tqr-ccm-layer: standard
---

# Behavioral Psychology & Ethological Game Theory

## 1. Prospect Theory & Cognitive Debiasing (Kahneman & Tversky)
Human and LLM-assisted judgments systematically deviate from expected-utility axioms under framing, uncertainty, and time pressure:
- **Asymmetric Value Function:** Losses loom roughly `2.0x–2.25x` larger than equivalent gains ($\lambda \approx 2.25$), inducing risk-seeking behavior in the domain of losses (sunk-cost escalation) and premature risk-aversion in gains.
- **Probability Weighting & Base-Rate Neglect:** Decision-makers overweight small tail probabilities (`< 5%`) and underweight base rates (`Outside View`). Counteract via **Reference Class Forecasting** before any `ONE_WAY_DOOR` commitment.
- **Mandatory Debiasing Protocol:**
  1. Separate *System 1* intuitive priors from *System 2* calibrated checks (`Brier`/`Log` scoring).
  2. Run a blind **Pre-Mortem** (Klein): assume catastrophic failure 12 months out and list causal mechanisms.
  3. Enforce **Framing Invariance**: restate every proposal in both *gain* and *loss* frames; reject choices whose preference flips.

## 2. Ecological Rationality & Fast-and-Frugal Heuristics (Gigerenzer)
Under irreducible Knightian uncertainty (`Level 3–4`), complex multi-parameter models often overfit noise; **less-is-more** heuristics exploit environmental structure:
- **Fast-and-Frugal Trees (FFT):** Use ordered, non-compensatory exit cues (`3–5` high-validity signals) for rapid triage (`tqr-decide` Clear/Chaotic fast paths) when computation or data latency is constrained.
- **Take-the-Best & 1/N Rule:** When cue validities are skewed or sample sizes are small, rank by the single most discriminating valid cue or allocate `1/N` equally rather than fitting unstable covariance matrices.

## 3. Ethological Game Theory & Evolutionary Stability (Maynard Smith, Dawkins, Lorenz)
Multi-agent ecosystems, competitive markets, and adversarial protocols obey evolutionary dynamics rather than static one-shot Nash equilibria:
- **Evolutionarily Stable Strategy (`ESS`):** A strategy $I$ is `ESS` if no rare mutant strategy $M$ can invade: either $E(I,I) > E(M,I)$, or $E(I,I) = E(M,I)$ and $E(I,M) > E(M,M)$.
- **Hawk-Dove-Bourgeois & Signaling:** Unconstrained escalation (`Hawk`) destroys collective surplus; conventions (`Bourgeois` ownership/precedence) and costly honest signals (**Handicap Principle**, Zahavi) stabilize coordination without continuous combat.
- **Iterated Cooperation (`Tit-for-Tat` / Generous `TFT`):** In repeated agent interactions, enforce *nice* (never defect first), *provocable* (punish defection immediately), *forgiving* (restore cooperation once repaired), and *transparent* rules.
- **Tinbergen's 4 Questions:** Audit any behavioral or organizational anomaly across *Mechanism* (proximate trigger), *Ontogeny* (learning history), *Function* (adaptive payoff), and *Phylogeny* (legacy path-dependence).

## 4. Legal & Forensic Behavioral Safeguards

| Safeguard | Failure Mode Blocked | Enforcement Gate |
| :--- | :--- | :--- |
| **Primary Artifact Priority** | Hindsight bias & memory reconstruction in eyewitness/anecdotal logs | Require primary runtime/archival evidence (`Genchi Genbutsu`) |
| **Anchoring & Contrast Guard** | First-number anchoring in legal damages or vendor pricing | Independently estimate outside-view range before inspecting anchor |
| **Symmetric Risk Disclosure** | Hidden moral hazard or asymmetric framing in contracts/adjudication | Route through `rostra_scientific_and_legal_adjudication_playbook.md` |

## 5. Operational Checkpoints (`tqr-decide` Integration)
1. **Base-Rate First:** Every `ONE_WAY_DOOR` forecast MUST record its Reference Class base rate before adjusting for case-specific inside-view factors.
2. **ESS Stability Audit:** Multi-agent incentive rules MUST be checked against defector invasion (`Hawk` exploitation) before deployment.
3. **Heuristics vs Optimization:** When sample size $n < 30$ or Knightian uncertainty is `Level 3–4`, prefer Fast-and-Frugal Trees over fragile multi-parameter regression.
4. **Zero Uncalibrated Testimony:** Qualitative claims in legal or scientific arbitration require primary-source corroboration before entering `solve_dung_raw`.

- **Cross-Domain Reference:** [`COGNITIVE_PSYCHOLOGY_LAW_AND_ETHOLOGY_CATALOG.md`](../../library/COGNITIVE_PSYCHOLOGY_LAW_AND_ETHOLOGY_CATALOG.md) · [`rostra_scientific_and_legal_adjudication_playbook.md`](../../playbooks/rostra_scientific_and_legal_adjudication_playbook.md).
