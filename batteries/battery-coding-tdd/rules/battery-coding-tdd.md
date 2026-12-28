---
type: Rule
title: Plan-Gated Classic TDD and Defensive Craft Rule
description: Enforce Red-Green-Refactor TDD discipline, Python AST cyclomatic complexity ceilings, and safe Rust defaults.
trigger: model_decision
globs: "src/**/*.py, tests/**/*.py, rust/**/*.rs, **/pyproject.toml"
status: draft
tags: [rule, battery, tdd, ast, python, rust]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Plan-Gated Classic TDD and Defensive Craft (`battery-coding-tdd`)

1. **Follow Red -> Green -> Refactor Strictly:** Prove every new requirement fails first (`red`), turn it passing with minimal code (`green`), and keep tests passing throughout cleanup (`refactor`).
2. **Cap Function Complexity:** Keep every Python function at McCabe cyclomatic complexity `<= 10` and length `<= 50` lines; split multi-branch workflows into pure helpers.
3. **Eliminate Python Footguns:** Replace mutable default arguments (`[]`, `{}`, `set()`) with `None` sentinels and catch specific exception classes instead of bare `except:`.
4. **Enforce Safe Rust Defaults:** Declare `#![forbid(unsafe_code)]` at crate root and return `Result`/`Option` instead of calling `.unwrap()` or `.expect(` in production code.
5. **Preserve Independent Verification:** Run `pytest`, `ruff`, and strict `mypy` cleanly before handing changes to an independent verifier.
