# Configuration Reference (`tqr-domain-science`)

This guide documents every declarative key in `pack.toml`, `pyproject.toml`, and `factory.yaml`, along with Flat-XDG discovery configuration inside `tqr-core`.

## 1. Declarative `pack.toml` Manifest

`PackRegistry.discover()` validates `pack.toml` against `pack_manifest.schema.json` before loading the plugin class.

| Key | Value | Purpose |
| :--- | :--- | :--- |
| `pack_protocol` | `"harness-pack/v1"` | Brand-neutral wire protocol required by `tqr-core` |
| `name` | `"science"` | Unique pack identifier matching `^[a-z][a-z0-9_-]{1,63}$` |
| `version` | `"2.0.0"` | Semantic Version aligned with `pyproject.toml` |
| `tier` | `"public"` | Public federated pack tier (`allow_public_release = true`) |
| `core_api_range` | `">=2.0.0,<3.0.0"` | Compatible `tqr-core` microkernel version range |
| `entry_module` | `"tqr_domain_science.plugin:SciencePackPlugin"` | Dynamic Python import or file-location entrypoint |
| `plugin_class` | `"SciencePackPlugin"` | Explicit plugin class instantiated by `PackRegistry` |
| `private_quarantined` | `false` | Marks this pack clear for public distribution |
| `allow_public_release` | `true` | Permits public egress after firewall clearance |
| `max_hook_chars` | `8000` | Enforces the Gate-0 Rule 21 hook ceiling |

## 2. PEP 621 Entry Point (`pyproject.toml`)

Installing the package exposes its hook implementation automatically through Python's standard `harness.packs.v1` group:

```toml
[project.entry-points."harness.packs.v1"]
science = "tqr_domain_science.plugin:SciencePackPlugin"
```

Because `dependencies = []`, `tqr-domain-science` requires zero third-party packages at runtime. FastAPI routes activate automatically whenever `fastapi` exists in the host environment.

## 3. Flat-XDG Discovery in `~/.config/tqr/config.toml`

Ensure `paths.packs_search_paths` includes the public packs directory so `tqr-core` discovers `science` straight from source:

```toml
[paths]
packs_search_paths = [
  "~/src/tqr/tqr-packs/batteries",
  "~/src/tqr/tqr-packs/public",
]
```

## 4. Open Factory Spec (`factory.yaml`)

The repo-native `factory.yaml` specifies `apiVersion: ofs/v1`, `kind: SoftwareFactory`, `mode: single`, `private_quarantined: false`, `allow_public_release: true`, and seven deterministic scorers (`ofs-validate`, `pytest`, `ruff`, `mypy`, `gate0`, `eloquence`, `publish-audit`).

Read [Technical Specification](SPECIFICATION.md) for mathematical definitions and [Troubleshooting and Debugging](TROUBLESHOOTING_AND_DEBUGGING.md) for diagnostic fixes.
