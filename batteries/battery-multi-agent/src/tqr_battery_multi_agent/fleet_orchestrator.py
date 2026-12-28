"""Vendor-Neutral Fleet Orchestration Layer on top of AgentTeamCoordinator (SQLite WAL)."""

from __future__ import annotations

import contextlib
import hashlib
import hmac
import json
import re
import sqlite3
import threading
import time
import uuid
from collections import deque
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any

from .coord_db import AgentTeamCoordinator, _normalize_path, _normalize_str_seq

_GENESIS_HASH = "0" * 64
_SLUG_SAFE_RE = re.compile(r"[^A-Za-z0-9._-]+")


class FleetRoleArchetype(StrEnum):
    """Canonical vendor-neutral Fleet operational archetypes."""

    SOVEREIGN = "sovereign"
    COORDINATOR = "coordinator"
    PATROL = "patrol"
    VERIFIER = "verifier"
    INTEGRATOR = "integrator"
    EPHEMERAL_WORKER = "ephemeral_worker"
    STEWARD = "steward"


class WorkUnitScope(StrEnum):
    """Two-level work unit identifier hierarchy (hq-<slug> fleet vs <workspace>-<slug>)."""

    FLEET = "fleet"
    WORKSPACE = "workspace"


class ControlUnitKind(StrEnum):
    """Supported control-plane unit kinds for Fleet scheduling and recovery."""

    WORK = "work"
    CHECK = "check"
    RETRY = "retry"
    FAN_OUT = "fan_out"
    TALLY = "tally"
    DRAIN = "drain"
    SCOPE_CHECK = "scope_check"


FLEET_LIFECYCLE_STATES: tuple[str, ...] = (
    "queued",
    "leased",
    "running",
    "checkpointed",
    "verifying",
    "merge_queued",
    "merged",
    "reclaimed",
    "failed",
)

FLEET_LIFECYCLE_TRANSITIONS: tuple[tuple[str, str], ...] = (
    ("queued", "leased"),
    ("leased", "running"),
    ("running", "checkpointed"),
    ("checkpointed", "verifying"),
    ("verifying", "merge_queued"),
    ("merge_queued", "merged"),
    ("leased", "reclaimed"),
    ("running", "reclaimed"),
    ("reclaimed", "queued"),
    ("verifying", "failed"),
    ("merge_queued", "failed"),
    ("failed", "queued"),
)


@dataclass
class ConvoyRecord:
    """Fleet-level convoy tracking a batch of coordinated tasks and integrator readiness."""

    team_id: str
    convoy_id: str
    title: str
    workspace_id: str = "default"
    work_unit_id: str = ""
    status: str = "open"
    task_ids: list[str] = field(default_factory=list)
    created_by: str = "coordinator"
    created_at: float = 0.0
    updated_at: float = 0.0
    completed_at: float | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "team_id": self.team_id,
            "convoy_id": self.convoy_id,
            "title": self.title,
            "workspace_id": self.workspace_id,
            "work_unit_id": self.work_unit_id,
            "status": self.status,
            "task_ids": list(self.task_ids),
            "created_by": self.created_by,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "completed_at": self.completed_at,
            "metadata": dict(self.metadata),
        }


@dataclass
class LeaseSlot:
    """Persistent agent lease slot binding an agent to a task, work unit, and lease."""

    team_id: str
    agent_name: str
    workspace_id: str = "default"
    archetype: str = FleetRoleArchetype.STEWARD.value
    task_id: str = ""
    work_unit_id: str = ""
    convoy_id: str = ""
    flow_id: str = ""
    status: str = "idle"
    heartbeat_at: float = 0.0
    lease_expires_at: float = 0.0
    updated_at: float = 0.0
    payload: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "team_id": self.team_id,
            "agent_name": self.agent_name,
            "workspace_id": self.workspace_id,
            "archetype": self.archetype,
            "task_id": self.task_id,
            "work_unit_id": self.work_unit_id,
            "convoy_id": self.convoy_id,
            "flow_id": self.flow_id,
            "status": self.status,
            "heartbeat_at": self.heartbeat_at,
            "lease_expires_at": self.lease_expires_at,
            "updated_at": self.updated_at,
            "payload": dict(self.payload),
        }


@dataclass
class IdempotencyCheckpoint:
    """Replay-safe step checkpoint with deterministic idempotency_key."""

    checkpoint_id: int | None = None
    team_id: str = ""
    task_id: str = ""
    agent_name: str = ""
    flow_id: str = ""
    step_id: str = ""
    idempotency_key: str = ""
    status: str = "completed"
    already_completed: bool = False
    state: dict[str, Any] = field(default_factory=dict)
    created_at: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "checkpoint_id": self.checkpoint_id,
            "team_id": self.team_id,
            "task_id": self.task_id,
            "agent_name": self.agent_name,
            "flow_id": self.flow_id,
            "step_id": self.step_id,
            "idempotency_key": self.idempotency_key,
            "status": self.status,
            "already_completed": self.already_completed,
            "state": dict(self.state),
            "created_at": self.created_at,
        }


@dataclass
class HandoffCapsule:
    """Durable session handoff capsule capturing lease state and checkpoints."""

    capsule_id: str
    team_id: str
    from_agent: str
    to_agent: str
    task_id: str = ""
    workspace_id: str = "default"
    convoy_id: str = ""
    flow_id: str = ""
    reason: str = "session_handoff"
    summary: str = ""
    lease_snapshot: dict[str, Any] = field(default_factory=dict)
    checkpoints: list[dict[str, Any]] = field(default_factory=list)
    status: str = "pending"
    created_at: float = 0.0
    picked_up_at: float | None = None
    picked_up_by: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "capsule_id": self.capsule_id,
            "team_id": self.team_id,
            "from_agent": self.from_agent,
            "to_agent": self.to_agent,
            "task_id": self.task_id,
            "workspace_id": self.workspace_id,
            "convoy_id": self.convoy_id,
            "flow_id": self.flow_id,
            "reason": self.reason,
            "summary": self.summary,
            "lease_snapshot": dict(self.lease_snapshot),
            "checkpoints": list(self.checkpoints),
            "status": self.status,
            "created_at": self.created_at,
            "picked_up_at": self.picked_up_at,
            "picked_up_by": self.picked_up_by,
        }


