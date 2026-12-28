---
type: Standard
title: "Agentic Test-Time Compute & Sequential Search"
description: "LATS/MCTS, Process Reward Models, POMDP, Thompson Sampling/LinUCB, Active Inference EFE, and 5-Whys circuit breaker for sequential decisions."
tags: [tqr, decision_making, mcts, lats, pomdp, active_inference, bandits]
status: stable
generated: { by: "agent:domain-architect", at: "2026-12-11T12:15:00Z" }
verified:
  - { by: "agent:domain-architect", at: "2026-12-11T12:15:00Z" }
stale_after: "2027-06-11"
ccm_layer: standard
tqr_version: "2026.12.11"
---

# Agentic Test-Time & Sequential Search

## 1. Test-Time Tree Search (LATS / MCTS)
- **Language Agent Tree Search (LATS) / MCTS:** Allocate test-time compute proportional to stakes (`B2–B3`). Expand candidate action trajectories, evaluate intermediate states with a **Process Reward Model (PRM)** or deterministic verifier, and backpropagate UCB1 / PUCT scores:
  $$\text{PUCT}(s, a) = Q(s, a) + c_{\text{puct}} P(a\mid s) \frac{\sqrt{\sum_b N(s,b)}}{1 + N(s,a)}$$
- **Early Pruning:** Prune any branch violating `A01` (Zero-Ruin) or hard constraints immediately.

## 2. POMDP & Belief-State Updates
- When state $s_t$ is partially observed, maintain belief $b_t(s)$ updated via Bayes' rule after observation $o_t$:
  $$b_{t+1}(s') \propto p(o_t\mid s', a_t) \sum_s p(s'\mid s, a_t) b_t(s)$$
- Prefer information-gathering actions when value of information ($\text{VOI} = \mathbb{E}[\max_a U(a\mid o)] - \max_a \mathbb{E}[U(a)]$) exceeds probe cost.

## 3. Contextual Bandits (Thompson Sampling & LinUCB)
- For repeated `TWO_WAY_DOOR` allocation under stationary/slow-drifting rewards:
  - **Thompson Sampling:** Sample $\theta_k \sim \text{Posterior}_k$, pick $\arg\max_k \mathbb{E}[r\mid x, \theta_k]$.
  - **LinUCB:** Pick $\arg\max_k \left( \hat{\theta}_k^\top x + \alpha \sqrt{x^\top A_k^{-1} x} \right)$ for deterministic confidence bounds.

## 4. Active Inference (Expected Free Energy)
- Score policies $\pi$ by Expected Free Energy $G(\pi)$ combining **Epistemic Value** (uncertainty reduction) and **Pragmatic Value** (preferred outcome alignment).

## 5. 5-Whys Circuit Breaker
- After **3 consecutive search/execution failures** without measurable progress, **HARD STOP**, run root-cause 5-Whys, invalidate flawed priors, and pivot or escalate.
