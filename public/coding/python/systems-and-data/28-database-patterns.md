---
type: Reference
title: Database Patterns for Python (2026)
description: 'Why → Most production bugs eventually trace to the DB layer: pool exhaustion, N+1 queries, missing indexes, migration races. Getting the patterns right at the start saves quarters.'
tags:
- tqr
- coding
- python
- systems-and-data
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

# Database Patterns for Python (2026)

> **Scope:** SQLAlchemy 2.0 async, asyncpg, Alembic, SQLModel, pgvector, connection pooling.

**Why →** Most production bugs eventually trace to the DB layer: pool exhaustion, N+1 queries, missing indexes, migration races. Getting the patterns right at the start saves quarters of incident response.

---

## Current versions (May 2026)

| Lib | Version |
|---|---|
| SQLAlchemy | 2.0.50 |
| asyncpg | 0.31.0 (PG 9.5–18; Py 3.10–3.14t) |
| psycopg | 3.2.x |
| SQLModel | 0.0.38 |
| Alembic | 1.14.x |
| pgvector-python | 0.4.2 |

---

## Canonical async setup (SQLAlchemy 2.0 + asyncpg)

```python
# pet-project/db/engine.py
# Why: one AsyncEngine per process; short AsyncSession per request
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

engine = create_async_engine(
    "postgresql+asyncpg://app:pwd@db/app",
    pool_size=10,          # base connections
    max_overflow=20,       # burst connections
    pool_timeout=30,       # wait time before raising
    pool_recycle=1800,     # avoid stale conns (sec)
    pool_pre_ping=True,    # ping before reuse
    echo=False,            # don't log SQL in prod
)

SessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_session():
    async with SessionLocal() as session:
        yield session
```

**Critical:** `expire_on_commit=False`. Without it, every commit re-fetches all attributes.

**asyncpg vs psycopg3:** asyncpg ~5× faster (per its README, June 2023 bench; gap narrowing in psycopg 3.2 but rank order holds). Default to asyncpg unless you need psycopg-specific features.

---

## ORM models (SQLAlchemy 2.0 typed style)

```python
# pet-project/db/models.py
# Why: Mapped[] + DeclarativeBase gives mypy/ty full type info
from datetime import datetime, UTC
from sqlalchemy import String, ForeignKey, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase): pass

class Feedstock(Base):
    __tablename__ = "feedstocks"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),
                                                  default=lambda: datetime.now(UTC))
    deps: Mapped[list["Dependency"]] = relationship(back_populates="feedstock",
                                                     cascade="all, delete-orphan")

class Dependency(Base):
    __tablename__ = "dependencies"
    id: Mapped[int] = mapped_column(primary_key=True)
    feedstock_id: Mapped[int] = mapped_column(ForeignKey("feedstocks.id"), index=True)
    package: Mapped[str] = mapped_column(String(200), index=True)
    constraint: Mapped[str | None]
    feedstock: Mapped["Feedstock"] = relationship(back_populates="deps")
```

---

## N+1 prevention

```python
# Why: selectinload eagerly fetches deps in a single IN query; default is lazy = N+1
from sqlalchemy import select
from sqlalchemy.orm import selectinload

async def list_feedstocks_with_deps(db: AsyncSession):
    result = await db.execute(
        select(Feedstock).options(selectinload(Feedstock.deps))
    )
    return result.scalars().all()
```

Rule: if you access a relationship after `.all()`, you needed `selectinload` / `joinedload`. The N+1 will not announce itself — it will show up as p99 latency.

---

## Connection pooling — when SQLAlchemy isn't enough

| Scale | Pool strategy |
|---|---|
| Single app, < 100 req/s | SQLAlchemy `QueuePool` (default) |
| Multi-worker (Gunicorn, Uvicorn) | Same, but pool *per worker* |
| Many Lambdas | **RDS Proxy** (managed PgBouncer) |
| > 1000 req/s | **PgBouncer transaction mode** in front |