@dataclass
class RecoveryReport:
    """Outcome report for durable session recovery from checkpoints and capsules."""

    team_id: str
    agent_name: str
    task_id: str = ""
    recovered_capsules: int = 0
    checkpoint_count: int = 0
    resumed_status: str = "none"
    timestamp: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "team_id": self.team_id,
            "agent_name": self.agent_name,
            "task_id": self.task_id,
            "recovered_capsules": self.recovered_capsules,
            "checkpoint_count": self.checkpoint_count,
            "resumed_status": self.resumed_status,
            "timestamp": self.timestamp,
        }


@dataclass
class PatrolReport:
    """Outcome report for lease-reclamation patrols and capability ledger sweeps."""

    patrol_type: str = "lease_patrol"
    team_id: str = ""
    workspace_id: str = "default"
    checked_leases: int = 0
    reclaimed_leases: list[dict[str, Any]] = field(default_factory=list)
    requeued_tasks: list[str] = field(default_factory=list)
    ledger_valid: bool = True
    ledger_issues: list[str] = field(default_factory=list)
    timestamp: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "patrol_type": self.patrol_type,
            "team_id": self.team_id,
            "workspace_id": self.workspace_id,
            "checked_leases": self.checked_leases,
            "reclaimed_leases": list(self.reclaimed_leases),
            "requeued_tasks": list(self.requeued_tasks),
            "ledger_valid": self.ledger_valid,
            "ledger_issues": list(self.ledger_issues),
            "timestamp": self.timestamp,
        }


@dataclass
class MergeQueueRequest:
    """Queued merge request managed by the Fleet Integrator."""

    mr_id: str
    team_id: str
    task_id: str
    workspace_id: str = "default"
    agent_name: str = ""
    convoy_id: str = ""
    branch: str = ""
    head_sha: str = ""
    diff_text: str = ""
    owned_paths: list[str] = field(default_factory=list)
    fingerprint: str = ""
    status: str = "queued"
    reason: str = ""
    created_at: float = 0.0
    processed_at: float | None = None
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "mr_id": self.mr_id,
            "team_id": self.team_id,
            "task_id": self.task_id,
            "workspace_id": self.workspace_id,
            "agent_name": self.agent_name,
            "convoy_id": self.convoy_id,
            "branch": self.branch,
            "head_sha": self.head_sha,
            "diff_text": self.diff_text,
            "owned_paths": list(self.owned_paths),
            "fingerprint": self.fingerprint,
            "status": self.status,
            "reason": self.reason,
            "created_at": self.created_at,
            "processed_at": self.processed_at,
            "metadata": dict(self.metadata),
        }


@dataclass
class MergeBatchResult:
    """Batch merge/reject outcome produced by Merge Queue processing."""

    team_id: str
    workspace_id: str | None = None
    processed_count: int = 0
    merged_mrs: list[dict[str, Any]] = field(default_factory=list)
    rejected_mrs: list[dict[str, Any]] = field(default_factory=list)
    conflicts: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "team_id": self.team_id,
            "workspace_id": self.workspace_id,
            "processed_count": self.processed_count,
            "merged_mrs": list(self.merged_mrs),
            "rejected_mrs": list(self.rejected_mrs),
            "conflicts": list(self.conflicts),
        }


@dataclass
class LedgerEvent:
    """Immutable SHA-256 hash-chained capability ledger event."""

    event_id: int | None
    team_id: str
    event_type: str
    actor: str
    subject_id: str
    work_unit_id: str = ""
    payload: dict[str, Any] = field(default_factory=dict)
    prev_hash: str = _GENESIS_HASH
    event_hash: str = ""
    created_at: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "event_id": self.event_id,
            "team_id": self.team_id,
            "event_type": self.event_type,
            "actor": self.actor,
            "subject_id": self.subject_id,
            "work_unit_id": self.work_unit_id,
            "payload": dict(self.payload),
            "prev_hash": self.prev_hash,
            "event_hash": self.event_hash,
            "created_at": self.created_at,
        }


@dataclass
class ControlUnitRecord:
    """Persisted control-plane unit for Fleet scheduling, checks, and drains."""

    unit_id: str
    team_id: str
    kind: str = ControlUnitKind.WORK.value
    workspace_id: str = "default"
    target_id: str = ""
    status: str = "pending"
    payload: dict[str, Any] = field(default_factory=dict)
    created_at: float = 0.0
    updated_at: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "unit_id": self.unit_id,
            "team_id": self.team_id,
            "kind": self.kind,
            "workspace_id": self.workspace_id,
            "target_id": self.target_id,
            "status": self.status,
            "payload": dict(self.payload),
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


@dataclass
class WorkerPoolConfig:
    """Declarative worker pool scaling and isolation configuration."""

    pool_id: str
    team_id: str
    archetype: str = FleetRoleArchetype.EPHEMERAL_WORKER.value
    min_active: int = 0
    max_active: int = 4
    isolation: str = "worktree"
    cooldown_seconds: float = 30.0
    created_at: float = 0.0
    updated_at: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "pool_id": self.pool_id,
            "team_id": self.team_id,
            "archetype": self.archetype,
            "min_active": self.min_active,
            "max_active": self.max_active,
            "isolation": self.isolation,
            "cooldown_seconds": self.cooldown_seconds,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }


@dataclass
class PoolScaleDecision:
    """Reconciliation decision for bounded worker pool scaling."""

    pool_id: str
    team_id: str
    current_active: int
    pending_units: int
    desired_active: int
    delta: int
    action: str
    reason: str
    timestamp: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "pool_id": self.pool_id,
            "team_id": self.team_id,
            "current_active": self.current_active,
            "pending_units": self.pending_units,
            "desired_active": self.desired_active,
            "delta": self.delta,
            "action": self.action,
            "reason": self.reason,
            "timestamp": self.timestamp,
        }


def resolve_fleet_archetype(role_or_agent: str) -> str:
    """Resolve a role or agent string to a canonical FleetRoleArchetype."""
    val = role_or_agent.strip().lower()
    for arch in FleetRoleArchetype:
        if arch.value in val:
            return arch.value
    return FleetRoleArchetype.STEWARD.value


def _coerce_work_unit_scope(scope: WorkUnitScope | str) -> WorkUnitScope:
    if isinstance(scope, WorkUnitScope):
        return scope
    raw = str(scope).strip().lower()
    if raw == WorkUnitScope.FLEET.value:
        return WorkUnitScope.FLEET
    if raw == WorkUnitScope.WORKSPACE.value:
        return WorkUnitScope.WORKSPACE
    raise ValueError(f"Unsupported WorkUnitScope: {scope!r} (expected 'fleet' or 'workspace').")


