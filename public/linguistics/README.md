# tqr-domain-linguistics

[![Version: 2.3.0](https://img.shields.io/badge/version-2.3.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1.1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**`tqr-domain-linguistics`** supplies a 100% English public `harness-pack/v1` domain pack for prose governance. It enforces Controlled Natural Language (CNL and ASD-STE100) sentence length and active voice, deterministic orthography checks, and Markov bigram terminology-drift detection.

## The Problem

Terminology drifts silently across multi-repo teams while spelling mistakes and curly punctuation break automated parsers. This pack prevents corpus decay, because it checks orthography rules, enforces short active sentences, and quantifies bigram transition drift across CLI, MCP, and HTTP interfaces.

## Quickstart

Run the zero-mutation quickstart demo or invoke the mounted `orthography` CLI subcommand:

```bash
python3 examples/01_quickstart_demo.py
tqr orthography check --text "Verify clean ASCII prose before release." --json
tqr orthography cnl --text "Keep each sentence short and active." --json
tqr orthography drift --json
```

If you launch the OS Workbench on `<bind_host>:8010/os`, inspect `/api/v1/packs/linguistics/status` to confirm live dynamic mounting.

## Key Capabilities

### Core Capabilities

1. **CNL and ASD-STE100 Checker (`check_cnl_ste100`):** Enforces configurable maximum sentence word counts (default `20` words) and pinpoints English passive constructions with line numbers.
2. **Orthography and Typography Engine (`check_orthography_and_typography`):** Flags duplicate adjacent words (`ORTHO-001`), double spaces (`ORTHO-002`), and unbalanced brackets (`ORTHO-003`). It also catches non-ASCII em-dashes or curly quotes (`ORTHO-004`), spelling deviations (`ORTHO-005`), and missing punctuation spacing (`ORTHO-006`).
3. **Markov Terminology-Drift Detector (`detect_markov_terminology_drift`):** Computes first-order bigram Jensen-Shannon divergence and L1 distance between baseline and target texts, listing the top drifted transitions.

### Pack Surfaces and Hooks

| Hook | Surface | Contract |
| :--- | :--- | :--- |
| `register_cli_commands` | `tqr` CLI | `tqr orthography {check,cnl,drift} [--json]` |
| `register_mcp_tools` | JSON-RPC 2.0 MCP | `linguistics_check`, `linguistics_drift` |
| `register_fastapi_routers` | OS HTTP API | `/api/v1/packs/linguistics/{status,orthography,drift}` |
| `register_workbench_views` | OS Workbench | `pack-linguistics` (`#view=pack-linguistics`) |
| `register_palace_wings` | Knowledge Palace | Wing `linguistics`, tunnels `eloquence`, `okf` |

## When Not to Use

* **Non-English corpora or regional orthographies:** Keep this public pack strictly focused on 100% English ASCII technical documentation; mount a separate private pack for non-English language packs.
* **Statistical machine translation or neural parsing:** This pack executes fast deterministic stdlib checks with zero neural model weights.

## Docs & License

| Guide | Register | Scope |
| :--- | :--- | :--- |
| [Onboarding and Quickstart](docs/ONBOARDING_AND_QUICKSTART.md) | Tutorial | Five-minute setup, CLI checks, and drift demo |
| [Configuration](docs/CONFIGURATION.md) | Reference | `pack.toml`, `factory.yaml`, and discovery rules |
| [Specification](docs/SPECIFICATION.md) | Reference | Orthography rules, CNL bounds, Markov math, CLI/MCP/HTTP |
| [Usage and Examples](docs/USAGE_AND_EXAMPLES.md) | How-To | CLI, Python, MCP, and FastAPI recipes |
| [Troubleshooting and Debugging](docs/TROUBLESHOOTING_AND_DEBUGGING.md) | How-To | Resolving orthography alerts, drift thresholds, and errors |

See [SKILL.md](SKILL.md), [ccm/README.md](ccm/README.md), [CHANGELOG.md](CHANGELOG.md), and [LICENSE](LICENSE) for full contracts.
