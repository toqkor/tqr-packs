---
type: Skill
title: battery-factory-flows-host-skill
description: Host skill guiding AI agents to validate ofs/v1 factory manifests, enforce Bernstein write-set disjointness, and run battery_factory_conveyor flows.
tags: [tqr, battery, factory, host-skill]
status: draft
generated: { by: "agent:harness-builder", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
name: battery-factory-flows
license: MIT
---

# Host Skill: `battery-factory-flows`

Validate every `factory.yaml` file through `battery_factory_ofs_check` before dispatching parallel workers, because overlapping write sets cause merge races.

## Mandatory Steps

1. Validate `factory.yaml` with `validate_ofs_manifest()` and confirm `valid` returns `true`.
2. Inspect `bernstein_conflicts` and confirm every worker owns strictly disjoint paths.
3. Verify deterministic scorers run before any `llm-judge` scorer with `requires_deterministic_pass: true`.
4. Keep every host skill and rule file at or below `8000` characters.

## Pass Gate

Dispatch conveyor waves only when `validate_ofs_manifest(...)["valid"]` returns `true` and `pytest -q tests/test_battery.py` exits `0`.
