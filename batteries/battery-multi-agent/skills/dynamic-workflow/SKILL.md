---
type: Skill
name: dynamic-workflow
title: "Dynamic Workflow"
description: "Build a ~500-token Scout fact sheet, AST-check a restricted Python workflow plan, rehearse dry runs at real budget, and execute parallel workers."
status: draft
tags: [tqr, skill, battery-multi-agent]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Dynamic Workflow Orchestrator

Replaces ad-hoc sequential helper calls with a Lead-authored, AST-checked Python orchestration program executed under a single `SessionBudget` and `AnswerLedger`.

## Workflow
1. Build a ~500-token summary via `build_scout_fact_sheet()` (`<= 2000` chars).
2. Validate the Lead's Python plan with `check_plan_program()` (zero `exec`/`eval`, pure-AST `RestrictedPlanEvaluator`).
3. Rehearse with `rehearse_dry_run()` (`blind_standin_model`) against the real budget and pass `approve_plan()` (`<= 40.0` credits and `<= 1/3` remaining).
4. Execute phases with `WorkflowRun` and `AnswerLedger` replay caching.

## TQR Package Integration
Execute under `tqr` (`from tqr import TQRClient`) and `tqr battery run dynamic-workflow`.
