---
type: Skill
name: sdd-pattern-matrix
title: "Sdd Pattern Matrix"
description: "Select SDD pattern family by change type, validate Kiro SHALL CONTINUE TO Bugfix Specs, apply Issue #1246/#1387 guarded deltas, and detect spec decay."
status: draft
tags: [tqr, skill, battery-sdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# SDD Pattern Matrix & Spec Deltas

Routes work by change type instead of one-size-fits-all ceremony and prevents stale parallel deltas from overwriting scenarios.

## Workflow
1. Choose pattern via `select_sdd_pattern_family(change_type=...)` (`bugfix_template`, `spec_delta`, `full_application`, `lean_single_file`).
2. For bug fixes, enforce `BugfixSpecContract` (`WHEN...THEN`, `SHALL`, `SHALL CONTINUE TO`, `regression_test`).
3. Apply `SpecDeltaEngine` (blocks `#1246` scenario loss and `#1387` stale `base_sha256`) and check `detect_spec_decay_and_drift()`.

## TQR Package Integration
Execute under `tqr` (`from tqr import TQRClient`) and `tqr battery run sdd-patterns`.
