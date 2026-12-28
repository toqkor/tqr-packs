"""SQLite WAL Agent Team Coordinator with atomic Bernstein DAG claiming, mailbox, and agent audit."""

from __future__ import annotations

import ast
import contextlib
import json
import os
import re
import sqlite3
import threading
import time
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

MAX_SOURCE_FILE_BYTES = 512 * 1024
AGENT_FILE_MAX_BYTES = 24_000
AGGREGATE_DESCRIPTION_TOKEN_LIMIT = 15_000
_INT_LITERAL_RE = re.compile(r"-?\d+")

VALID_AGY_TOOLS: frozenset[str] = frozenset(
    {
        "read_file",
        "edit_file",
        "write_file",
        "run_command",
        "send_message",
        "invoke_subagent",
        "manage_subagents",
        "call_mcp_tool",
        "ask_question",
        "search_web",
        "update_steps",
    }
)


def _to_str_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        item = value.strip()
        return [item] if item else []
    return [str(item).strip() for item in value if str(item).strip()]


def _default_db_path() -> Path:
    env_db = os.environ.get("TQR_TEAMS_DB", "").strip()
    if env_db:
        return Path(env_db).expanduser().resolve()
    xdg_state = os.environ.get("XDG_STATE_HOME", "").strip()
    base = Path(xdg_state).expanduser() if xdg_state else (Path.home() / ".local" / "state")
    return (base / "tqr" / "teams" / "coord.db").resolve()


def _normalize_path(raw: str) -> str:
    cleaned = raw.strip().replace("\\", "/")
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    return cleaned.rstrip("/") if cleaned != "/" else "/"


def _normalize_str_seq(items: Sequence[str] | None, *, normalize_paths: bool = False) -> list[str]:
    if not items:
        return []
    seen: set[str] = set()
    out: list[str] = []
    for raw in items:
        val = _normalize_path(str(raw)) if normalize_paths else str(raw).strip()
        if val and val not in seen:
            seen.add(val)
            out.append(val)
    return out


@dataclass
class CustomAgentSpec:
    """Normalized specification parsed from a custom agent markdown file."""

    name: str
    description: str = ""
    model: str = "sonnet"
    tools: list[str] = field(default_factory=list)
    disallowed_tools: list[str] = field(default_factory=list)
    write_access: bool = False
    risk_door: str = "TWO_WAY_DOOR"
    echelon: str = ""
    cognitive_phase: str = ""
    domain: str = ""
    domains: list[str] = field(default_factory=list)
    skills: list[str] = field(default_factory=list)
    rules: list[str] = field(default_factory=list)
    memory: str = ""
    isolation: str = ""
    max_turns: int = 20
    permission_mode: str = "default"
    subagent: bool = True
    hidden: bool = False
    host: str = "tqr"
    body: str = ""
    source_path: str = ""
    frontmatter: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description,
            "model": self.model,
            "tools": list(self.tools),
            "disallowed_tools": list(self.disallowed_tools),
            "write_access": self.write_access,
            "risk_door": self.risk_door,
            "echelon": self.echelon,
            "cognitive_phase": self.cognitive_phase,
            "domain": self.domain,
            "domains": list(self.domains),
            "skills": list(self.skills),
            "rules": list(self.rules),
            "memory": self.memory,
            "isolation": self.isolation,
            "max_turns": self.max_turns,
            "permission_mode": self.permission_mode,
            "subagent": self.subagent,
            "hidden": self.hidden,
            "host": self.host,
            "body": self.body,
            "source_path": self.source_path,
            "frontmatter": dict(self.frontmatter),
        }


@dataclass
class TeamRecord:
    """Persistent agent team header record."""

    team_id: str
    title: str
    lead_role: str = "corp-ceo"
    operating_model: str = "open_core_oss"
    risk_regime: str = "standard_two_way"
    status: str = "active"
    created_at: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "team_id": self.team_id,
            "title": self.title,
            "lead_role": self.lead_role,
            "operating_model": self.operating_model,
            "risk_regime": self.risk_regime,
            "status": self.status,
            "created_at": self.created_at,
            "metadata": dict(self.metadata),
        }


@dataclass
class TeammateRecord:
    """Persistent teammate state inside an agent team."""

    team_id: str
    member_name: str
    role_id: str = ""
    agent_name: str = ""
    model: str = "sonnet"
    workspace: str = "inherit"
    status: str = "idle"
    turns_used: int = 0
    max_turns: int = 20
    current_task_id: str = ""
    updated_at: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "team_id": self.team_id,
            "member_name": self.member_name,
            "role_id": self.role_id,
            "agent_name": self.agent_name,
            "model": self.model,
            "workspace": self.workspace,
            "status": self.status,
            "turns_used": self.turns_used,
            "max_turns": self.max_turns,
            "current_task_id": self.current_task_id,
            "updated_at": self.updated_at,
            "metadata": dict(self.metadata),
        }


