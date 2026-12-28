---
type: Rule
title: "Characterization-Locked Python Refactoring Invariants"
description: "Protect behavioral equivalence during refactoring via characterization tests, bounded McCabe cyclomatic complexity, and AST safety checks."
trigger: model_decision
globs: "**/src/**/*.py, **/tests/**/*.py"
status: draft
tags: [rule, battery, coding, refactoring, ast]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Characterization-Locked Python Refactoring Invariants (`battery-coding-tdd`)

Protect behavioral equivalence during refactoring via characterization tests, bounded McCabe cyclomatic complexity, and AST safety checks.

1. **Lock Behavior Before Refactoring:** Confirm existing characterization and unit tests pass green before changing module structure.
2. **Enforce Small Cohesive Functions:** Keep cyclomatic complexity and function length bounded so changes remain easy to audit and test.
3. **Preserve Public API Signatures:** Avoid removing or renaming exported symbols or default parameters without a SemVer compatibility plan.
4. **Run Full Lint and Type Gates:** Verify `pytest`, `ruff check --no-cache`, and `mypy --strict` after every refactor step.
