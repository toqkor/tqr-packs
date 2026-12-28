# Configuration Reference

This reference lists all declarative settings in `pack.toml`, `pyproject.toml`, `factory.yaml`, and `workflows/evals_governance_flow.yaml`.

Explicit configuration keeps evaluation gates reproducible across environments, because `PackRegistry` verifies wire protocols and hook budgets before registering tools.

## `pack.toml` Manifest Keys

| Key | Value | Purpose |
| :--- | :--- | :--- |
| `pack_protocol` | `"harness-pack/v1"` | Wire protocol checked against core `accepted_protocols` |
| `name` | `"evals_governance"` | Unique pack identifier across registry and Palace |
| `version` | `"2.0.0"` | Semantic version string |
| `tier` | `"public"` | Public release tier (`allow_public_release = true`) |
| `core_api_range` | `">=2.0.0,<3.0.0"` | Compatible `tqr-core` major version range |

| Key | Value | Purpose |
| :--- | :--- | :--- |
| `entry_module` | `"tqr_domain_evals_governance.plugin:EvalsGovernancePackPlugin"` | Direct-load module and plugin class |
| `plugin_class` | `"EvalsGovernancePackPlugin"` | Explicit plugin class name |
| `private_quarantined` | `false` | Public publication eligibility flag |
| `max_hook_chars` | `8000` | Maximum length for host assets and hook outputs |
| `ccm_router` | `"ccm/README.md"` | Compact L1 context router path |

## Entry-Point Registration (`pyproject.toml`)

Installed distributions expose the plugin via PEP 621 entry points:

```toml
[project.entry-points."harness.packs.v1"]
evals_governance = "tqr_domain_evals_governance.plugin:EvalsGovernancePackPlugin"
```

If you run straight from source without installing wheels, `PackRegistry.discover()` loads `src/tqr_domain_evals_governance/plugin.py` directly from disk.

## Open Factory Spec (`factory.yaml`)

`factory.yaml` specifies `apiVersion: ofs/v1`, `kind: SoftwareFactory`, `private_quarantined: false`, `allow_public_release: true`, and seven deterministic scorers (`ofs-validate`, `pytest`, `ruff`, `mypy`, `gate0`, `eloquence`, `publish-audit`).

Re-run manifest checks and `tqr publish-audit` whenever you edit `pack.toml` or `factory.yaml`. See [TROUBLESHOOTING_AND_DEBUGGING.md](TROUBLESHOOTING_AND_DEBUGGING.md) if any gate reports an error.
