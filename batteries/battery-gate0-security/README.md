# battery-gate0-security

[![Version: 2.6.0](https://img.shields.io/badge/version-2.6.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Runtime Deps: 0 (stdlib)](https://img.shields.io/badge/dependencies-0%20(stdlib)-10b981.svg)](pyproject.toml)

**`battery-gate0-security`** extends `tqr-core` with Gate-0 pre-flight text rules, pure-stdlib Python AST security checks, and strict `<= 8000`-character hook budget enforcement.

## The Problem

AI coding agents occasionally emit dynamic code execution calls, unsafe subprocess invocations, or oversized hook payloads that break client terminals. This starter battery intercepts those hazards deterministically before tools run. It registers linear-time regex rules through `register_gate0_rules()`, inspects Python syntax trees without executing untrusted input, and exposes `battery_gate0_audit` over MCP.

## Quickstart

`tqr-core` loads `battery-gate0-security` dynamically from `~/src/tqr/tqr-packs/batteries/battery-gate0-security/` via `pack.toml` and wires its rules into `tqr-hook` and `gate0_check`.

```bash
# 1. Run the zero-mutation stdlib example directly from checkout
PYTHONPATH=src python3 examples/01_minimal_fixture.py

# 2. Run the battery test suite
PYTHONPATH=src pytest -q tests

# 3. Inspect discovered packs, dynamic Gate-0 rules, and MCP tools
tqr pack list
tqr-mcp --list-tools
```

## Key Capabilities

### Configuration Keys (`pack.toml`)

| Key | Value | Purpose |
| :--- | :--- | :--- |
| `pack_protocol` | `harness-pack/v1` | Declares brand-neutral wire compatibility |
| `name` | `battery-gate0-security` | Registers the canonical starter battery identifier |
| `tier` | `battery` | Marks this package as a public-safe starter module |
| `entry_module` | `tqr_battery_gate0_security.plugin:BatteryGate0SecurityPlugin` | Points `PackRegistry.discover()` to the plugin class |
| `max_hook_chars` | `8000` | Enforces the hard character cap on emitted hooks |

### `HarnessPackSpec` Contract Summary

| Hook Method | Contribution |
| :--- | :--- |
| `register_gate0_rules()` | Returns linear-time regex rule dicts guarding hook length and unsafe dynamic execution |
| `register_mcp_tools()` | Registers `battery_gate0_audit` for combined regex, AST, and hook-budget inspection |
| `register_host_assets()` | Exposes `skills/battery-gate0-security/SKILL.md` and `rules/battery-gate0-security.md` (`<= 8000` chars) |
| `register_factory_lines()` | Registers `battery-gate0-security-line` pointing to `factory.yaml` |

### Quick Example

```python
from tqr_battery_gate0_security.plugin import audit_text_and_ast, check_hook_budget

report = audit_text_and_ast("def add(a: int, b: int) -> int:\n    return a + b\n")
budget = check_hook_budget('{"decision":"allow"}', max_chars=8000)
print(report["passed"], budget["within_budget"])
```

Read [SKILL.md](SKILL.md) for agent operational rules and [docs/REFERENCE_AND_TROUBLESHOOTING.md](docs/REFERENCE_AND_TROUBLESHOOTING.md) for rule definitions and troubleshooting. Check [CHANGELOG.md](CHANGELOG.md) for release notes.

## When NOT to Use

* **Full network intrusion detection or runtime sandboxing:** Static text and AST checks complement OS containers and firewall rules rather than replacing kernel isolation.
* **Binary vulnerability scanning (ELF, Mach-O, or container layers):** Pair this Python stdlib scanner with dedicated SBOM and CVE tools for compiled dependencies.
* **Domain-specific secret classifications:** Store proprietary key prefixes inside local quarantined packs rather than this public-safe starter battery.

## Docs & License

MIT License. Read [LICENSE](LICENSE) and [CHANGELOG.md](CHANGELOG.md) for terms and release history.
