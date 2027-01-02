# battery-factory-flows

[![Version: 2.6.0](https://img.shields.io/badge/version-2.6.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**`battery-factory-flows`** delivers a domain-agnostic Open Factory Spec (`ofs/v1`) validator, production line builder, and the 7-stage declarative MEOW/QLOOM `battery_factory_conveyor` workflow for `harness-pack/v1.1` repositories.

## The Problem

Parallel multi-agent pipelines corrupt working trees when two workers claim overlapping write sets or when judge scorers execute before deterministic tests pass. This starter battery validates `factory.yaml` contracts and registers reusable conveyor stages with zero domain coupling.

## Quickstart

Run the zero-mutation OFS validation fixture or enable `battery-factory-flows` inside your harness configuration.

```bash
# Validate factory.yaml and print line and workflow descriptors
python3 examples/01_minimal_fixture.py

# Enable factory flows and inspect MCP tools
tqr battery enable battery-factory-flows
tqr-mcp --list-tools
```

Read [docs/REFERENCE_AND_TROUBLESHOOTING.md](docs/REFERENCE_AND_TROUBLESHOOTING.md) for OFS schema checks and remediation playbooks, and [docs/FLEET_AND_FORMULA_ORCHESTRATION.md](docs/FLEET_AND_FORMULA_ORCHESTRATION.md) for Formula v2, Automation Orders, and Bounded Convergence. Inspect [SKILL.md](SKILL.md) for agent operating steps.

## Key Capabilities

### Configuration Keys

| Key | Type | Default | Role |
| :--- | :--- | :--- | :--- |
| `batteries.enabled` | `list[str]` | `["battery-factory-flows"]` | Registers factory lines, conveyor workflow, and MCP tool |
| `pack.workflows_dir` | `str` | `"workflows"` | Locates `harness_pack_conveyor.yaml` |
| `pack.max_hook_chars` | `int` | `8000` | Bounds host skill and rule file sizes |

### HarnessPackSpec Contract Summary

`FactoryFlowsBatteryPlugin` implements four `harness-pack/v1` hooks using pure stdlib with optional `pyyaml` parsing.

| Hook | Export | Behavior |
| :--- | :--- | :--- |
| `register_factory_lines` | `harness-pack-conveyor-line` | Exposes domain-agnostic `ofs/v1` line metadata |
| `register_workflows` | `battery_factory_conveyor` | Registers the 7-stage MEOW/QLOOM conveyor |
| `register_mcp_tools` | `battery_factory_ofs_check` | Validates `factory.yaml` YAML text or mapping payloads |
| `register_host_assets` | `skills/`, `rules/`, `workflows/` | Exposes host conveyor guidance under `8000` chars |

### Quick Example

```python
from pathlib import Path
from tqr_battery_factory_flows import validate_ofs_manifest

result = validate_ofs_manifest(Path("factory.yaml").read_text(encoding="utf-8"))
assert result["valid"] is True
assert result["bernstein_conflicts"] == []
```

## When NOT to Use

* **Single-agent scripts with zero pipeline stages:** Skip `ofs/v1` conveyor orchestration when one standalone utility needs no multi-stage workers, isolated contexts, or release scorers.

* **Hardcoding private repository rosters inside public starter packages:** Keep private fleet manifests in local quarantined directories instead of public starter batteries.

## Docs & License

MIT License. Read [LICENSE](LICENSE) for full terms.
