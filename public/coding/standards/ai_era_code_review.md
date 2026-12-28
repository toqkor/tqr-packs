---
type: Reference
title: AI-Era Code Review & Verification Standard
description: Vendor-agnostic gates for <= 700 LOC diff slicing, subtractive consolidation, 5-check adversarial review, undo-the-fix TDD witnesses, and statefuzz concurrency proofs.
tags: [tqr, coding, code-review, tdd, ast, security, bssn, statefuzz]
status: stable
generated: { by: "corp-vp-eng", at: "2026-12-12T22:50:00Z" }
verified: []
stale_after: "2027-06-12"
x-tqr-domains: ["coding", "evals_governance"]
---

# AI-Era Code Review & Verification Standard

Human reviewers cannot read 400+ hours/week of generated diffs line-by-line. Shift review from syntax inspection to **subtractive consolidation, spec invariants, bounded slices, semantic/AST gates, and executable witnesses** (normative rules: [subtractive-ai-consolidation-and-verification.md](../rules/subtractive-ai-consolidation-and-verification.md)).

## 1. Pre-Implementation & Diff Slice Gate (T3.1, `COD-R006`)
- **Ceiling:** `<= 700` changed non-test LOC per PR/slice (excluding `tests/`, `*.md`, `*.rst`, `*.lock`, `*.min.*`).
- **Spec-Coupling Slice Triggers:** Split any spec task before coding if it touches `> 1` component, lists `> 5` detail bullets, or requires `> 40` words of logic.
- **Decision Hygiene & Slice Ranking:** Triage changes via Cynefin × `ONE_WAY_DOOR` vs `TWO_WAY_DOOR` (`tqr-decide triage`), run Klein Pre-Mortem (`A15`) on irreversible/high-blast slices, and rank competing refactoring slices via Dung/ASPIC+ `rostra` + BWM/MCDA (`tqr-decide argue|mcda|regret`).
- **Pre-Impl Estimate & Cadence:** Estimate LOC via `tqr.review.estimate_pre_impl_loc()`; reslice if `> 700`. Ship specification/contract PRs first; keep post-release bugfix spec + code updates in the same PR.

## 2. Four Subtractive Pillars, Ideal Final Result (IFR) & Option-0 (`T3.2, T3.4, T3.5`, `COD-R001`..`COD-R005`)
1. **Option-0 Baseline & Reuse-Before-Create:** Evaluate Ockham MDL / Wu-Wei Option-0 (*"delete / do not add / fold into existing file in `<= 40` LOC"*) plus `rg` and `SQLiteCodeGraph.analyze_impact()` before creating any new module, CLI gate, or dependency; verify all imports/symbols resolve.
2. **Consolidate via Ideal Final Result (IFR) Trimming (`Via Negativa C.1`):** Maximize Ideality $I = \sum F / (\sum C + \sum H) \to \infty$ so existing modules perform the function while new wrappers/scripts disappear. Unify parallel sync/async pipelines, parsers, guardrails, and CLI gates into canonical pure domain primitives (`AST DRY < 0.80`); execute multi-file refactors codemod-first (`LibCST`, `ast-grep`, `Semgrep --autofix`, `OpenRewrite`, `gofmt -r`).
3. **Prune Obsolete Functionality:** Delete `< requires-python` shims, zero-caller internal helpers, commented-out code (`ERA001`), and speculative `ABC`s (`<= 1` concrete subclass); deprecate public semver-locked symbols explicitly (`@deprecated` / `DeprecationWarning`) with a scheduled major-version removal target.
4. **Simplify into Deep Modules & Constraint Separation:** Prefer Ousterhout Deep Modules (`CC <= 10`, `CRAP < 10`, guard clauses, zero `IndexError` control-flow or runtime mock-sniffing), resolve conflicting constraints via Constraint Separation (time, space, condition, scale) instead of gray compromises, and enforce symmetric sibling invariants (sync/async lifecycle, `_closed`/streaming, locking, Parse-Don't-Validate boundary types, CLI `--check`/`--json`/exit codes).

## 3. Five-Check Adversarial Review & Bugfix Lock (T3.3, T3.6, T3.7, `COD-R007`)
1. **Tests First + Undo-the-Fix Proof:** Inspect tests before implementation; prove every new/modified test passes with the change and **fails** when production edits are reverted (`verify_undo_fix_witness()`).
2. **Four Unhappy-Path Axes:** Verify explicit coverage for (a) `None`/empty inputs, (b) timeout/missing I/O, (c) swallowed vs raised errors, and (d) **caller-input / global state mutation**.
3. **Zero-Trust SAST First:** Run SAST/secret/taint scanners before reading diffs so security findings anchor review attention.
4. **Unasked-Scope Audit:** Flag out-of-scope file edits, added `@pytest.mark.skip`/`xfail`, net assertion reductions, and unapproved lockfile/CI/dependency changes (`audit_unasked_scope()`).
5. **Isolated Critic & Test Write-Lock:** Enforce `Generator != Critic` (never self-approve in the generating session/model) and lock bugfix test paths via `check_bugfix_test_write_lock()` unless `TQR_ALLOW_TEST_EDIT=1`.

## 4. `statefuzz` Interleaving Loop & 5 Model-Checking Guards (`COD-R008`)
When `>= 2` actors share mutable state across a check-then-act gap (`await`, lock release, lazy cache) under a high-cost invariant, execute **`Find -> Replay -> Fix -> Deliberate Break`** with safety and progress invariants (`fsm-engine validate` / TLA+), enforcing 5 weak-spot guards:
1. **Model-vs-Code Drift:** Bind TLA+/FSM transitions directly to deterministic runtime replay traces.
2. **Missing Liveness/Progress:** Assert both safety invariants and eventual progress/termination (no livelock/starvation).
3. **Unbounded Abstraction Gaps:** Bound actor counts, queue depths, and retry budgets to realistic production limits.
4. **Environment/I/O Mismatch:** Model crashes, timeouts, stale caches, and partial writes explicitly.
5. **Invariant/Gate Tampering:** Keep invariant specs and CI gates human/CODEOWNERS-locked so generators cannot weaken them.

## 5. Sustainable Maintenance KPIs
Track net codebase health over PR velocity:
- **Time-to-Modify:** Median cycle time for safe multi-module changes.
- **Regression Rate:** Post-merge defect reopen rate per `1k` LOC changed.
- **Maintenance Ratio:** Share of engineering effort spent fixing/reworking vs shipping new capability.
- **Duplication & Dependency Delta:** Net trend of `AST DRY` clusters and third-party dependencies (`<= 0` unjustified growth).
- **Cold-Start Ownership:** Time for a fresh reviewer/session to understand and safely modify a module.

## 6. Runtime Reference
- Python API: `tqr.review.{estimate_pre_impl_loc, check_diff_slice_gate, check_ast_semantic_invariants, verify_undo_fix_witness, audit_unasked_scope, check_bugfix_test_write_lock}`.
- Runbook: `ast_codemod_and_semantic_review.md`.
