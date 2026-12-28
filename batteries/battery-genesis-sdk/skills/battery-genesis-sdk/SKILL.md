---
type: Skill
title: battery-genesis-sdk-host-skill
description: Host skill guiding AI agents to preview compliant harness-pack/v1 scaffolds and run manifest conformance pre-checks.
tags: [tqr, battery, genesis, host-skill]
status: draft
generated: { by: "agent:harness-builder", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
name: battery-genesis-sdk
license: MIT
---

# Host Skill: `battery-genesis-sdk`

Run manifest conformance pre-checks before creating any new `harness-pack/v1` repository, because fixing naming or quarantine errors after genome compilation wastes cycles.

## Mandatory Steps

1. Invoke `battery_genesis_scaffold_preview` with the target pack `name`, `tier`, and `brand_slug`.
2. Confirm `conformance.valid` returns `true` and `mutated_disk` returns `false`.
3. Verify module names use `<brand>_battery_*` or `<brand>_domain_*` and keep `dependencies = []` for starter batteries.
4. Keep every host skill and rule file at or below `8000` characters.

## Pass Gate

Proceed to file creation only when `conformance.errors` returns empty and `pytest -q tests/test_battery.py` exits `0`.
