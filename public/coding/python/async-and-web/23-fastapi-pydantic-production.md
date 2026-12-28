---
type: Reference
title: FastAPI + Pydantic V2 Production Patterns (2026)
description: Why → This is your daily web stack. Production-grade is the gap between "works in dev" and "scales to multiple workers with proper lifespan, DI, async DB, and observability.".
tags:
- tqr
- coding
- python
- async-and-web
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: L3
tqr_version: 2026.11.13
---

# FastAPI + Pydantic V2 Production Patterns (2026)

> **Scope:** FastAPI 0.136+, Pydantic V2, async DB, msgspec/orjson, Litestar comparison.

**Why →** This is your daily web stack. Production-grade is the gap between "works in dev" and "scales to multiple workers with proper lifespan, DI, async DB, and observability."

---

## Current versions (May 2026)

| Lib | Version | Note |
|---|---|---|
| FastAPI | 0.136.3 | Pydantic v1 shim deprecated |
| Pydantic | 2.13.3 | pydantic-core in Rust |
| Starlette | 1.0 | `on_event` removal pending |
| Litestar | 2.21.x (LTS 2.x) | msgspec-based competitor |
| msgspec | 0.21.1 | 10-80× alternatives per README |
| orjson | 3.11.9 | Rust JSON serializer |

---

## Pydantic V2 — what changed from V1

| V1 | V2 |
|---|---|
| `.dict()` | `.model_dump()` |
| `.json()` | `.model_dump_json()` |
| `.parse_obj()` | `.model_validate()` |
| `.schema()` | `.model_json_schema()` |
| `Config` inner class | `model_config = ConfigDict(...)` |
| `@validator` | `@field_validator` |
| `@root_validator` | `@model_validator` |

**Speed:** 3–50× faster validation (pydantic-core in Rust).

```python
# pet-project/api/schemas.py
# Why: extra='forbid' catches typos; reasoning-first field order helps when LLMs generate
from pydantic import BaseModel, ConfigDict, Field
from typing import Annotated

class FeedstockResponse(BaseModel):
    model_config = ConfigDict(extra='forbid', frozen=True)
    feedstock: str = Field(description="conda-forge feedstock name")
    version: str
    dependencies: list[str] = Field(default_factory=list)
    rationale: Annotated[str | None, Field(description="why these deps")] = None
```

---

## Dependency injection — the `Annotated` pattern

**Why →** `Annotated[T, Depends(...)]` is mypy-clean and `ty`-friendly. `= Depends(...)` is the older pattern that breaks type checkers.

```python
# pet-project/api/deps.py
# Why: reusable typed dependency; tests can override via app.dependency_overrides
from typing import Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from .db import get_session

DBSession = Annotated[AsyncSession, Depends(get_session)]

# pet-project/api/routes.py
@router.get("/feedstocks/{name}")
async def get_feedstock(name: str, db: DBSession) -> FeedstockResponse:
    return await crud.get_feedstock(db, name)
```

---

## Lifespan events (replaces deprecated `on_event`)

```python
# pet-project/api/main.py
# Why: lifespan handles startup + shutdown atomically; better than two @app.on_event
from contextlib import asynccontextmanager
from fastapi import FastAPI

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.engine = create_async_engine(settings.db_url, pool_size=10)
    app.state.http_client = httpx.AsyncClient()
    yield
    await app.state.http_client.aclose()
    await app.state.engine.dispose()

app = FastAPI(lifespan=lifespan)
```

---

## BackgroundTasks vs proper queues

| Use BackgroundTasks for | Use SQS/Celery/ARQ for |
|---|---|
| Same-process fire-and-forget | Retryable work |
| < 1 second tasks | > 1 second tasks |
| Logging, cache invalidation, email | Long-running, idempotent, scheduled |
| Loss-tolerant | Cannot lose |

**For the conda graph service:** any graph rebuild → SQS. Send an "updated" webhook → BackgroundTasks.

