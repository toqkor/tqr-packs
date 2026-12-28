# battery-triad-protocols

[![Version: 2.3.0](https://img.shields.io/badge/version-2.3.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Runtime Deps: 0 (stdlib)](https://img.shields.io/badge/dependencies-0%20(stdlib)-10b981.svg)](pyproject.toml)

**`battery-triad-protocols`** packages pure-stdlib helpers for three deterministic harness governance formats. It supports QUIPU SHA-256 hash-chained receipts, ContextCodec specification headers, and QLOOM Kahn DAG plus Bernstein write-set weaves.

## The Problem

Distributed AI workflows fail silently when artifacts drift, specs break syntax, or parallel workers overwrite shared files. This starter battery closes all three gaps with deterministic checks. It seals and verifies SHA-256 hash chains in constant time and validates `@ContextCodec` headers and `P:Q:B(D,M)->E` quadruplets. It also verifies DAG acyclicity, checks wave write-set disjointness, and exposes `battery_triad_check` over MCP.

## Quickstart

`tqr-core` discovers `battery-triad-protocols` automatically from `~/src/tqr/tqr-packs/batteries/battery-triad-protocols/` via `pack.toml`.

```bash
# 1. Run the zero-mutation stdlib fixture directly from checkout
PYTHONPATH=src python3 examples/01_minimal_fixture.py

# 2. Run the battery test suite
PYTHONPATH=src pytest -q tests

# 3. Verify battery discovery and MCP registration through tqr-core
tqr battery list
tqr-mcp --list-tools
```

## Key Capabilities

### Configuration Keys (`pack.toml`)

| Key | Value | Purpose |
| :--- | :--- | :--- |
| `pack_protocol` | `harness-pack/v1` | Declares brand-neutral wire compatibility |
| `name` | `battery-triad-protocols` | Registers the canonical starter battery identifier |
| `tier` | `battery` | Marks this package as a public-safe starter module |
| `entry_module` | `tqr_battery_triad_protocols.plugin:BatteryTriadProtocolsPlugin` | Points `PackRegistry.discover()` to the plugin class |
| `max_hook_chars` | `8000` | Caps emitted host assets and hook output length |

### `HarnessPackSpec` Contract Summary

| Hook Method | Contribution |
| :--- | :--- |
| `register_mcp_tools()` | Registers `battery_triad_check` for unified QUIPU 2.1, QLOOM 2.0, and Pluggable ContextCodec Gateway verification |
| `register_host_assets()` | Exposes `skills/battery-triad-protocols/SKILL.md` and `rules/battery-triad-protocols.md` (`<= 8000` chars) |
| `register_factory_lines()` | Registers `battery-triad-protocols-line` pointing to `factory.yaml` |

### Quick Example

```python
from tqr_battery_triad_protocols.plugin import (
    create_quipu_receipt,
    validate_context_codec_envelope,
    verify_quipu_chain,
)

rec = create_quipu_receipt("wave4-check", {"passed": True})
chain = verify_quipu_chain([rec])
spec = validate_context_codec_envelope("@codec id=generic-cnl version=1.0\nverify:gate:B(core,strict)->pass\n")
print(chain["valid"], spec["valid"])
```

Read [SKILL.md](SKILL.md) for agent operational rules and [docs/REFERENCE_AND_TROUBLESHOOTING.md](docs/REFERENCE_AND_TROUBLESHOOTING.md) for protocol formats and diagnostics. Check [CHANGELOG.md](CHANGELOG.md) for release notes.

## When NOT to Use

* **Public-key cryptographic identity or PKI certificates:** QUIPU SHA-256 chains detect payload tampering, not asymmetric key ownership; add Ed25519 or Sigstore signing when external non-repudiation matters.
* **Runtime distributed lock orchestration:** QLOOM verifies static plan waves before execution; pair it with filesystem locks or Git worktrees at runtime.
* **Custom domain ontologies:** Keep domain-specific symbolic lexicons inside external domain packs rather than this generic starter battery.

## Docs & License

MIT License. Read [LICENSE](LICENSE) and [CHANGELOG.md](CHANGELOG.md) for terms and release history.
