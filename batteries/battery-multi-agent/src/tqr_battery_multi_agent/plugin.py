"""Self-contained harness-pack/v1.1 plugin for multi-agent Bernstein & handoff gates."""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from typing import TYPE_CHECKING, Any, TypeVar

from .agents_catalog import SPECIALIST_AGENT_PATHS, SPECIALIST_AGENTS
from .handoff_topology import audit_handoff_topology
from .supervisor_and_guardrails import (
    build_adversarial_review_and_rescue,
    classify_workspace_isolation_tier,
    evaluate_parallel_tripwire_guardrails,
    plan_edge_supervisor_handoff,
)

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


PACK_NAME = "battery-multi-agent"
PACK_VERSION = "2.6.0"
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

DEFAULT_REQUIRED_SUMMARY_FIELDS: tuple[str, ...] = (
    "task_id",
    "author",
    "verifier",
    "status",
    "files_changed",
)
VALID_SUMMARY_STATUSES: frozenset[str] = frozenset({"pass", "fail", "blocked", "pending"})


def _normalize_path(path_text: str) -> str:
    cleaned = path_text.strip().replace("\\", "/")
    while "//" in cleaned:
        cleaned = cleaned.replace("//", "/")
    return cleaned.rstrip("/") if cleaned != "/" else "/"


def _paths_overlap(left: str, right: str) -> bool:
    na = _normalize_path(left)
    nb = _normalize_path(right)
    if not na or not nb:
        return False
    if na == nb or na == "/" or nb == "/":
        return True
    return na.startswith(f"{nb}/") or nb.startswith(f"{na}/")


def _overlapping(left: frozenset[str], right: frozenset[str]) -> list[str]:
    hits: set[str] = set()
    for a in left:
        for b in right:
            if _paths_overlap(a, b):
                hits.add(a if len(a) <= len(b) else b)
    return sorted(hits)


