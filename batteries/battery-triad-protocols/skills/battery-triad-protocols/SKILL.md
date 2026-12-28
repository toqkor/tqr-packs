---
type: Skill
name: battery-triad-protocols
title: Triad Protocols Host Skill
description: Verify QUIPU SHA-256 receipt chains, ContextCodec specification headers, and QLOOM Kahn DAG waves with Bernstein write-set disjointness.
tags: [tqr, battery, quipu, ContextCodec, qloom]
status: draft
generated: { by: "agent:w4-batteries-a", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
pack_protocol: harness-pack/v1.1
---

# Battery Triad Protocols Host Skill

Apply deterministic Triad verification to execution waves, symbolic specs, and artifact receipts.

## Steps

1. Submit planned wave tasks to `battery_triad_check` via `qloom_tasks` to verify DAG acyclicity and zero Bernstein path overlaps.
2. Validate every symbolic specification through `codec_envelope` to confirm `@ContextCodec version=...` headers and valid `P:Q:B(D,M)->E` atoms.
3. Seal milestone outputs with `create_quipu_receipt()` and verify full chains via `quipu_records`.

## Guardrails

- Never run concurrent wave workers that share a directory prefix in `write_set`.
- Never skip `prev_hash` linking across sequential QUIPU audit records.
- Reject ContextCodec documents carrying Unicode BiDi characters or unbalanced delimiters.
