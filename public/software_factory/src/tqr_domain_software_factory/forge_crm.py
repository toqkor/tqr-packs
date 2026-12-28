"""SQLite WAL Forge CRM, Little's Law Kanban metrics, and UTRE/SROS/OpenLineage envelopes."""

from __future__ import annotations

import contextlib
import hashlib
import json
import os
import sqlite3
import uuid
from collections import deque
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, cast

FORGE_TRACKS: tuple[str, ...] = (
    "core",
    "oss",
    "prototypes",
    "ventures",
    "legacy-archive",
    "hub",
)

FORGE_KANBAN_COLUMNS: tuple[str, ...] = (
    "backlog",
    "spec_ready",
    "in_progress",
    "ai_review",
    "founder_review",
    "done",
)

DEFAULT_WIP_LIMITS: dict[str, int] = {
    "backlog": 0,
    "spec_ready": 15,
    "in_progress": 7,
    "ai_review": 10,
    "founder_review": 7,
    "done": 0,
}

ISSUE_KINDS: tuple[str, ...] = (
    "feature",
    "bug",
    "refactor",
    "security",
    "tech-debt",
)

ISSUE_PRIORITIES: tuple[str, ...] = ("P0", "P1", "P2", "P3")

PR_STATUSES: tuple[str, ...] = (
    "open",
    "approved",
    "changes_requested",
    "vetoed",
    "merged",
    "closed",
)

REVIEW_VERDICTS: tuple[str, ...] = (
    "COMMENT",
    "APPROVE",
    "REQUEST_CHANGES",
    "VETO",
)

SEMANTIC_INTENT_GROUPS: tuple[str, ...] = (
    "public_api",
    "core_logic",
    "persistence_schema",
    "tests_witnesses",
    "docs_specs",
    "config_deps",
)

RISK_SIGNAL_CODES: tuple[str, ...] = (
    "MISSING_TDD_WITNESS",
    "SLICE_LOC_OVER_700",
    "COMPLEXITY_OR_HALLUCINATION_STUB",
    "SEMVER_BREAKING_DRIFT",
    "SECURITY_GATE0_VIOLATION",
    "LOW_COLD_CLARITY",
)

MILESTONE_STATES: tuple[str, ...] = ("open", "closed")
UTRE_STATUSES = frozenset({"passed", "failed", "skipped", "quarantined", "error"})
SEVERITIES = ("info", "low", "medium", "high", "critical")
ADR_STATUSES = frozenset(
    {"proposed", "accepted", "rejected", "superseded", "blocked_needs_approval"}
)


class _DictMixin:
    """Shared dataclass-to-dict serializer."""

    def to_dict(self) -> dict[str, Any]:
        return asdict(cast(Any, self))


@dataclass(frozen=True)
class RepoRecord(_DictMixin):
    """Metadata for a local Forge repository."""

    slug: str
    name: str
    path: str
    track: str = "oss"
    visibility: str = "private"
    default_branch: str = "main"
    head_sha: str = ""
    dirty: bool = False
    language: str = ""
    description: str = ""
    local_only: bool = False


@dataclass(frozen=True)
class AstSymbolDelta(_DictMixin):
    """Structural AST symbol change detected between base and head."""

    name: str
    kind: str
    path: str
    change: str = "modified"
    old_signature: str = ""
    new_signature: str = ""
    line: int = 0


@dataclass(frozen=True)
class RiskSignal(_DictMixin):
    """Automated review risk signal emitted for a pull request."""

    code: str
    severity: str = "medium"
    message: str = ""
    path: str = ""
    line: int = 0
    evidence: str = ""


@dataclass(frozen=True)
class RationaleCard(_DictMixin):
    """Structured change rationale and cold-clarity assessment."""

    summary: str = ""
    intent: str = ""
    tradeoffs: str = ""
    verification: str = ""
    risks: list[str] = field(default_factory=list)
    clarity_score: float = 0.0


@dataclass(frozen=True)
class ReviewReport(_DictMixin):
    """Complete Code Review report for a pull request."""

    pr_id: str
    verdict: str = "COMMENT"
    summary: str = ""
    intent_groups: dict[str, list[str]] = field(default_factory=dict)
    risk_signals: list[RiskSignal] = field(default_factory=list)
    symbol_deltas: list[AstSymbolDelta] = field(default_factory=list)
    rationale: RationaleCard = field(default_factory=RationaleCard)
    generated_at: str = ""


@dataclass(frozen=True)
class IssueRecord(_DictMixin):
    """Forge issue tracker record."""

    id: str
    repo_slug: str
    number: int
    title: str
    body: str = ""
    kind: str = "feature"
    priority: str = "P2"
    status: str = "open"
    labels: list[str] = field(default_factory=list)
    assignee: str = ""
    created_at: str = ""
    updated_at: str = ""


@dataclass(frozen=True)
class PullRequestRecord(_DictMixin):
    """Forge pull request record."""

    id: str
    repo_slug: str
    number: int
    title: str
    body: str = ""
    source_branch: str = ""
    target_branch: str = "main"
    status: str = "open"
    author: str = ""
    additions: int = 0
    deletions: int = 0
    changed_files: list[str] = field(default_factory=list)
    review_verdict: str = "COMMENT"
    created_at: str = ""
    updated_at: str = ""


