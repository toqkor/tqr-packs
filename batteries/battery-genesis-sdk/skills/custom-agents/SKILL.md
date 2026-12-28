---
type: Skill
name: custom-agents
title: "Custom Agents"
description: "Author, audit, and export custom Antigravity/TQR subagents using validated frontmatter, native agy tools, tqr team audit-agents, and tqr team export-claude."
status: draft
tags: [tqr, skill, battery-genesis-sdk]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# `/custom-agents` — Custom Agent Authoring, Auditing & Export

## Purpose
Design minimal, spec-compliant subagent profiles that enforce least-privilege tool boundaries, prevent `always_on` context bloat, and pass automated schema and Gate-0 audits.

## 1. Canonical Frontmatter Reference
Every custom agent `.md` file MUST use clean YAML frontmatter with explicit guardrails:

```yaml
---
name: example-specialist
description: "Single-sentence mission statement."
model: pro # flash | pro | cross_pool
permissionMode: default # default | acceptEdits | plan | dontAsk
maxTurns: 30
memory: project # user | project | local
isolation: worktree # none | worktree
skills: [agent-teams]
tools: [read_file, edit_file, write_file, run_command, send_message]
disallowedTools: []
inheritCustomizations: false
---
```

### Field Rules
- **`tools` & `disallowedTools`:** Restrict strictly to valid native `agy` tools:
  `read_file`, `edit_file`, `write_file`, `run_command`, `send_message`, `invoke_subagent`, `manage_subagents`, `call_mcp_tool`.
  For `READ_ONLY` verifiers (`write_access: false`), omit `write_file` and `edit_file` from `tools`, add `disallowedTools: [write_file, edit_file]`, and set `permissionMode: plan`.
- **`model`:** Downshift recon/patchers to `flash`; use `pro` for deep architecture/PMO; use `cross_pool` for independent `READ_ONLY` QA/skeptic roles.
- **`permissionMode`:** `default` (standard prompts), `acceptEdits` (bounded file edits), `plan` (`READ_ONLY` analysis), or `dontAsk` (pre-approved headless tasks).
- **`maxTurns`:** Hard turn ceiling (`15–40`) preventing runaway agent loops.
- **`memory`:** `project` (repo-scoped persistent knowledge), `local` (machine-local), or `user` (cross-project).
- **`isolation`:** `worktree` for concurrent code writers needing git isolation; `none` for read-only reviewers, scouts, or coordinators.
- **`skills`:** On-demand skill names loaded only when invoked (zero `rules/` / `0` mandatory `always_on` tokens).
- **`inheritCustomizations: false`:** Keeps subagent prompts deterministic and immune to ambient host customization drift.

## 2. Auditing Agents: `tqr team audit-agents`
Before registering or committing new agent files, run the automated auditor via `run_command`:
```bash
tqr team audit-agents
```
What `tqr team audit-agents` validates:
1. Valid native `agy` tool names only (rejects unknown or legacy non-native tool IDs).
2. `READ_ONLY` consistency (`write_access: false` has no write tools in `tools` and blocks `write_file`/`edit_file`).
3. Frontmatter completeness (`model`, `permissionMode`, `maxTurns`, `memory`, `isolation`, `skills`, `inheritCustomizations: false`).
4. Byte-budget compliance (`agents/*.md < 5,500` bytes, `SKILL.md < 8,000` bytes).
5. Gate-0 self-trigger safety (zero banned trigger literals, secrets, or PII).

## 3. Exporting to Claude Format: `tqr team export-claude`
To project validated TQR/Antigravity agent profiles into Claude Code compatible agent definitions:
```bash
tqr team export-claude
```
`tqr team export-claude` maps:
- Frontmatter fields (`tools`, `disallowedTools`, `model`, `permissionMode`, `maxTurns`, `memory`, `isolation`, `skills`) into portable Claude agent headers.
- Native tool declarations and `READ_ONLY` constraints without leaking host-specific internal paths or Gate-0 triggers.
- Re-run `tqr team audit-agents` after any manual edit before running `tqr team export-claude`.
