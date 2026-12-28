# Configuration Reference

This reference lists all declarative settings in `pack.toml`, `pyproject.toml`, `factory.yaml`, and `workflows/linguistics_flow.yaml`.

Explicit manifests keep CLI mounting and linguistic checks consistent across machines, because `PackRegistry` validates wire protocols and hook budgets before executing plugin hooks.

## `pack.toml` Manifest Keys

| Key | Value | Purpose |
| :--- | :--- | :--- |
| `pack_protocol` | `"harness-pack/v1"` | Wire protocol checked against core `accepted_protocols` |
| `name` | `"linguistics"` | Pack identifier across registry, CLI, and Palace |
| `version` | `"2.0.0"` | Semantic version string |
| `tier` | `"public"` | Public release tier (`allow_public_release = true`) |
| `entry_module` | `"tqr_domain_linguistics.plugin:LinguisticsPackPlugin"` | Direct-load module and plugin class |

| Key | Value | Purpose |
| :--- | :--- | :--- |
| `plugin_class` | `"LinguisticsPackPlugin"` | Explicit plugin class name |
| `private_quarantined` | `false` | Public release eligibility flag |
| `max_hook_chars` | `8000` | Maximum allowed length for host skills and rules |
| `ccm_router` | `"ccm/README.md"` | Compact L1 context router |
| `workflows_dir` | `"workflows"` | Directory holding `linguistics_flow.yaml` |

## CLI and Entry-Point Registration (`pyproject.toml`)

`pyproject.toml` declares the PEP 621 entry point:

```toml
[project.entry-points."harness.packs.v1"]
linguistics = "tqr_domain_linguistics.plugin:LinguisticsPackPlugin"
```

During `tqr.cli.main.build_parser()`, `LinguisticsPackPlugin.register_cli_commands()` mounts `orthography` alongside core commands with zero collisions.

## Open Factory Spec (`factory.yaml`)

`factory.yaml` specifies `apiVersion: ofs/v1`, `kind: SoftwareFactory`, `private_quarantined: false`, `allow_public_release: true`, and seven deterministic scorers (`ofs-validate`, `pytest`, `ruff`, `mypy`, `gate0`, `eloquence`, `publish-audit`).

If you modify `pack.toml` or `factory.yaml`, re-run manifest validation and `tqr publish-audit` before publishing. See [TROUBLESHOOTING_AND_DEBUGGING.md](TROUBLESHOOTING_AND_DEBUGGING.md) for diagnostics.
