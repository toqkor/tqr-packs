---
type: Skill
title: Control Directives Wire Protocol Skill
name: directives
description: Look up typed uppercase control directives, encode and validate @@TOKEN wire frames, and render compact LLM system prompt blocks.
status: draft
license: MIT
tags: [directives, opcodes, wire-codec, aci, tokens]
generated: { by: "agent:directives-builder", at: "2026-12-28T12:55:00Z" }
verified: []
stale_after: "2027-06-28"
---

# Control Directives Wire Protocol Skill

Use this skill to exchange typed single-word uppercase control directives between scripts, runtime harnesses, and AI agents with minimal token overhead.

## Quick Execution

- **CLI:**
  ```bash
  tqr directives stats --json
  tqr directives lookup --query VERIFY --json
  tqr directives encode --token PASS --params '{"target":"tests/","count":64,"ms":180}' --json
  tqr directives prompt --max-chars 3200
  ```
- **MCP Tools:** `directives_lookup`, `directives_transduce`, `directives_phrasebook`.

## Wire Contract

1. Frame format: `@@<TOKEN>[ <key>=<typed_val> ...]` at column zero.
2. Optional header: `@codec id=control-directives-v1 version=1.0`.
3. Every token belongs to one of 12 categories (`240` canonical entries) with typed slots from 11 scalar types.
4. Spill verbose command logs with `@@SPILL target=<t> sha256=<hex> lines=<n>` and retrieve exact windows with `@@SLICE sha256=<hex> start=<a> end=<b>`.

## Pass Gate

Verify every multi-turn script-agent exchange with `directives_transduce(action="verify", text=...)` and confirm `valid == true`.
