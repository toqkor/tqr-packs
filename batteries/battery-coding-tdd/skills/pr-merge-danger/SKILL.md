---
type: Skill
name: pr-merge-danger
title: "Pr Merge Danger"
description: "Format pull request descriptions with 3 mandatory parts: minimal visual, before/after evidence, and One-Way vs Two-Way Door merge danger."
status: draft
tags: [tqr, skill, battery-coding-tdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# PR Merge Danger

Every pull request description must include three parts validated by `tqr.pdd.spec_dag.classify_pr_merge_danger()`:

1. **Minimal Visual:** Pseudocode, call tree, file tree, or focused diff showing the change shape.
2. **Before/After Evidence:** Runnable command + output proving the fix or feature works.
3. **Merge Danger Call:** Classify as `ONE_WAY_DOOR` (schema drop, public API break, hard to undo) or `TWO_WAY_DOOR` (cheap `git revert`) plus blast radius.

## TQR Package Integration
Execute under the `tqr` Python package (`from tqr import TQRClient`) and `tqr battery run spec-dag`.
