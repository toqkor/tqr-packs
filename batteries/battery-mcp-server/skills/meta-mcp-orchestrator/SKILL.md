---
name: meta-mcp-orchestrator
type: Skill
description: Meta-MCP Orchestrator & Sub-Loop Chaining Engine for TQR. Chains multiple MCP servers (context-mode, context7, sequential, mempalace, security, ponytail) in sandbox sub-loops via NetworkX tool graphs and Fuzz State Machine sequences. Eliminates context pollution, saves up to 90% of tokens, enforces Aleksakha Progressology capability checks, and returns only clean synthesized answers.
version: 1.0.0
status: stable
tags:
  - meta-mcp
  - fsm
  - networkx
  - tool-chaining
  - sub-loop
  - token-saving
  - zero-dump
ccm_layer: core-harness
tqr_version: "2026.10.20"
disable-slash-command: false
---

# Skill: Meta-MCP Orchestrator & Sub-Loop Chaining

Unifies fragmented MCP servers into an autonomous, token-efficient tool mesh governed by Fuzz State Machines and NetworkX dependency graphs.

```mermaid
flowchart LR
    A["Agent Query"] --> B["Meta-MCP Dispatcher"]
    B --> C["1. FSM Sequence Resolution"]
    C --> D["2. Sandbox Sub-Loop Chaining<br/>(Tool A -> Tool B -> Tool C)"]
    D --> E["3. Critique Gate<br/>(Security + Ponytail + Progressology)"]
    E --> F["Clean Synthesized Output<br/>(< 8,000 chars, ~90% tokens saved)"]
```

---

## 1. When to Use
Invoke this skill or the dispatcher whenever a task requires:
* Multi-step codebase investigation spanning documentation, AST graphs, and execution.
* Pipelining output of one MCP into another without dumping intermediate JSON into the prompt.
* Automatic adversarial audit of code before proposing edits.
* Onboarding a new MCP tool to discover its friends, opponents, and graph placement.

---

## 2. Command Interfaces

### A. Autonomous Task Dispatch
```bash
python3 ~/.local/share/tqr/harness/mesh/meta_mcp_dispatcher.py "<Query>" --intent <investigation|docs_lookup|refactoring|general>
```

### B. Tool Graph Query & Onboarding
```bash
# View network topology
python3 ~/.local/share/tqr/harness/mesh/tool_graph.py summary

# Find opponents/critiques of a tool
python3 ~/.local/share/tqr/harness/mesh/tool_graph.py opponents -t context-mode/ctx_execute

# Onboard a new MCP tool
python3 ~/.local/share/tqr/harness/mesh/tool_graph.py onboard \
  --tool "<server/tool>" --server "<server>" --name "<tool_name>" --category "<category>" --desc "<description>"
```

### C. Benchmark & Kaizen Verification
```bash
python3 ~/.local/share/tqr/harness/mesh/benchmark_mcp.py --post
```

---

## 3. Progressology & Safety Guarantees
* **Autonomous Read-Only Gate:** States `REASONING`, `DOC_RESOLUTION`, `SANDBOX_COMPUTE`, and `CRITIQUE_GATE` execute autonomously in one pass.
* **Human Mutation Gate:** State `MUTATION_PREPARE` halts before touching disk, requesting explicit user verification.
* **Aleksakha Invariant ($L_c \le L_d$):** Sequence is rejected if token consumption exceeds the capability gain (anti-infantilism).
* **Silent Truncation Guard:** Output strictly bounded below 8,000 characters.

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TqrClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run meta-mcp-orchestrator`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
