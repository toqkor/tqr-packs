---
type: Skill
name: battery-coding-tdd
title: Battery Coding TDD Operational Skill
description: Validate Plan-Gated Classic TDD Red-Green-Refactor ledgers, compute Python AST cyclomatic complexity and function length limits, and audit defensive Python and Rust code via battery_tdd_check.
tags: [tqr, battery, tdd, ast, python, rust]
status: draft
generated: { by: "agent:w4-batteries-a", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
pack_protocol: harness-pack/v1.1
license: MIT
---

# `battery-coding-tdd` Operational Guide (`v2.0.0`)

Use `battery-coding-tdd` whenever implementing Python or Rust modules so every feature follows strict Red-Green-Refactor discipline and stays within complexity ceilings.

## Core Capabilities

1. **Classic TDD Ledger Validator (`validate_tdd_ledger`):** Verifies ordered `plan -> red -> green -> refactor` steps. Confirms every `red` phase captures a failing test (`tests_passed: false` or nonzero `exit_code`), every `green` phase follows `red` with passing tests, and every `refactor` phase keeps tests green.
2. **Python AST Quality Inspector (`analyze_python_ast_metrics`):** Calculates per-function McCabe cyclomatic complexity (default ceiling `<= 10`) and line length (default ceiling `<= 50`), while flagging mutable default arguments and bare exception handlers.
3. **Defensive Rust Linter (`check_rust_defensive_rules`):** Verifies `#![forbid(unsafe_code)]`, flags `unsafe` blocks or functions, and detects production `.unwrap()` or `.expect(` calls outside `#[cfg(test)]` modules.

## Ordered Workflow

1. Record the failing `red` test run before writing implementation code.
2. Write minimal `green` code that turns tests green without speculative abstractions.
3. Run `battery_tdd_check` with `ledger` and `python_source` (or `rust_source`) during the `refactor` step.
4. Decompose any function exceeding complexity `10` or `50` lines and re-run verification until `passed` returns `true`.

## Operational Invariants

- Never skip a failing `red` test run before declaring `green`.
- Replace mutable Python default arguments (`[]`, `{}`) with `None` guards.
- Enforce `#![forbid(unsafe_code)]` at crate root in safe Rust libraries.

Read [docs/REFERENCE_AND_TROUBLESHOOTING.md](docs/REFERENCE_AND_TROUBLESHOOTING.md) for exact metrics formulas and troubleshooting steps.
