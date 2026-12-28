# tqr-domain-eloquence

[![Version: 2.3.0](https://img.shields.io/badge/version-2.3.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1.1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**`tqr-domain-eloquence`** supplies a public `harness-pack/v1.1` domain pack for deterministic prose auditing. It classifies Diataxis registers, detects passive voice, scans 21 anti-AI-slop rules, scores ASD-STE100 clarity, and emits SHA-256 QUIPU receipts.

## The Problem

Bloated AI prose hides concrete facts behind filler phrases and passive verbs. This pack scores every Markdown draft deterministically across CLI, MCP, and HTTP interfaces before release.

## Quickstart

Run the zero-mutation quickstart demo or invoke the mounted CLI command:

```bash
python3 examples/01_quickstart_demo.py
tqr eloquence audit --text "Run verification checks before publishing." --json
tqr eloquence ste100 --text "Open the manifest file." --json
```

If you launch the OS Workbench on `<bind_host>:8010/os`, inspect `/api/v1/packs/eloquence/status` to confirm live mounting.

## Key Capabilities

### Core Capabilities

1. **Diataxis Register Classifier (`classify_diataxis_register`):** Assigns drafts to `tutorial`, `howto`, `reference`, or `explanation` using signal counts and confidence scores.
2. **Williams Cohesion and Passive Detector (`analyze_williams_cohesion_and_passive`):** Measures adjacent-sentence topic overlap and pinpoints passive verbs with exact line numbers.
3. **21-Category Anti-AI-Slop Linter (`lint_anti_slop_21`):** Scans prose against 21 explicit slop patterns and counts em-dashes deterministically.
4. **ASD-STE100 Clarity Scorer (`score_ste100_clarity`):** Enforces procedural (`<= 20` words) and descriptive (`<= 25` words) sentence bounds with plain verbs.
5. **SHA-256 QUIPU Receipt Emitter (`emit_quipu_receipt`):** Seals every audit payload into a reproducible `quipu-<12hex>` digest for release verification.

### Pack Surfaces and Hooks

| Hook | Surface | Contract |
| :--- | :--- | :--- |
| `register_cli_commands` | `tqr` CLI | `tqr eloquence {audit,ste100} [--json]` |
| `register_mcp_tools` | JSON-RPC 2.0 MCP | `eloquence_audit`, `eloquence_ste100` |
| `register_fastapi_routers` | OS HTTP API | `/api/v1/packs/eloquence/{status,audit,ste100}` |
| `register_workbench_views` | OS Workbench | `pack-eloquence` (`#view=pack-eloquence`) |
| `register_palace_wings` | Knowledge Palace | Wing `eloquence`, tunnels `decision_making`, `linguistics` |

## When Not to Use

* **Creative fiction or poetry:** Controlled technical prose rules penalize decorative flourishes. Skip ASD-STE100 limits for literary writing.
* **Binary or non-English datasets:** This public pack audits 7-bit ASCII and UTF-8 English technical Markdown files only.

## Docs & License

| Guide | Topic | Scope |
| :--- | :--- | :--- |
| [Onboarding and Quickstart](docs/ONBOARDING_AND_QUICKSTART.md) | Tutorial | Five-minute setup, CLI audit, and demo execution |
| [Configuration](docs/CONFIGURATION.md) | Reference | `pack.toml`, `factory.yaml`, and workflow metadata |
| [Specification](docs/SPECIFICATION.md) | Reference | Scoring rules, 21 slop categories, CLI/MCP/HTTP contracts |
| [Usage and Examples](docs/USAGE_AND_EXAMPLES.md) | How-To | CLI, Python, MCP, and FastAPI recipes |
| [Troubleshooting and Debugging](docs/TROUBLESHOOTING_AND_DEBUGGING.md) | How-To | Resolving low scores, passive voice, and discovery errors |

Read [SKILL.md](SKILL.md), [ccm/README.md](ccm/README.md), [CHANGELOG.md](CHANGELOG.md), and [LICENSE](LICENSE) for governance contracts.
