---
type: Runbook
title: "Runbook: 5-Stage Autonomous Decision Engine"
description: "JTBD diagnosis, Via Negativa filter, structured contradiction resolution, IFR asymptote, Self-Discover, Dialectical, Conformal, Agentless."
tags: [cognitive-os, decision-engine, contradiction-resolution, ifr]
status: stable
generated: { by: "process:tqr-import-pipeline", at: "2026-10-20T07:40:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-10-20T07:40:00Z" }
stale_after: "2027-04-20"
ccm_layer: runbooks
domain: coding
subdomain: cognitive-os
tqr_version: "2026.10.20"
---

## 3. Autonomous Decision-Making Core & Cognitive Reasoning Engines

APEX-OS integrates state-of-the-art decision theory, search scaling, and dialectical deliberation to discover mathematically optimal and antifragile solutions.

### 3.1 Autonomous Agent Decision Engine Specification
---
type: Standard
title: COGNITIVE-DECISION Agent Decision Engine — Optimal Choice & IFR for AI Systems
description: Decision-making operating system for AI agents and LLMs to select ideal, minimal-cost, zero-hallucination solutions.
tags: [ideation, cognitive-decision, ai-agents, decision-making, ifr, optimization, llm]
status: stable
generated: { by: "agent-runner", at: "2026-09-06T20:26:30Z" }
verified:
  - { by: "human:architect", at: "2026-09-06T20:26:30Z" }
stale_after: "2027-03-06"
apex_version: "1.0.0"
---

# COGNITIVE-DECISION Agent Decision Engine: Autonomous Optimal Choice & IFR

In the APEX-OS framework, the COGNITIVE-DECISION (Deterministic Ideation v45.0) architecture is not merely a generator of creative ideas—it serves as the **Decision-Making Engine** for AI agents, subagents, and LLM reasoning loops.

When an AI agent faces architectural dilemmas, tool selection choices, refactoring paths, or debugging strategies, COGNITIVE-DECISION provides a deterministic heuristic to discover the **Ideal Final Result (IFR)**: the simplest, cheapest, and most antifragile path.

---

## 🧭 The AI Agent Decision Algorithm

```mermaid
flowchart TD
    A["Input Dilemma / Objective / Decision Fork"] --> B["1. Diagnosis & JTBD (Root Cause, Not Symptom)"]
    B --> C["2. Via Negativa Filter (Eliminate Redundant Tools/Dependencies)"]
    C --> D["3. Structured Contradiction (Fidelity/Depth vs Tokens/Latency/Risk)"]
    D --> E["4. Ideal Final Result / IFR Formulation (Target Solves Itself at Zero Cost)"]
    E --> F["5. Multi-Criteria Evaluation across 6 Fire Filters"]
    F --> G{"Verdict?"}
    G -->|Score >= 8.0/10 & 0 Anti-Patterns| H["🟢 Optimal Deterministic Decision (Execute)"]
    G -->|< 8.0/10 or Compromise| I["🔴 Reject Suboptimal Compromise -> Radical Simplification"]
```

---

## 🎯 5 Stages of Autonomous Agent Decision-Making

### Stage 1: Diagnosis & True JTBD (Job-To-Be-Done)
- **Principle:** Never accept a user prompt or system error as a literal, shallow instruction.
- **Agent Action:** Apply **5 Whys**: What fundamental objective is the system trying to achieve? What structural invariant is broken?

### Stage 2: Via Negativa Filter (Subtraction Before Addition)
- **Principle:** The cheapest, fastest, and most robust solution is the code or tool call you never write or invoke.
- **Diagnostic Questions:**
  1. *Can this objective be achieved without introducing new external tools, packages, or services?*
  2. *Can existing native capabilities of the Python Standard Library or filesystem contracts solve this directly?*
  3. *Can the root failure condition be eliminated entirely by pruning an obsolete architectural layer?*

### Stage 3: Resolving Technical Contradictions for AI
- Every complex agent decision embodies a fundamental trade-off:
  - **Parameter A:** Depth of analysis, verification rigor, reliability, safety.
  - **Parameter B:** Context token consumption, execution latency, session disruption risk.
- **Contradiction Separation:**
  - *In Time:* Low-effort routing (L0/L1) during startup -> High-effort formal verification (L4) only at execution close.
  - *In Space:* Isolate exploratory hypotheses in ephemeral Copy-on-Write sandboxes; preserve the production core immutable.

### Stage 4: The Ideal Final Result (IFR) Asymptote
$$\text{IFR} = \frac{\text{Useful Function}}{\text{Cost (Tokens/Latency)} + \text{Harm (Side-effects/Risks)}} \to \infty$$
- **Decision Selector:** Among all candidate paths (Option A, B, C), select the one closest to the IFR asymptote:
  - Minimal code delta (fewest lines modified).
  - Zero new third-party dependencies (`pip install` prohibited unless strictly necessary).
  - Minimal context token overhead.

