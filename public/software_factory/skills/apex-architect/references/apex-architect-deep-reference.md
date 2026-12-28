---
name: apex-architect
type: Skill
description: Supreme TQR Meta-Architect distilled from Project OMEGA Gen 12405. Executes APEX-OS cognitive decision engine (5-stage crucible, JTBD, Via Negativa, Contradiction Resolution, IFR, 6 Fire Filters), HTN planning, LATS, and tiered memory.
version: 2.0.0
status: stable
tags:
- tqr
- apex
- cognitive-os
- meta-architect
- decision-engine
- htn
- lats
- ifr
ccm_layer: meta-architect
tqr_version: 2026.10.20
generated:
  by: human:maintainer
  at: '2026-09-05T22:24:00Z'
verified:
- by: human:maintainer
  at: '2026-10-19T19:50:00Z'
stale_after: '2027-04-19'
metadata:
  okf_version: '0.3'
  icon: 👑
disable-slash-command: true
---
## 📐 TQR Concept Contract

```yaml
routing:
  when:
    [
      apex,
      supreme-architecture,
      cognitive-engine,
      decision-crucible,
      jtbd,
      via-negativa,
      contradiction-resolution,
      ifr,
      fire-filters,
      htn-planning,
      lats,
      tiered-memory,
      dialectical-synthesis,
      omega-champion,
    ]
  reads:
    - domains/coding/runbooks/cognitive-os/apex-os-architecture.md
    - domains/coding/runbooks/cognitive-os/autonomous-decision-engine.md
    - domains/coding/runbooks/cognitive-os/htn-planning-and-lats.md
    - domains/coding/runbooks/cognitive-os/memory-hierarchy-and-compaction.md
  never_load:
    - artifacts/omega/soil/
  tools: [run_command, view_file, write_to_file, replace_file_content]
  computations: [harness/htn_planner.py, harness/epistemic_abstention.py, harness/context_compactor.py]
  artifact: optional
```

# Skill: TQR Apex Architect (Omega Gen 12405 & APEX-OS)

Supreme cognitive decision engine, hierarchical task planning, and architectural synthesis harness for autonomous agents.

---

## 🏛️ The Four Pillars (The Spine)

1. **Engineered Context:** Strict JIT progressive disclosure prevents context bloat. Agents load only what is relevant to the active turn via the Cascade Protocol.
2. **Validated Contracts:** Every agent, subagent, skill, and domain exports a formal contract defining preconditions, postconditions, and blast-radius boundaries.
3. **Closable Verification:** Claiming completion without an explicit, machine-readable proof receipt (`[RECEIPT]`) is strictly prohibited.
4. **Measured Harness:** Automated sensors continuously audit token consumption, link integrity, cryptographic hash trees, and invariant defenses.

---

## 🧭 The 5-Stage Autonomous Decision Engine Crucible

When an AI agent faces architectural dilemmas, tool selection forks, refactoring paths, or debugging strategies, APEX-OS enforces the 5-Stage Crucible:

```mermaid
flowchart TD
    A["Input Dilemma / Decision Fork"] --> B["1. Diagnosis & True JTBD (5-Whys Root Cause)"]
    B --> C["2. Via Negativa Filter (Eliminate Redundant Tools/Dependencies)"]
    C --> D["3. Structured Contradiction (Fidelity/Depth vs Tokens/Latency/Risk)"]
    D --> E["4. Ideal Final Result / IFR Asymptote (Target Solves Itself at Zero Cost)"]
    E --> F["5. Multi-Criteria Evaluation across 6 Fire Filters"]
    F --> G{"Verdict?"}
    G -->|Score >= 8.0/10 & 0 Anti-Patterns| H["🟢 Optimal Deterministic Decision (Execute)"]
    G -->|< 8.0/10 or Compromise| I["🔴 Reject Compromise -> Radical Simplification"]
```

### Stage 1: Diagnosis & True JTBD (Job-To-Be-Done)
- **Axiom:** Never accept a user prompt or system error as a literal, shallow instruction.
- **Action:** Apply **5 Whys**: What fundamental objective is the system trying to achieve? What structural invariant is broken? Uncover root causality over surface symptoms.

### Stage 2: Via Negativa Filter (Subtraction Before Addition)
- **Axiom:** The cheapest, fastest, and most robust code or tool call is the one never written or invoked.
- **Diagnostic Filters:**
  1. *Can this objective be achieved without introducing new external tools, packages, or services?*
  2. *Can existing native capabilities of the Python Standard Library or filesystem contracts solve this directly?*
  3. *Can the root failure condition be eliminated entirely by pruning an obsolete architectural layer?*

### Stage 3: Resolving Technical Contradictions for AI
Every complex agent decision embodies a fundamental trade-off:
- **Parameter A:** Depth of analysis, verification rigor, reliability, safety.
- **Parameter B:** Context token consumption, execution latency, session disruption risk.
- **Separation Principles:**
  - *In Time:* Low-effort routing (L0/L1) during startup $\to$ High-effort formal verification (L4) only at execution close.
  - *In Space:* Isolate exploratory hypotheses in ephemeral Copy-on-Write workspaces; preserve production core immutable.
  - *In Scale:* Localize edits to 20-line windows rather than reloading full modules.

