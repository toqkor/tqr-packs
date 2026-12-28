# Reference and Troubleshooting: `battery-mcp-server`

This guide defines the normative configuration contract, diagnostic rules, and symptom-to-fix playbooks for `battery-mcp-server`.

## Configuration Reference

Configure `battery-mcp-server` in `~/.config/<slug>/config.toml` and validate manifests against `pack_manifest.schema.json`.

| Setting | Source File | Constraint | Effect |
| :--- | :--- | :--- | :--- |
| `pack_protocol` | `pack.toml` | `"harness-pack/v1"` | Enables zero-domain core discovery |
| `tier` | `pack.toml` | `"battery"` | Classifies repo as a public starter battery |
| `max_hook_chars` | `pack.toml` | `1..8000` | Bounds host skill, rule, and hook outputs |
| `batteries.enabled` | `config.toml` | Contains `"battery-mcp-server"` | Activates battery inside `tqr-mcp` |

## Normative Specification

1. **Tool Name Format:** Every MCP tool name MUST match `^[a-z][a-z0-9_.-]{1,63}$`.
2. **Core Reserved Names:** External packs MUST NOT register `harness_status`, `harness_doctor`, `config_inspect`, `packs_list`, `batteries_list`, `gate0_check`, `quipu_verify`, or `qloom_verify`.
3. **Input Schema Contract:** Every tool descriptor MUST declare `inputSchema.type == "object"`, a mapping `properties`, and a `required` list referencing declared properties only.
4. **JSON-RPC 2.0 Methods:** Supported MCP methods comprise `initialize`, `notifications/initialized`, `ping`, `tools/list`, and `tools/call`.
5. **Zero External Dependencies:** `plugin.py` imports Python standard library modules only, with a pure-stdlib fallback for `@hookimpl` when core `tqr` lacks installation.

## Troubleshooting Playbook

### Symptom: `PackRegistry.discover()` reports `load_errors` for `battery-mcp-server`

* **Cause:** `entry_module` inside `pack.toml` fails to match `src/tqr_battery_mcp_server/plugin.py`, or `plugin.py` contains a relative import that breaks direct file loading.
* **Fix:** Keep `entry_module = "tqr_battery_mcp_server.plugin:McpServerBatteryPlugin"` and avoid relative imports inside `plugin.py`. Re-run `pytest -q tests/test_battery.py`.

### Symptom: `battery_mcp_diagnose` flags `core_reserved_shadow`

* **Cause:** A custom pack registered a tool sharing one of the eight reserved core tool names, so `tqr-mcp` drops the pack override silently.
* **Fix:** Prefix pack tools with a unique pack slug such as `<pack>_status` instead of `harness_status`, then re-run `diagnose_mcp_toolpack()`.

### Symptom: `battery_mcp_diagnose` fails with `undeclared properties` in `required`

* **Cause:** The tool descriptor lists a key in `inputSchema.required` that lacks an entry inside `inputSchema.properties`.
* **Fix:** Add the missing schema definition under `inputSchema.properties` or remove the stale key from `required`.

### Symptom: Host adapter rejects MCP asset because length exceeds `8000` characters

* **Cause:** A skill or rule Markdown file grew past the Gate-0 hook ceiling (`8000` characters).
* **Fix:** Trim verbose examples into `docs/REFERENCE_AND_TROUBLESHOOTING.md` and keep `skills/` and `rules/` files concise.
