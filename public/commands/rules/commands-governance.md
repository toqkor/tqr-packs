---
type: Rule
title: Commands Governance Rule
description: Mandatory known-first CLI lookup, prefix-matchable invocation discipline, and 17-pattern Gate-0 shell quarantine.
trigger: model_decision
globs: "**/*.sh, **/*.py, **/Makefile, **/.github/workflows/*.yml"
status: draft
tags: [rule, commands, governance, gate0, quarantine]
generated: { by: "agent:w4-packs-eng", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
---

# Commands Governance Rule

1. **Known-First Lookup:** Query `commands_advise` or `/api/v1/packs/commands/atlas` before inventing complex shell pipelines.
2. **Prefix-Matchable Discipline:** Invoke target binaries directly with literal arguments; avoid shell chaining, variable expansions, and wrapper binaries (`env`, `sudo`, `xargs`).
3. **17-Pattern Quarantine Gate:** Enforce `CMD_Q01`..`CMD_Q17` dynamically through `register_gate0_rules()` on every pre-execution hook.
4. **Hook Budget:** Keep all command host assets and hook responses within `8000` characters per [../docs/SPECIFICATION.md](../docs/SPECIFICATION.md).
