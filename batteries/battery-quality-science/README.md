# battery-quality-science

[![Version: 2.6.0](https://img.shields.io/badge/version-2.6.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Runtime Deps: 0 (stdlib)](https://img.shields.io/badge/dependencies-0%20(stdlib)-10b981.svg)](pyproject.toml)

**`battery-quality-science`** adds deterministic Statistical Process Control (`Cp`/`Cpk`), AIAG-VDA FMEA Action Priority scoring, and Popperian falsifiability (`SCI-R001`) checks to any `tqr-core` harness.

## The Problem

Engineering claims often drift into hand-waving when teams skip quantitative tolerances or unfalsifiable predictions. This starter battery brings industrial quality control and scientific hygiene into agent workflows with zero third-party packages. It computes exact `Cp` and `Cpk` capability indices and classifies FMEA failure modes into `HIGH`, `MEDIUM`, or `LOW` action priority. It also audits hypotheses against `SCI-R001` falsifiability criteria and exposes `battery_quality_science_check` over MCP.

## Quickstart

`tqr-core` discovers `battery-quality-science` automatically from `~/src/tqr/tqr-packs/batteries/battery-quality-science/` via `pack.toml`.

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
| `name` | `battery-quality-science` | Registers the canonical starter battery identifier |
| `tier` | `battery` | Marks this package as a public-safe starter module |
| `entry_module` | `tqr_battery_quality_science.plugin:BatteryQualitySciencePlugin` | Points `PackRegistry.discover()` to the plugin class |
| `max_hook_chars` | `8000` | Caps emitted host assets and hook output length |

### `HarnessPackSpec` Contract Summary

| Hook Method | Contribution |
| :--- | :--- |
| `register_mcp_tools()` | Registers `battery_quality_science_check` for SPC capability, FMEA priority, and `SCI-R001` checks |
| `register_host_assets()` | Exposes `skills/battery-quality-science/SKILL.md` and `rules/battery-quality-science.md` (`<= 8000` chars) |
| `register_factory_lines()` | Registers `battery-quality-science-line` pointing to `factory.yaml` |

### Quick Example

```python
from tqr_battery_quality_science.plugin import (
    check_popperian_falsifiability,
    compute_spc_capability,
    evaluate_fmea_action_priority,
)

spc = compute_spc_capability([9.9, 10.0, 10.1, 10.0, 9.95, 10.05], lsl=9.5, usl=10.5)
fmea = evaluate_fmea_action_priority(severity=8, occurrence=5, detection=6)
sci = check_popperian_falsifiability(
    {
        "hypothesis": "Caching AST parses cuts cold scan latency by at least 30 percent.",
        "metric": "p95 scan latency in milliseconds",
        "falsification_criterion": "p95 latency improves by less than 30 percent across 50 runs.",
        "test_procedure": "Benchmark cold vs warm runs on identical repository fixtures.",
    }
)
print(spc["tier"], fmea["action_priority"], sci["falsifiable"])
```

Read [SKILL.md](SKILL.md) for agent operational rules and [docs/REFERENCE_AND_TROUBLESHOOTING.md](docs/REFERENCE_AND_TROUBLESHOOTING.md) for exact formulas and troubleshooting. Check [CHANGELOG.md](CHANGELOG.md) for release notes.

## When NOT to Use

* **Non-normal or heavy-tailed telemetry without transformation:** Standard `Cp` and `Cpk` assume approximate normality and statistical stability. Inspect control charts or percentile capability (`Pp`/`Ppk`) for skewed latency distributions.
* **Formal ISO 9001 or clinical regulatory certification:** Pair these starter primitives with full audit-trail domain packs when certifying regulated manufacturing lines.
* **Large-scale Bayesian inference or Monte Carlo simulation:** Use specialized numerical libraries outside this pure-stdlib starter battery for multi-million-sample experiments.

## Docs & License

MIT License. Read [LICENSE](LICENSE) and [CHANGELOG.md](CHANGELOG.md) for terms and release history.
