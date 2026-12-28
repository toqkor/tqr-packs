---
type: Reference
title: 'Phase 2 Walkthrough: API + Persistence'
description: 'Phase 1 ended last week. Phase 1 retrospective is honest: you shipped 75% of what you committed to. Three GoF refactors became one. The week-7 real-data detour ate the budget. Good.'
tags:
- tqr
- coding
- python
- masterpiece-project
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

# Phase 2 Walkthrough: API + Persistence

> **Period:** Months 3–4 (~50 hours over 8 weeks) | **What ships:** FastAPI service backed by Postgres, returning build orders for 1000+ feedstocks via REST

---

## Where you are now

Phase 1 ended last week. Phase 1 retrospective is honest: you shipped 75% of what you committed to. Three GoF refactors became one. The week-7 real-data detour ate the budget. Good — that's calibration data for Phase 2.

The repo has a working CLI. `condagraph build-order ~/conda-forge/feedstocks` returns valid output in under a second. But the CLI is a tool you run from your laptop. Phase 2 turns it into a service that runs continuously. That's the difference between a script and a system, and Staff engineers operate systems.

Crucially, you do *not* rewrite Phase 1's code. You wrap it. `kahn.py`, `graph.py`, and `models.py` are stable. The Phase 2 work is adding a persistence layer, an HTTP layer, observability, and contract tests on top.

---

## Week 1 (month 3): The spec, sharper still

Spec for Phase 2, in `docs/specs/api-and-persistence.md`:

```markdown
# API + Persistence — Spec

## Intent
Turn the Phase 1 CLI into a FastAPI service backed by PostgreSQL. Feedstock metadata
is ingested once (from a local clone), persisted, then served via REST endpoints.

## In scope
- FastAPI service exposing: GET /feedstocks, GET /feedstocks/{name},
  GET /feedstocks/{name}/deps, GET /build-order?packages=...
- PostgreSQL persistence via SQLAlchemy 2.0 async + asyncpg
- Alembic migrations
- OpenTelemetry traces on every request + DB query
- schemathesis contract tests in CI
- testcontainers-Postgres for component tests
- Linux-64 only (Phase 3 broadens)

## Out of scope
- DynamoDB (Phase 3)
- AWS deployment (Phase 3)
- Multi-platform (Phase 3)
- Auth (Phase 3 if needed)
- Caching layer (only if measured slow)

## Acceptance criteria
1. `docker compose up` starts the service + Postgres + Jaeger locally
2. Loading 3000 conda-forge feedstocks completes in <60s
3. GET /build-order?packages=numpy,scipy,pandas returns valid topo order
4. p99 latency <200ms for typical queries (measured on local docker compose)
5. `schemathesis run` against the OpenAPI spec passes with zero errors
6. mypy --strict clean across new code

## Non-functional
- Async-first (no sync ORM calls in request path)
- Connection pool sized for 10 base + 20 overflow
- Migrations forward and backward clean
```

Notice the explicit "out of scope" entries. Auth, caching, DynamoDB — all real concerns, all deferred. **BSSN means saying no in the spec, not in the code review.**

---

## Week 2: SQLAlchemy 2.0 typed models

The shape of the persistence layer comes first. Three tables: `feedstocks`, `dependencies`, and `ingestion_runs` (track when data was loaded). I'll show the models in full because the `Mapped[]` typing pattern is the part that teaches most:

```python
# src/condagraph/db/models.py
# Why: SQLAlchemy 2.0 Mapped[] typed style; works with mypy --strict and ty
from datetime import datetime, UTC
from typing import Optional
from sqlalchemy import String, ForeignKey, DateTime, UniqueConstraint, Index
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase):
    pass

class Feedstock(Base):
    __tablename__ = "feedstocks"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    recipe_path: Mapped[str] = mapped_column(String(1000))
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
        index=True,
    )

    deps: Mapped[list["Dependency"]] = relationship(
        back_populates="feedstock",
        cascade="all, delete-orphan",
        lazy="raise",  # force explicit selectinload; surfaces N+1 bugs
    )

class Dependency(Base):
    __tablename__ = "dependencies"

    id: Mapped[int] = mapped_column(primary_key=True)
    feedstock_id: Mapped[int] = mapped_column(ForeignKey("feedstocks.id"), index=True)
    package: Mapped[str] = mapped_column(String(200), index=True)
    constraint: Mapped[Optional[str]] = mapped_column(String(200))
    dep_type: Mapped[str] = mapped_column(String(20))  # 'host' | 'run' | 'build'

    feedstock: Mapped["Feedstock"] = relationship(back_populates="deps")

    __table_args__ = (
        UniqueConstraint("feedstock_id", "package", "dep_type",
                         name="uq_dep_per_feedstock"),
        Index("ix_dep_package_lookup", "package"),  # for reverse-dep queries
    )

class IngestionRun(Base):
    __tablename__ = "ingestion_runs"

    id: Mapped[int] = mapped_column(primary_key=True)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(UTC),
    )
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    feedstock_count: Mapped[int] = mapped_column(default=0)
    success: Mapped[bool] = mapped_column(default=False)
```

