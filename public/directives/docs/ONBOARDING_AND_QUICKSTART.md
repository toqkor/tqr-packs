# Onboarding and Quickstart

Install Python `3.11+` and verify that `tqr-core` resides inside your umbrella workspace (`~/src/tqr/tqr-core`). This pack declares zero mandatory runtime dependencies, so every lexicon query, wire codec operation, and phrasebook lookup executes natively in pure Python.

## Step 1: Run the Zero-Mutation Demo

```bash
cd ~/src/tqr/tqr-packs/public/directives
python3 examples/01_quickstart_demo.py
```

Confirm `"lexicon_valid": true`, `"total_directives": 240`, and `"dialogue_valid": true` in the printed JSON summary.

## Step 2: Execute Unit and Bare-Core Integration Suites

```bash
python3 -m unittest discover -s tests -v
```

Both `test_pack.py` and `test_core_integration.py` run cleanly in pure standard-library mode and automatically activate FastAPI ASGI checks whenever `fastapi` and `httpx` are present.

## Step 3: Link and Verify Live Discovery

```bash
tqr plugin install ~/src/tqr/tqr-packs/public/directives --link --json
tqr directives stats --json
tqr directives prompt --max-chars 3200
```

When the local OS Workbench runs at `<bind_host>:8010/os`, inspect `/api/v1/packs/directives/status` and `#view=pack-directives`.
