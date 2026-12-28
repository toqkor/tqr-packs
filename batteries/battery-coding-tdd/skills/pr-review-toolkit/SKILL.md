---
type: Skill
name: pr-review-toolkit
title: "Pr Review Toolkit"
description: "Multi-angle PR review toolkit combining silent-failure-hunter, comment-analyzer, type-design-analyzer, pr-test-analyzer, code-reviewer, and code-simplifier."
status: draft
tags: [tqr, skill, battery-coding-tdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# PR Review Toolkit

Specialized review lenses adapted from `anthropics/claude-plugins-official` for parallel `run_workflow` or `/swarm` reviews:

1. **Silent Failure Hunter (`tqr.security.review_lenses.hunt_silent_failures`):** Flags bare `except:` and swallowed `Exception: pass/continue`.
2. **Comment Analyzer (`tqr.security.review_lenses.analyze_comments`):** Detects missing public docstrings and unresolved `TODO`/`FIXME`/`HACK` markers.
3. **Type Design Analyzer:** Checks invariant encapsulation and boundary validation.
4. **PR Test Analyzer:** Verifies behavioral coverage and regression witnesses for changed hunks.
5. **Code Reviewer & Simplifier:** Pairs `code-skeptic` with `code-simplifier`.
