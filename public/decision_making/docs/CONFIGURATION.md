# Configuration Reference

This reference documents every declarative key in `pack.toml`, `pyproject.toml`, and `factory.yaml` for `tqr-domain-decision-making`.

Explicit manifests keep pack discovery reproducible across hosts, because `PackRegistry` validates protocol compatibility and hook budgets before executing plugin code.

## `pack.toml` Manifest Keys

| Key | Value | Purpose |
| :--- | :--- | :--- |
| `pack_protocol` | `"harness-pack/v1"` | Wire protocol checked against core `accepted_protocols` |
| `name` | `"decision_making"` | Unique pack identifier across registry and Palace |
| `version` | `"2.0.0"` | Semantic version string |
| `tier` | `"public"` | Public release tier (`allow_public_release = true`) |
| `core_api_range` | `">=2.0.0,<3.0.0"` | Compatible `tqr-core` major API range |

| Key | Value | Purpose |
| :--- | :--- | :--- |
| `entry_module` | `"tqr_domain_decision_making.plugin:DecisionMakingPackPlugin"` | Direct-load module and plugin class |
| `plugin_class` | `"DecisionMakingPackPlugin"` | Explicit plugin class name |
| `private_quarantined` | `false` | Permits public publication firewall checks |
| `max_hook_chars` | `8000` | Upper bound for host asset and hook payload lengths |
| `ccm_router` | `"ccm/README.md"` | Compact L1 context router path |

## Entry-Point Registration (`pyproject.toml`)

Installed wheels expose the plugin through PEP 621 entry points:

```toml
[project.entry-points."harness.packs.v1"]
decision_making = "tqr_domain_decision_making.plugin:DecisionMakingPackPlugin"
```

When the package remains uninstalled on disk, `PackRegistry.discover()` loads `src/tqr_domain_decision_making/plugin.py` directly using `entry_module`.

## Open Factory Spec (`factory.yaml`)

`factory.yaml` declares `apiVersion: ofs/v1`, `kind: SoftwareFactory`, `private_quarantined: false`, `allow_public_release: true`, and seven deterministic scorers (`ofs-validate`, `pytest`, `ruff`, `mypy`, `gate0`, `eloquence`, `publish-audit`).

If you change `pack.toml` or `factory.yaml`, re-run manifest validation and `tqr publish-audit` before committing. See [TROUBLESHOOTING_AND_DEBUGGING.md](TROUBLESHOOTING_AND_DEBUGGING.md) if validation reports schema mismatches.