Three decisions worth pausing on:

**`lazy="raise"` on the relationship.** Default SQLAlchemy lazy-loads relationships, which gives you N+1 query bugs *invisibly*. `lazy="raise"` turns silent lazy-loads into loud exceptions. Now every access to `feedstock.deps` must come from an explicit `selectinload`. The cost is one annotation; the benefit is N+1 bugs cannot hide.

**The `dep_type` field as a string, not an enum.** I considered a Postgres enum or Python enum. Both are tempting. Both make migrations painful when you eventually add a fourth type. A `String(20)` field with a CHECK constraint added in the migration is simpler and migrates cleanly. ADR 0007 records this.

**`Optional[str]` instead of `str | None`.** Cosmetic. Both work. I picked `Optional` here because SQLAlchemy 2.0 docs use it; consistency with the framework you're calling beats consistency with the rest of your codebase.

---

## Week 3: Async sessions and the engine pattern

The engine setup is small but has more sharp edges than it looks like:

```python
# src/condagraph/db/session.py
# Why: one AsyncEngine per process; short-lived AsyncSession per request
from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from condagraph.config import settings

def make_engine(url: str | None = None) -> AsyncEngine:
    """Factory so tests can pass their own URL (testcontainers Postgres)."""
    return create_async_engine(
        url or settings.database_url,
        pool_size=10,
        max_overflow=20,
        pool_timeout=30,
        pool_recycle=1800,
        pool_pre_ping=True,
        echo=False,
    )

# Module-level engine for the production app
engine: AsyncEngine = make_engine()

SessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,  # critical: avoids re-fetch on every commit
)

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency; one session per request, rolled back on error."""
    async with SessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise

@asynccontextmanager
async def session_scope():
    """For non-FastAPI callers (CLI ingest, scripts)."""
    async with SessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
```

Four production patterns living in 30 lines:

1. **Factory function for the engine.** `make_engine(url)` lets tests construct an engine pointing at a testcontainers Postgres instance, while the production app uses the module-level one with the configured URL.
2. **`expire_on_commit=False`.** Without this, every commit invalidates all loaded objects, causing surprise re-fetches when you read attributes after commit. This is the single most common SQLAlchemy 2.0 footgun.
3. **`get_session` as an async generator.** FastAPI's DI system handles `yield` correctly; the rollback-on-exception pattern means request handlers don't have to remember to roll back.
4. **A separate `session_scope` context manager.** Same logic, but for CLI scripts that aren't going through FastAPI. The CLI ingestor (week 4) uses this.

---

## Week 3 cont: Alembic, and the first migration

Initialize Alembic with the async template:

```console
$ uv run alembic init -t async migrations
```

Edit `migrations/env.py` to import the `Base` and point at the async engine:

```python
# migrations/env.py — relevant section
from condagraph.db.models import Base
from condagraph.db.session import make_engine

target_metadata = Base.metadata

def run_migrations_online() -> None:
    connectable = make_engine()
    # ... rest of standard async template ...
```

Generate the first migration:

```console
$ uv run alembic revision --autogenerate -m "initial schema"
```

The generated file is *almost* right. Auto-generation misses two things you fix manually:

1. **The CHECK constraint on `dep_type`** isn't generated from the model. Add it by hand:

```python
# migrations/versions/0001_initial_schema.py — manual addition
op.create_check_constraint(
    "ck_dep_type_valid",
    "dependencies",
    "dep_type IN ('host', 'run', 'build')",
)
```

2. **The reverse-dep index** uses Postgres-specific functionality (descending, partial). Auto-gen produces a vanilla index. Replace it:

