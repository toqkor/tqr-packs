# Configuration Reference

Configure `tqr-domain-directives` through `pack.toml`, `factory.yaml`, and standard `tqr-core` discovery paths.

## Pack Manifest (`pack.toml`)

| Field | Value | Purpose |
| :--- | :--- | :--- |
| `pack_protocol` | `"harness-pack/v1.1"` | Brand-neutral plugin wire protocol |
| `name` | `"directives"` | Canonical pack identifier |
| `version` | `"2.5.0"` | Synchronized with umbrella `VERSIONS.toml` |
| `tier` | `"public"` | Public clean-room domain pack |
| `private_quarantined` | `false` | Cleared for public release pipelines |
| `allow_public_release` | `true` | Permitted in `tqr-packs` public monorepo |
| `max_hook_chars` | `8000` | Ceiling enforced across skills, rules, and prompt blocks |

## Context Codec Gateway Mounting

`DirectivesPackPlugin.register_context_codecs()` registers `control-directives-v1` automatically whenever `PackRegistry.discover()` loads this pack:

- `codec_id`: `control-directives-v1`
- `media_type`: `text/x-control-directives`
- `extensions`: `[".dirc"]`
- `capabilities`: `["encode", "decode", "verify", "normalize"]`

No environment variables or third-party dependencies are required. Optional HTTP routes under `/api/v1/packs/directives/*` activate automatically when `fastapi` is installed.
