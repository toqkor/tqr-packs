# Configuration Reference

This reference lists all declarative settings in `pack.toml`, `pyproject.toml`, `factory.yaml`, and `workflows/eloquence_flow.yaml`.

Declarative manifests guarantee identical discovery across developer laptops and CI runners, because `PackRegistry` validates wire protocols and hook ceilings before loading plugin hooks.

## `pack.toml` Manifest Keys

| Key | Value | Purpose |
| :--- | :--- | :--- |
| `pack_protocol` | `"harness-pack/v1"` | Wire protocol checked by core discovery |
| `name` | `"eloquence"` | Pack identifier across registry, CLI, and Palace |
| `version` | `"2.0.0"` | Semantic version string |
| `tier` | `"public"` | Public release tier (`allow_public_release = true`) |
| `entry_module` | `"tqr_domain_eloquence.plugin:EloquencePackPlugin"` | Direct-load module and plugin class |

| Key | Value | Purpose |
| :--- | :--- | :--- |
| `plugin_class` | `"EloquencePackPlugin"` | Explicit plugin class name |
| `private_quarantined` | `false` | Public release eligibility flag |
| `max_hook_chars` | `8000` | Maximum allowed length for host skills and rules |
| `ccm_router` | `"ccm/README.md"` | Compact L1 context router |
| `workflows_dir` | `"workflows"` | Directory holding `eloquence_flow.yaml` |

## CLI and Entry-Point Registration (`pyproject.toml`)

`pyproject.toml` exports the `harness.packs.v1` entry point:

```toml
[project.entry-points."harness.packs.v1"]
eloquence = "tqr_domain_eloquence.plugin:EloquencePackPlugin"
```

During `tqr.cli.main.build_parser()`, `EloquencePackPlugin.register_cli_commands()` mounts `eloquence` alongside core commands with zero name collisions.

## Open Factory Spec (`factory.yaml`)

`factory.yaml` declares `apiVersion: ofs/v1`, `kind: SoftwareFactory`, `private_quarantined: false`, `allow_public_release: true`, and seven deterministic scorers (`ofs-validate`, `pytest`, `ruff`, `mypy`, `gate0`, `eloquence`, `publish-audit`).

If you edit workflow stages in `workflows/eloquence_flow.yaml`, verify both `pytest -q` and `tqr publish-audit` before release. See [TROUBLESHOOTING_AND_DEBUGGING.md](TROUBLESHOOTING_AND_DEBUGGING.md) for diagnostic steps.
