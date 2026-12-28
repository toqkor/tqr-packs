"""7-phase DDD Event Storming board validator and AI facilitator autonomy trigger."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

EVENT_STORMING_PHASES: tuple[str, ...] = (
    "chaotic_exploration",
    "timeline_enforcement",
    "pivotal_events",
    "commands_and_actors",
    "aggregates_and_policies",
    "read_models_and_hotspots",
    "bounded_contexts",
)

_PHASE_INDEX: dict[str, int] = {phase: idx for idx, phase in enumerate(EVENT_STORMING_PHASES)}


def validate_event_storming_board(board: Mapping[str, Any]) -> dict[str, Any]:
    """Validate a 7-phase DDD Event Storming board (events, commands, policies, hotspots, contexts)."""
    violations: list[str] = []
    phase = str(board.get("phase", "")).strip().lower()
    if phase not in _PHASE_INDEX:
        violations.append(f"ES_UNKNOWN_PHASE:{phase}")
        phase_idx = 0
    else:
        phase_idx = _PHASE_INDEX[phase]

    raw_events = board.get("events") or ()
    events = [e for e in raw_events if isinstance(e, Mapping)] if isinstance(raw_events, (list, tuple)) else []
    raw_commands = board.get("commands") or ()
    commands = [c for c in raw_commands if isinstance(c, Mapping)] if isinstance(raw_commands, (list, tuple)) else []
    raw_policies = board.get("policies") or ()
    policies = [p for p in raw_policies if isinstance(p, Mapping)] if isinstance(raw_policies, (list, tuple)) else []
    raw_hotspots = board.get("hotspots") or ()
    hotspots = [h for h in raw_hotspots if isinstance(h, Mapping)] if isinstance(raw_hotspots, (list, tuple)) else []
    raw_contexts = board.get("bounded_contexts") or ()
    contexts = [c for c in raw_contexts if isinstance(c, Mapping)] if isinstance(raw_contexts, (list, tuple)) else []

    if not events:
        violations.append("ES_NO_DOMAIN_EVENTS")

    event_ids: set[str] = set()
    last_order: int | None = None
    for idx, ev in enumerate(events):
        ev_id = str(ev.get("id", "")).strip()
        label = str(ev.get("label", "")).strip()
        if not ev_id or not label:
            violations.append(f"ES_MALFORMED_EVENT:{idx}")
            continue
        if ev_id in event_ids:
            violations.append(f"ES_DUPLICATE_EVENT_ID:{ev_id}")
        event_ids.add(ev_id)
        if phase_idx >= _PHASE_INDEX["timeline_enforcement"]:
            order = ev.get("order")
            if isinstance(order, bool) or not isinstance(order, int):
                violations.append(f"ES_MISSING_TIMELINE_ORDER:{ev_id}")
            elif last_order is not None and order < last_order:
                violations.append(f"ES_NON_MONOTONIC_TIMELINE:{ev_id}")
            else:
                last_order = order

    if phase_idx >= _PHASE_INDEX["pivotal_events"] and not any(
        bool(ev.get("pivotal", False)) for ev in events
    ):
        violations.append("ES_NO_PIVOTAL_EVENTS")

    command_ids: set[str] = set()
    for idx, cmd in enumerate(commands):
        cid = str(cmd.get("id", "")).strip() or f"cmd-{idx}"
        command_ids.add(cid)
        actor = str(cmd.get("actor", "")).strip()
        target_ev = str(cmd.get("emits_event", "")).strip()
        if not actor:
            violations.append(f"ES_COMMAND_MISSING_ACTOR:{cid}")
        if target_ev and target_ev not in event_ids:
            violations.append(f"ES_ORPHAN_COMMAND_TARGET:{cid}:{target_ev}")

    for idx, pol in enumerate(policies):
        pid = str(pol.get("id", "")).strip() or f"policy-{idx}"
        when_ev = str(pol.get("when_event", "")).strip()
        then_cmd = str(pol.get("then_command", "")).strip()
        if not when_ev or when_ev not in event_ids:
            violations.append(f"ES_POLICY_UNKNOWN_TRIGGER_EVENT:{pid}")
        if not then_cmd or (command_ids and then_cmd not in command_ids):
            violations.append(f"ES_POLICY_UNKNOWN_COMMAND:{pid}")

    aggregate_owners: dict[str, str] = {}
    for idx, ctx in enumerate(contexts):
        ctx_name = str(ctx.get("name", "")).strip() or f"context-{idx}"
        raw_aggs = ctx.get("aggregates") or ()
        if isinstance(raw_aggs, (list, tuple)):
            for agg in raw_aggs:
                agg_name = str(agg).strip()
                if not agg_name:
                    continue
                prev = aggregate_owners.get(agg_name)
                if prev is not None and prev != ctx_name:
                    violations.append(f"ES_DUPLICATE_AGGREGATE_OWNER:{agg_name}:{prev}:{ctx_name}")
                else:
                    aggregate_owners[agg_name] = ctx_name

    unresolved_hotspots = [
        str(h.get("id") or h.get("label") or f"hotspot-{idx}")
        for idx, h in enumerate(hotspots)
        if not bool(h.get("resolved", False))
    ]

    return {
        "valid": len(violations) == 0,
        "phase": phase,
        "counts": {
            "events": len(events),
            "commands": len(commands),
            "policies": len(policies),
            "hotspots": len(hotspots),
            "bounded_contexts": len(contexts),
        },
        "unresolved_hotspots": unresolved_hotspots,
        "violations": sorted(set(violations)),
    }


def evaluate_facilitator_autonomy_trigger(session: Mapping[str, Any]) -> dict[str, Any]:
    """Determine when an AI Event Storming facilitator should stay silent, probe, escalate, or advance."""
    idle_seconds = max(0, int(session.get("idle_seconds", 0)))
    seconds_since_ai = max(0, int(session.get("seconds_since_last_ai_turn", 999)))
    min_cooldown = max(1, int(session.get("min_cooldown_seconds", 60)))
    critical_hotspots = max(0, int(session.get("unresolved_critical_hotspots", 0)))
    conflicting_aggregates = max(0, int(session.get("conflicting_aggregates", 0)))
    orphan_commands = max(0, int(session.get("orphan_commands", 0)))
    duplicate_events = max(0, int(session.get("duplicate_events", 0)))
    phase_exit_ready = bool(session.get("phase_exit_criteria_met", False))

    if critical_hotspots > 0 or conflicting_aggregates > 0:
        return {
            "action": "hotspot_escalation",
            "speak": True,
            "reason": "Critical hotspot or conflicting aggregate ownership requires facilitator alignment.",
        }

    if seconds_since_ai < min_cooldown:
        return {
            "action": "silent_observer",
            "speak": False,
            "reason": "Anti-dominance cooldown active; let human domain experts lead.",
        }

    if phase_exit_ready:
        return {
            "action": "phase_advance",
            "speak": True,
            "reason": "Current phase exit criteria satisfied with zero critical hotspots.",
        }

    if idle_seconds >= 45 or orphan_commands > 0 or duplicate_events > 0:
        return {
            "action": "gentle_probe",
            "speak": True,
            "reason": "Board shows stall or structural gap (orphan command/duplicate event); ask one focused Socratic question.",
        }

    return {
        "action": "silent_observer",
        "speak": False,
        "reason": "Session flowing productively; no intervention needed.",
    }
