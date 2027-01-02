"""Self-contained harness-pack/v1.1 plugin for optional enterprise board governance."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING, Any, TypeVar

from .agents_catalog import ENTERPRISE_AGENT_PATHS, ENTERPRISE_AGENTS

_F = TypeVar("_F", bound=Callable[..., Any])
_HOOKIMPL_ATTR = "_harness_pack_v1_impl"

if TYPE_CHECKING:

    def hookimpl(function: _F) -> _F: ...
else:
    try:
        from tqr.sdk import hookimpl
    except ImportError:

        def hookimpl(function: _F) -> _F:
            setattr(function, _HOOKIMPL_ATTR, {})
            return function


BATTERY_NAME = "battery-enterprise-hub"
PACK_NAME = BATTERY_NAME
BATTERY_VERSION = "2.6.0"
PACK_PROTOCOL = "harness-pack/v1.1"
MAX_HOOK_CHARS = 8000
FACTORY_STAGES: tuple[str, ...] = (
    "intake",
    "spec",
    "qloom-wave",
    "implement",
    "holdout-qa",
    "doc-publish",
    "release",
)
VIEW_ID = "pack-enterprise-hub-board"
VIEW_ROUTE = "#view=pack-enterprise-hub-board"
VIEW_ENDPOINT = "/api/v1/packs/battery-enterprise-hub/status"
WORKFORCE_VIEW_ID = "pack-enterprise-workforce-hub"
WORKFORCE_VIEW_ROUTE = "#view=pack-enterprise-workforce-hub"
WORKFORCE_VIEW_ENDPOINT = "/api/v1/packs/battery-enterprise-hub/workforce"
VALID_DECISIONS: frozenset[str] = frozenset({"approved", "deferred", "rejected"})
WORKFORCE_PODS_COUNT = 6
WORKFORCE_AGENT_CAPACITY = 156


def default_workforce_pods_snapshot() -> dict[str, Any]:
    """Return the deterministic 6-Pod 156-Agent Enterprise Workforce Hub topology."""
    pods: list[dict[str, Any]] = [
        {
            "pod_id": "pod-01-executive-strategy",
            "name": "Executive & Strategy Pod",
            "agent_slots": 26,
            "lead_role": "corp-ceo",
            "veto_authority": True,
            "max_span_of_control": 7,
            "guilds": ["c-suite", "vp-leadership", "governance"],
            "kanban_lane": "intake",
        },
        {
            "pod_id": "pod-02-platform-engineering",
            "name": "Platform & Systems Engineering Pod",
            "agent_slots": 26,
            "lead_role": "corp-cto",
            "veto_authority": False,
            "max_span_of_control": 7,
            "guilds": ["engineering", "data-ai"],
            "kanban_lane": "implement",
        },
        {
            "pod_id": "pod-03-quality-holdout-qa",
            "name": "Quality & Independent Verification Pod",
            "agent_slots": 26,
            "lead_role": "corp-qa-director",
            "veto_authority": True,
            "max_span_of_control": 7,
            "guilds": ["qa-reliability"],
            "kanban_lane": "holdout-qa",
        },
        {
            "pod_id": "pod-04-security-firewall",
            "name": "Security, Legal & Firewall Pod",
            "agent_slots": 26,
            "lead_role": "corp-ciso",
            "veto_authority": True,
            "max_span_of_control": 7,
            "guilds": ["security", "legal", "finance-treasury"],
            "kanban_lane": "veto-gate",
        },
        {
            "pod_id": "pod-05-knowledge-eloquence",
            "name": "Knowledge, Design & Eloquence Pod",
            "agent_slots": 26,
            "lead_role": "corp-vp-knowledge-docs",
            "veto_authority": False,
            "max_span_of_control": 7,
            "guilds": ["design-bureau", "guilds"],
            "kanban_lane": "doc-publish",
        },
        {
            "pod_id": "pod-06-delivery-pmo-flow",
            "name": "Delivery, Conveyor & PMO Flow Pod",
            "agent_slots": 26,
            "lead_role": "corp-pmo-director",
            "veto_authority": False,
            "max_span_of_control": 7,
            "guilds": ["pmo"],
            "kanban_lane": "release",
        },
    ]
    return {
        "battery": BATTERY_NAME,
        "pack": PACK_NAME,
        "version": BATTERY_VERSION,
        "status": "ok",
        "total_pods": len(pods),
        "total_agent_capacity": sum(int(p["agent_slots"]) for p in pods),
        "bundled_personas_count": len(ENTERPRISE_AGENTS),
        "max_span_of_control": 7,
        "author_verifier_enforced": True,
        "pods": pods,
    }


def default_governance_snapshot() -> dict[str, list[dict[str, Any]]]:
    """Build deterministic domain-neutral board, council, and inbox governance state."""
    boards: list[dict[str, Any]] = [
        {
            "id": "architecture-board",
            "title": "Architecture Governance Board",
            "cadence": "weekly",
            "door_policy": "two_way_fast_track",
            "quorum": 3,
            "status": "active",
        },
        {
            "id": "release-board",
            "title": "Release Readiness Board",
            "cadence": "per-release",
            "door_policy": "one_way_human_gate",
            "quorum": 2,
            "status": "active",
        },
    ]

    councils: list[dict[str, Any]] = [
        {
            "id": "security-council",
            "title": "Security & Publication Firewall Council",
            "veto_authority": True,
            "author_verifier_strict": True,
            "active_reviews": 1,
            "status": "ready",
        },
        {
            "id": "quality-council",
            "title": "Quality & Conformance Council",
            "veto_authority": True,
            "author_verifier_strict": True,
            "active_reviews": 1,
            "status": "ready",
        },
    ]

    inbox: list[dict[str, Any]] = [
        {
            "id": "gov-inbox-001",
            "title": "Verify harness-pack/v1 allowlist before public tag",
            "council_id": "security-council",
            "door_type": "ONE_WAY_DOOR",
            "state": "pending",
            "requires_human_approval": True,
        },
        {
            "id": "gov-inbox-002",
            "title": "Review PackRegistry discovery latency telemetry",
            "council_id": "quality-council",
            "door_type": "TWO_WAY_DOOR",
            "state": "open",
            "requires_human_approval": False,
        },
    ]

    return {
        "boards": boards,
        "councils": councils,
        "inbox": inbox,
    }


def validate_council_signoff(
    author: str,
    verifier: str,
    decision: str,
) -> dict[str, Any]:
    """Enforce strict author != verifier separation on council approval sign-offs."""
    errors: list[str] = []
    clean_author = author.strip()
    clean_verifier = verifier.strip()
    clean_decision = decision.strip().lower()

    if not clean_author:
        errors.append("author identifier must be non-empty.")
    if not clean_verifier:
        errors.append("verifier identifier must be non-empty.")
    if clean_author and clean_verifier and clean_author.casefold() == clean_verifier.casefold():
        errors.append(
            f"author != verifier violated: {clean_author!r} cannot self-approve a council review."
        )
    if clean_decision not in VALID_DECISIONS:
        errors.append(
            f"Unsupported council decision {decision!r}; expected one of {sorted(VALID_DECISIONS)}."
        )

    return {
        "valid": len(errors) == 0,
        "author": clean_author,
        "verifier": clean_verifier,
        "decision": clean_decision,
        "errors": errors,
    }


def build_enterprise_hub_status(section: str = "all") -> dict[str, Any]:
    """Assemble enterprise governance status and optional filtered collections."""
    from .job_catalog import default_job_catalog_snapshot

    snapshot = default_governance_snapshot()
    job_snapshot = default_job_catalog_snapshot()
    boards = snapshot["boards"]
    councils = snapshot["councils"]
    inbox = snapshot["inbox"]
    pending_count = sum(1 for item in inbox if item.get("state") == "pending")

    base: dict[str, Any] = {
        "battery": BATTERY_NAME,
        "version": BATTERY_VERSION,
        "status": "ok",
        "view_id": VIEW_ID,
        "route": VIEW_ROUTE,
        "endpoint": VIEW_ENDPOINT,
        "author_verifier_enforced": True,
        "boards_count": len(boards),
        "councils_count": len(councils),
        "inbox_total": len(inbox),
        "inbox_pending": pending_count,
        "jobs_catalog_count": len(job_snapshot["jobs"]),
        "playbooks_count": len(job_snapshot["playbooks"]),
        "workforce_pods": WORKFORCE_PODS_COUNT,
        "workforce_agent_capacity": WORKFORCE_AGENT_CAPACITY,
        "bundled_personas_count": len(ENTERPRISE_AGENTS),
    }

    cleaned = section.strip().lower()
    if cleaned == "boards":
        base["boards"] = boards
    elif cleaned == "councils":
        base["councils"] = councils
    elif cleaned == "inbox":
        base["inbox"] = inbox
    else:
        base["boards"] = boards
        base["councils"] = councils
        base["inbox"] = inbox
    return base


class EnterpriseHubBatteryPlugin:
    """HarnessPack v1.1 starter battery extending enterprise board governance."""

    name = BATTERY_NAME
    version = BATTERY_VERSION
    tier = "battery"
    pack_protocol = PACK_PROTOCOL
    private_quarantined = False
    allow_public_release = True

    def _tool_status(self, arguments: dict[str, Any]) -> dict[str, Any]:
        section = str(arguments.get("section") or "all")
        return build_enterprise_hub_status(section=section)

    def _gov_org_chart(self, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
        from .org_and_fsm import get_org_chart

        chart = get_org_chart()
        return {
            "status": "ok",
            "action": action,
            "total_roles": chart["total_roles"],
            "ai_agent_capacity": chart["ai_agent_capacity"],
            "span_limit": chart["span_limit"],
        }

    def _gov_compose_pod(self, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
        from .org_and_fsm import compose_enterprise_topology

        pod = compose_enterprise_topology(
            mission=str(arguments.get("mission") or "Enterprise Pod"),
            operating_model=str(arguments.get("operating_model") or "open_core_oss"),
            risk_regime=str(arguments.get("risk_regime") or "standard_two_way"),
            scale_mode=str(arguments.get("scale_mode") or "startup_pod"),
            headcount=arguments.get("headcount"),
        )
        return {"status": "ok", "action": action, "pod": pod.to_dict()}

    def _gov_fsm_verify(self, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
        from .org_and_fsm import verify_7_org_fsm_laws, verify_org_fsm_resilience

        laws, errs = verify_7_org_fsm_laws(str(arguments.get("risk_regime") or "standard_two_way"))
        res = verify_org_fsm_resilience(
            trials=int(arguments.get("trials", 50)),
            seed=int(arguments.get("seed", 42)),
        )
        return {"status": "ok", "action": action, "laws": laws, "errors": errs, "resilience": res}

    def _gov_approve(self, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
        from .org_and_fsm import evaluate_approval_request

        rec = evaluate_approval_request(
            scope=str(arguments.get("scope") or "general"),
            door_type=str(arguments.get("door_type") or "TWO_WAY_DOOR"),
            requester=str(arguments.get("requester") or "swarm-worker"),
            summary=str(arguments.get("summary") or ""),
            command=arguments.get("command"),
            bypass_host_sandbox=bool(arguments.get("bypass_host_sandbox", False)),
        )
        return {"status": "ok", "action": action, "receipt": rec.to_dict()}

    def _gov_create_inbox(self, store: Any, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
        item = store.create_inbox_item(
            str(arguments.get("title") or "Governance Item"),
            item_id=arguments.get("item_id"),
            council_id=str(arguments.get("council_id") or "security-council"),
            door_type=str(arguments.get("door_type") or "TWO_WAY_DOOR"),
            author=str(arguments.get("author") or "agent:builder"),
        )
        return {"status": "ok", "action": action, "item": item}

    def _gov_resolve_inbox(self, store: Any, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
        item = store.resolve_inbox_item(
            str(arguments.get("item_id") or ""),
            verifier=str(arguments.get("verifier") or ""),
            decision=str(arguments.get("decision") or "approved"),
            human_approved=bool(arguments.get("human_approved", False)),
        )
        return {"status": "ok", "action": action, "item": item}

    def _gov_list_inbox(self, store: Any, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
        items = store.list_inbox_items(state=arguments.get("state"))
        return {"status": "ok", "action": action, "total": len(items), "items": items}

    def _gov_upsert_okr(self, store: Any, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
        okr = store.upsert_okr(
            str(arguments.get("okr_id") or "okr-1"),
            str(arguments.get("objective") or "Ship v2.3"),
            progress_pct=int(arguments.get("progress_pct", 0)),
        )
        return {"status": "ok", "action": action, "okr": okr}

    def _gov_record_ledger(self, store: Any, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
        entry = store.record_ledger_entry(
            str(arguments.get("account") or "treasury"),
            str(arguments.get("entry_type") or "credit"),
            arguments.get("amount", "0.00"),
            description=str(arguments.get("description") or ""),
            actor=str(arguments.get("actor") or "system"),
        )
        return {"status": "ok", "action": action, "entry": entry, "summary": store.get_treasury_summary()}

    def _gov_treasury_summary(self, store: Any, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
        return {"status": "ok", "action": action, **store.get_treasury_summary(account=arguments.get("account"))}

    def _gov_upsert_job(self, store: Any, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
        raw_job = arguments.get("job")
        raw: dict[str, Any] = raw_job if isinstance(raw_job, dict) else arguments
        job = store.upsert_job(
            str(raw.get("job_id") or ""),
            str(raw.get("title") or ""),
            str(raw.get("outcome") or ""),
            automation_tier=str(raw.get("automation_tier") or "type_ii_supervised"),
            work_horizon=str(raw.get("work_horizon") or "established"),
            playbook_id=str(raw.get("playbook_id") or ""),
            depends_on=raw.get("depends_on"),
            boundary_justifications=raw.get("boundary_justifications"),
            proposed_role_chain=raw.get("proposed_role_chain"),
            door_type=str(raw.get("door_type") or "TWO_WAY_DOOR"),
        )
        return {"status": "ok", "action": action, "job": job}

    def _gov_list_jobs(self, store: Any, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
        jobs = store.list_jobs(
            automation_tier=arguments.get("automation_tier"),
            work_horizon=arguments.get("work_horizon"),
        )
        return {"status": "ok", "action": action, "total": len(jobs), "jobs": jobs}

    def _gov_upsert_playbook(self, store: Any, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
        raw_pb = arguments.get("playbook")
        raw: dict[str, Any] = raw_pb if isinstance(raw_pb, dict) else arguments
        playbook = store.upsert_playbook(
            str(raw.get("playbook_id") or ""),
            str(raw.get("job_id") or ""),
            str(raw.get("title") or ""),
            str(raw.get("outcome") or ""),
            success_criteria=raw.get("success_criteria"),
            sipoc=raw.get("sipoc"),
            required_skills=raw.get("required_skills"),
            permitted_tools=raw.get("permitted_tools"),
            decision_rules=raw.get("decision_rules"),
            exception_handling=raw.get("exception_handling"),
            permission_boundary_role=str(raw.get("permission_boundary_role") or ""),
            required_approvals=raw.get("required_approvals"),
            escalation_conditions=raw.get("escalation_conditions"),
            output_format=str(raw.get("output_format") or ""),
            validation_tests=raw.get("validation_tests"),
            accountable_owner=str(raw.get("accountable_owner") or ""),
        )
        return {"status": "ok", "action": action, "playbook": playbook}

    def _gov_list_playbooks(self, store: Any, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
        playbooks = store.list_playbooks(job_id=arguments.get("job_id"))
        return {"status": "ok", "action": action, "total": len(playbooks), "playbooks": playbooks}

    def _gov_resolve_job_mode(self, store: Any, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
        from .job_catalog import default_job_catalog_snapshot, resolve_job_execution_mode

        snap = default_job_catalog_snapshot()
        default_jobs = {j["job_id"]: j for j in snap["jobs"]}
        default_pbs = {p["playbook_id"]: p for p in snap["playbooks"]}

        raw_job = arguments.get("job")
        job_data: dict[str, Any]
        if isinstance(raw_job, dict):
            job_data = raw_job
        elif arguments.get("job_id") and not arguments.get("outcome"):
            jid = str(arguments["job_id"]).strip()
            found_job = store.get_job(jid) if store is not None else None
            job_data = found_job or default_jobs.get(jid) or {"job_id": jid}
        else:
            job_data = arguments

        pb_data: dict[str, Any] | None = None
        if isinstance(arguments.get("playbook"), dict):
            pb_data = arguments["playbook"]
        else:
            pb_id = str(arguments.get("playbook_id") or job_data.get("playbook_id") or "").strip()
            if pb_id:
                found_pb = store.get_playbook(pb_id) if store is not None else None
                pb_data = found_pb or default_pbs.get(pb_id)

        result = resolve_job_execution_mode(job_data, pb_data)
        return {"status": "ok", "action": action, **result}

    def _gov_audit_job_catalog(self, store: Any, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
        from .job_catalog import audit_job_catalog, default_job_catalog_snapshot

        raw_jobs = arguments.get("jobs")
        raw_pbs = arguments.get("playbooks")
        if isinstance(raw_jobs, list):
            jobs: list[Any] = raw_jobs
            playbooks: list[Any] = raw_pbs if isinstance(raw_pbs, list) else []
        else:
            stored_jobs = store.list_jobs() if store is not None else []
            stored_pbs = store.list_playbooks() if store is not None else []
            if stored_jobs:
                jobs = stored_jobs
                playbooks = stored_pbs
            else:
                snap = default_job_catalog_snapshot()
                jobs = snap["jobs"]
                playbooks = snap["playbooks"]
        audit = audit_job_catalog(jobs, playbooks)
        return {"status": "ok", "action": action, **audit}

    def _gov_plan_workforce_orders(self, store: Any | None, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
        from .job_catalog import compile_job_automation_plan, default_job_catalog_snapshot

        raw_jobs = arguments.get("jobs")
        raw_pbs = arguments.get("playbooks")
        if isinstance(raw_jobs, list):
            jobs: list[Any] = raw_jobs
            playbooks: list[Any] = raw_pbs if isinstance(raw_pbs, list) else []
        elif store is not None and arguments.get("db_path"):
            jobs = store.list_jobs()
            playbooks = store.list_playbooks()
        else:
            snap = default_job_catalog_snapshot()
            jobs = snap["jobs"]
            playbooks = snap["playbooks"]
        raw_pods = arguments.get("workforce_pods")
        pods = raw_pods if isinstance(raw_pods, list) else None
        plan = compile_job_automation_plan(jobs, playbooks, workforce_pods=pods)
        return {"action": action, **plan}

    def _tool_ent_governance(self, arguments: dict[str, Any]) -> dict[str, Any]:
        from .governance_store import GovernanceStore

        action = str(arguments.get("action") or "org_chart").strip().lower()
        stateless_handlers: dict[str, Callable[[str, dict[str, Any]], dict[str, Any]]] = {
            "org_chart": self._gov_org_chart,
            "compose_pod": self._gov_compose_pod,
            "fsm_verify": self._gov_fsm_verify,
            "approve": self._gov_approve,
        }
        if action in stateless_handlers:
            return stateless_handlers[action](action, arguments)

        if action == "resolve_job_mode" and isinstance(arguments.get("job"), dict) and not arguments.get("db_path"):
            return self._gov_resolve_job_mode(None, action, arguments)
        if action == "audit_job_catalog" and isinstance(arguments.get("jobs"), list) and not arguments.get("db_path"):
            return self._gov_audit_job_catalog(None, action, arguments)
        if action == "plan_workforce_orders" and (
            isinstance(arguments.get("jobs"), list) or not arguments.get("db_path")
        ):
            return self._gov_plan_workforce_orders(None, action, arguments)

        store_handlers: dict[str, Callable[[Any, str, dict[str, Any]], dict[str, Any]]] = {
            "create_inbox": self._gov_create_inbox,
            "resolve_inbox": self._gov_resolve_inbox,
            "list_inbox": self._gov_list_inbox,
            "upsert_okr": self._gov_upsert_okr,
            "record_ledger": self._gov_record_ledger,
            "treasury_summary": self._gov_treasury_summary,
            "upsert_job": self._gov_upsert_job,
            "list_jobs": self._gov_list_jobs,
            "upsert_playbook": self._gov_upsert_playbook,
            "list_playbooks": self._gov_list_playbooks,
            "resolve_job_mode": self._gov_resolve_job_mode,
            "audit_job_catalog": self._gov_audit_job_catalog,
            "plan_workforce_orders": self._gov_plan_workforce_orders,
        }
        handler = store_handlers.get(action)
        if handler is None:
            return {"status": "error", "error": f"Unsupported action: {action!r}"}
        store = GovernanceStore(db_path=arguments.get("db_path"))
        return handler(store, action, arguments)

    @hookimpl
    def register_workbench_views(self) -> list[dict[str, Any]]:
        """Register Enterprise Hub, Enterprise Board, and 6-Pod 156-Agent Workforce Hub views."""
        return [
            {
                "id": "enterprise-hub",
                "label": "Enterprise Hub",
                "route": "#view=enterprise-hub",
                "endpoint": "/api/v1/os/overview",
                "pack": BATTERY_NAME,
                "order": 30,
                "description": "Optional enterprise board governance enabled via battery-enterprise-hub.",
            },
            {
                "id": VIEW_ID,
                "label": "Enterprise Board",
                "route": VIEW_ROUTE,
                "endpoint": VIEW_ENDPOINT,
                "pack": BATTERY_NAME,
                "description": (
                    "Optional enterprise governance boards, council review queues, "
                    "and decision inbox endpoints."
                ),
            },
            {
                "id": WORKFORCE_VIEW_ID,
                "label": "Enterprise Workforce Hub",
                "route": WORKFORCE_VIEW_ROUTE,
                "endpoint": WORKFORCE_VIEW_ENDPOINT,
                "pack": BATTERY_NAME,
                "description": (
                    "6-Pod 156-Agent Enterprise Workforce Hub topology with span-of-control "
                    "<= 7, READ_ONLY QA/Security veto pods, and Kanban dispatch lanes."
                ),
            },
        ]

    @hookimpl
    def register_fastapi_routers(self) -> list[tuple[str, Any]]:
        """Expose /status, /boards, /councils, /inbox, /workforce, /pods, and /kanban."""
        try:
            from fastapi import APIRouter
        except ImportError:
            return []

        router = APIRouter()

        @router.get("/status", response_model=None)
        def hub_status() -> Any:
            res = build_enterprise_hub_status(section="all")
            wf = default_workforce_pods_snapshot()
            res["kanban_lanes"] = [{"lane": p["kanban_lane"], "pod_id": p["pod_id"], "agent_slots": p["agent_slots"]} for p in wf["pods"]]
            res["actions"] = [
                {"id": "create_inbox", "label": "New Decision", "method": "POST", "path": "/api/v1/packs/battery-enterprise-hub/inbox"},
                {"id": "verify_fsm", "label": "Verify 7-Law FSM", "method": "GET", "path": "/api/v1/packs/battery-enterprise-hub/fsm"},
            ]
            return res

        @router.get("/boards", response_model=None)
        def hub_boards(db_path: str | None = None) -> Any:
            from .governance_store import GovernanceStore

            stored = GovernanceStore(db_path=db_path).list_boards() if db_path else []
            boards = stored or default_governance_snapshot()["boards"]
            return {"battery": BATTERY_NAME, "boards": boards, "total": len(boards)}

        @router.post("/boards", response_model=None)
        def upsert_hub_board(payload: dict[str, Any]) -> Any:
            from .governance_store import GovernanceStore

            store = GovernanceStore(db_path=payload.get("db_path"))
            board = store.upsert_board(
                str(payload.get("id") or "custom-board"),
                str(payload.get("title") or "Custom Board"),
                cadence=str(payload.get("cadence") or "weekly"),
                door_policy=str(payload.get("door_policy") or "two_way_fast_track"),
                quorum=int(payload.get("quorum", 2)),
            )
            return {"battery": BATTERY_NAME, "status": "ok", "board": board}

        @router.get("/councils", response_model=None)
        def hub_councils() -> Any:
            councils = default_governance_snapshot()["councils"]
            return {"battery": BATTERY_NAME, "councils": councils, "total": len(councils)}

        @router.get("/inbox", response_model=None)
        def hub_inbox(db_path: str | None = None) -> Any:
            from .governance_store import GovernanceStore

            stored = GovernanceStore(db_path=db_path).list_inbox_items() if db_path else []
            items = stored or default_governance_snapshot()["inbox"]
            pending = sum(1 for item in items if item.get("state") == "pending")
            return {
                "battery": BATTERY_NAME,
                "items": items,
                "pending_count": pending,
                "total": len(items),
                "actions": [
                    {"id": "create_inbox", "label": "Create Inbox Item", "method": "POST", "path": "/api/v1/packs/battery-enterprise-hub/inbox"},
                ],
            }

        @router.post("/inbox", response_model=None)
        def create_hub_inbox(payload: dict[str, Any]) -> Any:
            return self._tool_ent_governance({**payload, "action": "create_inbox"})

        @router.post("/inbox/{item_id}/resolve", response_model=None)
        def resolve_hub_inbox(item_id: str, payload: dict[str, Any]) -> Any:
            return self._tool_ent_governance({**payload, "action": "resolve_inbox", "item_id": item_id})

        @router.get("/fsm", response_model=None)
        def hub_fsm(trials: int = 50, risk_regime: str = "standard_two_way") -> Any:
            return self._tool_ent_governance({"action": "fsm_verify", "trials": trials, "risk_regime": risk_regime})

        @router.get("/treasury", response_model=None)
        def hub_treasury(db_path: str | None = None, account: str | None = None) -> Any:
            return self._tool_ent_governance({"action": "treasury_summary", "db_path": db_path, "account": account})

        @router.post("/treasury", response_model=None)
        def post_hub_treasury(payload: dict[str, Any]) -> Any:
            return self._tool_ent_governance({**payload, "action": "record_ledger"})

        @router.get("/jobs", response_model=None)
        def hub_jobs(
            db_path: str | None = None,
            automation_tier: str | None = None,
            work_horizon: str | None = None,
        ) -> Any:
            from .governance_store import GovernanceStore
            from .job_catalog import default_job_catalog_snapshot

            stored = (
                GovernanceStore(db_path=db_path).list_jobs(
                    automation_tier=automation_tier,
                    work_horizon=work_horizon,
                )
                if db_path
                else []
            )
            if stored:
                jobs = stored
            else:
                jobs = default_job_catalog_snapshot()["jobs"]
                if automation_tier:
                    tier_norm = automation_tier.strip().lower()
                    jobs = [j for j in jobs if str(j.get("automation_tier", "")).lower() == tier_norm]
                if work_horizon:
                    hor_norm = work_horizon.strip().lower()
                    jobs = [j for j in jobs if str(j.get("work_horizon", "")).lower() == hor_norm]
            return {"battery": BATTERY_NAME, "jobs": jobs, "total": len(jobs)}

        @router.post("/jobs", response_model=None)
        def upsert_hub_job(payload: dict[str, Any]) -> Any:
            return self._tool_ent_governance({**payload, "action": "upsert_job"})

        @router.get("/playbooks", response_model=None)
        def hub_playbooks(db_path: str | None = None, job_id: str | None = None) -> Any:
            from .governance_store import GovernanceStore
            from .job_catalog import default_job_catalog_snapshot

            stored = GovernanceStore(db_path=db_path).list_playbooks(job_id=job_id) if db_path else []
            if stored:
                playbooks = stored
            else:
                playbooks = default_job_catalog_snapshot()["playbooks"]
                if job_id:
                    jid_norm = job_id.strip()
                    playbooks = [p for p in playbooks if str(p.get("job_id", "")) == jid_norm]
            return {"battery": BATTERY_NAME, "playbooks": playbooks, "total": len(playbooks)}

        @router.post("/playbooks", response_model=None)
        def upsert_hub_playbook(payload: dict[str, Any]) -> Any:
            return self._tool_ent_governance({**payload, "action": "upsert_playbook"})

        @router.get("/jobs/audit", response_model=None)
        def hub_jobs_audit(db_path: str | None = None) -> Any:
            res = self._tool_ent_governance({"action": "audit_job_catalog", "db_path": db_path})
            return {"battery": BATTERY_NAME, **res}

        @router.get("/workforce", response_model=None)
        def hub_workforce() -> Any:
            return default_workforce_pods_snapshot()

        @router.get("/workforce/orders", response_model=None)
        def hub_workforce_orders(db_path: str | None = None) -> Any:
            res = self._tool_ent_governance({"action": "plan_workforce_orders", "db_path": db_path})
            return {"battery": BATTERY_NAME, **res}

        @router.get("/pods", response_model=None)
        def hub_pods() -> Any:
            wf = default_workforce_pods_snapshot()
            return {
                "battery": BATTERY_NAME,
                "total_pods": wf["total_pods"],
                "total_agent_capacity": wf["total_agent_capacity"],
                "pods": wf["pods"],
            }

        @router.get("/kanban", response_model=None)
        def hub_kanban() -> Any:
            wf = default_workforce_pods_snapshot()
            inbox = default_governance_snapshot()["inbox"]
            lanes = [{"lane": p["kanban_lane"], "pod_id": p["pod_id"], "agent_slots": p["agent_slots"]} for p in wf["pods"]]
            return {
                "battery": BATTERY_NAME,
                "lanes": [p["kanban_lane"] for p in wf["pods"]],
                "kanban_lanes": lanes,
                "active_items": inbox,
                "author_verifier_enforced": True,
                "workforce_agent_capacity": wf["total_agent_capacity"],
                "actions": [
                    {"id": "create_inbox", "label": "New Governance Item", "method": "POST", "path": "/api/v1/packs/battery-enterprise-hub/inbox"},
                ],
            }

        return [(BATTERY_NAME, router)]

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose battery_enterprise_hub_status and ent_governance over JSON-RPC 2.0 MCP."""
        return [
            {
                "name": "battery_enterprise_hub_status",
                "description": (
                    "Return optional enterprise board governance status, active councils, and inbox."
                ),
                "source": BATTERY_NAME,
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "section": {
                            "type": "string",
                            "description": "Filter output: all, boards, councils, or inbox.",
                        },
                    },
                    "additionalProperties": False,
                },
                "handler": self._tool_status,
            },
            {
                "name": "ent_governance",
                "description": "Manage org chart, pods, FSM, inbox, OKRs, treasury, jobs, playbooks, and orders.",
                "source": BATTERY_NAME,
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "action": {"type": "string"},
                        "db_path": {"type": "string"},
                        "mission": {"type": "string"},
                        "scale_mode": {"type": "string"},
                        "risk_regime": {"type": "string"},
                        "item_id": {"type": "string"},
                        "author": {"type": "string"},
                        "verifier": {"type": "string"},
                        "decision": {"type": "string"},
                        "job_id": {"type": "string"},
                        "playbook_id": {"type": "string"},
                    },
                    "additionalProperties": True,
                },
                "handler": self._tool_ent_governance,
            },
        ]

    @hookimpl
    def register_agents(self) -> list[dict[str, Any]]:
        """Expose all 68 public-safe enterprise subagent personas (`agents/corp-*.md`)."""
        return [dict(agent) for agent in ENTERPRISE_AGENTS]

    @hookimpl
    def register_org_topology(self) -> list[dict[str, Any]]:
        """Expose enterprise guild, council, span-of-control, and READ_ONLY veto topology."""
        return [
            {
                "org_id": "enterprise-governance-topology",
                "pack": PACK_NAME,
                "guilds": [
                    "c-suite",
                    "vp-leadership",
                    "pmo",
                    "engineering",
                    "qa-reliability",
                    "governance",
                    "security",
                    "legal",
                    "finance-treasury",
                    "data-ai",
                    "design-bureau",
                    "guilds",
                ],
                "councils": [
                    "architecture-board",
                    "release-board",
                    "security-council",
                    "quality-council",
                ],
                "max_span_of_control": 7,
                "veto_roles": [
                    "corp-ciso",
                    "corp-clo",
                    "corp-vp-quality",
                    "corp-vp-security",
                    "corp-qa-director",
                    "corp-privacy-firewall-auditor",
                ],
                "description": (
                    "12-division enterprise agent roster enforcing span-of-control <= 7, "
                    "author!=verifier separation, and READ_ONLY QA/Security/Legal veto gates."
                ),
            }
        ]

    @hookimpl
    def register_skill_chains(self) -> list[dict[str, Any]]:
        """Expose 3 public-facing enterprise governance skill chains with eloquence gates."""
        return [
            {
                "chain_id": "enterprise-boardroom-memo-public",
                "pack": PACK_NAME,
                "modality": "universal",
                "skills": [
                    "battery-enterprise-hub",
                    "corp-boardroom",
                    "proposal-rationale-generic",
                    "rostra-debate",
                    "eloquence-executive-memo",
                ],
                "terminal_skill": "eloquence-executive-memo",
                "eloquence_gate": True,
                "trigger_keywords": ["boardroom", "executive-memo", "one-way-door"],
                "description": (
                    "Synthesize an executive boardroom decision memo with cross-council debate "
                    "and BLUF eloquence polish."
                ),
            },
            {
                "chain_id": "enterprise-negotiation-brief-public",
                "pack": PACK_NAME,
                "modality": "desired",
                "skills": [
                    "battery-enterprise-hub",
                    "corp-squad-dispatch",
                    "agentic-decision-crucible",
                    "rostra-debate",
                    "eloquence-negotiation-dialogue",
                ],
                "terminal_skill": "eloquence-negotiation-dialogue",
                "eloquence_gate": True,
                "trigger_keywords": ["negotiation", "deal-desk", "deadlock"],
                "description": (
                    "Prepare a high-stakes negotiation brief gated by decision crucible checks "
                    "and tactical empathy dialogue framing."
                ),
            },
            {
                "chain_id": "enterprise-persuasive-launch-public",
                "pack": PACK_NAME,
                "modality": "possible",
                "skills": [
                    "battery-enterprise-hub",
                    "corp-boardroom",
                    "publishing-craft",
                    "rostra-debate",
                    "eloquence-persuasive-copy",
                ],
                "terminal_skill": "eloquence-persuasive-copy",
                "eloquence_gate": True,
                "trigger_keywords": ["launch-brief", "positioning", "stakeholder-copy"],
                "description": (
                    "Draft stakeholder-facing launch communications validated by adversarial "
                    "debate and scientific copywriting polish."
                ),
            },
            {
                "chain_id": "enterprise-job-orders-public",
                "pack": PACK_NAME,
                "modality": "universal",
                "skills": [
                    "battery-enterprise-hub",
                    "job-catalog-architect",
                    "corp-squad-dispatch",
                    "rostra-debate",
                    "eloquence-executive-memo",
                ],
                "terminal_skill": "eloquence-executive-memo",
                "eloquence_gate": True,
                "trigger_keywords": ["job-orders", "workforce-orders", "sipoc-automation"],
                "description": (
                    "Compile outcome-first jobs and SIPOC playbooks into 6-pod autonomous orders, "
                    "supervised formulas, and council gates."
                ),
            },
        ]

    @hookimpl
    def register_host_assets(self) -> dict[str, Any]:
        """Expose host skill, conditional rules, and 68 enterprise agent personas (<= 8000 chars)."""
        return {
            "pack": PACK_NAME,
            "tier": "battery",
            "protocol": PACK_PROTOCOL,
            "skills": ["skills/battery-enterprise-hub/SKILL.md"],
            "rules": [
                "rules/battery-enterprise-hub.md",
                "rules/enterprise-swarm-approval-and-doors.md",
                "rules/outcome-job-catalog-and-playbooks.md",
            ],
            "agents": list(ENTERPRISE_AGENT_PATHS),
            "workflows": [],
            "hooks": [],
            "max_hook_chars": MAX_HOOK_CHARS,
        }

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Register battery-enterprise-hub Open Factory Spec production line metadata."""
        return [
            {
                "line_id": "battery-enterprise-hub-line",
                "id": "battery-enterprise-hub-line",
                "name": "battery-enterprise-hub-line",
                "pack": PACK_NAME,
                "tier": "battery",
                "factory_spec": "factory.yaml",
                "ofs_version": "ofs/v1",
                "wire_protocol": PACK_PROTOCOL,
                "stages": list(FACTORY_STAGES),
                "archetype": "harness-battery-public",
                "private_quarantined": False,
                "allow_public_release": True,
            }
        ]
