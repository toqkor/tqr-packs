---
type: Skill
name: ub-mode
title: "Ub Mode"
description: "Enforce Uncle Bob's reduced principles v2.0 (Attack Premise, First Make it Work, Then Make it Right, Follow Practice) backed by TQR AST CRAP, DRY, mutation smoke, and Test-Lock gates."
status: draft
tags: [tqr, skill, battery-coding-tdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# ub-mode v2.0 — Uncle Bob's Reduced Principles + AST Gates

Every non-trivial change runs **Phase 0 -> 1 -> 2 -> 3** and executes the TQR `ub-mode` quality battery (`ub_quality_gates`):

```bash
tqr battery run ub-mode --arg source_or_path=<file.py>
```

## Quick Actionable Checklist (First-100-Lines Core)
1. **Phase 0 — Attack the Premise & Subtract Before You Add:** Prove why the requirement exists, collapse redundant handoffs/layers, and simplify existing code before writing new abstractions (Handoff Collapse + Via Negativa).
2. **Phase 1 — First Make it Work:** Implement minimal code satisfying specs; never write speculative wrappers (YAGNI). Close the feedback loop immediately with tests.
3. **Phase 2 — Then Make it Right (AST Gates):** Enforce `CRAP < 10`, structural AST clone similarity `< 0.80` (DRY), clean SOLID boundaries, and `mutation_blind_spots == []` via `tqr.batteries.ub_quality_gates()`.
4. **Phase 3 — Follow Practice & Test-Lock:** Reproduce bugs with a failing test first; enable `TQR_TEST_LOCK_FILE` / `PreToolUse` test-lock guard so tests cannot be edited to force green builds. No silent `except: pass` or unverified completion claims.

---

## Detailed Rules

### Phase 0: Attack the Premise & Subtract Before You Add
- Question every assumption, extra wrapper, or multi-agent relay that can be collapsed into one typed module.
- Delete dead branches and duplicated helpers before adding features.

### Phase 1: First Make it Work
1. Focus purely on functional completeness against `intent.md` and `spec.md`.
2. Verify happy path and failure boundaries immediately.

### Phase 2: Then Make it Right (`ub_quality_gates`)
Once tests are green:
1. Run `tqr.batteries.ub_quality_gates(source_or_path)`:
   - **CRAP Score (`crapper`):** Every function must stay `< 10.0` (reduce cyclomatic complexity or raise coverage).
   - **AST DRY Clones (`dryer`):** Refactor any pair of `>= 4`-statement functions whose normalized AST similarity `>= 0.80`.
   - **Mutation Smoke (`mutator_smoke`):** Eliminate assertion-free `test_*` functions and trivial `pass`/`return None` non-test stubs.
2. Refactor in small test-locked steps; apply the Boy Scout Rule.

### Phase 3: Follow Practice
1. Lock characterization/regression tests via `PreToolUse` (`Gate0Guard._check_test_lock`) before editing production modules.
2. Never mask defects with broad catches or magic constants.

---

## 🛡️ TQR Package Integration
This skill operates strictly under the TQR framework and must always use the `tqr` Python package (`import tqr`, `from tqr import TQRClient`, or `tqr.batteries`) and the unified CLI (`tqr battery run ub-mode`) for all subroutines, verification checks, and state transitions. Never bypass the `tqr` runtime or Gate 0 security invariants.
