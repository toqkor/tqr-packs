---
type: Skill
title: battery-genesis-sdk
description: Generate zero-mutation harness-pack/v1 pack scaffold previews and validate pack.toml conformance against clean-room invariants.
tags: [tqr, battery, genesis, sdk, conformance]
status: draft
generated: { by: "agent:harness-builder", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
name: battery-genesis-sdk
license: MIT
---

# `battery-genesis-sdk` Operational Skill

Use `battery-genesis-sdk` to preview compliant `pack.toml`, `pyproject.toml`, and `factory.yaml` files and catch manifest conformance errors before compiling federated pack genomes.

## When to Use

* Scaffolding a new `battery`, `public`, or `private` `harness-pack/v1` repository without mutating disk state.
* Pre-checking candidate `pack.toml` dictionaries for `CLEAN-002` module prefixes, private quarantine locks, and `<= 8000`-character limits.
* Verifying white-label brand slugs (`^[a-z][a-z0-9-]{1,23}$`) before generating pack metadata.

## When Not to Use

* Replacing `compile_genome.py --compile-pack`, because federated genome emission requires full AST inspection over saved source files.

## Ordered Procedure

1. Call `battery_genesis_scaffold_preview` with `name`, `tier`, `version`, and `brand_slug`.
2. Verify `conformance.valid` equals `true` and confirm `allow_public_release` matches the chosen tier.
3. For existing repositories, pass the parsed `pack.toml` mapping via the `manifest` argument to `check_manifest_conformance()`.
4. After writing repository files, run `compile_genome.py --compile-pack` and update `PUBLISH_ALLOWLIST.toml`.

## Conformance Checks

| Check | Rule | Failure Remediation |
| :--- | :--- | :--- |
| **Pack Name** | `^[a-z][a-z0-9_-]{1,63}$` | Rename to lowercase slug |
| **Private Lock** | `tier == "private"` forces `allow_public_release = false` | Set `private_quarantined = true` and disable public release |
| **CLEAN-002** | Reject forbidden static pack module prefixes | Use `tqr_battery_*` or `tqr_domain_*` module names |
| **Hook Ceiling** | `1 <= max_hook_chars <= 8000` | Lower `max_hook_chars` to `8000` or less |

## Verification Command

```bash
python3 examples/01_minimal_fixture.py
pytest -q tests/test_battery.py
```
