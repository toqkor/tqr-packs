"""MEOW (Molecular Expression of Work -- 4 States of Matter) SQLite WAL engine."""

from __future__ import annotations

import contextlib
import hashlib
import json
import logging
import os
import sqlite3
import time
import urllib.parse
import uuid
from collections.abc import Iterator
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)


def _default_meow_db_path() -> Path:
    xdg_state = os.environ.get("XDG_STATE_HOME", "").strip()
    base = Path(xdg_state).expanduser() if xdg_state else (Path.home() / ".local" / "state")
    return base / "tqr" / "meow_molecules.sqlite3"


DEFAULT_MEOW_DB_PATH: Path = _default_meow_db_path()

_ON_FAIL_TO_STATUS: dict[str, str] = {
    "quarantine": "quarantined",
    "quarantined": "quarantined",
    "halt_human_gate": "halted_human_gate",
    "halted_human_gate": "halted_human_gate",
    "fail_invariant": "failed_invariant",
    "failed_invariant": "failed_invariant",
}

_TELEMETRY_KEYS: frozenset[str] = frozenset({"bricks_executed", "completed_steps", "loop_actions"})

_SCHEMA_SQL: tuple[str, ...] = (
    """
    CREATE TABLE IF NOT EXISTS protomolecules (
        proto_id TEXT PRIMARY KEY,
        workflow_id TEXT NOT NULL,
        matter_state TEXT NOT NULL DEFAULT 'protomolecule',
        digest TEXT NOT NULL,
        bound_inputs_json TEXT NOT NULL,
        spec_json TEXT NOT NULL,
        created_at REAL NOT NULL
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS molecules (
        instance_id TEXT PRIMARY KEY,
        workflow_id TEXT NOT NULL,
        proto_id TEXT NOT NULL DEFAULT '',
        matter_state TEXT NOT NULL,
        current_state TEXT NOT NULL,
        status TEXT NOT NULL,
        rig_id TEXT NOT NULL DEFAULT 'default',
        convoy_id TEXT NOT NULL DEFAULT '',
        assigned_agent TEXT NOT NULL DEFAULT '',
        ephemeral INTEGER NOT NULL DEFAULT 0,
        ttl_seconds INTEGER NOT NULL DEFAULT 3600,
        created_at REAL NOT NULL,
        updated_at REAL NOT NULL,
        expires_at REAL,
        context_json TEXT NOT NULL,
        spec_json TEXT NOT NULL,
        receipt_sha256 TEXT NOT NULL DEFAULT '',
        error TEXT NOT NULL DEFAULT ''
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS molecule_checkpoints (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        instance_id TEXT NOT NULL,
        step_index INTEGER NOT NULL,
        state_id TEXT NOT NULL,
        idempotency_key TEXT NOT NULL,
        output_json TEXT NOT NULL,
        step_hash TEXT NOT NULL,
        created_at REAL NOT NULL,
        UNIQUE (instance_id, step_index),
        UNIQUE (instance_id, idempotency_key),
        FOREIGN KEY (instance_id) REFERENCES molecules (instance_id) ON DELETE CASCADE
    )
    """,
    """
    CREATE INDEX IF NOT EXISTS idx_molecules_matter_rig
    ON molecules (matter_state, rig_id, ephemeral)
    """,
)


class MatterState(StrEnum):
    """Four states of work matter in MEOW."""

    FORMULA = "formula"
    PROTOMOLECULE = "protomolecule"
    MOLECULE = "molecule"
    WISP = "wisp"


@dataclass(frozen=True)
class WorkflowBranchRule:
    """Conditional transition rule inside a branch stage."""

    condition: str
    target_stage: str
    label: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "condition": self.condition,
            "target_stage": self.target_stage,
            "label": self.label,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WorkflowBranchRule:
        return cls(
            condition=str(data.get("condition", "true")),
            target_stage=str(data.get("target_stage", "")),
            label=str(data.get("label", "")),
        )


