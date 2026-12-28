# Onboarding and Quickstart

Follow this five-minute tutorial to mount `tqr-domain-coding`, run `cs-lexicon`, and measure CRAP risk with zero host mutations.

## Step 1: Verify Prerequisites

Confirm Python `3.11+` on your machine. The pack uses strictly standard library modules for AST parsing, CRAP scoring, and CLI commands.

```bash
python3 --version
```

## Step 2: Run the Zero-Mutation Quickstart Demo

Execute [../examples/01_quickstart_demo.py](../examples/01_quickstart_demo.py):

```bash
cd ~/src/tqr/tqr-packs/public/coding
python3 examples/01_quickstart_demo.py
```

The script analyzes sample Python and Rust modules, checks before/after refactoring safety, and looks up `crap` inside `CS_LEXICON`.

## Step 3: Mount `cs-lexicon` via `tqr-core`

Include `~/src/tqr/tqr-packs/public` inside `paths.packs_search_paths` in `~/.config/tqr/config.toml` so `tqr` discovers `coding` and mounts `cs-lexicon` dynamically:

```bash
tqr cs-lexicon list --json
tqr cs-lexicon lookup sans-io --json
```

## Step 4: Run Tests and Inspect API Surfaces

Install development extras if you want FastAPI route tests, then execute `pytest`:

```bash
python3 -m pip install -e ".[dev]"
pytest -q tests/test_pack.py
```

Start `tqr serve --port 8010` to inspect `GET /api/v1/packs/coding/status` and `#view=pack-coding` on `<bind_host>:8010/os`. Read [USAGE_AND_EXAMPLES.md](USAGE_AND_EXAMPLES.md) next for MCP and HTTP recipes.
