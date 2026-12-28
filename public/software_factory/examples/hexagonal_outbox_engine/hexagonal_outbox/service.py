"""Application services: idempotent order creation, outbox relay, and circuit breaker."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta

from .domain import (
    CircuitState,
    CustomerEmail,
    DomainError,
    Err,
    IdempotencyKey,
    IdempotencyRecord,
    Money,
    Ok,
    Order,
    OrderId,
    OutboxEvent,
    Result,
    compute_command_digest,
)
from .ports import Clock, EventPublisher, OrderOutboxUnitOfWork


@dataclass(frozen=True, slots=True)
class CircuitBreakerConfig:
    """Thresholds governing circuit breaker transitions."""

    failure_threshold: int = 3
    recovery_timeout_seconds: float = 30.0


class CircuitBreaker:
    """Three-state circuit breaker protecting external publisher calls."""

    def __init__(self, clock: Clock, config: CircuitBreakerConfig | None = None) -> None:
        self._clock = clock
        self._config = config or CircuitBreakerConfig()
        self._state = CircuitState.CLOSED
        self._consecutive_failures = 0
        self._opened_at: datetime | None = None

    @property
    def state(self) -> CircuitState:
        if self._state is CircuitState.OPEN and self._opened_at is not None:
            elapsed = self._clock.now() - self._opened_at
            if elapsed >= timedelta(seconds=self._config.recovery_timeout_seconds):
                self._state = CircuitState.HALF_OPEN
        return self._state

    def allow_request(self) -> bool:
        current = self.state
        return current in (CircuitState.CLOSED, CircuitState.HALF_OPEN)

    def record_success(self) -> None:
        self._consecutive_failures = 0
        self._opened_at = None
        self._state = CircuitState.CLOSED

    def record_failure(self) -> None:
        self._consecutive_failures += 1
        if self._state is CircuitState.HALF_OPEN or (
            self._consecutive_failures >= self._config.failure_threshold
        ):
            self._state = CircuitState.OPEN
            self._opened_at = self._clock.now()


@dataclass(frozen=True, slots=True)
class CreateOrderResult:
    """Outcome of OrderService.create_order."""

    order: Order
    deduplicated: bool


class OrderService:
    """Coordinates boundary parsing, idempotency, and atomic outbox writes."""

    def __init__(self, uow_factory: callable[[], OrderOutboxUnitOfWork], clock: Clock) -> None:
        self._uow_factory = uow_factory
        self._clock = clock

    def create_order(
        self,
        *,
        raw_idempotency_key: str,
        raw_email: str,
        cents: int,
        currency: str,
    ) -> Result[CreateOrderResult, DomainError]:
        key_res = IdempotencyKey.parse(raw_idempotency_key)
        if isinstance(key_res, Err):
            return key_res
        email_res = CustomerEmail.parse(raw_email)
        if isinstance(email_res, Err):
            return email_res
        money_res = Money.of(cents, currency)
        if isinstance(money_res, Err):
            return money_res

        key = key_res.value
        email = email_res.value
        money = money_res.value
        digest = compute_command_digest(email, money)

        with self._uow_factory() as uow:
            existing = uow.get_idempotency(key.value)
            if existing is not None:
                if existing.request_digest != digest:
                    return Err(
                        DomainError(
                            "idempotency_conflict",
                            f"Key {key.value!r} already used with a different payload",
                        )
                    )
                existing_order = uow.get_order(existing.order_id)
                if existing_order is None:
                    return Err(
                        DomainError(
                            "inconsistent_state",
                            f"Idempotency record points to missing order {existing.order_id}",
                        )
                    )
                return Ok(CreateOrderResult(order=existing_order, deduplicated=True))

            now = self._clock.now()
            order = Order(
                order_id=OrderId.generate(),
                customer_email=email,
                total=money,
                created_at=now,
            )
            event = OutboxEvent.for_order_created(order, now)
            record = IdempotencyRecord(
                key=key.value,
                request_digest=digest,
                order_id=order.order_id.value,
                created_at=now,
            )
            uow.save_order_with_outbox(order, event, record)
            uow.commit()
            return Ok(CreateOrderResult(order=order, deduplicated=False))


@dataclass(frozen=True, slots=True)
class RelayStats:
    """Summary of one outbox relay sweep."""

    published: int
    failed: int
    skipped_circuit_open: bool


class OutboxRelay:
    """Drains pending outbox events through a circuit-breaker-protected publisher."""

    def __init__(
        self,
        uow_factory: callable[[], OrderOutboxUnitOfWork],
        publisher: EventPublisher,
        breaker: CircuitBreaker,
        clock: Clock,
    ) -> None:
        self._uow_factory = uow_factory
        self._publisher = publisher
        self._breaker = breaker
        self._clock = clock

    def drain_once(self, batch_size: int = 50) -> RelayStats:
        if not self._breaker.allow_request():
            return RelayStats(published=0, failed=0, skipped_circuit_open=True)

        published = 0
        failed = 0
        with self._uow_factory() as uow:
            pending = uow.fetch_pending_outbox(limit=batch_size)
            for event in pending:
                if not self._breaker.allow_request():
                    break
                res = self._publisher.publish(event)
                if isinstance(res, Ok):
                    self._breaker.record_success()
                    uow.mark_outbox_published(event.event_id, self._clock.now())
                    published += 1
                else:
                    self._breaker.record_failure()
                    uow.record_outbox_failure(event.event_id)
                    failed += 1
            uow.commit()

        return RelayStats(
            published=published,
            failed=failed,
            skipped_circuit_open=not self._breaker.allow_request(),
        )