@dataclass(frozen=True)
class WorkflowLoopSpec:
    """Bounded loop specification with circuit-breaker strikes."""

    exit_predicate: str
    step_action: str = ""
    max_iterations: int = 5
    circuit_breaker_strikes: int = 3

    def to_dict(self) -> dict[str, Any]:
        return {
            "exit_predicate": self.exit_predicate,
            "step_action": self.step_action,
            "max_iterations": self.max_iterations,
            "circuit_breaker_strikes": self.circuit_breaker_strikes,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WorkflowLoopSpec:
        return cls(
            exit_predicate=str(data.get("exit_predicate", "true")),
            step_action=str(data.get("step_action", "")),
            max_iterations=int(data.get("max_iterations", 5)),
            circuit_breaker_strikes=int(data.get("circuit_breaker_strikes", 3)),
        )


@dataclass(frozen=True)
class WorkflowInvariant:
    """Entry or exit invariant expression with fail-closed status."""

    expr: str
    on_fail: str = "fail_invariant"

    def to_dict(self) -> dict[str, Any]:
        return {"expr": self.expr, "on_fail": self.on_fail}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WorkflowInvariant:
        return cls(
            expr=str(data.get("expr", "true")),
            on_fail=str(data.get("on_fail", "fail_invariant")),
        )


@dataclass(frozen=True)
class WorkflowStageSpec:
    """Single FSM stage inside a WorkflowSpec."""

    id: str
    kind: str = "domain_step"
    next_stage: str = ""
    brick_id: str = ""
    exit_status: str = "completed"
    branches: tuple[WorkflowBranchRule, ...] = ()
    loop: WorkflowLoopSpec | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "kind": self.kind,
            "next_stage": self.next_stage,
            "brick_id": self.brick_id,
            "exit_status": self.exit_status,
            "branches": [b.to_dict() for b in self.branches],
            "loop": self.loop.to_dict() if self.loop is not None else None,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WorkflowStageSpec:
        raw_branches = data.get("branches") or []
        raw_loop = data.get("loop")
        return cls(
            id=str(data["id"]),
            kind=str(data.get("kind", "domain_step")),
            next_stage=str(data.get("next_stage", "")),
            brick_id=str(data.get("brick_id", "")),
            exit_status=str(data.get("exit_status", "completed")),
            branches=tuple(WorkflowBranchRule.from_dict(b) for b in raw_branches),
            loop=WorkflowLoopSpec.from_dict(raw_loop) if isinstance(raw_loop, dict) else None,
        )


@dataclass(frozen=True)
class WorkflowSpec:
    """Declarative workflow formula specification."""

    id: str
    entry_stage: str
    stages: dict[str, WorkflowStageSpec]
    entry_invariants: tuple[WorkflowInvariant, ...] = ()
    exit_invariants: tuple[WorkflowInvariant, ...] = ()
    description: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "entry_stage": self.entry_stage,
            "description": self.description,
            "stages": {k: v.to_dict() for k, v in self.stages.items()},
            "entry_invariants": [i.to_dict() for i in self.entry_invariants],
            "exit_invariants": [i.to_dict() for i in self.exit_invariants],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> WorkflowSpec:
        raw_stages = data.get("stages") or {}
        stages = {str(k): WorkflowStageSpec.from_dict(v) for k, v in raw_stages.items()}
        return cls(
            id=str(data["id"]),
            entry_stage=str(data["entry_stage"]),
            description=str(data.get("description", "")),
            stages=stages,
            entry_invariants=tuple(
                WorkflowInvariant.from_dict(i) for i in (data.get("entry_invariants") or [])
            ),
            exit_invariants=tuple(
                WorkflowInvariant.from_dict(i) for i in (data.get("exit_invariants") or [])
            ),
        )


def evaluate_condition(expr: str, ctx: dict[str, Any]) -> bool:
    """Evaluate a safe declarative predicate expression against a molecule context."""
    cleaned = expr.strip()
    if not cleaned or cleaned.lower() == "true":
        return True
    if cleaned.lower() == "false":
        return False
    if cleaned.startswith("!"):
        return not evaluate_condition(cleaned[1:], ctx)
    if "==" in cleaned:
        left, right = cleaned.split("==", 1)
        val = ctx.get(left.strip())
        rhs = right.strip().strip("'\"")
        return str(val).lower() == rhs.lower() if isinstance(val, bool) else str(val) == rhs
    if "!=" in cleaned:
        left, right = cleaned.split("!=", 1)
        val = ctx.get(left.strip())
        rhs = right.strip().strip("'\"")
        return str(val) != rhs
    return bool(ctx.get(cleaned, False))


def validate_workflow(spec: WorkflowSpec) -> list[str]:
    """Validate structural integrity of a WorkflowSpec."""
    errors: list[str] = []
    if not spec.id.strip():
        errors.append("Workflow id must not be empty.")
    if not spec.stages:
        errors.append("Workflow must declare at least one stage.")
    if spec.entry_stage not in spec.stages:
        errors.append(f"entry_stage {spec.entry_stage!r} is not defined in stages.")
    for stage_id, stage in spec.stages.items():
        if (
            stage.kind in {"domain_step", "brick", "loop"}
            and stage.next_stage
            and stage.next_stage not in spec.stages
        ):
            errors.append(
                f"Stage {stage_id!r} references unknown next_stage {stage.next_stage!r}."
            )
        if stage.kind == "branch":
            for br in stage.branches:
                if br.target_stage not in spec.stages:
                    errors.append(f"Branch in {stage_id!r} targets unknown stage {br.target_stage!r}.")
    return errors


_BUILTIN_WORKFLOWS: dict[str, WorkflowSpec] = {
    "core_harness_governance": WorkflowSpec(
        id="core_harness_governance",
        entry_stage="intake",
        description="Default governance verification molecule formula.",
        stages={
            "intake": WorkflowStageSpec(id="intake", kind="domain_step", next_stage="verify"),
            "verify": WorkflowStageSpec(id="verify", kind="domain_step", next_stage="done"),
            "done": WorkflowStageSpec(id="done", kind="exit", exit_status="completed"),
        },
    ),
    "battery_factory_conveyor": WorkflowSpec(
        id="battery_factory_conveyor",
        entry_stage="intake",
        description="7-stage Software Factory conveyor molecule formula.",
        stages={
            "intake": WorkflowStageSpec(id="intake", kind="domain_step", next_stage="spec"),
            "spec": WorkflowStageSpec(id="spec", kind="domain_step", next_stage="qloom-wave"),
            "qloom-wave": WorkflowStageSpec(id="qloom-wave", kind="domain_step", next_stage="implement"),
            "implement": WorkflowStageSpec(id="implement", kind="domain_step", next_stage="holdout-qa"),
            "holdout-qa": WorkflowStageSpec(id="holdout-qa", kind="domain_step", next_stage="doc-publish"),
            "doc-publish": WorkflowStageSpec(id="doc-publish", kind="domain_step", next_stage="release"),
            "release": WorkflowStageSpec(id="release", kind="exit", exit_status="completed"),
        },
    ),
}


def register_workflow(spec: WorkflowSpec) -> None:
    """Register a custom WorkflowSpec formula in the in-memory formula catalog."""
    errors = validate_workflow(spec)
    if errors:
        raise ValueError(f"Invalid workflow {spec.id!r}: {'; '.join(errors)}")
    _BUILTIN_WORKFLOWS[spec.id] = spec


def get_workflow(workflow_id: str) -> WorkflowSpec:
    """Retrieve a registered WorkflowSpec formula by ID."""
    spec = _BUILTIN_WORKFLOWS.get(workflow_id)
    if spec is None:
        raise KeyError(f"Unknown workflow formula: {workflow_id!r}")
    return spec


@dataclass(frozen=True)
class ProtomoleculeRecord:
    """Frozen, content-addressed workflow template with bound inputs."""

    proto_id: str
    workflow_id: str
    digest: str
    bound_inputs: dict[str, Any] = field(default_factory=dict)
    spec_json: str = ""
    matter_state: str = MatterState.PROTOMOLECULE
    created_at: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "proto_id": self.proto_id,
            "workflow_id": self.workflow_id,
            "matter_state": str(self.matter_state),
            "digest": self.digest,
            "bound_inputs": dict(self.bound_inputs),
            "spec_json": self.spec_json,
            "created_at": self.created_at,
        }


