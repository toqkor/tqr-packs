"""Domain model: algebraic Result type and Parse-Don't-Validate value objects."""

from __future__ import annotations

import hashlib
import json
import re
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from typing import Generic, TypeVar

T = TypeVar("T")
U = TypeVar("U")
E = TypeVar("E")

_EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
_IDEMPOTENCY_RE = re.compile(r"^[A-Za-z0-9:_-]{8,128}$")
_CURRENCY_RE = re.compile(r"^[A-Z]{3}$")


@dataclass(frozen=True, slots=True)
class DomainError:
    """Structured domain failure value."""

    code: str
    message: str


@dataclass(frozen=True, slots=True)
class Ok(Generic[T]):
    """Successful branch of Result."""

    value: T

    def is_ok(self) -> bool:
        return True

    def is_err(self) -> bool:
        return False

    def map(self, fn: Callable[[T], U]) -> Result[U, E]:
        return Ok(fn(self.value))

    def unwrap(self) -> T:
        return self.value


@dataclass(frozen=True, slots=True)
class Err(Generic[E]):
    """Failure branch of Result."""

    error: E

    def is_ok(self) -> bool:
        return False

    def is_err(self) -> bool:
        return True

    def map(self, fn: Callable[[T], U]) -> Result[U, E]:
        return self  # type: ignore[return-value]

    def unwrap(self) -> T:
        raise ValueError(f"Called unwrap() on Err: {self.error}")


Result = Ok[T] | Err[E]


@dataclass(frozen=True, slots=True)
class OrderId:
    """Validated UUID-backed order identifier."""

    value: str

    @classmethod
    def parse(cls, raw: str) -> Result[OrderId, DomainError]:
        try:
            normalized = str(uuid.UUID(raw.strip()))
        except (ValueError, AttributeError):
            return Err(DomainError("invalid_order_id", f"Expected UUID string, got {raw!r}"))
        return Ok(cls(normalized))

    @classmethod
    def generate(cls) -> OrderId:
        return cls(str(uuid.uuid4()))


@dataclass(frozen=True, slots=True)
class IdempotencyKey:
    """Bounded ASCII key used to deduplicate command execution."""

    value: str

    @classmethod
    def parse(cls, raw: str) -> Result[IdempotencyKey, DomainError]:
        if not isinstance(raw, str) or not _IDEMPOTENCY_RE.match(raw):
            return Err(
                DomainError(
                    "invalid_idempotency_key",
                    "Idempotency key must be 8-128 chars of [A-Za-z0-9:_-]",
                )
            )
        return Ok(cls(raw))


@dataclass(frozen=True, slots=True)
class CustomerEmail:
    """Normalized lowercase email address."""

    value: str

    @classmethod
    def parse(cls, raw: str) -> Result[CustomerEmail, DomainError]:
        if not isinstance(raw, str):
            return Err(DomainError("invalid_email", "Email must be a string"))
        cleaned = raw.strip().lower()
        if len(cleaned) > 254 or not _EMAIL_RE.match(cleaned):
            return Err(DomainError("invalid_email", f"Malformed email: {raw!r}"))
        return Ok(cls(cleaned))


@dataclass(frozen=True, slots=True)
class Money:
    """Integer minor-unit monetary amount with ISO-4217 currency code."""

    cents: int
    currency: str

    @classmethod
    def of(cls, cents: int, currency: str) -> Result[Money, DomainError]:
        if not isinstance(cents, int) or isinstance(cents, bool) or cents <= 0:
            return Err(DomainError("invalid_amount", "Amount in cents must be a positive integer"))
        if not isinstance(currency, str) or not _CURRENCY_RE.match(currency.strip().upper()):
            return Err(DomainError("invalid_currency", f"Invalid ISO currency: {currency!r}"))
        return Ok(cls(cents=cents, currency=currency.strip().upper()))


@dataclass(frozen=True, slots=True)
class Order:
    """Aggregate root persisted alongside its outbox event."""

    order_id: OrderId
    customer_email: CustomerEmail
    total: Money
    created_at: datetime


@dataclass(frozen=True, slots=True)
class OutboxEvent:
    """Transactional outbox record awaiting relay to an external broker."""

    event_id: str
    aggregate_id: str
    event_type: str
    payload_json: str
    created_at: datetime
    published_at: datetime | None = None
    attempts: int = 0

    @classmethod
    def for_order_created(cls, order: Order, now: datetime) -> OutboxEvent:
        payload = {
            "order_id": order.order_id.value,
            "customer_email": order.customer_email.value,
            "cents": order.total.cents,
            "currency": order.total.currency,
            "created_at": order.created_at.astimezone(UTC).isoformat(),
        }
        return cls(
            event_id=str(uuid.uuid4()),
            aggregate_id=order.order_id.value,
            event_type="OrderCreated.v1",
            payload_json=json.dumps(payload, sort_keys=True, separators=(",", ":")),
            created_at=now,
        )


def compute_command_digest(email: CustomerEmail, total: Money) -> str:
    """Deterministic SHA-256 digest of command payload for idempotency conflict checks."""
    canonical = json.dumps(
        {"email": email.value, "cents": total.cents, "currency": total.currency},
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()


class CircuitState(StrEnum):
    """States of the relay circuit breaker."""

    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


@dataclass(frozen=True, slots=True)
class IdempotencyRecord:
    """Stored outcome of an idempotent command."""

    key: str
    request_digest: str
    order_id: str
    created_at: datetime = field(default_factory=lambda: datetime.now(UTC))
