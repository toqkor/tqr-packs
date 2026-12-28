# Onboarding and Quickstart

This tutorial walks you from a clean directory to running sealed holdout verification, canary drift checks, and Goodhart audits with `tqr-domain-evals-governance` in five minutes.

Testing against unsealed evaluation files hides accidental edits and skews release metrics. Instead, this pack attaches cleanly over `harness-pack/v1` and verifies every holdout suite deterministically.

## Step 1: Verify Python Prerequisites

Confirm Python `3.11+` before running examples:

```bash
python3 --version
```

The holdout, canary, and risk-tier modules use pure Python stdlib; however, mounting HTTP endpoints requires `fastapi`.

## Step 2: Run the Zero-Mutation Quickstart Demo

Execute the bundled demo script inside the pack directory:

```bash
cd ~/src/tqr/tqr-packs/public/evals_governance
python3 examples/01_quickstart_demo.py
```

The script seals two sample evaluation cases, verifies the resulting SHA-256 digest, runs a nominal canary check, confirms `author != verifier` compliance, and prints JSON without modifying disk state.

## Step 3: Link the Pack into `tqr-core`

Link the pack directory into local configuration or point `paths.packs_search_paths` at `~/src/tqr/tqr-packs/public`:

```bash
tqr pack link ~/src/tqr/tqr-packs/public/evals_governance --dry-run
tqr pack link ~/src/tqr/tqr-packs/public/evals_governance
tqr pack list --json
```

When discovery finishes, verify that `evals_governance` loads under tier `public` with zero load errors.

## Step 4: Run Tests and Inspect Live Routes

Execute the full test suite covering MCP tools and FastAPI ASGI routes:

```bash
pytest -q tests/test_pack.py
```

If you launch `tqr serve --port 8010`, visit `<bind_host>:8010/os#view=pack-evals-governance` or query `<bind_host>:8010/api/v1/packs/evals-governance/status`.

## Next Steps

* Read [CONFIGURATION.md](CONFIGURATION.md) to inspect manifest and factory fields.
* Read [SPECIFICATION.md](SPECIFICATION.md) for Merkle, z-score, and risk-tier rules.
* Read [USAGE_AND_EXAMPLES.md](USAGE_AND_EXAMPLES.md) for Python, MCP, and REST examples.
