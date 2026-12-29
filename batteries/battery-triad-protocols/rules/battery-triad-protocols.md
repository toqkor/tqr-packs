---
type: Rule
title: Triad Protocol Integrity Rule
description: Enforce QUIPU SHA-256 hash chaining, ContextCodec header validation, and QLOOM Kahn DAG Bernstein disjointness.
trigger: model_decision
globs: "**/*.codec, **/*.quipu, **/*.qloom, **/workflows/*.yaml"
status: draft
tags: [rule, battery, quipu, ContextCodec, qloom, bernstein]
generated: { by: "agent:w10-batteries-12-unify", at: "2026-12-25T10:50:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Triad Protocol Integrity (`battery-triad-protocols`)

1. **Chain Every Receipt:** Start each QUIPU ledger at `64` hex zeros and link every subsequent record to the exact `record_hash` of its predecessor.
2. **Verify Digests in Constant Time:** Use `hmac.compare_digest` rather than plain string equality when validating QUIPU hashes.
3. **Require Explicit ContextCodec Headers:** Begin every symbolic specification with `@ContextCodec version=<x.y>` and write valid `P:Q:B(D,M)->E` quadruplets.
4. **Prove Wave Acyclicity Before Parallel Dispatch:** Run Kahn topological sorting on every multi-step task graph to reject cycles and unknown dependencies.
5. **Enforce Bernstein Disjointness:** Confirm zero `write_write`, `write_read`, or `read_write` path prefix overlaps among tasks sharing an execution wave.
6. **Re-Seal and Cross-Sync After Triad Edits:** Whenever a `.qloom` or `.quipu` artifact is modified, recompute and update its trailing `=~ knot=... sha256=...` seal, re-verify to `0` findings before sign-off, and grep-sync any referenced knot IDs across linked Markdown documents.
