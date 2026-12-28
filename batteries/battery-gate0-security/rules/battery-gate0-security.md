---
type: Rule
title: Gate-0 Pre-Flight Security and Hook Ceiling Rule
description: Enforce Gate-0 pre-flight security invariants, Python AST safety checks, and the 8000-character hook payload ceiling.
trigger: model_decision
globs: "**/*.py, **/hooks/**/*.json, **/pack.toml, **/rules/*.md"
status: draft
tags: [rule, battery, gate0, security, hooks, ast]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Gate-0 Pre-Flight Security and Hook Ceiling (`battery-gate0-security`)

1. **Enforce the 8000-Character Hook Cap:** Measure every hook response and host asset before delivery; reject or truncate outputs above `8000` characters.
2. **Block Dynamic Code Execution:** Forbid untrusted dynamic evaluation and statement execution builtins in Python modules; use `ast.literal_eval` or explicit dispatch tables instead.
3. **Forbid Shell Subprocess Mode:** Invoke child processes with `list[str]` arguments and explicit timeouts; never pass a shell activation flag.
4. **Reject Unsafe Deserialization:** Use JSON, TOML, or safe YAML loaders instead of binary pickle or unsafe YAML parsers on untrusted data.
5. **Narrow Exception Handlers:** Replace bare exception handlers with specific exception classes so cancellation and keyboard interrupts propagate cleanly.
