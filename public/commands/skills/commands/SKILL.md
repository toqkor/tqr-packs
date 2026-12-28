---
type: Skill
title: Commands Host Asset Skill
name: commands
description: Recommend verified CLI/MCP commands, enforce prefix-matchable command shapes, and screen all 17 shell quarantine patterns.
status: draft
tags: [commands, gate0, quarantine, atlas, host-asset]
generated: { by: "agent:w4-packs-eng", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
---

# Commands Host Skill

Query `commands_advise` before running ad-hoc terminal commands, and pass custom snippets through `commands_quarantine_check`.

## Checklist

1. Prefer prefix-matchable direct binary invocations with literal arguments.
2. Eliminate all 17 quarantine hazards (`CMD_Q01`..`CMD_Q17`) before `PreToolUse`.
3. Keep hook emissions strictly at or under `8000` characters.

Read [../../docs/SPECIFICATION.md](../../docs/SPECIFICATION.md) for the complete 17-rule catalog.
