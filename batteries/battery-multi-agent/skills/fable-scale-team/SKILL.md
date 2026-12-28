---
type: Skill
name: fable-scale-team
title: "Fable Scale Team"
description: "Coordinate multi-agent teams with 5-table SQLite WAL state, 10-level task trees, work-stealing, own-branch merge gates, and dual fail-closed monitors."
status: draft
tags: [tqr, skill, battery-multi-agent]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Fable 5.2 Scale-Safe Multi-Agent Coordination

Governs large parallel teams with gateway-stamped SQL coordination and orthogonal safety boundaries.

## Workflow
1. Issue `GatewaySessionToken` identities and coordinate via `SharedCoordDB` (`announce`, `assign`, `notes`, `subtasks`, `landed`).
2. Split hard tasks up to depth 10 (`create_subtask`) and steal `"do_not_wait_for_me"` items atomically (`claim_next_stealable`).
3. Enforce `OwnBranchMergeGate` (`agent/<id>/* -> main`) and `evaluate_dual_monitors` (CoT+Comms + ActionOnly fail-closed).

## TQR Package Integration
Execute under `tqr` (`from tqr import TQRClient`) and `tqr battery run fable-team`.
