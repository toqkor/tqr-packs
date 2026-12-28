---
type: Rule
title: "Defensive Python 3.11+ Typing and Boundary Parsing Rule"
description: "Enforce strict mypy annotations, frozen boundary dataclasses, explicit subprocess list arguments, and bounded network timeouts across Python modules."
trigger: model_decision
globs: "**/src/**/*.py, **/pyproject.toml"
status: draft
tags: [rule, battery, coding, python, typing]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Defensive Python 3.11+ Typing and Boundary Parsing Rule (`battery-coding-tdd`)

Enforce strict mypy annotations, frozen boundary dataclasses, explicit subprocess list arguments, and bounded network timeouts across Python modules.

1. **Pass `mypy --strict --warn-unreachable`:** Annotate every function signature, return type, and generic container explicitly without hiding defects behind broad ignores.
2. **Validate at System Boundaries:** Parse untrusted JSON, TOML, YAML, and CLI arguments into typed frozen dataclasses before core logic executes.
3. **Forbid `shell=True` (CWE-78):** Invoke child processes strictly via `list[str]` argv sequences with `shell=False` and `stdin=subprocess.DEVNULL`.
4. **Set Explicit Timeouts (CWE-400):** Require bounded timeouts (`15..30s`) on every network client call and handle expected exceptions narrowly.
