"""Self-contained harness-pack/v1.1 plugin for Spec-Driven Development and ISO-29148 EARS."""

from __future__ import annotations

import json
import re
from collections.abc import Callable, Mapping, Sequence
from typing import TYPE_CHECKING, Any, TypeVar

from .evidence_review import (
    classify_change_risk,
    evaluate_two_axis_review,
)
from .performance_spec import (
    audit_staged_feature_ledger,
    validate_performance_spec,
)
from .spec_dag import (
    SpecDAGWavePlanner,
    SpecTicket,
    split_spec_to_tickets,
)
from .speckit import (
    PROPOSAL_RATIONALE_LAYERS,
    render_proposal_rationale_template,
    verify_proposal_rationale,
)
from .transportive import build_context_map_from_goal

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


PACK_NAME = "battery-sdd"
PACK_VERSION = "2.5.0"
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

FIVE_ON_TRIGGERS: tuple[str, ...] = (
    "new_feature",
    "public_api_change",
    "schema_migration",
    "security_boundary",
    "multi_file_refactor",
)

FOUR_OFF_BYPASSES: tuple[str, ...] = (
    "typo_only",
    "comment_only",
    "format_only",
    "single_line_log",
)

_WEAK_MODAL_RE = re.compile(r"\b(?:should|may|might|could)\b", re.IGNORECASE)
_COMPLEX_RE = re.compile(
    r"^(?:WHILE|WHERE)\s+(?P<context>.+?),?\s+(?:WHEN|IF)\s+(?P<trigger>.+?),?\s+"
    r"(?:THEN\s+)?THE\s+(?P<system>[A-Za-z0-9_ .-]+?)\s+SHALL\s+(?P<response>.+?)\.?$",
    re.IGNORECASE,
)
_UNWANTED_RE = re.compile(
    r"^IF\s+(?P<condition>.+?),?\s+(?:THEN\s+)?THE\s+(?P<system>[A-Za-z0-9_ .-]+?)\s+"
    r"SHALL\s+(?P<response>.+?)\.?$",
    re.IGNORECASE,
)
_EVENT_RE = re.compile(
    r"^WHEN\s+(?P<trigger>.+?),?\s+THE\s+(?P<system>[A-Za-z0-9_ .-]+?)\s+"
    r"SHALL\s+(?P<response>.+?)\.?$",
    re.IGNORECASE,
)
_STATE_RE = re.compile(
    r"^WHILE\s+(?P<state>.+?),?\s+THE\s+(?P<system>[A-Za-z0-9_ .-]+?)\s+"
    r"SHALL\s+(?P<response>.+?)\.?$",
    re.IGNORECASE,
)
_OPTIONAL_RE = re.compile(
    r"^WHERE\s+(?P<feature>.+?),?\s+THE\s+(?P<system>[A-Za-z0-9_ .-]+?)\s+"
    r"SHALL\s+(?P<response>.+?)\.?$",
    re.IGNORECASE,
)
_UBIQUITOUS_RE = re.compile(
    r"^THE\s+(?P<system>[A-Za-z0-9_ .-]+?)\s+SHALL\s+(?P<response>.+?)\.?$",
    re.IGNORECASE,
)

_PATTERN_SPECS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("complex", _COMPLEX_RE),
    ("unwanted_behavior", _UNWANTED_RE),
    ("event_driven", _EVENT_RE),
    ("state_driven", _STATE_RE),
    ("optional_feature", _OPTIONAL_RE),
    ("ubiquitous", _UBIQUITOUS_RE),
)