@dataclass(frozen=True)
class KanbanCardRecord(_DictMixin):
    """Forge Kanban board card record."""

    id: str
    column: str = "backlog"
    title: str = ""
    repo_slug: str = ""
    issue_id: str = ""
    pr_id: str = ""
    priority: str = "P2"
    owner: str = ""
    position: int = 0
    wip_exempt: bool = False
    description: str = ""
    labels: list[str] = field(default_factory=list)
    spec_ref: str = ""
    created_at: str = ""
    updated_at: str = ""


@dataclass(frozen=True)
class MilestoneRecord(_DictMixin):
    """Repository milestone tracking target due dates and issue completion."""

    id: str
    repo_slug: str
    title: str
    description: str = ""
    due_on: str = ""
    state: str = "open"
    open_issues: int = 0
    closed_issues: int = 0
    created_at: str = ""
    updated_at: str = ""


@dataclass(frozen=True)
class ReleaseRecord(_DictMixin):
    """RC-first repository release with SHA-256 witness digest."""

    id: str
    repo_slug: str
    tag_name: str
    title: str
    body: str = ""
    prerelease: bool = True
    draft: bool = False
    target_commitish: str = "main"
    milestone_id: str = ""
    witness_digest: str = ""
    author: str = "operator"
    created_at: str = ""


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _require(value: str, name: str) -> str:
    if not value or not str(value).strip():
        raise ValueError(f"{name} must be a non-empty string")
    return str(value)


def build_utre_envelope(
    run_id: str,
    spec_id: str,
    status: str,
    *,
    evidence: str = "",
    environment: Mapping[str, Any] | None = None,
    lineage: Iterable[str] = (),
    severity: str = "info",
) -> dict[str, Any]:
    """Universal Test Result Envelope: run_id, spec_id, status, evidence, environment, lineage."""
    if status not in UTRE_STATUSES:
        raise ValueError(f"status must be one of {sorted(UTRE_STATUSES)}")
    if severity not in SEVERITIES:
        raise ValueError(f"severity must be one of {list(SEVERITIES)}")
    return {
        "envelope": "UTRE",
        "run_id": _require(run_id, "run_id"),
        "spec_id": _require(spec_id, "spec_id"),
        "status": status,
        "evidence": evidence,
        "environment": dict(environment or {}),
        "lineage": [str(x) for x in lineage],
        "severity": severity,
        "emitted_at": _utc_now(),
    }


def build_sros_envelope(
    reviewer_id: str,
    findings: Iterable[Mapping[str, Any]],
    *,
    run_id: str,
    spec_id: str,
) -> dict[str, Any]:
    """Structured Review Output: findings sorted and de-duplicated by (file, line, symbol, category)."""
    merged: dict[tuple[str, int, str, str], dict[str, Any]] = {}
    for raw in findings:
        anchor = raw.get("anchor") or {}
        key = (
            str(anchor.get("file", raw.get("file", ""))),
            int(anchor.get("line", raw.get("line", 0)) or 0),
            str(anchor.get("symbol", raw.get("symbol", ""))),
            str(raw.get("category", "general")),
        )
        sev = str(raw.get("severity", "info"))
        if sev not in SEVERITIES:
            raise ValueError(f"unknown severity {sev!r}")
        item = {
            "severity": sev,
            "anchor": {"file": key[0], "line": key[1], "symbol": key[2]},
            "category": key[3],
            "suggested_fix": str(raw.get("suggested_fix", "")),
            "disposition": str(raw.get("disposition", "open")),
        }
        prev = merged.get(key)
        if prev is None or SEVERITIES.index(sev) > SEVERITIES.index(prev["severity"]):
            merged[key] = item
    return {
        "envelope": "SROS",
        "reviewer_id": _require(reviewer_id, "reviewer_id"),
        "run_id": _require(run_id, "run_id"),
        "spec_id": _require(spec_id, "spec_id"),
        "findings": [merged[k] for k in sorted(merged)],
        "emitted_at": _utc_now(),
    }


def build_openlineage_event(
    event_type: str,
    run_id: str,
    job_name: str,
    *,
    spec_id: str,
    inputs: Iterable[str] = (),
    outputs: Iterable[str] = (),
    event_time: str | None = None,
) -> dict[str, Any]:
    """OpenLineage-shaped run event (START/RUNNING/COMPLETE/FAIL/ABORT) carrying spec_id."""
    et = event_type.upper()
    if et not in {"START", "RUNNING", "COMPLETE", "FAIL", "ABORT"}:
        raise ValueError("event_type must be START, RUNNING, COMPLETE, FAIL or ABORT")
    return {
        "eventType": et,
        "eventTime": event_time or _utc_now(),
        "run": {
            "runId": _require(run_id, "run_id"),
            "facets": {"spec_id": _require(spec_id, "spec_id")},
        },
        "job": {"namespace": "tqr.factory", "name": _require(job_name, "job_name")},
        "inputs": [{"namespace": "tqr.factory", "name": str(i)} for i in inputs],
        "outputs": [{"namespace": "tqr.factory", "name": str(o)} for o in outputs],
    }


