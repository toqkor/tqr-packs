---
type: Skill
title: Bidirectional Agent-Script Control Phrasebook Skill
name: directives-phrasebook
description: Translate verbose natural-language commands and tool outputs into compact typed @@TOKEN directive idioms across 10 operational scenarios.
status: draft
license: MIT
tags: [directives, phrasebook, compression, aci, tokens]
generated: { by: "agent:directives-builder", at: "2026-12-28T12:55:00Z" }
verified: []
stale_after: "2027-06-28"
---

# Bidirectional Agent-Script Control Phrasebook Skill

Use this skill to replace repetitive multi-sentence prompts and verbose JSON logs with single-line typed directive idioms from the 80-entry phrasebook.

## Ten Covered Scenarios

1. `preflight_gate`: Gate-0 screening, allow/block verdicts, redaction, tripwires.
2. `test_and_lint`: Sandboxed tests, lint, strict typing, fuzzing, CAS spill pointers.
3. `filesystem_mutation`: Bounded reads, atomic writes, patches, `0600` chmod, symlink flips.
4. `drift_and_heal`: Doctor checks, lockfile drift, dry-run heal, automatic rollback.
5. `door_and_human_gate`: Reversibility classification, `WAIT_HUMAN` halts, sign-off, veto.
6. `subagent_orchestration`: Spawn, disjoint assignment, reactive await, stall handling.
7. `search_and_vault`: Bounded search, read-only mounts, cache hits, `@@SLICE` retrieval.
8. `sealing_and_receipts`: SHA-256 hashing, hash-chain verify, release receipts, DAG proofs.
9. `budget_and_backpressure`: 8000-char caps, rate limits, quota alerts, spill compression.
10. `fault_and_recovery`: Timeouts, bounded retries, collision/conflict triage, fatal rollback.

## Quick Execution

```bash
tqr directives phrasebook --scenario preflight_gate --json
tqr directives transduce --text "All 48 tests under tests/ passed in 190 ms." --json
```
