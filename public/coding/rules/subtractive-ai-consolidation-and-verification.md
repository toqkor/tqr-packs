---
type: Rule
title: "Subtractive AI Consolidation, Simplification & Adversarial Verification Rule"
trigger: always_on
description: Mandatory subtractive engineering, Ideal Final Result (IFR) trimming, Option-0/MCDA decision hygiene, <=700 LOC slicing, 5-check review, and statefuzz proofs for domain:coding.
tags: [tqr, rule, coding, refactoring, code-review, bssn, statefuzz]
status: stable
generated: { by: "agent:principal-python-reviewer", at: "2026-12-16T20:40:00Z" }
verified: []
stale_after: "2027-06-16"
x-tqr-ccm-layer: rules
x-tqr-memory-class: semantic
x-tqr-version: "2027.01.01"
---

# Subtractive AI Consolidation, Simplification & Adversarial Verification

Every net new line, abstraction, or dependency increases defect surface and review debt. Apply `COD-R001`..`COD-R008` across all `domain:coding` implementations, refactors, and reviews.

## Rules

- **`COD-R001` Code-as-Liability, Option-0 & Reuse-Before-Create:** Treat every net new line, class, and dependency as a liability. Run a **Mandatory Option-0 Baseline** (Ockham MDL/Wu-Wei: *"delete / do not add / fold into existing file in `<= 40` LOC"*) and `rg`/`SQLiteCodeGraph` reuse scan proving existing modules cannot satisfy the need before adding any module, CLI gate, or dep.
- **`COD-R002` Consolidate via Ideal Final Result (IFR) Trimming (`Via Negativa C.1`):** Drive Ideality $I = \sum F / (\sum C + \sum H) \to \infty$ so existing modules perform the function while new wrappers/scripts disappear. Unify parallel logic (sync/async, parsers, guardrails, CLI gates) into pure domain primitives (`AST DRY < 0.80`) codemod-first (`LibCST`, `ast-grep`, `Semgrep`).
- **`COD-R003` Prune Obsolete Functionality:** Delete `< requires-python` shims, zero-caller internal helpers, commented code (`ERA001`), and speculative `ABC`s (`<= 1` concrete subclass). Deprecate public semver symbols explicitly (`@deprecated` / `DeprecationWarning`) with a scheduled major-version removal target.
- **`COD-R004` Simplify into Deep Modules (`BSSN` & Constraint Separation):** Prefer Ousterhout Deep Modules (narrow contract hiding rich logic) over pass-through facades, wrapper chains, `IndexError` control-flow, and mock-sniffing. Resolve conflicts via Constraint Separation (time, space, condition, scale); enforce guard clauses, `CC <= 10`, and `CRAP < 10`.
- **`COD-R005` Eliminate Cross-Module Inconsistencies:** Enforce symmetric invariants across sibling modules (sync/async lifecycle, `_closed`/streaming semantics, locking discipline, Parse-Don't-Validate boundary types, error taxonomy, and CLI `--check`/`--json`/exit-code contracts) with zero hidden connascence of algorithm or meaning.
- **`COD-R006` Bounded Slice, Door-Type Triage & MCDA Ranking:** Cap each PR/slice at `<= 700` changed non-test, non-markdown LOC; split any spec task exceeding `1` component, `5` bullets, or `40` words of logic; ship post-release bugfix spec + code in the same PR. Triage via Cynefin × `ONE_WAY_DOOR`/`TWO_WAY_DOOR` (`tqr-decide triage`), run Pre-Mortem (`A15`), and rank refactoring slices via Dung/ASPIC+ `rostra` + BWM/MCDA (`tqr-decide argue|mcda|regret`).
- **`COD-R007` 5-Check Adversarial Review & Undo-the-Fix Witness:** Read tests first and prove every new test fails when production edits are reverted (`verify_undo_fix_witness()`). Test 4 unhappy-path axes (`None`/empty, timeout/missing I/O, swallowed vs raised error, caller-input/global mutation). Run zero-trust SAST before diffs, audit unasked scope/skips/deps (`audit_unasked_scope()`), and enforce `Generator != Critic`.
- **`COD-R008` State-Interleaving Proof (`statefuzz` / Model Checking):** Whenever `>= 2` actors share mutable state across a check-then-act gap (`await`, lock release, lazy cache) under a high-cost invariant, execute `Find -> Replay -> Fix -> Deliberate Break` with both safety and progress invariants (`fsm-engine validate` / TLA+), keeping invariant definitions and CI gates human/CODEOWNERS-locked.
