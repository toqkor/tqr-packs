---
type: Reference
title: Open-Source Decision Tools Ecosystem & Production Stack Matrix (2026)
description: Dec 2026 landscape of open-source decision-making, causal, conformal, optimization, argumentation, and agentic orchestration tools, including TQR native engines and selection rules.
tags: [decision-making, oss-2026, tools, tqr, rationale-engine, rostra, taxis, causal-do, z3, mapie, dowhy, langgraph, dspy]
status: stable
generated: { by: "agent:web-sota", at: "2026-12-11T12:19:00Z" }
verified: [{ by: "agent:web-sota", at: "2026-12-11T12:19:00Z" }]
stale_after: "2027-06-11"
ccm_layer: domain-research
tqr_version: "2026.12.11"
---

# Open-Source Decision Tools Ecosystem & Production Stack Matrix (2026)

This report catalogs the December 2026 open-source decision-making stack across external Python/C++/Rust libraries and TQR's native zero-dependency decision engines, concluding with deterministic selection and composition rules.

---

## 1. External OSS Decision & Reasoning Stack (2025–Dec 2026)

| Tool / Library | Primary Pillar | 2025–2026 Release / Status | Core Capabilities | Dependencies / Runtime |
| :--- | :--- | :--- | :--- | :--- |
| **OpenSpiel** (DeepMind) | Pillar 1 & 3 (Game Theory / Search) | `v2.0.x` (e.g. `v2.0.2`) | C++/Python RL, MCTS, CFR, Nash/learning-dynamics evaluation in extensive-form games | C++17 / Python |
| **pymdp** (Active Inference) | Pillar 2 (Active Inference) | Shifting to **JAX-first** discrete POMDPs | Expected Free Energy $G(\pi)$ planning, belief updating, GPU/TPU acceleration | NumPy / JAX |
| **MAPIE** (scikit-learn-contrib) | Pillar 2 (Uncertainty / CRC) | **`v1.x`** | Split/adaptive conformal prediction, Conformal Risk Control (incl. LLM-as-Judge, segmentation), exchangeability tests | `scikit-learn`, NumPy, SciPy |
| **DoWhy** (PyWhy) | Pillar 3 (Causal Inference) | **`v0.14`** (Python 3.13, `uv`) | Graphical Causal Models (GCM), potential outcomes, doubly robust estimators, refutation tests | NumPy, SciPy, NetworkX, scikit-learn |
| **CausalPy** (PyMC Labs) | Pillar 3 (Quasi-Experimental) | **`v1.0.0rc1` / `1.0`** | Synthetic control, Diff-in-Diff, Regression Discontinuity, Interrupted Time Series on PyMC 6 / PyTensor 3 / ArviZ 1.x | PyMC 6, PyTensor 3, ArviZ 1.x |
| **BoTorch / Ax** (Meta) | Pillar 2 (Bayesian Opt.) | BoTorch **`v0.18.x`**, **Ax `1.0`** | Multi-task & robust GPs (`RobustRelevancePursuitSingleTaskGP`), adaptive experimentation, optional `botorch[fully_bayesian]` | PyTorch (+ optional JAX/NumPyro) |
| **pymoo** | Pillar 4 (Multi-Objective Opt.) | **`v0.6.2`** (NumPy 2.x) | NSGA-II/III, MOEA/D, $\mathcal{O}(N \log N)$ bi-objective sorting, Omni-Optimizer | NumPy, SciPy |
| **scikit-criteria** | Pillar 4 (MCDA) | **`v0.9`** (Aug 2025) → **`v0.10`** (Aug 2026) | TOPSIS, VIKOR, AHP, Electre, PROMETHEE pipelines in scientific Python | NumPy, Pandas, SciPy |
| **Z3 Theorem Prover** (MSR) | Pillar 5 (Formal Guards) | **`v5.x`** (up to `v5.5.0`) | SMT solver, `QF_FF` finite fields, higher-order quantifiers, sequence Parikh (`seq.power`), Lean proof export | C++ / `z3-solver` Python bindings |
| **OPA / AWS Cedar** | Pillar 5 (Policy-as-Code) | Production standard | Decoupled authorization/policy evaluation (Rego / Cedar); Cedar supports automated formal policy reasoning | Go (OPA) / Rust (Cedar) |
| **LangGraph** (LangChain) | Pillar 1 & 6 (Agent Orchestration) | **`v1.x`** (past `1.3.x`) | Stateful graph execution (nodes, edges, durable cloud checkpoints, middleware agents) | Python / TS, LangChain Core |
| **DSPy** (Stanford NLP) | Pillar 1 & 6 (Declarative Routing) | **`v3.x`** (`3.4` / `3.5`) | Typed Signatures (`Literal` triage routers), `dspy.ReAct`, GEPA/MIPROv2 prompt optimizers, `lm15` native engine, `dspy[deno]` sandbox | Python, lightweight `lm15` |

---

## 2. TQR Native Decision Engines (Zero-Dependency Rust/Python Parity)

TQR's internal decision stack prioritizes **zero external Python runtime dependencies**, **Pure Safe Rust (`#![forbid(unsafe_code)]`)** workers over stdio JSON-RPC/MCP, and deterministic 1:1 pure-Python fallbacks:

