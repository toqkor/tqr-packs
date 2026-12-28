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
    - ../../runbooks/cognitive-os/apex-os-architecture.md
    - ../../runbooks/cognitive-os/autonomous-decision-engine.md
    - ../../runbooks/cognitive-os/htn-planning-and-lats.md
    - ../../runbooks/cognitive-os/memory-hierarchy-and-compaction.md
  never_load:
    - tests/fixtures/
  tools: [run_command, read_file, write_file, edit_file]
  computations: ["tqr doctor --json", "tqr qloom --json"]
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

---

## Deep Reference

See the unabridged specification in [apex-architect-deep-reference.md](references/apex-architect-deep-reference.md).
