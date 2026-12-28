# Onboarding and Quickstart (`tqr-domain-quality`)

Follow this five-minute tutorial to discover `tqr-domain-quality` through `tqr-core`, execute deterministic CLI calculations, inspect MCP tools, and query HTTP endpoints without mutating host directories.

## Prerequisites

Install Python `3.11+` and verify that `tqr-core` exists in your workspace umbrella (`~/src/tqr/tqr-core`). The pack itself declares zero mandatory third-party dependencies, so pure-Python functions execute immediately in any standard virtual environment.

## Step 1: Run the Zero-Mutation Quickstart Demo

Execute the bundled quickstart script to verify SPC, FMEA, MSA, CoQ PAF, flow metrics, and `StandardEditionGuard` in memory:

```bash
cd ~/src/tqr/tqr-packs/public/quality
python3 examples/01_quickstart_demo.py
```

The script prints a structured JSON summary and exits with code `0` after confirming every assertion passes.

## Step 2: Verify Pack Discovery Through `PackRegistry`

Verify that `tqr-core` discovers `pack.toml` automatically from `packs_search_paths` and loads `QualityPackPlugin` with zero errors:

```bash
tqr pack list --json
tqr doctor --json
```

Look for `"name": "quality"`, `"tier": "public"`, and `"protocol": "harness-pack/v1"` in the JSON output.

## Step 3: Run Mounted `tqr quality` CLI Subcommands

Invoke each deterministic calculator with `--json` to inspect machine-readable outputs:

```bash
tqr quality spc --usl 10.5 --lsl 9.5 --mean 10.0 --std 0.1 --json
tqr quality fmea --severity 8 --occurrence 6 --detection 5 --json
tqr quality msa --repeatability 0.04 --reproducibility 0.03 --part-variation 0.85 --json
tqr quality coq --prevention 25 --appraisal 30 --internal-failure 20 --external-failure 10 --revenue 1000 --json
tqr quality flow --arrival-rate 4.0 --service-rate 5.0 --wip 12.0 --json
tqr quality iso --text "ISO 9001:2015+Amd 1:2024" --json
```

## Step 4: Inspect MCP Tools and OS Workbench Routes

List dynamic MCP tools (`quality_compute`, `quality_edition_check`) and launch the loopback OS server to reach `/api/v1/packs/quality/status` on `<bind_host>:8010`:

```bash
tqr-mcp --list-tools
tqr serve --port 8010 --dry-run
```

## Next Steps

- Review manifest options in [Configuration Guide](CONFIGURATION.md).
- Study normative equations in [Technical Specification](SPECIFICATION.md).
- Copy Python and HTTP integrations from [Usage and Examples](USAGE_AND_EXAMPLES.md).
