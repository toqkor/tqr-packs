---
type: Reference
title: SOLID, Connascence & Domain Modeling
description: Complete OCP, LSP variance, ISP, DIP, the Connascence refactoring ladder, Parse Don't Validate, and Algebraic Domain Modeling in Python 3.11+.
tags: [solid, connascence, domain-modeling, adt, parse-dont-validate, python]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.28"
---

# SOLID, Connascence & Domain Modeling

A payment service represents an order as `dict[str, Any]` with `"status": "pending" | "paid" | "refunded"`, `"paid_at": float | None`, and `"refund_reason": str | None`. Every downstream handler re-validates keys, checks `if status == "paid" and paid_at is None`, and silently skips unknown states. That is **primitive obsession** combined with **connascence of value**—and it guarantees runtime bugs whenever a new state is added.

## 1. Parse, Don't Validate & Algebraic Domain Modeling

Instead of validating raw dictionaries repeatedly at every call site, **parse** untrusted input once at the boundary into an **Algebraic Data Type (ADT)**—a union of immutable dataclasses—so illegal states become unrepresentable.

```python
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from decimal import Decimal
from typing import assert_never


@dataclass(frozen=True, slots=True)
class PendingOrder:
    order_id: str
    amount: Decimal


@dataclass(frozen=True, slots=True)
class PaidOrder:
    order_id: str
    amount: Decimal
    paid_at: datetime
    transaction_ref: str


@dataclass(frozen=True, slots=True)
class RefundedOrder:
    order_id: str
    amount: Decimal
    refunded_at: datetime
    reason: str


OrderState = PendingOrder | PaidOrder | RefundedOrder


def parse_order(raw: dict[str, object]) -> OrderState:
    """Boundary parser: converts untrusted dict into a total domain state."""
    order_id = str(raw["order_id"])
    amount = Decimal(str(raw["amount"]))
    if amount <= 0:
        raise ValueError("amount must be positive")

    match raw.get("status"):
        case "pending":
            return PendingOrder(order_id=order_id, amount=amount)
        case "paid":
            return PaidOrder(
                order_id=order_id,
                amount=amount,
                paid_at=datetime.fromisoformat(str(raw["paid_at"])),
                transaction_ref=str(raw["transaction_ref"]),
            )
        case "refunded":
            return RefundedOrder(
                order_id=order_id,
                amount=amount,
                refunded_at=datetime.fromisoformat(str(raw["refunded_at"])),
                reason=str(raw["reason"]),
            )
        case other:
            raise ValueError(f"Unsupported order status: {other!r}")


def settle_summary(order: OrderState) -> str:
    """Exhaustive dispatch: static type checkers flag any unhandled variant."""
    match order:
        case PendingOrder(order_id=oid, amount=amt):
            return f"{oid}: awaiting {amt}"
        case PaidOrder(order_id=oid, transaction_ref=ref):
            return f"{oid}: settled ({ref})"
        case RefundedOrder(order_id=oid, reason=reason):
            return f"{oid}: refunded ({reason})"
        case _ as unreachable:
            assert_never(unreachable)
```

Notice what disappeared: `paid_at: datetime | None` is gone. A `PaidOrder` *always* has a `paid_at` and `transaction_ref`; a `PendingOrder` *cannot* have a `refund_reason`.

## 2. SOLID Revisited with Precision

### Open/Closed Principle (OCP) & Dependency Inversion (DIP)
Extend behavior by adding new implementations of a narrow `Protocol`, not by editing a central `if/elif` chain. High-level policy owns the `Protocol`; low-level adapters depend on it.

### Liskov Substitution Principle (LSP) & Variance
A subtype `S` is substitutable for `T` only if:
* **Preconditions are not strengthened** (input parameter types are *contravariant* or equal).
* **Postconditions are not weakened** (return types are *covariant* or equal).
* **Invariants and exception contracts** are preserved.

In Python typing, `Sequence[Dog]` is covariant (`Sequence[Animal]` accepts `Sequence[Dog]` because it is read-only), whereas `list[Dog]` is invariant (`list[Animal]` rejects `list[Dog]` because appending a `Cat` would corrupt it).

### Interface Segregation Principle (ISP)
Prefer small, role-specific `Protocol`s (`SupportsWrite`, `SupportsClose`) over fat base classes that force read-only adapters to raise `NotImplementedError`.

```python
from typing import Protocol


class MetricSink(Protocol):
    def emit(self, name: str, value: float) -> None: ...


class CheckoutService:
    """Depends on the MetricSink abstraction (DIP), not Prometheus or StatsD."""

    def __init__(self, metrics: MetricSink) -> None:
        self._metrics = metrics

    def record_sale(self, total: float) -> None:
        self._metrics.emit("checkout.total", total)
```

## 3. The Connascence Refactoring Ladder

Meilir Page-Jones's **Connascence** measures coupling along three axes: **Strength**, **Locality** (closer is safer), and **Degree** (fewer consumers is safer).

| Strength (Weakest → Strongest) | Meaning | Refactoring Action |
| :--- | :--- | :--- |
| **Name (CoN)** | Agree on a symbol name | Baseline; acceptable across modules |
| **Type (CoT)** | Agree on a type | Baseline; enforce with type checkers |
| **Meaning / Convention (CoM)** | Magic values (`-1`, `"ADMIN"`, `0`) | Replace with `Enum` / `StrEnum` / ADT |
| **Position (CoP)** | Positional tuple/arg order (`row[3]`) | Convert to `dataclass` / keyword-only args (`*`) |
| **Algorithm (CoA)** | Two modules share hash/encryption/wire logic | Extract single shared function/module |
| **Execution (CoE)** | Call order matters (`init()` before `run()`) | Enforce via builder/factory or state type |
| **Timing (CoT_m)** | Race conditions / sleep-based sync | Replace with locks, queues, or fencing |
| **Value (CoV)** | Distributed constants must stay in sync | Derive from single source of truth |
| **Identity (CoI)** | Two components must reference exact same instance | Inject shared dependency explicitly |

**Rule of thumb:** Convert strong connascence across module boundaries into weak connascence (Name/Type), or pull strong connascence inside a single module where locality is high.

## When NOT to Use

* **Do NOT** create an ADT hierarchy for simple CRUD data with no state-dependent invariants; a single `@dataclass(frozen=True)` with field validation is simpler and faster to evolve.
* **Do NOT** introduce `Protocol` abstractions when there is only one implementation and no test-seam need (YAGNI); extract the `Protocol` when the second adapter or test double arrives.
* **Do NOT** use `assert_never` without running `mypy` or `pyright` in CI; at runtime it only catches missed branches when executed.