```python
op.create_index(
    "ix_dep_package_lookup",
    "dependencies",
    ["package"],
    postgresql_using="btree",
)
```

ADR 0008 (in the same week) documents the migration philosophy:

> Every auto-generated Alembic revision must be reviewed and tested by running
> `alembic upgrade head && alembic downgrade base && alembic upgrade head` in CI
> before merge. Auto-gen is the assistant, not the author.

That ADR survived three Phase 3 schema changes intact. ADRs that survive the future are the ones that capture *philosophy*, not specifics.

---

## Week 4: The reality day, two weeks earlier than last phase

Phase 1's retro said: "build in a reality day by week 4 instead of week 7." So week 4 of Phase 2 is the day I bridge the new persistence layer to the Phase 1 ingest code and run it on real data.

The bridge function:

```python
# src/condagraph/db/ingest.py
# Why: persist Phase 1's parsed Feedstock objects to Postgres
from collections.abc import Iterable
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from condagraph.models import Feedstock as DomainFeedstock
from condagraph.db.models import Feedstock as DBFeedstock, Dependency, IngestionRun

async def persist_feedstocks(session: AsyncSession, feedstocks: Iterable[DomainFeedstock]) -> int:
    """Bulk-persist parsed feedstocks. Returns count."""
    run = IngestionRun()
    session.add(run)
    await session.flush()

    count = 0
    for fs in feedstocks:
        db_fs = DBFeedstock(
            name=fs.name.strip(),
            recipe_path=str(fs.recipe_path),
        )
        for dep_type, deps in [("host", fs.deps_host), ("run", fs.deps_run), ("build", fs.deps_build)]:
            for dep in deps:
                db_fs.deps.append(Dependency(
                    package=dep.name,
                    constraint=dep.constraint,
                    dep_type=dep_type,
                ))
        session.add(db_fs)
        count += 1

    from datetime import datetime, UTC
    run.feedstock_count = count
    run.finished_at = datetime.now(UTC)
    run.success = True
    return count
```

Run it on the same 3000-feedstock checkout that Phase 1 used. What happens?

**A unique-constraint violation.** The same feedstock appeared twice in the checkout — once under `feedstocks/numpy/` and once under `feedstocks/numpy-feedstock/`. Phase 1's CLI silently took both. The DB layer refused.

This is the right behavior. The fix isn't "remove the unique constraint" — it's "deduplicate at ingest time, log the conflict." I added a deduplication step and a structured log line for each conflict. Two real conda-forge feedstocks were affected; they have legitimate naming history (renames). I added them to `docs/known_data_issues.md`.

The other surprise: ingest took 18 seconds. The spec said <60s. Acceptable, but I noticed the SQL trace showed `INSERT` per row. Switching to `session.add_all()` with `flush()` per 100 reduced it to 4.2 seconds.

**The discipline that paid off here:** OpenTelemetry was instrumented from week 3 (next section), so I could see the per-row inserts in Jaeger immediately. Without that, I would have profiled with `cProfile` and probably blamed Pydantic.

---

## Week 5: FastAPI and the lifespan pattern

The service is small. Here's the entrypoint:

```python
# src/condagraph/api/main.py
# Why: lifespan replaces deprecated on_event; OTel instrumentation auto-applies
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import ORJSONResponse
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor

from condagraph.api.routes import router
from condagraph.api.observability import setup_otel
from condagraph.db.session import engine

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup + shutdown lifecycle."""
    setup_otel(service_name="condagraph-api")
    SQLAlchemyInstrumentor().instrument(engine=engine.sync_engine)
    yield
    await engine.dispose()

app = FastAPI(
    title="CondaGraph",
    version="0.2.0",
    lifespan=lifespan,
    default_response_class=ORJSONResponse,
)

FastAPIInstrumentor.instrument_app(app)
app.include_router(router)
```

The DI layer:

```python
# src/condagraph/api/deps.py
# Why: Annotated[T, Depends(...)] is mypy-clean; reusable typed aliases
from typing import Annotated
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession
from condagraph.db.session import get_session

DBSession = Annotated[AsyncSession, Depends(get_session)]
```

The routes module:

