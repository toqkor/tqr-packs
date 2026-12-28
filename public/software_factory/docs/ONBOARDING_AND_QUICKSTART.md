# Onboarding and Quickstart (`tqr-domain-software-factory`)

Follow this five-minute tutorial to discover `tqr-domain-software-factory` through `tqr-core`, execute all five mounted CLI commands (`factory`, `forge`, `orbit`, `portfolio`, `prototypes`), inspect MCP tools, and query HTTP endpoints with zero host mutations.

## Prerequisites

Install Python `3.11+` and verify that `tqr-core` resides inside your umbrella workspace (`~/src/tqr/tqr-core`). This pack declares zero mandatory runtime dependencies and zero hardcoded private lines, so every conveyor, egress, Forge, Orbit, and DAG evaluator executes natively in pure Python.

## Step 1: Run the Zero-Mutation Quickstart Demo

Execute the bundled quickstart script to exercise the 7-stage `ofs/v1` conveyor, 4-surface egress gate, Forge staging validator, Orbit drift analyzer, Portfolio scorer, Prototype router, and Elastic Pod DAG coordinator in memory:

```bash
cd ~/src/tqr/tqr-packs/public/software_factory
python3 examples/01_quickstart_demo.py
```

The script prints a deterministic JSON report and exits with code `0` once all assertions pass.

## Step 2: Verify Pack Discovery Through `PackRegistry`

Verify that `tqr-core` discovers `pack.toml` automatically from `packs_search_paths` and loads `SoftwareFactoryPackPlugin` with zero errors:

```bash
tqr pack list --json
tqr doctor --json
```

Confirm `"name": "software_factory"`, `"tier": "public"`, and `"protocol": "harness-pack/v1"` in the JSON response.

## Step 3: Run All Five Mounted CLI Subcommands

Invoke `status` and `check` across all five domain-agnostic commands with `--json`:

```bash
tqr factory status --json
tqr factory check --target packs-public-fleet --json
tqr forge check --org tqr-packs-public --repo software_factory --json
tqr orbit check --json
tqr portfolio check --repo generic-pack --docs-score 88 --json
tqr prototypes check --query egress --json
```

## Step 4: Inspect MCP Tools, Data Vaults, and OS Workbench Routes

Inspect dynamic MCP tools (`factory_conveyor_status`, `forge_stage_check`, `factory_egress_gate`) and preview the loopback OS Workbench serving `/api/v1/packs/software-factory/status` on `<bind_host>:8010`:

```bash
tqr-mcp --list-tools
tqr serve --port 8010 --dry-run
```

## Next Steps

- Review manifest keys in [Configuration Guide](CONFIGURATION.md).
- Study stage and egress invariants in [Technical Specification](SPECIFICATION.md).
- Copy Python and HTTP integrations from [Usage and Examples](USAGE_AND_EXAMPLES.md).
