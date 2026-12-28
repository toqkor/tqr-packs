"""Durable SQLite WAL and atomic JSONL runtime helpers for Software Factory operations.

Provides:
- DurableLogbook: unified SQLite WAL (+ optional JSONL) logbook for conveyor events,
  crash-recoverable runs, idempotent subtasks/steps, and human gates
- AndonQuarantineStore: persistent stop-the-line quarantine hold registry
- OrbitLedger: persistent SHA-256 baseline store and zero-drift checker
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import sqlite3
import uuid
from collections.abc import Callable, Iterator, Mapping, Sequence
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Any

_SKIP_DIRS: frozenset[str] = frozenset(
    {
        ".git",
        ".hg",
        ".svn",
        "__pycache__",
        ".pytest_cache",
        ".mypy_cache",
        ".ruff_cache",
        ".venv",
        "venv",
        "build",
        "dist",
    }
)


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _canonical_json(payload: Any) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class RunStatus(StrEnum):
    """Lifecycle states for a conveyor run."""

    RUNNING = "RUNNING"
    WAITING_HUMAN = "WAITING_HUMAN"
    SHIPPED = "SHIPPED"
    DECLINED = "DECLINED"
    STOPPED = "STOPPED"


class SubtaskState(StrEnum):
    """Execution states for an idempotent subtask checkpoint."""

    STARTED = "STARTED"
    COMPLETED = "COMPLETED"
    INTERRUPTED = "INTERRUPTED"
    FAILED = "FAILED"


class BudgetExceededError(RuntimeError):
    """Raised when a turn or subtask would exceed the run's hard USD budget."""