---

## Async DB (SQLAlchemy 2.0 + asyncpg)

```python
# pet-project/db.py
# Why: short-lived session per request; expire_on_commit=False avoids re-fetch
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

engine = create_async_engine(
    "postgresql+asyncpg://app:pwd@db/app",
    pool_size=10, max_overflow=20,
    pool_pre_ping=True, pool_recycle=1800,
)
SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_session():
    async with SessionLocal() as session:
        yield session
```

See [28-database-patterns.md](../systems-and-data/28-database-patterns.md) for the full DB playbook.

---

## OpenAPI 3.1 + JSON Schema 2020-12

FastAPI 0.115+ emits OpenAPI 3.1 by default (matches Pydantic V2 JSON Schema). This unlocks:
- schemathesis 4.x contract testing (see [25-testing-pyramid.md](../testing-and-verification/25-testing-pyramid.md))
- Better client codegen (openapi-python-client)
- Discriminated unions in spec

---

## Performance — when to use orjson / msgspec

```python
# pet-project/api/main.py
# Why: orjson is the fastest stdlib-compatible JSON; default response class change is 1 LoC
from fastapi.responses import ORJSONResponse

app = FastAPI(default_response_class=ORJSONResponse)
```

For hot endpoints with simple schemas, consider migrating *that endpoint* to Litestar + msgspec (10-80× JSON throughput). Don't rewrite the whole app.

---

## FastAPI vs Litestar — decision table

| Criterion | FastAPI | Litestar |
|---|---|---|
| Validation | Pydantic V2 (Rust) | msgspec (C) |
| JSON speed | Fast | Faster (msgspec) |
| Ecosystem | Massive | Smaller, mature |
| Built-in | Minimal | Sessions, caching, OTel, SQLA plugin, HTMX |
| Type system | Pydantic models | dataclasses, TypedDict, msgspec, Pydantic |
| LTS | Continuous | Strict semver + LTS |
| **Default** | **Public APIs, CRUD, ecosystem-heavy** | **Internal high-throughput, type-diversity** |

For the conda graph service (mixed internal/public, ecosystem-heavy): **stay on FastAPI**. Migrate single hot endpoints to Litestar only when measured improvement >30%.

---

## Middleware ordering (gotcha)

Order matters — outermost first.

```python
# Why: CORS outermost; auth inside CORS; tracing innermost (sees real route)
app.add_middleware(CORSMiddleware, allow_origins=settings.origins)
app.add_middleware(AuthMiddleware)
app.add_middleware(OpenTelemetryMiddleware)
```

---

## Closing sections

**Lesson →** FastAPI + Pydantic V2 is production-ready in 2026 for the vast majority of services. The "rewrite to Litestar" temptation is rarely worth it unless you have measured a specific bottleneck on JSON-heavy paths.

**For future →** When `ty` stabilizes, the `Annotated[T, Depends(...)]` pattern becomes 80× faster to type-check. Adopt it everywhere now.

**Automate it →** `conda-helpers/api/openapi_diff.py` — diffs generated OpenAPI spec across releases; flags breaking changes in CI.

**Watch out for →**
1. Using `.dict()` / `.json()` in V2 code. They emit deprecation warnings.
2. Forgetting `expire_on_commit=False` — every commit re-fetches all attributes.
3. BackgroundTasks for anything retryable. Use a real queue.
4. `app.on_event("startup")` — removed in next Starlette. Use lifespan.

**Post-mortem →** Slow endpoint? Order of checks: 1) DB query plan, 2) Pydantic serialization (try orjson), 3) middleware overhead, 4) network. Almost never FastAPI itself.

**Utility improvement →** `conda-helpers/api/{openapi_diff.py, pydantic_v1_to_v2.py, lifespan_template.py}`.

**Docs →** This playbook lives at `~/leadership/docs/reference/23-fastapi-pydantic-production.md`.
