# battery-genesis-sdk

[![Version: 2.6.0](https://img.shields.io/badge/version-2.6.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**`battery-genesis-sdk`** delivers zero-mutation `harness-pack/v1` manifest scaffolding previews and clean-room conformance pre-checks before pack authors write files or compile federated pack genomes.

## The Problem

New packs often fail publication firewalls because module names violate `CLEAN-002`, private tiers leave `allow_public_release` active, or hook ceilings exceed `8000` characters. This starter battery generates compliant manifest previews in memory and validates candidate `pack.toml` dictionaries before a single file lands on disk.

## Quickstart

Run the zero-mutation preview fixture or call `battery_genesis_scaffold_preview` through `tqr-mcp`.

```bash
# Preview a compliant harness-pack/v1 scaffold with zero disk writes
python3 examples/01_minimal_fixture.py

# Enable the genesis SDK battery in a TQR workspace
tqr battery enable battery-genesis-sdk
tqr-mcp --list-tools
```

Read [docs/REFERENCE_AND_TROUBLESHOOTING.md](docs/REFERENCE_AND_TROUBLESHOOTING.md) for conformance rules and fixes, or inspect [SKILL.md](SKILL.md) for agent steps.

## Key Capabilities

### Configuration Keys

| Key | Type | Default | Role |
| :--- | :--- | :--- | :--- |
| `batteries.enabled` | `list[str]` | `["battery-genesis-sdk"]` | Exposes `battery_genesis_scaffold_preview` in MCP |
| `pack.max_hook_chars` | `int` | `8000` | Enforces maximum host asset and hook length |
| `identity.slug` | `str` | `"tqr"` | Controls default brand prefix inside scaffold previews |

### HarnessPackSpec Contract Summary

`GenesisSdkBatteryPlugin` implements two `harness-pack/v1` hooks using Python standard library modules only.

| Hook | Export | Behavior |
| :--- | :--- | :--- |
| `register_mcp_tools` | `battery_genesis_scaffold_preview` | Emits dry-run pack manifests or checks `pack.toml` dicts |
| `register_host_assets` | `skills/`, `rules/` | Registers host skill and rule guidance under `8000` chars |

### Quick Example

```python
from tqr_battery_genesis_sdk import scaffold_pack_preview

preview = scaffold_pack_preview("telemetry-audit", tier="public", version="1.0.0")
assert preview["conformance"]["valid"] is True
assert preview["mutated_disk"] is False
```

## When NOT to Use

* **Compiling the core genome blueprints directly:** Run `tqr-genesis/scripts/compile_genome.py` for full AST extraction and drift checks. This battery focuses on pre-flight pack scaffolding and manifest conformance.

* **Writing production files silently without review:** `scaffold_pack_preview()` returns strings in memory with `mutated_disk = false` so operators inspect diffs before writing repositories.

## Docs & License

MIT License. Read [LICENSE](LICENSE) for full terms.
