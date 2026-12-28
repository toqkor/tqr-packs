"""Hexagonal ports defined as structural Protocols."""

from __future__ import annotations

from datetime import datetime
from typing import Protocol, runtime_checkable

from .domain import DomainError, IdempotencyRecord, Order, OutboxEvent, Result


@runtime_checkable
class Clock(Protocol):
    """Time source port for deterministic testing."""

    def now(self) -> datetime: ...


@runtime_checkable
class EventPublisher(Protocol):
    """Outbound port for publishing outbox events to a message broker."""

    def publish(self, event: OutboxEvent) -> Result[None, DomainError]: ...


@runtime_checkable
class OrderOutboxUnitOfWork(Protocol):
    """Atomic persistence port combining orders, idempotency keys, and outbox rows."""

    def __enter__(self) -> OrderOutboxUnitOfWork: ...

    def __exit__(self, exc_type: object, exc_val: object, exc_tb: object) -> None: ...

    def get_idempotency(self, key: str) -> IdempotencyRecord | None: ...

    def get_order(self, order_id: str) -> Order | None: ...

    def save_order_with_outbox(
        self,
        order: Order,
        event: OutboxEvent,
        idempotency: IdempotencyRecord,
    ) -> None: ...

    def fetch_pending_outbox(self, limit: int = 50) -> list[OutboxEvent]: ...

    def mark_outbox_published(self, event_id: str, published_at: datetime) -> None: ...

    def record_outbox_failure(self, event_id: str) -> None: ...

    def commit(self) -> None: ...

    def rollback(self) -> None: ...