def build_mr_adr_envelope(
    adr_id: str,
    decision: str,
    *,
    status: str = "proposed",
    forces: Iterable[str] = (),
    consequences: Iterable[str] = (),
    conflict_links: Iterable[str] = (),
    one_way_door: bool = False,
) -> dict[str, Any]:
    """Machine-Readable ADR. One-way-door decisions cannot be accepted without human approval."""
    if status not in ADR_STATUSES:
        raise ValueError(f"status must be one of {sorted(ADR_STATUSES)}")
    if one_way_door and status == "accepted":
        status = "blocked_needs_approval"
    return {
        "envelope": "MR-ADR",
        "adr_id": _require(adr_id, "adr_id"),
        "status": status,
        "decision": _require(decision, "decision"),
        "forces": [str(x) for x in forces],
        "consequences": [str(x) for x in consequences],
        "conflict_links": [str(x) for x in conflict_links],
        "one_way_door": bool(one_way_door),
        "emitted_at": _utc_now(),
    }


def _default_forge_db_path() -> Path:
    env_db = os.environ.get("TQR_FORGE_DB", "").strip()
    if env_db:
        return Path(env_db).expanduser()
    xdg_state = os.environ.get("XDG_STATE_HOME", "").strip()
    base = Path(xdg_state).expanduser() if xdg_state else (Path.home() / ".local" / "state")
    return base / "tqr" / "forge_crm.sqlite3"


