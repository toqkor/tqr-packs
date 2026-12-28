# Troubleshooting and Debugging

Diagnose and resolve bundle validation failures, Merkle mismatches, and discovery issues with these symptom-first checks.

## Symptom 1: `author != verifier violation`

- **Cause:** An artifact's `verified` list contains the same actor identifier as `generated.by`.
- **Diagnostic:** Inspect `report.errors` from `validate_artifact_bundle()` or `artifacts_inspect`.
- **Fix:** Leave `verified: []` while authoring a draft, or record verification strictly from a distinct independent verifier identity.

## Symptom 2: `Missing required SDD artifact stage`

- **Cause:** The target bundle omits one of the default required stages (`spec`, `plan`, `tasks`) or uses an unrecognized filename.
- **Diagnostic:** Check `report.stages_present` and `report.missing_stages`.
- **Fix:** Add the missing file (`spec.md`, `plan.md`, `tasks.md`) or pass a narrower `required_stages` list when inspecting partial drafts.

## Symptom 3: `Merkle root mismatch` During Handoff

- **Cause:** A file changed bytes, trailing newline encoding, or directory membership after ledger sealing.
- **Diagnostic:** Call `verify_ledger_integrity(recorded_ledger, current_documents)` and inspect `missing`, `added`, and `modified`.
- **Fix:** Restore the altered file or generate a fresh ledger snapshot after completing authorized edits.

## Symptom 4: FastAPI Routes Missing from `PackRegistry`

- **Cause:** The Python environment lacks `fastapi`, so `register_fastapi_routers()` returns `[]` to preserve pure-stdlib discovery.
- **Diagnostic:** Run `pytest -q tests/test_pack.py` or `tqr doctor --json` to inspect active optional dependencies.
- **Fix:** Install optional server dependencies with `python3 -m pip install -e ".[server]"` inside the active virtual environment.