@dataclass
class TeamTaskRecord:
    """DAG-scheduled task record with disjoint Bernstein owned_paths."""

    team_id: str
    task_id: str
    title: str
    description: str = ""
    status: str = "pending"
    priority: int = 1
    depends_on: list[str] = field(default_factory=list)
    owned_paths: list[str] = field(default_factory=list)
    verification_cmd: str = ""
    claimed_by: str = ""
    witness: str = ""
    created_at: float = 0.0
    updated_at: float = 0.0
    completed_at: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "team_id": self.team_id,
            "task_id": self.task_id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "depends_on": list(self.depends_on),
            "owned_paths": list(self.owned_paths),
            "verification_cmd": self.verification_cmd,
            "claimed_by": self.claimed_by,
            "witness": self.witness,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "completed_at": self.completed_at,
        }


@dataclass
class TeamMessageRecord:
    """Inter-agent mailbox message supporting direct, broadcast, channel, and lead routing."""

    message_id: int | None = None
    team_id: str = ""
    sender: str = ""
    recipient: str = ""
    channel: str = "main"
    kind: str = "peer"
    subject: str = ""
    body: str = ""
    is_read: bool = False
    created_at: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {
            "message_id": self.message_id,
            "team_id": self.team_id,
            "sender": self.sender,
            "recipient": self.recipient,
            "channel": self.channel,
            "kind": self.kind,
            "subject": self.subject,
            "body": self.body,
            "is_read": self.is_read,
            "created_at": self.created_at,
        }


