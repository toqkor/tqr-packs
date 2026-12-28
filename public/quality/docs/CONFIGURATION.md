# Configuration Reference (`tqr-domain-quality`)

This guide documents every declarative manifest field in `pack.toml`, `pyproject.toml`, and `factory.yaml`, along with Flat-XDG discovery settings inside `tqr-core`.

## 1. Declarative `pack.toml` Manifest

`tqr-core` validates `pack.toml` against `pack_manifest.schema.json` during `PackRegistry.discover()`.

| Key | Value | Purpose |
| :--- | :--- | :--- |
| `pack_protocol` | `"harness-pack/v1"` | Brand-neutral wire protocol required by `PackRegistry` |
| `name` | `"quality"` | Unique pack identifier matching `^[a-z][a-z0-9_-]{1,63}$` |
| `version` | `"2.0.0"` | Semantic Version aligned with `pyproject.toml` |
| `tier` | `"public"` | Public federated pack tier (`allow_public_release = true`) |
| `core_api_range` | `">=2.0.0,<3.0.0"` | Compatible `tqr-core` microkernel version range |
| `entry_module` | `"tqr_domain_quality.plugin:QualityPackPlugin"` | Dynamic Python import or file-location entrypoint |
| `plugin_class` | `"QualityPackPlugin"` | Explicit plugin class instantiated by `PackRegistry` |
| `private_quarantined` | `false` | Marks this pack clear for public distribution |
| `allow_public_release` | `true` | Enables public egress after audit clearance |
| `max_hook_chars` | `8000` | Enforces the Gate-0 Rule 21 hook ceiling |

## 2. PEP 621 Entry Point (`pyproject.toml`)

Installing the pack into a shared Python environment exposes its plugin automatically via standard `importlib.metadata`:

```toml
[project.entry-points."harness.packs.v1"]
quality = "tqr_domain_quality.plugin:QualityPackPlugin"
```

Because `dependencies = []`, installing `tqr-domain-quality` pulls zero external runtime libraries. FastAPI routes activate automatically whenever `fastapi` exists in the host environment.

## 3. Flat-XDG Discovery in `~/.config/tqr/config.toml`

Add the public packs root to `paths.packs_search_paths` so `PackRegistry.discover()` loads `quality` directly from disk even without editable `pip install`:

```toml
[paths]
packs_search_paths = [
  "~/src/tqr/tqr-packs/batteries",
  "~/src/tqr/tqr-packs/public",
]
```

## 4. Open Factory Spec (`factory.yaml`)

The repo-native `factory.yaml` declares `apiVersion: ofs/v1`, `kind: SoftwareFactory`, `mode: single`, `private_quarantined: false`, `allow_public_release: true`, and seven deterministic scorers (`ofs-validate`, `pytest`, `ruff`, `mypy`, `gate0`, `eloquence`, `publish-audit`). Validate changes locally before commits:

```bash
tqr factory status --json
```

Read [Technical Specification](SPECIFICATION.md) for normative algorithm thresholds and [Troubleshooting and Debugging](TROUBLESHOOTING_AND_DEBUGGING.md) for manifest validation fixes.
