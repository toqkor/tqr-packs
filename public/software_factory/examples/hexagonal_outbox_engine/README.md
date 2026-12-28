---
type: Reference
title: Hexagonal Outbox Engine — Architecture & Resilience Lab
description: Self-contained Python 3.14 lab demonstrating Parse-Don't-Validate value objects, algebraic Result types, Protocol ports, Transactional Outbox, Idempotency keys, and Circuit Breaker with In-Memory and SQLite adapters.
tags:
- tqr
- coding
- architecture
- hexagonal
- outbox
- examples
status: stable
generated:
  by: agent:antigravity
  at: '2026-11-28T23:40:00Z'
verified:
- by: agent:antigravity
  at: '2026-11-28T23:40:00Z'
stale_after: '2027-05-28'
ccm_layer: L3
tqr_version: '2026.11.28'
---

# Hexagonal Outbox Engine

A runnable, zero-external-dependency reference lab for resilient service boundaries:

- **Parse, Don't Validate (`domain.py`)**: Smart constructors (`OrderId.parse`, `IdempotencyKey.parse`, `Money.of`, `CustomerEmail.parse`) return an algebraic `Result[T, DomainError]` (`Ok` | `Err`), making invalid domain states unrepresentable.
- **Ports (`ports.py`)**: Structural `typing.Protocol` interfaces (`OrderOutboxUnitOfWork`, `EventPublisher`, `Clock`) decouple application logic from storage and transport.
- **Application Service (`service.py`)**:
  - **Idempotency**: Deduplicates repeated commands by `(idempotency_key, payload_hash)`, rejecting conflicting payload reuse with `Err`.
  - **Transactional Outbox**: Persists the `Order` and its `OutboxEvent` atomically inside a single `UnitOfWork` transaction.
  - **Circuit Breaker**: Protects `OutboxRelay` from cascading publisher failures (`CLOSED` -> `OPEN` -> `HALF_OPEN`).
- **Adapters (`adapters.py`)**: `InMemoryUnitOfWork` and `SqliteUnitOfWork` (with `BEGIN IMMEDIATE` transaction atomicity), plus `InMemoryPublisher` and `SystemClock`.

## Running Tests

```bash
pytest tests/
```
