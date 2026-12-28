# Configuration Reference (`tqr-domain-software-factory`)

This guide documents every declarative manifest field in `pack.toml`, `pyproject.toml`, and `factory.yaml`, along with Flat-XDG discovery settings inside `tqr-core`.

## 1. Declarative `pack.toml` Manifest

`PackRegistry.discover()` validates `pack.toml` against `pack_manifest.schema.json` before registering `SoftwareFactoryPackPlugin`.

| Key | Value | Purpose |
| :--- | :--- | :--- |
| `pack_protocol` | `"harness-pack/v1"` | Brand-neutral wire protocol required by `tqr-core` |
| `name` | `"software_factory"` | Unique pack identifier matching `^[a-z][a-z0-9_-]{1,63}$` |
| `version` | `"2.0.0"` | Semantic Version aligned with `pyproject.toml` |
| `tier` | `"public"` | Public federated pack tier (`allow_public_release = true`) |
| `core_api_range` | `">=2.0.0,<3.0.0"` | Compatible `tqr-core` microkernel version range |
| `entry_module` | `"tqr_domain_software_factory.plugin:SoftwareFactoryPackPlugin"` | Dynamic Python import or file-location entrypoint |
| `plugin_class` | `"SoftwareFactoryPackPlugin"` | Explicit plugin class instantiated by `PackRegistry` |
| `private_quarantined` | `false` | Marks this pack clear for public distribution |
| `allow_public_release` | `true` | Permits public egress after 4-surface clearance |
| `max_hook_chars` | `8000` | Enforces the Gate-0 Rule 21 hook ceiling |

## 2. PEP 621 Entry Point (`pyproject.toml`)

Installing the package exposes its plugin automatically through Python's standard `harness.packs.v1` group:

```toml
[project.entry-points."harness.packs.v1"]
software_factory = "tqr_domain_software_factory.plugin:SoftwareFactoryPackPlugin"
```

Because `dependencies = []`, `tqr-domain-software-factory` requires zero external libraries at runtime. FastAPI routes activate automatically whenever `fastapi` exists in the host environment.

## 3. Flat-XDG Discovery and Evidence Vaults

Ensure `paths.packs_search_paths` inside `~/.config/tqr/config.toml` includes the public packs root:

```toml
[paths]
packs_search_paths = [
  "~/src/tqr/tqr-packs/batteries",
  "~/src/tqr/tqr-packs/public",
]
```

`register_data_vaults()` declares `vaults/software_factory` relative to the configured XDG data root for isolated read-only `EvidenceBundle` and `AndonQuarantine` archives.

## 4. Open Factory Spec (`factory.yaml`)

The repo-native `factory.yaml` specifies `apiVersion: ofs/v1`, `kind: SoftwareFactory`, `mode: single`, `private_quarantined: false`, `allow_public_release: true`, and seven deterministic scorers (`ofs-validate`, `pytest`, `ruff`, `mypy`, `gate0`, `eloquence`, `publish-audit`).

Read [Technical Specification](SPECIFICATION.md) for conveyor contracts and [Troubleshooting and Debugging](TROUBLESHOOTING_AND_DEBUGGING.md) for Andon recovery.
