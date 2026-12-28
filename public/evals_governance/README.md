# tqr-domain-evals-governance

[![Version: 2.5.0](https://img.shields.io/badge/version-2.5.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1.1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**`tqr-domain-evals-governance`** supplies a public `harness-pack/v1` domain pack for evaluation governance. It enforces sealed holdout SHA-256 integrity verification, canary z-score drift monitoring, and Goodhart plus AI risk-tier evaluation with strict `author != verifier` separation.

## The Problem

Self-graded benchmarks invite silent overfitting and tampered test suites. This pack blocks evaluation gaming by sealing holdout records with binary SHA-256 Merkle roots. It detects canary regressions statistically and rejects any audit where the builder verifies its own output.

## Quickstart

Run the zero-mutation demo or link the pack into `tqr-core`:

```bash
python3 examples/01_quickstart_demo.py
tqr pack link ~/src/tqr/tqr-packs/public/evals_governance --dry-run
tqr pack list --json
```

If you start the Workbench server on `<bind_host>:8010/os`, inspect `/api/v1/packs/evals-governance/status` to verify live dynamic mounting.

## Key Capabilities

### Core Capabilities

1. **Sealed Holdout Verifier (`verify_sealed_holdout`):** Computes canonical JSON SHA-256 digests and binary Merkle roots over holdout suites, comparing against expected digests in constant time (`hmac.compare_digest`).
2. **Canary Drift Monitor (`check_canary_drift`):** Computes z-score `(observed - baseline_mean) / baseline_std` alongside optional absolute thresholds and classifies severity as `nominal`, `warning`, or `critical`.
3. **Goodhart and Risk-Tier Evaluator (`evaluate_goodhart_and_risk_tier`):** Enforces `author_id != verifier_id`, checks proxy-versus-holdout score gaps, and assigns `minimal`, `limited`, `high`, or `unacceptable` risk tiers.

### Pack Surfaces and Hooks

| Hook | Surface | Contract |
| :--- | :--- | :--- |
| `register_mcp_tools` | JSON-RPC 2.0 MCP | `evals_audit`, `evals_canary_check` |
| `register_fastapi_routers` | OS HTTP API | `/api/v1/packs/evals-governance/{status,verify,canary}` |
| `register_workbench_views` | OS Workbench | `pack-evals-governance` (`#view=pack-evals-governance`) |
| `register_palace_wings` | Knowledge Palace | Wing `evals_governance`, tunnels `quality`, `science` |

## When Not to Use

* **Exploratory hyperparameter sweeps:** Use fast local dev splits during early tuning, then switch to sealed holdouts only for release gating.
* **High-throughput real-time anomaly streams:** Run dedicated streaming telemetry collectors when sub-millisecond windowing matters; this pack performs deterministic release-gate checks.

## Docs & License

| Guide | Register | Scope |
| :--- | :--- | :--- |
| [Onboarding and Quickstart](docs/ONBOARDING_AND_QUICKSTART.md) | Tutorial | Five-minute setup, holdout sealing, and canary check |
| [Configuration](docs/CONFIGURATION.md) | Reference | `pack.toml`, `factory.yaml`, and discovery layout |
| [Specification](docs/SPECIFICATION.md) | Reference | Merkle rules, z-score formulas, MCP and REST contracts |
| [Usage and Examples](docs/USAGE_AND_EXAMPLES.md) | How-To | Python, MCP, and FastAPI verification recipes |
| [Troubleshooting and Debugging](docs/TROUBLESHOOTING_AND_DEBUGGING.md) | How-To | Tamper alerts, self-verification blocks, and HTTP fixes |

See [SKILL.md](SKILL.md), [ccm/README.md](ccm/README.md), [CHANGELOG.md](CHANGELOG.md), and [LICENSE](LICENSE) for full contracts.