**RDS Proxy + Lambda** specifically:
- Pin `pool_size=2, max_overflow=5` per Lambda (small).
- Connection limit at Proxy, not at Postgres.
- Watch for transaction-mode incompatibilities (session vars, prepared statements).

---

## Alembic migrations

```bash
alembic init -t async migrations
alembic revision --autogenerate -m "add feedstock"
alembic upgrade head
```

Zero-downtime pattern (expand → migrate → contract):
1. **Expand** — add new column nullable, deploy code that writes both old + new.
2. **Migrate** — backfill new column.
3. **Contract** — switch reads to new column, then drop old.

Never edit a merged migration; supersede with a new one.

---

## pgvector — semantic search in Postgres

```python
# pet-project/db/embeddings.py
# Why: HNSW index for most cases; SQLAlchemy + pgvector integration in 0.4+
from pgvector.sqlalchemy import Vector
from sqlalchemy import Index

class FeedstockEmbedding(Base):
    __tablename__ = "feedstock_embeddings"
    id: Mapped[int] = mapped_column(primary_key=True)
    feedstock_id: Mapped[int] = mapped_column(ForeignKey("feedstocks.id"))
    embedding: Mapped[list[float]] = mapped_column(Vector(1536))

    __table_args__ = (
        Index("ix_emb_hnsw", "embedding", postgresql_using="hnsw",
              postgresql_ops={"embedding": "vector_cosine_ops"}),
    )

# Query
async def similar(db, query_vec: list[float], limit: int = 10):
    return (await db.execute(
        select(FeedstockEmbedding).order_by(
            FeedstockEmbedding.embedding.cosine_distance(query_vec)
        ).limit(limit)
    )).scalars().all()
```

| Index | When |
|---|---|
| **HNSW** | Default — fast, high recall, more memory |
| **IVFFlat** | Memory-constrained, larger datasets |
| Sequential | <10k rows, no index needed |

---

## LISTEN/NOTIFY (raw asyncpg)

SQLAlchemy async doesn't expose `LISTEN`. Drop to asyncpg:

```python
# pet-project/db/notifications.py
# Why: pub/sub via Postgres for "feedstock changed" events without SQS
import asyncpg

async def listen_feedstock_changes(handler):
    conn = await asyncpg.connect(settings.db_url)
    await conn.add_listener("feedstock_changed",
        lambda c, pid, ch, payload: handler(payload))
    try:
        await asyncio.Event().wait()  # keep alive
    finally:
        await conn.close()
```

For the pet project: use this for in-region low-latency notifications; SNS/SQS for cross-region.

---

## Closing sections

**Lesson →** The DB layer rewards short, frequent commits and well-typed models. Long sessions, lazy relationships, and untyped queries are the three most common production foot-guns.

**For future →** When the graph service hits multi-region, replace `LISTEN/NOTIFY` with DynamoDB Streams + SNS. Postgres pub/sub doesn't cross regions.

**Automate it →** `conda-helpers/db/migration_check.py` — runs `alembic check` in CI; fails if model definitions drift from migrations.

**Watch out for →**
1. Pool exhaustion under load. Symptoms: random `TimeoutError` after N requests.
2. N+1 patterns. Symptoms: low CPU, high DB time.
3. `expire_on_commit=True` (default). Re-fetches everything.
4. Lambdas without RDS Proxy. Connection storm on cold starts.
5. Migration auto-generated without review. SQLAlchemy can miss enum/index changes.

**Post-mortem →** Slow query? `EXPLAIN ANALYZE` → missing index? Re-pool? Add `selectinload`? Most slow queries fix in one line.

**Utility improvement →** `conda-helpers/db/{migration_check.py, pool_sizing_calc.py, n_plus_one_detector.py}`.

**Docs →** This playbook lives at `~/leadership/docs/reference/28-database-patterns.md`.
