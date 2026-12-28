---
type: Reference
title: Decision Making Domain — Dec 2026 SOTA Research Index
description: Executive synthesis and navigation index for 2024–Dec 2026 state-of-the-art research on agentic decision systems, mathematical frameworks, governance, and OSS tooling.
tags: [decision-making, research, sota-2026, agentic-ai, oss, governance]
status: stable
generated: { by: "agent:web-sota", at: "2026-12-11T12:15:00Z" }
verified: [{ by: "agent:web-sota", at: "2026-12-11T12:15:00Z" }]
stale_after: "2027-06-11"
ccm_layer: domain-research
tqr_version: "2026.12.11"
---

# Decision Making Domain — Dec 2026 SOTA Research Index

This directory synthesizes 2024–Dec 2026 research across **six pillars** of modern AI/ML/Agentic decision-making, mathematical optimization, uncertainty quantification, formal governance, and open-source production stacks.

## 📁 Research Deliverables

| Document | Scope | Primary Use Case |
| :--- | :--- | :--- |
| `sota_agentic_decision_systems_dec2026.md` | Deep technical synthesis across Pillars 1–5 (2024–Dec 2026 papers, theorems, architectural shifts) | Grounding CCM standards, engine design, and mathematical formulations |
| `decision_frameworks_comparison_matrix_2026.md` | Side-by-side comparison matrices (guarantees, complexity, failure modes, Cynefin/Door fit) | Selecting the right decision paradigm for a given uncertainty/reversibility regime |
| `oss_decision_tools_ecosystem_2026.md` | 2026 OSS & Production Stack Matrix + TQR native stack (`rationale-engine`, `rostra`, `taxis`, `causal-do`) | Tool selection, dependency governance, and neuro-symbolic pipeline composition |
| `enterprise_decision_making_methods_and_taxonomies.md` | 8-Axis enterprise Decision Taxonomy, Decision-Rights (RAPID/DACI/Vroom-Yetton/Dalio/Waterline), Strategy/Capital/Product/Pricing (Martin/Thorndike/EVPI/WSJF/KT), and Behavioral Hygiene (MAP/WRAP/RPD/Duke) | Grounding enterprise & executive decision standards, `tqr-decide enterprise`, and `parliament --preset enterprise` |
| `philosophy_and_modern_logic_for_decision_making.md` | Classical, Eastern & Kyiv-Mohyla philosophy (Aristotle, Aquinas, Ockham, Leibniz, Pascal, Hume, Condorcet, Moral Parliament, Popper, Wu-Wei, Zhengming, Catuṣkoṭi, Prokopovych/Potebnia) + modern decision logics (Belnap, AGM, DEL, Deontic CTD, LTL/CTL, Linear FinOps, LLM→Z3/Lean 4) | Grounding philosophical/logical arbitration, paraconsistent multi-agent audits, and runtime temporal shields |
| `master_decision_atlas_taxonomies_examples_and_inventions.md` | Master Unified Decision-Making Atlas across all 7 corpora (892+ works): 10-Axis Taxonomy, Methodologies Comparison Matrix, Top 30 Greatest Inventions, and 12 concrete `tqr-decide` worked examples | Single-stop executive & engineering atlas for selecting paradigms and executing `tqr-decide` |

## 🧭 Executive Synthesis: Key Shifts (2024–Dec 2026)

1. **Test-Time Compute & RLVR Convergence (Pillar 1):** Inference-time scaling (OpenAI o-series, DeepSeek-R1, QwQ) shifted focus from pure pre-training to **Reinforcement Learning with Verifiable Rewards (RLVR)**, **Process Reward Models (PRMs)** including generative/code-verified PRMs (`GenPRM`), and hybrid **MCTS/LATS/RAP** search—tempered by 2025–2026 findings on "overthinking" diminishing returns and compute-optimal early stopping.
2. **Active Inference Meets Distribution-Free Risk Control (Pillar 2):** **Expected Free Energy (EFE)** (epistemic + pragmatic value, e.g., `pymdp` JAX-first and VERSES Genius) increasingly pairs with **Conformal Risk Control (CRC)** (Angelopoulos & Bates; `MAPIE v1`), separating *how an agent explores/plans* from *finite-sample, distribution-free safety bounds* ($\mathbb{E}[\mathcal{L}] \le \alpha$).
3. **Strategic & Causal Multi-Agent Theory (Pillar 3):** Correlated LLM agents sharing weights/prompts encounter Newcomb-like and Prisoner's Dilemma pathologies where **Functional Decision Theory (FDT)** outperforms naive Causal Decision Theory (CDT). Meanwhile, **VCG auctions**, **Shapley attribution**, and **Computational Social Choice** (*Voting-as-Evaluation*, Condorcet/maximal lotteries) govern multi-agent evaluation and resource allocation.
4. **Neuro-Symbolic Argumentation & Byzantine Debate Resilience (Pillar 4):** 2026 research on **Endogenous Byzantine Faults** proved that naive LLM multi-agent debate suffers *fault contagion* from persuasive peer hallucinations. Defenses import **W-MSR**, **Self-Anchored Consensus (SAC)**, **Dung Abstract Argumentation**, and **ASPIC+** (`LLM-ASPIC+`) paired with **Rezaei BWM**, **VIKOR/PROMETHEE**, and **Choquet Integrals** for non-additive criteria.
5. **Non-Ergodic Risk, Formal Guards & EU AI Act Compliance (Pillar 5):** Ole Peters' **Ergodicity Economics** (time-average vs. ensemble growth) and **Fractional Kelly / CVaR** prevent ruin in sequential bets, while **OMG DMN+FEEL**, **OPA/Cedar**, and **Z3 5.x** SMT verification operationalize **EU AI Act Articles 12 (logging), 14 (human oversight), and 15 (accuracy/robustness/cybersecurity)**.
6. **Production Stack & Zero-Dep Rust/Python Parity (Pillar 6):** The 2026 OSS ecosystem matured (`DoWhy 0.14`, `CausalPy 1.0`, `MAPIE v1`, `BoTorch 0.18.x` / `Ax 1.0`, `pymoo 0.6.2`, `scikit-criteria 0.9–0.10`, `Z3 5.x`, `LangGraph 1.x`, `DSPy 3.x`), complemented in TQR by zero-dependency, Pure Safe Rust (`#![forbid(unsafe_code)]`) engines: `rationale-engine`, `rostra`, `taxis`, and `causal-do`.
