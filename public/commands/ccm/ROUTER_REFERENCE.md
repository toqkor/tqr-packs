---
type: Reference
title: CCM — Commands Domain Router
description: JIT router for 43,461 mined CLI/MCP events, 10 categories, 17 quarantine rules, and mandatory stack.
tags: [ccm, commands, cli, quarantine, tqr]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-02" }
verified:
  - { by: "agent:antigravity", at: "2026-12-02" }
stale_after: "2027-06-02"
ccm_layer: domain
---

# Commands Router (`domain:commands`)
Mined: **602** sessions, **43,461** atomic commands, **3,123** canonical (**1,597** recurring), **17** quarantine rules, **2,561** scratch scripts.

## 🔀 Task ↔ JIT Routing Matrix

| Task | Read (JIT) | Scope |
| :--- | :--- | :--- |
| **Agent Instructions & Methodology** | [`../methodologies/agent_instructions_commands.md`](../methodologies/agent_instructions_commands.md) | ACI ergonomics, `clig.dev`, MCP schemas, OWASP CWE-78 defense. |
| **ACI Methodology Skill** | [`../skills/aci-commands-methodology/SKILL.md`](../skills/aci-commands-methodology/SKILL.md) | Compact JIT skill for Known-First lookup & safe command invocation. |
| **Fast lookup (FTS5)** | `tqr commands advise` · `data/commands_fts.db` | `< 2 ms` seal-keyed FTS5 across `commands_atlas.quipu` + `qloom/weaves/`. |
| **Lookup commands** | [`catalog/commands_register.md`](catalog/commands_register.md) | 10 categories (`C01`–`C10`), 120 top, 1,597 recurring & static CLIs. |
| **Quarantine rules** | [`quarantine/dangerous_and_failed.md`](quarantine/dangerous_and_failed.md) | 17 failed/unsafe patterns, Gate-0/CWE & fixes. |
| **Co-occurrence** | [`relations/cooccurrence_matrix.md`](relations/cooccurrence_matrix.md) | 993 Friends (`PMI>1.2`), Opponents, 180 Neutrals. |
| **Ecosystem stack** | [`ecosystem/mandatory_stack.md`](ecosystem/mandatory_stack.md) | 6 plugins, 195 skills, 6 hooks, 23 `oss/` pkgs, MCPs. |
| **Curate & mine** | [`../../../skills/commands-curator/SKILL.md`](../../../skills/commands-curator/SKILL.md) | Skill + [`mine_sessions.py`](../scripts/mine_sessions.py). |
| **Raw JSON & Loom** | [`../data/session_mining_stats.json`](../data/session_mining_stats.json) | Stats + [`commands_atlas.quipu`](../quipu/commands_atlas.quipu) & [`commands_router.qloom`](../qloom/commands_router.qloom). |
| **editorial_corpus CLI** | [`../../editorial_corpus/ccm/commands/commands.md`](../../editorial_corpus/ccm/commands/commands.md) | 73 `editorial_corpus` CLIs & MCR recipes. |

## ⚡ Known-First Lookup & 4-Layer Lifecycle
- **FTS5 Engine (`< 2 ms`):** `commands_fts.db` (seal-keyed SQLite FTS5) serves `tqr commands advise "<task>"` & `search` from `commands_atlas.quipu` + `qloom/weaves/`, rebuilding only on source seal drift.
- **L1 `PreInvocation`:** Injects compact Known-First command/weave card before planning (Gate 0 Reuse-First).
- **L2 `PreToolUse` (`write_file`):** Checks new `scratch/*.py` writes against existing scripts/CLIs to prevent duplication.
- **L3 `PreToolUse` (`invoke_subagent`):** Seeds subagent prompts with matched `tqr commands advise` commands & quarantine guards.
- **L4 `PostToolUse` (recovery):** Routes failed tool calls via `relations/cooccurrence_matrix.md` recovery edges.

## 🗂 CCM Layer Map
- **L0:** `AGENTS.md` / `GEMINI.md` · **L1:** `ccm/README.md` · **L2:** `skills/commands-curator/SKILL.md`
- **L3:** `ccm/catalog/` · `ccm/quarantine/` · `ccm/relations/` · `ccm/ecosystem/` · `quipu/` · `qloom/`
- **L4:** `okf_ccm_lint.py` · `l0_budget.py` · `tqr commands verify`