def validate_ears_criterion(text: str) -> dict[str, Any]:
    """Validate one acceptance criterion against ISO-29148 EARS syntax."""
    cleaned = " ".join(text.strip().split())
    errors: list[str] = []
    if not cleaned:
        return {
            "valid": False,
            "pattern": None,
            "system": None,
            "response": None,
            "errors": ["empty_criterion"],
            "text": "",
        }

    if "SHALL" not in cleaned.upper():
        errors.append("missing_shall_clause")
    if _WEAK_MODAL_RE.search(cleaned):
        errors.append("ambiguous_modal_verb")

    for pattern_name, regex in _PATTERN_SPECS:
        match = regex.fullmatch(cleaned)
        if match is not None:
            system_name = match.group("system").strip()
            response_text = match.group("response").strip()
            if not system_name:
                errors.append("missing_system_subject")
            if len(response_text) < 3:
                errors.append("empty_system_response")
            return {
                "valid": len(errors) == 0,
                "pattern": pattern_name,
                "system": system_name,
                "response": response_text,
                "errors": errors,
                "text": cleaned,
            }

    errors.append("invalid_ears_structure")
    return {
        "valid": False,
        "pattern": None,
        "system": None,
        "response": None,
        "errors": sorted(set(errors)),
        "text": cleaned,
    }


def validate_ears_spec(criteria: Sequence[str]) -> dict[str, Any]:
    """Validate a sequence of ISO-29148 EARS acceptance criteria."""
    results = [validate_ears_criterion(item) for item in criteria]
    valid_count = sum(1 for item in results if item["valid"])
    total = len(results)
    invalid_count = total - valid_count
    pass_rate = round((valid_count / total) * 100.0, 2) if total > 0 else 0.0
    return {
        "valid": total > 0 and invalid_count == 0,
        "total": total,
        "valid_count": valid_count,
        "invalid_count": invalid_count,
        "pass_rate": pass_rate,
        "results": results,
    }


def evaluate_sdd_gate(change_profile: Mapping[str, Any]) -> dict[str, Any]:
    """Evaluate 5-ON / 4-OFF Spec-Driven Development change gating."""
    active_on = sorted(
        flag for flag in FIVE_ON_TRIGGERS if bool(change_profile.get(flag, False))
    )
    active_off = sorted(
        flag for flag in FOUR_OFF_BYPASSES if bool(change_profile.get(flag, False))
    )

    if active_on:
        return {
            "sdd_required": True,
            "mode": "spec_required",
            "active_on_triggers": active_on,
            "active_off_bypasses": active_off,
            "reason": "One or more 5-ON triggers require spec.md, plan.md, and tasks.md.",
        }
    if active_off:
        return {
            "sdd_required": False,
            "mode": "fast_track",
            "active_on_triggers": [],
            "active_off_bypasses": active_off,
            "reason": "Change matches strictly 4-OFF low-risk maintenance criteria.",
        }
    return {
        "sdd_required": True,
        "mode": "spec_required",
        "active_on_triggers": [],
        "active_off_bypasses": [],
        "reason": "Fail-safe default requires a specification when no 4-OFF flag applies.",
    }


def render_sdd_template(template_name: str, title: str = "Feature Change") -> str:
    """Render a deterministic SDD template (`spec`, `plan`, or `tasks`)."""
    safe_title = title.strip() or "Feature Change"
    key = template_name.strip().lower()
    if key == "spec":
        return (
            f"# Specification: {safe_title}\n\n"
            "## 1. Problem and First-Principles Rationale\n\n"
            "- **Baseline Constraint:** State the measurable defect or missing capability.\n"
            "- **Non-Goals:** List explicit out-of-scope surfaces.\n\n"
            "## 2. ISO-29148 EARS Acceptance Criteria\n\n"
            "- WHEN a caller invokes the interface, THE SYSTEM SHALL return a typed receipt.\n"
            "- IF input validation fails, THEN THE SYSTEM SHALL reject the request with exit code 1.\n"
        )
    if key == "plan":
        return (
            f"# Implementation Plan: {safe_title}\n\n"
            "## 1. Architecture and Seam Boundaries\n\n"
            "- **Owned Write Set:** Enumerate exact files modified in this change.\n"
            "- **Verification Plan:** Specify automated unit, type, and security checks.\n"
        )
    if key == "tasks":
        return (
            f"# Task Checklist: {safe_title}\n\n"
            "1. Author failing Red test cases mapped to every EARS criterion.\n"
            "2. Implement minimal Green production code passing strict type checks.\n"
            "3. Run independent verification (`author != verifier`) and seal receipt.\n"
        )
    raise ValueError(f"Unknown SDD template {template_name!r}: expected 'spec', 'plan', or 'tasks'")


