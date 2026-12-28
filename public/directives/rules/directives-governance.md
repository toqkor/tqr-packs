---
type: Rule
title: Directives Governance Rule
description: Enforce collision-free @@TOKEN wire framing, typed scalar validation, single-word uppercase dominance, and 8000-character hook ceilings.
trigger: model_decision
globs: "**/*.dirc, **/plugin.py, **/hooks/*.py"
status: draft
tags: [rule, directives, governance, wire-codec, opcodes]
generated: { by: "agent:directives-builder", at: "2026-12-28T12:55:00Z" }
verified: []
stale_after: "2027-06-28"
---

# Directives Governance Rule

1. **Require Start-of-Line Sentinel:** Prefix every in-band directive frame with `@@TOKEN` at column zero so log lines never collide.
2. **Enforce Strict Scalar Types:** Validate every `key=value` slot against the declared `ScalarType` before dispatching actions.
3. **Prefer Single-Word Uppercase Tokens:** Keep at least 85 percent of lexicon entries single-word uppercase ASCII tokens.
4. **Spill Verbose Output Off-Context:** Replace oversized logs with `@@SPILL` SHA-256 pointers and read bounded windows via `@@SLICE`.
5. **Verify Idempotence and Replies:** Confirm `normalize(normalize(x)) == normalize(x)` and check valid FSM replies before committing flows.
6. **Respect Hook Budgets:** Keep every skill, rule, and rendered system prompt reference block at or below `8000` characters.
