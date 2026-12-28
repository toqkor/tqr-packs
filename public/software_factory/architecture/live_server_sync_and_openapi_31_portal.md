---
type: Reference
title: "Live Server Synchronization, Software Factory v2027 REST/UI & Zero-CDN OpenAPI 3.1.0 Portal"
description: "L3 architecture reference for local bare-remote forks, Forge SSE + ForgePhoria3D, /api/v1/factory/*, 22-pillar framework parity, and Zero-CDN OpenAPI 3.1.0 portal."
tags: [tqr, software_factory, openapi, server, forge, sse, phoria3d, httpx2, holdout_vault]
status: stable
generated: { by: "agent:antigravity", at: "2026-12-22T08:26:00Z" }
verified: []
stale_after: "2027-06-22"
x-tqr-version: "2027.01.07"
x-tqr-domain: "software_factory"
x-tqr-ccm-layer: "L3"
---

# Live Server Synchronization, Software Factory v2027 REST/UI & Zero-CDN OpenAPI 3.1.0 Portal

## 1. Local Bare-Remote Forks & Air-Gapped Tier-1 Holdout Vault
To keep upstream OSS clones (`${HOME}/src/work/email_service-apiv3-python`) sterile while exercising end-to-end Software Factory pipelines (`Spec -> Build -> Holdout -> EvidenceBundle -> Forge PR -> Local RC Tag`), Tier-1 SDK targets run against offline bare remotes under `${HOME}/src/forks/`:
- **Bare Remotes (`0` GitHub URLs):** `${HOME}/src/forks/remotes/{email_service-apiv3-python.git,smtp_service.git}`.
- **Local Working Forks (`local_only=1` in `state/forge_crm.sqlite3`) & Upstream `~/work/` Releases:**
  - `${HOME}/src/forks/email_service-apiv3-python` (`chore/ofs-factory-2027` @ `8fbef44`, `504 passed, 1 skipped` in `email_service-dev`); upstream `${HOME}/work/email_service-apiv3-python` (`master` @ `eb30156`, `v1.12.0` published on PyPI `2026-12-21`, Forge board `project-email_service-apiv3-python`, `GET /api/v1/email_service/status`).
  - `${HOME}/src/forks/smtp_service` (`main` @ `12e8138`, `release/0.1.0` @ `95b2363`, local RC tag `v0.1.0rc1` pushed to bare remote; formal-verified pilot `MG-001` `src/smtp_service/webhooks.py` + `spec/WebhookIdempotency.tla`, `16 passed`); upstream `${HOME}/work/smtp_service-python` (`main` @ `77d15e9`, `v1.12.0` published on GitHub Releases & PyPI, Forge board `project-smtp_service-python`, `GET /api/v1/smtp_service/status`).
- **Fleet & editorial_corpus Rollout:** `${HOME}/src/projects/` (`142/142` valid OFS exports via `factory_fleet_rollout.py`, `oss/email_service-apiv3-python` skipped, `prototypes/editorial_corpus-citeguard` quarantined); `${HOME}/src/editorial_corpus/.factory/` (`chmod 700/600` outside `www/`, `allow_public_release=False`).
- **Air-Gapped Holdout Vault:** `~/.local/share/tqr/holdout_vault/` (`chmod 700/600`, `runners/run_tier1_holdouts.py`, `locks/*_test_lock.json`) executing `13/13` scenarios (`MJ-H1..4`, `MG-H1..5`, `editorial_corpus-H1..4`) without exposing secret oracle tests to worker worktrees.

## 2. Live Forge SSE & Zero-CDN `ForgePhoria3D` (`commit 69d8c10`)
`http://<bind_host>:8001/dashboard#forge` runs real-time reactive updates without external CDNs (`FORGE_SECURITY_HEADERS`: `default-src 'self'; connect-src 'self'`, zero `.innerHTML`):
- **Backend Pulse & SSE (`src/tqr/forge/{db.py,router.py}`):** `ForgeDatabase.get_live_state_cursor()` drives `GET /api/v1/forge/pulse` and `GET /api/v1/forge/events` (`text/event-stream`, uncompressed by `GZipMiddleware`).
- **Frontend (`src/tqr/forge/ui_assets.py`):** `initForgeLiveStream()` uses relative `EventSource('/api/v1/forge/events')` with `document.startViewTransition` and `.forge-card-flash` while deferring DOM swaps during `isDragging`; `ForgePhoria3D` renders an interactive 3D `<canvas id="forge-phoria-canvas">` conveyor radar.

