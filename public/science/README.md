# tqr-domain-science

[![Version: 2.3.0](https://img.shields.io/badge/version-2.3.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1.1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**`tqr-domain-science`** delivers Popperian falsifiability enforcement, VanderWeele causal sensitivity calculations, scientific edition freshness checks, and TOST equivalence classification as a public `harness-pack/v1` domain pack.

## The Problem

Research workflows often blur observational correlations with causal effects or cite superseded diagnostic and reporting editions. This pack enforces explicit refutation criteria (`SCI-R001`), exact `E-value` bounds, active standards (`ICD-11`, `DSM-5-TR`, `PRISMA 2020`, `CONSORT 2025`), and disciplined 4-state epistemic abstention (`VERIFIED`, `UNVERIFIED`, `QUARANTINED`, `INCONCLUSIVE`).

## Quickstart

Run the zero-mutation quickstart demo or execute the mounted CLI commands directly:

```bash
python3 examples/01_quickstart_demo.py
tqr science causal --rr 2.5 --ci-low 1.6 --json
tqr science edition-check --text "PRISMA 2020 and CONSORT 2025" --json
pytest -q tests/test_pack.py
```

## Key Capabilities

### Core Capabilities

1. **Popperian Refutation Guard (`check_falsifiability`):** Enforces `SCI-R001`, verifying that every empirical claim states an explicit `modus tollens` falsifier, observable variable, and quantitative threshold while quarantining tautologies.
2. **Causal Identification and VanderWeele `E-value` (`compute_evalue`):** Computes exact unmeasured confounding bounds (`RR + sqrt(RR * (RR - 1))`) for both harmful and protective risk ratios alongside `SCI-R003` to `SCI-R006` DAG gates.
3. **Scientific Edition Freshness Guard (`ScientificEditionAndFreshnessGuard`):** Validates active editions (`ICD-11`, `DSM-5-TR`, `PRISMA 2020`, `CONSORT 2025`, `RO-Crate 1.2`, `FAIR4RS`) and flags superseded manuals (`ICD-10`, `DSM-IV`, `DSM-5`, `PRISMA 2009`, `CONSORT 2010`).
4. **TOST Equivalence and Epistemic Abstention (`evaluate_tost_and_abstention`):** Computes Two One-Sided Tests (`p_lower`, `p_upper`, `p_tost`) using exact Gaussian tail probabilities and assigns `VERIFIED`, `UNVERIFIED`, `QUARANTINED`, or `INCONCLUSIVE`.

### Mounted Extension Surfaces

| Surface | Hook Method | Exposed Interface |
| :--- | :--- | :--- |
| **CLI** | `register_cli_commands` | `science` (`falsifiability`, `causal`, `edition-check`, `tost`, `--json`) |
| **MCP** | `register_mcp_tools` | `science_verify`, `science_evalue` |
| **HTTP API** | `register_fastapi_routers` | `/api/v1/packs/science/{status,verify,evalue}` |
| **Workbench** | `register_workbench_views` | Tab `pack-science` (`#view=pack-science`) |
| **Palace** | `register_palace_wings` | Wing `science` with tunnels to `quality`, `evals_governance` |
| **Assets & Flow** | `register_host_assets`, `register_workflows` | `skills/science/SKILL.md`, `rules/science-governance.md`, `science_flow` |

## When NOT to Use

- **Full Bayesian MCMC or clinical trial biostatistics software:** Use dedicated statistical platforms for hierarchical posterior sampling, multi-arm survival modeling, or regulatory drug submissions.
- **Medical diagnosis or patient treatment:** Automated edition and equivalence checks audit research methodology; licensed clinicians hold sole diagnostic responsibility.

## Docs & License

| Guide | Purpose |
| :--- | :--- |
| [Onboarding and Quickstart](docs/ONBOARDING_AND_QUICKSTART.md) | Five-minute discovery, CLI, MCP, and API walkthrough |
| [Configuration Guide](docs/CONFIGURATION.md) | `pack.toml`, `factory.yaml`, and Flat-XDG attachment keys |
| [Technical Specification](docs/SPECIFICATION.md) | Normative equations, `SCI-R001` checks, editions, and abstention states |
| [Usage and Examples](docs/USAGE_AND_EXAMPLES.md) | Copy-pasteable Python, CLI, MCP, and HTTP recipes |
| [Troubleshooting and Debugging](docs/TROUBLESHOOTING_AND_DEBUGGING.md) | Symptom-first remediation for quarantined or inconclusive verdicts |
| [CCM Router](ccm/README.md) & [Skill Guide](SKILL.md) | Progressive-disclosure index and agent operational contract |

MIT License. Read [LICENSE](LICENSE) and [CHANGELOG.md](CHANGELOG.md) for terms and release milestones.
