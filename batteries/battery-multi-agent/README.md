# battery-multi-agent

[![Version: 2.6.0](https://img.shields.io/badge/version-2.6.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Runtime Deps: 0 (stdlib)](https://img.shields.io/badge/dependencies-0%20(stdlib)-10b981.svg)](pyproject.toml)

**`battery-multi-agent`** guards concurrent subagent waves with Bernstein write-set conflict detection and handoff-tax auditing. It also enforces Conway role boundaries, strict `author != verifier` separation, and deterministic YAML handoff summary contracts.

## The Problem

Parallel agent swarms corrupt repositories quickly when two workers edit overlapping directories or when a builder approves its own patch. Sequential role silos also waste context and latency across unnecessary handoffs. This starter battery prevents those failure modes deterministically. It checks POSIX path prefixes across wave assignments and audits cross-wave handoff tax and `CONWAY_VIRTUAL_EMPLOYEE_HANDOFF` anti-patterns (`audit_handoff_topology`). It blocks self-approval in single-verifier and multi-reviewer rosters and parses YAML summary contracts via pure Python stdlib. It also exposes `battery_multi_agent_check` and `team_fleet` over MCP, FastAPI, and CLI.

## Quickstart

`tqr-core` discovers `battery-multi-agent` automatically from `~/src/tqr/tqr-packs/batteries/battery-multi-agent/` via `pack.toml`.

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
| `name` | `battery-multi-agent` | Registers the canonical starter battery identifier |
| `tier` | `battery` | Marks this package as a public-safe starter module |
| `entry_module` | `tqr_battery_multi_agent.plugin:BatteryMultiAgentPlugin` | Points `PackRegistry.discover()` to the plugin class |
| `max_hook_chars` | `8000` | Caps emitted host assets and hook output length |

### `HarnessPackSpec` Contract Summary

| Hook Method | Contribution |
| :--- | :--- |
| `register_mcp_tools()` | Registers `battery_multi_agent_check` (write-set conflicts, `author != verifier`, YAML summaries, `handoff_steps`) and `team_fleet` |
| `register_host_assets()` | Exposes `skills/battery-multi-agent/SKILL.md`, 4 conditional rules, and 54 specialist agent personas (`<= 8000` chars) |
| `register_fastapi_routers()` | Exposes Fleet Convoy/Pool/Task CRUD, `POST /topology/audit`, and `GET /fsm/verify` routes |
| `register_cli_commands()` | Exposes `team-fleet` (`teams`, `convoys`, `pools`, `patrol`, `audit-topology`, `verify-fsm`) |
| `register_factory_lines()` | Registers `battery-multi-agent-line` pointing to `factory.yaml` |

### Quick Example

```python
from tqr_battery_multi_agent.handoff_topology import audit_handoff_topology
from tqr_battery_multi_agent.plugin import (
    detect_write_set_conflicts,
    verify_author_verifier_separation,
)

conflicts = detect_write_set_conflicts(
    [
        {"agent": "builder-a", "wave": 1, "write_set": ["src/alpha/"], "read_set": ["docs/"]},
        {"agent": "builder-b", "wave": 1, "write_set": ["src/beta/"], "read_set": ["docs/"]},
    ]
)
sep = verify_author_verifier_separation("builder-a", "qa-verifier")
topo = audit_handoff_topology(
    [
        {"step_id": "a", "agent_id": "builder-a", "wave": 0, "write_set": ["src/alpha/"]},
        {"step_id": "b", "agent_id": "builder-b", "wave": 0, "write_set": ["src/beta/"]},
        {"step_id": "qa", "agent_id": "qa-verifier", "wave": 1, "read_only": True},
    ]
)
print(conflicts["disjoint"], sep["valid"], topo["recommended_mode"])
```

Read [SKILL.md](SKILL.md) for agent operational rules and [docs/REFERENCE_AND_TROUBLESHOOTING.md](docs/REFERENCE_AND_TROUBLESHOOTING.md) for schemas and troubleshooting. Check [CHANGELOG.md](CHANGELOG.md) for release notes.

## When NOT to Use

* **Single-agent sequential editing:** Skip wave conflict verification when one isolated worker modifies files in a single thread without concurrent peers.
* **Distributed network message brokering:** This battery validates coordination contracts and write scopes rather than running a persistent RPC queue or database broker.
* **Arbitrary nested YAML schemas:** The built-in parser targets compact flat and list-valued agent summary contracts; install `PyYAML` for deep anchor-based YAML configurations.

## Docs & License

MIT License. Read [LICENSE](LICENSE) and [CHANGELOG.md](CHANGELOG.md) for terms and release history.
