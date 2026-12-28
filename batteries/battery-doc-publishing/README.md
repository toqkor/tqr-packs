# battery-doc-publishing

[![Version: 2.3.0](https://img.shields.io/badge/version-2.3.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1.1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**`battery-doc-publishing`** provides a deterministic Diataxis register classifier, a dialectical ADR rubric checker, an ASD-STE100 active-voice prose linter, and the `battery_doc_publication_flow` workflow for `harness-pack/v1.1` packs.

## The Problem

Public technical docs lose clarity when tutorials mix with API tables or ADRs skip trade-offs. Drafts also lose clarity when authors keep passive constructions and filler phrases. This battery audits every Markdown file deterministically so teams catch register drift and prose defects before publication.

## Quickstart

Run the zero-mutation ADR audit example or enable the battery inside your workspace.

```bash
# Audit a sample ADR against Diataxis, ADR rubric, and ASD-STE100 rules
python3 examples/01_minimal_fixture.py

# Enable documentation gates and inspect registered workflows
tqr battery enable battery-doc-publishing
tqr-mcp --list-tools
```

Read [docs/REFERENCE_AND_TROUBLESHOOTING.md](docs/REFERENCE_AND_TROUBLESHOOTING.md) for rubric criteria and failure fixes, or inspect [SKILL.md](SKILL.md) for agent operating steps.

## Key Capabilities

### Configuration Keys

| Key | Type | Default | Role |
| :--- | :--- | :--- | :--- |
| `batteries.enabled` | `list[str]` | `["battery-doc-publishing"]` | Registers publication workflow and MCP tool |
| `pack.workflows_dir` | `str` | `"workflows"` | Locates `pack_doc_publication_flow.yaml` |
| `pack.max_hook_chars` | `int` | `8000` | Enforces the Gate-0 host asset ceiling |

### HarnessPackSpec Contract Summary

`DocPublishingBatteryPlugin` implements five `harness-pack/v1.1` hooks with zero third-party runtime dependencies.

| Hook | Export | Behavior |
| :--- | :--- | :--- |
| `register_workflows` | `battery_doc_publication_flow` | Registers 4-wave fail-closed doc publication formula |
| `register_mcp_tools` | `battery_doc_publish_check` | Runs Diataxis, ASD-STE100 prose, and ADR checks |
| `register_skill_chains` | `doc-publishing-*` | Exposes 3 documentation and editorial skill chains |
| `register_host_assets` | `skills/`, `rules/`, `workflows/` | Exposes host doc guidance under `8000` characters |
| `register_factory_lines` | `battery-doc-publishing-line` | Registers OFS `factory.yaml` production line |

### Quick Example

```python
from tqr_battery_doc_publishing import classify_diataxis_register, lint_technical_prose

reg = classify_diataxis_register("# API Specification\n\n| Key | Type |\n| :--- | :--- |\n")
lint = lint_technical_prose("Operators run pytest before tagging a release.")
assert reg["register"] == "reference" and lint["passed"] is True
```

## When NOT to Use

* **Creative fiction or personal narrative essays:** Skip ASD-STE100 procedural checks when expressive prose uses long sentences, passive phrasing, or decorative punctuation.

* **Binary office document conversion:** This battery audits UTF-8 Markdown text and YAML workflow contracts. Use dedicated converters for PDF or spreadsheet pipelines.

## Docs & License

MIT License. Read [LICENSE](LICENSE) for full terms.