def _coerce_control_unit_kind(kind: ControlUnitKind | str) -> ControlUnitKind:
    if isinstance(kind, ControlUnitKind):
        return kind
    raw = str(kind).strip().lower()
    for member in ControlUnitKind:
        if raw == member.value:
            return member
    raise ValueError(f"Unsupported ControlUnitKind: {kind!r}.")


def _clean_slug(raw: str, *, field_name: str) -> str:
    cleaned = _SLUG_SAFE_RE.sub("-", str(raw).strip()).strip("-")
    if not cleaned:
        raise ValueError(f"{field_name} must not be empty.")
    return cleaned


def format_work_unit_id(scope: WorkUnitScope | str, workspace_id: str, slug: str) -> str:
    """Format a two-level work unit identifier (hq-<slug> vs <workspace>-<slug>)."""
    unit_scope = _coerce_work_unit_scope(scope)
    clean_slug = _clean_slug(slug, field_name="slug")
    if unit_scope == WorkUnitScope.FLEET:
        return clean_slug if clean_slug.startswith("hq-") else f"hq-{clean_slug}"
    clean_ws = _clean_slug(workspace_id or "default", field_name="workspace_id")
    prefix = f"{clean_ws}-"
    return clean_slug if clean_slug.startswith(prefix) else f"{prefix}{clean_slug}"


def reconcile_worker_pool(
    pool: WorkerPoolConfig,
    *,
    current_active: int,
    pending_units: int,
    now_ts: float | None = None,
) -> PoolScaleDecision:
    """Compute bounded scale-up/scale-down/hold decision for a worker pool."""
    ts = float(now_ts) if now_ts is not None else time.time()
    min_a = max(0, int(pool.min_active))
    max_a = max(min_a, int(pool.max_active))
    cur = max(0, int(current_active))
    pending = max(0, int(pending_units))

    desired = max(min_a, min(max_a, pending))
    delta = desired - cur
    if delta > 0:
        action = "scale_up"
        reason = f"Pending work ({pending}) requires {desired} active workers (currently {cur})."
    elif delta < 0:
        action = "scale_down"
        reason = f"Pending work ({pending}) needs {desired} active workers; draining {-delta}."
    else:
        action = "hold"
        reason = f"Active workers ({cur}) match desired capacity ({desired})."

    return PoolScaleDecision(
        pool_id=pool.pool_id,
        team_id=pool.team_id,
        current_active=cur,
        pending_units=pending,
        desired_active=desired,
        delta=delta,
        action=action,
        reason=reason,
        timestamp=ts,
    )


def verify_fleet_fsm_statefuzz(*, force_fallback: bool = False) -> dict[str, Any]:
    """Verify Fleet lifecycle FSM reachability via bridge_statefuzz_verify with stdlib BFS fallback."""
    try:
        from tqr.bridges.siblings import bridge_statefuzz_verify

        return bridge_statefuzz_verify(
            FLEET_LIFECYCLE_STATES,
            FLEET_LIFECYCLE_TRANSITIONS,
            "queued",
            force_fallback=force_fallback,
        )
    except ImportError:
        state_set = set(FLEET_LIFECYCLE_STATES)
        adj: dict[str, list[str]] = {s: [] for s in state_set}
        errors: list[str] = []
        for src, dst in FLEET_LIFECYCLE_TRANSITIONS:
            if src not in state_set or dst not in state_set:
                errors.append(f"Transition ({src!r} -> {dst!r}) references undeclared state.")
                continue
            adj[src].append(dst)
        reachable: set[str] = {"queued"}
        queue: deque[str] = deque(["queued"])
        while queue:
            cur = queue.popleft()
            for nxt in adj.get(cur, []):
                if nxt not in reachable:
                    reachable.add(nxt)
                    queue.append(nxt)
        unreachable = sorted(state_set - reachable)
        dead_end_states = sorted(s for s in reachable if not adj.get(s))
        return {
            "backend": "stdlib",
            "sibling_version": None,
            "valid": len(errors) == 0 and len(unreachable) == 0,
            "initial_state": "queued",
            "total_states": len(state_set),
            "reachable_states": sorted(reachable),
            "unreachable_states": unreachable,
            "dead_end_states": dead_end_states,
            "errors": errors,
        }


def _compute_ledger_hash(
    prev_hash: str,
    event_type: str,
    actor: str,
    subject_id: str,
    payload_json: str,
    created_at: float,
) -> str:
    material = f"{prev_hash}|{event_type}|{actor}|{subject_id}|{payload_json}|{created_at}"
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


def _parse_json_dict(raw: Any) -> dict[str, Any]:
    if not raw:
        return {}
    parsed = json.loads(str(raw))
    return parsed if isinstance(parsed, dict) else {}


def _parse_json_list(raw: Any) -> list[Any]:
    if not raw:
        return []
    parsed = json.loads(str(raw))
    return parsed if isinstance(parsed, list) else []


