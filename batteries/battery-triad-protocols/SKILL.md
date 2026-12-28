---
type: Skill
name: battery-triad-protocols
title: Battery Triad Protocols Operational Skill
description: Create and verify QUIPU SHA-256 hash chains, validate ContextCodec specification headers and atoms, and verify QLOOM Kahn DAG waves plus Bernstein write-set disjointness via battery_triad_check.
tags: [tqr, battery, quipu, ContextCodec, qloom, bernstein]
status: draft
generated: { by: "agent:w4-batteries-a", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
pack_protocol: harness-pack/v1.1
license: MIT
---

# `battery-triad-protocols` Operational Guide (`v2.0.0`)

Use `battery-triad-protocols` to verify provenance ledgers, symbolic specification headers, and parallel execution waves before dispatching or sealing automated work.

## Core Capabilities

1. **QUIPU SHA-256 Receipts (`create_quipu_receipt`, `verify_quipu_chain`):** Canonicalizes JSON records, links each entry to `prev_hash` (`0` * `64` at genesis), and checks every digest in constant time through `hmac.compare_digest`.
2. **ContextCodec Header Validator (`validate_context_codec_envelope`):** Checks the leading `@ContextCodec` directive (`version=<major.minor>`), rejects Unicode BiDi control characters, verifies balanced delimiters, and validates `P:Q:B(D,M)->E` quadruplets.
3. **QLOOM DAG and Bernstein Verifier (`verify_qloom_weave`):** Runs deterministic Kahn topological sorting, partitions tasks into parallel waves, detects cycles or unknown dependencies, and flags overlapping write-write, write-read, or read-write paths inside any wave.

## Ordered Workflow

1. Plan concurrent tasks with explicit `depends_on`, `read_set`, and `write_set` scopes, then validate them via `battery_triad_check`.
2. Validate every `.ContextCodec` header before handing symbolic specs to downstream parsers.
3. Chain each stage artifact into QUIPU records and verify the full sequence before closing a milestone.

## Operational Invariants

- Start every fresh QUIPU chain with `GENESIS_PREV_HASH` (`64` hex zeros).
- Keep parallel tasks in the same QLOOM wave strictly path-disjoint on writes.
- Reject any ContextCodec payload containing unbalanced brackets or Unicode BiDi controls.

Read [docs/REFERENCE_AND_TROUBLESHOOTING.md](docs/REFERENCE_AND_TROUBLESHOOTING.md) for wire schemas and error remediation.