def _handle_mcp_validate_ears(arguments: dict[str, Any]) -> dict[str, Any]:
    """Handle JSON-RPC calls to battery_sdd_validate_ears."""
    out: dict[str, Any] = {"pack": PACK_NAME, "protocol": PACK_PROTOCOL}
    if "criteria" in arguments and isinstance(arguments["criteria"], list):
        criteria_list = [str(item) for item in arguments["criteria"]]
        out["ears"] = validate_ears_spec(criteria_list)
    elif "text" in arguments and isinstance(arguments["text"], str):
        lines = [line for line in arguments["text"].splitlines() if line.strip()]
        if len(lines) <= 1:
            out["ears"] = validate_ears_criterion(arguments["text"])
        else:
            out["ears"] = validate_ears_spec(lines)
    if "change_profile" in arguments and isinstance(arguments["change_profile"], Mapping):
        out["sdd_gate"] = evaluate_sdd_gate(arguments["change_profile"])
    if "template" in arguments and isinstance(arguments["template"], str):
        out["rendered_template"] = render_sdd_template(
            arguments["template"],
            title=str(arguments.get("title", "Feature Change")),
        )
    if "performance_spec" in arguments and isinstance(arguments["performance_spec"], Mapping):
        out["performance_spec"] = validate_performance_spec(arguments["performance_spec"])
    if "feature_ledger" in arguments and isinstance(arguments["feature_ledger"], Mapping):
        ledger = arguments["feature_ledger"]
        raw_features = ledger.get("features")
        features_seq = [f for f in raw_features if isinstance(f, Mapping)] if isinstance(raw_features, list) else []
        raw_hooks = ledger.get("registered_hooks")
        hooks_seq = [str(h) for h in raw_hooks] if isinstance(raw_hooks, list) else ()
        raw_docs = ledger.get("referenced_docs")
        docs_seq = [str(d) for d in raw_docs] if isinstance(raw_docs, list) else None
        out["feature_ledger"] = audit_staged_feature_ledger(
            features_seq,
            plan_text=str(ledger.get("plan_text", "")),
            registered_hooks=hooks_seq,
            referenced_docs=docs_seq,
            auto_push_before_review=bool(ledger.get("auto_push_before_review", False)),
        )
    if len(out) == 2:
        out["error"] = (
            "Provide 'text', 'criteria', 'change_profile', 'template', "
            "'performance_spec', or 'feature_ledger'."
        )
        out["valid"] = False
    else:
        checks = []
        for key in ("ears", "performance_spec", "feature_ledger"):
            sub = out.get(key)
            if isinstance(sub, dict):
                checks.append(bool(sub.get("valid", True)))
        out["valid"] = all(checks) if checks else True
    return out


def _handle_mcp_sdd_spec_toolkit(arguments: dict[str, Any]) -> dict[str, Any]:
    """Unified handler for SDD rationale, DAG planning, transportive AI, and evidence review."""
    action = str(arguments.get("action", "rationale")).strip().lower()
    if action == "dag":
        raw_tickets = arguments.get("tickets")
        if isinstance(raw_tickets, list) and raw_tickets:
            tickets = [
                SpecTicket(
                    id=str(t.get("id", "")),
                    title=str(t.get("title", "")),
                    blocked_by=tuple(t.get("blocked_by", ())),
                    reads=tuple(t.get("reads", ())),
                    writes=tuple(t.get("writes", ())),
                )
                for t in raw_tickets
                if isinstance(t, Mapping)
            ]
            return SpecDAGWavePlanner.plan_waves(tickets)
        features = [str(f) for f in (arguments.get("features") or ["core"])]
        return split_spec_to_tickets(
            str(arguments.get("title", "Feature")),
            features,
            mode=str(arguments.get("mode", "tracer_bullet")),
        )
    if action == "transport":
        goal = str(arguments.get("goal", "Verify context transport"))
        contexts = arguments.get("contexts")
        ctx_list = [str(c) for c in contexts] if isinstance(contexts, list) else None
        gmap = build_context_map_from_goal(goal, contexts=ctx_list)
        return {
            "contexts": sorted(gmap.category.objects),
            "morphisms_count": len(gmap.category.morphisms),
            "laws_count": len(gmap.functor.laws),
            "total_objects": len(gmap.total_objects()),
        }
    if action == "review":
        files = [str(f) for f in (arguments.get("changed_files") or [])]
        risk = classify_change_risk(
            files,
            behind_flag=bool(arguments.get("behind_flag", False)),
            touches_money_or_auth=bool(arguments.get("touches_money_or_auth", False)),
        )
        two_axis = evaluate_two_axis_review(
            arguments.get("standards_findings") or [],
            arguments.get("spec_findings") or [],
        )
        return {"risk": risk, "two_axis": two_axis.to_dict()}

    text = str(arguments.get("text", ""))
    if not text and arguments.get("render_template"):
        return {
            "template": render_proposal_rationale_template(
                title=str(arguments.get("title", "Engineering Proposal"))
            ),
            "layers_count": len(PROPOSAL_RATIONALE_LAYERS),
        }
    return verify_proposal_rationale(text).to_dict()