class AgentTeamCoordinator:
    """SQLite WAL coordination hub for agent teams, DAG tasks, and peer mailbox."""

    def __init__(self, db_path: Path | str | None = None, read_only: bool = False) -> None:
        self.db_path = Path(db_path).expanduser().resolve() if db_path else _default_db_path()
        self.read_only = bool(read_only)
        self._lock = threading.RLock()
        if not self.read_only:
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            self._init_schema()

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
                CREATE TABLE IF NOT EXISTS teams (
                    team_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    lead_role TEXT NOT NULL,
                    operating_model TEXT NOT NULL,
                    risk_regime TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'active',
                    created_at REAL NOT NULL,
                    metadata_json TEXT NOT NULL DEFAULT '{}'
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS teammates (
                    team_id TEXT NOT NULL,
                    member_name TEXT NOT NULL,
                    role_id TEXT NOT NULL DEFAULT '',
                    agent_name TEXT NOT NULL DEFAULT '',
                    model TEXT NOT NULL DEFAULT 'sonnet',
                    workspace TEXT NOT NULL DEFAULT 'inherit',
                    status TEXT NOT NULL DEFAULT 'idle',
                    turns_used INTEGER NOT NULL DEFAULT 0,
                    max_turns INTEGER NOT NULL DEFAULT 20,
                    current_task_id TEXT NOT NULL DEFAULT '',
                    updated_at REAL NOT NULL,
                    metadata_json TEXT NOT NULL DEFAULT '{}',
                    PRIMARY KEY (team_id, member_name),
                    FOREIGN KEY (team_id) REFERENCES teams(team_id) ON DELETE CASCADE
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS team_tasks (
                    team_id TEXT NOT NULL,
                    task_id TEXT NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL DEFAULT '',
                    status TEXT NOT NULL DEFAULT 'pending',
                    priority INTEGER NOT NULL DEFAULT 1,
                    depends_on_json TEXT NOT NULL DEFAULT '[]',
                    owned_paths_json TEXT NOT NULL DEFAULT '[]',
                    verification_cmd TEXT NOT NULL DEFAULT '',
                    claimed_by TEXT NOT NULL DEFAULT '',
                    witness TEXT NOT NULL DEFAULT '',
                    created_at REAL NOT NULL,
                    updated_at REAL NOT NULL,
                    completed_at REAL,
                    PRIMARY KEY (team_id, task_id),
                    FOREIGN KEY (team_id) REFERENCES teams(team_id) ON DELETE CASCADE
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS team_mailbox (
                    message_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    team_id TEXT NOT NULL,
                    sender TEXT NOT NULL,
                    recipient TEXT NOT NULL,
                    channel TEXT NOT NULL DEFAULT 'main',
                    kind TEXT NOT NULL DEFAULT 'peer',
                    subject TEXT NOT NULL DEFAULT '',
                    body TEXT NOT NULL,
                    is_read INTEGER NOT NULL DEFAULT 0,
                    created_at REAL NOT NULL,
                    FOREIGN KEY (team_id) REFERENCES teams(team_id) ON DELETE CASCADE
                )
                """
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_team_tasks_status ON team_tasks (team_id, status, priority, created_at)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_team_mailbox_inbox ON team_mailbox (team_id, channel, is_read, created_at)")

    @staticmethod
    def _row_to_team(row: sqlite3.Row) -> TeamRecord:
        return TeamRecord(
            team_id=str(row["team_id"]),
            title=str(row["title"]),
            lead_role=str(row["lead_role"]),
            operating_model=str(row["operating_model"]),
            risk_regime=str(row["risk_regime"]),
            status=str(row["status"]),
            created_at=float(row["created_at"]),
            metadata=json.loads(row["metadata_json"] or "{}"),
        )

    @staticmethod
    def _row_to_teammate(row: sqlite3.Row) -> TeammateRecord:
        return TeammateRecord(
            team_id=str(row["team_id"]),
            member_name=str(row["member_name"]),
            role_id=str(row["role_id"]),
            agent_name=str(row["agent_name"]),
            model=str(row["model"]),
            workspace=str(row["workspace"]),
            status=str(row["status"]),
            turns_used=int(row["turns_used"]),
            max_turns=int(row["max_turns"]),
            current_task_id=str(row["current_task_id"]),
            updated_at=float(row["updated_at"]),
            metadata=json.loads(row["metadata_json"] or "{}"),
        )

    @staticmethod
    def _row_to_task(row: sqlite3.Row) -> TeamTaskRecord:
        return TeamTaskRecord(
            team_id=str(row["team_id"]),
            task_id=str(row["task_id"]),
            title=str(row["title"]),
            description=str(row["description"]),
            status=str(row["status"]),
            priority=int(row["priority"]),
            depends_on=list(json.loads(row["depends_on_json"] or "[]")),
            owned_paths=list(json.loads(row["owned_paths_json"] or "[]")),
            verification_cmd=str(row["verification_cmd"]),
            claimed_by=str(row["claimed_by"]),
            witness=str(row["witness"]),
            created_at=float(row["created_at"]),
            updated_at=float(row["updated_at"]),
            completed_at=float(row["completed_at"]) if row["completed_at"] is not None else None,
        )

    @staticmethod
    def _row_to_message(row: sqlite3.Row) -> TeamMessageRecord:
        return TeamMessageRecord(
            message_id=int(row["message_id"]),
            team_id=str(row["team_id"]),
            sender=str(row["sender"]),
            recipient=str(row["recipient"]),
            channel=str(row["channel"]),
            kind=str(row["kind"]),
            subject=str(row["subject"]),
            body=str(row["body"]),
            is_read=bool(row["is_read"]),
            created_at=float(row["created_at"]),
        )

    def _require_team(self, conn: sqlite3.Connection, team_id: str) -> TeamRecord:
        row = conn.execute("SELECT * FROM teams WHERE team_id = ?", (team_id,)).fetchone()
        if row is None:
            raise ValueError(f"Unknown team_id: {team_id!r}")
        return self._row_to_team(row)

    def create_team(
        self,
        team_id: str,
        title: str,
        lead_role: str = "corp-ceo",
        operating_model: str = "open_core_oss",
        risk_regime: str = "standard_two_way",
        *,
        metadata: dict[str, Any] | None = None,
        exist_ok: bool = False,
    ) -> TeamRecord:
        now = time.time()
        meta_json = json.dumps(metadata or {}, ensure_ascii=False, sort_keys=True)
        with self._lock, self._connect(immediate=True) as conn:
            existing = conn.execute("SELECT * FROM teams WHERE team_id = ?", (team_id,)).fetchone()
            if existing is not None:
                if exist_ok:
                    return self._row_to_team(existing)
                raise ValueError(f"Team {team_id!r} already exists.")
            conn.execute(
                """
                INSERT INTO teams (team_id, title, lead_role, operating_model, risk_regime, status, created_at, metadata_json)
                VALUES (?, ?, ?, ?, ?, 'active', ?, ?)
                """,
                (team_id, title, lead_role, operating_model, risk_regime, now, meta_json),
            )
            row = conn.execute("SELECT * FROM teams WHERE team_id = ?", (team_id,)).fetchone()
            return self._row_to_team(row)

    def register_teammate(
        self,
        team_id: str,
        member_name: str,
        role_id: str = "",
        agent_name: str = "",
        model: str = "sonnet",
        workspace: str = "inherit",
        *,
        max_turns: int = 20,
        status: str = "idle",
        metadata: dict[str, Any] | None = None,
    ) -> TeammateRecord:
        now = time.time()
        eff_agent = agent_name or role_id or member_name
        meta_json = json.dumps(metadata or {}, ensure_ascii=False, sort_keys=True)
        with self._lock, self._connect(immediate=True) as conn:
            self._require_team(conn, team_id)
            conn.execute(
                """
                INSERT INTO teammates (
                    team_id, member_name, role_id, agent_name, model, workspace,
                    status, turns_used, max_turns, current_task_id, updated_at, metadata_json
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?, '', ?, ?)
                ON CONFLICT(team_id, member_name) DO UPDATE SET
                    role_id = excluded.role_id,
                    agent_name = excluded.agent_name,
                    model = excluded.model,
                    workspace = excluded.workspace,
                    max_turns = excluded.max_turns,
                    status = excluded.status,
                    updated_at = excluded.updated_at,
                    metadata_json = excluded.metadata_json
                """,
                (team_id, member_name, role_id, eff_agent, model, workspace, status, int(max_turns), now, meta_json),
            )
            row = conn.execute("SELECT * FROM teammates WHERE team_id = ? AND member_name = ?", (team_id, member_name)).fetchone()
            return self._row_to_teammate(row)

    def list_teams(self) -> list[TeamRecord]:
        if not self.db_path.exists():
            return []
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM teams ORDER BY created_at DESC, team_id ASC").fetchall()
            return [self._row_to_team(r) for r in rows]

    def get_teammate(self, team_id: str, member_name: str) -> TeammateRecord | None:
        if not self.db_path.exists():
            return None
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM teammates WHERE team_id = ? AND member_name = ?", (team_id, member_name)).fetchone()
            return self._row_to_teammate(row) if row is not None else None

    def update_teammate_status(
        self,
        team_id: str,
        member_name: str,
        status: str,
        *,
        turns_used: int | None = None,
        increment_turns: int = 0,
        current_task_id: str | None = None,
    ) -> TeammateRecord:
        now = time.time()
        with self._lock, self._connect(immediate=True) as conn:
            self._require_team(conn, team_id)
            row = conn.execute("SELECT * FROM teammates WHERE team_id = ? AND member_name = ?", (team_id, member_name)).fetchone()
            if row is None:
                raise ValueError(f"Unknown teammate {member_name!r} in team {team_id!r}.")
            next_turns = int(turns_used) if turns_used is not None else int(row["turns_used"]) + int(increment_turns)
            next_task = str(current_task_id) if current_task_id is not None else str(row["current_task_id"])
            conn.execute(
                "UPDATE teammates SET status = ?, turns_used = ?, current_task_id = ?, updated_at = ? WHERE team_id = ? AND member_name = ?",
                (status, next_turns, next_task, now, team_id, member_name),
            )
            updated = conn.execute("SELECT * FROM teammates WHERE team_id = ? AND member_name = ?", (team_id, member_name)).fetchone()
            return self._row_to_teammate(updated)

    def get_team_status(self, team_id: str) -> dict[str, Any]:
        if not self.db_path.exists():
            return {"team": None, "teammates": [], "tasks": [], "task_counts": {}, "unread_messages": 0}
        with self._connect() as conn:
            team = self._require_team(conn, team_id)
            tm_rows = conn.execute("SELECT * FROM teammates WHERE team_id = ? ORDER BY member_name ASC", (team_id,)).fetchall()
            task_rows = conn.execute("SELECT * FROM team_tasks WHERE team_id = ? ORDER BY priority ASC, created_at ASC, task_id ASC", (team_id,)).fetchall()
            unread_row = conn.execute("SELECT COUNT(*) AS cnt FROM team_mailbox WHERE team_id = ? AND is_read = 0", (team_id,)).fetchone()
            tasks = [self._row_to_task(r) for r in task_rows]
            counts: dict[str, int] = {"pending": 0, "in_progress": 0, "completed": 0, "failed": 0, "blocked": 0}
            for t in tasks:
                counts[t.status] = counts.get(t.status, 0) + 1
            return {
                "team": team.to_dict(),
                "teammates": [self._row_to_teammate(r).to_dict() for r in tm_rows],
                "tasks": [t.to_dict() for t in tasks],
                "task_counts": counts,
                "unread_messages": int(unread_row["cnt"]) if unread_row else 0,
            }

    def add_task(
        self,
        team_id: str,
        task_id: str,
        title: str,
        description: str = "",
        depends_on: Sequence[str] = (),
        owned_paths: Sequence[str] = (),
        verification_cmd: str = "",
        priority: int = 1,
    ) -> TeamTaskRecord:
        now = time.time()
        deps = _normalize_str_seq(depends_on, normalize_paths=False)
        paths = _normalize_str_seq(owned_paths, normalize_paths=True)
        with self._lock, self._connect(immediate=True) as conn:
            self._require_team(conn, team_id)
            existing = conn.execute("SELECT 1 FROM team_tasks WHERE team_id = ? AND task_id = ?", (team_id, task_id)).fetchone()
            if existing is not None:
                raise ValueError(f"Task {task_id!r} already exists in team {team_id!r}.")
            conn.execute(
                """
                INSERT INTO team_tasks (
                    team_id, task_id, title, description, status, priority,
                    depends_on_json, owned_paths_json, verification_cmd,
                    claimed_by, witness, created_at, updated_at, completed_at
                )
                VALUES (?, ?, ?, ?, 'pending', ?, ?, ?, ?, '', '', ?, ?, NULL)
                """,
                (team_id, task_id, title, description, int(priority), json.dumps(deps), json.dumps(paths), verification_cmd, now, now),
            )
            row = conn.execute("SELECT * FROM team_tasks WHERE team_id = ? AND task_id = ?", (team_id, task_id)).fetchone()
            return self._row_to_task(row)

    def get_task(self, team_id: str, task_id: str) -> TeamTaskRecord | None:
        if not self.db_path.exists():
            return None
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM team_tasks WHERE team_id = ? AND task_id = ?", (team_id, task_id)).fetchone()
            return self._row_to_task(row) if row is not None else None

    def list_tasks(self, team_id: str, status: str | None = None) -> list[TeamTaskRecord]:
        if not self.db_path.exists():
            return []
        with self._connect() as conn:
            self._require_team(conn, team_id)
            if status is not None:
                rows = conn.execute(
                    "SELECT * FROM team_tasks WHERE team_id = ? AND status = ? ORDER BY priority ASC, created_at ASC, task_id ASC",
                    (team_id, status),
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM team_tasks WHERE team_id = ? ORDER BY priority ASC, created_at ASC, task_id ASC",
                    (team_id,),
                ).fetchall()
            return [self._row_to_task(r) for r in rows]

    @classmethod
    def _is_task_ready(cls, candidate: TeamTaskRecord, status_by_id: dict[str, str], active_other_paths: set[str]) -> bool:
        if candidate.status != "pending":
            return False
        for dep in candidate.depends_on:
            if status_by_id.get(dep) != "completed":
                return False
        return not (active_other_paths and set(candidate.owned_paths) & active_other_paths)

    def list_ready_tasks(self, team_id: str, member_name: str = "") -> list[TeamTaskRecord]:
        if not self.db_path.exists():
            return []
        with self._connect() as conn:
            self._require_team(conn, team_id)
            rows = conn.execute("SELECT * FROM team_tasks WHERE team_id = ? ORDER BY priority ASC, created_at ASC, task_id ASC", (team_id,)).fetchall()
            tasks = [self._row_to_task(r) for r in rows]
            status_by_id = {t.task_id: t.status for t in tasks}
            active_other_paths = {p for t in tasks if t.status == "in_progress" and t.claimed_by != member_name for p in t.owned_paths}
            return [t for t in tasks if self._is_task_ready(t, status_by_id, active_other_paths)]

    def _claim_row_locked(self, conn: sqlite3.Connection, team_id: str, task_id: str, member_name: str) -> TeamTaskRecord:
        now = time.time()
        conn.execute(
            "UPDATE team_tasks SET status = 'in_progress', claimed_by = ?, updated_at = ? WHERE team_id = ? AND task_id = ? AND status = 'pending'",
            (member_name, now, team_id, task_id),
        )
        conn.execute(
            "UPDATE teammates SET status = 'working', current_task_id = ?, updated_at = ? WHERE team_id = ? AND member_name = ?",
            (task_id, now, team_id, member_name),
        )
        row = conn.execute("SELECT * FROM team_tasks WHERE team_id = ? AND task_id = ?", (team_id, task_id)).fetchone()
        return self._row_to_task(row)

    def claim_task(self, team_id: str, task_id: str, member_name: str) -> TeamTaskRecord | None:
        with self._lock, self._connect(immediate=True) as conn:
            self._require_team(conn, team_id)
            rows = conn.execute("SELECT * FROM team_tasks WHERE team_id = ?", (team_id,)).fetchall()
            tasks = [self._row_to_task(r) for r in rows]
            by_id = {t.task_id: t for t in tasks}
            candidate = by_id.get(task_id)
            if candidate is None:
                raise ValueError(f"Unknown task_id {task_id!r} in team {team_id!r}.")
            status_by_id = {t.task_id: t.status for t in tasks}
            active_other_paths = {p for t in tasks if t.status == "in_progress" and t.claimed_by != member_name for p in t.owned_paths}
            if not self._is_task_ready(candidate, status_by_id, active_other_paths):
                return None
            return self._claim_row_locked(conn, team_id, task_id, member_name)

    def claim_next_ready(self, team_id: str, member_name: str) -> TeamTaskRecord | None:
        with self._lock, self._connect(immediate=True) as conn:
            self._require_team(conn, team_id)
            rows = conn.execute("SELECT * FROM team_tasks WHERE team_id = ? ORDER BY priority ASC, created_at ASC, task_id ASC", (team_id,)).fetchall()
            tasks = [self._row_to_task(r) for r in rows]
            status_by_id = {t.task_id: t.status for t in tasks}
            active_other_paths = {p for t in tasks if t.status == "in_progress" and t.claimed_by != member_name for p in t.owned_paths}
            for candidate in tasks:
                if self._is_task_ready(candidate, status_by_id, active_other_paths):
                    return self._claim_row_locked(conn, team_id, candidate.task_id, member_name)
            return None

    def complete_task(
        self,
        team_id: str,
        task_id: str,
        member_name: str,
        witness: str = "",
        run_quality_gate: bool = True,
    ) -> TeamTaskRecord:
        if run_quality_gate:
            gate = evaluate_task_completed(self, team_id, task_id, member_name, witness=witness)
            if not gate.get("allowed", False):
                raise ValueError(f"Quality gate blocked completion of {task_id!r}: {gate.get('reason', 'rejected')}")
        now = time.time()
        with self._lock, self._connect(immediate=True) as conn:
            self._require_team(conn, team_id)
            row = conn.execute("SELECT * FROM team_tasks WHERE team_id = ? AND task_id = ?", (team_id, task_id)).fetchone()
            if row is None:
                raise ValueError(f"Unknown task_id {task_id!r} in team {team_id!r}.")
            task = self._row_to_task(row)
            if task.status != "in_progress":
                raise ValueError(f"Task {task_id!r} cannot be completed from status {task.status!r}.")
            if task.claimed_by and task.claimed_by != member_name:
                raise ValueError(f"Task {task_id!r} is claimed by {task.claimed_by!r}, not {member_name!r}.")
            conn.execute(
                "UPDATE team_tasks SET status = 'completed', witness = ?, updated_at = ?, completed_at = ? WHERE team_id = ? AND task_id = ?",
                (witness, now, now, team_id, task_id),
            )
            conn.execute(
                "UPDATE teammates SET status = 'idle', current_task_id = CASE WHEN current_task_id = ? THEN '' ELSE current_task_id END, updated_at = ? WHERE team_id = ? AND member_name = ?",
                (task_id, now, team_id, member_name),
            )
            updated = conn.execute("SELECT * FROM team_tasks WHERE team_id = ? AND task_id = ?", (team_id, task_id)).fetchone()
            return self._row_to_task(updated)

    def send_message(
        self,
        team_id: str,
        sender: str,
        recipient: str,
        body: str,
        subject: str = "",
        channel: str = "main",
        kind: str = "peer",
    ) -> TeamMessageRecord:
        now = time.time()
        raw_recip = recipient.strip()
        eff_channel = channel.strip() or "main"
        eff_kind = kind.strip() or "peer"
        with self._lock, self._connect(immediate=True) as conn:
            self._require_team(conn, team_id)
            if raw_recip == "@all":
                tm_rows = conn.execute("SELECT member_name FROM teammates WHERE team_id = ? ORDER BY member_name ASC", (team_id,)).fetchall()
                targets = [str(r["member_name"]) for r in tm_rows if str(r["member_name"]) != sender]
                broadcast_kind = "broadcast" if eff_kind == "peer" else eff_kind
                if targets:
                    first_id: int | None = None
                    for target in targets:
                        cur = conn.execute(
                            "INSERT INTO team_mailbox (team_id, sender, recipient, channel, kind, subject, body, is_read, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?)",
                            (team_id, sender, target, eff_channel, broadcast_kind, subject, body, now),
                        )
                        if first_id is None and cur.lastrowid is not None:
                            first_id = int(cur.lastrowid)
                    return TeamMessageRecord(
                        message_id=first_id,
                        team_id=team_id,
                        sender=sender,
                        recipient="@all",
                        channel=eff_channel,
                        kind=broadcast_kind,
                        subject=subject,
                        body=body,
                        is_read=False,
                        created_at=now,
                    )
                norm_recip = "@all"
                eff_kind = broadcast_kind
            elif raw_recip.startswith("@#"):
                eff_channel = raw_recip[2:].strip() or eff_channel
                norm_recip = f"@#{eff_channel}"
                if eff_kind == "peer":
                    eff_kind = "channel"
            elif raw_recip == "@lead":
                norm_recip = "@lead"
                if eff_kind == "peer":
                    eff_kind = "escalation"
            elif raw_recip.startswith("@"):
                norm_recip = raw_recip[1:].strip()
            else:
                norm_recip = raw_recip

            cur = conn.execute(
                "INSERT INTO team_mailbox (team_id, sender, recipient, channel, kind, subject, body, is_read, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?)",
                (team_id, sender, norm_recip, eff_channel, eff_kind, subject, body, now),
            )
            row = conn.execute("SELECT * FROM team_mailbox WHERE message_id = ?", (cur.lastrowid,)).fetchone()
            return self._row_to_message(row)

    def read_inbox(
        self,
        team_id: str,
        member_name: str,
        channel: str | None = "main",
        unread_only: bool = True,
        mark_read: bool = True,
    ) -> list[TeamMessageRecord]:
        if not self.db_path.exists():
            return []
        with self._lock, self._connect(immediate=mark_read) as conn:
            team = self._require_team(conn, team_id)
            tm_row = conn.execute("SELECT role_id FROM teammates WHERE team_id = ? AND member_name = ?", (team_id, member_name)).fetchone()
            is_lead = member_name == team.lead_role or member_name == "lead" or (tm_row is not None and str(tm_row["role_id"]) == team.lead_role)
            lead_recip = "@lead" if is_lead else member_name
            direct_recips = (member_name, f"@{member_name}", "@all", lead_recip)

            if channel is not None and channel != "*":
                chan_recips = (*direct_recips, f"@#{channel}")
                sql = "SELECT * FROM team_mailbox WHERE team_id = ? AND channel = ? AND recipient IN (?, ?, ?, ?, ?)"
                if unread_only:
                    sql += " AND is_read = 0"
                sql += " ORDER BY created_at ASC, message_id ASC"
                rows = conn.execute(sql, (team_id, channel, *chan_recips)).fetchall()
            else:
                sql = "SELECT * FROM team_mailbox WHERE team_id = ? AND (recipient IN (?, ?, ?, ?) OR recipient LIKE '@#%')"
                if unread_only:
                    sql += " AND is_read = 0"
                sql += " ORDER BY created_at ASC, message_id ASC"
                rows = conn.execute(sql, (team_id, *direct_recips)).fetchall()
            messages = [self._row_to_message(r) for r in rows]
            if mark_read and messages:
                ids = [m.message_id for m in messages if m.message_id is not None]
                if ids:
                    conn.executemany("UPDATE team_mailbox SET is_read = 1 WHERE message_id = ?", [(mid,) for mid in ids])
                    for msg in messages:
                        msg.is_read = True
            return messages


def evaluate_task_completed(
    coord: AgentTeamCoordinator,
    team_id: str,
    task_id: str,
    member_name: str,
    witness: str = "",
) -> dict[str, Any]:
    """Verify syntax and file-size invariants across a task's owned_paths before completion."""
    task = coord.get_task(team_id, task_id)
    if task is None:
        return {"allowed": False, "reason": f"Unknown task_id {task_id!r} in team {team_id!r}."}
    if task.claimed_by and task.claimed_by != member_name:
        return {"allowed": False, "reason": f"Task {task_id!r} is claimed by {task.claimed_by!r}, not {member_name!r}."}
    checked_paths: list[str] = []
    for raw_path in task.owned_paths:
        cand = Path(raw_path)
        if not cand.is_file():
            continue
        checked_paths.append(str(cand))
        size_bytes = cand.stat().st_size
        if size_bytes >= MAX_SOURCE_FILE_BYTES:
            return {"allowed": False, "reason": f"Owned path {raw_path!r} size {size_bytes} bytes exceeds limit."}
        try:
            content = cand.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            return {"allowed": False, "reason": f"Failed reading owned path {raw_path!r}: {exc}"}
        if cand.suffix.lower() == ".py":
            try:
                ast.parse(content, filename=str(cand))
            except SyntaxError as exc:
                return {"allowed": False, "reason": f"Python syntax error in {raw_path!r} line {exc.lineno}: {exc.msg}"}
        elif cand.suffix.lower() == ".json":
            try:
                json.loads(content)
            except ValueError as exc:
                return {"allowed": False, "reason": f"JSON parse error in {raw_path!r}: {exc}"}
    return {"allowed": True, "task_id": task_id, "member_name": member_name, "checked_paths": checked_paths, "witness": witness}


def evaluate_teammate_idle(
    coord: AgentTeamCoordinator,
    team_id: str,
    member_name: str,
) -> dict[str, Any]:
    """Decide whether an idle teammate should continue due to unread mail or ready DAG tasks."""
    tm = coord.get_teammate(team_id, member_name)
    if tm is None or tm.turns_used >= tm.max_turns:
        return {}
    unread = coord.read_inbox(team_id, member_name, channel=None, unread_only=True, mark_read=False)
    if unread:
        return {"decision": "continue", "reason": f"Unread mailbox message(s) pending ({len(unread)}) for {member_name}."}
    ready = coord.list_ready_tasks(team_id, member_name=member_name)
    if ready:
        return {"decision": "continue", "reason": f"Ready DAG task available: {ready[0].task_id} ({ready[0].title})."}
    return {}


def _strip_quotes(text: str) -> str:
    if len(text) >= 2 and ((text[0] == '"' and text[-1] == '"') or (text[0] == "'" and text[-1] == "'")):
        return text[1:-1]
    return text


def _parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    normalized = text.replace("\r\n", "\n")
    lines = normalized.split("\n")
    if not lines or lines[0].strip() != "---":
        return {}, normalized.strip()
    end_idx = -1
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx == -1:
        return {}, normalized.strip()
    fm: dict[str, Any] = {}
    fm_lines = lines[1:end_idx]
    idx = 0
    while idx < len(fm_lines):
        raw = fm_lines[idx]
        stripped = raw.strip()
        if not stripped or stripped.startswith("#") or ":" not in stripped:
            idx += 1
            continue
        k, v = stripped.split(":", 1)
        key = _strip_quotes(k.strip())
        val = v.strip()
        if val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            fm[key] = [_strip_quotes(x.strip()) for x in inner.split(",") if x.strip()] if inner else []
            idx += 1
        elif val == "":
            items: list[str] = []
            idx += 1
            while idx < len(fm_lines) and fm_lines[idx].strip().startswith("- "):
                items.append(_strip_quotes(fm_lines[idx].strip()[2:].strip()))
                idx += 1
            fm[key] = items
        elif val.lower() == "true":
            fm[key] = True
            idx += 1
        elif val.lower() == "false":
            fm[key] = False
            idx += 1
        elif _INT_LITERAL_RE.fullmatch(val):
            fm[key] = int(val)
            idx += 1
        else:
            fm[key] = _strip_quotes(val)
            idx += 1
    return fm, "\n".join(lines[end_idx + 1 :]).strip()


def parse_agent_markdown(path: Path | str) -> CustomAgentSpec:
    """Parse a custom agent markdown file with pure-Python YAML frontmatter."""
    p = Path(path)
    raw = p.read_text(encoding="utf-8")
    fm, body = _parse_frontmatter(raw)
    write_access = bool(fm.get("write_access", fm.get("writeAccess", not bool(fm.get("read_only", True)))))
    return CustomAgentSpec(
        name=str(fm.get("name") or p.stem),
        description=str(fm.get("description") or ""),
        model=str(fm.get("model") or fm.get("model_tier") or "sonnet"),
        tools=_to_str_list(fm.get("tools")),
        disallowed_tools=_to_str_list(fm.get("disallowedTools", fm.get("disallowed_tools"))),
        write_access=write_access,
        risk_door=str(fm.get("risk_door") or "TWO_WAY_DOOR"),
        echelon=str(fm.get("echelon") or ""),
        cognitive_phase=str(fm.get("cognitive_phase") or ""),
        domain=str(fm.get("domain") or ""),
        domains=_to_str_list(fm.get("domains")),
        skills=_to_str_list(fm.get("skills")),
        rules=_to_str_list(fm.get("rules")),
        memory=str(fm.get("memory") or ""),
        isolation=str(fm.get("isolation") or ""),
        max_turns=int(fm.get("maxTurns", fm.get("max_turns", 20))),
        permission_mode=str(fm.get("permissionMode", fm.get("permission_mode", "default"))),
        subagent=bool(fm.get("subagent", True)),
        hidden=bool(fm.get("hidden", False)),
        host=str(fm.get("host") or "tqr"),
        body=body,
        source_path=str(p),
        frontmatter=dict(fm),
    )


def audit_agents_directory(agents_dir: Path | str) -> dict[str, Any]:
    """Audit all *.md custom agents for valid tools, write-access parity, byte cap, and description tokens."""
    base = Path(agents_dir)
    if not base.is_dir():
        raise FileNotFoundError(f"Agents directory not found: {base}")
    md_files = sorted(p for p in base.glob("*.md") if p.is_file())
    invalid_tool_files: list[dict[str, Any]] = []
    write_conflict_files: list[dict[str, Any]] = []
    oversized_files: list[dict[str, Any]] = []
    agg_tokens = 0

    for md_path in md_files:
        size_bytes = md_path.stat().st_size
        spec = parse_agent_markdown(md_path)
        invalid_tools = [t for t in spec.tools if t not in VALID_AGY_TOOLS]
        mutating_tools = sorted({"write_file", "edit_file"} & set(spec.tools))
        write_conflict = (not spec.write_access) and bool(mutating_tools)
        oversized = size_bytes >= AGENT_FILE_MAX_BYTES
        agg_tokens += max(1, (len(spec.description.strip()) + 3) // 4) if spec.description.strip() else 0
        if invalid_tools:
            invalid_tool_files.append({"file": md_path.name, "agent": spec.name, "invalid_tools": invalid_tools})
        if write_conflict:
            write_conflict_files.append({"file": md_path.name, "agent": spec.name, "mutating_tools": mutating_tools})
        if oversized:
            oversized_files.append({"file": md_path.name, "agent": spec.name, "size_bytes": size_bytes})

    passed = not invalid_tool_files and not write_conflict_files and not oversized_files and agg_tokens <= AGGREGATE_DESCRIPTION_TOKEN_LIMIT
    return {
        "agents_dir": str(base),
        "total_agents": len(md_files),
        "passed": passed,
        "aggregate_description_tokens": agg_tokens,
        "token_limit": AGGREGATE_DESCRIPTION_TOKEN_LIMIT,
        "invalid_tool_files": invalid_tool_files,
        "write_conflict_files": write_conflict_files,
        "oversized_files": oversized_files,
    }


__all__ = [
    "AGENT_FILE_MAX_BYTES",
    "AGGREGATE_DESCRIPTION_TOKEN_LIMIT",
    "MAX_SOURCE_FILE_BYTES",
    "VALID_AGY_TOOLS",
    "AgentTeamCoordinator",
    "CustomAgentSpec",
    "TeamMessageRecord",
    "TeamRecord",
    "TeamTaskRecord",
    "TeammateRecord",
    "audit_agents_directory",
    "evaluate_task_completed",
    "evaluate_teammate_idle",
    "parse_agent_markdown",
]
