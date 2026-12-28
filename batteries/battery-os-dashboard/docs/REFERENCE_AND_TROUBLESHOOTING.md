# Reference and Troubleshooting: `battery-os-dashboard`

This guide specifies configuration settings, HTTP and MCP contracts, and recovery procedures for `battery-os-dashboard`.

## Configuration Reference

| Key | File | Allowed Values | Purpose |
| :--- | :--- | :--- | :--- |
| `pack_protocol` | `pack.toml` | `"harness-pack/v1.1"` | Enables zero-domain discovery |
| `tier` | `pack.toml` | `"battery"` | Declares public starter battery tier |
| `max_hook_chars` | `pack.toml` | `1..8000` | Caps host asset and hook outputs |
| `server.port` | `config.toml` | `8010` (default) | Serves Workbench on `<bind_host>:8010` |

## Normative Specification

1. **Workbench View Descriptor:** `register_workbench_views()` MUST return `id = "pack-battery-os-dashboard"`, `route = "#view=pack-battery-os-dashboard"`, and `endpoint = "/api/v1/packs/battery-os-dashboard/status"`.
2. **Optional FastAPI Guard:** `register_fastapi_routers()` MUST catch `ImportError` when `fastapi` lacks installation and return `[]` cleanly so bare-stdlib discovery succeeds with zero `load_errors`.
3. **HTML Escaping:** `sanitize_display_name()` MUST escape `<`, `>`, `&`, `"`, and `'` characters before inserting display names into widget titles.
4. **Hook Ceiling Clamp:** `build_telemetry_widgets()` MUST clamp `hook_ceiling_chars` strictly to `1..8000`.
5. **Loopback Discipline:** Operators MUST keep OS dashboard serving bound to loopback (`<bind_host>:8010`) without emitting literal IPv4 loopback strings inside documentation.

## Troubleshooting Playbook

### Symptom: `/api/v1/packs/battery-os-dashboard/status` returns `404 Not Found`

* **Cause:** `fastapi` lacks installation in the active Python environment, so `register_fastapi_routers()` returned `[]`, or `packs_search_paths` excludes the `batteries/` directory.
* **Fix:** Install `tqr-core[server]` (`fastapi` and `uvicorn`), include `~/src/tqr/tqr-packs/batteries` in `packs_search_paths`, and verify with `pytest -q tests/test_battery.py`.

### Symptom: Workbench omits the `OS Dashboard` navigation tab

* **Cause:** Another plugin registered the duplicate view identifier `pack-battery-os-dashboard` earlier, or `PackRegistry` logged a discovery error.
* **Fix:** Check `registry.load_errors` for manifest errors and confirm no sibling pack reuses view ID `pack-battery-os-dashboard`.

### Symptom: Widget title contains escaped HTML entities unexpectedly

* **Cause:** `display_name` carried raw angle brackets or quotes, so `sanitize_display_name()` neutralized markup to block DOM XSS.
* **Fix:** Set `identity.display_name` in `identity.toml` to plain alphanumeric brand text without HTML characters.
