---
type: Skill
title: battery-enterprise-hub
description: Operate the optional enterprise board governance view, inspect FastAPI boards/councils/inbox routes, and enforce author != verifier council sign-offs under harness-pack/v1.
tags: [tqr, battery, enterprise, governance, fastapi]
status: draft
generated: { by: "agent:harness-builder", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
name: battery-enterprise-hub
license: MIT
---

# `battery-enterprise-hub` Operational Skill

Use `battery-enterprise-hub` to query optional enterprise governance boards, council review queues, and decision inbox items while enforcing `author != verifier` separation.

## When to Use

* Auditing dynamic Workbench mounting alongside core's `enterprise-hub` view without identifier collisions.
* Verifying FastAPI endpoints under `/api/v1/packs/battery-enterprise-hub/{status,boards,councils,inbox}`.
* Validating council approval decisions through `validate_council_signoff()` before one-way-door actions.

## When Not to Use

* Approving irreversible releases automatically, because every `ONE_WAY_DOOR` inbox item requires human sign-off.

## Ordered Procedure

1. Enable `battery-enterprise-hub` in workspace configuration and discover packs via `PackRegistry.discover()`.
2. Confirm `collect_workbench_views()` includes both `enterprise-hub` and `pack-enterprise-hub-board`.
3. Call `/status`, `/boards`, `/councils`, and `/inbox` via FastAPI `TestClient` or query `battery_enterprise_hub_status` over MCP.
4. Run `validate_council_signoff(author, verifier, decision)` and reject any request where `author` equals `verifier`.

## Endpoint and Tool Surface

| Surface | Path or Name | Output |
| :--- | :--- | :--- |
| **HTTP GET** | `/api/v1/packs/battery-enterprise-hub/status` | Aggregate board, council, and inbox counters |
| **HTTP GET** | `/api/v1/packs/battery-enterprise-hub/boards` | Active governance boards and door policies |
| **HTTP GET** | `/api/v1/packs/battery-enterprise-hub/councils` | Veto councils with strict `author != verifier` flags |
| **HTTP GET** | `/api/v1/packs/battery-enterprise-hub/inbox` | Pending and open governance decision items |
| **MCP Tool** | `battery_enterprise_hub_status` | Section-filtered governance JSON status |

## Verification Command

```bash
python3 examples/01_minimal_fixture.py
pytest -q tests/test_battery.py
```
