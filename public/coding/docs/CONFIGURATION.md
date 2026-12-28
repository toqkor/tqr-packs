# Configuration Reference

This reference documents every manifest key, Open Factory Spec field, and runtime toggle for `tqr-domain-coding`.

## 1. Declarative Pack Manifest (`pack.toml`)

`PackRegistry.discover()` reads [../pack.toml](../pack.toml) to verify protocol support and mount `CodingPackPlugin`.

| Key | Value | Purpose |
| :--- | :--- | :--- |
| `pack_protocol` | `"harness-pack/v1"` | Brand-neutral wire protocol identifier |
| `name` | `"coding"` | Unique lowercase pack identifier |
| `version` | `"2.0.0"` | Semantic version string |
| `tier` | `"public"` | Public release tier (`allow_public_release = true`) |
| `core_api_range` | `">=2.0.0,<3.0.0"` | Compatible `tqr-core` API version range |
| `entry_module` | `"tqr_domain_coding.plugin:CodingPackPlugin"` | Direct-load Python module and plugin class |
| `max_hook_chars` | `8000` | Hard ceiling for host skills and rules |
| `ccm_router` | `"ccm/README.md"` | Relative path to the L1 cascade router |
| `factory_spec` | `"factory.yaml"` | Relative path to the `ofs/v1` factory manifest |

## 2. Open Factory Spec (`factory.yaml`)

[../factory.yaml](../factory.yaml) defines `apiVersion: ofs/v1`, `kind: SoftwareFactory`, `private_quarantined: false`, `allow_public_release: true`, and `repos: ["coding"]`. Three Bernstein-disjoint workers (`spec-author`, `builder`, `verifier`) keep write sets separate across seven stages.

## 3. CLI, MCP, and Optional Server Extras

- **PEP 621 Entry Point:** `[project.entry-points."harness.packs.v1"]` exposes `coding = "tqr_domain_coding.plugin:CodingPackPlugin"` in [../pyproject.toml](../pyproject.toml).
- **Dynamic CLI Mounting:** `tqr.cli.main.build_parser()` invokes `register_cli_commands()`, attaching `cs-lexicon` automatically without core edits.
- **Optional FastAPI Extra:** Install `tqr-domain-coding[server]` to activate `/api/v1/packs/coding/{status,diagnostics,lexicon}`.
