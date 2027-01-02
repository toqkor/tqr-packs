# tqr-domain-software-factory

[![Version: 2.6.0](https://img.shields.io/badge/version-2.6.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1.1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**`tqr-domain-software-factory`** delivers a public `harness-pack/v1` domain pack with a 7-stage Open Factory Spec (`ofs/v1`) conveyor and a fail-closed 4-surface egress gate. It also provides a local Forge staging validator, Orbit drift analyzer, Portfolio health scorer, Prototype catalog router, and Elastic Pod DAG coordinator.

## The Problem

Release pipelines frequently tangle proprietary repositories and domain-specific scripts inside core tooling. This pack maintains strict clean-room neutrality with zero hardcoded private lines or private workflows. It mounts five modular CLI commands (`factory`, `forge`, `orbit`, `portfolio`, `prototypes`) dynamically onto `tqr-core`.

## Quickstart

Run the zero-mutation quickstart script or execute the five mounted CLI commands directly:

```bash
python3 examples/01_quickstart_demo.py
tqr factory status --json
tqr forge check --org tqr-packs-public --repo software_factory --json
tqr orbit check --json
pytest -q tests/test_pack.py
```

## Key Capabilities

### Core Capabilities

1. **7-Stage `ofs/v1` Conveyor (`evaluate_conveyor`):** Evaluates `intake`, `spec`, `qloom-wave`, `implement`, `holdout-qa`, `doc-publish`, and `release` in strict order, triggering `AndonQuarantine` and a SHA-256 `EvidenceBundle` on any failure.
2. **Fail-Closed 4-Surface Egress Gate (`evaluate_egress_gate`):** Verifies `allowlist`, `secrets`, `clean_room`, and `docs_receipt` surfaces alongside private quarantine locks (`allow_public_release`).
3. **Local Forge Staging Validator (`validate_forge_stage`):** Checks organization slugs, repository names, visibility rules, `factory.yaml`, and `pack.toml` presence before staging.
4. **Orbit Drift Analyzer (`analyze_orbit_drift`):** Compares expected and actual SHA-256 digests across artifacts to enforce zero drift (`drift_count == 0`).
5. **Portfolio Health Scorer (`score_portfolio_health`):** Scores generic repositories across tests, linting, strict types, audit status, and documentation ratings.
6. **Prototype Catalog Router (`route_prototype_catalog`):** Filters and ranks arbitrary catalog entries deterministically with zero hardcoded domain entries.
7. **Elastic Pod DAG Coordinator (`coordinate_elastic_pod`):** Computes Kahn topological waves and verifies Bernstein write-set disjointness (`W_i & W_j == 0`) across parallel pod tasks.

### Mounted Extension Surfaces

| Surface | Hook Method | Exposed Interface |
| :--- | :--- | :--- |
| **CLI** | `register_cli_commands` | `factory` (`status`, `check`, `fsm-check`, `vault-search`, `race-check`), `forge`, `orbit`, `portfolio` |
| **MCP** | `register_mcp_tools` | `factory_conveyor_status`, `forge_stage_check`, `factory_egress_gate`, `factory_pod_check`, `sf_forge_kanban` |
| **HTTP API** | `register_fastapi_routers` | `/api/v1/packs/software-factory/{status,conveyor,conveyor/fsm,egress,pod-check,workspaces/validate,kanban}` |
| **Skill Chains** | `register_skill_chains` | `forge-conveyor-statefuzz-internal`, `forge-release-dossier-public` |
| **Workbench** | `register_workbench_views` | Tab `pack-software-factory` (`#view=pack-software-factory`) |
| **Palace** | `register_palace_wings` | Wing `software_factory` with tunnels to `artifacts`, `coding`, `quality`, `okf` |
| **Factory & Vaults** | `register_factory_lines`, `register_workflows`, `register_data_vaults` | Line `packs-public-fleet`, workflow `harness_pack_conveyor`, evidence vault |

## When NOT to Use

- **Cloud CI runner replacement:** Deploy hosted CI runners for multi-region GPU builds or container image registries; this pack enforces local deterministic conveyor and egress gates.
- **Storing private domain fleet manifests:** Keep private quarantined lines inside local private packs (`allow_public_release = false`), never inside this public pack.

## Docs & License

| Guide | Purpose |
| :--- | :--- |
| [Onboarding and Quickstart](docs/ONBOARDING_AND_QUICKSTART.md) | Five-minute discovery, CLI, MCP, and API walkthrough |
| [Configuration Guide](docs/CONFIGURATION.md) | `pack.toml`, `factory.yaml`, and Flat-XDG attachment keys |
| [Technical Specification](docs/SPECIFICATION.md) | Normative 7-stage conveyor, egress gate, and Elastic Pod DAG contracts |
| [Usage and Examples](docs/USAGE_AND_EXAMPLES.md) | Copy-pasteable Python, CLI, MCP, and HTTP recipes |
| [Troubleshooting and Debugging](docs/TROUBLESHOOTING_AND_DEBUGGING.md) | Symptom-first fixes for Andon halts, drift, and Bernstein conflicts |
| [CCM Router](ccm/README.md) & [Skill Guide](SKILL.md) | Progressive-disclosure index and agent operational contract |

MIT License. Read [LICENSE](LICENSE) and [CHANGELOG.md](CHANGELOG.md) for terms and release milestones.
