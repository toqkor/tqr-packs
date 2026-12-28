# Troubleshooting and Debugging (`tqr-domain-quality`)

Use this symptom-first playbook to resolve pack discovery issues, numeric validation errors, repealed standard blocks, and FastAPI router mismatches.

## 1. Pack Missing From `tqr pack list`

- **Root Cause:** `paths.packs_search_paths` inside `~/.config/tqr/config.toml` omits `~/src/tqr/tqr-packs/public`, or `pack.toml` violates `pack_manifest.schema.json`.
- **Diagnostic Command:**
  ```bash
  tqr doctor --json
  tqr pack list --json
  ```
- **Fix:** Confirm `pack_protocol = "harness-pack/v1"` and `entry_module = "tqr_domain_quality.plugin:QualityPackPlugin"` inside [../pack.toml](../pack.toml), then verify that `load_errors` stays empty in `tqr doctor --json`.

## 2. `tqr quality iso` Exits With Code `1`

- **Root Cause:** `StandardEditionGuard` detected a withdrawn standard such as `ISO 9001:2008`, `ISO 19011:2003`, or `OHSAS 18001`.
- **Diagnostic Command:**
  ```bash
  tqr quality iso --text "<target text>" --json
  ```
- **Fix:** Inspect `repealed_findings` and `recommendations` in the JSON output, update the source document to `ISO 9001:2015+Amd 1:2024` or the corresponding active 2015-2024+ edition, and re-run the check.

## 3. `ValueError` Raised by SPC, FMEA, MSA, CoQ, or Flow Calculators

- **Root Cause:** Invalid domain bounds such as `usl <= lsl`, `std <= 0`, non-integer FMEA ratings outside `1..10`, negative costs, or non-positive `revenue` / `service_rate`.
- **Diagnostic Command:**
  ```bash
  pytest -q tests/test_pack.py
  ```
- **Fix:** Supply strictly positive standard deviations and rates, keep FMEA ratings within integers `1..10`, and validate upstream telemetry before invoking calculators.

## 4. `kingman_queue_wait` Returns `null`

- **Root Cause:** Arrival rate meets or exceeds service rate (`rho >= 1.0`), so the queue grows without bound and no finite steady-state wait exists.
- **Fix:** Lower arrival WIP rate or increase service capacity until `rho <= 0.85`, then re-run `tqr quality flow --json`.

## 5. FastAPI Routes Do Not Mount in Minimal Environments

- **Root Cause:** `fastapi` does not exist in a bare stdlib virtual environment, so `register_fastapi_routers()` intentionally returns `[]` rather than crashing `PackRegistry.discover()`.
- **Fix:** Install `tqr-core[server]` (providing `fastapi` and `uvicorn`) in the target environment and restart `tqr serve --port 8010` on `<bind_host>:8010`.

Consult [Technical Specification](SPECIFICATION.md) for all normative thresholds.
