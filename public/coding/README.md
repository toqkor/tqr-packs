# tqr-domain-coding

[![Version: 2.3.0](https://img.shields.io/badge/version-2.3.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1.1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Runtime Deps: 0](https://img.shields.io/badge/dependencies-0%20(stdlib)-orange.svg)](pyproject.toml)

**`tqr-domain-coding`** ships a public `harness-pack/v1` domain pack for static code quality analysis. It measures Python and Rust AST complexity, computes exact CRAP risk scores, guards refactoring signatures, and mounts the `cs-lexicon` CLI subcommand dynamically onto `tqr-core`.

This pack stops code decay early by parsing Python ASTs and Rust source blocks locally with zero external runtime dependencies. It highlights defensive smells and pairs diagnostics with a curated computer science lexicon.

---

## When NOT to Use

* **Compiler type or borrow checks:** Pair this pack with `mypy --strict` and `cargo clippy` for complete static type and lifetime verification.

* **Live CPU or memory profiling:** Run `cProfile`, `py-spy`, or `perf` when measuring production latency and heap allocations.

* **Automatic source formatting:** Run `ruff format` or `rustfmt` for formatting changes; this pack performs read-only analysis only.

---

## Architecture and Capabilities

```text
  tqr-core PackRegistry (harness-pack/v1)
        |
        +--> tqr_domain_coding.plugin:CodingPackPlugin
               |-- CLI Command: tqr cs-lexicon {lookup,list} [--json]
               |-- MCP Tools:   coding_cs_lexicon, coding_ast_metrics
               |-- FastAPI:     /api/v1/packs/coding/{status,diagnostics,lexicon}
               |-- Workbench:   #view=pack-coding
               |-- Palace:      wing coding -> tunnels [commands, quality]
               |-- Assets:      skills/coding/SKILL.md + rules/coding-governance.md
               |-- Factory:     factory.yaml + workflows/coding_flow.yaml
```

### Runtime Surfaces

| Surface | Identifier | Behavior |
| :--- | :--- | :--- |
| **CLI Command** | `tqr cs-lexicon {lookup,list} [--json]` | Resolves or lists curated CS and defensive invariants |
| **Lexicon Tool** | `coding_cs_lexicon` | Queries clean-code and architecture entries over MCP |
| **Metrics Tool** | `coding_ast_metrics` | Scores Python/Rust complexity, CRAP risk, and refactor diffs |

### HTTP and Control-Plane Surfaces

| Surface | Identifier | Behavior |
| :--- | :--- | :--- |
| **REST Routes** | `/api/v1/packs/coding/{status,diagnostics,lexicon}` | Serves pack health, live diagnostics, and lexicon lookups |
| **Workbench Tab** | `pack-coding` (`#view=pack-coding`) | Displays status inside `<Display Name> OS` at `<bind_host>:8010/os` |
| **Palace Wing** | `coding` | Exposes dynamic tunnels toward `commands` and `quality` |

---

## Quickstart in 60 Seconds

```bash
# 1. Run the zero-mutation quickstart demo
python3 examples/01_quickstart_demo.py

# 2. Execute unit, CLI, MCP, and ASGI tests
pytest -q tests/test_pack.py

# 3. Query the mounted CLI subcommand through tqr-core
tqr cs-lexicon lookup crap --json
tqr cs-lexicon list --json
```

### Minimal Python Example

```python
from tqr_domain_coding import analyze_python_source, lookup_lexicon_term

report = analyze_python_source(
    "def double_positive(n: int) -> int:\n    return n * 2 if n > 0 else 0\n",
    coverage_map={"double_positive": 1.0},
)
entry = lookup_lexicon_term("crap")
print(report["max_crap_score"], entry["term"] if entry else None)
```

---

## Documentation Navigation

### Tutorials and Configuration

| Guide | Quadrant | Scope |
| :--- | :--- | :--- |
| [Onboarding & Quickstart](docs/ONBOARDING_AND_QUICKSTART.md) | Tutorial | Setup, CLI mounting, and first AST scan |
| [Configuration Guide](docs/CONFIGURATION.md) | Reference | `pack.toml`, `factory.yaml`, and entry points |
| [Usage & Examples](docs/USAGE_AND_EXAMPLES.md) | Cookbook | CLI, Python, MCP JSON-RPC, and REST recipes |

### Specifications, Diagnostics, and Governance

| Guide | Quadrant | Scope |
| :--- | :--- | :--- |
| [Normative Specification](docs/SPECIFICATION.md) | Spec | CRAP formula, smell rules, and refactor contracts |
| [Troubleshooting](docs/TROUBLESHOOTING_AND_DEBUGGING.md) | How-To | Fixes for CLI mounts, parse errors, and CRAP alerts |
| [CCM Router](ccm/README.md), [Skill](SKILL.md), [Changelog](CHANGELOG.md) | Governance | L1 cascade routing, agent instructions, release log |

---

## License

MIT License. Read [LICENSE](LICENSE) for full terms.