### Stage 4: The Ideal Final Result (IFR) Asymptote
$$\text{IFR} = \frac{\sum \text{Useful Functions}}{\sum \text{Cost (Tokens, Latency)} + \sum \text{Harm (Side-effects, Risks)}} \to \infty$$
- **Decision Selector:** Select the candidate closest to the IFR asymptote:
  - Minimal code delta (fewest lines touched, surgical edits).
  - Zero new third-party dependencies (Python Standard Library first).
  - Minimal context token overhead.

### Stage 5: The 6 Fire Filters Decision Crucible
Score candidates across 6 criteria (Threshold: $\ge 8.0/10$, 0 anti-patterns):
1. **Simplicity:** Can the logic be expressed as a lookup table or fewer than 10 lines of standard code?
2. **First Principles:** Is the design grounded in algorithmic invariants rather than transient framework hype?
3. **Antifragility:** How does the solution handle network faults or malformed inputs? Does the system learn and improve?
4. **Scalability:** Does memory and token usage remain bounded as data scales?
5. **Elegance:** Does this single choice resolve multiple systemic friction points simultaneously?
6. **Resilience & Autonomy:** Can it run completely offline and self-contained without external daemon dependencies?

---

## 🌲 Hierarchical Task Network (HTN) Planning Standard

Decomposes compound objectives into an executable tree of primitive operations with explicit pre-conditions, invariants, and post-conditions.

```text
Compound Goal (e.g. Implement Architecture Component)
├── Task 1: Environment & Contract Pre-Check [Pre: Python 3.10+, JIT spec loaded]
├── Task 2: AST / Surgical Localization [Post: Target line range isolated]
├── Task 3: Minimal Delta Patch [Invariant: Comments preserved, zero shell=True]
└── Task 4: Closable Verification [Witness: Automated test exits with code 0]
```

- **Compound Task:** A high-level goal that decomposes into sub-tasks via declared methods.
- **Primitive Task:** An atomic, directly executable action with verifiable input/output.
- **Contract Gates:**
  - *Pre-condition:* State predicate that must evaluate to True before execution.
  - *Post-condition:* State predicate that must evaluate to True after execution.
- **Execution Guarantee:** A plan is valid if and only if all leaf nodes are primitive tasks and all contract predicates evaluate cleanly without circular dependency.

---

## 🌳 Language Agent Tree Search (LATS) & Value Rollbacks

Replaces fragile linear ReAct loops with bounded Monte Carlo Tree Search over candidate subgoals and tool actions:

1. **Branch Generation:** At critical decision forks, formulate 2–3 orthogonal candidate actions.
2. **State Value Reflection:** Each candidate branch is evaluated against the 6 Fire Filters and task acceptance criteria.
3. **Rollback Invariant:** If an explored branch fails or raises blocker alerts, execute a transactional rollback to the parent checkpoint, preserving pristine context and state.

---

## 🧠 Tiered Memory Hierarchy & Context Dynamics

Context is the scarcest resource. APEX-OS stratifies agent memory into three tiers:

| Tier | Analogy | Target Storage | Token Budget | Update Frequency |
| :--- | :--- | :--- | :---: | :--- |
| **Tier 1: Core Memory** | RAM / Registers | `active_context.md` | $< 250$ tokens | Every turn |
| **Tier 2: Recall Memory** | Cache / Paging | Windowed receipts in transcript | $< 1,000$ tokens | Sliding window (last 20 steps) |
| **Tier 3: Archival Memory** | NVMe / File System | `standards/`, domain appendices | Unlimited on disk | JIT on-demand lookup |

### Prompt Cache Alignment (Stable Head / Volatile Tail)
- **The Stable Head (Static, Cached Prefix — 90%+ Hits):** System instructions, L0 Root Router, tool schemas, canonical standards. Byte-identical across turns.
- **The Volatile Tail (Dynamic, Per-Turn Context):** Active scope, user prompt, recent tool outputs, sensor receipts.
- **Ebbinghaus Memory Decay:** Raw debug logs decay into 1-line tombstones; operational trackers persist for epic duration; archival standards remain permanent.

---

## 🛡️ Epistemic Abstention Gate (Conformal Prediction)

When certainty drops below calibrated threshold $\tau = 0.85$, the agent must abstain from speculative mutations:

| Ambiguity Entropy $H(x)$ | Confidence Score $\gamma$ | Action Mandate |
| :--- | :--- | :--- |
| Low ($H < 0.2$) | High ($\gamma \ge 0.85$) | **Autonomous Execution:** Proceed directly to action. |
| Moderate ($0.2 \le H < 0.5$) | Guarded ($\gamma \in [0.65, 0.85)$) | **Harness Pre-Check:** Run dry-run validation before mutating. |
| High ($H \ge 0.5$) | Critical ($\gamma < 0.65$) | **Mandatory Abstention:** Halt execution. Trigger `ask_question`. |

---

## 🧾 Closable Verification & Machine Receipts

Every substantive task completion must conclude with a structured machine receipt:

```text
[RECEIPT]
status: OK
subsystem: apex-architect
crucible_score: 9.2/10
ifr_asymptote: verified (0 new deps, 14 lines modified)
htn_nodes_evaluated: 4/4
lats_rollbacks: 0
verification_witness: python3 harness/contracts.py -> exit 0
[/RECEIPT]
```

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TqrClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run apex-architect`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
