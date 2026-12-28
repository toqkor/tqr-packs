---
type: Reference
title: Decision Frameworks Comparison Matrix (2026)
description: Structured side-by-side comparison matrices of mathematical, statistical, causal, game-theoretic, MCDA, argumentation, and governance decision frameworks for AI/LLM/Agentic systems.
tags: [decision-making, comparison-matrix, sota-2026, mcda, active-inference, conformal-prediction, game-theory, governance]
status: stable
generated: { by: "agent:web-sota", at: "2026-12-11T12:18:00Z" }
verified: [{ by: "agent:web-sota", at: "2026-12-11T12:18:00Z" }]
stale_after: "2027-06-11"
ccm_layer: domain-research
tqr_version: "2026.12.11"
---

# Decision Frameworks Comparison Matrix (2026)

This reference provides comparative selection matrices across the 6 decision-making pillars covered in `sota_agentic_decision_systems_dec2026.md`.

---

## 1. Deliberative Search & Sequential Uncertainty (Pillars 1–2)

| Framework | Mathematical Basis | Guarantees | Compute / Latency | Primary Failure Mode | Best-Fit Regime |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **RLVR + Long-CoT** | Policy-gradient RL (GRPO/PPO) on verifiable rewards | Empirical accuracy gain on verifiable domains | Medium–High (token-linear) | "Overthinking" past ~7K tokens; unverified open-ended drift | Math, code, formal synthesis with unit tests |
| **LATS / MCTS + PRM** | UCB1/PUCT tree search + step-level Process Reward Model | Asymptotic tree exploration; dense step credit | High (branching factor $\times$ depth) | PRM reward hacking unless GenPRM/code-verified | Tool-using agents, stateful environments needing rollback |
| **RAP (World-Model Planning)** | LLM as policy + generative world model + MCTS | Sub-goal lookahead before commitment | High | World-model hallucination compounding over horizon | Multi-step planning with predictable state transitions |
| **POMDP / Contextual Bandits** | Belief-state DP; Thompson Sampling / LinUCB | Sub-linear regret $\mathcal{O}(\sqrt{T \ln T})$ (stationary) | Low–Medium (online updates) | Non-stationarity, unobserved confounders | Model/prompt routing, A/B experimentation, online triage |
| **Hedge / EXP3 / CFR** | Multiplicative weights; counterfactual regret minimization | Worst-case no-regret; Nash convergence (2p0s) | Low (Hedge/EXP3) to High (CFR) | Slow convergence in huge continuous action spaces | Adversarial routing, imperfect-information games |
| **Active Inference (EFE)** | Variational Free Energy + Epistemic/Pragmatic $G(\pi)$ | Unified exploration-exploitation without $\epsilon$-greedy | Medium (rollout over policies) | Subjective generative-model misspecification | Robotics, interactive inquiry, data-efficient world modeling |
| **Conformal Risk Control (CRC)** | Distribution-free calibration over monotone loss $\mathcal{L}$ | Finite-sample $\mathbb{E}[\mathcal{L}] \le \alpha$ (exchangeable) | Very Low ($\mathcal{O}(n)$ 1D search) | Exchangeability violation under covariate/time shift | Abstention gates, hallucination bounds, LLM-as-Judge |

---

## 2. Causal, Game-Theoretic & Social-Choice Systems (Pillar 3)

| Framework | Core Mechanism | Guarantees / Axioms | Failure Mode / Vulnerability | Best-Fit Regime |
| :--- | :--- | :--- | :--- | :--- |
| **Pearl SCM (`do(X)` L1–L3)** | Directed Acyclic Graph + graph surgery + Abduction-Action-Prediction | Exact identifiability via d-separation / backdoor | Unobserved confounding; wrong DAG topology | Root-cause incident replay, policy intervention, Simpson's Paradox |
| **CDT vs. FDT** | Physical `do(A)` (CDT) vs. logical algorithm correlation (FDT) | Pareto-superior cooperation among correlated/twin agents (FDT) | CDT defects against twin agents; FDT requires correlation model | Multi-agent coordination with shared weights/prompts |
| **Nash / Stackelberg / Correlated Eq.** | Mutual best-response / Leader-follower commitment / Shared signal | Stability against unilateral deviation | Multiple equilibria; Stackelberg exploits follower if misaligned | Principal-agent orchestrator design, market equilibrium |
| **VCG Mechanism** | Truthful auction charging externality imposed on others | Dominant-strategy incentive compatibility (DSIC) | Collusion, prompt injection, sycophancy in LLM bidders | Compute/API budget allocation among competing agents |
| **Shapley Attribution** | Marginal contribution averaged over all $2^n$ coalitions | Efficiency, Symmetry, Dummy, Additivity | $\mathcal{O}(2^n)$ exact cost (needs sampling/interventional pruning) | Fair credit/fault attribution across multi-agent pipelines |
| **Social Choice (Condorcet / Borda / QV)** | Pairwise majority / Rank-sum / Quadratic preference intensity | Condorcet consistency; Arrow trade-off awareness | Condorcet cycles; strategic voting manipulation | Multi-evaluator aggregation (*Voting-as-Evaluation*), committee consensus |

