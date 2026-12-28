# Troubleshooting and Debugging (`tqr-domain-science`)

Use this symptom-first playbook to resolve pack discovery issues, `QUARANTINED` or `INCONCLUSIVE` epistemic verdicts, `E-value` domain errors, and FastAPI router mismatches.

## 1. Pack Missing From `tqr pack list`

- **Root Cause:** `paths.packs_search_paths` inside `~/.config/tqr/config.toml` omits `~/src/tqr/tqr-packs/public`, or `pack.toml` violates `pack_manifest.schema.json`.
- **Diagnostic Command:**
  ```bash
  tqr doctor --json
  tqr pack list --json
  ```
- **Fix:** Verify `pack_protocol = "harness-pack/v1"` and `entry_module = "tqr_domain_science.plugin:SciencePackPlugin"` in [../pack.toml](../pack.toml), then confirm `load_errors` stays empty.

## 2. `science_verify` Returns `QUARANTINED`

- **Root Cause:** Either `check_falsifiability()` detected an unfalsifiable tautology (`always true`, `cannot be disproved`), or `ScientificEditionAndFreshnessGuard` detected a superseded standard (`ICD-10`, `DSM-IV`, `DSM-5`, `PRISMA 2009`, `CONSORT 2010`).
- **Diagnostic Command:**
  ```bash
  tqr science edition-check --text "<excerpt>" --json
  ```
- **Fix:** Replace superseded editions with `ICD-11`, `DSM-5-TR`, `PRISMA 2020`, or `CONSORT 2025`, remove tautological phrasing, and state an explicit quantitative falsifier.

## 3. `evaluate_tost_and_abstention()` Returns `INCONCLUSIVE`

- **Root Cause:** Standard error `se` stays too wide relative to `(lower_bound, upper_bound)`, so neither TOST equivalence (`p_tost < alpha`) nor null difference (`p_null < alpha`) reaches statistical significance, or primary and contradictory sources conflict.
- **Fix:** Increase study sample size to shrink `se`, verify pre-registered equivalence margins, or resolve contradictory primary evidence before promoting the claim to `VERIFIED`.

## 4. `ValueError` Raised by `compute_evalue()` or `evaluate_tost_and_abstention()`

- **Root Cause:** Non-positive `rr`, non-positive `ci_low`, non-positive `se`, inverted equivalence margins (`lower_bound >= upper_bound`), or `alpha` outside `(0, 0.5)`.
- **Diagnostic Command:**
  ```bash
  pytest -q tests/test_pack.py
  ```
- **Fix:** Supply strictly positive risk ratios and standard errors, ensure `lower_bound < upper_bound`, and keep `alpha` strictly between `0` and `0.5`.

## 5. FastAPI Routes Do Not Mount in Minimal Environments

- **Root Cause:** `fastapi` does not exist in a bare stdlib virtual environment, so `register_fastapi_routers()` returns `[]` cleanly to preserve zero-dependency discovery.
- **Fix:** Install `tqr-core[server]` and restart `tqr serve --port 8010` on `<bind_host>:8010`.

Consult [Technical Specification](SPECIFICATION.md) for all normative formulas and thresholds.
