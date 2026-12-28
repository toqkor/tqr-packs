---
type: Rule
title: Coding Governance Rule
description: Mandatory AST complexity limits, CRAP thresholds, refactoring signature safety, and safe Rust invariants.
trigger: model_decision
globs: "**/*.py, **/*.rs, **/pyproject.toml"
status: draft
tags: [rule, coding, governance, ast, crap]
generated: { by: "agent:w4-packs-eng", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
---

# Coding Governance Rule

1. **Complexity Ceiling:** Decompose Python or Rust functions whose cyclomatic complexity exceeds `10` or whose CRAP score exceeds `15.0`.
2. **Defensive Python:** Reject mutable default arguments, bare `except` blocks, and untyped public functions (`mypy --strict`).
3. **Pure-Safe Rust:** Preserve `#![forbid(unsafe_code)]` on kernel crates and avoid unchecked `.unwrap()` calls on external inputs.
4. **Safe Refactoring:** Confirm `check_refactoring_safety()` reports zero removed public symbols, zero signature breaks, and `complexity_delta <= 0`. See [../docs/SPECIFICATION.md](../docs/SPECIFICATION.md).
