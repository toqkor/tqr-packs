---
type: Rule
title: "QUIPU Attested Computation and Binary Merkle Root Rule"
description: "Enforce deterministic canonical JSON hashing, binary SHA-256 Merkle roots, and tamper-evident hash-chained WAL receipts."
trigger: model_decision
globs: "**/quipu*.py, **/receipt*.json, **/wal.jsonl"
status: draft
tags: [rule, battery, triad, quipu, merkle]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: QUIPU Attested Computation and Binary Merkle Root Rule (`battery-triad-protocols`)

Enforce deterministic canonical JSON hashing, binary SHA-256 Merkle roots, and tamper-evident hash-chained WAL receipts.

1. **Hash Canonical Serializations Only:** Serialize attestation payloads with `sort_keys=True`, compact separators, and `ensure_ascii=True` before SHA-256 hashing.
2. **Use Canonical Binary Merkle Roots:** Compute Merkle roots via the active dual-kernel helper so Rust and Python paths yield bit-identical digests.
3. **Chain Every WAL Record Cryptographically:** Link `prev_hash` to the prior record's `entry_hash` starting from the 64-zero genesis hash.
4. **Verify Attestations in Constant Time:** Compare expected and actual hex digests via `hmac.compare_digest` rather than short-circuit equality.