_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS forge_repos (
    slug TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    path TEXT NOT NULL,
    track TEXT NOT NULL DEFAULT 'oss',
    visibility TEXT NOT NULL DEFAULT 'private',
    default_branch TEXT NOT NULL DEFAULT 'main',
    head_sha TEXT NOT NULL DEFAULT '',
    dirty INTEGER NOT NULL DEFAULT 0,
    language TEXT NOT NULL DEFAULT '',
    description TEXT NOT NULL DEFAULT '',
    local_only INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS forge_issues (
    id TEXT PRIMARY KEY,
    repo_slug TEXT NOT NULL,
    number INTEGER NOT NULL,
    title TEXT NOT NULL,
    body TEXT NOT NULL DEFAULT '',
    kind TEXT NOT NULL DEFAULT 'feature',
    priority TEXT NOT NULL DEFAULT 'P2',
    status TEXT NOT NULL DEFAULT 'open',
    labels_json TEXT NOT NULL DEFAULT '[]',
    assignee TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(repo_slug, number)
);

CREATE TABLE IF NOT EXISTS forge_prs (
    id TEXT PRIMARY KEY,
    repo_slug TEXT NOT NULL,
    number INTEGER NOT NULL,
    title TEXT NOT NULL,
    body TEXT NOT NULL DEFAULT '',
    source_branch TEXT NOT NULL DEFAULT '',
    target_branch TEXT NOT NULL DEFAULT 'main',
    status TEXT NOT NULL DEFAULT 'open',
    author TEXT NOT NULL DEFAULT '',
    additions INTEGER NOT NULL DEFAULT 0,
    deletions INTEGER NOT NULL DEFAULT 0,
    changed_files_json TEXT NOT NULL DEFAULT '[]',
    review_verdict TEXT NOT NULL DEFAULT 'COMMENT',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE(repo_slug, number)
);

CREATE TABLE IF NOT EXISTS forge_pr_reviews (
    id TEXT PRIMARY KEY,
    pr_id TEXT NOT NULL REFERENCES forge_prs(id) ON DELETE CASCADE,
    reviewer TEXT NOT NULL DEFAULT 'ai-reviewer',
    verdict TEXT NOT NULL DEFAULT 'COMMENT',
    summary TEXT NOT NULL DEFAULT '',
    report_json TEXT NOT NULL DEFAULT '{}',
    witness_digest TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS forge_kanban_cards (
    id TEXT PRIMARY KEY,
    column_name TEXT NOT NULL DEFAULT 'backlog',
    title TEXT NOT NULL,
    repo_slug TEXT NOT NULL DEFAULT '',
    issue_id TEXT NOT NULL DEFAULT '',
    pr_id TEXT NOT NULL DEFAULT '',
    priority TEXT NOT NULL DEFAULT 'P2',
    owner TEXT NOT NULL DEFAULT '',
    position INTEGER NOT NULL DEFAULT 0,
    wip_exempt INTEGER NOT NULL DEFAULT 0,
    description TEXT NOT NULL DEFAULT '',
    labels_json TEXT NOT NULL DEFAULT '[]',
    spec_ref TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS forge_milestones (
    id TEXT PRIMARY KEY,
    repo_slug TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    due_on TEXT NOT NULL DEFAULT '',
    state TEXT NOT NULL DEFAULT 'open',
    open_issues INTEGER NOT NULL DEFAULT 0,
    closed_issues INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS forge_releases (
    id TEXT PRIMARY KEY,
    repo_slug TEXT NOT NULL,
    tag_name TEXT NOT NULL,
    title TEXT NOT NULL,
    body TEXT NOT NULL DEFAULT '',
    prerelease INTEGER NOT NULL DEFAULT 1,
    draft INTEGER NOT NULL DEFAULT 0,
    target_commitish TEXT NOT NULL DEFAULT 'main',
    milestone_id TEXT NOT NULL DEFAULT '',
    witness_digest TEXT NOT NULL DEFAULT '',
    author TEXT NOT NULL DEFAULT 'operator',
    created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_forge_kanban_col_pos
    ON forge_kanban_cards(column_name, position);
"""


class ForgeDatabase:
    """SQLite WAL-backed CRM storage for Local Forge Kanban, Issues, PRs, Milestones, and Releases."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self.db_path = Path(db_path).expanduser() if db_path is not None else _default_forge_db_path()
        self._init_schema()

    @contextlib.contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with contextlib.closing(sqlite3.connect(str(self.db_path), timeout=5.0)) as conn:
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode = WAL")
            conn.execute("PRAGMA foreign_keys = ON")
            conn.execute("PRAGMA busy_timeout = 3000")
            with conn:
                yield conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(_SCHEMA_SQL)

    @staticmethod
    def _row_to_issue(row: sqlite3.Row) -> IssueRecord:
        return IssueRecord(
            id=str(row["id"]),
            repo_slug=str(row["repo_slug"]),
            number=int(row["number"]),
            title=str(row["title"]),
            body=str(row["body"]),
            kind=str(row["kind"]),
            priority=str(row["priority"]),
            status=str(row["status"]),
            labels=list(json.loads(str(row["labels_json"]) or "[]")),
            assignee=str(row["assignee"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
        )

    @staticmethod
    def _row_to_pr(row: sqlite3.Row) -> PullRequestRecord:
        return PullRequestRecord(
            id=str(row["id"]),
            repo_slug=str(row["repo_slug"]),
            number=int(row["number"]),
            title=str(row["title"]),
            body=str(row["body"]),
            source_branch=str(row["source_branch"]),
            target_branch=str(row["target_branch"]),
            status=str(row["status"]),
            author=str(row["author"]),
            additions=int(row["additions"]),
            deletions=int(row["deletions"]),
            changed_files=list(json.loads(str(row["changed_files_json"]) or "[]")),
            review_verdict=str(row["review_verdict"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
        )

    @staticmethod
    def _row_to_card(row: sqlite3.Row) -> KanbanCardRecord:
        return KanbanCardRecord(
            id=str(row["id"]),
            column=str(row["column_name"]),
            title=str(row["title"]),
            repo_slug=str(row["repo_slug"]),
            issue_id=str(row["issue_id"]),
            pr_id=str(row["pr_id"]),
            priority=str(row["priority"]),
            owner=str(row["owner"]),
            position=int(row["position"]),
            wip_exempt=bool(row["wip_exempt"]),
            description=str(row["description"]),
            labels=list(json.loads(str(row["labels_json"]) or "[]")),
            spec_ref=str(row["spec_ref"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
        )

    @staticmethod
    def _row_to_milestone(row: sqlite3.Row) -> MilestoneRecord:
        return MilestoneRecord(
            id=str(row["id"]),
            repo_slug=str(row["repo_slug"]),
            title=str(row["title"]),
            description=str(row["description"]),
            due_on=str(row["due_on"]),
            state=str(row["state"]),
            open_issues=int(row["open_issues"]),
            closed_issues=int(row["closed_issues"]),
            created_at=str(row["created_at"]),
            updated_at=str(row["updated_at"]),
        )

    @staticmethod
    def _row_to_release(row: sqlite3.Row) -> ReleaseRecord:
        return ReleaseRecord(
            id=str(row["id"]),
            repo_slug=str(row["repo_slug"]),
            tag_name=str(row["tag_name"]),
            title=str(row["title"]),
            body=str(row["body"]),
            prerelease=bool(row["prerelease"]),
            draft=bool(row["draft"]),
            target_commitish=str(row["target_commitish"]),
            milestone_id=str(row["milestone_id"]),
            witness_digest=str(row["witness_digest"]),
            author=str(row["author"]),
            created_at=str(row["created_at"]),
        )

    # --- Kanban CRUD ---
    def create_kanban_card(
        self,
        title: str,
        *,
        column: str = "backlog",
        repo_slug: str = "",
        issue_id: str = "",
        pr_id: str = "",
        priority: str = "P2",
        owner: str = "",
        wip_exempt: bool = False,
        description: str = "",
        labels: list[str] | None = None,
        spec_ref: str = "",
        enforce_wip: bool = True,
    ) -> KanbanCardRecord:
        if column not in FORGE_KANBAN_COLUMNS:
            raise ValueError(f"Invalid Kanban column: {column!r}")
        if priority not in ISSUE_PRIORITIES:
            raise ValueError(f"Invalid priority: {priority!r}")
        now = _utc_now()
        card_id = f"card_{uuid.uuid4().hex[:12]}"
        with self._connect() as conn:
            if enforce_wip and not wip_exempt:
                limit = DEFAULT_WIP_LIMITS.get(column, 0)
                if limit > 0:
                    cnt_row = conn.execute(
                        "SELECT COUNT(*) AS cnt FROM forge_kanban_cards WHERE column_name = ? AND wip_exempt = 0",
                        (column,),
                    ).fetchone()
                    if cnt_row and int(cnt_row["cnt"]) >= limit:
                        raise ValueError(f"WIP limit ({limit}) reached for column {column!r}")
            pos_row = conn.execute(
                "SELECT COALESCE(MAX(position), -1) + 1 AS next_pos FROM forge_kanban_cards WHERE column_name = ?",
                (column,),
            ).fetchone()
            pos = int(pos_row["next_pos"]) if pos_row else 0
            conn.execute(
                """
                INSERT INTO forge_kanban_cards (
                    id, column_name, title, repo_slug, issue_id, pr_id, priority, owner,
                    position, wip_exempt, description, labels_json, spec_ref, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    card_id,
                    column,
                    title.strip(),
                    repo_slug,
                    issue_id,
                    pr_id,
                    priority,
                    owner,
                    pos,
                    1 if wip_exempt else 0,
                    description,
                    json.dumps(labels or []),
                    spec_ref,
                    now,
                    now,
                ),
            )
            row = conn.execute("SELECT * FROM forge_kanban_cards WHERE id = ?", (card_id,)).fetchone()
            return self._row_to_card(row)

    def get_kanban_card(self, card_id: str) -> KanbanCardRecord | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM forge_kanban_cards WHERE id = ?", (card_id,)).fetchone()
            return self._row_to_card(row) if row is not None else None

    def list_kanban_cards(self, *, column: str | None = None, repo_slug: str | None = None) -> list[KanbanCardRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM forge_kanban_cards
                WHERE (? IS NULL OR column_name = ?)
                  AND (? IS NULL OR repo_slug = ?)
                ORDER BY column_name ASC, position ASC, created_at ASC
                """,
                (column, column, repo_slug, repo_slug),
            ).fetchall()
            return [self._row_to_card(r) for r in rows]

    def move_kanban_card(self, card_id: str, target_column: str, *, enforce_wip: bool = True) -> KanbanCardRecord:
        if target_column not in FORGE_KANBAN_COLUMNS:
            raise ValueError(f"Invalid Kanban column: {target_column!r}")
        now = _utc_now()
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM forge_kanban_cards WHERE id = ?", (card_id,)).fetchone()
            if row is None:
                raise KeyError(f"Unknown Kanban card: {card_id!r}")
            if enforce_wip and not bool(row["wip_exempt"]) and str(row["column_name"]) != target_column:
                limit = DEFAULT_WIP_LIMITS.get(target_column, 0)
                if limit > 0:
                    cnt_row = conn.execute(
                        "SELECT COUNT(*) AS cnt FROM forge_kanban_cards WHERE column_name = ? AND wip_exempt = 0",
                        (target_column,),
                    ).fetchone()
                    if cnt_row and int(cnt_row["cnt"]) >= limit:
                        raise ValueError(f"WIP limit ({limit}) reached for column {target_column!r}")
            pos_row = conn.execute(
                "SELECT COALESCE(MAX(position), -1) + 1 AS next_pos FROM forge_kanban_cards WHERE column_name = ?",
                (target_column,),
            ).fetchone()
            pos = int(pos_row["next_pos"]) if pos_row else 0
            conn.execute(
                "UPDATE forge_kanban_cards SET column_name = ?, position = ?, updated_at = ? WHERE id = ?",
                (target_column, pos, now, card_id),
            )
            updated = conn.execute("SELECT * FROM forge_kanban_cards WHERE id = ?", (card_id,)).fetchone()
            return self._row_to_card(updated)

    def delete_kanban_card(self, card_id: str) -> bool:
        with self._connect() as conn:
            cur = conn.execute("DELETE FROM forge_kanban_cards WHERE id = ?", (card_id,))
            return cur.rowcount > 0

    def compute_littles_law_metrics(self, *, window_days: float = 7.0) -> dict[str, Any]:
        """Compute Little's Law Kanban metrics: L = lambda * W (WIP = Throughput * LeadTime)."""
        cards = self.list_kanban_cards()
        by_col: dict[str, int] = dict.fromkeys(FORGE_KANBAN_COLUMNS, 0)
        wip_violations: list[dict[str, Any]] = []
        for card in cards:
            by_col[card.column] = by_col.get(card.column, 0) + 1

        for col, limit in DEFAULT_WIP_LIMITS.items():
            if limit > 0 and by_col.get(col, 0) > limit:
                wip_violations.append({"column": col, "count": by_col[col], "limit": limit})

        active_wip = sum(
            by_col.get(col, 0)
            for col in ("spec_ready", "in_progress", "ai_review", "founder_review")
        )
        done_cards = [c for c in cards if c.column == "done"]
        days = max(1.0, float(window_days))
        throughput = len(done_cards) / days
        avg_lead_time_days = (active_wip / throughput) if throughput > 0 else 0.0
        return {
            "columns": list(FORGE_KANBAN_COLUMNS),
            "wip_by_column": by_col,
            "wip_limits": dict(DEFAULT_WIP_LIMITS),
            "wip_violations": wip_violations,
            "active_wip": active_wip,
            "done_count": len(done_cards),
            "window_days": days,
            "throughput_per_day": round(throughput, 4),
            "lead_time_days": round(avg_lead_time_days, 4),
            "littles_law_formula": "WIP = Throughput * LeadTime",
        }

    # --- Issues CRUD ---
    def create_issue(
        self,
        repo_slug: str,
        title: str,
        *,
        body: str = "",
        kind: str = "feature",
        priority: str = "P2",
        labels: list[str] | None = None,
        assignee: str = "",
    ) -> IssueRecord:
        if kind not in ISSUE_KINDS:
            raise ValueError(f"Invalid issue kind: {kind!r}")
        if priority not in ISSUE_PRIORITIES:
            raise ValueError(f"Invalid priority: {priority!r}")
        now = _utc_now()
        issue_id = f"iss_{uuid.uuid4().hex[:12]}"
        with self._connect() as conn:
            num_row = conn.execute(
                "SELECT COALESCE(MAX(number), 0) + 1 AS next_num FROM forge_issues WHERE repo_slug = ?",
                (repo_slug,),
            ).fetchone()
            num = int(num_row["next_num"]) if num_row else 1
            conn.execute(
                """
                INSERT INTO forge_issues (
                    id, repo_slug, number, title, body, kind, priority, status,
                    labels_json, assignee, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, 'open', ?, ?, ?, ?)
                """,
                (issue_id, repo_slug, num, title.strip(), body, kind, priority, json.dumps(labels or []), assignee, now, now),
            )
            row = conn.execute("SELECT * FROM forge_issues WHERE id = ?", (issue_id,)).fetchone()
            return self._row_to_issue(row)

    def list_issues(self, *, repo_slug: str | None = None, status: str | None = None) -> list[IssueRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM forge_issues
                WHERE (? IS NULL OR repo_slug = ?)
                  AND (? IS NULL OR status = ?)
                ORDER BY number DESC, created_at DESC
                """,
                (repo_slug, repo_slug, status, status),
            ).fetchall()
            return [self._row_to_issue(r) for r in rows]

    # --- Pull Requests CRUD ---
    def create_pull_request(
        self,
        repo_slug: str,
        title: str,
        *,
        body: str = "",
        source_branch: str = "feat/change",
        target_branch: str = "main",
        author: str = "agent:builder",
        changed_files: list[str] | None = None,
        additions: int = 0,
        deletions: int = 0,
    ) -> PullRequestRecord:
        now = _utc_now()
        pr_id = f"pr_{uuid.uuid4().hex[:12]}"
        with self._connect() as conn:
            num_row = conn.execute(
                "SELECT COALESCE(MAX(number), 0) + 1 AS next_num FROM forge_prs WHERE repo_slug = ?",
                (repo_slug,),
            ).fetchone()
            num = int(num_row["next_num"]) if num_row else 1
            conn.execute(
                """
                INSERT INTO forge_prs (
                    id, repo_slug, number, title, body, source_branch, target_branch,
                    status, author, additions, deletions, changed_files_json,
                    review_verdict, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, 'open', ?, ?, ?, ?, 'COMMENT', ?, ?)
                """,
                (
                    pr_id,
                    repo_slug,
                    num,
                    title.strip(),
                    body,
                    source_branch,
                    target_branch,
                    author,
                    int(additions),
                    int(deletions),
                    json.dumps(changed_files or []),
                    now,
                    now,
                ),
            )
            row = conn.execute("SELECT * FROM forge_prs WHERE id = ?", (pr_id,)).fetchone()
            return self._row_to_pr(row)

    def submit_pr_review(
        self,
        pr_id: str,
        reviewer: str,
        verdict: str,
        summary: str = "",
        report: ReviewReport | None = None,
    ) -> dict[str, Any]:
        if verdict not in REVIEW_VERDICTS:
            raise ValueError(f"Invalid review verdict: {verdict!r}")
        now = _utc_now()
        with self._connect() as conn:
            pr_row = conn.execute("SELECT * FROM forge_prs WHERE id = ?", (pr_id,)).fetchone()
            if pr_row is None:
                raise KeyError(f"Unknown PR: {pr_id!r}")
            if str(pr_row["author"]).strip().casefold() == reviewer.strip().casefold():
                raise ValueError("author != verifier violated: PR author cannot review own PR")
            rev_id = f"rev_{uuid.uuid4().hex[:12]}"
            digest_payload = json.dumps(
                {"pr_id": pr_id, "reviewer": reviewer, "verdict": verdict, "summary": summary, "at": now},
                sort_keys=True,
            )
            digest = hashlib.sha256(digest_payload.encode("utf-8")).hexdigest()
            report_json = json.dumps(report.to_dict() if report is not None else {})
            conn.execute(
                """
                INSERT INTO forge_pr_reviews (id, pr_id, reviewer, verdict, summary, report_json, witness_digest, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (rev_id, pr_id, reviewer, verdict, summary, report_json, digest, now),
            )
            new_status = {
                "APPROVE": "approved",
                "REQUEST_CHANGES": "changes_requested",
                "VETO": "vetoed",
            }.get(verdict, str(pr_row["status"]))
            conn.execute(
                "UPDATE forge_prs SET status = ?, review_verdict = ?, updated_at = ? WHERE id = ?",
                (new_status, verdict, now, pr_id),
            )
            return {
                "review_id": rev_id,
                "pr_id": pr_id,
                "reviewer": reviewer,
                "verdict": verdict,
                "pr_status": new_status,
                "witness_digest": digest,
            }

    def list_pull_requests(self, *, repo_slug: str | None = None, status: str | None = None) -> list[PullRequestRecord]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM forge_prs
                WHERE (? IS NULL OR repo_slug = ?)
                  AND (? IS NULL OR status = ?)
                ORDER BY number DESC, created_at DESC
                """,
                (repo_slug, repo_slug, status, status),
            ).fetchall()
            return [self._row_to_pr(r) for r in rows]

    # --- Milestones & Releases CRUD ---
    def create_milestone(
        self,
        repo_slug: str,
        title: str,
        *,
        description: str = "",
        due_on: str = "",
    ) -> MilestoneRecord:
        now = _utc_now()
        ms_id = f"ms_{uuid.uuid4().hex[:12]}"
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO forge_milestones (
                    id, repo_slug, title, description, due_on, state, open_issues, closed_issues, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, 'open', 0, 0, ?, ?)
                """,
                (ms_id, repo_slug, title.strip(), description, due_on, now, now),
            )
            row = conn.execute("SELECT * FROM forge_milestones WHERE id = ?", (ms_id,)).fetchone()
            return self._row_to_milestone(row)

    def create_release(
        self,
        repo_slug: str,
        tag_name: str,
        title: str,
        *,
        body: str = "",
        prerelease: bool = True,
        milestone_id: str = "",
        author: str = "operator",
    ) -> ReleaseRecord:
        now = _utc_now()
        rel_id = f"rel_{uuid.uuid4().hex[:12]}"
        digest = hashlib.sha256(
            json.dumps({"repo_slug": repo_slug, "tag_name": tag_name, "title": title, "at": now}, sort_keys=True).encode("utf-8")
        ).hexdigest()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO forge_releases (
                    id, repo_slug, tag_name, title, body, prerelease, draft,
                    target_commitish, milestone_id, witness_digest, author, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, 0, 'main', ?, ?, ?, ?)
                """,
                (rel_id, repo_slug, tag_name, title.strip(), body, 1 if prerelease else 0, milestone_id, digest, author, now),
            )
            row = conn.execute("SELECT * FROM forge_releases WHERE id = ?", (rel_id,)).fetchone()
            return self._row_to_release(row)


WORKSPACE_ISOLATION_MODES: tuple[str, ...] = (
    "worktree",
    "share",
    "branch",
    "inherit",
    "local",
)

OFS_FSM_STATES: tuple[str, ...] = (
    "intake",
    "spec",
    "qloom-wave",
    "implement",
    "holdout-qa",
    "doc-publish",
    "release",
    "andon_quarantine",
)

FORGE_RELEASE_FSM_STATES: tuple[str, ...] = (
    "IDLE",
    "INTAKE_RESOLVED",
    "PACKET_SEALED",
    "BUMP_PREPARED",
    "GATES_GREEN",
    "CRITIQUE_PASSED",
    "RC_STERILE_VERIFIED",
    "OS_SYNCED",
    "WAITING_HUMAN_TAGS_AND_PUSH",
    "HISTORY_SCRUBBED",
    "ORBIT_RELEASED",
    "LOCAL_SEALED",
    "QUARANTINED_BLOCKED",
    "ANDON_QUARANTINED",
)


@dataclass(frozen=True)
class WorkspaceTargetSpec(_DictMixin):
    """Typed workspace target specification for Forge conveyor validation."""

    workspace_id: str
    repo_slug: str
    repo_path: str
    track: str = "oss"
    isolation_mode: str = "worktree"
    ofs_manifest: str = "factory.yaml"
    local_only: bool = False
    federated_store: str = ""


def validate_workspace_target(
    target: WorkspaceTargetSpec | Mapping[str, Any],
) -> dict[str, Any]:
    """Validate a WorkspaceTargetSpec or mapping for Forge conveyor execution."""
    if isinstance(target, WorkspaceTargetSpec):
        spec = target
    elif isinstance(target, Mapping):
        spec = WorkspaceTargetSpec(
            workspace_id=str(target.get("workspace_id") or "").strip(),
            repo_slug=str(target.get("repo_slug") or "").strip(),
            repo_path=str(target.get("repo_path") or "").strip(),
            track=str(target.get("track") or "oss").strip(),
            isolation_mode=str(target.get("isolation_mode") or "worktree").strip(),
            ofs_manifest=str(target.get("ofs_manifest") or "factory.yaml").strip(),
            local_only=bool(target.get("local_only", False)),
            federated_store=str(target.get("federated_store") or "").strip(),
        )
    else:
        raise TypeError("target must be a WorkspaceTargetSpec or mapping")

    errors: list[str] = []
    if not spec.workspace_id.strip():
        errors.append("workspace_id must be non-empty.")
    if not spec.repo_slug.strip():
        errors.append("repo_slug must be non-empty.")
    if not spec.repo_path.strip():
        errors.append("repo_path must be non-empty.")
    elif ".." in Path(spec.repo_path).parts:
        errors.append("repo_path must not contain '..' traversal segments.")
    if spec.track not in FORGE_TRACKS:
        errors.append(f"track {spec.track!r} must be one of {FORGE_TRACKS}.")
    if spec.isolation_mode not in WORKSPACE_ISOLATION_MODES:
        errors.append(
            f"isolation_mode {spec.isolation_mode!r} must be one of {WORKSPACE_ISOLATION_MODES}."
        )
    if not spec.ofs_manifest.strip():
        errors.append("ofs_manifest must be non-empty.")
    elif ".." in Path(spec.ofs_manifest).parts:
        errors.append("ofs_manifest must not contain '..' traversal segments.")
    if spec.local_only and spec.federated_store.startswith(("http://", "https://")):
        errors.append("local_only workspace cannot use an HTTP federated_store.")

    return {
        "valid": len(errors) == 0,
        "errors": errors,
        "target": spec.to_dict(),
        "isolation_mode": spec.isolation_mode,
        "local_only": spec.local_only,
    }


def _stdlib_statefuzz_verify(
    states: tuple[str, ...],
    transitions: list[tuple[str, str]],
    initial_state: str,
) -> dict[str, Any]:
    """Pure-stdlib BFS fallback for FSM reachability verification."""
    state_set = {s.strip() for s in states if s.strip()}
    init_clean = initial_state.strip()
    errors: list[str] = []
    if init_clean not in state_set:
        errors.append(f"Initial state {init_clean!r} is not declared in states.")

    adj: dict[str, list[str]] = {s: [] for s in state_set}
    for src, dst in transitions:
        if src not in state_set or dst not in state_set:
            errors.append(f"Transition ({src!r} -> {dst!r}) references undeclared state.")
            continue
        adj[src].append(dst)

    reachable: set[str] = set()
    if init_clean in state_set:
        queue: deque[str] = deque([init_clean])
        reachable.add(init_clean)
        while queue:
            cur = queue.popleft()
            for nxt in adj.get(cur, []):
                if nxt not in reachable:
                    reachable.add(nxt)
                    queue.append(nxt)

    unreachable = sorted(state_set - reachable)
    dead_end_states = sorted(s for s in reachable if len(adj.get(s, [])) == 0)
    return {
        "backend": "stdlib",
        "sibling_version": None,
        "valid": len(errors) == 0 and len(unreachable) == 0,
        "initial_state": init_clean,
        "total_states": len(state_set),
        "reachable_states": sorted(reachable),
        "unreachable_states": unreachable,
        "dead_end_states": dead_end_states,
        "errors": errors,
    }


def verify_conveyor_fsm_statefuzz(*, force_fallback: bool = False) -> dict[str, Any]:
    """Verify both 7-stage ofs/v1 + andon_quarantine FSM and 14-state Forge Release Conveyor FSM."""
    ofs_transitions: list[tuple[str, str]] = [
        ("intake", "spec"),
        ("spec", "qloom-wave"),
        ("qloom-wave", "implement"),
        ("implement", "holdout-qa"),
        ("holdout-qa", "doc-publish"),
        ("doc-publish", "release"),
        ("intake", "andon_quarantine"),
        ("spec", "andon_quarantine"),
        ("qloom-wave", "andon_quarantine"),
        ("implement", "andon_quarantine"),
        ("holdout-qa", "andon_quarantine"),
        ("doc-publish", "andon_quarantine"),
    ]
    forge_transitions: list[tuple[str, str]] = [
        ("IDLE", "INTAKE_RESOLVED"),
        ("INTAKE_RESOLVED", "PACKET_SEALED"),
        ("PACKET_SEALED", "BUMP_PREPARED"),
        ("BUMP_PREPARED", "GATES_GREEN"),
        ("GATES_GREEN", "CRITIQUE_PASSED"),
        ("CRITIQUE_PASSED", "RC_STERILE_VERIFIED"),
        ("RC_STERILE_VERIFIED", "OS_SYNCED"),
        ("OS_SYNCED", "WAITING_HUMAN_TAGS_AND_PUSH"),
        ("WAITING_HUMAN_TAGS_AND_PUSH", "HISTORY_SCRUBBED"),
        ("WAITING_HUMAN_TAGS_AND_PUSH", "ORBIT_RELEASED"),
        ("WAITING_HUMAN_TAGS_AND_PUSH", "LOCAL_SEALED"),
        ("HISTORY_SCRUBBED", "ORBIT_RELEASED"),
        ("HISTORY_SCRUBBED", "LOCAL_SEALED"),
        ("INTAKE_RESOLVED", "QUARANTINED_BLOCKED"),
        ("BUMP_PREPARED", "ANDON_QUARANTINED"),
        ("GATES_GREEN", "ANDON_QUARANTINED"),
        ("CRITIQUE_PASSED", "ANDON_QUARANTINED"),
        ("RC_STERILE_VERIFIED", "ANDON_QUARANTINED"),
    ]

    bridge_fn: Any = None
    if not force_fallback:
        with contextlib.suppress(ImportError, AttributeError):
            from tqr.bridges.siblings import bridge_statefuzz_verify

            bridge_fn = bridge_statefuzz_verify

    if bridge_fn is not None:
        ofs_res = dict(bridge_fn(OFS_FSM_STATES, ofs_transitions, "intake", force_fallback=force_fallback))
        forge_res = dict(bridge_fn(FORGE_RELEASE_FSM_STATES, forge_transitions, "IDLE", force_fallback=force_fallback))
    else:
        ofs_res = _stdlib_statefuzz_verify(OFS_FSM_STATES, ofs_transitions, "intake")
        forge_res = _stdlib_statefuzz_verify(FORGE_RELEASE_FSM_STATES, forge_transitions, "IDLE")

    return {
        "valid": bool(ofs_res.get("valid")) and bool(forge_res.get("valid")),
        "ofs_conveyor_fsm": ofs_res,
        "forge_release_fsm": forge_res,
    }


__all__ = [
    "ADR_STATUSES",
    "DEFAULT_WIP_LIMITS",
    "FORGE_KANBAN_COLUMNS",
    "FORGE_RELEASE_FSM_STATES",
    "FORGE_TRACKS",
    "ISSUE_KINDS",
    "ISSUE_PRIORITIES",
    "MILESTONE_STATES",
    "OFS_FSM_STATES",
    "PR_STATUSES",
    "REVIEW_VERDICTS",
    "RISK_SIGNAL_CODES",
    "SEMANTIC_INTENT_GROUPS",
    "SEVERITIES",
    "UTRE_STATUSES",
    "WORKSPACE_ISOLATION_MODES",
    "AstSymbolDelta",
    "ForgeDatabase",
    "IssueRecord",
    "KanbanCardRecord",
    "MilestoneRecord",
    "PullRequestRecord",
    "RationaleCard",
    "ReleaseRecord",
    "RepoRecord",
    "ReviewReport",
    "RiskSignal",
    "WorkspaceTargetSpec",
    "build_mr_adr_envelope",
    "build_openlineage_event",
    "build_sros_envelope",
    "build_utre_envelope",
    "validate_workspace_target",
    "verify_conveyor_fsm_statefuzz",
]
