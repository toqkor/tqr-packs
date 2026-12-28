# Configuration Reference

This document lists every manifest key, Open Factory Spec parameter, and runtime discovery option that controls `tqr-domain-artifacts`.

## 1. Declarative Pack Manifest (`pack.toml`)

`PackRegistry.discover()` reads [../pack.toml](../pack.toml) to validate protocol compatibility and locate `ArtifactsPackPlugin`.

| Key | Value | Purpose |
| :--- | :--- | :--- |
| `pack_protocol` | `"harness-pack/v1"` | Brand-neutral wire protocol identifier |
| `name` | `"artifacts"` | Unique lowercase pack identifier |
| `version` | `"2.0.0"` | Semantic version string |
| `tier` | `"public"` | Public release tier (`allow_public_release = true`) |
| `core_api_range` | `">=2.0.0,<3.0.0"` | Compatible `tqr-core` API version range |
| `entry_module` | `"tqr_domain_artifacts.plugin:ArtifactsPackPlugin"` | Direct-load Python module and class target |
| `max_hook_chars` | `8000` | Hard character ceiling for host skills and rules |
| `ccm_router` | `"ccm/README.md"` | Relative path to the L1 cascade router |
| `factory_spec` | `"factory.yaml"` | Relative path to the `ofs/v1` factory manifest |

## 2. Open Factory Spec (`factory.yaml`)

[../factory.yaml](../factory.yaml) declares `apiVersion: ofs/v1`, `kind: SoftwareFactory`, `private_quarantined: false`, `allow_public_release: true`, and `repos: ["artifacts"]`. Three Bernstein-disjoint workers (`spec-author`, `builder`, `verifier`) own non-overlapping write sets across seven isolated stages.

## 3. Runtime Environment and Entry Points

- **PEP 621 Entry Point:** `[project.entry-points."harness.packs.v1"]` registers `artifacts = "tqr_domain_artifacts.plugin:ArtifactsPackPlugin"` inside [../pyproject.toml](../pyproject.toml).
- **Search Path Discovery:** Add `~/src/tqr/tqr-packs/public` to `paths.packs_search_paths` in `~/.config/tqr/config.toml` or register the folder with `tqr pack link`.
- **Optional HTTP Server:** Install `fastapi>=0.110.0` so `register_fastapi_routers()` mounts `/api/v1/packs/artifacts/*`; without FastAPI, the hook returns an empty list cleanly.
