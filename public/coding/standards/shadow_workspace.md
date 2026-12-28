---
type: Standard
title: "Shadow Workspace Staging Standard (Coding Mirror)"
description: "Coding-wing mirror of the ephemeral worktree and shadow staging standard protecting live workspaces during automated builds and refactoring."
tags: [tqr, coding, standard, shadow-workspace, isolation]
status: draft
generated: { by: "agent:w11-pub-corpora-a", at: "2026-12-25T12:35:00Z" }
verified: []
stale_after: "2027-06-25"
x-tqr-ccm-layer: standards
---

# Shadow Workspace Staging Standard (Coding Mirror)

## Scope

Ensures code generation, AST refactoring, and test execution isolate speculative edits inside temporary staging directories or Git worktrees before committing.

## Mandatory Invariants

1. **Zero Live Host Pollution:** Pass temporary config and state roots in tests (`tmp_path`) so local developer configurations remain untouched.
2. **Atomic Promotion:** Validate full `pytest`, `ruff`, and `mypy --strict` passes in isolation before integrating changes.
3. **Clean Recovery:** Pair staged edits with durable write-ahead logs (`okf/standards/durable_sagas.md`) for deterministic rollback on interruption.
