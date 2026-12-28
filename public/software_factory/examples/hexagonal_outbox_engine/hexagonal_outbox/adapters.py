"""Concrete In-Memory and SQLite adapters for the Hexagonal Outbox Engine."""

from __future__ import annotations

import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

from .domain import (
    CustomerEmail,
    DomainError,
    Err,
    IdempotencyRecord,
    Money,
    Ok,
    Order,
    OrderId,
    OutboxEvent,
    Result,
)


class SystemClock:
    """Wall-clock UTC time adapter."""

    def now(self) -> datetime:
        return datetime.now(UTC)


class FakeClock:
    """Deterministic controllable clock for tests."""

    def __init__(self, initial: datetime | None = None) -> None:
        self._now = initial or datetime(2026, 11, 28, 12, 0, 0, tzinfo=UTC)

    def now(self) -> datetime:
        return self._now

    def advance(self, seconds: float) -> datetime:
        self._now = self._now + timedelta(seconds=seconds)
        return self._now


class InMemoryPublisher:
    """In-memory publisher with configurable failure injection."""

    def __init__(self, fail_next: int = 0) -> None:
        self.published_events: list[OutboxEvent] = []
        self.fail_next = fail_next

    def publish(self, event: OutboxEvent) -> Result[None, DomainError]:
        if self.fail_next > 0:
            self.fail_next -= 1
            return Err(DomainError("broker_unavailable", "Simulated downstream timeout"))
        self.published_events.append(event)
        return Ok(None)


class InMemoryBackend:
    """Shared in-memory state backing InMemoryUnitOfWork instances."""

    def __init__(self) -> None:
        self.orders: dict[str, Order] = {}
        self.idempotency: dict[str, IdempotencyRecord] = {}
        self.outbox: dict[str, OutboxEvent] = {}


class InMemoryUnitOfWork:
    """Transactional in-memory UnitOfWork with staged commit/rollback."""

    def __init__(self, backend: InMemoryBackend) -> None:
        self._backend = backend
        self._staged_orders: dict[str, Order] = {}
        self._staged_idempotency: dict[str, IdempotencyRecord] = {}
        self._staged_outbox: dict[str, OutboxEvent] = {}
        self._committed = False

    def __enter__(self) -> InMemoryUnitOfWork:
        self._committed = False
        return self

    def __exit__(self, exc_type: object, exc_val: object, exc_tb: object) -> None:
        if exc_type is not None or not self._committed:
            self.rollback()

    def get_idempotency(self, key: str) -> IdempotencyRecord | None:
        return self._staged_idempotency.get(key) or self._backend.idempotency.get(key)

    def get_order(self, order_id: str) -> Order | None:
        return self._staged_orders.get(order_id) or self._backend.orders.get(order_id)

    def save_order_with_outbox(
        self,
        order: Order,
        event: OutboxEvent,
        idempotency: IdempotencyRecord,
    ) -> None:
        self._staged_orders[order.order_id.value] = order
        self._staged_outbox[event.event_id] = event
        self._staged_idempotency[idempotency.key] = idempotency

    def fetch_pending_outbox(self, limit: int = 50) -> list[OutboxEvent]:
        pending = [
            ev
            for ev in self._backend.outbox.values()
            if ev.published_at is None
        ]
        pending.sort(key=lambda ev: ev.created_at)
        return pending[:limit]

    def mark_outbox_published(self, event_id: str, published_at: datetime) -> None:
        ev = self._staged_outbox.get(event_id) or self._backend.outbox[event_id]
        self._staged_outbox[event_id] = OutboxEvent(
            event_id=ev.event_id,
            aggregate_id=ev.aggregate_id,
            event_type=ev.event_type,
            payload_json=ev.payload_json,
            created_at=ev.created_at,
            published_at=published_at,
            attempts=ev.attempts + 1,
        )

    def record_outbox_failure(self, event_id: str) -> None:
        ev = self._staged_outbox.get(event_id) or self._backend.outbox[event_id]
        self._staged_outbox[event_id] = OutboxEvent(
            event_id=ev.event_id,
            aggregate_id=ev.aggregate_id,
            event_type=ev.event_type,
            payload_json=ev.payload_json,
            created_at=ev.created_at,
            published_at=ev.published_at,
            attempts=ev.attempts + 1,
        )

    def commit(self) -> None:
        self._backend.orders.update(self._staged_orders)
        self._backend.idempotency.update(self._staged_idempotency)
        self._backend.outbox.update(self._staged_outbox)
        self._staged_orders.clear()
        self._staged_idempotency.clear()
        self._staged_outbox.clear()
        self._committed = True

    def rollback(self) -> None:
        self._staged_orders.clear()
        self._staged_idempotency.clear()
        self._staged_outbox.clear()
        self._committed = False


