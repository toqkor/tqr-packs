# Reference and Troubleshooting: `battery-genesis-sdk`

This guide defines the scaffolding naming rules, conformance invariants, and troubleshooting fixes for `battery-genesis-sdk`.

## Configuration Reference

| Key | File | Constraint | Effect |
| :--- | :--- | :--- | :--- |
| `pack_protocol` | `pack.toml` | `"harness-pack/v1.1"` | Enables zero-domain core discovery |
| `tier` | `pack.toml` | `"battery" \| "public" \| "private"` | Selects package prefix and release policy |
| `max_hook_chars` | `pack.toml` | `1..8000` | Enforces Gate-0 hook budget ceiling |
| `brand_slug` | Tool input | `^[a-z][a-z0-9-]{1,23}$` | Sets white-label distribution and module prefix |

## Normative Specification

1. **Distribution and Module Naming:** Battery packs use `<brand>-battery-<topic>` and `<brand>_battery_<topic_u>`; domain packs use `<brand>-domain-<topic>` and `<brand>_domain_<topic_u>`.
2. **CLEAN-002 Module Guard:** Conformance checks reject any `entry_module` starting with prohibited core static pack prefixes (`harness_pack_*` or `tqr_pack_*`).
3. **Private Quarantine Lock:** Any pack declaring `tier = "private"` or `private_quarantined = true` MUST set `allow_public_release = false`.
4. **Zero Disk Mutation:** `scaffold_pack_preview()` returns strings in memory (`mutated_disk = false`) so operators review manifests before creating directories.
5. **Federated Genome Handoff:** After writing a pack repository, run `compile_genome.py --compile-pack <pack_dir> --json` to emit `<pack_dir>/genesis/{pack_genome.json,PACK_RECONSTRUCTION_SPEC.md}`.

## Troubleshooting Playbook

### Symptom: `check_manifest_conformance()` rejects a private pack manifest

* **Cause:** `pack.toml` set `tier = "private"` alongside `allow_public_release = true`, violating quarantine policy.
* **Fix:** Set `private_quarantined = true` and `allow_public_release = false` in both `pack.toml` and `factory.yaml`.

### Symptom: `check_manifest_conformance()` reports a `CLEAN-002` violation

* **Cause:** `entry_module` begins with a reserved prefix that triggers `publish-audit` clean-room errors.
* **Fix:** Rename the module package to `<brand>_battery_<topic>` or `<brand>_domain_<topic>` and update `[project.entry-points."harness.packs.v1"]`.

### Symptom: `scaffold_pack_preview()` raises `ValueError` for `brand_slug`

* **Cause:** The supplied slug contains uppercase letters, underscores, or exceeds 24 characters.
* **Fix:** Supply a lowercase slug matching `^[a-z][a-z0-9-]{1,23}$` such as `tqr` or `acme-core`.
