---
type: Skill
name: implement-spec
title: "Implement Spec"
description: "Build an entire specification DAG in parallel waves using Bernstein-disjoint Git worktrees, TDD per ticket, and two-axis code review."
status: draft
tags: [tqr, skill, battery-sdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Implement Spec (Parallel DAG Wave Builder)

Executes a multi-ticket specification in topological waves using isolated Git worktrees.

## Workflow
1. Parse tickets and blockers via `tqr.pdd.spec_dag.SpecDAGWavePlanner.plan_waves()`.
2. Confirm every wave satisfies Bernstein read/write disjointness (`ConcurrencyGate`).
3. For each ready ticket in the current wave, build test-first in its `worktree/<ticket_id>` branch:
   Call the Skill tool with "tdd".
4. Merge completed wave branches onto the integration branch, check `detect_semantic_worktree_conflicts`, and pick up newly unblocked tickets.
5. Once all waves converge, run final review:
   Call the Skill tool with "code-review".

## TQR Package Integration
Execute under the `tqr` Python package (`from tqr import TQRClient`) and `tqr battery run spec-dag`.