def _cmd_sdd_toolkit(
    args: Any,
    _config: Any,
    _registry: Any,
    out_stream: Any,
) -> int:
    """CLI handler for `sdd-toolkit`."""
    payload: dict[str, Any] = {
        "action": getattr(args, "action", "rationale"),
        "text": getattr(args, "text", ""),
        "goal": getattr(args, "goal", ""),
        "title": getattr(args, "title", "Feature"),
    }
    res = _handle_mcp_sdd_spec_toolkit(payload)
    out_stream.write(json.dumps(res, ensure_ascii=True, indent=2) + "\n")
    return 0


class BatterySddPlugin:
    """HarnessPack v1 plugin for Spec-Driven Development and ISO-29148 EARS."""

    name = PACK_NAME
    version = PACK_VERSION
    tier = "battery"
    pack_protocol = PACK_PROTOCOL
    private_quarantined = False
    allow_public_release = True

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose battery_sdd_validate_ears and sdd_spec_toolkit to MCP servers."""
        return [
            {
                "name": "battery_sdd_validate_ears",
                "description": (
                    "Validate ISO-29148 EARS acceptance criteria, evaluate 5-ON/4-OFF SDD gates, "
                    "and render deterministic SDD templates."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "text": {"type": "string"},
                        "criteria": {"type": "array", "items": {"type": "string"}},
                        "change_profile": {"type": "object"},
                        "template": {"type": "string", "enum": ["spec", "plan", "tasks"]},
                        "title": {"type": "string"},
                        "performance_spec": {"type": "object"},
                        "feature_ledger": {"type": "object"},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_mcp_validate_ears,
                "source": PACK_NAME,
            },
            {
                "name": "sdd_spec_toolkit",
                "description": "Run SDD rationale, DAG wave planner, transportive map, or 2-axis review.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "action": {
                            "type": "string",
                            "enum": ["rationale", "dag", "transport", "review"],
                        },
                        "text": {"type": "string"},
                        "title": {"type": "string"},
                        "goal": {"type": "string"},
                        "render_template": {"type": "boolean"},
                        "features": {"type": "array", "items": {"type": "string"}},
                        "tickets": {"type": "array", "items": {"type": "object"}},
                        "contexts": {"type": "array", "items": {"type": "string"}},
                        "changed_files": {"type": "array", "items": {"type": "string"}},
                        "standards_findings": {"type": "array", "items": {"type": "object"}},
                        "spec_findings": {"type": "array", "items": {"type": "object"}},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_mcp_sdd_spec_toolkit,
                "source": PACK_NAME,
            },
        ]

    @hookimpl
    def register_cli_commands(self, subparsers: Any) -> list[str]:
        """Register `sdd-toolkit` CLI subcommand."""
        p = subparsers.add_parser(
            "sdd-toolkit",
            help="Run SDD rationale, DAG planner, transportive map, or 2-axis review.",
        )
        p.add_argument("--action", choices=["rationale", "dag", "transport", "review"], default="rationale")
        p.add_argument("--text", default="", help="Markdown rationale or spec text.")
        p.add_argument("--goal", default="Verify context transport", help="Goal for transport map.")
        p.add_argument("--title", default="Feature", help="Title for spec/rationale.")
        p.set_defaults(_handler=_cmd_sdd_toolkit)
        return ["sdd-toolkit"]

    @hookimpl
    def register_fastapi_routers(self) -> list[tuple[str, Any]]:
        """Expose optional FastAPI router under `/api/v1/packs/battery-sdd`."""
        try:
            from fastapi import APIRouter
        except ImportError:
            return []

        router = APIRouter()

        @router.get("/status")
        def _status() -> dict[str, Any]:
            return {
                "pack": PACK_NAME,
                "version": PACK_VERSION,
                "rationale_layers": len(PROPOSAL_RATIONALE_LAYERS),
            }

        @router.post("/rationale")
        def _rationale(payload: dict[str, Any]) -> dict[str, Any]:
            return _handle_mcp_sdd_spec_toolkit({"action": "rationale", **payload})

        @router.post("/dag-plan")
        def _dag_plan(payload: dict[str, Any]) -> dict[str, Any]:
            return _handle_mcp_sdd_spec_toolkit({"action": "dag", **payload})

        @router.post("/review")
        def _review(payload: dict[str, Any]) -> dict[str, Any]:
            return _handle_mcp_sdd_spec_toolkit({"action": "review", **payload})

        return [(PACK_NAME, router)]

    @hookimpl
    def register_skill_chains(self) -> list[dict[str, Any]]:
        """Expose 3 SDD specification and delivery skill chains (2 eloquence-gated, 1 internal)."""
        return [
            {
                "chain_id": "sdd-feature-delivery-public",
                "pack": PACK_NAME,
                "modality": "universal",
                "skills": [
                    "battery-sdd",
                    "classic-tdd",
                    "evidence-review",
                    "rostra-debate",
                    "eloquence-executive-memo",
                ],
                "terminal_skill": "eloquence-executive-memo",
                "eloquence_gate": True,
                "trigger_keywords": ["spec", "ears", "feature-delivery"],
                "description": (
                    "Deliver a spec-locked feature with Classic TDD, evidence review, and "
                    "executive-ready release summary."
                ),
            },
            {
                "chain_id": "sdd-architecture-rfc-public",
                "pack": PACK_NAME,
                "modality": "usual",
                "skills": [
                    "battery-sdd",
                    "decision-making-architect",
                    "proposal-rationale-software-engineering",
                    "rostra-debate",
                    "eloquence-academic-editorial",
                ],
                "terminal_skill": "eloquence-academic-editorial",
                "eloquence_gate": True,
                "trigger_keywords": ["rfc", "adr", "design-spec"],
                "description": (
                    "Author a 5-layer software engineering RFC/ADR validated by adversarial "
                    "debate and editorial rigor."
                ),
            },
            {
                "chain_id": "sdd-bugfix-delta-internal",
                "pack": PACK_NAME,
                "modality": "usual",
                "skills": [
                    "battery-sdd",
                    "systematic-build-debugger",
                    "classic-tdd",
                    "evidence-review",
                ],
                "terminal_skill": "evidence-review",
                "eloquence_gate": False,
                "trigger_keywords": ["bugfix", "delta-spec", "regression"],
                "description": (
                    "Internal bugfix loop combining SHALL CONTINUE TO delta specs, systematic "
                    "debugging, and test verification."
                ),
            },
        ]

    @hookimpl
    def register_host_assets(self) -> dict[str, Any]:
        """Register bounded host skill and conditional rule assets (<= 8000 chars each)."""
        return {
            "pack": PACK_NAME,
            "tier": "battery",
            "protocol": PACK_PROTOCOL,
            "skills": ["skills/battery-sdd/SKILL.md"],
            "rules": [
                "rules/battery-sdd.md",
                "rules/ears-traceability-and-bssn.md",
                "rules/plan-fuzz-state-machine.md",
            ],
            "agents": [],
            "workflows": [],
            "hooks": [],
            "max_hook_chars": MAX_HOOK_CHARS,
        }

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Register battery-sdd Open Factory Spec production line metadata."""
        return [
            {
                "line_id": "battery-sdd-line",
                "id": "battery-sdd-line",
                "name": "battery-sdd-line",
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
