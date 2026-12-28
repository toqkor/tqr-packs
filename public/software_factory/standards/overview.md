---
type: Standard
title: "Software Factory Standards Overview"
description: "Normative overview of the Open Factory Spec (ofs/v1) conveyor, Bernstein elastic pods, durable logbooks, and 4-surface egress governance."
tags: [tqr, software-factory, standard, ofs-v1, overview]
status: draft
generated: { by: "agent:w11-pub-corpora-a", at: "2026-12-25T12:50:00Z" }
verified: []
stale_after: "2027-06-25"
x-tqr-ccm-layer: standards
---

# Software Factory Standards Overview

## Core Normative Contracts

1. **Open Factory Spec (`ofs/v1`):** Every managed repository declares `apiVersion: ofs/v1`, `kind: SoftwareFactory`, explicit worker `write_set` arrays, ordered `stages`, and deterministic `scorers`.
2. **Fail-Closed Egress & Andon Holds:** `evaluate_egress_gate()` and `evaluate_conveyor()` default to denial whenever required manifests, receipts, or stage checks are missing.
3. **Durable Operational State:** `DurableLogbook`, `AndonQuarantineStore`, and `OrbitLedger` persist conveyor runs, active holds, and artifact digests in SQLite WAL or atomic JSONL files.
4. **SDD Traceability:** Every factory work order links to validated `artifacts` bundles (`spec.md`, `plan.md`, `tasks.md`) prior to implementation.
