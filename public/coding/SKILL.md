---
type: Skill
title: Coding Domain Pack Operational Skill
name: coding
description: Analyze Python and Rust AST complexity, compute CRAP risk scores, verify refactoring signature preservation, and query the curated CS lexicon via CLI, MCP, and FastAPI under harness-pack/v1.
status: draft
license: MIT
tags: [tqr, harness-pack, coding, ast, crap, lexicon]
generated: { by: "agent:w4-packs-eng", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
---

# `tqr-domain-coding` Operational Skill

Use this pack to score Python and Rust code complexity, catch defensive smells before review, verify refactoring signature safety, and resolve clean-code terminology via `cs-lexicon`.

## When to Use

- Auditing Python or Rust functions for cyclomatic complexity, CRAP risk (`> 15`), mutable defaults, bare `except`, or unsafe Rust blocks.
- Verifying that a refactoring keeps every public function signature intact while lowering or maintaining peak complexity.
- Querying standardized computer science and defensive Python definitions through `tqr cs-lexicon` or `coding_cs_lexicon`.

## When NOT to Use

- Replacing `mypy`, `ruff`, or `cargo test` during CI verification; run this pack alongside standard linters and tests.
- Editing files automatically; this pack inspects source text without mutating workspace files.

## Ordered Workflow

1. Read [ccm/README.md](ccm/README.md) for fast L1 routing.
2. Run `coding_ast_metrics` or `analyze_python_source()` / `analyze_rust_source()` before modifying complex modules.
3. Supply both `before_source` and `source` to `check_refactoring_safety()` to prove public signatures stay intact.
4. Query `tqr cs-lexicon lookup <term> --json` when aligning architectural terms across PRs and specs.

## Critical Invariants

- Target cyclomatic complexity `<= 10` and CRAP score `<= 15.0` for core modules.
- Preserve `#![forbid(unsafe_code)]` on pure-safe Rust kernels.
- Read [docs/SPECIFICATION.md](docs/SPECIFICATION.md) for normative formulas and [docs/TROUBLESHOOTING_AND_DEBUGGING.md](docs/TROUBLESHOOTING_AND_DEBUGGING.md) for fixes.
