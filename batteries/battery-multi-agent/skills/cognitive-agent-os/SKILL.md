---
name: cognitive-agent-os
type: Skill
description: Orchestration of APEX-OS decision engines, HTN planning, LATS, dialectical debate, and durable saga write-ahead logging (WAL).
version: 1.0.0
status: stable
tags:
- tqr
- cognitive-os
- apex
- orchestration
- htn
- lats
- dialectical-debate
- saga-wal
ccm_layer: cognitive-os
tqr_version: 2026.10.20
generated:
  by: human:pack
  at: '2026-10-19T19:50:00Z'
verified:
- by: human:pack
  at: '2026-10-19T19:50:00Z'
stale_after: '2027-04-19'
metadata:
  okf_version: '0.3'
  icon: 🧠
disable-slash-command: true
---
## 📐 TQR Concept Contract

```yaml
routing:
  when:
    [
      cognitive-agent-os,
      apex-os,
      agent-orchestration,
      htn-planning,
      lats-tree-search,
      dialectical-debate,
      saga-wal,
      durable-execution,
      event-sourcing,
      resilience,
    ]
  reads:
    - ../../ccm/README.md
    - ../../rules/battery-multi-agent.md
  never_load:
    - tests/fixtures/
  tools: [run_command, read_file, write_file, edit_file]
  computations: ["tqr doctor --json", "tqr qloom --json"]
  artifact: optional
```

# Skill: Cognitive Agent OS (APEX-OS Orchestration)

Master orchestration engine for autonomous AI agents, multi-agent swarms, and contract-driven execution pipelines under TQR.

---

## 🏛️ Cognitive OS Architectural Spine

APEX-OS eliminates non-deterministic agent wandering, cascading context degradation, and fragile external dependencies through four architectural invariants:

1. **Engineered Context:** Sequential progressive disclosure via Cascade Context Mapping (L0 $\to$ L1 $\to$ L2 $\to$ L3 $\to$ L4).
2. **Validated Contracts:** Formal pre-conditions, invariants, and post-conditions governing every action.
3. **Closable Verification:** Mandatory verifiable machine receipts (`[RECEIPT]`) required for all task closures.
4. **Measured Harness:** Automated sensors continuously tracking token consumption, link integrity, and safety gates.

---

## 🧩 Master Orchestration Subsystems

```mermaid
flowchart TD
    Task["High-Level Task / Dilemma"] --> Dec["1. APEX-OS Decision Crucible<br/>(JTBD -> Via Negativa -> Contradiction Separation -> IFR -> 6 Fire Filters)"]
    Dec --> Debate["2. Dialectical Deliberation Gate<br/>(Thesis vs Antithesis -> Pareto Synthesis)"]
    Debate --> HTN["3. HTN Contract Planner<br/>(Recursive decomposition into primitive actions)"]
    HTN --> LATS["4. LATS Tree Search & Rollback<br/>(Monte Carlo exploration of action paths)"]
    LATS --> WAL["5. Durable Saga Journal & WAL<br/>(Append-only write-ahead log & replay)"]
    WAL --> Exec["6. Surgical Execution & Verification<br/>(Deterministic sensors & [RECEIPT])"]
```

---

## 1. APEX-OS Autonomous Decision Engine
When faced with ambiguous forks, architectural trade-offs, or tool selection:
- **JTBD Diagnosis:** Uncover root causality via 5 Whys.
- **Via Negativa:** Strip redundant dependencies; leverage the Python Standard Library first.
- **Constraint Separation:** Separate conflicting parameters in Time, Space, Condition, or Scale.
- **IFR Asymptote:** Maximize Useful Function over Cost + Harm ($I \to \infty$).
- **6 Fire Filters:** Simplicity, First Principles, Antifragility, Scalability, Elegance, Resilience ($\ge 8.0/10$).

---

