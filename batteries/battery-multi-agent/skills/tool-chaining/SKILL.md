---
type: Skill
name: tool-chaining
title: "Tool Chaining"
description: "Autonomous tool chaining and sub-loop pipelining using Fuzz State Machine (FSM) sequences and NetworkX dependency graphs. Organizes disparate tools (MCPs, CLIs, scripts) into an orchestrated mesh with automatic friend/opponent discovery and Aleksakha Progressology capability chec"
status: draft
tags: [tqr, skill, battery-multi-agent]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Skill: Tool Chaining (Autonomous FSM Sub-Loop & Tool Mesh)

Unifies fragmented MCP servers, CLI binaries, and scripts into a self-organizing, token-efficient dependency graph. Instead of returning intermediate tool outputs to the agent context across multiple chat turns, this skill executes multi-step tool pipelines inside a sandboxed sub-loop and returns only a clean, synthesized answer.

```mermaid
flowchart TD
    UserQuery["User Task / Query"] --> ToolChainCLI["chain.py Dispatcher"]

    subgraph FSM ["Fuzz State Machine Engine"]
        Fuzzer["FSM Sequence Generator & Oracles"]
        Fuzzer --> StateSeq["Golden Sequence:<br/>REASONING -> SANDBOX_COMPUTE -> CRITIQUE_GATE -> SYNTHESIS"]
    end

    subgraph Mesh ["NetworkX & SQLite FTS5 Mesh"]
        Graph["Dependency Topology<br/>(COMPLEMENTS, OPPOSES, PIPES_TO)"]
        ToolsDB[("tools & relationships")]
    end

    ToolChainCLI --> FSM
    FSM <--> Mesh
    StateSeq --> SubLoop["Sandboxed Sub-Loop Execution<br/>(Tool A -> Tool B -> Tool C)"]
    SubLoop --> Synthesis["Clean Synthesized Output<br/>(< 8,000 chars, ~90% tokens saved)"]
```

---

## 1. Core Capabilities

1. **Sub-Loop Chaining (Zero Context Pollution):** Chained execution runs in an isolated sub-loop. Raw bytes stay in the sandbox; only the final derived result enters the conversation context.
2. **Topological Tool Mesh (NetworkX):**
   * **`COMPLEMENTS` («»):** Tools that feed or enrich each other (e.g., `context7` doc signatures $\to$ `context-mode` execution).
   * **`OPPOSES` / `CRITIQUES` (« / »):** Mandatory adversarial gates (e.g., code generation $\to$ `osvScanner` security gate $\to$ `ponytail` YAGNI bloat critique $\to$ `progress_evaluator`).
   * **`PIPES_TO`:** Streaming data directly without intermediate serialization.
3. **Aleksakha Progressology Invariant ($L_c \le L_d$):** Every generated sequence is checked against the Triad: if resource consumption exceeds capability gain (infantile bloat), the sequence is automatically rejected or pruned.
4. **Two-Tier Execution Policy:** Read-only analysis runs autonomously in one pass; code mutation strictly gates on human confirmation.
5. **Universal Portability:** Works in TQR (binding to `~/.local/state/tqr/tqr_mcp_mesh.db`) or standalone in any user project (`./.mesh/tool_mesh.db`).
6. **Quipu Chaining & Symbolic Telemetry (`quipu`):** Integrates natively with the `quipu` skill (`.ai/skills/quipu/`) to convert FSM execution lineages and sliding-window filaments into immutable Incan Quipu state DAGs with positional decimal knots, cartouches, material inclusions, and Top Cord mathematical reconciliations.

---

## 2. CLI Usage & Operations

The skill is driven by the bundled script `scripts/chain.py`:

### A. Run an Autonomous Chained Task
```bash
python scripts/chain.py run "<Task Description>" --intent <investigation|docs_lookup|refactoring|general>
```
*Executes the optimal FSM chain, routes through critique gates, and outputs a clean synthesis under 8,000 characters.*

### B. Onboard a New Tool (MCP, CLI, or Script)
When you install or create a new tool, register it into the graph:
```bash
python scripts/chain.py onboard \
  --id "<server/tool_id>" \
  --server "<server_name>" \
  --name "<tool_name>" \
  --category "<compute|search|security_audit|reasoning|memory>" \
  --desc "<Description of what the tool does>"
```
*The engine automatically queries SQLite FTS5, finds semantic neighbors, binds friends (`COMPLEMENTS`) and critics (`OPPOSES`), and places the tool in the topology.*

### C. Inspect Tool Relationships
```bash
# View network summary and categories
python scripts/chain.py summary

# Inspect who complements this tool
python scripts/chain.py friends "context-mode/ctx_execute"

# Inspect who critiques / audits this tool
python scripts/chain.py opponents "context-mode/ctx_execute"
```

### D. Benchmark & Kaizen Verification (100-Point System)
```bash
python scripts/chain.py benchmark
```
*Evaluates Context Pollution (30 pts), Turn Efficiency (25 pts), Latency/Reliability (20 pts), Chaining (15 pts), and Safety (10 pts).*

---

## 3. Integration into Agent Workflows

When handling non-trivial, multi-stage requests (e.g. "Find vulnerabilities in auth, check specs, and clean up bloat"):
1. **Never make fragmented serial tool calls** returning raw JSON to the chat window.
2. Delegate the pipeline to `chain.py run "<task>"`.
3. Receive the consolidated, verified synthesis in one single turn.

---

## 4. Security Invariants & Defense-in-Depth

- **SQLite PRAGMA Hardening:** Enforces `PRAGMA foreign_keys = ON;`, `PRAGMA journal_mode = WAL;`, `PRAGMA synchronous = NORMAL;`, and `PRAGMA busy_timeout = 5000;`. Applies restrictive permissions (`chmod 0600` on database file, `chmod 0700` on parent directory).
- **Input Validation & Bounds:** Rejects null bytes (`\0`), control characters, and length overflows (>128 chars for identifiers, >65536 chars for queries). Validates capability weights are finite floats ($0.0 \le w \le 100.0$) rejecting `NaN` and `Inf`.
- **Delimiter Injection Defense (CWE-117):** ContextCodec telemetry signals sanitize all node tokens by stripping control characters (`\r\n\t`) and delimiter glyphs (`[]⑂●◈∷∅`), preventing signal spoofing and log injection.
- **Mermaid Diagram XSS Defense (CWE-79):** Node labels, IDs, and relations are HTML-escaped and regex-sanitized during Mermaid export.
- **Topological Cycle Guard (CWE-400):** Depth-first search cycle detection (`has_cycle()`) halts infinite recursion in circular pipeline topologies.
- **Anti-Context Ceiling (DOU-62577):** Synthesis strictly enforces the 8,000-character ceiling (`MAX_HOOK_OUTPUT_CHARS = 8000`).

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TQRClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run tool-chaining`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
