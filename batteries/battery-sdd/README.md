# battery-sdd

[![Version: 2.5.0](https://img.shields.io/badge/version-2.5.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Runtime Deps: 0 (stdlib)](https://img.shields.io/badge/dependencies-0%20(stdlib)-10b981.svg)](pyproject.toml)

**`battery-sdd`** equips any `tqr-core` harness with Spec-Driven Development (SDD) templates, deterministic ISO-29148 EARS acceptance criteria validation, and 5-ON/4-OFF change gating.

## The Problem

Ambiguous tickets force agents to guess requirements and churn code. This starter battery fixes that failure mode before anyone edits source files. It parses `WHEN/WHILE/IF ... THE SYSTEM SHALL ...` requirements, classifies change risk through 5-ON/4-OFF gates, and renders compact `spec.md`, `plan.md`, and `tasks.md` blueprints using zero external runtime dependencies.

## Quickstart

`tqr-core` discovers `battery-sdd` automatically from `~/src/tqr/tqr-packs/batteries/battery-sdd/` via `pack.toml`, or from PEP 621 entry points after editable installation.

```bash
# 1. Run the zero-mutation stdlib example directly from checkout
PYTHONPATH=src python3 examples/01_minimal_fixture.py

# 2. Run the battery test suite
PYTHONPATH=src pytest -q tests

# 3. Verify battery discovery and MCP exposure through tqr-core
tqr battery list
tqr-mcp --list-tools
```

## Key Capabilities

### Configuration Keys (`pack.toml`)

| Key | Value | Purpose |
| :--- | :--- | :--- |
| `pack_protocol` | `harness-pack/v1` | Declares brand-neutral wire compatibility |
| `name` | `battery-sdd` | Registers the canonical starter battery identifier |
| `tier` | `battery` | Marks this package as a public-safe starter module |
| `entry_module` | `tqr_battery_sdd.plugin:BatterySddPlugin` | Points `PackRegistry.discover()` to the plugin class |
| `max_hook_chars` | `8000` | Caps emitted host assets and hook output length |

### `HarnessPackSpec` Contract Summary

| Hook Method | Contribution |
| :--- | :--- |
| `register_mcp_tools()` | Registers `battery_sdd_validate_ears` for EARS linting, 5-ON/4-OFF gating, and template rendering |
| `register_host_assets()` | Exposes `skills/battery-sdd/SKILL.md` and `rules/battery-sdd.md` within `<= 8000` chars |
| `register_factory_lines()` | Registers `battery-sdd-line` pointing to `factory.yaml` |

### Quick Example

```python
from tqr_battery_sdd.plugin import evaluate_sdd_gate, validate_ears_criterion

check = validate_ears_criterion(
    "WHEN a pull request opens, THE SYSTEM SHALL validate every EARS requirement."
)
gate = evaluate_sdd_gate({"public_api_change": True})
print(check["valid"], check["pattern"], gate["sdd_required"])
```

Read [SKILL.md](SKILL.md) for agent operational rules and [docs/REFERENCE_AND_TROUBLESHOOTING.md](docs/REFERENCE_AND_TROUBLESHOOTING.md) for full schemas and diagnostics. Check [CHANGELOG.md](CHANGELOG.md) for release notes.

## When NOT to Use

* **One-line typo or formatting edits:** Skip full EARS drafting when a change triggers only the 4-OFF fast-track conditions (`typo_only`, `comment_only`, `format_only`, or `single_line_log`).
* **Formal theorem proving or model checking:** EARS syntax checks enforce clear software requirements, not temporal-logic proofs in TLA+ or Alloy.
* **Domain-proprietary regulatory workflows:** Keep domain-specific compliance schemas inside a dedicated domain pack instead of this generic starter battery.

## Docs & License

MIT License. Read [LICENSE](LICENSE) and [CHANGELOG.md](CHANGELOG.md) for terms and release history.