## 2. Dialectical Deliberation & Multi-Agent Debate
Prevents confirmation bias and premature convergence on high-stakes architecture choices:
- **The Proponent (Thesis):** Articulates optimal path, speed, and architectural alignment.
- **The Skeptic (Antithesis):** Attacks failure modes, security vulnerabilities, maintenance burden, and edge cases.
- **The Synthesizer (Synthesis):** Evaluates arguments against the Diamond Protocol, extracting a resilient Pareto-optimal consensus.
- **Protocol Bounds:** Strictly bounded to $\le 2$ rounds to prevent token exhaustion.

---

## 3. Hierarchical Task Network (HTN) Planning Standard
Replaces flat task checklists with contract-validated execution trees:
- **Compound Tasks:** High-level goals decomposed recursively into executable sub-tasks.
- **Primitive Tasks:** Atomic leaf actions with deterministic preconditions and postconditions.
- **Contract Gates:**
  - *Precondition:* Must evaluate to True before execution.
  - *Postcondition:* Must evaluate to True after execution.
- **Execution Rule:** Execution halts immediately if any precondition predicate fails.

---

## 4. Language Agent Tree Search (LATS) & Value Rollbacks
Provides resilient exploration beyond linear ReAct loops:
- **Branch Formulation:** Formulates 2–3 orthogonal candidate action branches.
- **State Value Reflection:** Evaluates each candidate branch against task invariants and Fire Filters.
- **Transactional Rollback:** On branch failure or blocker detection, immediately rolls back workspace state to the parent checkpoint, preserving context hygiene.

---

## 5. Durable Agent Sagas & Event-Sourced Write-Ahead Log (WAL)
Guarantees crash resilience and prevents duplicate execution across agent sessions:
- **Write-Ahead Logging:** Every non-idempotent tool invocation is logged to `saga_journal.jsonl` with status `PENDING` before tool invocation, and updated to `COMMITTED` or `FAILED` on completion.
- **Deterministic Idempotency Key:** `SHA256(step_index + tool_name + normalized_args)`.
- **Replay Short-Circuit:** On agent resume or retry, committed steps return cached receipts without re-executing external commands or mutating files.
- **Compensating Actions:** Failed multi-step sagas execute declared reverse compensation steps (e.g. `rm <file>`, `git checkout -- <file>`).

### Saga Journal Entry Schema (`saga_journal.jsonl`):
```json
{
  "saga_id": "saga_20261019_refactor_core",
  "step_id": "step_002",
  "idempotency_key": "9f8e7d6c...",
  "tool": "write_to_file",
  "status": "COMMITTED",
  "timestamp": "2026-10-19T19:50:00Z",
  "receipt": {"status": "OK", "bytes": 4096},
  "compensation": {
    "tool": "run_command",
    "command": "rm /path/to/target/file"
  }
}
```

---

## 🧠 Memory Stratification & Cache Alignment

| Tier | Storage | Target Token Size | Update Cadence |
| :--- | :--- | :---: | :--- |
| **Tier 1: Core Memory** | `active_context.md` | $< 250$ tokens | Every turn |
| **Tier 2: Recall Memory** | Transcript receipts window | $< 1,000$ tokens | Sliding window (last 20 steps) |
| **Tier 3: Archival Memory** | `standards/`, `runbooks/` | On-disk only | JIT on-demand lookup |

- **Stable Head Prefix Invariant:** System instructions, L0 Root Router, and tool definitions remain byte-identical across turns to ensure $90\%+$ KV-cache hits.

---

## 🧾 Closable Machine Receipt Protocol

Every autonomous workflow under Cognitive Agent OS must conclude with a verifiable receipt:

```text
[RECEIPT]
status: OK
subsystem: cognitive-agent-os
saga_id: saga_20261019_refactor_core
decision_score: 9.1/10
htn_plan_depth: 3
lats_branches_explored: 2
wal_committed_steps: 4
verification_witness: python3 harness/contracts.py -> exit 0
[/RECEIPT]
```

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TqrClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run cognitive-agent-os`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
