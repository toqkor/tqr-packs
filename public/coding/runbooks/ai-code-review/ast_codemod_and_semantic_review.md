---
type: Reference
title: AST/Codemod-First Refactoring & Semantic Review Runbook
description: Operational runbook for ast-grep, Semgrep Autofix, LibCST, per-file coverage gates, and semantic diff review.
tags: [tqr, coding, refactoring, ast-grep, semgrep, libcst]
status: stable
generated: { by: "corp-vp-eng", at: "2026-12-12T22:50:00Z" }
stale_after: "2027-06-12"
x-tqr-domains: ["coding"]
---

# AST/Codemod-First Refactoring & Semantic Review

Large-scale mechanical refactors MUST use syntax- or type-aware tools rather than regex find-and-replace or unguided multi-file edits.

## 1. Tool Selection Ladder (Lightest Deterministic First)
1. **Language-native formatter/rewriter:** `gofmt -r` / `gopatch` for Go.
2. **Tree-sitter structural rules:** `ast-grep scan -r rule.yml src/` (commit `rule.yml` beside migrations so long-lived branches can replay).
3. **Unified lint + autofix:** `semgrep --config rule.yaml --autofix src/` (same rule detects in CI without `--autofix`).
4. **Full-fidelity Python CST:** `libcst` (`CSTTransformer`) when preserving comments/whitespace trivia or complex scope logic.
5. **Type-attributed multi-repo:** `OpenRewrite` (Java/JVM) or `jscodeshift` (JS/TS) when type resolution or import-origin checks are required.

## 2. Pre-Rewrite & Post-Rewrite Gates
1. **Per-File Call-Site Coverage:** Measure `coverage.py` on the exact files to be rewritten (never repo averages). Add characterization tests at uncovered call sites *before* running the codemod.
2. **Isolated Branch & Scoped Commits:** Put mechanical changes on a dedicated branch; commit per directory or owning team so `git bisect` isolates regressions immediately.
3. **Semantic & Blast-Radius Check:** Run `tqr.review.check_ast_semantic_invariants()` and `check_diff_slice_gate()` (`<= 700` non-test LOC per PR slice).
4. **Undo-the-Fix & Scope Audit:** Run `verify_undo_fix_witness()` on new tests and `audit_unasked_scope()` on the final diff.
