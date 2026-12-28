"""SQLite WAL Governance Store for Boards, Councils, Door-Type Inbox, Processes, OKRs, and Decimal Treasury."""

from __future__ import annotations

import contextlib
import hashlib
import json
import os
import sqlite3
import time
import uuid
from collections.abc import Iterator
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from typing import Any

from .job_catalog import JobSpec, PlaybookSpec, SipocContract

_MONEY_QUANT = Decimal("0.01")
VALID_DOOR_TYPES: frozenset[str] = frozenset({"ONE_WAY_DOOR", "TWO_WAY_DOOR"})
VALID_DECISIONS: frozenset[str] = frozenset({"approved", "deferred", "rejected"})


def _default_governance_db_path() -> Path:
    env_db = os.environ.get("TQR_ENTERPRISE_DB", "").strip()
    if env_db:
        return Path(env_db).expanduser()
    xdg_state = os.environ.get("XDG_STATE_HOME", "").strip()
    base = Path(xdg_state).expanduser() if xdg_state else (Path.home() / ".local" / "state")
    return base / "tqr" / "enterprise_governance.sqlite3"


def _to_decimal(val: Decimal | int | float | str) -> Decimal:
    if isinstance(val, Decimal):
        return val
    return Decimal(str(val))


_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS ent_boards (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    cadence TEXT NOT NULL DEFAULT 'weekly',
    door_policy TEXT NOT NULL DEFAULT 'two_way_fast_track',
    quorum INTEGER NOT NULL DEFAULT 2,
    status TEXT NOT NULL DEFAULT 'active',
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS ent_councils (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    veto_authority INTEGER NOT NULL DEFAULT 1,
    author_verifier_strict INTEGER NOT NULL DEFAULT 1,
    active_reviews INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'ready',
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS ent_inbox (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    council_id TEXT NOT NULL DEFAULT 'security-council',
    door_type TEXT NOT NULL DEFAULT 'TWO_WAY_DOOR',
    state TEXT NOT NULL DEFAULT 'pending',
    author TEXT NOT NULL DEFAULT '',
    verifier TEXT NOT NULL DEFAULT '',
    decision TEXT NOT NULL DEFAULT '',
    requires_human_approval INTEGER NOT NULL DEFAULT 0,
    receipt_sha256 TEXT NOT NULL DEFAULT '',
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS ent_processes (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    owner_role TEXT NOT NULL DEFAULT 'corp-pmo-director',
    stage TEXT NOT NULL DEFAULT 'active',
    cadence TEXT NOT NULL DEFAULT 'weekly',
    sla_hours INTEGER NOT NULL DEFAULT 24,
    status TEXT NOT NULL DEFAULT 'active',
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS ent_okrs (
    id TEXT PRIMARY KEY,
    objective TEXT NOT NULL,
    owner_role TEXT NOT NULL DEFAULT 'corp-ceo',
    quarter TEXT NOT NULL DEFAULT '2027-Q1',
    progress_pct INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'on_track',
    key_results_json TEXT NOT NULL DEFAULT '[]',
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS ent_treasury_ledger (
    id TEXT PRIMARY KEY,
    account TEXT NOT NULL,
    entry_type TEXT NOT NULL,
    amount_decimal TEXT NOT NULL,
    currency TEXT NOT NULL DEFAULT 'USD',
    description TEXT NOT NULL DEFAULT '',
    actor TEXT NOT NULL DEFAULT '',
    created_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS ent_jobs (
    job_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    outcome TEXT NOT NULL,
    automation_tier TEXT NOT NULL DEFAULT 'type_ii_supervised',
    work_horizon TEXT NOT NULL DEFAULT 'established',
    playbook_id TEXT NOT NULL DEFAULT '',
    depends_on_json TEXT NOT NULL DEFAULT '[]',
    boundary_justifications_json TEXT NOT NULL DEFAULT '[]',
    proposed_role_chain_json TEXT NOT NULL DEFAULT '[]',
    door_type TEXT NOT NULL DEFAULT 'TWO_WAY_DOOR',
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL
);

CREATE TABLE IF NOT EXISTS ent_playbooks (
    playbook_id TEXT PRIMARY KEY,
    job_id TEXT NOT NULL,
    title TEXT NOT NULL,
    outcome TEXT NOT NULL,
    success_criteria_json TEXT NOT NULL DEFAULT '[]',
    sipoc_json TEXT NOT NULL DEFAULT '{}',
    required_skills_json TEXT NOT NULL DEFAULT '[]',
    permitted_tools_json TEXT NOT NULL DEFAULT '[]',
    decision_rules_json TEXT NOT NULL DEFAULT '[]',
    exception_handling_json TEXT NOT NULL DEFAULT '[]',
    permission_boundary_role TEXT NOT NULL DEFAULT '',
    required_approvals_json TEXT NOT NULL DEFAULT '[]',
    escalation_conditions_json TEXT NOT NULL DEFAULT '[]',
    output_format TEXT NOT NULL DEFAULT '',
    validation_tests_json TEXT NOT NULL DEFAULT '[]',
    accountable_owner TEXT NOT NULL DEFAULT '',
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL
);
"""


def _row_to_job(row: sqlite3.Row) -> dict[str, Any]:
    d = dict(row)
    d["depends_on"] = json.loads(d.pop("depends_on_json"))
    d["boundary_justifications"] = json.loads(d.pop("boundary_justifications_json"))
    d["proposed_role_chain"] = json.loads(d.pop("proposed_role_chain_json"))
    return d


def _row_to_playbook(row: sqlite3.Row) -> dict[str, Any]:
    d = dict(row)
    d["success_criteria"] = json.loads(d.pop("success_criteria_json"))
    d["sipoc"] = json.loads(d.pop("sipoc_json"))
    d["required_skills"] = json.loads(d.pop("required_skills_json"))
    d["permitted_tools"] = json.loads(d.pop("permitted_tools_json"))
    d["decision_rules"] = json.loads(d.pop("decision_rules_json"))
    d["exception_handling"] = json.loads(d.pop("exception_handling_json"))
    d["required_approvals"] = json.loads(d.pop("required_approvals_json"))
    d["escalation_conditions"] = json.loads(d.pop("escalation_conditions_json"))
    d["validation_tests"] = json.loads(d.pop("validation_tests_json"))
    return d


class GovernanceStore:
    """SQLite WAL persistence for enterprise governance boards, councils, inbox, processes, OKRs, and Decimal ledger."""

    def __init__(self, db_path: Path | str | None = None) -> None:
        self.db_path = Path(db_path).expanduser() if db_path is not None else _default_governance_db_path()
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

    # --- Boards CRUD ---
    def upsert_board(
        self,
        board_id: str,
        title: str,
        *,
        cadence: str = "weekly",
        door_policy: str = "two_way_fast_track",
        quorum: int = 2,
        status: str = "active",
    ) -> dict[str, Any]:
        now = time.time()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO ent_boards (id, title, cadence, door_policy, quorum, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    title = excluded.title,
                    cadence = excluded.cadence,
                    door_policy = excluded.door_policy,
                    quorum = excluded.quorum,
                    status = excluded.status,
                    updated_at = excluded.updated_at
                """,
                (board_id, title.strip(), cadence, door_policy, int(quorum), status, now, now),
            )
            row = conn.execute("SELECT * FROM ent_boards WHERE id = ?", (board_id,)).fetchone()
            return dict(row)

    def list_boards(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM ent_boards ORDER BY created_at ASC, id ASC").fetchall()
            return [dict(r) for r in rows]

    def delete_board(self, board_id: str) -> bool:
        with self._connect() as conn:
            return conn.execute("DELETE FROM ent_boards WHERE id = ?", (board_id,)).rowcount > 0

    # --- Councils CRUD ---
    def upsert_council(
        self,
        council_id: str,
        title: str,
        *,
        veto_authority: bool = True,
        author_verifier_strict: bool = True,
        active_reviews: int = 0,
        status: str = "ready",
    ) -> dict[str, Any]:
        now = time.time()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO ent_councils (
                    id, title, veto_authority, author_verifier_strict, active_reviews, status, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    title = excluded.title,
                    veto_authority = excluded.veto_authority,
                    author_verifier_strict = excluded.author_verifier_strict,
                    active_reviews = excluded.active_reviews,
                    status = excluded.status,
                    updated_at = excluded.updated_at
                """,
                (council_id, title.strip(), 1 if veto_authority else 0, 1 if author_verifier_strict else 0, int(active_reviews), status, now, now),
            )
            row = conn.execute("SELECT * FROM ent_councils WHERE id = ?", (council_id,)).fetchone()
            out = dict(row)
            out["veto_authority"] = bool(out["veto_authority"])
            out["author_verifier_strict"] = bool(out["author_verifier_strict"])
            return out

    def list_councils(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM ent_councils ORDER BY created_at ASC, id ASC").fetchall()
            out: list[dict[str, Any]] = []
            for r in rows:
                d = dict(r)
                d["veto_authority"] = bool(d["veto_authority"])
                d["author_verifier_strict"] = bool(d["author_verifier_strict"])
                out.append(d)
            return out

    # --- Door-Type Inbox CRUD (author != verifier enforced) ---
    def create_inbox_item(
        self,
        title: str,
        *,
        item_id: str | None = None,
        council_id: str = "security-council",
        door_type: str = "TWO_WAY_DOOR",
        author: str = "agent:builder",
    ) -> dict[str, Any]:
        norm_door = door_type.strip().upper()
        if norm_door not in VALID_DOOR_TYPES:
            raise ValueError(f"Invalid door_type {door_type!r}; expected {sorted(VALID_DOOR_TYPES)}")
        if not author.strip():
            raise ValueError("author must be non-empty")
        now = time.time()
        iid = item_id or f"gov-inbox-{uuid.uuid4().hex[:8]}"
        req_human = 1 if norm_door == "ONE_WAY_DOOR" else 0
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO ent_inbox (
                    id, title, council_id, door_type, state, author, verifier, decision,
                    requires_human_approval, receipt_sha256, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, 'pending', ?, '', '', ?, '', ?, ?)
                """,
                (iid, title.strip(), council_id, norm_door, author.strip(), req_human, now, now),
            )
            row = conn.execute("SELECT * FROM ent_inbox WHERE id = ?", (iid,)).fetchone()
            d = dict(row)
            d["requires_human_approval"] = bool(d["requires_human_approval"])
            return d

    def resolve_inbox_item(
        self,
        item_id: str,
        *,
        verifier: str,
        decision: str,
        human_approved: bool = False,
    ) -> dict[str, Any]:
        clean_verifier = verifier.strip()
        clean_decision = decision.strip().lower()
        if not clean_verifier:
            raise ValueError("verifier must be non-empty")
        if clean_decision not in VALID_DECISIONS:
            raise ValueError(f"Invalid decision {decision!r}; expected {sorted(VALID_DECISIONS)}")
        now = time.time()
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM ent_inbox WHERE id = ?", (item_id,)).fetchone()
            if row is None:
                raise KeyError(f"Unknown inbox item: {item_id!r}")
            author = str(row["author"]).strip()
            if author and author.casefold() == clean_verifier.casefold():
                raise ValueError(f"author != verifier violated: {author!r} cannot self-verify {item_id!r}")
            if str(row["door_type"]) == "ONE_WAY_DOOR" and clean_decision == "approved" and not human_approved:
                raise ValueError("ONE_WAY_DOOR approval requires explicit human_approved=True")
            receipt = hashlib.sha256(
                json.dumps({"id": item_id, "author": author, "verifier": clean_verifier, "decision": clean_decision, "at": now}, sort_keys=True).encode("utf-8")
            ).hexdigest()
            conn.execute(
                """
                UPDATE ent_inbox
                SET state = ?, verifier = ?, decision = ?, receipt_sha256 = ?, updated_at = ?
                WHERE id = ?
                """,
                (clean_decision, clean_verifier, clean_decision, receipt, now, item_id),
            )
            updated = conn.execute("SELECT * FROM ent_inbox WHERE id = ?", (item_id,)).fetchone()
            d = dict(updated)
            d["requires_human_approval"] = bool(d["requires_human_approval"])
            return d

    def list_inbox_items(self, *, state: str | None = None) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM ent_inbox WHERE (? IS NULL OR state = ?) ORDER BY created_at DESC, id ASC",
                (state, state),
            ).fetchall()
            out: list[dict[str, Any]] = []
            for r in rows:
                d = dict(r)
                d["requires_human_approval"] = bool(d["requires_human_approval"])
                out.append(d)
            return out

    # --- Operational Processes CRUD ---
    def upsert_process(
        self,
        process_id: str,
        name: str,
        *,
        owner_role: str = "corp-pmo-director",
        stage: str = "active",
        cadence: str = "weekly",
        sla_hours: int = 24,
        status: str = "active",
    ) -> dict[str, Any]:
        now = time.time()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO ent_processes (id, name, owner_role, stage, cadence, sla_hours, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    name = excluded.name,
                    owner_role = excluded.owner_role,
                    stage = excluded.stage,
                    cadence = excluded.cadence,
                    sla_hours = excluded.sla_hours,
                    status = excluded.status,
                    updated_at = excluded.updated_at
                """,
                (process_id, name.strip(), owner_role, stage, cadence, int(sla_hours), status, now, now),
            )
            row = conn.execute("SELECT * FROM ent_processes WHERE id = ?", (process_id,)).fetchone()
            return dict(row)

    def list_processes(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM ent_processes ORDER BY created_at ASC, id ASC").fetchall()
            return [dict(r) for r in rows]

    # --- OKRs CRUD ---
    def upsert_okr(
        self,
        okr_id: str,
        objective: str,
        *,
        owner_role: str = "corp-ceo",
        quarter: str = "2027-Q1",
        progress_pct: int = 0,
        status: str = "on_track",
        key_results: list[str] | None = None,
    ) -> dict[str, Any]:
        now = time.time()
        pct = max(0, min(100, int(progress_pct)))
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO ent_okrs (id, objective, owner_role, quarter, progress_pct, status, key_results_json, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    objective = excluded.objective,
                    owner_role = excluded.owner_role,
                    quarter = excluded.quarter,
                    progress_pct = excluded.progress_pct,
                    status = excluded.status,
                    key_results_json = excluded.key_results_json,
                    updated_at = excluded.updated_at
                """,
                (okr_id, objective.strip(), owner_role, quarter, pct, status, json.dumps(key_results or []), now, now),
            )
            row = conn.execute("SELECT * FROM ent_okrs WHERE id = ?", (okr_id,)).fetchone()
            d = dict(row)
            d["key_results"] = json.loads(d.pop("key_results_json"))
            return d

    def list_okrs(self) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM ent_okrs ORDER BY quarter ASC, id ASC").fetchall()
            out: list[dict[str, Any]] = []
            for r in rows:
                d = dict(r)
                d["key_results"] = json.loads(d.pop("key_results_json"))
                out.append(d)
            return out

    # --- Exact-Decimal Merit / Treasury Ledger ---
    def record_ledger_entry(
        self,
        account: str,
        entry_type: str,
        amount: Decimal | int | float | str,
        *,
        currency: str = "USD",
        description: str = "",
        actor: str = "system",
    ) -> dict[str, Any]:
        norm_type = entry_type.strip().lower()
        if norm_type not in {"credit", "debit", "merit"}:
            raise ValueError(f"Invalid entry_type {entry_type!r}; expected credit, debit, or merit")
        dec_amt = _to_decimal(amount).quantize(_MONEY_QUANT, rounding=ROUND_HALF_UP)
        if dec_amt < Decimal("0.00"):
            raise ValueError("amount must be >= 0.00")
        now = time.time()
        entry_id = f"led_{uuid.uuid4().hex[:12]}"
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO ent_treasury_ledger (id, account, entry_type, amount_decimal, currency, description, actor, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (entry_id, account.strip(), norm_type, str(dec_amt), currency.upper(), description, actor, now),
            )
            row = conn.execute("SELECT * FROM ent_treasury_ledger WHERE id = ?", (entry_id,)).fetchone()
            return dict(row)

    def get_treasury_summary(self, *, account: str | None = None) -> dict[str, Any]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM ent_treasury_ledger WHERE (? IS NULL OR account = ?) ORDER BY created_at ASC, id ASC",
                (account, account),
            ).fetchall()
        credits = Decimal("0.00")
        debits = Decimal("0.00")
        merit_total = Decimal("0.00")
        entries: list[dict[str, Any]] = []
        for r in rows:
            d = dict(r)
            amt = Decimal(str(d["amount_decimal"]))
            etype = str(d["entry_type"])
            if etype == "credit":
                credits += amt
            elif etype == "debit":
                debits += amt
            elif etype == "merit":
                merit_total += amt
            entries.append(d)
        net_balance = (credits - debits).quantize(_MONEY_QUANT, rounding=ROUND_HALF_UP)
        return {
            "account": account or "all",
            "credits_decimal": str(credits.quantize(_MONEY_QUANT, rounding=ROUND_HALF_UP)),
            "debits_decimal": str(debits.quantize(_MONEY_QUANT, rounding=ROUND_HALF_UP)),
            "net_balance_decimal": str(net_balance),
            "merit_decimal": str(merit_total.quantize(_MONEY_QUANT, rounding=ROUND_HALF_UP)),
            "entry_count": len(entries),
            "entries": entries,
        }

    # --- Outcome-First Job Catalog CRUD ---
    def upsert_job(
        self,
        job_id: str,
        title: str,
        outcome: str,
        *,
        automation_tier: str = "type_ii_supervised",
        work_horizon: str = "established",
        playbook_id: str = "",
        depends_on: list[str] | None = None,
        boundary_justifications: list[str] | None = None,
        proposed_role_chain: list[str] | None = None,
        door_type: str = "TWO_WAY_DOOR",
    ) -> dict[str, Any]:
        spec = JobSpec.from_dict(
            {
                "job_id": job_id,
                "title": title,
                "outcome": outcome,
                "automation_tier": automation_tier,
                "work_horizon": work_horizon,
                "playbook_id": playbook_id,
                "depends_on": depends_on or [],
                "boundary_justifications": boundary_justifications or [],
                "proposed_role_chain": proposed_role_chain or [],
                "door_type": door_type,
            }
        )
        if not spec.job_id or not spec.title or not spec.outcome:
            raise ValueError("job_id, title, and outcome must be non-empty")
        now = time.time()
        serialized = spec.to_dict()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO ent_jobs (
                    job_id, title, outcome, automation_tier, work_horizon, playbook_id,
                    depends_on_json, boundary_justifications_json, proposed_role_chain_json,
                    door_type, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(job_id) DO UPDATE SET
                    title = excluded.title,
                    outcome = excluded.outcome,
                    automation_tier = excluded.automation_tier,
                    work_horizon = excluded.work_horizon,
                    playbook_id = excluded.playbook_id,
                    depends_on_json = excluded.depends_on_json,
                    boundary_justifications_json = excluded.boundary_justifications_json,
                    proposed_role_chain_json = excluded.proposed_role_chain_json,
                    door_type = excluded.door_type,
                    updated_at = excluded.updated_at
                """,
                (
                    spec.job_id,
                    spec.title,
                    spec.outcome,
                    serialized["automation_tier"],
                    serialized["work_horizon"],
                    spec.playbook_id,
                    json.dumps(serialized["depends_on"]),
                    json.dumps(serialized["boundary_justifications"]),
                    json.dumps(serialized["proposed_role_chain"]),
                    spec.door_type,
                    now,
                    now,
                ),
            )
            row = conn.execute("SELECT * FROM ent_jobs WHERE job_id = ?", (spec.job_id,)).fetchone()
            return _row_to_job(row)

    def get_job(self, job_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM ent_jobs WHERE job_id = ?", (job_id.strip(),)
            ).fetchone()
            return _row_to_job(row) if row is not None else None

    def list_jobs(
        self,
        *,
        automation_tier: str | None = None,
        work_horizon: str | None = None,
    ) -> list[dict[str, Any]]:
        tier_val = automation_tier.strip().lower() if automation_tier else None
        horizon_val = work_horizon.strip().lower() if work_horizon else None
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM ent_jobs
                WHERE (? IS NULL OR automation_tier = ?)
                  AND (? IS NULL OR work_horizon = ?)
                ORDER BY created_at ASC, job_id ASC
                """,
                (tier_val, tier_val, horizon_val, horizon_val),
            ).fetchall()
            return [_row_to_job(r) for r in rows]

    def delete_job(self, job_id: str) -> bool:
        with self._connect() as conn:
            return (
                conn.execute("DELETE FROM ent_jobs WHERE job_id = ?", (job_id.strip(),)).rowcount > 0
            )

    # --- SIPOC Playbooks CRUD ---
    def upsert_playbook(
        self,
        playbook_id: str,
        job_id: str,
        title: str,
        outcome: str,
        *,
        success_criteria: list[str] | None = None,
        sipoc: dict[str, Any] | SipocContract | None = None,
        required_skills: list[str] | None = None,
        permitted_tools: list[str] | None = None,
        decision_rules: list[str] | None = None,
        exception_handling: list[str] | None = None,
        permission_boundary_role: str = "",
        required_approvals: list[str] | None = None,
        escalation_conditions: list[str] | None = None,
        output_format: str = "",
        validation_tests: list[str] | None = None,
        accountable_owner: str = "",
    ) -> dict[str, Any]:
        spec = PlaybookSpec(
            playbook_id=playbook_id,
            job_id=job_id,
            title=title,
            outcome=outcome,
            success_criteria=success_criteria or [],
            sipoc=(
                sipoc
                if isinstance(sipoc, SipocContract)
                else SipocContract.from_dict(sipoc or {})
            ),
            required_skills=required_skills or [],
            permitted_tools=permitted_tools or [],
            decision_rules=decision_rules or [],
            exception_handling=exception_handling or [],
            permission_boundary_role=permission_boundary_role,
            required_approvals=required_approvals or [],
            escalation_conditions=escalation_conditions or [],
            output_format=output_format,
            validation_tests=validation_tests or [],
            accountable_owner=accountable_owner,
        )
        if not spec.playbook_id or not spec.job_id or not spec.title or not spec.outcome:
            raise ValueError("playbook_id, job_id, title, and outcome must be non-empty")
        now = time.time()
        serialized = spec.to_dict()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO ent_playbooks (
                    playbook_id, job_id, title, outcome, success_criteria_json, sipoc_json,
                    required_skills_json, permitted_tools_json, decision_rules_json,
                    exception_handling_json, permission_boundary_role, required_approvals_json,
                    escalation_conditions_json, output_format, validation_tests_json,
                    accountable_owner, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(playbook_id) DO UPDATE SET
                    job_id = excluded.job_id,
                    title = excluded.title,
                    outcome = excluded.outcome,
                    success_criteria_json = excluded.success_criteria_json,
                    sipoc_json = excluded.sipoc_json,
                    required_skills_json = excluded.required_skills_json,
                    permitted_tools_json = excluded.permitted_tools_json,
                    decision_rules_json = excluded.decision_rules_json,
                    exception_handling_json = excluded.exception_handling_json,
                    permission_boundary_role = excluded.permission_boundary_role,
                    required_approvals_json = excluded.required_approvals_json,
                    escalation_conditions_json = excluded.escalation_conditions_json,
                    output_format = excluded.output_format,
                    validation_tests_json = excluded.validation_tests_json,
                    accountable_owner = excluded.accountable_owner,
                    updated_at = excluded.updated_at
                """,
                (
                    spec.playbook_id,
                    spec.job_id,
                    spec.title,
                    spec.outcome,
                    json.dumps(serialized["success_criteria"]),
                    json.dumps(serialized["sipoc"]),
                    json.dumps(serialized["required_skills"]),
                    json.dumps(serialized["permitted_tools"]),
                    json.dumps(serialized["decision_rules"]),
                    json.dumps(serialized["exception_handling"]),
                    spec.permission_boundary_role,
                    json.dumps(serialized["required_approvals"]),
                    json.dumps(serialized["escalation_conditions"]),
                    spec.output_format,
                    json.dumps(serialized["validation_tests"]),
                    spec.accountable_owner,
                    now,
                    now,
                ),
            )
            row = conn.execute(
                "SELECT * FROM ent_playbooks WHERE playbook_id = ?", (spec.playbook_id,)
            ).fetchone()
            return _row_to_playbook(row)

    def get_playbook(self, playbook_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM ent_playbooks WHERE playbook_id = ?", (playbook_id.strip(),)
            ).fetchone()
            return _row_to_playbook(row) if row is not None else None

    def list_playbooks(self, *, job_id: str | None = None) -> list[dict[str, Any]]:
        job_val = job_id.strip() if job_id else None
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM ent_playbooks
                WHERE (? IS NULL OR job_id = ?)
                ORDER BY created_at ASC, playbook_id ASC
                """,
                (job_val, job_val),
            ).fetchall()
            return [_row_to_playbook(r) for r in rows]

    def delete_playbook(self, playbook_id: str) -> bool:
        with self._connect() as conn:
            return (
                conn.execute(
                    "DELETE FROM ent_playbooks WHERE playbook_id = ?", (playbook_id.strip(),)
                ).rowcount
                > 0
            )


__all__ = [
    "VALID_DECISIONS",
    "VALID_DOOR_TYPES",
    "GovernanceStore",
]
