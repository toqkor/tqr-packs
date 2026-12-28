# Onboarding and Quickstart

Follow this five-minute tutorial to install, discover, and run `tqr-domain-artifacts` without mutating host directories.

## Step 1: Verify Prerequisites

Confirm Python `3.11+` on your workstation. Runtime execution uses strictly the Python standard library; install optional `[server]` or `[dev]` extras only when running FastAPI routes or tests.

```bash
python3 --version
```

## Step 2: Run the Zero-Mutation Demo

Execute [examples/01_quickstart_demo.py](../examples/01_quickstart_demo.py) directly from the repository root:

```bash
cd ~/src/tqr/tqr-packs/public/artifacts
python3 examples/01_quickstart_demo.py
```

The script validates an in-memory `spec.md` + `plan.md` + `tasks.md` bundle, computes the binary SHA-256 Merkle root, verifies ledger integrity, and invokes the `artifacts_inspect` MCP handler.

## Step 3: Mount Dynamically in `tqr-core`

Add `~/src/tqr/tqr-packs/public` to `paths.packs_search_paths` inside `~/.config/tqr/config.toml` (or run `tqr pack link`), then inspect discovery via `tqr pack list`:

```bash
tqr pack list --json
```

Alternatively, install the pack in editable mode inside your virtual environment:

```bash
python3 -m pip install -e ".[dev]"
pytest -q tests/test_pack.py
```

## Step 4: Inspect Workbench and API Surfaces

Start the `tqr-core` loopback OS server on `<bind_host>:8010`, then query `GET /api/v1/packs/artifacts/status` or open `#view=pack-artifacts` inside the Workbench UI. Read [USAGE_AND_EXAMPLES.md](USAGE_AND_EXAMPLES.md) next for end-to-end API recipes.
