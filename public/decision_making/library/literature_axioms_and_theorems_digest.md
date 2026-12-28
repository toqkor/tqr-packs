---
type: Reference
title: Literature Axioms, Theorems, and Decision Primitives Digest
description: Formal axioms, theorems, guarantees, and algorithmic decision-making primitives synthesized from the 22-work open-access decision-making corpus.
tags: [decision-making, axioms, theorems, formal-methods, active-inference, conformal-prediction, bandits, ergodicity]
status: stable
generated: { by: "agent:lit-harvester", at: "2026-12-11T12:16:00Z" }
---

# Literature Axioms & Theorems Digest

Grounded synthesis of formal theorems, guarantees, and architectural primitives across the 22 converted open-access works in `${USER_HOME}/ideation/literatura/decision-making/`.

---

## 1. Sequential Decision-Making & Bandit Regret Theory
*Sources: `reinforcement_learning_sutton_barto_2nd_ed.md`, `bandit_algorithms_lattimore_szepesvari.md`, `multi_armed_bandits_intro_slivkins_2019.md`*

- **Bellman Optimality Equations (MDP):**
  - Optimal state-value: $v_*(s) = \max_{a \in \mathcal{A}(s)} \sum_{s', r} p(s', r \mid s, a)\,[r + \gamma v_*(s')]$.
  - Optimal action-value: $q_*(s, a) = \sum_{s', r} p(s', r \mid s, a)\,[r + \gamma \max_{a'} q_*(s', a')]$.
  - **Policy Improvement Theorem:** If $\pi'(s) = \arg\max_a q_\pi(s, a)$ achieves $q_\pi(s, \pi'(s)) \ge v_\pi(s)$ for all $s \in \mathcal{S}$, then $v_{\pi'}(s) \ge v_\pi(s)$ everywhere.
- **Lai–Robbins Asymptotic Lower Bound (Stochastic Bandits):**
  - Any uniformly good policy incurs asymptotic regret $\liminf_{n \to \infty} \frac{R_n}{\ln n} \ge \sum_{i : \Delta_i > 0} \frac{\Delta_i}{\mathrm{KL}(\nu_i \| \nu^*)}$, where $\Delta_i = \mu^* - \mu_i$ is the suboptimality gap.
- **UCB1 / Optimism in the Face of Uncertainty:**
  - Selecting $A_t = \arg\max_a \left(\hat{\mu}_a(t) + \sqrt{\frac{2 \ln t}{N_a(t)}}\right)$ achieves problem-dependent regret $O\left(\sum_{\Delta_i > 0} \frac{\ln T}{\Delta_i}\right)$ and minimax regret $O(\sqrt{KT \ln T})$.
- **EXP3 / Adversarial Bandits:**
  - Exponential-weight exploration-exploitation achieves minimax-optimal $O(\sqrt{KT \ln K})$ expected regret without stochastic reward assumptions.

---

## 2. Distribution-Free Uncertainty Quantification & Risk Control
*Sources: `conformal_prediction_gentle_intro_angelopoulos_bates.md`, `conformal_risk_control_angelopoulos_bates.md`*

- **Split Conformal Coverage Guarantee (Theorem):**
  - Given exchangeable calibration pairs $(X_1, Y_1), \dots, (X_n, Y_n)$ and test point $(X_{n+1}, Y_{n+1})$ with nonconformity score $s(X, Y)$, setting $\hat{q}$ as the $\lceil (n+1)(1-\alpha) \rceil / n$ empirical quantile of $\{s(X_i, Y_i)\}_{i=1}^n$ yields the prediction set $\mathcal{C}(X_{n+1}) = \{y : s(X_{n+1}, y) \le \hat{q}\}$ satisfying:
    $$1 - \alpha \le \mathbb{P}(Y_{n+1} \in \mathcal{C}(X_{n+1})) \le 1 - \alpha + \frac{1}{n+1}.$$
- **Conformal Risk Control (Theorem 1):**
  - For any bounded, non-increasing loss $\ell(\mathcal{C}_\lambda(X), Y) \in (-\infty, B]$ in threshold $\lambda$, choosing $\hat{\lambda} = \inf\left\{\lambda : \frac{n}{n+1}\hat{R}_n(\lambda) + \frac{B}{n+1} \le \alpha\right\}$ guarantees finite-sample expected risk control $\mathbb{E}[\ell(\mathcal{C}_{\hat{\lambda}}(X_{n+1}), Y_{n+1})] \le \alpha$ for arbitrary exchangeable data and any underlying black-box model.

---

## 3. Formal Decision Theory, Active Inference & Ergodicity Economics
*Sources: `functional_decision_theory_yudkowsky_soares_2017.md`, `reframing_expected_free_energy_active_inference_2024.md`, `active_inference_discrete_first_principles_2025.md`, `ergodicity_evaluating_gambles_peters_adamou_2016.md`, `ergodicity_st_petersburg_peters_2011.md`*

- **Functional Decision Theory (FDT) Core Axiom:**
  - A rational agent chooses the action $a^*$ that maximizes expected utility conditioned on the counterfactual output of its own decision function $f(\cdot)$ across all logical/physical instantiations of that function (including predictors and isomorphic copies), rather than causal-only intervention $\mathrm{do}(A=a)$ (CDT) or pure evidential conditioning (EDT). This resolves Newcomb's problem (one-boxing), Twin Prisoner's Dilemma (cooperating), and counterfactual mugging.
- **Active Inference & Expected Free Energy (EFE) Unification:**
  - Under `arXiv:2402.14460`, four standard EFE formulations (Risk + Ambiguity, Epistemic + Pragmatic Value, Information Gain + Extrinsic Value, and KL-divergence to preferred trajectories) are mathematically unified when prior preferences $P(o)$ are consistent with the generative model $P(o, s \mid \pi)$:
    $$G(\pi) = \underbrace{D_{\mathrm{KL}}\big[Q(o \mid \pi) \,\|\, P(o)\big]}_{\text{Risk (Pragmatic)}} + \underbrace{\mathbb{E}_{Q(s \mid \pi)}\big[H(P(o \mid s))\big]}_{\text{Ambiguity (Epistemic)}}.$$
  - Under `arXiv:2511.20321`, discrete-state active inference is derived directly via constrained KL-divergence minimization and mean-field variational updates without requiring metaphysical Free Energy Principle assumptions.
- **Ergodicity Economics & Time-Average Growth Criterion:**
  - Expected value $\langle x(t) \rangle$ (ensemble average) diverges from the time-average growth rate $\bar{g} = \lim_{T \to \infty} \frac{1}{T} \ln \frac{x(T)}{x(0)}$ for multiplicative / non-ergodic dynamics.
  - **Ergodic Transformation Principle:** Maximize the time-average growth rate of the dynamic invariant (e.g., $\mathbb{E}[\Delta \ln x]$ for multiplicative wealth, recovering Kelly-optimal sizing and resolving the St. Petersburg paradox without arbitrary utility curves). Under leverage (`arXiv:1101.4548`), optimal leverage maximizes time-average growth and strictly penalizes over-leveraging where ensemble expectation remains positive while time-average growth turns negative.

---

## 4. Agentic LLM Reasoning, Planning & Multi-Agent Protocols
*Sources: `react_synergizing_reasoning_acting_yao_2022.md`, `tree_of_thoughts_yao_2023.md`, `reflexion_verbal_reinforcement_shinn_2023.md`, `rap_reasoning_via_planning_hao_2023.md`, `lats_language_agent_tree_search_zhou_2023.md`, `multiagent_debate_du_2023.md`, `generative_agents_park_2023.md`*

- **ReAct (Reason + Act Interleaving):** Interleaving verbal reasoning traces $r_t$ with environment actions $a_t$ and observations $o_t$ grounds internal chain-of-thought in external state, reducing hallucination and error propagation.
- **Tree of Thoughts (ToT):** Replaces single-path decoding with deliberate search (BFS/DFS) over coherent intermediate "thought" states evaluated by LLM self-critique/value heuristics.
- **RAP (Reasoning via Planning):** Re-casts the LLM as both a policy and a world model inside Monte Carlo Tree Search (MCTS), simulating future state transitions and rewards before committing to actions.
- **LATS (Language Agent Tree Search):** Unifies ReAct, ToT, RAP, and Reflexion into a single MCTS loop with UCT selection, LM-powered value estimation, external environment feedback, and verbal self-reflection on failed branches.
- **Reflexion:** Uses episodic verbal self-reflection stored in memory as a non-parametric policy gradient signal across trials without weight updates.
- **Multi-Agent Debate & Generative Agents:** Iterative multi-agent critique (`arXiv:2305.14325`) converges toward higher factual/mathematical accuracy; memory-stream + reflection + hierarchical planning (`arXiv:2304.03442`) sustains coherent long-horizon agent behavior.

---

## 5. Strategic Reasoning, Causal LLMs & MCDA
*Sources: `game_theory_meets_llms_survey_2025.md`, `llm_strategic_reasoning_survey_2024.md`, `causal_reasoning_llms_survey_2025.md`, `causal_reasoning_llms_frontier_kiciman_2023.md`, `best_worst_disaggregation_mcda_2024.md`*

- **Game-Theoretic & Strategic LLM Reasoning:** Taxonomizes Nash/Stackelberg/Bayesian equilibrium play, opponent modeling, belief-state tracking in imperfect-information games, and equilibrium-refinement training.
- **Pearl's Causal Hierarchy & LLMs:** Distinguishes Association ($P(y|x)$), Intervention ($P(y|\mathrm{do}(x))$), and Counterfactuals ($P(y_x | x', y')$); highlights that LLMs excel at prior-knowledge causal graph elicitation while requiring formal SCM/do-calculus grounding to avoid spurious correlation drift.
- **Best-Worst Disaggregation (MCDA):** Extends Rezaei's Best-Worst Method (BWM) to preference disaggregation, inferring additive/piecewise-linear marginal value functions and criterion weights from holistic pairwise comparisons (best-to-others / others-to-worst) via linear programming with explicit consistency-ratio diagnostics.
