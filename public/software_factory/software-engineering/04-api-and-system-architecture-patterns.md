---
type: Reference
title: API & System Architecture Patterns
description: RFC 9110/9457 Problem Details, cursor/keyset pagination, ETag If-Match optimistic concurrency, idempotency keys, expand-and-contract migrations, and C4 + ADR discipline.
tags: [api-design, rfc-9457, pagination, etag, idempotency, migrations, c4, adr]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.28"
---

# API & System Architecture Patterns

A mobile client retries a timed-out `POST /v1/transfers` and double-charges the customer. Meanwhile, a reporting endpoint running `SELECT ... OFFSET 100000 LIMIT 50` scans and discards 100,000 rows per page while skipping records whenever new rows are inserted. Both failures are avoidable with standard HTTP and database contract patterns.

## 1. RFC 9457 Problem Details, Idempotency Keys & ETag Concurrency

Use `application/problem+json` (**RFC 9457**, obsoleting RFC 7807) for machine-readable error responses, **Idempotency-Key** headers for safe `POST` retries, and **ETag / `If-Match`** (**RFC 9110**) for optimistic concurrency on `PUT`/`PATCH`.

```python
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json


@dataclass(frozen=True, slots=True)
class ProblemDetail:
    type: str
    title: str
    status: int
    detail: str
    instance: str

    def to_json(self) -> str:
        return json.dumps({
            "type": self.type,
            "title": self.title,
            "status": self.status,
            "detail": self.detail,
            "instance": self.instance,
        })


class IdempotencyStore:
    """Binds Idempotency-Key to request payload hash to reject mismatched retries (422)."""

    def __init__(self) -> None:
        self._records: dict[str, tuple[str, tuple[int, str]]] = {}

    def execute(self, key: str, payload: dict[str, object], handler) -> tuple[int, str]:
        digest = hashlib.sha256(json.dumps(payload, sort_keys=True).encode()).hexdigest()
        if key in self._records:
            saved_digest, saved_response = self._records[key]
            if saved_digest != digest:
                problem = ProblemDetail(
                    type="https://api.example.internal/errors/idempotency-mismatch",
                    title="Idempotency-Key payload mismatch",
                    status=422,
                    detail="Key was already used with a different request body.",
                    instance=f"/idempotency/{key}",
                )
                return 422, problem.to_json()
            return saved_response

        response = handler(payload)
        self._records[key] = (digest, response)
        return response


def check_etag(current_version: int, if_match: str | None) -> ProblemDetail | None:
    """Enforce RFC 9110 If-Match optimistic concurrency; returns 412 ProblemDetail on conflict."""
    expected_etag = f'W/"v{current_version}"'
    if if_match is None or if_match != expected_etag:
        return ProblemDetail(
            type="https://api.example.internal/errors/precondition-failed",
            title="Precondition Failed",
            status=412,
            detail=f"Expected ETag {expected_etag}, got {if_match!r}.",
            instance="/resources/current",
        )
    return None
```

## 2. Cursor / Keyset Pagination vs. Offset Pagination

| Aspect | Offset (`OFFSET N LIMIT K`) | Keyset / Cursor (`WHERE (created_at, id) < (c_ts, c_id)`) |
| :--- | :--- | :--- |
| **Time Complexity** | $O(N + K)$ — degrades linearly with page depth | $O(\log M + K)$ with composite index — constant per page |
| **Consistency** | Duplicates or skips rows on concurrent inserts | Stable anchor; zero drift across live writes |
| **Random Page Jump** | Supported (`page=42`) | Not supported (sequential `next_cursor` only) |

Encode cursors as opaque base64url JSON tokens `(sort_key, tie_breaker_id)` and HMAC-sign them if clients could tamper with sort fields.

## 3. Expand-and-Contract Zero-Downtime Migrations

Renaming or splitting a live column in one `ALTER TABLE` breaks old application pods during rolling deploys. Use the **4-phase Expand-and-Contract** pattern:
1. **Expand:** Add new column/table as nullable (`ALTER TABLE orders ADD COLUMN total_cents BIGINT`); deploy dual-write code (writes both old and new, reads old).
2. **Backfill:** Batch-copy historical rows in small transactions (`LIMIT 1000`) to avoid table locks and replication lag.
3. **Switch Reads:** Deploy code reading the new column (with fallback if needed), verify parity.
4. **Contract:** Stop writing old column, add `NOT NULL` constraint, and drop old column in a later release.

## 4. C4 Model & Architecture Decision Records (ADR)

Keep architecture documentation lightweight and version-controlled:
* **C4 Levels:** (1) **Context** (system + users + external systems), (2) **Container** (deployable services/DBs/queues), (3) **Component** (internal modules/boundaries), (4) **Code** (generated or omitted—never hand-maintain UML for volatile classes).
* **ADR Discipline (MADR):** Record irreversible or high-cost decisions in `docs/adr/NNNN-title.md` with *Context*, *Decision*, *Alternatives Considered*, and *Consequences*. Never delete superseded ADRs; mark them `Superseded by ADR-XXXX`.

## When NOT to Use

* **Do NOT** use keyset pagination on small (<1,000 row) admin tables where users explicitly need arbitrary page-number jumps (`Page 14 of 20`).
* **Do NOT** require `Idempotency-Key` on naturally idempotent `GET`, `PUT`, or `DELETE` endpoints; reserve it for non-idempotent `POST` state transitions.
* **Do NOT** write ADRs for trivial local choices (e.g., naming a helper function or picking a linter flag).
