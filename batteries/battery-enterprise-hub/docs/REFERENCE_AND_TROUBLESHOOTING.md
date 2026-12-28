# Reference and Troubleshooting: `battery-enterprise-hub`

This guide specifies the governance routes, view collision rules, sign-off invariants, and failure fixes for `battery-enterprise-hub`.

## Configuration Reference

| Key | File | Allowed Values | Purpose |
| :--- | :--- | :--- | :--- |
| `pack_protocol` | `pack.toml` | `"harness-pack/v1"` | Enables zero-domain core discovery |
| `tier` | `pack.toml` | `"battery"` | Declares opt-in public starter battery |
| `max_hook_chars` | `pack.toml` | `1..8000` | Enforces Gate-0 host asset length ceiling |
| `batteries.enabled` | `config.toml` | Include `"battery-enterprise-hub"` | Activates core hub tab and board router |

## Normative Specification

1. **Distinct Workbench View ID:** `register_workbench_views()` MUST register `id = "pack-enterprise-hub-board"` (`route = "#view=pack-enterprise-hub-board"`, `endpoint = "/api/v1/packs/battery-enterprise-hub/status"`) so it complements core's `enterprise-hub` view cleanly.
2. **FastAPI Router Contract:** `register_fastapi_routers()` MUST return `[("battery-enterprise-hub", router)]` exposing `GET /status`, `GET /boards`, `GET /councils`, and `GET /inbox`, or return `[]` when `fastapi` lacks installation.
3. **Author-Verifier Separation:** `validate_council_signoff()` MUST fail closed whenever `author.casefold() == verifier.casefold()` or `decision` falls outside `{"approved", "deferred", "rejected"}`.
4. **Domain Neutrality:** Default boards, councils, and inbox entries MUST remain domain-neutral without referencing private pack repositories or personal identifiers.
5. **Loopback Governance Serving:** Core serves enterprise governance routes strictly over loopback (`<bind_host>:8010`) with zero external egress.

## Troubleshooting Playbook

### Symptom: Workbench hides the pack enterprise board tab

* **Cause:** A custom fork changed `VIEW_ID` to `"enterprise-hub"`, which collides with core's built-in view ID and causes `collect_workbench_views()` to skip the duplicate.
* **Fix:** Keep `VIEW_ID = "pack-enterprise-hub-board"` and confirm both IDs appear in `pytest -q tests/test_battery.py`.

### Symptom: `/api/v1/packs/battery-enterprise-hub/boards` returns `404 Not Found`

* **Cause:** `fastapi` lacks installation in the active Python environment, so `register_fastapi_routers()` returned `[]`.
* **Fix:** Install `tqr-core[server]` (`fastapi` and `uvicorn`) and verify all four routes with `TestClient`.

### Symptom: `validate_council_signoff()` returns `valid: false`

* **Cause:** The caller passed identical `author` and `verifier` actors or an unsupported decision string.
* **Fix:** Assign an independent verifier actor and pass `approved`, `deferred`, or `rejected`.