### Stage 5: The 6 Fire Filters Decision Crucible
Evaluate each candidate against 6 rigorous criteria:
1. **Simplicity:** Can the logic be expressed as a lookup table or fewer than 10 lines of standard code?
2. **First Principles:** Is the design grounded in algorithmic invariants rather than transient framework hype?
3. **Antifragility:** How does the solution handle network faults or malformed inputs? Does the system learn and improve?
4. **Scalability:** Does memory and token usage remain bounded as data scales?
5. **Elegance:** Does this single choice resolve multiple systemic friction points simultaneously?
6. **Resilience & Autonomy:** Can it run completely offline and self-contained without cloud daemon dependencies?

---

## ⚡ Typical Agent Decision Scenarios

| Scenario | Suboptimal Anti-Pattern ❌ | Optimal IFR Decision ✅ |
|:---|:---|:---|
| **Tool Selection** | Install heavy external package or complex remote server. | Use Python standard library or existing lightweight deterministic sensor. |
| **Bug Remediation** | Add defensive wrapper patch around broken legacy method. | Deconstruct root cause via 5 Whys and refactor to simple, correct interface. |
| **Context Management** | Dump all documentation and full guidelines into prompt. | Apply JIT Cascade Protocol (L0 → L1 → L2 → L3), disclosing only the exact required spec. |
| **Planning Horizon** | Generate 30 vague, speculative tasks with no verification criteria. | Formulate concrete minimum verifiable step with automated test harness. |


### 3.2 Hierarchical Task Network (HTN) Planning Standard
---
type: Standard
title: Hierarchical Task Network (HTN) Planning Standard
description: Protocol for contract-driven recursive goal decomposition into atomic actions with pre/post-condition verification.
tags: [open-spec, standards, htn, planning, goal-decomposition, pre-conditions, formal-methods]
status: stable
generated: { by: "agent-runner", at: "2026-09-06T21:05:00Z" }
verified:
  - { by: "human:architect", at: "2026-09-06T21:02:30Z" }
stale_after: "2027-03-06"
apex_version: "1.0.0"
---


---

# Self-Discover Dynamic Reasoning DAG Standard

## 1. Principle
Rather than forcing every prompt through an identical Chain-of-Thought style, the agent dynamically composes a custom reasoning structure (DAG) selected from atomic cognitive primitives.

## 2. Atomic Reasoning Modules
- **M1: Radical Deconstruction (5 Whys)**: Digs to physical root causes.
- **M2: Inversion (Jacobi / Via Negativa)**: Solves the inverse problem or determines what to subtract.
- **M3: Boundary Condition Exploration**: Tests extreme edge cases ($N=0$, $N \to \infty$, partitioned network).
- **M4: Lateral Analogy Transfer (Agudeza)**: Borrows proven mechanisms from unrelated domains.
- **M5: First-Principles Reduction**: Eliminates all industry cargo-cult assumptions.

## 3. Composition Rule
Prior to executing multi-step solutions, the agent selects 3–4 modules and links them into an executable thinking order: `Select Modules → Adapt to Problem → Reason along DAG`.


### 3.5 Dialectical Deliberation & Multi-Agent Debate Protocol
---
type: Standard
title: Dialectical Deliberation & Multi-Agent Debate Standard
description: Protocol for structured thesis-antithesis debate, breaking agent groupthink on high-stakes architectural decisions.
tags: [open-spec, standards, dialectical-debate, multi-agent, deliberation, consensus, diamond-protocol]
status: stable
generated: { by: "agent-runner", at: "2026-09-06T21:05:00Z" }
verified:
  - { by: "human:architect", at: "2026-09-06T21:02:30Z" }
stale_after: "2027-03-06"
apex_version: "1.0.0"
---

# Dialectical Deliberation & Multi-Agent Debate Standard

## 1. Principle & Objectives
Single-agent reasoning often suffers from confirmation bias and premature convergence. The Dialectical Deliberation Standard formalizes a multi-perspective debate protocol where opposing stances rigorously stress-test decisions before architectural commitment.

---

## 2. The Dialectical Crucible (3-Role Protocol)

1. **The Proponent (Thesis):** Formulates the proposed architecture/solution, highlighting performance, simplicity, and direct alignment.
2. **The Skeptic (Antithesis):** Rigorously attacks failure modes, edge cases, scalability limits, maintenance burden, and security vectors.
3. **The Synthesizer (Synthesis):** Evaluates arguments against the COGNITIVE-DECISION v45.0 Diamond Protocol and 6 Fire Filters, extracting a resilient Pareto-optimal consensus.

---

## 3. Constraints
- Max 2 deliberation rounds to prevent circular token waste.
- All objections from The Skeptic must either be resolved or accepted as documented residual risks.

---

