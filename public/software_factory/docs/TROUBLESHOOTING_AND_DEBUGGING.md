# Troubleshooting and Debugging (`tqr-domain-software-factory`)

Use this symptom-first playbook to diagnose pack discovery errors, `AndonQuarantine` halts, egress denials, Orbit drift, and Bernstein write-set conflicts.

## 1. One or More of the Five CLI Commands Missing

- **Root Cause:** `paths.packs_search_paths` inside `~/.config/tqr/config.toml` omits `~/src/tqr/tqr-packs/public`, or `pack.toml` fails schema validation.
- **Diagnostic Command:**
  ```bash
  tqr doctor --json
  tqr pack list --json
  ```
- **Fix:** Verify `pack_protocol = "harness-pack/v1"` and `entry_module = "tqr_domain_software_factory.plugin:SoftwareFactoryPackPlugin"` inside [../pack.toml](../pack.toml), then verify zero `load_errors`.

## 2. `evaluate_egress_gate()` Returns `DENY_EGRESS`

- **Root Cause:** One of the four required surfaces (`allowlist`, `secrets`, `clean_room`, `docs_receipt`) failed, or `private_quarantined` equals `true` / `allow_public_release` equals `false`.
- **Diagnostic Command:**
  ```bash
  tqr factory check --target <pack> --json
  ```
- **Fix:** Read `failed_surfaces` and `andon_quarantine.reason` in the JSON output. Regenerate `PUBLISH_ALLOWLIST.toml` for allowlist drift, scrub flagged tokens for clean-room failures, or keep private packs restricted to local `packs.lock`.

## 3. `evaluate_conveyor()` Halts With `AndonQuarantine`

- **Root Cause:** A stage inside `OFS_CONVEYOR_STAGES` reported `false`, causing fail-closed stop-the-line quarantine before subsequent stages run.
- **Fix:** Inspect `halted_at_stage` and `evidence_bundle.sha256`, remediate the failing stage independently, and re-run `tqr factory status --json`.

## 4. `coordinate_elastic_pod()` Flags `bernstein_disjoint: false` or Cycle Error

- **Root Cause:** Two tasks in the same topological wave share a path in `write_set` or cross read/write sets, or `depends_on` forms a cycle.
- **Diagnostic Command:**
  ```bash
  pytest -q tests/test_pack.py
  ```
- **Fix:** Inspect the `conflicts` list (`write_write`, `read_write`, `write_read`), assign disjoint directory ownership per worker, or add an explicit dependency edge to serialize the dependent step into a later wave.

## 5. FastAPI Routes Do Not Mount in Minimal Environments

- **Root Cause:** `fastapi` does not exist in a bare stdlib virtual environment, so `register_fastapi_routers()` returns `[]` cleanly without breaking discovery.
- **Fix:** Install `tqr-core[server]` and restart `tqr serve --port 8010` on `<bind_host>:8010`.

Consult [Technical Specification](SPECIFICATION.md) for all normative contracts.