_DURABLE_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS conveyor_events (
    seq INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id TEXT NOT NULL UNIQUE,
    run_id TEXT NOT NULL,
    target TEXT NOT NULL,
    stage TEXT NOT NULL,
    status TEXT NOT NULL,
    payload_json TEXT NOT NULL,
    sha256 TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_conveyor_events_run ON conveyor_events(run_id, seq);

CREATE TABLE IF NOT EXISTS runs (
    run_id TEXT PRIMARY KEY,
    repo TEXT NOT NULL,
    status TEXT NOT NULL,
    budget_usd REAL NOT NULL,
    spent_usd REAL NOT NULL DEFAULT 0.0,
    metadata_json TEXT NOT NULL DEFAULT '{}',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS subtasks (
    run_id TEXT NOT NULL,
    subtask_id TEXT NOT NULL,
    idempotency_key TEXT NOT NULL UNIQUE,
    station TEXT NOT NULL,
    status TEXT NOT NULL,
    attempt INTEGER NOT NULL DEFAULT 1,
    result_json TEXT,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (run_id, subtask_id)
);

CREATE TABLE IF NOT EXISTS human_gates (
    gate_id TEXT PRIMARY KEY,
    run_id TEXT NOT NULL,
    gate_type TEXT NOT NULL,
    status TEXT NOT NULL,
    prompt TEXT NOT NULL,
    decision TEXT,
    created_at TEXT NOT NULL,
    decided_at TEXT
);

CREATE TABLE IF NOT EXISTS step_receipts (
    run_id TEXT NOT NULL,
    step_id TEXT NOT NULL,
    idempotency_key TEXT NOT NULL,
    station TEXT NOT NULL,
    status TEXT NOT NULL,
    attempt INTEGER NOT NULL DEFAULT 1,
    result_json TEXT,
    error_text TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    PRIMARY KEY (run_id, step_id, idempotency_key)
);
"""


@contextlib.contextmanager
def _connect_wal(db_path: Path, *, synchronous: str = "NORMAL") -> Iterator[sqlite3.Connection]:
    resolved = Path(db_path).expanduser().resolve()
    resolved.parent.mkdir(parents=True, exist_ok=True)
    sync_mode = "FULL" if synchronous == "FULL" else "NORMAL"
    with contextlib.closing(sqlite3.connect(str(resolved), timeout=15.0)) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute(f"PRAGMA synchronous={sync_mode};")
        conn.execute("PRAGMA busy_timeout=5000;")
        conn.execute("PRAGMA foreign_keys=ON;")
        conn.execute("PRAGMA wal_autocheckpoint=1000;")
        with conn:
            yield conn


class DurableLogbook:
    """Unified SQLite WAL (+ optional JSONL) logbook for ofs/v1 conveyor runs and events."""

    def __init__(
        self,
        db_path: Path | str,
        checkpoint_journal: Any = None,
        *,
        jsonl_path: Path | str | None = None,
    ) -> None:
        self.db_path = Path(db_path).expanduser().resolve()
        self.checkpoint_journal = checkpoint_journal
        self.jsonl_path = Path(jsonl_path).expanduser().resolve() if jsonl_path is not None else None
        self._init_schema()

    def _connect(self) -> contextlib.AbstractContextManager[sqlite3.Connection]:
        return _connect_wal(self.db_path, synchronous="FULL")

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(_DURABLE_SCHEMA_SQL)

    def record_event(
        self,
        run_id: str,
        stage: str,
        status: str,
        *,
        target: str = "software_factory",
        payload: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Append a signed conveyor stage event durably to SQLite WAL and optional JSONL."""
        clean_run = run_id.strip()
        clean_stage = stage.strip()
        clean_status = status.strip()
        if not clean_run or not clean_stage or not clean_status:
            raise ValueError("run_id, stage, and status must be non-empty strings.")

        created_at = _utc_now()
        event_id = f"evt-{uuid.uuid4().hex[:12]}"
        payload_dict = dict(payload or {})
        payload_json = _canonical_json(payload_dict)
        digest = _sha256_text(
            _canonical_json(
                {
                    "event_id": event_id,
                    "run_id": clean_run,
                    "target": target,
                    "stage": clean_stage,
                    "status": clean_status,
                    "payload": payload_dict,
                    "created_at": created_at,
                }
            )
        )

        with _connect_wal(self.db_path) as conn:
            cursor = conn.execute(
                """
                INSERT INTO conveyor_events
                    (event_id, run_id, target, stage, status, payload_json, sha256, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event_id,
                    clean_run,
                    target,
                    clean_stage,
                    clean_status,
                    payload_json,
                    digest,
                    created_at,
                ),
            )
            seq = int(cursor.lastrowid or 0)

        record: dict[str, Any] = {
            "seq": seq,
            "event_id": event_id,
            "run_id": clean_run,
            "target": target,
            "stage": clean_stage,
            "status": clean_status,
            "payload": payload_dict,
            "sha256": digest,
            "created_at": created_at,
        }

        if self.jsonl_path is not None:
            self.jsonl_path.parent.mkdir(parents=True, exist_ok=True)
            with self.jsonl_path.open("a", encoding="utf-8") as handle:
                handle.write(_canonical_json(record) + "\n")

        return record

    def list_events(
        self,
        run_id: str | None = None,
        *,
        limit: int = 50,
    ) -> list[dict[str, Any]]:
        """Query persisted conveyor events in ascending sequence order."""
        bounded = max(1, min(int(limit), 500))
        with _connect_wal(self.db_path) as conn:
            if run_id is not None and run_id.strip():
                rows = conn.execute(
                    """
                    SELECT seq, event_id, run_id, target, stage, status, payload_json, sha256, created_at
                    FROM conveyor_events
                    WHERE run_id = ?
                    ORDER BY seq ASC
                    LIMIT ?
                    """,
                    (run_id.strip(), bounded),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT seq, event_id, run_id, target, stage, status, payload_json, sha256, created_at
                    FROM conveyor_events
                    ORDER BY seq ASC
                    LIMIT ?
                    """,
                    (bounded,),
                ).fetchall()

        out: list[dict[str, Any]] = []
        for row in rows:
            out.append(
                {
                    "seq": int(row["seq"]),
                    "event_id": str(row["event_id"]),
                    "run_id": str(row["run_id"]),
                    "target": str(row["target"]),
                    "stage": str(row["stage"]),
                    "status": str(row["status"]),
                    "payload": json.loads(str(row["payload_json"])),
                    "sha256": str(row["sha256"]),
                    "created_at": str(row["created_at"]),
                }
            )
        return out

    def summary(self) -> dict[str, Any]:
        """Return aggregate event count and latest run metadata."""
        with _connect_wal(self.db_path) as conn:
            row = conn.execute(
                "SELECT COUNT(*) AS cnt, MAX(seq) AS max_seq FROM conveyor_events"
            ).fetchone()
            latest = conn.execute(
                "SELECT run_id, stage, status, created_at FROM conveyor_events ORDER BY seq DESC LIMIT 1"
            ).fetchone()
        return {
            "db_path": str(self.db_path),
            "event_count": int(row["cnt"]) if row is not None else 0,
            "latest_seq": int(row["max_seq"]) if row is not None and row["max_seq"] is not None else 0,
            "latest_run_id": str(latest["run_id"]) if latest is not None else None,
            "latest_stage": str(latest["stage"]) if latest is not None else None,
            "latest_status": str(latest["status"]) if latest is not None else None,
        }

    def start_run(
        self,
        run_id: str,
        repo: str,
        budget_usd: float = 5.0,
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Register or resume a conveyor run."""
        now = _utc_now()
        meta_json = json.dumps(metadata or {}, sort_keys=True)
        with self._connect() as conn:
            existing = conn.execute(
                "SELECT * FROM runs WHERE run_id = ?", (run_id,)
            ).fetchone()
            if existing is not None:
                return dict(existing)
            conn.execute(
                """
                INSERT INTO runs (run_id, repo, status, budget_usd, spent_usd, metadata_json, created_at, updated_at)
                VALUES (?, ?, ?, ?, 0.0, ?, ?, ?)
                """,
                (run_id, repo, RunStatus.RUNNING.value, float(budget_usd), meta_json, now, now),
            )
            row = conn.execute("SELECT * FROM runs WHERE run_id = ?", (run_id,)).fetchone()
            return dict(row) if row is not None else {}

    def get_run(self, run_id: str) -> dict[str, Any] | None:
        """Fetch run record by ID."""
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM runs WHERE run_id = ?", (run_id,)).fetchone()
            return dict(row) if row is not None else None

    def check_budget(self, run_id: str, next_cost_usd: float = 0.0) -> bool:
        """Return True if spending next_cost_usd stays within the run's hard budget."""
        run = self.get_run(run_id)
        if run is None:
            raise KeyError(f"Unknown run_id: {run_id}")
        return (float(run["spent_usd"]) + float(next_cost_usd)) <= float(run["budget_usd"])

    def record_spend(self, run_id: str, cost_usd: float) -> float:
        """Add cost_usd to spent_usd; raise BudgetExceededError if over hard cap."""
        if not self.check_budget(run_id, cost_usd):
            raise BudgetExceededError(
                f"Run {run_id} would exceed budget_usd with additional spend {cost_usd}"
            )
        now = _utc_now()
        with self._connect() as conn:
            conn.execute(
                "UPDATE runs SET spent_usd = spent_usd + ?, updated_at = ? WHERE run_id = ?",
                (float(cost_usd), now, run_id),
            )
            row = conn.execute("SELECT spent_usd FROM runs WHERE run_id = ?", (run_id,)).fetchone()
            return float(row["spent_usd"]) if row is not None else 0.0

    def checkpoint_subtask(
        self,
        run_id: str,
        subtask_id: str,
        idempotency_key: str,
        station: str,
        status: SubtaskState | str = SubtaskState.COMPLETED,
        result: Any = None,
    ) -> dict[str, Any]:
        """Persist subtask checkpoint; return cached result if idempotency_key already COMPLETED."""
        state_val = status.value if isinstance(status, SubtaskState) else str(status)
        now = _utc_now()
        res_json = json.dumps(result) if result is not None else None
        with self._connect() as conn:
            existing = conn.execute(
                "SELECT * FROM subtasks WHERE idempotency_key = ?", (idempotency_key,)
            ).fetchone()
            if existing is not None and existing["status"] == SubtaskState.COMPLETED.value:
                return {
                    "cached": True,
                    "status": existing["status"],
                    "attempt": int(existing["attempt"]),
                    "result": json.loads(existing["result_json"]) if existing["result_json"] else None,
                }
            if existing is not None:
                attempt = int(existing["attempt"]) + 1
                conn.execute(
                    """
                    UPDATE subtasks
                    SET status = ?, attempt = ?, result_json = ?, updated_at = ?
                    WHERE idempotency_key = ?
                    """,
                    (state_val, attempt, res_json, now, idempotency_key),
                )
            else:
                attempt = 1
                conn.execute(
                    """
                    INSERT INTO subtasks (run_id, subtask_id, idempotency_key, station, status, attempt, result_json, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (run_id, subtask_id, idempotency_key, station, state_val, attempt, res_json, now),
                )
            return {"cached": False, "status": state_val, "attempt": attempt, "result": result}

    def get_step_receipt(
        self,
        run_id: str,
        step_id: str,
        idempotency_key: str,
    ) -> dict[str, Any] | None:
        """Fetch an exact (run_id, step_id, idempotency_key) step receipt, if present."""
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT * FROM step_receipts
                WHERE run_id = ? AND step_id = ? AND idempotency_key = ?
                """,
                (run_id, step_id, idempotency_key),
            ).fetchone()
        if row is None:
            return None
        rec = dict(row)
        rec["result"] = json.loads(rec["result_json"]) if rec.get("result_json") is not None else None
        return rec

    def checkpoint_step(
        self,
        run_id: str,
        step_id: str,
        idempotency_key: str,
        *,
        station: str = "",
        status: SubtaskState | str = SubtaskState.COMPLETED,
        result: Any = None,
        error: str | None = None,
    ) -> dict[str, Any]:
        """Persist a (run_id, step_id, idempotency_key) step checkpoint; never overwrite COMPLETED."""
        state_val = status.value if isinstance(status, SubtaskState) else str(status)
        now = _utc_now()
        res_json = json.dumps(result) if result is not None else None
        with self._connect() as conn:
            existing = conn.execute(
                """
                SELECT * FROM step_receipts
                WHERE run_id = ? AND step_id = ? AND idempotency_key = ?
                """,
                (run_id, step_id, idempotency_key),
            ).fetchone()
            if existing is not None and existing["status"] == SubtaskState.COMPLETED.value:
                return {
                    "cached": True,
                    "replayed": True,
                    "run_id": run_id,
                    "step_id": step_id,
                    "idempotency_key": idempotency_key,
                    "station": existing["station"],
                    "status": existing["status"],
                    "attempt": int(existing["attempt"]),
                    "result": (
                        json.loads(existing["result_json"])
                        if existing["result_json"] is not None
                        else None
                    ),
                }
            if existing is not None:
                attempt = int(existing["attempt"]) + 1
                conn.execute(
                    """
                    UPDATE step_receipts
                    SET station = ?, status = ?, attempt = ?, result_json = ?, error_text = ?, updated_at = ?
                    WHERE run_id = ? AND step_id = ? AND idempotency_key = ?
                    """,
                    (
                        station or existing["station"],
                        state_val,
                        attempt,
                        res_json,
                        error,
                        now,
                        run_id,
                        step_id,
                        idempotency_key,
                    ),
                )
            else:
                attempt = 1
                conn.execute(
                    """
                    INSERT INTO step_receipts (
                        run_id, step_id, idempotency_key, station, status,
                        attempt, result_json, error_text, created_at, updated_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        run_id,
                        step_id,
                        idempotency_key,
                        station or "unknown",
                        state_val,
                        attempt,
                        res_json,
                        error,
                        now,
                        now,
                    ),
                )
        return {
            "cached": False,
            "replayed": False,
            "run_id": run_id,
            "step_id": step_id,
            "idempotency_key": idempotency_key,
            "station": station or "unknown",
            "status": state_val,
            "attempt": attempt,
            "result": result,
            "error_text": error,
        }

    def execute_idempotent_step(
        self,
        run_id: str,
        step_id: str,
        idempotency_key: str,
        fn: Callable[[], Any],
        *,
        station: str = "",
    ) -> dict[str, Any]:
        """Execute fn() once per (run_id, step_id, idempotency_key); replay returns cached receipt."""
        existing = self.get_step_receipt(run_id, step_id, idempotency_key)
        if existing is not None and existing["status"] == SubtaskState.COMPLETED.value:
            return {
                "cached": True,
                "replayed": True,
                "run_id": run_id,
                "step_id": step_id,
                "idempotency_key": idempotency_key,
                "station": existing["station"],
                "status": existing["status"],
                "attempt": int(existing["attempt"]),
                "result": existing["result"],
            }
        self.checkpoint_step(
            run_id,
            step_id,
            idempotency_key,
            station=station,
            status=SubtaskState.STARTED,
        )
        try:
            value = fn()
        except Exception as exc:
            self.checkpoint_step(
                run_id,
                step_id,
                idempotency_key,
                station=station,
                status=SubtaskState.FAILED,
                error=str(exc),
            )
            raise
        return self.checkpoint_step(
            run_id,
            step_id,
            idempotency_key,
            station=station,
            status=SubtaskState.COMPLETED,
            result=value,
        )

    def mark_interrupted(self, run_id: str, subtask_id: str, station: str = "") -> None:
        """Explicitly mark an in-flight subtask as INTERRUPTED so recovery never silently re-runs it."""
        now = _utc_now()
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM subtasks WHERE run_id = ? AND subtask_id = ?",
                (run_id, subtask_id),
            ).fetchone()
            if row is not None:
                conn.execute(
                    "UPDATE subtasks SET status = ?, updated_at = ? WHERE run_id = ? AND subtask_id = ?",
                    (SubtaskState.INTERRUPTED.value, now, run_id, subtask_id),
                )
            else:
                conn.execute(
                    """
                    INSERT INTO subtasks (run_id, subtask_id, idempotency_key, station, status, attempt, result_json, updated_at)
                    VALUES (?, ?, ?, ?, ?, 1, NULL, ?)
                    """,
                    (
                        run_id,
                        subtask_id,
                        f"{run_id}:{subtask_id}:interrupted",
                        station or "unknown",
                        SubtaskState.INTERRUPTED.value,
                        now,
                    ),
                )

    def pause_waiting_human(
        self,
        run_id: str,
        gate_id: str,
        gate_type: str = "approve",
        prompt: str = "",
    ) -> dict[str, Any]:
        """Durably pause run at a human gate (approve vs continue decoupled)."""
        now = _utc_now()
        with self._connect() as conn:
            conn.execute(
                "UPDATE runs SET status = ?, updated_at = ? WHERE run_id = ?",
                (RunStatus.WAITING_HUMAN.value, now, run_id),
            )
            conn.execute(
                """
                INSERT OR REPLACE INTO human_gates (gate_id, run_id, gate_type, status, prompt, decision, created_at, decided_at)
                VALUES (?, ?, ?, 'PENDING', ?, NULL, ?, NULL)
                """,
                (gate_id, run_id, gate_type, prompt, now),
            )
            row = conn.execute("SELECT * FROM human_gates WHERE gate_id = ?", (gate_id,)).fetchone()
            return dict(row) if row is not None else {}

    def resolve_human_gate(self, gate_id: str, decision: str) -> dict[str, Any]:
        """Resolve a pending human gate ('approved', 'send_back', or 'declined')."""
        if decision not in ("approved", "send_back", "declined"):
            raise ValueError(f"Unsupported gate decision: {decision}")
        now = _utc_now()
        next_run_status = (
            RunStatus.DECLINED.value if decision == "declined" else RunStatus.RUNNING.value
        )
        with self._connect() as conn:
            gate = conn.execute("SELECT * FROM human_gates WHERE gate_id = ?", (gate_id,)).fetchone()
            if gate is None:
                raise KeyError(f"Unknown gate_id: {gate_id}")
            conn.execute(
                "UPDATE human_gates SET status = 'RESOLVED', decision = ?, decided_at = ? WHERE gate_id = ?",
                (decision, now, gate_id),
            )
            conn.execute(
                "UPDATE runs SET status = ?, updated_at = ? WHERE run_id = ?",
                (next_run_status, now, gate["run_id"]),
            )
            updated = conn.execute("SELECT * FROM human_gates WHERE gate_id = ?", (gate_id,)).fetchone()
            return dict(updated) if updated is not None else {}

    def complete_run(self, run_id: str, status: RunStatus | str = RunStatus.SHIPPED) -> None:
        """Mark a run as SHIPPED, STOPPED, or DECLINED."""
        st = status.value if isinstance(status, RunStatus) else str(status)
        now = _utc_now()
        with self._connect() as conn:
            conn.execute(
                "UPDATE runs SET status = ?, updated_at = ? WHERE run_id = ?",
                (st, now, run_id),
            )

    def recover_run(self, run_id: str) -> dict[str, Any]:
        """Recover run state after crash or restart."""
        with self._connect() as conn:
            run = conn.execute("SELECT * FROM runs WHERE run_id = ?", (run_id,)).fetchone()
            if run is None:
                raise KeyError(f"Unknown run_id: {run_id}")
            subtasks = [
                dict(r)
                for r in conn.execute(
                    "SELECT * FROM subtasks WHERE run_id = ? ORDER BY updated_at ASC", (run_id,)
                ).fetchall()
            ]
            gates = [
                dict(r)
                for r in conn.execute(
                    "SELECT * FROM human_gates WHERE run_id = ? AND status = 'PENDING'", (run_id,)
                ).fetchall()
            ]
            steps = [
                dict(r)
                for r in conn.execute(
                    "SELECT step_id, idempotency_key, station, status, attempt FROM step_receipts WHERE run_id = ? ORDER BY updated_at ASC",
                    (run_id,),
                ).fetchall()
            ]
        return {
            "run": dict(run),
            "completed_keys": [
                s["idempotency_key"] for s in subtasks if s["status"] == SubtaskState.COMPLETED.value
            ],
            "completed_steps": [
                s for s in steps if s["status"] == SubtaskState.COMPLETED.value
            ],
            "interrupted_subtasks": [
                s["subtask_id"] for s in subtasks if s["status"] == SubtaskState.INTERRUPTED.value
            ],
            "pending_gates": gates,
        }


class AndonQuarantineStore:
    """Persistent SQLite WAL registry of stop-the-line Andon quarantine holds."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path).expanduser().resolve()
        self._init_schema()

    def _init_schema(self) -> None:
        with _connect_wal(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS andon_holds (
                    hold_id TEXT PRIMARY KEY,
                    target TEXT NOT NULL,
                    stage TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    blocked_surfaces_json TEXT NOT NULL,
                    active INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL,
                    released_at TEXT,
                    release_note TEXT
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_andon_holds_active ON andon_holds(active, target)"
            )

    def open_hold(
        self,
        target: str,
        stage: str,
        reason: str,
        *,
        blocked_surfaces: Sequence[str] = (),
    ) -> dict[str, Any]:
        """Create and persist a new active Andon quarantine hold."""
        clean_target = target.strip()
        clean_stage = stage.strip()
        clean_reason = reason.strip()
        if not clean_target or not clean_stage or not clean_reason:
            raise ValueError("target, stage, and reason must be non-empty strings.")

        hold_id = f"andon-{uuid.uuid4().hex[:12]}"
        created_at = _utc_now()
        surfaces = [str(s).strip() for s in blocked_surfaces if str(s).strip()]
        surfaces_json = _canonical_json(surfaces)

        with _connect_wal(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO andon_holds
                    (hold_id, target, stage, reason, blocked_surfaces_json, active, created_at)
                VALUES (?, ?, ?, ?, ?, 1, ?)
                """,
                (hold_id, clean_target, clean_stage, clean_reason, surfaces_json, created_at),
            )

        return {
            "hold_id": hold_id,
            "target": clean_target,
            "stage": clean_stage,
            "reason": clean_reason,
            "blocked_surfaces": surfaces,
            "active": True,
            "action": "HALT_AND_QUARANTINE",
            "created_at": created_at,
            "released_at": None,
            "release_note": None,
        }

    def list_holds(
        self,
        *,
        active_only: bool = True,
        target: str | None = None,
    ) -> list[dict[str, Any]]:
        """List persisted Andon quarantine holds."""
        clauses: list[str] = []
        params: list[Any] = []
        if active_only:
            clauses.append("active = 1")
        if target is not None and target.strip():
            clauses.append("target = ?")
            params.append(target.strip())

        where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
        query = (
            "SELECT hold_id, target, stage, reason, blocked_surfaces_json, active, "
            f"created_at, released_at, release_note FROM andon_holds {where_sql} "
            "ORDER BY created_at ASC, hold_id ASC"
        )
        with _connect_wal(self.db_path) as conn:
            rows = conn.execute(query, params).fetchall()

        return [
            {
                "hold_id": str(row["hold_id"]),
                "target": str(row["target"]),
                "stage": str(row["stage"]),
                "reason": str(row["reason"]),
                "blocked_surfaces": json.loads(str(row["blocked_surfaces_json"])),
                "active": bool(row["active"]),
                "action": "HALT_AND_QUARANTINE" if bool(row["active"]) else "RELEASED",
                "created_at": str(row["created_at"]),
                "released_at": str(row["released_at"]) if row["released_at"] is not None else None,
                "release_note": str(row["release_note"]) if row["release_note"] is not None else None,
            }
            for row in rows
        ]

    def release_hold(
        self,
        hold_id: str,
        *,
        release_note: str = "verified",
    ) -> dict[str, Any] | None:
        """Mark an existing Andon hold released after independent verification."""
        clean_id = hold_id.strip()
        if not clean_id:
            return None
        released_at = _utc_now()
        with _connect_wal(self.db_path) as conn:
            cursor = conn.execute(
                """
                UPDATE andon_holds
                SET active = 0, released_at = ?, release_note = ?
                WHERE hold_id = ?
                """,
                (released_at, release_note.strip() or "verified", clean_id),
            )
            if cursor.rowcount == 0:
                return None
            row = conn.execute(
                """
                SELECT hold_id, target, stage, reason, blocked_surfaces_json, active,
                       created_at, released_at, release_note
                FROM andon_holds WHERE hold_id = ?
                """,
                (clean_id,),
            ).fetchone()
        if row is None:
            return None
        return {
            "hold_id": str(row["hold_id"]),
            "target": str(row["target"]),
            "stage": str(row["stage"]),
            "reason": str(row["reason"]),
            "blocked_surfaces": json.loads(str(row["blocked_surfaces_json"])),
            "active": bool(row["active"]),
            "action": "RELEASED",
            "created_at": str(row["created_at"]),
            "released_at": str(row["released_at"]) if row["released_at"] is not None else None,
            "release_note": str(row["release_note"]) if row["release_note"] is not None else None,
        }


class OrbitLedger:
    """Persistent SQLite WAL store for Orbit SHA-256 artifact baselines and drift checks."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = Path(db_path).expanduser().resolve()
        self._init_schema()

    def _init_schema(self) -> None:
        with _connect_wal(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS orbit_baselines (
                    target TEXT NOT NULL,
                    artifact_key TEXT NOT NULL,
                    sha256 TEXT NOT NULL,
                    recorded_at TEXT NOT NULL,
                    PRIMARY KEY (target, artifact_key)
                )
                """
            )

    def record_baseline(
        self,
        target: str,
        hashes: Mapping[str, str],
    ) -> dict[str, Any]:
        """Persist or replace the expected SHA-256 baseline map for target."""
        clean_target = target.strip()
        if not clean_target:
            raise ValueError("target must be a non-empty string.")
        recorded_at = _utc_now()
        with _connect_wal(self.db_path) as conn:
            conn.execute("DELETE FROM orbit_baselines WHERE target = ?", (clean_target,))
            for key, digest in sorted(hashes.items()):
                conn.execute(
                    """
                    INSERT INTO orbit_baselines (target, artifact_key, sha256, recorded_at)
                    VALUES (?, ?, ?, ?)
                    """,
                    (clean_target, str(key), str(digest), recorded_at),
                )
        return {
            "target": clean_target,
            "artifact_count": len(hashes),
            "recorded_at": recorded_at,
            "baseline_sha256": _sha256_text(_canonical_json(dict(sorted(hashes.items())))),
        }

    def get_baseline(self, target: str) -> dict[str, str]:
        """Load the stored SHA-256 baseline map for target."""
        clean_target = target.strip()
        if not clean_target:
            return {}
        with _connect_wal(self.db_path) as conn:
            rows = conn.execute(
                """
                SELECT artifact_key, sha256
                FROM orbit_baselines
                WHERE target = ?
                ORDER BY artifact_key ASC
                """,
                (clean_target,),
            ).fetchall()
        return {str(row["artifact_key"]): str(row["sha256"]) for row in rows}

    def check_drift(
        self,
        target: str,
        actual_hashes: Mapping[str, str],
    ) -> dict[str, Any]:
        """Compare actual SHA-256 hashes against the persisted Orbit baseline."""
        expected = self.get_baseline(target)
        actual = {str(k): str(v) for k, v in actual_hashes.items()}
        matched: list[str] = []
        drifted: list[str] = []
        missing: list[str] = []
        extra: list[str] = []

        for key in sorted(expected):
            if key not in actual:
                missing.append(key)
            elif actual[key] == expected[key]:
                matched.append(key)
            else:
                drifted.append(key)
        for key in sorted(actual):
            if key not in expected:
                extra.append(key)

        drift_count = len(drifted) + len(missing) + len(extra)
        return {
            "target": target,
            "baseline_present": len(expected) > 0,
            "in_sync": len(expected) > 0 and drift_count == 0,
            "drift_count": drift_count,
            "matched": matched,
            "drifted": drifted,
            "missing": missing,
            "extra": extra,
        }

    @staticmethod
    def snapshot_directory(
        root_dir: Path,
        *,
        suffixes: Sequence[str] = (".py", ".toml", ".yaml", ".json", ".md"),
    ) -> dict[str, str]:
        """Compute deterministic SHA-256 digests for matching regular files under root_dir."""
        resolved = Path(root_dir).expanduser().resolve()
        if not resolved.is_dir():
            return {}
        allowed = {s.lower() for s in suffixes}
        hashes: dict[str, str] = {}
        for path in sorted(resolved.rglob("*")):
            if not path.is_file() or path.is_symlink():
                continue
            rel = path.relative_to(resolved)
            if any(part in _SKIP_DIRS for part in rel.parts):
                continue
            if allowed and path.suffix.lower() not in allowed:
                continue
            try:
                hashes[rel.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
            except OSError:
                continue
        return hashes


__all__ = [
    "AndonQuarantineStore",
    "BudgetExceededError",
    "DurableLogbook",
    "OrbitLedger",
    "RunStatus",
    "SubtaskState",
]
