"""Hexagonal Outbox Engine reference package."""

from .adapters import (
    FakeClock,
    InMemoryPublisher,
    InMemoryUnitOfWork,
    SqliteUnitOfWork,
    SystemClock,
)
from .domain import (
    CircuitState,
    CustomerEmail,
    DomainError,
    Err,
    IdempotencyKey,
    Money,
    Ok,
    Order,
    OrderId,
    OutboxEvent,
    Result,
)
from .ports import Clock, EventPublisher, OrderOutboxUnitOfWork
from .service import CircuitBreaker, CircuitBreakerConfig, OrderService, OutboxRelay

__all__ = [
    "CircuitBreaker",
    "CircuitBreakerConfig",
    "CircuitState",
    "Clock",
    "CustomerEmail",
    "DomainError",
    "Err",
    "EventPublisher",
    "FakeClock",
    "IdempotencyKey",
    "InMemoryPublisher",
    "InMemoryUnitOfWork",
    "Money",
    "Ok",
    "Order",
    "OrderId",
    "OrderOutboxUnitOfWork",
    "OrderService",
    "OutboxEvent",
    "OutboxRelay",
    "Result",
    "SqliteUnitOfWork",
    "SystemClock",
]
