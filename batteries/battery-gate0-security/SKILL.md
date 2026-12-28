---
type: Skill
name: battery-gate0-security
title: Battery Gate-0 Security Operational Skill
description: Run Gate-0 pre-flight text rules, Python AST security checks, and 8000-character hook ceiling guards via register_gate0_rules and battery_gate0_audit.
tags: [tqr, battery, gate0, security, hooks, ast]
status: draft
generated: { by: "agent:w4-batteries-a", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
pack_protocol: harness-pack/v1.1
license: MIT
---

# `battery-gate0-security` Operational Guide (`v2.0.0`)

Use `battery-gate0-security` to enforce deterministic pre-flight security checks across agent prompts, lifecycle hooks, and staged Python source files.

## Core Capabilities

1. **Dynamic Gate-0 Regex Rules (`register_gate0_rules`):** Supplies declarative dictionaries (`rule_id`, `pattern`, `message`, `severity`) directly to `tqr-core`'s hook runner and MCP `gate0_check`. Flags single-line hook overflows above `8000` characters, dynamic code evaluation calls, dynamic statement execution calls, unsafe binary deserialization, and shell subprocess flags.
2. **Pure-Stdlib Python AST Inspector (`audit_python_ast`):** Parses Python modules safely without executing code, reporting dynamic code-execution builtins, shell-enabled subprocess keyword arguments, and bare exception handlers.
3. **Hook Budget Enforcer (`check_hook_budget`):** Measures exact character counts against a strict ceiling (`<= 8000` characters) and reports exact overflow bytes.

## Ordered Workflow

1. Mount `battery-gate0-security` through `PackRegistry.discover()` so `tqr-hook` loads all dynamic regex rules automatically.
2. Invoke `battery_gate0_audit` on staged Python code or hook text before executing commands or committing patches.
3. Resolve every `CRITICAL` and `HIGH` finding and re-run the audit until `passed` returns `true`.

## Operational Invariants

- Never disable the `8000`-character hook budget ceiling in production adapters.
- Replace dynamic code execution with explicit dispatch tables or `ast.literal_eval`.
- Pass argument lists to `subprocess.run` without activating a shell interpreter.

Read [docs/REFERENCE_AND_TROUBLESHOOTING.md](docs/REFERENCE_AND_TROUBLESHOOTING.md) for rule IDs, MCP schemas, and remediation playbooks.
