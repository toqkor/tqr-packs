# Onboarding and Quickstart

This tutorial walks you through installing, discovering, and invoking `tqr-domain-decision-making` in five minutes with zero modifications to `tqr-core`.

Direct edits to core harness code tangle domain logic with infrastructure. Instead, `harness-pack/v1` loads this pack dynamically from disk so you test and upgrade decision engines independently.

## Step 1: Verify Prerequisites

Confirm Python `3.11+` in your shell before running examples or tests:

```bash
python3 --version
```

The core solvers in `src/tqr_domain_decision_making/plugin.py` depend solely on the Python standard library. However, mounting the HTTP router requires `fastapi` and `httpx` for ASGI test execution.

## Step 2: Run the Zero-Mutation Quickstart Demo

Execute the bundled script inside the pack directory:

```bash
cd ~/src/tqr/tqr-packs/public/decision_making
python3 examples/01_quickstart_demo.py
```

The script computes a Dung grounded extension, ranks three architectural options via TOPSIS and VIKOR, classifies a key-rotation action as `ONE_WAY_DOOR`, and prints JSON without writing any files.

## Step 3: Discover the Pack in `tqr-core`

Link the pack directory into local configuration or point `paths.packs_search_paths` at `~/src/tqr/tqr-packs/public`:

```bash
tqr pack link ~/src/tqr/tqr-packs/public/decision_making --dry-run
tqr pack link ~/src/tqr/tqr-packs/public/decision_making
tqr pack list --json
```

When discovery completes, confirm that `decision_making` appears under tier `public` with zero load errors.

## Step 4: Exercise MCP Tools and HTTP Routes

Run the verification suite to test `PackRegistry`, JSON-RPC 2.0 MCP tool calls, and FastAPI ASGI endpoints:

```bash
pytest -q tests/test_pack.py
```

If you launch `tqr serve --port 8010`, open `<bind_host>:8010/os#view=pack-decision-making` or send a `GET` request to `<bind_host>:8010/api/v1/packs/decision-making/status`.

## Next Steps

* Read [CONFIGURATION.md](CONFIGURATION.md) to review manifest keys and factory scorers.
* Read [SPECIFICATION.md](SPECIFICATION.md) for exact equations and JSON schemas.
* Read [USAGE_AND_EXAMPLES.md](USAGE_AND_EXAMPLES.md) for end-to-end integration recipes.
