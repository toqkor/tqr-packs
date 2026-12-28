---
type: Skill
title: Commands Domain Pack Operational Skill
name: commands
description: Query the curated CLI/MCP command atlas, verify prefix-matchable command shapes, and enforce 17 unsafe shell quarantine rules via Gate-0 hooks, MCP, and FastAPI under harness-pack/v1.
status: draft
license: MIT
tags: [tqr, harness-pack, commands, gate0, quarantine]
generated: { by: "agent:w4-packs-eng", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
---

# `tqr-domain-commands` Operational Skill

Use this pack to select verified CLI/MCP commands first, keep command shapes prefix-matchable, and screen shell snippets against all 17 Gate-0 quarantine patterns before execution.

## When to Use

- Looking up known-good diagnostic, testing, linting, typing, search, or governance commands before inventing ad-hoc shell pipelines.
- Screening agent-generated shell commands with `commands_quarantine_check` or `tqr-hook` prior to `PreToolUse` execution.
- Auditing whether a command stays prefix-matchable (direct binary invocation, literal arguments, zero chaining or variable expansion).

## When NOT to Use

- Replacing kernel sandboxing or container isolation when executing untrusted third-party binaries.
- Authoring long POSIX shell programs where `shellcheck` and dedicated Python scripts fit better.

## Ordered Workflow

1. Read [ccm/README.md](ccm/README.md) for fast L1 routing.
2. Call `commands_advise` with a concise task query to retrieve curated, read-only, prefix-matchable recipes.
3. Screen any custom shell command through `commands_quarantine_check` before execution.
4. Replace flagged commands using the returned `suggested_alternatives` and `prefix_check.recommendation`.

## Critical Invariants

- All 17 quarantine rules (`CMD_Q01`..`CMD_Q17`) mount dynamically through `register_gate0_rules()` with zero static core imports.
- Keep every hook payload and host asset at or below `8000` characters (`max_hook_chars = 8000`).
- Read [docs/SPECIFICATION.md](docs/SPECIFICATION.md) for the complete 17-rule catalog and [docs/TROUBLESHOOTING_AND_DEBUGGING.md](docs/TROUBLESHOOTING_AND_DEBUGGING.md) for fixes.
