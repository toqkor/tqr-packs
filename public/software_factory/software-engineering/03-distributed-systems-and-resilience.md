---
type: Reference
title: Distributed Systems & Resilience Patterns
description: PACELC, Raft & fencing tokens, HLC/Lamport clocks, Transactional Outbox + CDC, Saga orchestration vs choreography, consistent hashing, Nygard Release It! resilience, and tail-latency amplification.
tags: [distributed-systems, resilience, pacelc, raft, outbox, saga, circuit-breaker, gcra]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.28"
---

# Distributed Systems & Resilience Patterns

A downstream payment gateway stalls for 4 seconds. Upstream workers retry 3 times with fixed 500 ms delays, multiplying traffic by 4x right as the gateway's thread pool saturates. Meanwhile, a GC pause on Worker A causes its distributed lease to expire; Worker B acquires the lock and writes to storage—and then Worker A wakes up and overwrites Worker B's commit. Both failures are classic distributed-systems traps: **retry storms** and **unfenced leases**.

## 1. Resilience Primitives: Circuit Breaker, Full-Jitter Backoff & GCRA Rate Limiting

Following Michael Nygard (*Release It!*), protect every remote boundary with **timeouts**, **circuit breakers**, **bulkheads** (bounded concurrency semaphores), **load shedding**, and **full-jitter exponential backoff**.

```python
from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
import random
import time


class BreakerState(StrEnum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


@dataclass
class CircuitBreaker:
    failure_threshold: int = 5
    recovery_timeout_s: float = 15.0
    _failures: int = 0
    _opened_at: float = 0.0
    _state: BreakerState = BreakerState.CLOSED

    def allow_request(self, now: float | None = None) -> bool:
        ts = time.monotonic() if now is None else now
        if self._state is BreakerState.OPEN:
            if ts - self._opened_at >= self.recovery_timeout_s:
                self._state = BreakerState.HALF_OPEN
                return True
            return False
        return True

    def record_success(self) -> None:
        self._failures = 0
        self._state = BreakerState.CLOSED

    def record_failure(self, now: float | None = None) -> None:
        ts = time.monotonic() if now is None else now
        self._failures += 1
        if self._state is BreakerState.HALF_OPEN or self._failures >= self.failure_threshold:
            self._state = BreakerState.OPEN
            self._opened_at = ts


def full_jitter_delay(attempt: int, base_s: float = 0.1, cap_s: float = 10.0) -> float:
    """AWS Architecture Blog full-jitter backoff: prevents synchronized retry herds."""
    exp = min(cap_s, base_s * (2 ** max(0, attempt)))
    return random.uniform(0.0, exp)


@dataclass
class GCRARateLimiter:
    """Generic Cell Rate Algorithm: smooth, O(1)-state leaky-bucket rate limiter."""

    rate_per_sec: float
    burst: int
    _tat: float = 0.0  # Theoretical Arrival Time

    def allow(self, now: float | None = None) -> bool:
        ts = time.monotonic() if now is None else now
        emission_interval = 1.0 / self.rate_per_sec
        burst_offset = emission_interval * self.burst
        new_tat = max(self._tat, ts) + emission_interval
        if new_tat - ts > burst_offset:
            return False
        self._tat = new_tat
        return True
```

### Bulkheads, Load Shedding & Tail-Latency Amplification

* **Bulkhead:** Partition worker pools or `asyncio.Semaphore` per downstream dependency so a slow analytics endpoint cannot starve checkout threads.
* **Load Shedding:** Reject excess work at the edge (HTTP `503` + `Retry-After`) when queue depth or p99 latency exceeds budget; dropping 10% early saves 100% from OOM.
* **Tail-Latency Amplification:** If a request fans out to $N=20$ shards and each shard has $p_{99} = 50\text{ ms}$, the probability that at least one shard hits its tail is $1 - 0.99^{20} \approx 18.2\%$. Mitigate with **hedged requests** (send a backup read after $p_{95}$ delay) only for idempotent reads.

## 2. PACELC, Raft, Fencing Tokens & Logical Clocks

CAP only describes behavior *during* a partition. **PACELC** extends it: **if Partitioned**, choose Availability vs. Consistency (**PA/PC**); **Else** (normal operation), choose Latency vs. Consistency (**EL/EC**).
* **Dynamo/Cassandra:** `PA/EL` (eventual consistency, low latency).
* **PostgreSQL / Raft / Spanner:** `PC/EC` (linearizable writes, pays consensus RTT).

### Raft & Fencing Tokens

A distributed lock service (e.g., etcd/ZooKeeper via Raft) issues a **monotonically increasing fencing token** (e.g., `term * 2^32 + index`) with each lease. The storage engine rejects any write carrying a token $\le$ the highest token already committed—neutralizing delayed zombie writers after GC pauses.

### Lamport Clocks & Hybrid Logical Clocks (HLC)

Physical wall clocks (`time.time()`) suffer NTP backward jumps.
* **Lamport Clock:** `c = max(c, msg_c) + 1` establishes causal *happens-before* ($a \to b \implies C(a) < C(b)$), though not conversely.
* **HLC:** Packs `(physical_ms, logical_counter)` so timestamps stay close to wall time while remaining strictly monotonic across nodes.

## 3. Transactional Outbox + CDC & Saga Patterns

Never dual-write to a database and a message broker (`db.commit()` then `kafka.publish()`): if the process crashes between them, state diverges silently.

* **Transactional Outbox + CDC:** Write the domain row and an `outbox_events` row in the **same local ACID transaction**. A Change Data Capture (CDC) relay (e.g., Debezium) tails the WAL and publishes at-least-once to the broker; consumers deduplicate via `event_id`.

| Saga Style | Coordination | Best For | Key Risk |
| :--- | :--- | :--- | :--- |
| **Orchestration** | Central state machine sends commands & runs compensations | Complex multi-step workflows (5+ steps, branching) | Orchestrator can accumulate domain logic if not kept thin |
| **Choreography** | Services react to domain events independently | Decoupled 2–3 step event flows | Cyclic dependencies & hard-to-trace global state |

## 4. Consistent Hashing

Modulo sharding (`hash(k) % N`) remaps nearly 100% of keys when $N$ changes. **Consistent hashing** maps nodes (with $V$ virtual nodes for even load) and keys onto a $2^{32}$ ring; adding or removing a node moves only $\approx 1/N$ of keys.

## When NOT to Use

* **Do NOT** add a Circuit Breaker in front of a local in-process database pool without tuning; a single transient spike can trip the breaker and fail healthy queries unnecessarily.
* **Do NOT** use Distributed Sagas when all participating tables live in the same database—use a single ACID transaction.
* **Do NOT** use hedged requests for non-idempotent mutations (`POST /payments`); hedging mutations causes duplicate side effects.
