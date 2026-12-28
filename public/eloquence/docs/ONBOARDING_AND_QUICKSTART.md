# Onboarding and Quickstart

This tutorial guides you from checkout to running CLI, MCP, and HTTP prose audits with `tqr-domain-eloquence` in five minutes.

Manual proofreading misses subtle passive constructions and inconsistent sentence length. Instead, this pack automates deterministic checks across every documentation surface without modifying `tqr-core`.

## Step 1: Verify Python Prerequisites

Check Python `3.11+` before running examples:

```bash
python3 --version
```

Core analysis needs zero third-party packages; however, serving `/api/v1/packs/eloquence/*` requires `fastapi`.

## Step 2: Run the Zero-Mutation Quickstart Demo

Execute the bundled script inside the repository:

```bash
cd ~/src/tqr/tqr-packs/public/eloquence
python3 examples/01_quickstart_demo.py
```

The demo audits a clean explanation passage, scores a procedural snippet under ASD-STE100 rules, and prints a JSON summary containing the `quipu-*` receipt ID.

## Step 3: Link the Pack and Run the CLI Command

Link `eloquence` into `tqr-core` so `tqr` mounts the `eloquence` subcommand dynamically:

```bash
tqr pack link ~/src/tqr/tqr-packs/public/eloquence --dry-run
tqr pack link ~/src/tqr/tqr-packs/public/eloquence
tqr eloquence audit --text "Run automated verification before release." --json
tqr eloquence ste100 --text "Verify the output checksum." --json
```

When `--file` and `--text` remain omitted, `tqr eloquence audit --json` runs against a built-in clean sample so dry-run checks succeed safely.

## Step 4: Verify Tests and Live Workbench Tab

Run the pack test suite:

```bash
pytest -q tests/test_pack.py
```

If you start `tqr serve --port 8010`, open `<bind_host>:8010/os#view=pack-eloquence` or query `<bind_host>:8010/api/v1/packs/eloquence/status`.

## Next Steps

* Read [CONFIGURATION.md](CONFIGURATION.md) for manifest and factory details.
* Read [SPECIFICATION.md](SPECIFICATION.md) for exact scoring equations and API schemas.
* Read [USAGE_AND_EXAMPLES.md](USAGE_AND_EXAMPLES.md) for Python and HTTP recipes.
