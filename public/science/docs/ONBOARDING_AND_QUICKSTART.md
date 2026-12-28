# Onboarding and Quickstart (`tqr-domain-science`)

Follow this five-minute tutorial to discover `tqr-domain-science` through `tqr-core`, audit hypotheses against `SCI-R001`, compute VanderWeele `E-value` bounds, and inspect MCP and HTTP endpoints with zero host mutations.

## Prerequisites

Install Python `3.11+` and verify that `tqr-core` resides inside your umbrella workspace (`~/src/tqr/tqr-core`). This pack declares zero mandatory runtime dependencies, so every epistemic and statistical calculator executes natively with standard library math.

## Step 1: Run the Zero-Mutation Quickstart Demo

Execute the bundled quickstart script to verify Popperian refutation, `E-value` sensitivity, edition freshness, and TOST classification in memory:

```bash
cd ~/src/tqr/tqr-packs/public/science
python3 examples/01_quickstart_demo.py
```

The script prints a structured JSON summary and exits with code `0` once all assertions succeed.

## Step 2: Verify Pack Discovery Through `PackRegistry`

Verify that `tqr-core` discovers `pack.toml` automatically from `packs_search_paths` and registers `SciencePackPlugin` with zero load errors:

```bash
tqr pack list --json
tqr doctor --json
```

Confirm `"name": "science"`, `"tier": "public"`, and `"protocol": "harness-pack/v1"` in the output.

## Step 3: Run Mounted `tqr science` CLI Subcommands

Invoke all four scientific subcommands with `--json` to inspect deterministic verdicts:

```bash
tqr science falsifiability --hypothesis "Protocol A lowers 30-day relapse." --falsifier "Refuted if p >= 0.05." --observable "relapse rate" --threshold "p < 0.05" --json
tqr science causal --rr 2.5 --ci-low 1.6 --json
tqr science edition-check --text "PRISMA 2020, CONSORT 2025, ICD-11, DSM-5-TR" --json
tqr science tost --diff 0.01 --se 0.04 --lower -0.15 --upper 0.15 --json
```

## Step 4: Inspect MCP Tools and OS Workbench Routes

Inspect dynamic MCP tools (`science_verify`, `science_evalue`) and preview the loopback OS Workbench serving `/api/v1/packs/science/status` on `<bind_host>:8010`:

```bash
tqr-mcp --list-tools
tqr serve --port 8010 --dry-run
```

## Next Steps

- Review manifest settings in [Configuration Guide](CONFIGURATION.md).
- Study normative equations in [Technical Specification](SPECIFICATION.md).
- Copy Python and HTTP integrations from [Usage and Examples](USAGE_AND_EXAMPLES.md).
