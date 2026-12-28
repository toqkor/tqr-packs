---
type: Reference
title: "SDD Epic Reference Skeleton"
description: "Minimal copyable Markdown skeleton for intent, EARS spec, MADR plan, disjoint tasks, verification receipts, and status-tagged handoff."
tags: [tqr, artifacts, template, sdd, skeleton]
status: draft
generated: { by: "agent:w11-pub-corpora-a", at: "2026-12-25T12:40:00Z" }
verified: []
stale_after: "2027-06-25"
x-tqr-ccm-layer: template
---

# SDD Epic Reference Skeleton

## `intent.md`
- **Goal:** State concrete measurable outcome.
- **Non-Goals:** Explicitly exclude adjacent scope.
- **Anti-Goals:** List failure modes that must never happen.

## `spec.md`
- `REQ-01` (Ubiquitous): The system shall validate inputs fail-closed.
- `REQ-02` (Unwanted): IF a required stage is missing, THEN the validator shall return `valid=False`.

## `plan.md`
- **Option A:** Minimal BSSN implementation (pros, cons, blast radius).
- **Option B:** Alternative design (pros, cons, blast radius).
- **Decision & Rollback:** Chosen option and clean revert path.

## `tasks.md`
- `T-01`: Owner, dependencies, disjoint `write_set`, and runnable `Done When` command.

## `verification.md` & `handoff.md`
- Attach observed command outputs, exit codes, and `merkle_root`.
- Tag every item `RESOLVED`, `PARTIAL`, `ATTEMPTED-FAILED`, `PROPOSED-NOT-TRIED`, or `BLOCKED-EXTERNAL`.