| Engine | Version / Lineage | Core Mathematical / Governance Role | Key Capabilities & Interfaces |
| :--- | :--- | :--- | :--- |
| **`rationale-engine`** | `v2.0.2` (`~/src/projects/oss/rationale-engine`) | **5-Layer Rationale & Pre-Mortem Gate** (Pillar 5) | `< 80 µs` Pure Safe Rust UTF-8 scanner, 6 domain profiles, 42 epistemic rules (anti-sycophancy, ML baseline gates), MCDA $\pm 15\%$ sensitivity, 7 export formats, 8-audience rigor advisor, 12-tool Stdio MCP server |
| **`rostra`** | `v1.1.1` (`~/src/projects/oss/rostra`) | **Dung AF & Multi-Agent Tribunal** (Pillar 4) | `solve_dung_raw` grounded semantics w/ reinstatement & minority-shield, 164-entry (8-tradition) fallacy/comm-science catalog, 4 arenas (`RationaleLayerArena`, `CodeReviewTribunal`, `RedTeamCrucible`, `CollaborativeReviewTeam`), 11-command CLI, 9-tool MCP server |
| **`taxis`** | `v1.0.1` (`~/src/projects/oss/taxis`) | **Rezaei BWM & Swarm Wave Compiler** (Pillar 4 & 6) | 28-role cognitive taxonomy, Rezaei BWM linear minimax LP over 6 axes w/ Consistency Ratio (`CR`), Bernstein non-overlap (WAW/RAW/WAR & `author != verifier`), Zwicky morphological coverage, `AgentOrchestrationMap` compiler |
| **`causal-do`** | `PROTO-V49-01` (`~/src/projects/oss/causal-do`) | **Pearl `do(X)` & Counterfactual Attribution** (Pillar 3) | `do-Trace` (`do(X=x)` graph surgery & ACE), `Counterfact-Replay` (3-step Abduction-Action-Prediction), `Simpson-Shield` (Bayes-Ball d-separation & backdoor solver), `Shapley-Fault` (interventional Shapley + $PN$/$PS$) |

---

## 3. Deterministic Selection & Composition Rules

### Rule 1: Prefer TQR Native Zero-Dep Engines for Core Harness & Governance
* **When checking proposal/ADR quality, pre-mortems, or kill criteria:** Use `rationale-engine` (0 deps, `< 80 µs`, deterministic SHA-256 receipts).
* **When resolving multi-agent disagreements or preventing sycophancy:** Use `rostra` (`Sunstein Blind Pre-Commit` + `Dung Grounded Semantics` + `Pozner-Dodd Cross-Exam`).
* **When assigning subagents, weighting capabilities, or preventing file collisions:** Use `taxis` (`Rezaei BWM` + `Bernstein` non-overlap + `author != verifier`).
* **When performing incident root-cause attribution or causal intervention analysis:** Use `causal-do` (`do(X)`, `Counterfact-Replay`, `Shapley-Fault`).

### Rule 2: Reach for Specialized External OSS Only When Problem Structure Demands It
* **Statistical uncertainty / selective abstention on ML/LLM outputs:** Use **`MAPIE v1`** (Conformal Risk Control) to wrap black-box predictions with $\mathbb{E}[\mathcal{L}] \le \alpha$ guarantees.
* **Quasi-experimental time-series / observational data:** Use **`DoWhy 0.14`** (GCM/doubly robust) or **`CausalPy 1.0`** (Bayesian Diff-in-Diff / Synthetic Control).
* **Expensive black-box hyperparameter / experiment tuning:** Use **`Ax 1.0` + `BoTorch 0.18.x`**.
* **Continuous Pareto frontier optimization:** Use **`pymoo 0.6.2`**; for tabular MCDA matrices (TOPSIS/VIKOR/PROMETHEE), use **`scikit-criteria 0.9–0.10`**.
* **Hard logical/arithmetic/authorization invariants:** Use **`Z3 5.x`** for SMT verification and **`OPA` / `Cedar`** for runtime policy-as-code.
* **Stateful agent control flow vs. prompt optimization:** Use **`LangGraph 1.x`** for durable stateful execution graphs and **`DSPy 3.x`** for typed `Literal` routing and automated prompt/few-shot optimization.

### Rule 3: Recommended Neuro-Symbolic Production Pipeline (2026)
1. **Route & Allocate:** `DSPy` / Contextual Bandit selects model & compute tier; `taxis` packs Bernstein-disjoint subagent waves.
2. **Generate & Explore:** `LangGraph` executes bounded `LATS`/`MCTS` or `Active Inference (EFE)` loop with RLVR/GenPRM step verification.
3. **Adjudicate & Stress-Test:** High-stakes/One-Way Door proposals pass through `rostra` adversarial tribunal and `rationale-engine` 5-layer + pre-mortem gate.
4. **Bound & Verify:** `MAPIE` Conformal Risk Control enforces abstention threshold $\alpha$; `Z3` / `Cedar` / `OPA` enforce hard invariants; `EU AI Act Art. 12` logs immutable decision receipts.
