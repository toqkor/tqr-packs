---
type: Skill
name: retro
title: "Retro"
description: "Session-end retrospective that sorts mistakes into deterministic checks (lint/hook/CI) vs concise judgment rules ('Make the computer say no')."
status: draft
tags: [tqr, skill, battery-quality-science]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Retro (Make the Computer Say No)

Reviews session friction and promotes mechanical mistakes into deterministic checks instead of prose rules.

## Workflow
1. Collect mistakes, retries, and wasted tool calls from the session.
2. Classify each item with `tqr.pdd.spec_dag.RetroSessionAnalyzer.analyze()`:
   - **Mechanical** (banned import, wrong path, missing schema field) -> promote to `ruff`, pre-commit hook, or CI check.
   - **Judgment** (naming, design trade-off) -> keep as a concise rule only if non-obvious.
3. Flag repos with zero automated guardrails as a `MISSING_REPO_GUARDRAILS` finding.
4. Prune stale `CONTEXT.md` references in favor of `GLOSSARY.md` / `GLOSSARY-MAP.md`.

## TQR Package Integration
Execute under the `tqr` Python package (`from tqr import TQRClient`) and `tqr battery run spec-dag`.