## 4. Tooling
- **Harness:** `harness/dialectical_debate.py`


### 3.6 Conformal Prediction & Epistemic Abstention Gate
---
type: Standard
title: Conformal Prediction & Epistemic Abstention Standard
description: Protocol for mathematical uncertainty bounds and structured epistemic abstention to prevent LLM hallucinations.
tags: [open-spec, standards, conformal-prediction, uncertainty, epistemic, abstention, safety]
status: stable
generated: { by: "agent-runner", at: "2026-09-06T21:05:00Z" }
verified:
  - { by: "human:architect", at: "2026-09-06T21:02:30Z" }
stale_after: "2027-03-06"
apex_version: "1.0.0"
---

# Conformal Prediction & Epistemic Abstention Standard

## 1. Principle & Motivation
When AI agents face ambiguous user prompts, conflicting documentation, or unseen domains, unbounded generation leads to confabulation. Under the APEX-OS Epistemic Abstention standard (derived from Conformal Prediction theory), agents must explicitly calculate confidence entropy and abstain from ungrounded action when certainty drops below calibration threshold $\tau$.

---

## 2. Decision Matrix

| Ambiguity Entropy $H(x)$ | Confidence Score $\gamma$ | Action Mandate |
| :--- | :--- | :--- |
| Low ($H < 0.2$) | High ($\gamma \ge 0.85$) | **Autonomous Execution:** Proceed directly to plan/action. |
| Moderate ($0.2 \le H < 0.5$) | Guarded ($\gamma \in [0.65, 0.85)$) | **Harness Pre-Check:** Run validation gate / dry-run before mutating. |
| High ($H \ge 0.5$) | Critical ($\gamma < 0.65$) | **Mandatory Abstention:** Stop execution immediately. Trigger `ask_question` interactive prompt. |

---

## 3. Epistemic Abstention Protocol
When abstaining:
1. State the exact missing predicate or ambiguous branch.
2. Present at least 2 distinct concrete hypotheses or paths with trade-offs.
3. Use `ask_question` with recommended default.
4. Do NOT attempt speculative destructive writes while awaiting user resolution.

---

## 4. Tooling
- **Sensor:** `harness/epistemic_abstention.py`


### 3.7 The Agentless Principle (Surgical Localization)
---
type: Standard
title: Agentless Execution & Three-Phase Discipline
description: Standard enforcing bounded hierarchical localization, minimal target patch generation, and empirical verification over open-ended multi-agent loops.
tags: [open-spec, agentless, execution, discipline]
status: stable
generated: { by: "agent-runner", at: "2026-09-06T20:03:00Z" }
verified:
  - { by: "human:architect", at: "2026-09-06T20:00:16Z" }
stale_after: "2027-03-06"
ccm_layer: standard
apex_version: "1.0.0"
---

# Agentless Execution & Three-Phase Discipline

**Spine:** engineered context + validated spec + closable verification + measured harness.

---

## 🎯 The Agentless Philosophy
Traditional multi-agent systems often introduce unnecessary complexity, cascading hallucinations, and context pollution by having multiple LLMs "debate" without deterministic grounding.

The **Agentless paradigm** (proven as state-of-the-art on SWE-bench) proves that constrained, hierarchical, and empirical execution vastly outperforms unconstrained agent autonomy.

---

## 🔁 The Three-Phase Pipeline

```text
  ┌───────────────────────────────────────────────────────────┐
  │ 1. HIERARCHICAL LOCALIZATION                              │
  │    • Identify exact file using RepoMap / AST.            │
  │    • Isolate target function, class, or 20-line window.   │
  │    • Never load whole files into context if slice works.  │
  └─────────────────────────────┬─────────────────────────────┘
                                │
                                ▼
  ┌───────────────────────────────────────────────────────────┐
  │ 2. MINIMAL TARGETED PATCH                                 │
  │    • Formulate surgical unified diff.                    │
  │    • Touch ONLY lines directly related to the fix/feature.│
  │    • Preserve all existing comments and docstrings.       │
  └─────────────────────────────┬─────────────────────────────┘
                                │
                                ▼
  ┌───────────────────────────────────────────────────────────┐
  │ 3. EMPIRICAL VERIFICATION                                 │
  │    • Run deterministic tests/sensors immediately.        │
  │    • Select winning patch based on test pass (Exit 0).   │
  │    • Never substitute test execution with verbal claims.  │
  └───────────────────────────────────────────────────────────┘
```

---

## 🛡️ Agentless Invariants

1. **Window-Bounded Search:** Never search an entire codebase without path filters or glob bounds (`bounded-search.md`).
2. **Minimal Diff Guarantee:** Edits exceeding 50 lines on an existing function without prior architectural plan are considered defects.
3. **Receipt-Driven Conclusion:** The task is only closed when empirical sensor output confirms `status=OK`.


---
