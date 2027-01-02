# tqr-domain-quality

[![Version: 2.6.0](https://img.shields.io/badge/version-2.6.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1.1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**`tqr-domain-quality`** delivers deterministic quality engineering, metrology, flow analytics, and ISO edition governance as an external `harness-pack/v1` public domain pack.

## The Problem

Engineering teams frequently mix obsolete ISO citations with inconsistent spreadsheet formulas across releases. This pack eliminates manual drift because it isolates six pure-Python calculators and `StandardEditionGuard` behind typed CLI, MCP, and FastAPI hooks. Core therefore stays zero-domain while operators mount full quality verification dynamically.

## Quickstart

Run the zero-mutation quickstart script directly against a local checkout or invoke the mounted CLI subcommands:

```bash
python3 examples/01_quickstart_demo.py
tqr quality spc --usl 10.5 --lsl 9.5 --mean 10.0 --std 0.1 --json
tqr quality iso --text "ISO 9001:2015+Amd 1:2024" --json
pytest -q tests/test_pack.py
```

## Key Capabilities

### Core Capabilities

1. **Statistical Process Control (`compute_spc`):** Computes `Cp`, `Cpu`, `Cpl`, `Cpk`, and sigma level deterministically, flagging processes below the `1.33` capability floor.
2. **AIAG-VDA 2019 FMEA Action Priority (`compute_fmea_ap`):** Evaluates Severity, Occurrence, and Detection (`1` to `10`) alongside legacy RPN. It classifies risk into High (`H`), Medium (`M`), or Low (`L`) action priorities.
3. **AIAG Measurement System Analysis (`compute_msa`):** Calculates `%GRR`, tolerance ratio, and distinct categories (`ndc`), passing gages strictly when `%GRR < 10%` and `ndc >= 5`.
4. **Campanella Cost of Quality PAF (`compute_coq_paf`):** Breaks Prevention, Appraisal, Internal Failure, and External Failure into `CoQ%`, `COPQ%`, and prevention budget share.
5. **Kingman Queue and Little's Law Flow (`compute_flow_metrics`):** Computes traffic intensity `rho`, lead time, and Kingman VUT queue wait while enforcing the `rho <= 0.85` saturation guard.
6. **ISO `StandardEditionGuard` (`check_standard_edition`):** Enforces `ISO 9001:2015+Amd 1:2024` and active 2015-2024+ editions while blocking repealed standards such as `ISO 9001:2008`, `ISO 19011:2003`, and `OHSAS 18001`.

### Mounted Extension Surfaces

| Surface | Hook Method | Exposed Interface |
| :--- | :--- | :--- |
| **CLI** | `register_cli_commands` | `quality` (`spc`, `fmea`, `msa`, `coq`, `flow`, `iso`, `--json`) |
| **MCP** | `register_mcp_tools` | `quality_compute`, `quality_edition_check` |
| **HTTP API** | `register_fastapi_routers` | `/api/v1/packs/quality/{status,spc,iso}` |
| **Workbench** | `register_workbench_views` | Tab `pack-quality` (`#view=pack-quality`) |
| **Palace** | `register_palace_wings` | Wing `quality` with tunnels to `science`, `software_factory` |
| **Assets & Flow** | `register_host_assets`, `register_workflows` | `skills/quality/SKILL.md`, `rules/quality-governance.md`, `quality_flow` |

## When NOT to Use

- **Full ERP manufacturing execution:** Deploy a dedicated plant MES when sensors stream thousands of telemetry frames per second across shop-floor PLCs.
- **Accredited legal certification sign-off:** Automated calculations check numerical thresholds and edition citations; accredited human auditors retain final certification authority.

## Docs & License

| Guide | Purpose |
| :--- | :--- |
| [Onboarding and Quickstart](docs/ONBOARDING_AND_QUICKSTART.md) | Five-minute discovery, CLI, MCP, and API walkthrough |
| [Configuration Guide](docs/CONFIGURATION.md) | `pack.toml`, `factory.yaml`, and Flat-XDG attachment keys |
| [Technical Specification](docs/SPECIFICATION.md) | Normative equations, thresholds, hooks, and edition rules |
| [Usage and Examples](docs/USAGE_AND_EXAMPLES.md) | Copy-pasteable Python, CLI, MCP, and HTTP recipes |
| [Troubleshooting and Debugging](docs/TROUBLESHOOTING_AND_DEBUGGING.md) | Symptom-first fixes for discovery, validation, and guard failures |
| [CCM Router](ccm/README.md) & [Skill Guide](SKILL.md) | Progressive-disclosure index and agent operational contract |

MIT License. Read [LICENSE](LICENSE) and [CHANGELOG.md](CHANGELOG.md) for terms and release milestones.
