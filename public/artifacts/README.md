# tqr-domain-artifacts

[![Version: 2.3.0](https://img.shields.io/badge/version-2.3.0-blue.svg)](CHANGELOG.md)
[![Protocol: harness-pack/v1.1](https://img.shields.io/badge/protocol-harness--pack%2Fv1.1-10b981.svg)](pack.toml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Runtime Deps: 0](https://img.shields.io/badge/dependencies-0%20(stdlib)-orange.svg)](pyproject.toml)

**`tqr-domain-artifacts`** ships a public `harness-pack/v1` domain pack that validates Spec-Driven Development (SDD) epic bundles, enforces `author != verifier` provenance, and seals files into deterministic SHA-256 Merkle ledgers.

Engineering teams lose review velocity when specifications, plans, checklists, and walkthroughs drift apart across branches. This pack prevents silent drift because it verifies lifecycle stages, checks YAML provenance, and computes reproducible Merkle digests using only the Python standard library.

---

## When NOT to Use

* **Single-file scratch notes:** Skip bundle indexing when a short temporary note needs no lifecycle tracking or SHA-256 ledger receipt.

* **Binary media archives:** This pack reads UTF-8 text artifacts for hashing and metadata validation; store images, videos, or weights in object storage instead.

* **Core microkernel changes:** Edit `tqr-core` directly when updating Flat-XDG config schemas, `PackRegistry`, or base Gate-0 rules.

---

## Architecture and Capabilities

```text
  tqr-core PackRegistry (harness-pack/v1)
        |
        +--> tqr_domain_artifacts.plugin:ArtifactsPackPlugin
               |-- MCP Tool:   artifacts_inspect
               |-- FastAPI:    /api/v1/packs/artifacts/{status,validate}
               |-- Workbench:  #view=pack-artifacts
               |-- Palace:     wing artifacts -> tunnels [okf, software_factory]
               |-- Assets:     skills/artifacts/SKILL.md + rules/artifacts-governance.md
               |-- Factory:    factory.yaml + workflows/artifacts_flow.yaml
```

### Runtime Surfaces

| Surface | Identifier | Behavior |
| :--- | :--- | :--- |
| **MCP Tool** | `artifacts_inspect` | Validates inline bundles or directories and computes a Merkle ledger |
| **Status API** | `GET /api/v1/packs/artifacts/status` | Reports pack version, protocol, and supported stages |
| **Validate API** | `POST /api/v1/packs/artifacts/validate` | Checks bundle stages, provenance rules, and expected digests |

### Control-Plane Surfaces

| Surface | Identifier | Behavior |
| :--- | :--- | :--- |
| **Workbench Tab** | `pack-artifacts` (`#view=pack-artifacts`) | Displays status inside `<Display Name> OS` at `<bind_host>:8010/os` |
| **Palace Wing** | `artifacts` | Exposes dynamic tunnels toward `okf` and `software_factory` |
| **Factory & Flow** | `artifacts-line` / `artifacts_flow` | Declares `ofs/v1` gates and index-validate-seal workflow stages |

---

## Quickstart in 60 Seconds

Run the zero-mutation demo or link this pack dynamically into `tqr-core`:

```bash
# 1. Run the zero-mutation Python quickstart demo
python3 examples/01_quickstart_demo.py

# 2. Execute unit and ASGI integration tests
pytest -q tests/test_pack.py

# 3. Inspect dynamic discovery from a tqr-core environment
tqr pack list --json
```

### Minimal Python Example

```python
from tqr_domain_artifacts import build_artifact_ledger, validate_artifact_bundle

bundle = {
    "spec.md": "# Feature Spec\n\nDefine inputs and outputs.\n",
    "plan.md": "# Plan\n\nImplement pure-stdlib modules.\n",
    "tasks.md": "# Tasks\n\n- Verify ledger integrity.\n",
}
report = validate_artifact_bundle(bundle)
ledger = build_artifact_ledger(bundle)
print(report.valid, ledger["merkle_root"])
```

---

## Documentation Navigation

### Tutorials and Configuration

| Guide | Quadrant | Scope |
| :--- | :--- | :--- |
| [Onboarding & Quickstart](docs/ONBOARDING_AND_QUICKSTART.md) | Tutorial | Five-minute setup, discovery, and first run |
| [Configuration Guide](docs/CONFIGURATION.md) | Reference | `pack.toml`, `factory.yaml`, and entry points |
| [Usage & Examples](docs/USAGE_AND_EXAMPLES.md) | Cookbook | Python, MCP JSON-RPC, and FastAPI recipes |

### Specifications, Diagnostics, and Governance

| Guide | Quadrant | Scope |
| :--- | :--- | :--- |
| [Normative Specification](docs/SPECIFICATION.md) | Spec | Stage classifier, provenance rules, and Merkle contract |
| [Troubleshooting](docs/TROUBLESHOOTING_AND_DEBUGGING.md) | How-To | Symptom-first fixes for stage and digest errors |
| [CCM Router](ccm/README.md), [Skill](SKILL.md), [Changelog](CHANGELOG.md) | Governance | L1 cascade routing, agent instructions, release log |

---

## License

MIT License. Read [LICENSE](LICENSE) for full terms.
