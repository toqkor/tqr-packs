# tqr-domain-commands

[![Version: 2.6.0](https://img.shields.io/badge/version-2.6.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1.1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Runtime Deps: 0](https://img.shields.io/badge/dependencies-0%20(stdlib)-orange.svg)](pyproject.toml)

**`tqr-domain-commands`** ships a public `harness-pack/v1` domain pack for safe command execution. It curates deterministic CLI and MCP command recipes, checks prefix-matchable approval shapes, and injects 17 unsafe shell quarantine rules into `tqr-core`'s Gate-0 engine.

## The Problem

Ad-hoc terminal commands trigger preventable failures, approval friction, and security hazards such as destructive Git resets, remote script pipes, or world-writable permissions. This pack removes guesswork because it recommends verified recipes first and blocks all 17 hazardous patterns deterministically before execution.

## Quickstart

```bash
# 1. Run the zero-mutation quickstart demo
python3 examples/01_quickstart_demo.py

# 2. Execute unit, Gate-0 hook, MCP, and ASGI tests
pytest -q tests/test_pack.py

# 3. Verify dynamic discovery from tqr-core
tqr pack list --json

# 4. Run prefix-matchable mode-scoped task briefs (no subshell or env wrappers)
tqr-agy -m plan "Audit auth boundary before editing"
tqr prompt -m implement "Add regression test for token expiry"
```

### Mode-Scoped Launcher Shapes

Keep launcher calls prefix-matchable so command approval policies match the binary and subcommand cleanly:

* `tqr-agy -m <mode>` (`plan`, `implement`, `research`, `review`, `release`, `auto`) starts a scoped Antigravity session with bounded posture directives and per-session `TQR_SESSION_SCOPE`.
* `tqr prompt -m <mode>` compiles the mode-scoped task brief deterministically without mutating repository files.

### Minimal Python Example

```python
from tqr_domain_commands import advise_commands, check_prefix_matchable, check_quarantine_patterns

recipes = advise_commands("audit firewall", limit=2)
prefix = check_prefix_matchable("pytest -q tests")
verdict = check_quarantine_patterns("git reset --hard HEAD")
print(recipes[0]["command"], prefix["prefix_matchable"], verdict["passed"])
```

## Key Capabilities

### Architecture and Capabilities

```text
  tqr-core PackRegistry (harness-pack/v1)
        |
        +--> tqr_domain_commands.plugin:CommandsPackPlugin
               |-- Gate-0 Hook: register_gate0_rules() -> 17 regex quarantine dicts
               |-- MCP Tools:   commands_advise, commands_quarantine_check
               |-- FastAPI:     /api/v1/packs/commands/{status,atlas}
               |-- Workbench:   #view=pack-commands
               |-- Palace:      wing commands -> tunnels [coding, software_factory]
               |-- Assets:      skills/commands/SKILL.md + rules/commands-governance.md
               |-- Factory:     factory.yaml + workflows/commands_flow.yaml
```

### Runtime Surfaces

| Surface | Identifier | Behavior |
| :--- | :--- | :--- |
| **Gate-0 Hook** | `register_gate0_rules()` | Supplies 17 linear-time quarantine regex rules (`CMD_Q01`..`CMD_Q17`) |
| **Advisor Tool** | `commands_advise` | Ranks verified CLI and MCP recipes for a query |
| **Screener Tool** | `commands_quarantine_check` | Checks commands against all 17 rules and prefix hazards |

### HTTP and Control-Plane Surfaces

| Surface | Identifier | Behavior |
| :--- | :--- | :--- |
| **REST Routes** | `/api/v1/packs/commands/{status,atlas}` | Serves pack status, rule totals, and filtered atlas entries |
| **Workbench Tab** | `pack-commands` (`#view=pack-commands`) | Displays status inside `<Display Name> OS` at `<bind_host>:8010/os` |
| **Palace Wing** | `commands` | Exposes dynamic tunnels toward `coding` and `software_factory` |

## When NOT to Use

* **Operating-system sandboxing:** Combine these regex quarantine rules with container isolation, seccomp, and POSIX permissions rather than relying on text scanning alone.

* **Multi-file shell formatting:** Run `shfmt` and `shellcheck` on standalone POSIX scripts; this pack targets agent-invoked commands and Gate-0 hook screening.

* **Core microkernel changes:** Edit `tqr-core` directly when changing base Gate-0 engine code or the `8000`-char hook ceiling.

## Docs & License

### Tutorials and Configuration

| Guide | Quadrant | Scope |
| :--- | :--- | :--- |
| [Onboarding & Quickstart](docs/ONBOARDING_AND_QUICKSTART.md) | Tutorial | Five-minute setup, demo, and live hook check |
| [Configuration Guide](docs/CONFIGURATION.md) | Reference | `pack.toml`, `factory.yaml`, and hook loading |
| [Usage & Examples](docs/USAGE_AND_EXAMPLES.md) | Cookbook | Python, `tqr-hook`, MCP JSON-RPC, and REST recipes |

### Specifications, Diagnostics, and Governance

| Guide | Quadrant | Scope |
| :--- | :--- | :--- |
| [Normative Specification](docs/SPECIFICATION.md) | Spec | All 17 quarantine rule IDs and prefix rules |
| [Troubleshooting](docs/TROUBLESHOOTING_AND_DEBUGGING.md) | How-To | Fixes for hook blocks, prefix hazards, and discovery |
| [CCM Router](ccm/README.md), [Skill](SKILL.md), [Changelog](CHANGELOG.md) | Governance | L1 cascade routing, agent instructions, release log |

MIT License. Read [LICENSE](LICENSE) for full terms.