## 3. Software Factory v2027 REST Router & 22-Pillar Live Sync (`commit 4e54e94`)
- **Factory Router ([`factory_routes.py`](../../../src/tqr/server/factory_routes.py)):** `22` paths / `23` operations (`tags=["software-factory"]`) exposing `overview`, `lines`, `lines/{line_slug}`, `bureau/{lines,validate,simulate,scan}`, `conveyor/{waves,speculative-gate}`, `ofs/{export,validate}` (`HTTP 400` on invalid manifests), `autonomy/evaluate`, `evidence`, `evidence/verify`, `holdouts/status`, `formal/check`, `loops/doctor`, `sre/{pr-control,deploy-plan}`, `quarantine`, `schedule`, and `daemon/run-once`. Enforces `_require_loopback`, `require_execution_access` on mutations, and `try ... finally: .close()` on `FactorySchedulerDaemon` / `AndonQuarantineLedger`.
- **22-Pillar Sync ([`framework_sync_routes.py`](../../../src/tqr/server/framework_sync_routes.py)):** `30` routes across `framework-sync` (`/api/v1/framework/{manifest,parity}` -> `100.0%` parity across all `22` pillars, `missing_pillars: []`), `domains-okf`, `orbit-portfolio`, `palace-cortex`, `security-gate0` (path-jailed via `validate_search_roots`), `quality-science`, `linguistics-eloquence` (`orthography`), `decision-governance`, `orchestration-teams`, and `core-runtime` (`compute`, `wsl`, `resources`, `pause-effect`).
- **Dashboard Consoles ([`factory_ui_assets.py`](../../../src/tqr/server/factory_ui_assets.py)):** `#panel-factory` and `#panel-framework` integrated into [`dashboard.py`](../../../src/tqr/server/dashboard.py) with Primer Dark/Light tokens and zero `.innerHTML`.

## 4. Zero-CDN OpenAPI 3.1.0 Reference Portal (`httpx2`-Native)
- **Portal Engine ([`openapi_reference.py`](../../../src/tqr/server/openapi_reference.py)):** Replaces CDN Swagger UI on `/docs`, `/redoc`, and `/api-reference` with a Zero-CDN 3-column interactive reference (`jsonSchemaDialect: 2020-12`, **`394` paths**, **`437` operations**, **`6` `x-tagGroups`**, **`17` tags**, **`0` untagged**), plus `/openapi.json`, `/openapi.yaml`, `/api-reference.md`, and `Accept: text/markdown` (`18/18` Cloudflare Level-5 in [`agent_readiness.py`](../../../src/tqr/server/agent_readiness.py)).
- **Multi-Language `x-codeSamples`:** Every operation (`100%`) ships ready-to-run snippets in **`Bash (cURL)`**, **`Python (httpx2)`** (`pydantic/httpx2` `v2.16.0`, banning unmaintained `httpx`), and **`Rust (reqwest + tokio)`**.

## 5. Linked SDD Spec & Plan
- `SDD Spec: Live Server & OpenAPI 3.1 Reference` (`AC-1..AC-12`)
- `SDD Plan: Live Server & OpenAPI 3.1 Reference` (`# Spec §3.1..§3.5`)

## 6. v2027.01.07 Three-Surface Consolidation, Modular `os_api` & Closed-Loop Self-Healing
- **Three Isolated Web Surfaces:** `/os` (`X-TQR-UI-Variant: os-2027`, `<16 KB` shell, 30 zero-CDN ESM modules, `html[data-surface="os-2027"]` CSS scoping, full 22/22 pillar `#view=framework` tab), `/` & `/dashboard` (`classic-enhanced`, `<15 ms` warm SLA, SHA-256 CSP, `>= 2.5 s` throttled topbar telemetry), and immutable `/dashboard?legacy=1` (`classic-frozen`, `0` `/assets/os/*`, `CSS1Compat` doctype guard). Full guide: [`TQR_OS_2027_ARCHITECTURE.md`](../../../docs/TQR_OS_2027_ARCHITECTURE.md).
- **Modular `os_api/*` Backend:** Split 3,818L `os_routes.py` into a 70L compatibility facade + 11 acyclic modules (`src/tqr/server/os_api/*`, all `<= 790L`), scoped `_TtlCache` (`resolve_tqr_home()` + DB env vars, `max_entries=512`, wired to `get_subsystem_ttl()`), and central Ring-0 auth + security-header middleware in `app.py`.
- **OpenAPI 3.1 Portal Upgrades:** Preserves `FORGE_SECURITY_HEADERS` and all `17` `CANONICAL_TAGS`, distributes `44` `/api/v1/os/*` operations across canonical tags, caches `/openapi.yaml` (`~3.8 s -> ~10 ms`), removes hardcoded host URLs, adds back-links to `/os`, `/os#view=framework`, and `/dashboard?legacy=1`, and advertises `/os` in `agent_readiness.py`.
- **W3C Observability & Closed-Loop Self-Healing:** Mounts `install_observability(app)` with `_should_write_disk_logs()` (zero pytest prod-log pollution), `--no-access-log` in systemd, `*prompt*` privacy exclusion + monotonic integer `seq` + cooperative SSE in `status_routes.py`, read-only 5s-cached `GET /api/v1/telemetry/snapshot`, and persistent `os_self_healing_issues` (`tracked -> remediated -> verified / regressed`) driven by `POST /api/v1/os/telemetry/self-heal` (`run_cycle` / `verify_all`).