class FleetOrchestrator:
    """Fleet coordination and reliability layer sharing SQLite WAL DB with AgentTeamCoordinator."""

    def __init__(
        self,
        coordinator: AgentTeamCoordinator | None = None,
        db_path: Path | str | None = None,
        read_only: bool = False,
    ) -> None:
        if coordinator is None:
            self.coord = AgentTeamCoordinator(db_path=db_path, read_only=read_only)
            self.db_path = self.coord.db_path
        else:
            self.coord = coordinator
            self.db_path = Path(db_path).expanduser().resolve() if db_path else coordinator.db_path
        self.read_only = bool(read_only or getattr(self.coord, "read_only", False))
        self._lock = threading.RLock()
        if not self.read_only:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            self._init_schema()

    def _require_writable(self) -> None:
        if self.read_only:
            raise RuntimeError("FleetOrchestrator is in read_only mode.")

    @contextlib.contextmanager
    def _connect(self, *, immediate: bool = False) -> Iterator[sqlite3.Connection]:
        if self.read_only:
            import urllib.parse

            resolved = self.db_path.resolve()
            has_wal = Path(f"{resolved}-wal").exists()
            ro_query = "mode=ro" if has_wal else "mode=ro&immutable=1"
            ro_uri = f"file:{urllib.parse.quote(str(resolved), safe='/')}?{ro_query}"
            conn_cm = contextlib.closing(
                sqlite3.connect(ro_uri, uri=True, timeout=30.0, isolation_level=None)
            )
        else:
            conn_cm = contextlib.closing(
                sqlite3.connect(self.db_path, timeout=30.0, isolation_level=None)
            )
        with conn_cm as db:
            db.row_factory = sqlite3.Row
            if not self.read_only:
                db.execute("PRAGMA journal_mode=WAL")
            else:
                db.execute("PRAGMA query_only=ON")
            db.execute("PRAGMA busy_timeout=30000")
            db.execute("PRAGMA foreign_keys=ON")
            if self.read_only:
                yield db
                return
            db.execute("BEGIN IMMEDIATE" if immediate else "BEGIN")
            try:
                yield db
                db.execute("COMMIT")
            except Exception:
                with contextlib.suppress(sqlite3.Error):
                    db.execute("ROLLBACK")
                raise

    def _init_schema(self) -> None:
        with self._lock, self._connect(immediate=True) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS team_convoys (
                    team_id TEXT NOT NULL,
                    convoy_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    workspace_id TEXT NOT NULL DEFAULT 'default',
                    work_unit_id TEXT NOT NULL DEFAULT '',
                    status TEXT NOT NULL DEFAULT 'open',
                    task_ids_json TEXT NOT NULL DEFAULT '[]',
                    created_by TEXT NOT NULL DEFAULT 'coordinator',
                    created_at REAL NOT NULL,
                    updated_at REAL NOT NULL,
                    completed_at REAL,
                    metadata_json TEXT NOT NULL DEFAULT '{}',
                    PRIMARY KEY (team_id, convoy_id),
                    FOREIGN KEY (team_id) REFERENCES teams(team_id) ON DELETE CASCADE
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS agent_leases (
                    team_id TEXT NOT NULL,
                    agent_name TEXT NOT NULL,
                    workspace_id TEXT NOT NULL DEFAULT 'default',
                    archetype TEXT NOT NULL DEFAULT 'steward',
                    task_id TEXT NOT NULL DEFAULT '',
                    work_unit_id TEXT NOT NULL DEFAULT '',
                    convoy_id TEXT NOT NULL DEFAULT '',
                    flow_id TEXT NOT NULL DEFAULT '',
                    status TEXT NOT NULL DEFAULT 'idle',
                    heartbeat_at REAL NOT NULL,
                    lease_expires_at REAL NOT NULL,
                    updated_at REAL NOT NULL,
                    payload_json TEXT NOT NULL DEFAULT '{}',
                    PRIMARY KEY (team_id, agent_name),
                    FOREIGN KEY (team_id) REFERENCES teams(team_id) ON DELETE CASCADE
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS idempotency_checkpoints (
                    checkpoint_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    team_id TEXT NOT NULL,
                    task_id TEXT NOT NULL,
                    agent_name TEXT NOT NULL,
                    flow_id TEXT NOT NULL DEFAULT '',
                    step_id TEXT NOT NULL,
                    idempotency_key TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'completed',
                    state_json TEXT NOT NULL DEFAULT '{}',
                    created_at REAL NOT NULL,
                    UNIQUE (team_id, idempotency_key),
                    FOREIGN KEY (team_id) REFERENCES teams(team_id) ON DELETE CASCADE
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS handoff_capsules (
                    capsule_id TEXT PRIMARY KEY,
                    team_id TEXT NOT NULL,
                    from_agent TEXT NOT NULL,
                    to_agent TEXT NOT NULL,
                    task_id TEXT NOT NULL DEFAULT '',
                    workspace_id TEXT NOT NULL DEFAULT 'default',
                    convoy_id TEXT NOT NULL DEFAULT '',
                    flow_id TEXT NOT NULL DEFAULT '',
                    reason TEXT NOT NULL DEFAULT 'session_handoff',
                    summary TEXT NOT NULL DEFAULT '',
                    lease_snapshot_json TEXT NOT NULL DEFAULT '{}',
                    checkpoints_json TEXT NOT NULL DEFAULT '[]',
                    status TEXT NOT NULL DEFAULT 'pending',
                    created_at REAL NOT NULL,
                    picked_up_at REAL,
                    picked_up_by TEXT NOT NULL DEFAULT '',
                    FOREIGN KEY (team_id) REFERENCES teams(team_id) ON DELETE CASCADE
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS merge_queue (
                    mr_id TEXT PRIMARY KEY,
                    team_id TEXT NOT NULL,
                    task_id TEXT NOT NULL,
                    workspace_id TEXT NOT NULL DEFAULT 'default',
                    agent_name TEXT NOT NULL DEFAULT '',
                    convoy_id TEXT NOT NULL DEFAULT '',
                    branch TEXT NOT NULL DEFAULT '',
                    head_sha TEXT NOT NULL DEFAULT '',
                    diff_text TEXT NOT NULL DEFAULT '',
                    owned_paths_json TEXT NOT NULL DEFAULT '[]',
                    fingerprint TEXT NOT NULL DEFAULT '',
                    status TEXT NOT NULL DEFAULT 'queued',
                    reason TEXT NOT NULL DEFAULT '',
                    created_at REAL NOT NULL,
                    processed_at REAL,
                    metadata_json TEXT NOT NULL DEFAULT '{}',
                    FOREIGN KEY (team_id) REFERENCES teams(team_id) ON DELETE CASCADE
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS capability_ledger (
                    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    team_id TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    subject_id TEXT NOT NULL,
                    work_unit_id TEXT NOT NULL DEFAULT '',
                    payload_json TEXT NOT NULL,
                    prev_hash TEXT NOT NULL,
                    event_hash TEXT NOT NULL,
                    created_at REAL NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS control_units (
                    unit_id TEXT PRIMARY KEY,
                    team_id TEXT NOT NULL,
                    kind TEXT NOT NULL DEFAULT 'work',
                    workspace_id TEXT NOT NULL DEFAULT 'default',
                    target_id TEXT NOT NULL DEFAULT '',
                    status TEXT NOT NULL DEFAULT 'pending',
                    payload_json TEXT NOT NULL DEFAULT '{}',
                    created_at REAL NOT NULL,
                    updated_at REAL NOT NULL,
                    FOREIGN KEY (team_id) REFERENCES teams(team_id) ON DELETE CASCADE
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS worker_pools (
                    team_id TEXT NOT NULL,
                    pool_id TEXT NOT NULL,
                    archetype TEXT NOT NULL DEFAULT 'ephemeral_worker',
                    min_active INTEGER NOT NULL DEFAULT 0,
                    max_active INTEGER NOT NULL DEFAULT 4,
                    isolation TEXT NOT NULL DEFAULT 'worktree',
                    cooldown_seconds REAL NOT NULL DEFAULT 30.0,
                    created_at REAL NOT NULL,
                    updated_at REAL NOT NULL,
                    PRIMARY KEY (team_id, pool_id),
                    FOREIGN KEY (team_id) REFERENCES teams(team_id) ON DELETE CASCADE
                )
                """
            )

    def _append_ledger_locked(
        self,
        conn: sqlite3.Connection,
        *,
        team_id: str,
        event_type: str,
        actor: str,
        subject_id: str,
        work_unit_id: str = "",
        payload: dict[str, Any] | None = None,
    ) -> LedgerEvent:
        ts = time.time()
        payload_json = json.dumps(payload or {}, ensure_ascii=False, sort_keys=True)
        last_row = conn.execute(
            "SELECT event_hash FROM capability_ledger ORDER BY event_id DESC LIMIT 1"
        ).fetchone()
        prev_hash = str(last_row["event_hash"]) if last_row is not None else _GENESIS_HASH
        event_hash = _compute_ledger_hash(prev_hash, event_type, actor, subject_id, payload_json, ts)
        cur = conn.execute(
            "INSERT INTO capability_ledger (team_id, event_type, actor, subject_id, work_unit_id, payload_json, prev_hash, event_hash, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (team_id, event_type, actor, subject_id, work_unit_id, payload_json, prev_hash, event_hash, ts),
        )
        return LedgerEvent(
            event_id=int(cur.lastrowid) if cur.lastrowid is not None else None,
            team_id=team_id,
            event_type=event_type,
            actor=actor,
            subject_id=subject_id,
            work_unit_id=work_unit_id,
            payload=dict(payload or {}),
            prev_hash=prev_hash,
            event_hash=event_hash,
            created_at=ts,
        )

    def verify_capability_ledger(self, team_id: str | None = None) -> dict[str, Any]:
        """Verify SHA-256 hash-chain integrity of capability_ledger via hmac.compare_digest."""
        if not self.db_path.exists():
            return {"valid": True, "team_id": team_id, "checked_events": 0, "head_hash": "", "issues": []}
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM capability_ledger ORDER BY event_id ASC").fetchall()
        expected_prev = _GENESIS_HASH
        issues: list[str] = []
        head_hash = ""
        checked = 0
        for r in rows:
            if not hmac.compare_digest(str(r["prev_hash"]), expected_prev):
                issues.append(f"prev_hash mismatch at event_id={r['event_id']}")
            recomputed = _compute_ledger_hash(
                str(r["prev_hash"]),
                str(r["event_type"]),
                str(r["actor"]),
                str(r["subject_id"]),
                str(r["payload_json"]),
                float(r["created_at"]),
            )
            if not hmac.compare_digest(str(r["event_hash"]), recomputed):
                issues.append(f"event_hash mismatch at event_id={r['event_id']}")
            expected_prev = str(r["event_hash"])
            head_hash = expected_prev
            if team_id is None or str(r["team_id"]) == team_id:
                checked += 1
        return {
            "valid": len(issues) == 0,
            "team_id": team_id,
            "checked_events": checked,
            "head_hash": head_hash,
            "issues": issues,
        }

    def create_convoy(
        self,
        team_id: str,
        convoy_id: str,
        title: str,
        *,
        workspace_id: str = "default",
        task_ids: Sequence[str] = (),
        created_by: str = "coordinator",
        metadata: dict[str, Any] | None = None,
    ) -> ConvoyRecord:
        self._require_writable()
        now = time.time()
        work_unit_id = format_work_unit_id(WorkUnitScope.FLEET, workspace_id, convoy_id)
        clean_tasks = _normalize_str_seq(task_ids)
        with self._lock, self._connect(immediate=True) as conn:
            self.coord._require_team(conn, team_id)
            conn.execute(
                """
                INSERT INTO team_convoys (
                    team_id, convoy_id, title, workspace_id, work_unit_id, status, task_ids_json,
                    created_by, created_at, updated_at, completed_at, metadata_json
                )
                VALUES (?, ?, ?, ?, ?, 'open', ?, ?, ?, ?, NULL, ?)
                """,
                (
                    team_id,
                    convoy_id,
                    title,
                    workspace_id,
                    work_unit_id,
                    json.dumps(clean_tasks),
                    created_by,
                    now,
                    now,
                    json.dumps(metadata or {}),
                ),
            )
            self._append_ledger_locked(
                conn,
                team_id=team_id,
                event_type="convoy_created",
                actor=created_by,
                subject_id=convoy_id,
                work_unit_id=work_unit_id,
            )
            row = conn.execute(
                "SELECT * FROM team_convoys WHERE team_id = ? AND convoy_id = ?",
                (team_id, convoy_id),
            ).fetchone()
            return ConvoyRecord(
                team_id=str(row["team_id"]),
                convoy_id=str(row["convoy_id"]),
                title=str(row["title"]),
                workspace_id=str(row["workspace_id"]),
                work_unit_id=str(row["work_unit_id"]),
                status=str(row["status"]),
                task_ids=[str(x) for x in _parse_json_list(row["task_ids_json"])],
                created_by=str(row["created_by"]),
                created_at=float(row["created_at"]),
                updated_at=float(row["updated_at"]),
                completed_at=None,
                metadata=_parse_json_dict(row["metadata_json"]),
            )

    def list_convoys(self, team_id: str) -> list[ConvoyRecord]:
        if not self.db_path.exists():
            return []
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM team_convoys WHERE team_id = ? ORDER BY created_at DESC",
                (team_id,),
            ).fetchall()
            return [
                ConvoyRecord(
                    team_id=str(r["team_id"]),
                    convoy_id=str(r["convoy_id"]),
                    title=str(r["title"]),
                    workspace_id=str(r["workspace_id"]),
                    work_unit_id=str(r["work_unit_id"]),
                    status=str(r["status"]),
                    task_ids=[str(x) for x in _parse_json_list(r["task_ids_json"])],
                    created_by=str(r["created_by"]),
                    created_at=float(r["created_at"]),
                    updated_at=float(r["updated_at"]),
                    completed_at=float(r["completed_at"]) if r["completed_at"] is not None else None,
                    metadata=_parse_json_dict(r["metadata_json"]),
                )
                for r in rows
            ]

    def assign_work(
        self,
        team_id: str,
        agent_name: str,
        task_id: str,
        *,
        workspace_id: str = "default",
        convoy_id: str = "",
        flow_id: str = "",
        lease_seconds: float = 300.0,
    ) -> LeaseSlot:
        """Bind a task onto an agent's persistent lease slot after claiming it in the DAG."""
        self._require_writable()
        claimed = self.coord.claim_task(team_id, task_id, agent_name)
        if claimed is None:
            raise ValueError(f"Task {task_id!r} is not ready or conflicts on owned_paths.")
        now = time.time()
        work_unit_id = format_work_unit_id(WorkUnitScope.WORKSPACE, workspace_id, task_id)
        arch = resolve_fleet_archetype(agent_name)
        with self._lock, self._connect(immediate=True) as conn:
            conn.execute(
                """
                INSERT INTO agent_leases (
                    team_id, agent_name, workspace_id, archetype, task_id, work_unit_id, convoy_id, flow_id,
                    status, heartbeat_at, lease_expires_at, updated_at, payload_json
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'active', ?, ?, ?, '{}')
                ON CONFLICT(team_id, agent_name) DO UPDATE SET
                    workspace_id = excluded.workspace_id,
                    archetype = excluded.archetype,
                    task_id = excluded.task_id,
                    work_unit_id = excluded.work_unit_id,
                    convoy_id = excluded.convoy_id,
                    flow_id = excluded.flow_id,
                    status = 'active',
                    heartbeat_at = excluded.heartbeat_at,
                    lease_expires_at = excluded.lease_expires_at,
                    updated_at = excluded.updated_at
                """,
                (
                    team_id,
                    agent_name,
                    workspace_id,
                    arch,
                    task_id,
                    work_unit_id,
                    convoy_id,
                    flow_id,
                    now,
                    now + float(lease_seconds),
                    now,
                ),
            )
            self._append_ledger_locked(
                conn,
                team_id=team_id,
                event_type="work_assigned",
                actor=agent_name,
                subject_id=task_id,
                work_unit_id=work_unit_id,
            )
            row = conn.execute(
                "SELECT * FROM agent_leases WHERE team_id = ? AND agent_name = ?",
                (team_id, agent_name),
            ).fetchone()
            return LeaseSlot(
                team_id=str(row["team_id"]),
                agent_name=str(row["agent_name"]),
                workspace_id=str(row["workspace_id"]),
                archetype=str(row["archetype"]),
                task_id=str(row["task_id"]),
                work_unit_id=str(row["work_unit_id"]),
                convoy_id=str(row["convoy_id"]),
                flow_id=str(row["flow_id"]),
                status=str(row["status"]),
                heartbeat_at=float(row["heartbeat_at"]),
                lease_expires_at=float(row["lease_expires_at"]),
                updated_at=float(row["updated_at"]),
                payload=_parse_json_dict(row["payload_json"]),
            )

    def record_idempotency_checkpoint(
        self,
        team_id: str,
        task_id: str,
        agent_name: str,
        step_id: str,
        *,
        flow_id: str = "",
        state: dict[str, Any] | None = None,
    ) -> IdempotencyCheckpoint:
        self._require_writable()
        idem_key = f"{task_id}:{agent_name}:{step_id}"
        now = time.time()
        with self._lock, self._connect(immediate=True) as conn:
            existing = conn.execute(
                "SELECT * FROM idempotency_checkpoints WHERE team_id = ? AND idempotency_key = ?",
                (team_id, idem_key),
            ).fetchone()
            if existing is not None:
                return IdempotencyCheckpoint(
                    checkpoint_id=int(existing["checkpoint_id"]),
                    team_id=str(existing["team_id"]),
                    task_id=str(existing["task_id"]),
                    agent_name=str(existing["agent_name"]),
                    flow_id=str(existing["flow_id"]),
                    step_id=str(existing["step_id"]),
                    idempotency_key=str(existing["idempotency_key"]),
                    status=str(existing["status"]),
                    already_completed=True,
                    state=_parse_json_dict(existing["state_json"]),
                    created_at=float(existing["created_at"]),
                )
            cur = conn.execute(
                "INSERT INTO idempotency_checkpoints (team_id, task_id, agent_name, flow_id, step_id, idempotency_key, status, state_json, created_at) VALUES (?, ?, ?, ?, ?, ?, 'completed', ?, ?)",
                (team_id, task_id, agent_name, flow_id, step_id, idem_key, json.dumps(state or {}), now),
            )
            return IdempotencyCheckpoint(
                checkpoint_id=int(cur.lastrowid) if cur.lastrowid is not None else None,
                team_id=team_id,
                task_id=task_id,
                agent_name=agent_name,
                flow_id=flow_id,
                step_id=step_id,
                idempotency_key=idem_key,
                status="completed",
                already_completed=False,
                state=dict(state or {}),
                created_at=now,
            )

    def handoff(
        self,
        team_id: str,
        from_agent: str,
        to_agent: str,
        task_id: str = "",
        *,
        summary: str = "",
        reason: str = "session_handoff",
    ) -> HandoffCapsule:
        self._require_writable()
        now = time.time()
        capsule_id = f"cap_{uuid.uuid4().hex[:12]}"
        with self._lock, self._connect(immediate=True) as conn:
            lease_row = conn.execute(
                "SELECT * FROM agent_leases WHERE team_id = ? AND agent_name = ?",
                (team_id, from_agent),
            ).fetchone()
            lease_snap = dict(lease_row) if lease_row is not None else {}
            cp_rows = conn.execute(
                "SELECT * FROM idempotency_checkpoints WHERE team_id = ? AND task_id = ? ORDER BY checkpoint_id ASC",
                (team_id, task_id),
            ).fetchall()
            cps = [dict(r) for r in cp_rows]
            conn.execute(
                """
                INSERT INTO handoff_capsules (
                    capsule_id, team_id, from_agent, to_agent, task_id, reason, summary,
                    lease_snapshot_json, checkpoints_json, status, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'pending', ?)
                """,
                (capsule_id, team_id, from_agent, to_agent, task_id, reason, summary, json.dumps(lease_snap), json.dumps(cps), now),
            )
            self._append_ledger_locked(
                conn,
                team_id=team_id,
                event_type="handoff_created",
                actor=from_agent,
                subject_id=capsule_id,
            )
            return HandoffCapsule(
                capsule_id=capsule_id,
                team_id=team_id,
                from_agent=from_agent,
                to_agent=to_agent,
                task_id=task_id,
                reason=reason,
                summary=summary,
                lease_snapshot=lease_snap,
                checkpoints=cps,
                status="pending",
                created_at=now,
            )

    def run_lease_patrol(
        self, team_id: str, workspace_id: str = "default", *, now_ts: float | None = None
    ) -> PatrolReport:
        self._require_writable()
        now = float(now_ts) if now_ts is not None else time.time()
        reclaimed: list[dict[str, Any]] = []
        requeued: list[str] = []
        with self._lock, self._connect(immediate=True) as conn:
            rows = conn.execute(
                "SELECT * FROM agent_leases WHERE team_id = ? AND workspace_id = ?",
                (team_id, workspace_id),
            ).fetchall()
            for r in rows:
                if str(r["status"]) == "active" and float(r["lease_expires_at"]) <= now:
                    tid = str(r["task_id"])
                    aname = str(r["agent_name"])
                    conn.execute(
                        "UPDATE agent_leases SET status = 'reclaimed', updated_at = ? WHERE team_id = ? AND agent_name = ?",
                        (now, team_id, aname),
                    )
                    if tid:
                        conn.execute(
                            "UPDATE team_tasks SET status = 'pending', claimed_by = '', updated_at = ? WHERE team_id = ? AND task_id = ? AND status = 'in_progress'",
                            (now, team_id, tid),
                        )
                        requeued.append(tid)
                    reclaimed.append({"agent_name": aname, "task_id": tid})
        ledger = self.verify_capability_ledger(team_id)
        return PatrolReport(
            patrol_type="lease_patrol",
            team_id=team_id,
            workspace_id=workspace_id,
            checked_leases=len(rows),
            reclaimed_leases=reclaimed,
            requeued_tasks=requeued,
            ledger_valid=bool(ledger["valid"]),
            ledger_issues=list(ledger["issues"]),
            timestamp=now,
        )

    def enqueue_merge_request(
        self,
        team_id: str,
        task_id: str,
        *,
        workspace_id: str = "default",
        agent_name: str = "",
        convoy_id: str = "",
        branch: str = "",
        diff_text: str = "",
        owned_paths: Sequence[str] = (),
    ) -> MergeQueueRequest:
        self._require_writable()
        now = time.time()
        mr_id = f"mr_{uuid.uuid4().hex[:12]}"
        paths = _normalize_str_seq(owned_paths, normalize_paths=True)
        fp = hashlib.sha256(f"{team_id}|{task_id}|{branch}|{diff_text}".encode()).hexdigest()
        with self._lock, self._connect(immediate=True) as conn:
            self.coord._require_team(conn, team_id)
            conn.execute(
                """
                INSERT INTO merge_queue (
                    mr_id, team_id, task_id, workspace_id, agent_name, convoy_id, branch,
                    diff_text, owned_paths_json, fingerprint, status, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'queued', ?)
                """,
                (mr_id, team_id, task_id, workspace_id, agent_name, convoy_id, branch, diff_text, json.dumps(paths), fp, now),
            )
            return MergeQueueRequest(
                mr_id=mr_id,
                team_id=team_id,
                task_id=task_id,
                workspace_id=workspace_id,
                agent_name=agent_name,
                convoy_id=convoy_id,
                branch=branch,
                diff_text=diff_text,
                owned_paths=paths,
                fingerprint=fp,
                status="queued",
                created_at=now,
            )

    def process_merge_queue(self, team_id: str, *, workspace_id: str | None = None) -> MergeBatchResult:
        self._require_writable()
        now = time.time()
        merged: list[dict[str, Any]] = []
        rejected: list[dict[str, Any]] = []
        conflicts: list[dict[str, Any]] = []
        seen_paths: set[str] = set()

        with self._lock, self._connect(immediate=True) as conn:
            rows = conn.execute(
                "SELECT * FROM merge_queue WHERE team_id = ? AND status = 'queued' AND (? IS NULL OR workspace_id = ?) ORDER BY created_at ASC",
                (team_id, workspace_id, workspace_id),
            ).fetchall()
            for r in rows:
                paths = {_normalize_path(str(p)) for p in _parse_json_list(r["owned_paths_json"])}
                overlap = sorted(paths & seen_paths)
                if overlap:
                    reason = f"Path conflict on {', '.join(overlap)}"
                    conn.execute(
                        "UPDATE merge_queue SET status = 'rejected', reason = ?, processed_at = ? WHERE mr_id = ?",
                        (reason, now, r["mr_id"]),
                    )
                    rejected.append({"mr_id": str(r["mr_id"]), "task_id": str(r["task_id"]), "reason": reason})
                    conflicts.append({"mr_id": str(r["mr_id"]), "overlapping_paths": overlap})
                else:
                    seen_paths.update(paths)
                    conn.execute(
                        "UPDATE merge_queue SET status = 'merged', processed_at = ? WHERE mr_id = ?",
                        (now, r["mr_id"]),
                    )
                    merged.append({"mr_id": str(r["mr_id"]), "task_id": str(r["task_id"]), "fingerprint": str(r["fingerprint"])})
        return MergeBatchResult(
            team_id=team_id,
            workspace_id=workspace_id,
            processed_count=len(rows),
            merged_mrs=merged,
            rejected_mrs=rejected,
            conflicts=conflicts,
        )

    def enqueue_control_unit(
        self,
        team_id: str,
        kind: ControlUnitKind | str = ControlUnitKind.WORK,
        *,
        unit_id: str | None = None,
        workspace_id: str = "default",
        target_id: str = "",
        payload: dict[str, Any] | None = None,
    ) -> ControlUnitRecord:
        self._require_writable()
        coerced = _coerce_control_unit_kind(kind)
        uid = unit_id or f"cu_{uuid.uuid4().hex[:12]}"
        now = time.time()
        with self._lock, self._connect(immediate=True) as conn:
            self.coord._require_team(conn, team_id)
            conn.execute(
                """
                INSERT INTO control_units (
                    unit_id, team_id, kind, workspace_id, target_id, status, payload_json, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, 'pending', ?, ?, ?)
                """,
                (uid, team_id, coerced.value, workspace_id, target_id, json.dumps(payload or {}), now, now),
            )
            self._append_ledger_locked(
                conn,
                team_id=team_id,
                event_type="control_unit_enqueued",
                actor="coordinator",
                subject_id=uid,
                payload={"kind": coerced.value, "target_id": target_id},
            )
        return ControlUnitRecord(
            unit_id=uid,
            team_id=team_id,
            kind=coerced.value,
            workspace_id=workspace_id,
            target_id=target_id,
            status="pending",
            payload=dict(payload or {}),
            created_at=now,
            updated_at=now,
        )

    def list_control_units(
        self, team_id: str, *, status: str | None = None, kind: str | None = None
    ) -> list[ControlUnitRecord]:
        if not self.db_path.exists():
            return []
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM control_units
                WHERE team_id = ?
                  AND (? IS NULL OR status = ?)
                  AND (? IS NULL OR kind = ?)
                ORDER BY created_at ASC
                """,
                (team_id, status, status, kind, kind),
            ).fetchall()
            return [
                ControlUnitRecord(
                    unit_id=str(r["unit_id"]),
                    team_id=str(r["team_id"]),
                    kind=str(r["kind"]),
                    workspace_id=str(r["workspace_id"]),
                    target_id=str(r["target_id"]),
                    status=str(r["status"]),
                    payload=_parse_json_dict(r["payload_json"]),
                    created_at=float(r["created_at"]),
                    updated_at=float(r["updated_at"]),
                )
                for r in rows
            ]

    def configure_pool(
        self,
        team_id: str,
        pool_id: str,
        *,
        archetype: FleetRoleArchetype | str = FleetRoleArchetype.EPHEMERAL_WORKER,
        min_active: int = 0,
        max_active: int = 4,
        isolation: str = "worktree",
        cooldown_seconds: float = 30.0,
    ) -> WorkerPoolConfig:
        self._require_writable()
        arch_val = archetype.value if isinstance(archetype, FleetRoleArchetype) else resolve_fleet_archetype(str(archetype))
        min_a = max(0, int(min_active))
        max_a = max(min_a, int(max_active))
        now = time.time()
        with self._lock, self._connect(immediate=True) as conn:
            self.coord._require_team(conn, team_id)
            conn.execute(
                """
                INSERT INTO worker_pools (
                    team_id, pool_id, archetype, min_active, max_active, isolation, cooldown_seconds, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(team_id, pool_id) DO UPDATE SET
                    archetype = excluded.archetype,
                    min_active = excluded.min_active,
                    max_active = excluded.max_active,
                    isolation = excluded.isolation,
                    cooldown_seconds = excluded.cooldown_seconds,
                    updated_at = excluded.updated_at
                """,
                (team_id, pool_id, arch_val, min_a, max_a, isolation, float(cooldown_seconds), now, now),
            )
            row = conn.execute(
                "SELECT * FROM worker_pools WHERE team_id = ? AND pool_id = ?",
                (team_id, pool_id),
            ).fetchone()
            return WorkerPoolConfig(
                pool_id=str(row["pool_id"]),
                team_id=str(row["team_id"]),
                archetype=str(row["archetype"]),
                min_active=int(row["min_active"]),
                max_active=int(row["max_active"]),
                isolation=str(row["isolation"]),
                cooldown_seconds=float(row["cooldown_seconds"]),
                created_at=float(row["created_at"]),
                updated_at=float(row["updated_at"]),
            )

    def list_pools(self, team_id: str) -> list[WorkerPoolConfig]:
        if not self.db_path.exists():
            return []
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM worker_pools WHERE team_id = ? ORDER BY pool_id ASC",
                (team_id,),
            ).fetchall()
            return [
                WorkerPoolConfig(
                    pool_id=str(r["pool_id"]),
                    team_id=str(r["team_id"]),
                    archetype=str(r["archetype"]),
                    min_active=int(r["min_active"]),
                    max_active=int(r["max_active"]),
                    isolation=str(r["isolation"]),
                    cooldown_seconds=float(r["cooldown_seconds"]),
                    created_at=float(r["created_at"]),
                    updated_at=float(r["updated_at"]),
                )
                for r in rows
            ]

    def reconcile_pool(
        self,
        team_id: str,
        pool_id: str,
        *,
        current_active: int | None = None,
        pending_units: int | None = None,
    ) -> PoolScaleDecision:
        pools = {p.pool_id: p for p in self.list_pools(team_id)}
        pool = pools.get(pool_id)
        if pool is None:
            raise ValueError(f"WorkerPool {pool_id!r} not found for team {team_id!r}.")
        if current_active is None:
            with self._connect() as conn:
                row = conn.execute(
                    "SELECT COUNT(*) AS cnt FROM agent_leases WHERE team_id = ? AND status = 'active'",
                    (team_id,),
                ).fetchone()
                current_active = int(row["cnt"]) if row is not None else 0
        if pending_units is None:
            with self._connect() as conn:
                row = conn.execute(
                    "SELECT COUNT(*) AS cnt FROM control_units WHERE team_id = ? AND status = 'pending'",
                    (team_id,),
                ).fetchone()
                pending_units = int(row["cnt"]) if row is not None else 0
        return reconcile_worker_pool(pool, current_active=current_active, pending_units=pending_units)


__all__ = [
    "FLEET_LIFECYCLE_STATES",
    "FLEET_LIFECYCLE_TRANSITIONS",
    "ControlUnitKind",
    "ControlUnitRecord",
    "ConvoyRecord",
    "FleetOrchestrator",
    "FleetRoleArchetype",
    "HandoffCapsule",
    "IdempotencyCheckpoint",
    "LeaseSlot",
    "LedgerEvent",
    "MergeBatchResult",
    "MergeQueueRequest",
    "PatrolReport",
    "PoolScaleDecision",
    "RecoveryReport",
    "WorkUnitScope",
    "WorkerPoolConfig",
    "format_work_unit_id",
    "reconcile_worker_pool",
    "resolve_fleet_archetype",
    "verify_fleet_fsm_statefuzz",
]