```python
# src/condagraph/api/routes.py
# Why: thin handlers; enterprise logic stays in crud/services modules
from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from pydantic import BaseModel

from condagraph.api.deps import DBSession
from condagraph.db.models import Feedstock as DBFeedstock
from condagraph.kahn import kahn_sort, Cycle

router = APIRouter(prefix="/v1")

class FeedstockOut(BaseModel):
    name: str
    deps_host: list[str]
    deps_run: list[str]
    deps_build: list[str]

class BuildOrderOut(BaseModel):
    order: list[str]

@router.get("/feedstocks/{name}", response_model=FeedstockOut)
async def get_feedstock(name: str, db: DBSession) -> FeedstockOut:
    result = await db.execute(
        select(DBFeedstock)
        .options(selectinload(DBFeedstock.deps))
        .where(DBFeedstock.name == name)
    )
    fs = result.scalar_one_or_none()
    if fs is None:
        raise HTTPException(404, f"feedstock '{name}' not found")
    return FeedstockOut(
        name=fs.name,
        deps_host=[d.package for d in fs.deps if d.dep_type == "host"],
        deps_run=[d.package for d in fs.deps if d.dep_type == "run"],
        deps_build=[d.package for d in fs.deps if d.dep_type == "build"],
    )

@router.get("/build-order", response_model=BuildOrderOut)
async def build_order(
    db: DBSession,
    packages: list[str] = Query(..., min_length=1, max_length=100),
) -> BuildOrderOut:
    result = await db.execute(
        select(DBFeedstock)
        .options(selectinload(DBFeedstock.deps))
        .where(DBFeedstock.name.in_(packages))
    )
    feedstocks = result.scalars().all()
    if not feedstocks:
        raise HTTPException(404, "no matching feedstocks")

    graph = {
        fs.name: {d.package for d in fs.deps} & set(packages)
        for fs in feedstocks
    }
    sorted_result = kahn_sort(graph)
    if isinstance(sorted_result, Cycle):
        raise HTTPException(409, f"cycle detected: {sorted_result}")
    return BuildOrderOut(order=list(sorted_result.order))
```

Two things to notice:

**The route handlers call Phase 1's `kahn_sort` unchanged.** Phase 1 wasn't wasted work; it became the algorithmic core. The wrapping discipline pays off.

**The `selectinload` is explicit.** Recall the model has `lazy="raise"`. If I forgot `selectinload(DBFeedstock.deps)`, the route would crash on the first `fs.deps` access. The error is loud, immediate, fixable in one line. Better than a silent N+1.

---

## Week 6: OpenTelemetry, real backend

Until now, traces went to console. Week 6 wires to Jaeger via docker-compose:

```yaml
# docker-compose.yml
# Why: one command brings up the full local stack
services:
  api:
    build: .
    ports: ["8000:8000"]
    environment:
      DATABASE_URL: postgresql+asyncpg://app:pwd@db/condagraph
      OTEL_EXPORTER_OTLP_ENDPOINT: http://jaeger:4317
      OTEL_SERVICE_NAME: condagraph-api
    depends_on: [db, jaeger]

  db:
    image: postgres:17-alpine
    environment:
      POSTGRES_USER: app
      POSTGRES_PASSWORD: pwd
      POSTGRES_DB: condagraph
    ports: ["5432:5432"]

  jaeger:
    image: jaegertracing/all-in-one:latest
    ports: ["16686:16686", "4317:4317"]
```

The OTel setup module:

```python
# src/condagraph/api/observability.py
# Why: one provider per process; OTLP exporter to local Jaeger or remote backend
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.resources import Resource

def setup_otel(service_name: str) -> None:
    provider = TracerProvider(resource=Resource.create({"service.name": service_name}))
    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter(insecure=True)))
    trace.set_tracer_provider(provider)
```

`docker compose up`, hit `/v1/feedstocks/numpy` from another terminal, open `http://localhost:16686`. You see one trace with three spans: HTTP request → DB query (with the actual SQL) → response serialization. The Pydantic serialization span shows ~2ms; the DB query shows ~8ms. The 200ms p99 target is comfortable.

This is the moment you understand observability emotionally. You can *see* what your service is doing in production-shaped form. Three months from now, when a Lambda is timing out at 28s, this same backend will show you exactly which span is the culprit. Investment pays back manyfold.

---

## Week 7: testcontainers + schemathesis

Component tests use real Postgres, not SQLite:

```python
# tests/conftest.py
# Why: real Postgres catches type-coercion bugs SQLite hides
import pytest
import pytest_asyncio
from testcontainers.postgres import PostgresContainer
from sqlalchemy.ext.asyncio import AsyncSession
from condagraph.db.session import make_engine, SessionLocal
from condagraph.db.models import Base

@pytest.fixture(scope="session")
def postgres_url():
    with PostgresContainer("postgres:17-alpine") as pg:
        # asyncpg URL form
        url = pg.get_connection_url().replace("psycopg2", "asyncpg")
        yield url

@pytest_asyncio.fixture
async def db(postgres_url):
    engine = make_engine(postgres_url)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    async with SessionLocal.configure(bind=engine)() as session:
        yield session
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()
```

A typical test against this fixture:

```python
# tests/test_persistence.py
import pytest
from condagraph.db.ingest import persist_feedstocks
from condagraph.models import Feedstock, Dependency

@pytest.mark.asyncio
async def test_persist_then_query(db):
    fs = Feedstock(
        name="numpy",
        recipe_path="/tmp/r.yaml",
        deps_host=(Dependency(name="python"),),
    )
    count = await persist_feedstocks(db, [fs])
    await db.commit()

    from sqlalchemy import select
    from sqlalchemy.orm import selectinload
    from condagraph.db.models import Feedstock as DBFeedstock

    result = await db.execute(
        select(DBFeedstock).options(selectinload(DBFeedstock.deps))
        .where(DBFeedstock.name == "numpy")
    )
    fetched = result.scalar_one()
    assert fetched.name == "numpy"
    assert len(fetched.deps) == 1
    assert fetched.deps[0].package == "python"
```

schemathesis runs against the live API:

```yaml
# .github/workflows/ci.yml — relevant job
contract-tests:
  runs-on: ubuntu-latest
  services:
    postgres:
      image: postgres:17-alpine
      env:
        POSTGRES_PASSWORD: pwd
        POSTGRES_USER: app
        POSTGRES_DB: condagraph
      ports: ['5432:5432']
  steps:
    - uses: actions/checkout@v4
    - uses: astral-sh/setup-uv@v8
    - run: uv sync --all-groups
    - run: uv run alembic upgrade head
      env:
        DATABASE_URL: postgresql+asyncpg://app:pwd@localhost/condagraph
    - run: uv run uvicorn condagraph.api.main:app --port 8000 &
    - run: sleep 3 && curl -f http://localhost:8000/openapi.json
    - run: |
        uv run schemathesis run http://localhost:8000/openapi.json \
          --checks all \
          --hypothesis-suppress-health-check=filter_too_much
```

schemathesis caught two bugs the first time it ran:

1. **A 500 instead of 404.** When `/v1/feedstocks/{name}` was called with `name=""`, the route returned 500 (Pydantic validation error) instead of 422 (FastAPI's correct response for bad input). Fix: add `min_length=1` to the path param.
2. **An undocumented 409.** The build-order route can return 409 (cycle detected), but the OpenAPI spec didn't declare it. schemathesis flagged the response shape mismatch. Fix: add `responses={409: {"model": ErrorOut}}` to the route decorator.

Both bugs would have shown up in production months later. schemathesis is genuinely property-based testing for APIs — and it integrates cleanly with the rest of the pipeline.

---

## Week 8: Polish, retro, blog post

End-of-phase tasks:

- Coverage: 89% line, 86% branch. (Same range as Phase 1; consistent.)
- Mutation testing: 92% on critical modules.
- Two blog posts drafted: *"FastAPI + Pydantic V2 + SQLAlchemy 2.0 async — what changed since 2023"* (post #4) and *"schemathesis in CI: contract tests you actually run"* (post #5). Post #4 published.
- Phase 2 retro written.

The retro:

```markdown
# Phase 2 Retrospective

## What I committed to
- FastAPI service, Postgres async, schemathesis in CI, OTel traces
- p99 <200ms, ingest <60s

## What I shipped
- All of the above ✓
- Ingest 4.2s (10× faster than target) — bulk insert trick
- One real bug found by schemathesis (the empty-name 500)
- Two ADRs more than planned (Alembic philosophy, lazy=raise)

## Variance and what it teaches
The reality-day-in-week-4 worked exactly as Phase 1's retro predicted. The
ingest bug was found Tuesday of week 4 instead of week 7. Estimated savings:
two weeks compressed into one day.

OTel from week 3 saved time when the slow-insert bug showed up. The pattern
"instrument from day 1" should be standing rule for Phase 3.

Schemathesis caught two real bugs. ROI on adding it: ~3 hours of setup,
saved an unknown number of production bug hours.

Phase 3 begins with a healthy lead time and a working local-docker-compose
deployment that mirrors what AWS will look like.
```

---

## What's in the repo at end of Phase 2

```
condagraph/
├── docker-compose.yml                ← new
├── Dockerfile                        ← new
├── migrations/                       ← new (Alembic)
│   ├── env.py
│   └── versions/
│       ├── 0001_initial_schema.py
│       └── 0002_add_ingestion_runs.py
├── docs/
│   ├── specs/api-and-persistence.md
│   ├── adr/{0006-postgres-vs-ddb.md, 0007-dep-type-string.md,
│   │       0008-alembic-philosophy.md, 0009-otel-from-day-1.md,
│   │       0010-lazy-raise.md}
│   ├── reflections/2026-08.md … 2026-09.md
│   ├── retrospectives/phase-2.md
│   └── known_data_issues.md
├── src/condagraph/
│   ├── api/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── routes.py
│   │   ├── deps.py
│   │   └── observability.py
│   ├── db/
│   │   ├── __init__.py
│   │   ├── models.py
│   │   ├── session.py
│   │   └── ingest.py
│   └── ... (Phase 1 modules unchanged)
└── tests/
    ├── test_persistence.py
    ├── test_api_contract.py
    └── ... (Phase 1 tests unchanged)
```

About 1500 lines of Python total (up from 800). Markdown ratio holds: ~2000 lines of specs/ADRs/reflections.

The Phase 1 modules are unchanged. **That's the most important sentence in this whole phase.** It means the layering held; the Phase 2 work is genuinely additive. When Phase 3 starts, you'll do the same to the Phase 2 modules.

---

## Closing sections

**Lesson →** Phase 2's biggest win was instrumenting OpenTelemetry from week 3, *before* any performance problem appeared. When the slow-insert issue showed up in week 4, the cause was visible in 30 seconds because the traces were already there. The general rule: **observability before optimization, always**.

**For future →** Phase 3 moves this same architecture to AWS. The CDK stack you'll build mirrors `docker-compose.yml`. The mental model "Postgres ↔ DynamoDB single-table" is the only translation work; everything else (FastAPI, Pydantic, OTel) ports unchanged.

**Automate it →** Extend `conda-helpers/learning/`:

```python
# conda-helpers/aws/migration_check.py
# Why: catch Alembic auto-gen drift before merge
import subprocess
def check_migration_round_trip() -> bool:
    """Run upgrade → downgrade → upgrade; fail if any errors."""
    cmds = [["alembic", "upgrade", "head"],
            ["alembic", "downgrade", "base"],
            ["alembic", "upgrade", "head"]]
    for cmd in cmds:
        result = subprocess.run(cmd, capture_output=True)
        if result.returncode != 0:
            print(result.stderr.decode())
            return False
    return True
```

Wire into the `ci.yml` workflow.

**Watch out for →**
1. Skipping `expire_on_commit=False`. The default re-fetches everything after every commit; you'll see "session is detached" errors at random.
2. Lazy-loaded relationships without `lazy="raise"`. N+1 hides until production.
3. testcontainers replaced by SQLite "for speed." Postgres-specific bugs will find you in production instead.
4. Skipping schemathesis because "I write tests for all my endpoints." schemathesis tests endpoints you *don't* know about — undocumented status codes, edge-case payloads. Different testing layer.
5. Auto-gen Alembic migrations merged without review. CHECK constraints, partial indexes, GIN — auto-gen misses them.

**Post-mortem →** When a route returns the wrong status code: was it `min_length`/`max_length` missing on a path param? Was an exception type not mapped to an HTTPException? Was the OpenAPI spec missing a declared response? Each is fixable in one PR; schemathesis catches all three.

**Utility improvement →** `conda-helpers/db/{migration_check.py, session_template.py}` (the engine + session pattern packaged as a paste-ready template).

**Docs →** This walkthrough lives at `~/leadership/docs/reference/42-phase-2-walkthrough.md`. Read [43-phase-3-walkthrough.md](43-phase-3-walkthrough.md) on the Monday before month 5 starts.