_SQLITE_SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (
    order_id TEXT PRIMARY KEY,
    customer_email TEXT NOT NULL,
    cents INTEGER NOT NULL,
    currency TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS idempotency_keys (
    key TEXT PRIMARY KEY,
    request_digest TEXT NOT NULL,
    order_id TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS outbox_events (
    event_id TEXT PRIMARY KEY,
    aggregate_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    created_at TEXT NOT NULL,
    published_at TEXT,
    attempts INTEGER NOT NULL DEFAULT 0
);
"""


def init_sqlite_schema(db_path: str | Path) -> None:
    """Initialize SQLite tables for SqliteUnitOfWork."""
    conn = sqlite3.connect(str(db_path))
    try:
        conn.executescript(_SQLITE_SCHEMA)
        conn.commit()
    finally:
        conn.close()


class SqliteUnitOfWork:
    """SQLite-backed UnitOfWork using BEGIN IMMEDIATE for atomic writes."""

    def __init__(self, db_path: str | Path) -> None:
        self._db_path = str(db_path)
        self._conn: sqlite3.Connection | None = None
        self._committed = False

    def __enter__(self) -> SqliteUnitOfWork:
        self._conn = sqlite3.connect(self._db_path, isolation_level=None)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("BEGIN IMMEDIATE")
        self._committed = False
        return self

    def __exit__(self, exc_type: object, exc_val: object, exc_tb: object) -> None:
        try:
            if exc_type is not None or not self._committed:
                self.rollback()
        finally:
            if self._conn is not None:
                self._conn.close()
                self._conn = None

    def _require_conn(self) -> sqlite3.Connection:
        if self._conn is None:
            raise RuntimeError("SqliteUnitOfWork must be used inside a 'with' block")
        return self._conn

    def get_idempotency(self, key: str) -> IdempotencyRecord | None:
        row = self._require_conn().execute(
            "SELECT key, request_digest, order_id, created_at FROM idempotency_keys WHERE key = ?",
            (key,),
        ).fetchone()
        if row is None:
            return None
        return IdempotencyRecord(
            key=row["key"],
            request_digest=row["request_digest"],
            order_id=row["order_id"],
            created_at=datetime.fromisoformat(row["created_at"]),
        )

    def get_order(self, order_id: str) -> Order | None:
        row = self._require_conn().execute(
            "SELECT order_id, customer_email, cents, currency, created_at FROM orders WHERE order_id = ?",
            (order_id,),
        ).fetchone()
        if row is None:
            return None
        return Order(
            order_id=OrderId(row["order_id"]),
            customer_email=CustomerEmail(row["customer_email"]),
            total=Money(cents=int(row["cents"]), currency=row["currency"]),
            created_at=datetime.fromisoformat(row["created_at"]),
        )

    def save_order_with_outbox(
        self,
        order: Order,
        event: OutboxEvent,
        idempotency: IdempotencyRecord,
    ) -> None:
        conn = self._require_conn()
        conn.execute(
            "INSERT INTO orders (order_id, customer_email, cents, currency, created_at) VALUES (?, ?, ?, ?, ?)",
            (
                order.order_id.value,
                order.customer_email.value,
                order.total.cents,
                order.total.currency,
                order.created_at.isoformat(),
            ),
        )
        conn.execute(
            "INSERT INTO idempotency_keys (key, request_digest, order_id, created_at) VALUES (?, ?, ?, ?)",
            (
                idempotency.key,
                idempotency.request_digest,
                idempotency.order_id,
                idempotency.created_at.isoformat(),
            ),
        )
        conn.execute(
            """
            INSERT INTO outbox_events (
                event_id, aggregate_id, event_type, payload_json, created_at, published_at, attempts
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                event.event_id,
                event.aggregate_id,
                event.event_type,
                event.payload_json,
                event.created_at.isoformat(),
                None,
                event.attempts,
            ),
        )

    def fetch_pending_outbox(self, limit: int = 50) -> list[OutboxEvent]:
        rows = self._require_conn().execute(
            """
            SELECT event_id, aggregate_id, event_type, payload_json, created_at, published_at, attempts
            FROM outbox_events
            WHERE published_at IS NULL
            ORDER BY created_at ASC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [
            OutboxEvent(
                event_id=row["event_id"],
                aggregate_id=row["aggregate_id"],
                event_type=row["event_type"],
                payload_json=row["payload_json"],
                created_at=datetime.fromisoformat(row["created_at"]),
                published_at=None,
                attempts=int(row["attempts"]),
            )
            for row in rows
        ]

    def mark_outbox_published(self, event_id: str, published_at: datetime) -> None:
        self._require_conn().execute(
            "UPDATE outbox_events SET published_at = ?, attempts = attempts + 1 WHERE event_id = ?",
            (published_at.isoformat(), event_id),
        )

    def record_outbox_failure(self, event_id: str) -> None:
        self._require_conn().execute(
            "UPDATE outbox_events SET attempts = attempts + 1 WHERE event_id = ?",
            (event_id,),
        )

    def commit(self) -> None:
        self._require_conn().execute("COMMIT")
        self._committed = True

    def rollback(self) -> None:
        if self._conn is not None and self._conn.in_transaction:
            self._conn.execute("ROLLBACK")
        self._committed = False
