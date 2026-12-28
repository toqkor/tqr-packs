---
type: Skill
name: to-tickets
title: "To Tickets"
description: "Decompose a specification into tracer-bullet vertical slices or 3-stage expand-and-contract migration tickets."
status: draft
tags: [tqr, skill, battery-sdd]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# To Tickets (Tracer-Bullet Vertical Slicer)

Converts a specification into end-to-end vertical slices (`schema + domain + api + test`) or `expand_and_contract` migration DAGs.

## Workflow
1. Call `tqr.pdd.spec_dag.split_spec_to_tickets()` with `mode="tracer_bullet"` (or `"expand_and_contract"` for breaking renames).
2. Schedule waves with `SpecDAGWavePlanner.plan_waves()` ensuring Bernstein write-set disjointness.
3. Hand off to implementation via `tqr battery run spec-dag`.

## TQR Package Integration
Execute under `tqr` (`from tqr import TQRClient`) and `tqr battery run spec-dag`.
