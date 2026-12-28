# Usage and Examples Cookbook (`tqr-domain-software-factory`)

Use these self-contained recipes to run `tqr-domain-software-factory` from Python, CLI, MCP JSON-RPC, and FastAPI HTTP clients without mutating host state.

## 1. Python API Evaluations

Import conveyor, egress, Forge, Orbit, Portfolio, Prototype, and Elastic Pod functions directly from `tqr_domain_software_factory`:

```python
from tqr_domain_software_factory import (
    analyze_orbit_drift,
    coordinate_elastic_pod,
    evaluate_conveyor,
    evaluate_egress_gate,
    route_prototype_catalog,
    score_portfolio_health,
    validate_forge_stage,
)

conveyor = evaluate_conveyor(target="packs-public-fleet")
assert conveyor["passed"] is True

egress = evaluate_egress_gate(target="pack-alpha")
assert egress["decision"] == "ALLOW_EGRESS"

stage = validate_forge_stage("tqr-packs-public", "pack-alpha")
assert stage["valid"] is True

drift = analyze_orbit_drift({"manifest": "abc"}, {"manifest": "abc"})
assert drift["in_sync"] is True

pod = coordinate_elastic_pod(
    [
        {"task_id": "docs", "write_set": ["docs/"]},
        {"task_id": "code", "write_set": ["src/"]},
        {"task_id": "qa", "depends_on": ["docs", "code"], "read_set": ["docs/", "src/"], "write_set": ["reports/"]},
    ]
)
assert pod["valid"] is True
assert pod["waves"] == [["docs", "code"], ["qa"]]
```

## 2. Five Mounted CLI Subcommands

Execute domain-agnostic checks directly inside shell pipelines using `--json`:

```bash
tqr factory status --target packs-public-fleet --json
tqr factory check --target pack-alpha --json
tqr forge status --json
tqr forge check --org tqr-packs-public --repo software_factory --json
tqr orbit check --expected-sha aaaa --actual-sha aaaa --json
tqr portfolio check --repo pack-alpha --docs-score 90 --json
tqr prototypes check --query dag --category orchestration --json
```

All `check` subcommands return exit code `0` on success and `1` when fail-closed gates deny promotion.

## 3. MCP JSON-RPC Calls

Send `tools/call` payloads to `tqr-mcp` (stdio) or `POST /mcp` on `<bind_host>:8010`:

```json
{
  "jsonrpc": "2.0",
  "id": 30,
  "method": "tools/call",
  "params": {
    "name": "factory_egress_gate",
    "arguments": {
      "target": "pack-alpha",
      "allowlist_ok": true,
      "secrets_ok": true,
      "clean_room_ok": true,
      "docs_receipt_ok": true
    }
  }
}
```

Validate local Forge staging metadata via `forge_stage_check`:

```json
{
  "jsonrpc": "2.0",
  "id": 31,
  "method": "tools/call",
  "params": {
    "name": "forge_stage_check",
    "arguments": {
      "org_slug": "tqr-packs-public",
      "repo_name": "software_factory",
      "visibility": "public"
    }
  }
}
```

## 4. FastAPI HTTP Endpoints

With `tqr serve --port 8010` running on `<bind_host>:8010`, call the mounted pack endpoints directly:

- `GET /api/v1/packs/software-factory/status`
- `POST /api/v1/packs/software-factory/conveyor` with `{"target": "packs-public-fleet"}`
- `POST /api/v1/packs/software-factory/egress` with surface flags and quarantine settings

Run [../examples/01_quickstart_demo.py](../examples/01_quickstart_demo.py) to exercise every component end to end.