def detect_write_set_conflicts(assignments: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Detect Bernstein write-write, write-read, and read-write conflicts per wave."""
    by_wave: dict[int, list[dict[str, Any]]] = {}
    for idx, raw in enumerate(assignments):
        agent = str(raw.get("agent") or raw.get("id") or f"agent-{idx}").strip()
        raw_wave = raw.get("wave", 0)
        wave = int(raw_wave) if isinstance(raw_wave, int) else 0
        writes = frozenset(str(p).strip() for p in raw.get("write_set", []) if str(p).strip())
        reads = frozenset(str(p).strip() for p in raw.get("read_set", []) if str(p).strip())
        by_wave.setdefault(wave, []).append(
            {"agent": agent, "wave": wave, "write_set": writes, "read_set": reads}
        )

    conflicts: list[dict[str, Any]] = []
    for wave_num in sorted(by_wave):
        members = sorted(by_wave[wave_num], key=lambda item: str(item["agent"]))
        for i, left in enumerate(members):
            for right in members[i + 1 :]:
                for c_type, l_set, r_set in (
                    ("write_write", left["write_set"], right["write_set"]),
                    ("write_read", left["write_set"], right["read_set"]),
                    ("read_write", left["read_set"], right["write_set"]),
                ):
                    overlap = _overlapping(l_set, r_set)
                    if overlap:
                        conflicts.append(
                            {
                                "wave": wave_num,
                                "agent_a": left["agent"],
                                "agent_b": right["agent"],
                                "conflict_type": c_type,
                                "overlapping_paths": overlap,
                            }
                        )

    return {
        "disjoint": len(conflicts) == 0,
        "waves_checked": sorted(by_wave),
        "assignment_count": len(assignments),
        "conflict_count": len(conflicts),
        "conflicts": conflicts,
    }


def verify_author_verifier_separation(
    author: str,
    verifier: str,
    *,
    reviewers: Sequence[str] | None = None,
) -> dict[str, Any]:
    """Verify non-empty strict author != verifier separation (case-insensitive)."""
    errors: list[str] = []
    clean_author = author.strip()
    clean_verifier = verifier.strip()

    if not clean_author:
        errors.append("missing_author")
    if not clean_verifier:
        errors.append("missing_verifier")

    norm_author = clean_author.casefold()
    norm_verifier = clean_verifier.casefold()
    if clean_author and clean_verifier and norm_author == norm_verifier:
        errors.append("self_verification_forbidden")

    normalized_reviewers: list[str] = []
    if reviewers is not None:
        for rev in reviewers:
            clean_rev = str(rev).strip()
            if not clean_rev:
                continue
            normalized_reviewers.append(clean_rev)
            if clean_author and clean_rev.casefold() == norm_author:
                errors.append("author_in_reviewer_roster")

    return {
        "valid": len(errors) == 0,
        "author": clean_author,
        "verifier": clean_verifier,
        "reviewers": normalized_reviewers,
        "errors": sorted(set(errors)),
    }


def _strip_quotes(raw: str) -> str:
    val = raw.strip()
    if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
        return val[1:-1]
    return val


def _parse_minimal_yaml_summary(summary_text: str) -> dict[str, Any]:
    """Parse flat key-value pairs and list values from a compact YAML handoff summary."""
    parsed: dict[str, Any] = {}
    lines = summary_text.replace("\r\n", "\n").splitlines()
    idx = 0
    while idx < len(lines):
        raw_line = lines[idx]
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#") or stripped == "---":
            idx += 1
            continue
        if raw_line.startswith(" ") or ":" not in stripped:
            idx += 1
            continue

        key, rest = stripped.split(":", 1)
        key_clean = key.strip()
        rest_clean = rest.strip()
        if rest_clean:
            if rest_clean.startswith("[") and rest_clean.endswith("]"):
                inner = rest_clean[1:-1].strip()
                parsed[key_clean] = (
                    [_strip_quotes(item) for item in inner.split(",") if item.strip()]
                    if inner
                    else []
                )
            else:
                parsed[key_clean] = _strip_quotes(rest_clean)
            idx += 1
            continue

        idx += 1
        items: list[str] = []
        while idx < len(lines):
            nxt = lines[idx]
            nxt_s = nxt.strip()
            if not nxt_s or nxt_s.startswith("#"):
                idx += 1
                continue
            if not nxt.startswith(" "):
                break
            if nxt_s.startswith("- "):
                items.append(_strip_quotes(nxt_s[2:]))
            idx += 1
        parsed[key_clean] = items
    return parsed


def validate_yaml_summary_contract(
    summary_text: str,
    *,
    required_fields: Sequence[str] = DEFAULT_REQUIRED_SUMMARY_FIELDS,
) -> dict[str, Any]:
    """Parse and validate a multi-agent YAML handoff summary contract."""
    errors: list[str] = []
    if not summary_text.strip():
        return {
            "valid": False,
            "parsed": {},
            "errors": ["empty_summary_yaml"],
        }

    parsed = _parse_minimal_yaml_summary(summary_text)
    for field_name in required_fields:
        if field_name not in parsed or parsed[field_name] in (None, ""):
            errors.append(f"missing_field:{field_name}")

    status_val = str(parsed.get("status", "")).strip().lower()
    if status_val and status_val not in VALID_SUMMARY_STATUSES:
        errors.append(f"invalid_status:{status_val}")

    files_val = parsed.get("files_changed")
    if "files_changed" in parsed and not isinstance(files_val, list):
        errors.append("files_changed_must_be_list")

    author = str(parsed.get("author", ""))
    verifier = str(parsed.get("verifier", ""))
    sep = verify_author_verifier_separation(author, verifier)
    if not sep["valid"]:
        for err in sep["errors"]:
            errors.append(f"separation:{err}")

    return {
        "valid": len(errors) == 0,
        "parsed": parsed,
        "separation": sep,
        "errors": sorted(set(errors)),
    }


def _handle_mcp_multi_agent_check(arguments: dict[str, Any]) -> dict[str, Any]:
    """Handle JSON-RPC calls to battery_multi_agent_check."""
    out: dict[str, Any] = {"pack": PACK_NAME, "protocol": PACK_PROTOCOL}
    verdicts: list[bool] = []

    if "assignments" in arguments and isinstance(arguments["assignments"], list):
        conflict_res = detect_write_set_conflicts(arguments["assignments"])
        out["bernstein"] = conflict_res
        verdicts.append(bool(conflict_res["disjoint"]))

    if "author" in arguments or "verifier" in arguments:
        reviewers_raw = arguments.get("reviewers")
        reviewers_list = (
            [str(r) for r in reviewers_raw] if isinstance(reviewers_raw, list) else None
        )
        sep_res = verify_author_verifier_separation(
            str(arguments.get("author", "")),
            str(arguments.get("verifier", "")),
            reviewers=reviewers_list,
        )
        out["separation"] = sep_res
        verdicts.append(bool(sep_res["valid"]))

    if "summary_yaml" in arguments and isinstance(arguments["summary_yaml"], str):
        summary_res = validate_yaml_summary_contract(arguments["summary_yaml"])
        out["summary_contract"] = summary_res
        verdicts.append(bool(summary_res["valid"]))

    if "handoff_steps" in arguments and isinstance(arguments["handoff_steps"], list):
        topo_res = audit_handoff_topology(arguments["handoff_steps"])
        out["handoff_topology"] = topo_res
        verdicts.append(bool(topo_res["valid"]))

    if "tripwire_guardrails" in arguments and isinstance(arguments["tripwire_guardrails"], list):
        tw_res = evaluate_parallel_tripwire_guardrails(arguments["tripwire_guardrails"])
        out["tripwire_guardrails"] = tw_res
        verdicts.append(bool(tw_res["passed"]))

    if "edge_supervisor_turn" in arguments and isinstance(arguments["edge_supervisor_turn"], Mapping):
        out["edge_supervisor"] = plan_edge_supervisor_handoff(arguments["edge_supervisor_turn"])
        verdicts.append(True)

    if "adversarial_review" in arguments and isinstance(arguments["adversarial_review"], Mapping):
        adv_res = build_adversarial_review_and_rescue(arguments["adversarial_review"])
        out["adversarial_review"] = adv_res
        verdicts.append(bool(adv_res["valid"]))

    if "isolation_workload" in arguments and isinstance(arguments["isolation_workload"], Mapping):
        iso_res = classify_workspace_isolation_tier(arguments["isolation_workload"])
        out["workspace_isolation"] = iso_res
        verdicts.append(bool(iso_res["compliant"]))

    if not verdicts:
        out["valid"] = False
        out["error"] = (
            "Provide 'assignments', 'author'/'verifier', 'summary_yaml', 'handoff_steps', "
            "'tripwire_guardrails', 'edge_supervisor_turn', 'adversarial_review', or 'isolation_workload'."
        )
    else:
        out["valid"] = all(verdicts)
    return out


def _fleet_create_team(coord: Any, _fl: Any, team_id: str, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
    team = coord.create_team(
        team_id,
        str(arguments.get("title") or team_id),
        lead_role=str(arguments.get("lead_role") or "corp-ceo"),
        exist_ok=bool(arguments.get("exist_ok", True)),
    )
    return {"status": "ok", "action": action, "team": team.to_dict()}


def _fleet_list_teams(coord: Any, _fl: Any, _team_id: str, action: str, _arguments: dict[str, Any]) -> dict[str, Any]:
    teams = coord.list_teams()
    return {"status": "ok", "action": action, "total": len(teams), "teams": [t.to_dict() for t in teams]}


def _fleet_add_task(coord: Any, _fl: Any, team_id: str, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
    task = coord.add_task(
        team_id,
        str(arguments.get("task_id") or "task-1"),
        str(arguments.get("title") or "Untitled Task"),
        depends_on=arguments.get("depends_on") or (),
        owned_paths=arguments.get("owned_paths") or (),
        priority=int(arguments.get("priority", 1)),
    )
    return {"status": "ok", "action": action, "task": task.to_dict()}


def _fleet_list_tasks(coord: Any, _fl: Any, team_id: str, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
    tasks = coord.list_tasks(team_id, status=arguments.get("status"))
    return {"status": "ok", "action": action, "total": len(tasks), "tasks": [t.to_dict() for t in tasks]}


def _fleet_claim_task(coord: Any, _fl: Any, team_id: str, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
    member = str(arguments.get("member_name") or "worker-1")
    task_id = arguments.get("task_id")
    claimed = (
        coord.claim_task(team_id, str(task_id), member)
        if task_id
        else coord.claim_next_ready(team_id, member)
    )
    return {"status": "ok", "action": action, "task": claimed.to_dict() if claimed else None}


def _fleet_complete_task(coord: Any, _fl: Any, team_id: str, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
    task = coord.complete_task(
        team_id,
        str(arguments.get("task_id") or ""),
        str(arguments.get("member_name") or "worker-1"),
        witness=str(arguments.get("witness") or ""),
        run_quality_gate=bool(arguments.get("run_quality_gate", True)),
    )
    return {"status": "ok", "action": action, "task": task.to_dict()}


def _fleet_create_convoy(_coord: Any, fl: Any, team_id: str, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
    conv = fl.create_convoy(
        team_id,
        str(arguments.get("convoy_id") or "convoy-1"),
        str(arguments.get("title") or "Default Convoy"),
        workspace_id=str(arguments.get("workspace_id") or "default"),
        task_ids=arguments.get("task_ids") or (),
    )
    return {"status": "ok", "action": action, "convoy": conv.to_dict()}


def _fleet_list_convoys(_coord: Any, fl: Any, team_id: str, action: str, _arguments: dict[str, Any]) -> dict[str, Any]:
    convoys = fl.list_convoys(team_id)
    return {"status": "ok", "action": action, "total": len(convoys), "convoys": [c.to_dict() for c in convoys]}


def _fleet_configure_pool(_coord: Any, fl: Any, team_id: str, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
    pool = fl.configure_pool(
        team_id,
        str(arguments.get("pool_id") or "default-pool"),
        archetype=str(arguments.get("archetype") or "ephemeral_worker"),
        min_active=int(arguments.get("min_active", 0)),
        max_active=int(arguments.get("max_active", 4)),
        isolation=str(arguments.get("isolation") or "worktree"),
        cooldown_seconds=float(arguments.get("cooldown_seconds", 30.0)),
    )
    return {"status": "ok", "action": action, "pool": pool.to_dict()}


def _fleet_list_pools(_coord: Any, fl: Any, team_id: str, action: str, _arguments: dict[str, Any]) -> dict[str, Any]:
    pools = fl.list_pools(team_id)
    return {"status": "ok", "action": action, "total": len(pools), "pools": [p.to_dict() for p in pools]}


def _fleet_reconcile_pool(_coord: Any, fl: Any, team_id: str, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
    dec = fl.reconcile_pool(
        team_id,
        str(arguments.get("pool_id") or "default-pool"),
        current_active=int(arguments["current_active"]) if "current_active" in arguments and arguments["current_active"] is not None else None,
        pending_units=int(arguments["pending_units"]) if "pending_units" in arguments and arguments["pending_units"] is not None else None,
    )
    return {"status": "ok", "action": action, "decision": dec.to_dict()}


def _fleet_enqueue_control_unit(_coord: Any, fl: Any, team_id: str, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
    unit = fl.enqueue_control_unit(
        team_id,
        kind=str(arguments.get("kind") or "work"),
        unit_id=str(arguments["unit_id"]) if arguments.get("unit_id") else None,
        workspace_id=str(arguments.get("workspace_id") or "default"),
        target_id=str(arguments.get("target_id") or ""),
        payload=arguments.get("payload") if isinstance(arguments.get("payload"), dict) else None,
    )
    return {"status": "ok", "action": action, "control_unit": unit.to_dict()}


def _fleet_list_control_units(_coord: Any, fl: Any, team_id: str, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
    units = fl.list_control_units(
        team_id,
        status=str(arguments["status"]) if arguments.get("status") else None,
        kind=str(arguments["kind"]) if arguments.get("kind") else None,
    )
    return {"status": "ok", "action": action, "total": len(units), "control_units": [u.to_dict() for u in units]}


def _fleet_patrol(_coord: Any, fl: Any, team_id: str, action: str, arguments: dict[str, Any]) -> dict[str, Any]:
    rep = fl.run_lease_patrol(team_id, workspace_id=str(arguments.get("workspace_id") or "default"))
    return {"status": "ok", "action": action, "patrol": rep.to_dict()}


def _fleet_verify_ledger(_coord: Any, fl: Any, team_id: str, action: str, _arguments: dict[str, Any]) -> dict[str, Any]:
    return {"status": "ok", "action": action, **fl.verify_capability_ledger(team_id)}


def _fleet_audit_topology(
    _coord: Any, _fl: Any, _team_id: str, action: str, arguments: dict[str, Any]
) -> dict[str, Any]:
    raw_steps = arguments.get("steps")
    if raw_steps is None:
        raw_steps = arguments.get("handoff_steps")
    if not isinstance(raw_steps, list):
        return {"status": "error", "action": action, "error": "Provide 'steps' as a list."}
    loss = float(arguments.get("context_loss_per_hop", 0.12))
    latency = float(arguments.get("latency_ms_per_hop", 1800.0))
    audit = audit_handoff_topology(
        raw_steps,
        context_loss_per_hop=loss,
        latency_ms_per_hop=latency,
    )
    return {"status": "ok", "action": action, **audit}


def _fleet_verify_fsm(
    _coord: Any, _fl: Any, _team_id: str, action: str, arguments: dict[str, Any]
) -> dict[str, Any]:
    from .fleet_orchestrator import verify_fleet_fsm_statefuzz

    res = verify_fleet_fsm_statefuzz(force_fallback=bool(arguments.get("force_fallback", False)))
    return {"status": "ok", "action": action, **res}


_FLEET_ACTION_HANDLERS: dict[
    str, Callable[[Any, Any, str, str, dict[str, Any]], dict[str, Any]]
] = {
    "create_team": _fleet_create_team,
    "list_teams": _fleet_list_teams,
    "add_task": _fleet_add_task,
    "list_tasks": _fleet_list_tasks,
    "claim_task": _fleet_claim_task,
    "complete_task": _fleet_complete_task,
    "create_convoy": _fleet_create_convoy,
    "list_convoys": _fleet_list_convoys,
    "configure_pool": _fleet_configure_pool,
    "list_pools": _fleet_list_pools,
    "reconcile_pool": _fleet_reconcile_pool,
    "enqueue_control_unit": _fleet_enqueue_control_unit,
    "list_control_units": _fleet_list_control_units,
    "patrol": _fleet_patrol,
    "verify_ledger": _fleet_verify_ledger,
    "audit_topology": _fleet_audit_topology,
    "verify_fsm": _fleet_verify_fsm,
}


def _handle_mcp_team_fleet(arguments: dict[str, Any]) -> dict[str, Any]:
    from .coord_db import AgentTeamCoordinator
    from .fleet_orchestrator import FleetOrchestrator

    action = str(arguments.get("action") or "list_teams").strip().lower()
    handler = _FLEET_ACTION_HANDLERS.get(action)
    if handler is None:
        return {"status": "error", "error": f"Unsupported action: {action!r}"}
    team_id = str(arguments.get("team_id") or "default-team")
    if action in {"audit_topology", "verify_fsm"}:
        return handler(None, None, team_id, action, arguments)
    coord = AgentTeamCoordinator(db_path=arguments.get("db_path"))
    fl = FleetOrchestrator(coordinator=coord)
    return handler(coord, fl, team_id, action, arguments)


class BatteryMultiAgentPlugin:
    """HarnessPack v1 plugin enforcing multi-agent isolation and verification gates."""

    name = PACK_NAME
    version = PACK_VERSION
    tier = "battery"
    pack_protocol = PACK_PROTOCOL
    private_quarantined = False
    allow_public_release = True

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose battery_multi_agent_check and team_fleet to composable MCP servers."""
        return [
            {
                "name": "battery_multi_agent_check",
                "description": (
                    "Detect Bernstein write-set conflicts, verify author!=verifier, and validate summaries."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "assignments": {"type": "array", "items": {"type": "object"}},
                        "author": {"type": "string"},
                        "verifier": {"type": "string"},
                        "reviewers": {"type": "array", "items": {"type": "string"}},
                        "summary_yaml": {"type": "string"},
                        "handoff_steps": {"type": "array", "items": {"type": "object"}},
                        "tripwire_guardrails": {"type": "array", "items": {"type": "object"}},
                        "edge_supervisor_turn": {"type": "object"},
                        "adversarial_review": {"type": "object"},
                        "isolation_workload": {"type": "object"},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_mcp_multi_agent_check,
                "source": PACK_NAME,
            },
            {
                "name": "team_fleet",
                "description": "Manage Fleet convoys, pools, control units, patrols, ledger, and FSM.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "action": {"type": "string"},
                        "db_path": {"type": "string"},
                        "team_id": {"type": "string"},
                        "task_id": {"type": "string"},
                        "convoy_id": {"type": "string"},
                        "pool_id": {"type": "string"},
                        "member_name": {"type": "string"},
                        "steps": {"type": "array", "items": {"type": "object"}},
                    },
                    "additionalProperties": True,
                },
                "handler": _handle_mcp_team_fleet,
                "source": PACK_NAME,
            },
        ]

    @hookimpl
    def register_fastapi_routers(self) -> list[tuple[str, Any]]:
        """Expose Fleet Convoy/Pool/Task CRUD routes under /api/v1/packs/battery-multi-agent/*."""
        try:
            from fastapi import APIRouter
        except ImportError:
            return []

        router = APIRouter()

        @router.get("/status", response_model=None)
        def team_status(db_path: str | None = None) -> Any:
            res = _handle_mcp_team_fleet({"action": "list_teams", "db_path": db_path})
            return {"pack": PACK_NAME, "version": PACK_VERSION, **res}

        @router.get("/convoys", response_model=None)
        def list_convoys(team_id: str = "default-team", db_path: str | None = None) -> Any:
            return _handle_mcp_team_fleet({"action": "list_convoys", "team_id": team_id, "db_path": db_path})

        @router.post("/convoys", response_model=None)
        def create_convoy(payload: dict[str, Any]) -> Any:
            return _handle_mcp_team_fleet({**payload, "action": "create_convoy"})

        @router.get("/pools", response_model=None)
        def list_pools(team_id: str = "default-team", db_path: str | None = None) -> Any:
            return _handle_mcp_team_fleet({"action": "list_pools", "team_id": team_id, "db_path": db_path})

        @router.post("/pools", response_model=None)
        def configure_pool(payload: dict[str, Any]) -> Any:
            return _handle_mcp_team_fleet({**payload, "action": "configure_pool"})

        @router.post("/pools/reconcile", response_model=None)
        def reconcile_pool(payload: dict[str, Any]) -> Any:
            return _handle_mcp_team_fleet({**payload, "action": "reconcile_pool"})

        @router.get("/tasks", response_model=None)
        def list_tasks(team_id: str = "default-team", status: str | None = None, db_path: str | None = None) -> Any:
            return _handle_mcp_team_fleet({"action": "list_tasks", "team_id": team_id, "status": status, "db_path": db_path})

        @router.post("/tasks", response_model=None)
        def add_task(payload: dict[str, Any]) -> Any:
            return _handle_mcp_team_fleet({**payload, "action": "add_task"})

        @router.post("/tasks/claim", response_model=None)
        def claim_task(payload: dict[str, Any]) -> Any:
            return _handle_mcp_team_fleet({**payload, "action": "claim_task"})

        @router.post("/patrol", response_model=None)
        def run_patrol(payload: dict[str, Any] | None = None) -> Any:
            return _handle_mcp_team_fleet({**(payload or {}), "action": "patrol"})

        @router.get("/ledger/verify", response_model=None)
        def verify_ledger(team_id: str = "default-team", db_path: str | None = None) -> Any:
            return _handle_mcp_team_fleet({"action": "verify_ledger", "team_id": team_id, "db_path": db_path})

        @router.post("/topology/audit", response_model=None)
        def audit_topology(payload: dict[str, Any]) -> Any:
            return _handle_mcp_team_fleet({**payload, "action": "audit_topology"})

        @router.get("/fsm/verify", response_model=None)
        def verify_fsm(force_fallback: bool = False) -> Any:
            return _handle_mcp_team_fleet({"action": "verify_fsm", "force_fallback": force_fallback})

        return [(PACK_NAME, router)]

    @hookimpl
    def register_cli_commands(self, subparsers: Any) -> list[str]:
        """Register fleet CLI subcommands."""
        import json as _json

        def _emit(data: Any, as_json: bool) -> int:
            print(_json.dumps(data, indent=2, default=str) if as_json else data)
            return 0

        p_fl = subparsers.add_parser("team-fleet", help="Manage Fleet convoys, pools, patrols, ledger, and FSM.")
        fl_sub = p_fl.add_subparsers(dest="fleet_action")

        p_teams = fl_sub.add_parser("teams", help="List registered teams.")
        p_teams.add_argument("--db-path", default=None)
        p_teams.add_argument("--json", action="store_true")
        p_teams.set_defaults(func=lambda a: _emit(_handle_mcp_team_fleet({"action": "list_teams", "db_path": a.db_path}), a.json))

        p_convoys = fl_sub.add_parser("convoys", help="List team convoys.")
        p_convoys.add_argument("--team-id", default="default-team")
        p_convoys.add_argument("--db-path", default=None)
        p_convoys.add_argument("--json", action="store_true")
        p_convoys.set_defaults(func=lambda a: _emit(_handle_mcp_team_fleet({"action": "list_convoys", "team_id": a.team_id, "db_path": a.db_path}), a.json))

        p_pools = fl_sub.add_parser("pools", help="List worker pools.")
        p_pools.add_argument("--team-id", default="default-team")
        p_pools.add_argument("--db-path", default=None)
        p_pools.add_argument("--json", action="store_true")
        p_pools.set_defaults(func=lambda a: _emit(_handle_mcp_team_fleet({"action": "list_pools", "team_id": a.team_id, "db_path": a.db_path}), a.json))

        p_patrol = fl_sub.add_parser("patrol", help="Run lease-reclamation patrol.")
        p_patrol.add_argument("--team-id", default="default-team")
        p_patrol.add_argument("--workspace-id", default="default")
        p_patrol.add_argument("--db-path", default=None)
        p_patrol.add_argument("--json", action="store_true")
        p_patrol.set_defaults(func=lambda a: _emit(_handle_mcp_team_fleet({"action": "patrol", "team_id": a.team_id, "workspace_id": a.workspace_id, "db_path": a.db_path}), a.json))

        def _run_audit_topology_cli(args: Any) -> int:
            from pathlib import Path

            raw_payload: Any = []
            if args.steps_json:
                raw_payload = _json.loads(str(args.steps_json))
            elif args.steps_file:
                raw_payload = _json.loads(Path(str(args.steps_file)).read_text(encoding="utf-8"))
            steps = raw_payload["steps"] if isinstance(raw_payload, dict) and "steps" in raw_payload else raw_payload
            result = _handle_mcp_team_fleet(
                {
                    "action": "audit_topology",
                    "steps": steps,
                    "context_loss_per_hop": args.context_loss_per_hop,
                    "latency_ms_per_hop": args.latency_ms_per_hop,
                }
            )
            return _emit(result, bool(args.json))

        p_topo = fl_sub.add_parser(
            "audit-topology",
            help="Audit multi-agent handoff tax and Conway role boundaries.",
        )
        p_topo.add_argument("--steps-file", default=None)
        p_topo.add_argument("--steps-json", default=None)
        p_topo.add_argument("--context-loss-per-hop", type=float, default=0.12)
        p_topo.add_argument("--latency-ms-per-hop", type=float, default=1800.0)
        p_topo.add_argument("--json", action="store_true")
        p_topo.set_defaults(func=_run_audit_topology_cli)

        p_fsm = fl_sub.add_parser("verify-fsm", help="Verify Fleet lifecycle FSM reachability via StateFuzz.")
        p_fsm.add_argument("--force-fallback", action="store_true")
        p_fsm.add_argument("--json", action="store_true")
        p_fsm.set_defaults(func=lambda a: _emit(_handle_mcp_team_fleet({"action": "verify_fsm", "force_fallback": bool(a.force_fallback)}), a.json))

        return ["team-fleet"]

    @hookimpl
    def register_agents(self) -> list[dict[str, Any]]:
        """Expose all 50 public-safe specialist subagent personas (`agents/*.md`)."""
        return [dict(agent) for agent in SPECIALIST_AGENTS]

    @hookimpl
    def register_skill_chains(self) -> list[dict[str, Any]]:
        """Expose 3 multi-agent orchestration skill chains (2 eloquence-gated, 1 internal)."""
        return [
            {
                "chain_id": "multi-agent-parliament-public",
                "pack": PACK_NAME,
                "modality": "desired",
                "skills": [
                    "battery-multi-agent",
                    "parallel-agent-orchestration",
                    "parliamentary-debate",
                    "rostra-debate",
                    "eloquence-forensic-debate",
                ],
                "terminal_skill": "eloquence-forensic-debate",
                "eloquence_gate": True,
                "trigger_keywords": ["parliament", "debate", "adjudicate"],
                "description": (
                    "Convene a multi-faction technical debate with formal cross-examination "
                    "and forensic eloquence adjudication."
                ),
            },
            {
                "chain_id": "multi-agent-divergent-brief-public",
                "pack": PACK_NAME,
                "modality": "possible",
                "skills": [
                    "battery-multi-agent",
                    "grill-with-docs",
                    "agentic-eval",
                    "rostra-debate",
                    "eloquence-storytelling-dramaturgy",
                ],
                "terminal_skill": "eloquence-storytelling-dramaturgy",
                "eloquence_gate": True,
                "trigger_keywords": ["divergent", "ideation", "narrative-pitch"],
                "description": (
                    "Synthesize divergent multi-lens ideation into an evaluated, audience-ready "
                    "narrative brief."
                ),
            },
            {
                "chain_id": "multi-agent-bernstein-dispatch-internal",
                "pack": PACK_NAME,
                "modality": "universal",
                "skills": [
                    "battery-multi-agent",
                    "parallel-agent-orchestration",
                    "fleet-orchestration",
                    "roster-orchestrator",
                    "evidence-review",
                ],
                "terminal_skill": "evidence-review",
                "eloquence_gate": False,
                "trigger_keywords": ["bernstein", "swarm-dispatch", "wave-plan"],
                "description": (
                    "Internal parallel wave dispatch proving write-set disjointness and "
                    "independent verifier sign-off."
                ),
            },
            {
                "chain_id": "fleet-wave-convergence-internal",
                "pack": PACK_NAME,
                "modality": "universal",
                "skills": [
                    "battery-multi-agent",
                    "fleet-orchestration",
                    "parallel-agent-orchestration",
                ],
                "terminal_skill": "fleet-orchestration",
                "eloquence_gate": False,
                "trigger_keywords": ["fleet", "convoy", "pool", "merge-queue"],
                "description": (
                    "Internal Fleet convoy execution, worker pool reconciliation, and disjoint merge queue convergence."
                ),
            },
        ]

    @hookimpl
    def register_host_assets(self) -> dict[str, Any]:
        """Register bounded host skill, conditional rules, and 50 specialist agent personas."""
        return {
            "pack": PACK_NAME,
            "tier": "battery",
            "protocol": PACK_PROTOCOL,
            "skills": ["skills/battery-multi-agent/SKILL.md"],
            "rules": [
                "rules/battery-multi-agent.md",
                "rules/subagent-permissions-and-scoping.md",
                "rules/hierarchical-subagents-and-prestage.md",
                "rules/handoff-tax-and-role-boundaries.md",
            ],
            "agents": list(SPECIALIST_AGENT_PATHS),
            "workflows": [],
            "hooks": [],
            "max_hook_chars": MAX_HOOK_CHARS,
        }

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Register battery-multi-agent Open Factory Spec production line metadata."""
        return [
            {
                "line_id": "battery-multi-agent-line",
                "id": "battery-multi-agent-line",
                "name": "battery-multi-agent-line",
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
