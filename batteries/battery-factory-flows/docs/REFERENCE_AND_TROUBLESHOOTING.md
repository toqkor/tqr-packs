# Reference and Troubleshooting: `battery-factory-flows`

This guide specifies the Open Factory Spec (`ofs/v1`) validation contract, conveyor wave topology, and failure fixes for `battery-factory-flows`.

## Configuration Reference

| Key | File | Constraint | Purpose |
| :--- | :--- | :--- | :--- |
| `apiVersion` | `factory.yaml` | `"ofs/v1"` | Selects Open Factory Spec version |
| `kind` | `factory.yaml` | `"SoftwareFactory"` | Identifies valid factory descriptor |
| `metadata.mode` | `factory.yaml` | `"single" \| "fleet"` | Declares single-repo or fleet line scope |
| `workflows_dir` | `pack.toml` | `"workflows"` | Locates `harness_pack_conveyor.yaml` |

## Normative Specification

1. **Quarantine Mutual Exclusion:** `metadata.private_quarantined: true` forbids `metadata.allow_public_release: true`.
2. **Bernstein Write-Set Disjointness:** Two distinct workers MUST NOT declare identical or nested paths inside `write_set`, because parallel edits corrupt shared files.
3. **Monotonic Stage Order:** Every entry inside `stages` MUST declare a strictly increasing integer `order` and `isolated_context: true`.
4. **Deterministic-First Scorer Gate:** Every `llm-judge` scorer MUST carry an `order` greater than all `deterministic` scorers and MUST set `requires_deterministic_pass: true`.
5. **Domain-Agnostic Conveyor:** `register_factory_lines()` and `register_workflows()` emit generic `harness-pack/v1.1` descriptors (`battery_factory_conveyor`) without hardcoding private repos.

## Troubleshooting Playbook

### Symptom: `validate_ofs_manifest()` reports Bernstein write-set conflicts

* **Cause:** Two workers claim the same folder or one worker claims a parent path (`src/`) while another claims a nested file (`src/plugin.py`).
* **Fix:** Assign strictly disjoint directories to `spec-author` (`docs/`), `builder` (`src/`), and `verifier` (`tests/`), then re-run `battery_factory_ofs_check`.

### Symptom: Scorer check rejects an `llm-judge` entry

* **Cause:** The `llm-judge` scorer runs before a deterministic scorer or omits `requires_deterministic_pass: true`.
* **Fix:** Place `llm-judge` at the highest `order` index and set `requires_deterministic_pass: true`.

### Symptom: Private factory manifest fails quarantine validation

* **Cause:** `metadata.private_quarantined` and `metadata.allow_public_release` both evaluate to `true`.
* **Fix:** Set `allow_public_release: false` for every quarantined repository or fleet manifest.