@dataclass(frozen=True)
class MoleculeStepCheckpoint:
    """Non-Destructive Idempotence (NDI) checkpoint recorded after a single FSM state."""

    instance_id: str
    step_index: int
    state_id: str
    idempotency_key: str
    output_json: str
    step_hash: str
    created_at: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "instance_id": self.instance_id,
            "step_index": self.step_index,
            "state_id": self.state_id,
            "idempotency_key": self.idempotency_key,
            "output_json": self.output_json,
            "step_hash": self.step_hash,
            "created_at": self.created_at,
        }


@dataclass
class MoleculeInstance:
    """Persisted runtime instance of a molecule or ephemeral wisp."""

    instance_id: str
    workflow_id: str
    proto_id: str = ""
    matter_state: str = MatterState.MOLECULE
    current_state: str = ""
    status: str = "running"
    rig_id: str = "default"
    convoy_id: str = ""
    assigned_agent: str = ""
    ephemeral: bool = False
    ttl_seconds: int = 3600
    created_at: float = 0.0
    updated_at: float = 0.0
    expires_at: float | None = None
    context: dict[str, Any] = field(default_factory=dict)
    checkpoints: list[MoleculeStepCheckpoint] = field(default_factory=list)
    receipt_sha256: str = ""
    error: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "instance_id": self.instance_id,
            "workflow_id": self.workflow_id,
            "proto_id": self.proto_id,
            "matter_state": str(self.matter_state),
            "current_state": self.current_state,
            "status": self.status,
            "rig_id": self.rig_id,
            "convoy_id": self.convoy_id,
            "assigned_agent": self.assigned_agent,
            "ephemeral": self.ephemeral,
            "ttl_seconds": self.ttl_seconds,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "expires_at": self.expires_at,
            "context": dict(self.context),
            "checkpoints": [cp.to_dict() for cp in self.checkpoints],
            "receipt_sha256": self.receipt_sha256,
            "error": self.error,
        }


def _normalize_failure_status(on_fail: str) -> str:
    return _ON_FAIL_TO_STATUS.get(on_fail, on_fail)


def _ctx_progress_snapshot(ctx: dict[str, Any]) -> str:
    filtered = {k: v for k, v in ctx.items() if k not in _TELEMETRY_KEYS}
    return json.dumps(filtered, sort_keys=True, separators=(",", ":"), default=str)


def _canonical_json(payload: Any) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)


def _compute_receipt_sha256(
    *,
    instance_id: str,
    workflow_id: str,
    proto_id: str,
    matter_state: str,
    status: str,
    checkpoints: list[MoleculeStepCheckpoint],
    context: dict[str, Any],
) -> str:
    payload = {
        "instance_id": instance_id,
        "workflow_id": workflow_id,
        "proto_id": proto_id,
        "matter_state": str(matter_state),
        "status": status,
        "step_hashes": [cp.step_hash for cp in checkpoints],
        "context": json.loads(json.dumps(context, sort_keys=True, default=str)),
    }
    return hashlib.sha256(_canonical_json(payload).encode("utf-8")).hexdigest()


def _row_to_protomolecule(row: sqlite3.Row) -> ProtomoleculeRecord:
    return ProtomoleculeRecord(
        proto_id=str(row["proto_id"]),
        workflow_id=str(row["workflow_id"]),
        matter_state=str(row["matter_state"]),
        digest=str(row["digest"]),
        bound_inputs=json.loads(str(row["bound_inputs_json"])),
        spec_json=str(row["spec_json"]),
        created_at=float(row["created_at"]),
    )


def _row_to_checkpoint(row: sqlite3.Row) -> MoleculeStepCheckpoint:
    return MoleculeStepCheckpoint(
        instance_id=str(row["instance_id"]),
        step_index=int(row["step_index"]),
        state_id=str(row["state_id"]),
        idempotency_key=str(row["idempotency_key"]),
        output_json=str(row["output_json"]),
        step_hash=str(row["step_hash"]),
        created_at=float(row["created_at"]),
    )


