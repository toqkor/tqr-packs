# Configuration Reference

This reference documents every manifest key, Open Factory Spec parameter, and Gate-0 hook option controlling `tqr-domain-commands`.

## 1. Declarative Pack Manifest (`pack.toml`)

`PackRegistry.discover()` parses [../pack.toml](../pack.toml) to validate protocol compatibility and register `CommandsPackPlugin`.

| Key | Value | Purpose |
| :--- | :--- | :--- |
| `pack_protocol` | `"harness-pack/v1"` | Brand-neutral wire protocol identifier |
| `name` | `"commands"` | Unique lowercase pack identifier |
| `version` | `"2.0.0"` | Semantic version string |
| `tier` | `"public"` | Public release tier (`allow_public_release = true`) |
| `core_api_range` | `">=2.0.0,<3.0.0"` | Compatible `tqr-core` API version range |
| `entry_module` | `"tqr_domain_commands.plugin:CommandsPackPlugin"` | Direct-load Python module and plugin class |
| `max_hook_chars` | `8000` | Hard ceiling for host skills, rules, and hook payloads |
| `ccm_router` | `"ccm/README.md"` | Relative path to the L1 cascade router |
| `factory_spec` | `"factory.yaml"` | Relative path to the `ofs/v1` factory manifest |

## 2. Open Factory Spec (`factory.yaml`)

[../factory.yaml](../factory.yaml) declares `apiVersion: ofs/v1`, `kind: SoftwareFactory`, `private_quarantined: false`, `allow_public_release: true`, and `repos: ["commands"]`. Three Bernstein-disjoint workers (`spec-author`, `builder`, `verifier`) partition write sets across seven isolated stages.

## 3. Gate-0 Hook & Server Integration

- **PEP 621 Entry Point:** `[project.entry-points."harness.packs.v1"]` registers `commands = "tqr_domain_commands.plugin:CommandsPackPlugin"` in [../pyproject.toml](../pyproject.toml).
- **Dynamic Gate-0 Loading:** `tqr.hooks.runner.collect_dynamic_gate0_rules()` automatically collects all 17 regex dicts returned by `register_gate0_rules()`.
- **Optional FastAPI Extra:** Install `tqr-domain-commands[server]` to activate `/api/v1/packs/commands/{status,atlas}`.
