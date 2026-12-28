# battery-coding-tdd

[![Version: 2.5.0](https://img.shields.io/badge/version-2.5.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Runtime Deps: 0 (stdlib)](https://img.shields.io/badge/dependencies-0%20(stdlib)-10b981.svg)](pyproject.toml)

**`battery-coding-tdd`** enforces Plan-Gated Classic TDD (`Red -> Green -> Refactor`), measures Python AST cyclomatic complexity and function length, and audits defensive Python and Rust engineering rules.

## The Problem

Untested agent edits accumulate hidden branches and brittle error paths rapidly. This starter battery catches structural decay on every iteration. It verifies chronological TDD ledgers and scores McCabe complexity and line ceilings via stdlib `ast`. It also checks Rust crates for `#![forbid(unsafe_code)]` and panic traps, exposing `battery_tdd_check` over MCP with zero external dependencies.

## Quickstart

`tqr-core` discovers `battery-coding-tdd` automatically from `~/src/tqr/tqr-packs/batteries/battery-coding-tdd/` through `pack.toml`.

```bash
# 1. Run the zero-mutation stdlib fixture directly from checkout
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
| `name` | `battery-coding-tdd` | Registers the canonical starter battery identifier |
| `tier` | `battery` | Marks this package as a public-safe starter module |
| `entry_module` | `tqr_battery_coding_tdd.plugin:BatteryCodingTddPlugin` | Points `PackRegistry.discover()` to the plugin class |
| `max_hook_chars` | `8000` | Caps emitted host assets and hook output length |

### `HarnessPackSpec` Contract Summary

| Hook Method | Contribution |
| :--- | :--- |
| `register_mcp_tools()` | Registers `battery_tdd_check` for TDD ledgers, Python AST complexity, and Rust safety checks |
| `register_host_assets()` | Exposes `skills/battery-coding-tdd/SKILL.md` and `rules/battery-coding-tdd.md` (`<= 8000` chars) |
| `register_factory_lines()` | Registers `battery-coding-tdd-line` pointing to `factory.yaml` |

### Quick Example

```python
from tqr_battery_coding_tdd.plugin import analyze_python_ast_metrics, validate_tdd_ledger

ledger = validate_tdd_ledger(
    [
        {"phase": "red", "tests_passed": False, "exit_code": 1},
        {"phase": "green", "tests_passed": True, "exit_code": 0},
        {"phase": "refactor", "tests_passed": True, "exit_code": 0},
    ]
)
ast_report = analyze_python_ast_metrics("def add(a: int, b: int) -> int:\n    return a + b\n")
print(ledger["valid"], ledger["completed_cycles"], ast_report["passed"])
```

Read [SKILL.md](SKILL.md) for agent operational rules and [docs/REFERENCE_AND_TROUBLESHOOTING.md](docs/REFERENCE_AND_TROUBLESHOOTING.md) for thresholds and diagnostics. See [CHANGELOG.md](CHANGELOG.md) for release history.

## When NOT to Use

* **Exploratory throwaway scripts or benchmarks:** Run quick spikes outside production branches before locking Classic TDD ledgers.
* **Full compiler-backed Rust static analysis:** Pair this lightweight text check with `cargo clippy -- -D warnings` and `cargo test` in CI pipelines.
* **Domain-specific code generators or custom lexicons:** Author specialized language toolpacks inside a public domain pack instead of this generic starter battery.

## Docs & License

MIT License. Read [LICENSE](LICENSE) and [CHANGELOG.md](CHANGELOG.md) for terms and release history.