def _row_to_molecule(
    row: sqlite3.Row,
    checkpoints: list[MoleculeStepCheckpoint],
) -> MoleculeInstance:
    raw_expires = row["expires_at"]
    return MoleculeInstance(
        instance_id=str(row["instance_id"]),
        workflow_id=str(row["workflow_id"]),
        proto_id=str(row["proto_id"]),
        matter_state=str(row["matter_state"]),
        current_state=str(row["current_state"]),
        status=str(row["status"]),
        rig_id=str(row["rig_id"]),
        convoy_id=str(row["convoy_id"]),
        assigned_agent=str(row["assigned_agent"]),
        ephemeral=bool(row["ephemeral"]),
        ttl_seconds=int(row["ttl_seconds"]),
        created_at=float(row["created_at"]),
        updated_at=float(row["updated_at"]),
        expires_at=float(raw_expires) if raw_expires is not None else None,
        context=json.loads(str(row["context_json"])),
        checkpoints=checkpoints,
        receipt_sha256=str(row["receipt_sha256"]),
        error=str(row["error"]),
    )


class MEOWStore:
    """SQLite WAL persistence store for MEOW protomolecules, molecules, and wisps."""

    def __init__(self, db_path: Path | str | None = None, read_only: bool = False) -> None:
        self.db_path: Path = (
            Path(db_path).expanduser() if db_path is not None else DEFAULT_MEOW_DB_PATH
        )
        self.read_only: bool = bool(read_only)
        if self.read_only:
            return
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    @contextlib.contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        if self.read_only:
            resolved = self.db_path.resolve()
            has_wal = Path(f"{resolved}-wal").exists()
            ro_query = "mode=ro" if has_wal else "mode=ro&immutable=1"
            ro_uri = f"file:{urllib.parse.quote(str(resolved), safe='/')}?{ro_query}"
            raw_conn = sqlite3.connect(
                ro_uri,
                uri=True,
                timeout=30.0,
            )
        else:
            raw_conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        with contextlib.closing(raw_conn) as conn:
            conn.row_factory = sqlite3.Row
            if self.read_only:
                conn.execute("PRAGMA query_only=ON")
            else:
                conn.execute("PRAGMA journal_mode=WAL")
                conn.execute("PRAGMA foreign_keys=ON")
            with conn:
                yield conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            for ddl in _SCHEMA_SQL:
                conn.execute(ddl)

    def _require_writable(self) -> None:
        if self.read_only:
            raise RuntimeError("MEOWStore is open in read_only mode; write operation rejected.")

    def _load_checkpoints(
        self,
        conn: sqlite3.Connection,
        instance_id: str,
    ) -> list[MoleculeStepCheckpoint]:
        rows = conn.execute(
            """
            SELECT instance_id, step_index, state_id, idempotency_key,
                   output_json, step_hash, created_at
            FROM molecule_checkpoints
            WHERE instance_id = ?
            ORDER BY step_index ASC
            """,
            (instance_id,),
        ).fetchall()
        return [_row_to_checkpoint(r) for r in rows]

    def get_protomolecule(self, proto_id: str) -> ProtomoleculeRecord | None:
        """Fetch a frozen protomolecule record by ID."""
        if self.read_only and not self.db_path.exists():
            return None
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT proto_id, workflow_id, matter_state, digest,
                       bound_inputs_json, spec_json, created_at
                FROM protomolecules
                WHERE proto_id = ?
                """,
                (proto_id,),
            ).fetchone()
            if row is None:
                return None
            return _row_to_protomolecule(row)

    def list_protomolecules(self, workflow_id: str | None = None) -> list[ProtomoleculeRecord]:
        """List frozen protomolecules, optionally filtered by workflow_id."""
        if self.read_only and not self.db_path.exists():
            return []
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT proto_id, workflow_id, matter_state, digest,
                       bound_inputs_json, spec_json, created_at
                FROM protomolecules
                WHERE (? IS NULL OR workflow_id = ?)
                ORDER BY created_at DESC, proto_id ASC
                """,
                (workflow_id, workflow_id),
            ).fetchall()
            return [_row_to_protomolecule(r) for r in rows]

    def freeze_protomolecule(
        self,
        workflow_id: str,
        bound_inputs: dict[str, Any] | None = None,
    ) -> ProtomoleculeRecord:
        """Validate a workflow formula, hash spec + bound_inputs, and persist an immutable protomolecule."""
        self._require_writable()
        spec = get_workflow(workflow_id)
        errors = validate_workflow(spec)
        if errors:
            raise ValueError(f"Cannot freeze invalid workflow {workflow_id!r}: {'; '.join(errors)}")

        inputs = dict(bound_inputs) if bound_inputs else {}
        spec_dict = spec.to_dict()
        spec_json = _canonical_json(spec_dict)
        digest_payload = _canonical_json({"spec": spec_dict, "bound_inputs": inputs})
        digest = hashlib.sha256(digest_payload.encode("utf-8")).hexdigest()
        proto_id = f"proto_{spec.id}_{digest[:12]}"
        inputs_json = _canonical_json(inputs)
        now = time.time()

        with self._connect() as conn:
            existing = conn.execute(
                """
                SELECT proto_id, workflow_id, matter_state, digest,
                       bound_inputs_json, spec_json, created_at
                FROM protomolecules
                WHERE proto_id = ?
                """,
                (proto_id,),
            ).fetchone()
            if existing is not None:
                return _row_to_protomolecule(existing)

            conn.execute(
                """
                INSERT INTO protomolecules (
                    proto_id, workflow_id, matter_state, digest,
                    bound_inputs_json, spec_json, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    proto_id,
                    spec.id,
                    MatterState.PROTOMOLECULE.value,
                    digest,
                    inputs_json,
                    spec_json,
                    now,
                ),
            )

        return ProtomoleculeRecord(
            proto_id=proto_id,
            workflow_id=spec.id,
            matter_state=MatterState.PROTOMOLECULE.value,
            digest=digest,
            bound_inputs=inputs,
            spec_json=spec_json,
            created_at=now,
        )

    def pour_molecule(
        self,
        target_id: str,
        context: dict[str, Any] | None = None,
        rig_id: str = "default",
        convoy_id: str = "",
        assigned_agent: str = "",
        ephemeral: bool = False,
        ttl_seconds: int = 3600,
    ) -> MoleculeInstance:
        """Instantiate a protomolecule or workflow formula into a persistent molecule or ephemeral wisp."""
        self._require_writable()
        proto = self.get_protomolecule(target_id)
        if proto is not None:
            spec = WorkflowSpec.from_dict(json.loads(proto.spec_json))
            merged_ctx: dict[str, Any] = dict(proto.bound_inputs)
            if context:
                merged_ctx.update(context)
            proto_id = proto.proto_id
            spec_json = proto.spec_json
        else:
            spec = get_workflow(target_id)
            errors = validate_workflow(spec)
            if errors:
                raise ValueError(f"Cannot pour invalid workflow {target_id!r}: {'; '.join(errors)}")
            merged_ctx = dict(context) if context else {}
            proto_id = ""
            spec_json = _canonical_json(spec.to_dict())

        matter_state = MatterState.WISP.value if ephemeral else MatterState.MOLECULE.value
        prefix = "wisp" if ephemeral else "mol"
        instance_id = f"{prefix}_{spec.id}_{uuid.uuid4().hex[:12]}"
        now = time.time()
        expires_at: float | None = (now + float(ttl_seconds)) if ephemeral else None
        current_state = spec.entry_stage
        status = "running"

        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO molecules (
                    instance_id, workflow_id, proto_id, matter_state, current_state,
                    status, rig_id, convoy_id, assigned_agent, ephemeral, ttl_seconds,
                    created_at, updated_at, expires_at, context_json, spec_json,
                    receipt_sha256, error
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    instance_id,
                    spec.id,
                    proto_id,
                    matter_state,
                    current_state,
                    status,
                    rig_id,
                    convoy_id,
                    assigned_agent,
                    1 if ephemeral else 0,
                    int(ttl_seconds),
                    now,
                    now,
                    expires_at,
                    _canonical_json(merged_ctx),
                    spec_json,
                    "",
                    "",
                ),
            )

        return MoleculeInstance(
            instance_id=instance_id,
            workflow_id=spec.id,
            proto_id=proto_id,
            matter_state=matter_state,
            current_state=current_state,
            status=status,
            rig_id=rig_id,
            convoy_id=convoy_id,
            assigned_agent=assigned_agent,
            ephemeral=ephemeral,
            ttl_seconds=int(ttl_seconds),
            created_at=now,
            updated_at=now,
            expires_at=expires_at,
            context=merged_ctx,
            checkpoints=[],
            receipt_sha256="",
            error="",
        )

    def _execute_single_stage(
        self,
        spec: WorkflowSpec,
        state_id: str,
        ctx: dict[str, Any],
    ) -> tuple[str, dict[str, Any], str | None]:
        if state_id not in spec.stages:
            raise RuntimeError(f"Unknown stage {state_id!r} in workflow {spec.id!r}.")
        stage = spec.stages[state_id]

        if stage.kind in {"domain_step", "brick"}:
            steps = ctx.setdefault("completed_steps", [])
            if isinstance(steps, list):
                steps.append(stage.id)
            ctx[f"step_{stage.id}_done"] = True
            next_state = stage.next_stage
            output: dict[str, Any] = {
                "state_id": stage.id,
                "kind": stage.kind,
                "next_state": next_state,
                "context": json.loads(json.dumps(ctx, sort_keys=True, default=str)),
            }
            return next_state, output, None

        if stage.kind == "branch":
            next_target = ""
            matched_rule: dict[str, str] | None = None
            for rule in stage.branches:
                if evaluate_condition(rule.condition, ctx):
                    matched_rule = {
                        "stage": stage.id,
                        "condition": rule.condition,
                        "target": rule.target_stage,
                        "label": rule.label,
                    }
                    next_target = rule.target_stage
                    break
            output = {
                "state_id": stage.id,
                "kind": stage.kind,
                "branch_taken": matched_rule,
                "next_state": next_target,
                "context": json.loads(json.dumps(ctx, sort_keys=True, default=str)),
            }
            return next_target, output, None

        if stage.kind == "loop":
            loop = stage.loop
            if loop is None:
                raise RuntimeError(f"Loop stage {stage.id!r} has no loop specification.")
            iterations = 0
            strikes = 0
            while iterations < loop.max_iterations:
                if evaluate_condition(loop.exit_predicate, ctx):
                    break
                iterations += 1
                prev_snapshot = _ctx_progress_snapshot(ctx)
                if loop.step_action:
                    actions = ctx.setdefault("loop_actions", [])
                    if isinstance(actions, list):
                        actions.append(loop.step_action)
                if evaluate_condition(loop.exit_predicate, ctx):
                    break
                new_snapshot = _ctx_progress_snapshot(ctx)
                if new_snapshot == prev_snapshot or bool(ctx.pop("strike", False)):
                    strikes += 1
                else:
                    strikes = 0
                if strikes >= loop.circuit_breaker_strikes:
                    ctx[f"{stage.id}_circuit_breaker_tripped"] = True
                    ctx["circuit_breaker_tripped"] = True
                    break
            next_state = stage.next_stage
            output = {
                "state_id": stage.id,
                "kind": stage.kind,
                "iterations": iterations,
                "next_state": next_state,
                "context": json.loads(json.dumps(ctx, sort_keys=True, default=str)),
            }
            return next_state, output, None

        if stage.kind == "exit":
            terminal_status = stage.exit_status or "completed"
            for inv in spec.exit_invariants:
                if not evaluate_condition(inv.expr, ctx):
                    terminal_status = _normalize_failure_status(inv.on_fail)
                    break
            output = {
                "state_id": stage.id,
                "kind": stage.kind,
                "exit_status": terminal_status,
                "next_state": "",
                "context": json.loads(json.dumps(ctx, sort_keys=True, default=str)),
            }
            return "", output, terminal_status

        raise RuntimeError(f"Unsupported stage kind {stage.kind!r} on stage {stage.id!r}.")

    def _load_molecule_for_advance(self, instance_id: str) -> tuple[MoleculeInstance, WorkflowSpec]:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT instance_id, workflow_id, proto_id, matter_state, current_state,
                       status, rig_id, convoy_id, assigned_agent, ephemeral, ttl_seconds,
                       created_at, updated_at, expires_at, context_json, spec_json,
                       receipt_sha256, error
                FROM molecules
                WHERE instance_id = ?
                """,
                (instance_id,),
            ).fetchone()
            if row is None:
                raise KeyError(f"Unknown molecule instance: {instance_id!r}")
            existing_checkpoints = self._load_checkpoints(conn, instance_id)
            spec = WorkflowSpec.from_dict(json.loads(str(row["spec_json"])))
        return _row_to_molecule(row, existing_checkpoints), spec

    def _finalize_molecule_terminal(
        self,
        mol: MoleculeInstance,
        *,
        current_state: str | None,
        status: str,
        ctx: dict[str, Any],
        checkpoints: list[MoleculeStepCheckpoint],
    ) -> MoleculeInstance:
        receipt = _compute_receipt_sha256(
            instance_id=mol.instance_id,
            workflow_id=mol.workflow_id,
            proto_id=mol.proto_id,
            matter_state=mol.matter_state,
            status=status,
            checkpoints=checkpoints,
            context=ctx,
        )
        now = time.time()
        target_state = current_state if current_state is not None else mol.current_state
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE molecules
                SET current_state = ?, status = ?, updated_at = ?,
                    context_json = ?, receipt_sha256 = ?
                WHERE instance_id = ?
                """,
                (target_state, status, now, _canonical_json(ctx), receipt, mol.instance_id),
            )
        mol.current_state = target_state
        mol.status = status
        mol.updated_at = now
        mol.context = ctx
        mol.checkpoints = checkpoints
        mol.receipt_sha256 = receipt
        return mol

    def _check_entry_invariants(
        self,
        mol: MoleculeInstance,
        spec: WorkflowSpec,
        ctx: dict[str, Any],
        checkpoints: list[MoleculeStepCheckpoint],
    ) -> MoleculeInstance | None:
        if checkpoints:
            return None
        for inv in spec.entry_invariants:
            if not evaluate_condition(inv.expr, ctx):
                fail_status = _normalize_failure_status(inv.on_fail)
                return self._finalize_molecule_terminal(
                    mol,
                    current_state=None,
                    status=fail_status,
                    ctx=ctx,
                    checkpoints=checkpoints,
                )
        return None

    def _replay_existing_checkpoint(
        self,
        mol: MoleculeInstance,
        existing_cp: MoleculeStepCheckpoint,
        step_index: int,
        ctx: dict[str, Any],
        checkpoints: list[MoleculeStepCheckpoint],
    ) -> tuple[str | None, MoleculeInstance | None]:
        try:
            parsed_out = json.loads(existing_cp.output_json)
        except json.JSONDecodeError as exc:
            raise RuntimeError(
                f"Corrupt checkpoint output_json for {mol.instance_id!r} at step {step_index}"
            ) from exc
        next_state = str(parsed_out.get("next_state", ""))
        if parsed_out.get("kind") == "exit" or not next_state:
            terminal_status = str(parsed_out.get("exit_status", "completed"))
            finished = self._finalize_molecule_terminal(
                mol,
                current_state=existing_cp.state_id,
                status=terminal_status,
                ctx=ctx,
                checkpoints=checkpoints,
            )
            return None, finished
        return next_state, None

    def _execute_and_persist_step(
        self,
        mol: MoleculeInstance,
        spec: WorkflowSpec,
        current_state: str,
        step_index: int,
        idempotency_key: str,
        ctx: dict[str, Any],
        checkpoints: list[MoleculeStepCheckpoint],
    ) -> tuple[str | None, bool, MoleculeStepCheckpoint]:
        stage_next_state, step_output, stage_terminal_status = self._execute_single_stage(
            spec, current_state, ctx
        )
        output_json = _canonical_json(step_output)
        step_hash_material = (
            f"{mol.instance_id}|{step_index}|{current_state}|{idempotency_key}|{output_json}"
        )
        step_hash = hashlib.sha256(step_hash_material.encode("utf-8")).hexdigest()
        now = time.time()

        cp = MoleculeStepCheckpoint(
            instance_id=mol.instance_id,
            step_index=step_index,
            state_id=current_state,
            idempotency_key=idempotency_key,
            output_json=output_json,
            step_hash=step_hash,
            created_at=now,
        )
        checkpoints.append(cp)

        if stage_terminal_status is not None:
            persisted_state = current_state
            persisted_status = stage_terminal_status
            receipt = _compute_receipt_sha256(
                instance_id=mol.instance_id,
                workflow_id=mol.workflow_id,
                proto_id=mol.proto_id,
                matter_state=mol.matter_state,
                status=persisted_status,
                checkpoints=checkpoints,
                context=ctx,
            )
        else:
            persisted_state = stage_next_state
            persisted_status = "running"
            receipt = ""

        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO molecule_checkpoints (
                    instance_id, step_index, state_id, idempotency_key,
                    output_json, step_hash, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    cp.instance_id,
                    cp.step_index,
                    cp.state_id,
                    cp.idempotency_key,
                    cp.output_json,
                    cp.step_hash,
                    cp.created_at,
                ),
            )
            conn.execute(
                """
                UPDATE molecules
                SET current_state = ?, status = ?, updated_at = ?,
                    context_json = ?, receipt_sha256 = ?
                WHERE instance_id = ?
                """,
                (
                    persisted_state,
                    persisted_status,
                    now,
                    _canonical_json(ctx),
                    receipt,
                    mol.instance_id,
                ),
            )

        mol.current_state = persisted_state
        mol.status = persisted_status
        mol.updated_at = now
        mol.context = ctx
        mol.checkpoints = checkpoints
        mol.receipt_sha256 = receipt
        return stage_next_state, stage_terminal_status is not None, cp

    def advance_molecule(
        self,
        instance_id: str,
        max_steps: int = 50,
        stop_after_steps: int | None = None,
        fail_at_step: int | None = None,
    ) -> MoleculeInstance:
        """Advance a molecule deterministically with per-state NDI checkpoints and resume support."""
        self._require_writable()
        if max_steps <= 0:
            raise ValueError("max_steps must be > 0")
        if stop_after_steps is not None and stop_after_steps < 0:
            raise ValueError("stop_after_steps must be >= 0")

        mol, spec = self._load_molecule_for_advance(instance_id)
        if mol.status != "running":
            return mol

        ctx: dict[str, Any] = dict(mol.context)
        checkpoints = list(mol.checkpoints)
        checkpoints_by_idx: dict[int, MoleculeStepCheckpoint] = {
            cp.step_index: cp for cp in checkpoints
        }
        checkpoints_by_key: dict[str, MoleculeStepCheckpoint] = {
            cp.idempotency_key: cp for cp in checkpoints
        }

        failed_mol = self._check_entry_invariants(mol, spec, ctx, checkpoints)
        if failed_mol is not None:
            return failed_mol

        step_index = 0
        current_state = spec.entry_stage
        steps_executed = 0

        while current_state:
            idempotency_key = f"{mol.instance_id}:{step_index}:{current_state}"
            existing_cp = checkpoints_by_idx.get(step_index) or checkpoints_by_key.get(idempotency_key)
            if existing_cp is not None:
                replayed_next, finished = self._replay_existing_checkpoint(
                    mol, existing_cp, step_index, ctx, checkpoints
                )
                if finished is not None:
                    return finished
                if replayed_next is None:
                    break
                current_state = replayed_next
                step_index += 1
                continue

            if stop_after_steps is not None and steps_executed >= stop_after_steps:
                break
            if steps_executed >= max_steps:
                raise RuntimeError(f"Molecule {mol.instance_id!r} exceeded max_steps={max_steps}.")
            if fail_at_step is not None and step_index == fail_at_step:
                raise RuntimeError(f"Simulated crash at step {step_index} (state={current_state!r})")

            next_state, is_terminal, cp = self._execute_and_persist_step(
                mol, spec, current_state, step_index, idempotency_key, ctx, checkpoints
            )
            checkpoints_by_idx[step_index] = cp
            checkpoints_by_key[idempotency_key] = cp
            steps_executed += 1
            step_index += 1
            if is_terminal or next_state is None:
                break
            current_state = next_state

        return mol

    def burn_wisp(
        self,
        workflow_id: str = "core_harness_governance",
        context: dict[str, Any] | None = None,
        rig_id: str = "default",
        ttl_seconds: int = 900,
    ) -> MoleculeInstance:
        """Pour an ephemeral wisp and advance it to completion in one call."""
        wisp = self.pour_molecule(
            workflow_id,
            context=context,
            rig_id=rig_id,
            ephemeral=True,
            ttl_seconds=ttl_seconds,
        )
        return self.advance_molecule(wisp.instance_id)

    def gc_wisps(
        self,
        now_ts: float | None = None,
        purge_completed: bool = True,
    ) -> dict[str, int]:
        """Purge expired or completed ephemeral wisps and their checkpoints."""
        self._require_writable()
        effective_now = float(now_ts) if now_ts is not None else time.time()
        purge_flag = 1 if purge_completed else 0

        with self._connect() as conn:
            conn.execute(
                """
                DELETE FROM molecule_checkpoints
                WHERE instance_id IN (
                    SELECT instance_id FROM molecules
                    WHERE ephemeral = 1
                      AND (
                          (expires_at IS NOT NULL AND expires_at <= ?)
                          OR (? = 1 AND status != 'running')
                      )
                )
                """,
                (effective_now, purge_flag),
            )
            cur = conn.execute(
                """
                DELETE FROM molecules
                WHERE ephemeral = 1
                  AND (
                      (expires_at IS NOT NULL AND expires_at <= ?)
                      OR (? = 1 AND status != 'running')
                  )
                """,
                (effective_now, purge_flag),
            )
            purged = int(cur.rowcount)
            remaining_row = conn.execute("SELECT COUNT(*) AS cnt FROM molecules").fetchone()
            remaining = int(remaining_row["cnt"]) if remaining_row is not None else 0

        return {
            "purged_wisps": purged,
            "remaining_molecules": remaining,
        }

    def get_molecule(self, instance_id: str) -> MoleculeInstance | None:
        """Fetch a single molecule or wisp instance along with its NDI checkpoints."""
        if self.read_only and not self.db_path.exists():
            return None
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT instance_id, workflow_id, proto_id, matter_state, current_state,
                       status, rig_id, convoy_id, assigned_agent, ephemeral, ttl_seconds,
                       created_at, updated_at, expires_at, context_json, receipt_sha256, error
                FROM molecules
                WHERE instance_id = ?
                """,
                (instance_id,),
            ).fetchone()
            if row is None:
                return None
            checkpoints = self._load_checkpoints(conn, instance_id)
            return _row_to_molecule(row, checkpoints)

    def list_molecules(
        self,
        matter_state: str | None = None,
        rig_id: str | None = None,
        include_wisps: bool = True,
    ) -> list[MoleculeInstance]:
        """List persisted molecules and optionally wisps filtered by matter_state and rig_id."""
        if self.read_only and not self.db_path.exists():
            return []
        include_flag = 1 if include_wisps else 0
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT instance_id, workflow_id, proto_id, matter_state, current_state,
                       status, rig_id, convoy_id, assigned_agent, ephemeral, ttl_seconds,
                       created_at, updated_at, expires_at, context_json, receipt_sha256, error
                FROM molecules
                WHERE (? IS NULL OR matter_state = ?)
                  AND (? IS NULL OR rig_id = ?)
                  AND (? = 1 OR ephemeral = 0)
                ORDER BY created_at DESC, instance_id ASC
                """,
                (matter_state, matter_state, rig_id, rig_id, include_flag),
            ).fetchall()
            result: list[MoleculeInstance] = []
            for row in rows:
                checkpoints = self._load_checkpoints(conn, str(row["instance_id"]))
                result.append(_row_to_molecule(row, checkpoints))
            return result


def freeze_protomolecule(
    workflow_id: str,
    bound_inputs: dict[str, Any] | None = None,
    db_path: Path | str | None = None,
) -> ProtomoleculeRecord:
    """Freeze a workflow formula into an immutable protomolecule record."""
    return MEOWStore(db_path=db_path).freeze_protomolecule(workflow_id, bound_inputs=bound_inputs)


def pour_molecule(
    target_id: str,
    context: dict[str, Any] | None = None,
    rig_id: str = "default",
    convoy_id: str = "",
    assigned_agent: str = "",
    ephemeral: bool = False,
    ttl_seconds: int = 3600,
    db_path: Path | str | None = None,
) -> MoleculeInstance:
    """Instantiate a protomolecule or workflow formula into a molecule or ephemeral wisp."""
    return MEOWStore(db_path=db_path).pour_molecule(
        target_id,
        context=context,
        rig_id=rig_id,
        convoy_id=convoy_id,
        assigned_agent=assigned_agent,
        ephemeral=ephemeral,
        ttl_seconds=ttl_seconds,
    )


def advance_molecule(
    instance_id: str,
    max_steps: int = 50,
    stop_after_steps: int | None = None,
    fail_at_step: int | None = None,
    db_path: Path | str | None = None,
) -> MoleculeInstance:
    """Advance a persisted molecule or wisp with per-state NDI checkpoints."""
    return MEOWStore(db_path=db_path).advance_molecule(
        instance_id,
        max_steps=max_steps,
        stop_after_steps=stop_after_steps,
        fail_at_step=fail_at_step,
    )


def burn_wisp(
    workflow_id: str = "core_harness_governance",
    context: dict[str, Any] | None = None,
    rig_id: str = "default",
    ttl_seconds: int = 900,
    db_path: Path | str | None = None,
) -> MoleculeInstance:
    """Pour an ephemeral wisp and execute it to completion in one call."""
    return MEOWStore(db_path=db_path).burn_wisp(
        workflow_id=workflow_id,
        context=context,
        rig_id=rig_id,
        ttl_seconds=ttl_seconds,
    )


def gc_wisps(
    now_ts: float | None = None,
    purge_completed: bool = True,
    db_path: Path | str | None = None,
) -> dict[str, int]:
    """Garbage-collect expired or completed ephemeral wisps."""
    return MEOWStore(db_path=db_path).gc_wisps(
        now_ts=now_ts,
        purge_completed=purge_completed,
    )


def list_molecules(
    matter_state: str | None = None,
    rig_id: str | None = None,
    include_wisps: bool = True,
    db_path: Path | str | None = None,
) -> list[MoleculeInstance]:
    """List persisted molecules and wisps without creating a missing database."""
    return MEOWStore(db_path=db_path, read_only=True).list_molecules(
        matter_state=matter_state,
        rig_id=rig_id,
        include_wisps=include_wisps,
    )


def get_molecule(
    instance_id: str,
    db_path: Path | str | None = None,
) -> MoleculeInstance | None:
    """Get a single molecule or wisp instance without creating a missing database."""
    return MEOWStore(db_path=db_path, read_only=True).get_molecule(instance_id)


__all__ = [
    "DEFAULT_MEOW_DB_PATH",
    "MEOWStore",
    "MatterState",
    "MoleculeInstance",
    "MoleculeStepCheckpoint",
    "ProtomoleculeRecord",
    "WorkflowBranchRule",
    "WorkflowInvariant",
    "WorkflowLoopSpec",
    "WorkflowSpec",
    "WorkflowStageSpec",
    "advance_molecule",
    "burn_wisp",
    "evaluate_condition",
    "freeze_protomolecule",
    "gc_wisps",
    "get_molecule",
    "get_workflow",
    "list_molecules",
    "pour_molecule",
    "register_workflow",
    "validate_workflow",
]
