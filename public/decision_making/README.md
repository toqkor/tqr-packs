# tqr-domain-decision-making

[![Version: 2.6.0](https://img.shields.io/badge/version-2.6.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1.1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**`tqr-domain-decision-making`** supplies a public `harness-pack/v1` domain pack for deterministic Dung grounded argumentation, TOPSIS and VIKOR multi-criteria matrix scoring, and `ONE_WAY_DOOR` versus `TWO_WAY_DOOR` reversibility gating.

## The Problem

Unstructured team debates hide trade-off weights and let irreversible changes slip past review. This pack removes guesswork, because it solves attack graphs to a unique conflict-free fixed point, scores alternatives quantitatively, and halts high-risk actions before execution.

## Quickstart

Run the zero-mutation quickstart demo or link the pack directly into `tqr-core`:

```bash
python3 examples/01_quickstart_demo.py
tqr pack link ~/src/tqr/tqr-packs/public/decision_making --dry-run
tqr pack list --json
```

If you start the Workbench server on `<bind_host>:8010/os`, inspect `/api/v1/packs/decision-making/status` to confirm live dynamic mounting.

## Key Capabilities

### Core Capabilities

1. **Dung Grounded Argumentation Solver (`solve_dung_grounded`):** Computes the unique conflict-free fixed-point extension over directed attack graphs, returning accepted, rejected, and undecided sets with a SHA-256 receipt.
2. **TOPSIS and VIKOR Matrix Scorer (`score_mcda_topsis_vikor`):** Normalizes weighted benefit and cost criteria, computes Euclidean ideal distances (`topsis_closeness`), and calculates utility-regret compromise scores (`vikor_q`).
3. **Door Reversibility Classifier (`classify_door_reversibility`):** Separates reversible local changes (`TWO_WAY_DOOR`) from irreversible or public-blast actions (`ONE_WAY_DOOR`) that require human approval.

### Pack Surfaces and Hooks

| Hook | Surface | Contract |
| :--- | :--- | :--- |
| `register_mcp_tools` | JSON-RPC 2.0 MCP | `decision_adjudicate`, `decision_mcda_rank` |
| `register_fastapi_routers` | OS HTTP API | `/api/v1/packs/decision-making/{status,adjudicate,mcda}` |
| `register_workbench_views` | OS Workbench | `pack-decision-making` (`#view=pack-decision-making`) |
| `register_palace_wings` | Knowledge Palace | Wing `decision_making`, tunnels `eloquence`, `evals_governance` |

## When Not to Use

* **Single trivial parameter edits:** Skip formal MCDA matrices when one reversible local flag needs no multi-criterion comparison.
* **Stochastic Monte Carlo portfolio modeling:** This pack runs pure deterministic algebra with zero external numeric libraries. Run a dedicated simulation stack when probability distributions drive outcomes.

## Docs & License

| Guide | Register | Scope |
| :--- | :--- | :--- |
| [Onboarding and Quickstart](docs/ONBOARDING_AND_QUICKSTART.md) | Tutorial | Five-minute setup, discovery, and first adjudication |
| [Configuration](docs/CONFIGURATION.md) | Reference | `pack.toml`, `factory.yaml`, and discovery paths |
| [Specification](docs/SPECIFICATION.md) | Reference | Mathematical formulas, MCP schemas, and REST payloads |
| [Usage and Examples](docs/USAGE_AND_EXAMPLES.md) | How-To | Python, MCP, and HTTP recipes backed by demos |
| [Troubleshooting and Debugging](docs/TROUBLESHOOTING_AND_DEBUGGING.md) | How-To | Error codes, matrix validation fixes, and hook checks |

Additional operational references live in [SKILL.md](SKILL.md), [ccm/README.md](ccm/README.md), [CHANGELOG.md](CHANGELOG.md), and [LICENSE](LICENSE).
