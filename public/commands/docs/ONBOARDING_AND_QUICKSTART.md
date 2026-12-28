# Onboarding and Quickstart

Follow this five-minute tutorial to run the `tqr-domain-commands` atlas demo, inspect all 17 Gate-0 quarantine rules, and test live hook blocking with zero host mutations.

## Step 1: Verify Prerequisites

Confirm Python `3.11+` on your workstation. All atlas lookups, prefix checks, and quarantine regex rules use only the Python standard library.

```bash
python3 --version
```

## Step 2: Run the Zero-Mutation Demo

Execute [../examples/01_quickstart_demo.py](../examples/01_quickstart_demo.py) from the pack root:

```bash
cd ~/src/tqr/tqr-packs/public/commands
python3 examples/01_quickstart_demo.py
```

The script ranks safe audit commands, validates a clean `pytest -q tests` prefix, and confirms `CMD_Q07_DESTRUCTIVE_GIT_RESET` catches destructive Git resets.

## Step 3: Mount Dynamically into `tqr-core` and Test `tqr-hook`

Ensure `~/src/tqr/tqr-packs/public` appears in `paths.packs_search_paths` inside `~/.config/tqr/config.toml`, then run `pytest` and list discovered packs:

```bash
python3 -m pip install -e ".[dev]"
pytest -q tests/test_pack.py
tqr pack list --json
```

## Step 4: Query the Atlas HTTP Surface

Start `tqr serve --port 8010` and request `GET /api/v1/packs/commands/status` or `GET /api/v1/packs/commands/atlas?q=pytest` on `<bind_host>:8010`. Read [USAGE_AND_EXAMPLES.md](USAGE_AND_EXAMPLES.md) next for MCP and hook recipes.