---

## 3. Formal MCDA & Computational Argumentation (Pillar 4)

| Framework | Core Mechanism | Guarantees / Strengths | Failure Mode | Best-Fit Regime |
| :--- | :--- | :--- | :--- | :--- |
| **Rezaei BWM** | Minimax LP over $2n-3$ Best/Worst comparisons | Explicit Consistency Ratio (CR); fewer comparisons than AHP | Assumes criteria independence (unless coupled w/ Choquet) | Weighting 3–9 architectural/product criteria or agent axes |
| **TOPSIS / VIKOR / PROMETHEE II** | Ideal distance / Compromise $(S, R)$ / Net outranking flow | Deterministic, auditable rankings; sensitivity analysis | Rank reversal (TOPSIS) if alternatives change | Comparing discrete candidate architectures/vendors |
| **Choquet Integral** | Non-additive integration over fuzzy capacities | Models criteria synergy and redundancy | Capacity identification requires $2^n$ parameters or LP/GA | Portfolio/system trade-offs with coupled metrics |
| **Dung Abstract AF** | Directed attack graph $(A, R)$ -> grounded/preferred/stable | Unique minimal skeptical extension (grounded); reinstatement | Ignores internal argument structure unless instantiated | Adjudicating conflicting claims in multi-agent debates |
| **ASPIC+ (`LLM-ASPIC+`)** | Strict/defeasible rules + asymmetric attacks + preferences | Logical consistency; separates LLM generation from symbolic ruling | Formalizing natural-language premises can lose nuance | High-stakes legal, medical, and architectural tribunals |
| **BFT Debate (SAC + W-MSR + Blind Commit)** | Independent pre-commit + receiver-side anchored scoring | Contains **Endogenous Byzantine Fault** contagion | Higher token cost (parallel blind openings + cross-exam) | Adversarial review, red-teaming, anti-sycophancy tribunals |

---

## 4. Ergodicity, Risk & Operational Governance (Pillar 5)

| Framework | Core Metric / Invariant | Guarantees | Failure Mode | Best-Fit Regime |
| :--- | :--- | :--- | :--- | :--- |
| **Ergodicity Economics & Fractional Kelly** | Time-average log growth $\mathbb{E}[\ln(1+fR)]$ | Zero-ruin under multiplicative sequential bets | Parameter-estimation overbetting (mitigated by $0.25$–$0.5\times$ Kelly) | Capital allocation, irreversible resource bets, compute budgets |
| **Taleb Barbell + CVaR** | Bounded left-tail $\text{CVaR}_\alpha$ + convex upside | Caps catastrophic drawdown while keeping optionality | Underperforms in steady low-volatility mean-reversion | High-uncertainty R&D, tail-risk hedging |
| **Savage Minimax Regret** | $\min_a \max_s [\max_{a'} u(a',s) - u(a,s)]$ | Robust under Knightian (non-probabilistic) uncertainty | Can be overly conservative if one state has extreme regret | Architecture choices with unquantifiable future shifts |
| **OODA + VSM (`S1–S5`) + Bezos Doors** | Tempo + Cybernetic subsidiarity + Type-1/Type-2 split | Prevents central bottleneck; isolates irreversible bets | Bureaucracy if Type-2 doors get Type-1 gates | Org/swarm routing, escalation policies, incident response |
| **DMN+FEEL / OPA / Cedar / Z3** | Declarative tables, Rego/Cedar policies, SMT proofs | Deterministic auditability; formal invariant proofs | Policy drift if decoupled from runtime code | **EU AI Act Art. 12/14/15** compliance, hard safety invariants |

---

## 5. Regime-to-Framework Quick Selector (Cynefin × Reversibility)

| Regime | Door Type | Recommended Stack |
| :--- | :--- | :--- |
| **Clear / Complicated, Low Uncertainty** | Two-Way Door | Fast System-1 + `DMN`/`OPA`/`Cedar` policy check + `rationale-engine` |
| **Complicated, Multi-Criteria Trade-off** | One-Way or Two-Way | `Rezaei BWM` + `VIKOR`/`TOPSIS` ($\pm 15\%$ sensitivity) + `Z3` constraint guard |
| **Complex, High Epistemic Uncertainty** | Two-Way Door | `Active Inference (EFE)` / `Contextual Bandits` + `Conformal Risk Control` abstention gate |
| **Complex / Adversarial, High Stakes** | One-Way Door | `Sunstein Blind Pre-Commit` + `rostra` (`Dung`/`ASPIC+`) + `SAC` + `Pre-Mortem` + `CVaR`/Fractional Kelly |
| **Incident / Post-Mortem Attribution** | Retrospective | `causal-do` (`do(X)` + `Counterfact-Replay` + `Shapley-Fault`) + `EU AI Act Art. 12` log |
