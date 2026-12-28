# Onboarding and Quickstart

This tutorial walks you from a clean checkout to running English orthography, CNL, and Markov drift checks with `tqr-domain-linguistics` in five minutes.

Manual text reviews overlook double spaces, duplicate words, and quiet terminology shifts across documentation suites. Instead, this pack attaches cleanly over `harness-pack/v1` and verifies prose deterministically without modifying `tqr-core`.

## Step 1: Verify Python Prerequisites

Confirm Python `3.11+` before running examples:

```bash
python3 --version
```

All linguistic analyzers run on pure Python stdlib; however, mounting `/api/v1/packs/linguistics/*` requires `fastapi`.

## Step 2: Run the Zero-Mutation Quickstart Demo

Execute the bundled script inside the pack directory:

```bash
cd ~/src/tqr/tqr-packs/public/linguistics
python3 examples/01_quickstart_demo.py
```

The script checks ASCII orthography, scores CNL active voice, calculates Markov bigram divergence between two snippets, and prints JSON without mutating any host files.

## Step 3: Link the Pack and Run the `orthography` CLI

Link `linguistics` into local configuration so `tqr` mounts `orthography` dynamically:

```bash
tqr pack link ~/src/tqr/tqr-packs/public/linguistics --dry-run
tqr pack link ~/src/tqr/tqr-packs/public/linguistics
tqr orthography check --text "Verify ASCII typography across docs." --json
tqr orthography cnl --text "Write short active instructions." --json
tqr orthography drift --json
```

When you omit `--text` or `--baseline`, the CLI evaluates clean built-in samples so dry-run smoke checks succeed immediately.

## Step 4: Verify Tests and Live Workbench Tab

Execute the pack test suite:

```bash
pytest -q tests/test_pack.py
```

If you start `tqr serve --port 8010`, open `<bind_host>:8010/os#view=pack-linguistics` or query `<bind_host>:8010/api/v1/packs/linguistics/status`.

## Next Steps

* Read [CONFIGURATION.md](CONFIGURATION.md) to review manifest and factory fields.
* Read [SPECIFICATION.md](SPECIFICATION.md) for rule IDs, formulas, and API contracts.
* Read [USAGE_AND_EXAMPLES.md](USAGE_AND_EXAMPLES.md) for Python, MCP, and REST examples.
