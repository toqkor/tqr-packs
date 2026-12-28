# tqr-domain-directives

[![Version: 2.5.0](https://img.shields.io/badge/version-2.5.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1.1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Runtime Deps: 0](https://img.shields.io/badge/dependencies-0%20(stdlib)-orange.svg)](pyproject.toml)

**`tqr-domain-directives`** ships a public `harness-pack/v1.1` domain pack defining a `240`-entry typed single-word uppercase control directive lexicon, a collision-proof `@@TOKEN key=val` wire codec, and an `80`-entry bidirectional Agent-Harness-Script phrasebook.

## The Problem

Verbose natural-language tool logs and prose status messages waste agent context windows and create parsing ambiguity on `stdout`/`stderr`. This pack replaces prose chatter with concise uppercase command verbs, verdicts, states, and gates validated against `11` scalar types and finite-state reply contracts.

## Quickstart

```bash
# 1. Run the zero-mutation quickstart demo
python3 examples/01_quickstart_demo.py

# 2. Execute unit and bare-core integration suites
python3 -m unittest discover -s tests -v

# 3. Verify dynamic discovery from tqr-core
tqr directives stats --json
```

### Minimal Python Example

```python
from tqr_domain_directives import decode_frame, encode_frame, search_phrasebook, transduce_prose

frame = encode_frame("PASS", {"target": "tests/", "count": 64, "ms": 180})
decoded = decode_frame(frame)
compressed = transduce_prose("All 64 tests under tests/ passed in 180 ms with zero errors.")
idioms = search_phrasebook("drift", scenario="drift_and_heal", limit=3)
print(frame, decoded["valid"], compressed["token_savings_pct"], idioms["count"])
```

## Key Capabilities

### Architecture and Capabilities

```text
  tqr-core PackRegistry (harness-pack/v1.1)
        |
        +--> tqr_domain_directives.plugin:DirectivesPackPlugin
               |-- CLI:       tqr directives {stats,lookup,list,encode,decode,transduce,phrasebook,verify,prompt,verbwire-run,verbwire-spill,verbwire-slice}
               |-- MCP Tools: directives_lookup, directives_transduce, directives_phrasebook, directives_verbwire
               |-- Codec:     register_context_codecs() -> control-directives-v1 (.dirc)
               |-- FastAPI:   /api/v1/packs/directives/{status,lexicon,phrasebook,transduce,verify,verbwire/spill,verbwire/slice}
               |-- Workbench: #view=pack-directives
               |-- Palace:    wing directives -> 6 tunnels [commands, coding, linguistics, okf, software_factory, evals_governance]
               |-- Assets:    skills/{directives,directives-phrasebook,verbwire-stdio}/SKILL.md + rules/directives-governance.md
               |-- Factory:   factory.yaml + workflows/directives_flow.yaml
```

### Runtime Surfaces

| Surface | Identifier | Behavior |
| :--- | :--- | :--- |
| **Lexicon Engine** | `directives_lookup` | Queries `240` typed directives across `12` categories (`90.8%` single-word) |
| **Wire Transducer** | `directives_transduce` | Encodes, decodes, extracts, spills, slices, normalizes, and verifies `@@TOKEN` streams |
| **Phrasebook** | `directives_phrasebook` | Maps `80` verbose operational intents across `10` scenarios into `@@TOKEN` frames |
| **VerbWire Stdio** | `directives_verbwire` | Wraps subprocess `stdout`/`stderr` into typed `@@TOKEN` frames + atomic SHA-256 CAS `SPILL`/`SLICE` |
| **Context Codec** | `control-directives-v1` | Mounts dynamically on `tqr-core` `PackGateway` (`gateway_codecs`) |
| **REST Routes** | `/api/v1/packs/directives/*` | Serves status, lexicon, phrasebook, transduce, and dialogue verify endpoints |
| **Workbench Tab** | `pack-directives` | Displays live pack status inside `<Display Name> OS` at `<bind_host>:8010/os` |

## When NOT to Use

* **Human essays or editorial documentation:** Write plain natural language via `tqr-domain-eloquence` when humans read long-form narratives.
* **Binary high-frequency IPC:** Use length-prefixed binary frames when sub-microsecond serialization speed matters more than plain-ASCII terminal inspection.
* **POSIX OS signal delivery:** Use the standard `signal` module for kernel interrupts (`SIGINT`, `SIGTERM`); this pack governs text-stream agent directives.

## Docs & License

- [Onboarding and Quickstart](docs/ONBOARDING_AND_QUICKSTART.md)
- [Configuration](docs/CONFIGURATION.md)
- [Normative Specification](docs/SPECIFICATION.md)
- [Usage and Examples](docs/USAGE_AND_EXAMPLES.md)
- [Troubleshooting and Debugging](docs/TROUBLESHOOTING_AND_DEBUGGING.md)
