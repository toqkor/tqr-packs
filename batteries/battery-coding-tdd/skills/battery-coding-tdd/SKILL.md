---
type: Skill
name: battery-coding-tdd
title: Classic TDD and Defensive AST Host Skill
description: Enforce Red-Green-Refactor cycles, Python AST cyclomatic complexity ceilings, and safe Rust defaults.
tags: [tqr, battery, tdd, python, rust]
status: draft
generated: { by: "agent:w4-batteries-a", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
pack_protocol: harness-pack/v1.1
---

# Battery Coding TDD Host Skill

Apply Classic TDD discipline and AST quality ceilings on every engineering task.

## Steps

1. Write failing unit tests first and log a `red` ledger entry (`tests_passed: false`, nonzero `exit_code`).
2. Implement the smallest code change that makes tests pass and log a `green` ledger entry (`tests_passed: true`, `exit_code: 0`).
3. Call `battery_tdd_check` with `ledger`, `python_source`, or `rust_source` before refactoring.
4. Keep every Python function at complexity `<= 10` and length `<= 50` lines, and keep safe Rust modules free of `unsafe` and production `.unwrap()`.

## Guardrails

- Never mark a `green` step without a prior failing `red` entry.
- Never ship mutable default arguments or bare exception clauses in Python code.
- Keep unit tests passing throughout every `refactor` step.
