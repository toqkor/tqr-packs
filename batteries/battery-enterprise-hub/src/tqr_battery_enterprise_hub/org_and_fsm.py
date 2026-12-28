"""Dual-Axis Org Chart, Elastic Pod Composer (<=156 capacity, span <=7), and 11-State 7-Law FSM."""

from __future__ import annotations

import hashlib
import json
import time
from collections import deque
from collections.abc import Iterable, Mapping
from dataclasses import asdict, dataclass, field
from enum import Enum, StrEnum
from typing import Any

from .agents_catalog import ENTERPRISE_AGENTS

MAX_SPAN_OF_CONTROL = 7
MAX_WORKFORCE_CAPACITY = 156


class OrgEchelon(StrEnum):
    """Vertical reporting echelons in the enterprise hierarchy."""

    BOARD_FOUNDER = "BOARD_FOUNDER"
    C_SUITE = "C_SUITE"
    VP_DIRECTOR = "VP_DIRECTOR"
    PRINCIPAL_STAFF = "PRINCIPAL_STAFF"
    SQUAD_SPECIALIST = "SQUAD_SPECIALIST"


class OperatingModel(StrEnum):
    """Supported enterprise operating models."""

    B2B_SAAS = "b2b_saas"
    OPEN_CORE_OSS = "open_core_oss"
    AUTONOMOUS_MICRO_VENTURE = "autonomous_micro_venture"
    ENTERPRISE_CONSULTING = "enterprise_consulting"
    PUBLIC_KNOWLEDGE_PORTAL = "public_knowledge_portal"
    DEEP_TECH_RD_IP = "deep_tech_rd_ip"
    WEALTH_TREASURY_OFFICE = "wealth_treasury_office"
    CRISIS_TURNAROUND = "crisis_turnaround"


class RiskRegime(StrEnum):
    """Governance and compliance risk regimes."""

    LOW_EXPLORATORY = "low_exploratory"
    STANDARD_TWO_WAY = "standard_two_way"
    HIGH_REGULATED_COMPLIANCE = "high_regulated_compliance"
    CRISIS_ZERO_TRUST = "crisis_zero_trust"


class ScaleMode(StrEnum):
    """Elastic organizational scaling presets (1..156 AI agents)."""

    SOLO_LEAN = "solo_lean"
    STARTUP_POD = "startup_pod"
    GROWTH_MATRIX = "growth_matrix"
    FORTUNE500_ENTERPRISE = "fortune500_enterprise"


def _serialize_value(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if hasattr(value, "to_dict") and callable(value.to_dict):
        return value.to_dict()
    if isinstance(value, list):
        return [_serialize_value(item) for item in value]
    if isinstance(value, tuple):
        return [_serialize_value(item) for item in value]
    if isinstance(value, dict):
        return {str(k): _serialize_value(v) for k, v in value.items()}
    return value


@dataclass
class CommunicationRule:
    """Formal communication protocol edge between two organizational counterparties."""

    counterparty: str
    channel: str
    triggers: list[str] = field(default_factory=list)
    escalation_sla: str = "4h"
    door_policy: str = "TWO_WAY_DOOR"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class CorporateRoleSpec:
    """Full dual-axis specification for a single corporate role node."""

    role_id: str
    title: str
    echelon: OrgEchelon
    department: str
    reports_to: str | None
    min_subordinates: int = 0
    max_subordinates: int = MAX_SPAN_OF_CONTROL
    default_subordinates: int = 0
    horizontal_peers: list[str] = field(default_factory=list)
    guilds: list[str] = field(default_factory=list)
    model_tier: str = "sonnet"
    risk_door: str = "TWO_WAY_DOOR"
    write_access: bool = False
    veto_authority: bool = False
    agent_file: str | None = None
    communication_with_founder: CommunicationRule | None = None
    communication_with_peers: list[CommunicationRule] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "role_id": self.role_id,
            "title": self.title,
            "echelon": self.echelon.value if isinstance(self.echelon, Enum) else self.echelon,
            "department": self.department,
            "reports_to": self.reports_to,
            "min_subordinates": self.min_subordinates,
            "max_subordinates": self.max_subordinates,
            "default_subordinates": self.default_subordinates,
            "horizontal_peers": list(self.horizontal_peers),
            "guilds": list(self.guilds),
            "model_tier": self.model_tier,
            "risk_door": self.risk_door,
            "write_access": self.write_access,
            "veto_authority": self.veto_authority,
            "agent_file": self.agent_file,
            "communication_with_founder": _serialize_value(self.communication_with_founder),
            "communication_with_peers": _serialize_value(self.communication_with_peers),
        }


@dataclass
class SquadPodSpec:
    """Elastic, composed cross-functional pod topology."""

    pod_id: str
    mission: str
    operating_model: OperatingModel
    risk_regime: RiskRegime
    scale_mode: ScaleMode
    executive_sponsor: str
    pod_lead: str
    members: list[str] = field(default_factory=list)
    active_guilds: list[str] = field(default_factory=list)
    wip_limit: int = 3
    span_map: dict[str, list[str]] = field(default_factory=dict)
    workflows: list[str] = field(default_factory=list)
    communication_edges: list[dict[str, Any]] = field(default_factory=list)
    governance_invariants: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "pod_id": self.pod_id,
            "mission": self.mission,
            "operating_model": self.operating_model.value,
            "risk_regime": self.risk_regime.value,
            "scale_mode": self.scale_mode.value,
            "executive_sponsor": self.executive_sponsor,
            "pod_lead": self.pod_lead,
            "members": list(self.members),
            "active_guilds": list(self.active_guilds),
            "wip_limit": self.wip_limit,
            "span_map": {k: list(v) for k, v in self.span_map.items()},
            "workflows": list(self.workflows),
            "communication_edges": _serialize_value(self.communication_edges),
            "governance_invariants": list(self.governance_invariants),
        }


HORIZONTAL_GUILDS: dict[str, dict[str, Any]] = {
    "architecture": {"lead": "corp-cto", "focus": "System architecture, contracts, and APIs"},
    "security": {"lead": "corp-ciso", "focus": "Zero-leakage firewall and Gate-0 compliance"},
    "quality": {"lead": "corp-qa-director", "focus": "Holdout QA, FSM verification, and author!=verifier"},
    "delivery": {"lead": "corp-pmo-director", "focus": "Little's Law WIP limits and release cadence"},
    "knowledge": {"lead": "corp-vp-knowledge-docs", "focus": "Documentation, specs, and eloquence"},
}


def _infer_echelon(division: str, agent_id: str) -> OrgEchelon:
    div = division.lower()
    if div == "c-suite" or agent_id in {"corp-ceo", "corp-cto", "corp-ciso", "corp-clo"}:
        return OrgEchelon.C_SUITE
    if "vp" in agent_id or "director" in agent_id or div == "vp-leadership":
        return OrgEchelon.VP_DIRECTOR
    if "principal" in agent_id or "architect" in agent_id or "lead" in agent_id:
        return OrgEchelon.PRINCIPAL_STAFF
    return OrgEchelon.SQUAD_SPECIALIST


def _build_corporate_roles() -> dict[str, CorporateRoleSpec]:
    roles: dict[str, CorporateRoleSpec] = {
        "human:operator": CorporateRoleSpec(
            role_id="human:operator",
            title="Human Operator / Board Chair",
            echelon=OrgEchelon.BOARD_FOUNDER,
            department="board",
            reports_to=None,
            max_subordinates=MAX_SPAN_OF_CONTROL,
            model_tier="human",
            risk_door="ONE_WAY_DOOR",
            veto_authority=True,
        )
    }
    for _idx, agent in enumerate(ENTERPRISE_AGENTS):
        aid = str(agent["agent_id"])
        div = str(agent.get("division", "general"))
        echelon = _infer_echelon(div, aid)
        reports_to = "human:operator" if aid == "corp-ceo" else ("corp-ceo" if echelon == OrgEchelon.C_SUITE else "corp-cto")
        roles[aid] = CorporateRoleSpec(
            role_id=aid,
            title=str(agent.get("role", aid)),
            echelon=echelon,
            department=div,
            reports_to=reports_to,
            guilds=[div],
            model_tier=str(agent.get("model_tier", "sonnet")),
            risk_door="ONE_WAY_DOOR" if bool(agent.get("veto_authority", False)) else "TWO_WAY_DOOR",
            write_access=not bool(agent.get("read_only", True)),
            veto_authority=bool(agent.get("veto_authority", False)),
            agent_file=str(agent.get("path", "")),
            communication_with_founder=CommunicationRule(
                counterparty="human:operator",
                channel="async_brief",
                triggers=["one_way_door_escalation", "andon_stop"],
                escalation_sla="4h",
                door_policy="ONE_WAY_DOOR" if bool(agent.get("veto_authority", False)) else "TWO_WAY_DOOR",
            ),
        )
    return roles


CORPORATE_ROLES: dict[str, CorporateRoleSpec] = _build_corporate_roles()


def get_role(role_id: str) -> CorporateRoleSpec | None:
    return CORPORATE_ROLES.get(role_id)


def list_roles(
    echelon: str | OrgEchelon | None = None,
    department: str | None = None,
) -> list[CorporateRoleSpec]:
    echelon_val = echelon.value if isinstance(echelon, OrgEchelon) else echelon
    dept_norm = department.strip().lower() if department else None
    results: list[CorporateRoleSpec] = []
    for role in CORPORATE_ROLES.values():
        if echelon_val and role.echelon.value.lower() != str(echelon_val).strip().lower():
            continue
        if dept_norm and role.department.lower() != dept_norm:
            continue
        results.append(role)
    return results


def _build_balanced_span_map(lead: str, members: list[str]) -> dict[str, list[str]]:
    """Assign hierarchical reporting edges strictly respecting MAX_SPAN_OF_CONTROL = 7."""
    span_map: dict[str, list[str]] = {}
    subordinates = [m for m in members if m != lead]
    if not subordinates:
        return span_map
    queue: deque[str] = deque([lead])
    idx = 0
    while queue and idx < len(subordinates):
        mgr = queue.popleft()
        batch = subordinates[idx : idx + MAX_SPAN_OF_CONTROL]
        if batch:
            span_map[mgr] = list(batch)
            queue.extend(batch)
            idx += len(batch)
    return span_map


def get_org_chart() -> dict[str, Any]:
    """Return the complete dual-axis org chart snapshot."""
    echelon_counts: dict[str, int] = {}
    for role in CORPORATE_ROLES.values():
        echelon_counts[role.echelon.value] = echelon_counts.get(role.echelon.value, 0) + 1
    ai_roles = [rid for rid in CORPORATE_ROLES if rid != "human:operator"]
    span_map = _build_balanced_span_map("corp-ceo", ai_roles)
    max_span = max((len(v) for v in span_map.values()), default=0)
    return {
        "total_roles": len(CORPORATE_ROLES),
        "ai_agent_capacity": MAX_WORKFORCE_CAPACITY,
        "echelon_counts": echelon_counts,
        "max_span_of_control": max_span,
        "span_limit": MAX_SPAN_OF_CONTROL,
        "direct_reports": span_map,
        "guilds": {k: dict(v) for k, v in HORIZONTAL_GUILDS.items()},
        "roles": {k: v.to_dict() for k, v in CORPORATE_ROLES.items()},
    }


_DEFAULT_HEADCOUNT_BY_SCALE: dict[ScaleMode, int] = {
    ScaleMode.SOLO_LEAN: 1,
    ScaleMode.STARTUP_POD: 5,
    ScaleMode.GROWTH_MATRIX: 14,
    ScaleMode.FORTUNE500_ENTERPRISE: 45,
}


def compose_enterprise_topology(
    mission: str,
    operating_model: str | OperatingModel = OperatingModel.OPEN_CORE_OSS,
    risk_regime: str | RiskRegime = RiskRegime.STANDARD_TWO_WAY,
    scale_mode: str | ScaleMode = ScaleMode.STARTUP_POD,
    headcount: int | None = None,
) -> SquadPodSpec:
    """Compose an elastic dual-axis pod topology with span-of-control <= 7 and SOX separation."""
    model = operating_model if isinstance(operating_model, OperatingModel) else OperatingModel(str(operating_model).strip().lower())
    risk = risk_regime if isinstance(risk_regime, RiskRegime) else RiskRegime(str(risk_regime).strip().lower())
    scale = scale_mode if isinstance(scale_mode, ScaleMode) else ScaleMode(str(scale_mode).strip().lower())

    all_ai = [rid for rid in CORPORATE_ROLES if rid != "human:operator"]
    target_n = int(headcount) if headcount is not None else _DEFAULT_HEADCOUNT_BY_SCALE[scale]
    target_n = max(1, min(target_n, MAX_WORKFORCE_CAPACITY))

    members: list[str] = []
    for base_role in ("corp-ceo", "corp-cto", "corp-qa-director", "corp-ciso", "corp-pmo-director"):
        if base_role in CORPORATE_ROLES and len(members) < target_n and base_role not in members:
            members.append(base_role)
    for rid in all_ai:
        if len(members) >= target_n:
            break
        if rid not in members:
            members.append(rid)
    slot_idx = 1
    while len(members) < target_n:
        members.append(f"corp-pod-specialist-{slot_idx:03d}")
        slot_idx += 1

    pod_lead = members[0]
    exec_sponsor = "corp-ceo" if "corp-ceo" in members else pod_lead
    span_map = _build_balanced_span_map(pod_lead, members)
    pod_digest = hashlib.sha256(f"{mission}|{model.value}|{risk.value}|{scale.value}|{len(members)}".encode()).hexdigest()[:10]

    edges = [
        {"from": mgr, "to": sub, "channel": "vertical_command"}
        for mgr, subs in span_map.items()
        for sub in subs
    ]
    invariants = [
        f"max_span_of_control <= {MAX_SPAN_OF_CONTROL}",
        "author != verifier strictly enforced",
        "ONE_WAY_DOOR escalates to human:operator",
    ]
    return SquadPodSpec(
        pod_id=f"pod_{pod_digest}",
        mission=mission,
        operating_model=model,
        risk_regime=risk,
        scale_mode=scale,
        executive_sponsor=exec_sponsor,
        pod_lead=pod_lead,
        members=members,
        active_guilds=sorted(HORIZONTAL_GUILDS.keys()),
        wip_limit=3 if risk in {RiskRegime.HIGH_REGULATED_COMPLIANCE, RiskRegime.CRISIS_ZERO_TRUST} else 5,
        span_map=span_map,
        workflows=["enterprise_governance_fsm", "release_readiness_gate"],
        communication_edges=edges,
        governance_invariants=invariants,
    )


def to_org_mermaid(pod: SquadPodSpec | None = None) -> str:
    """Render an enterprise pod or default org chart as a Mermaid flowchart."""
    lines = ["flowchart TD"]
    span_map = pod.span_map if pod is not None else get_org_chart()["direct_reports"]
    for mgr, subs in list(span_map.items())[:12]:
        for sub in subs:
            lines.append(f'    {mgr.replace(":", "_")} --> {sub.replace(":", "_")}')
    return "\n".join(lines)


class OrgFSMState(StrEnum):
    """Formal 11-state enterprise governance & communication FSM."""

    FOUNDER_INTAKE = "FOUNDER_INTAKE"
    CSUITE_HOSHIN_ALIGNMENT = "CSUITE_HOSHIN_ALIGNMENT"
    HORIZONTAL_SQUAD_DISPATCH = "HORIZONTAL_SQUAD_DISPATCH"
    MATRIX_EXECUTION = "MATRIX_EXECUTION"
    PEER_ROSTRA_ARBITRATION = "PEER_ROSTRA_ARBITRATION"
    TOC_BOTTLENECK_RELIEF = "TOC_BOTTLENECK_RELIEF"
    ANDON_SECURITY_STOP = "ANDON_SECURITY_STOP"
    SOX_INDEPENDENT_AUDIT = "SOX_INDEPENDENT_AUDIT"
    FOUNDER_ONE_WAY_ESCALATION = "FOUNDER_ONE_WAY_ESCALATION"
    SAFE_QUARANTINE = "SAFE_QUARANTINE"
    ATTESTED_DELIVERY = "ATTESTED_DELIVERY"


ORG_FSM_ENTRY: OrgFSMState = OrgFSMState.FOUNDER_INTAKE
ORG_FSM_EXITS: frozenset[OrgFSMState] = frozenset(
    {OrgFSMState.ATTESTED_DELIVERY, OrgFSMState.SAFE_QUARANTINE}
)
MAX_CYCLE_VISITS: int = 3
MAX_TRAJECTORY_STEPS: int = 32

ORG_FSM_TRANSITIONS: dict[OrgFSMState, tuple[OrgFSMState, ...]] = {
    OrgFSMState.FOUNDER_INTAKE: (OrgFSMState.CSUITE_HOSHIN_ALIGNMENT, OrgFSMState.ANDON_SECURITY_STOP),
    OrgFSMState.CSUITE_HOSHIN_ALIGNMENT: (
        OrgFSMState.HORIZONTAL_SQUAD_DISPATCH,
        OrgFSMState.FOUNDER_ONE_WAY_ESCALATION,
        OrgFSMState.ANDON_SECURITY_STOP,
    ),
    OrgFSMState.HORIZONTAL_SQUAD_DISPATCH: (
        OrgFSMState.MATRIX_EXECUTION,
        OrgFSMState.TOC_BOTTLENECK_RELIEF,
        OrgFSMState.ANDON_SECURITY_STOP,
    ),
    OrgFSMState.MATRIX_EXECUTION: (
        OrgFSMState.SOX_INDEPENDENT_AUDIT,
        OrgFSMState.PEER_ROSTRA_ARBITRATION,
        OrgFSMState.TOC_BOTTLENECK_RELIEF,
        OrgFSMState.ANDON_SECURITY_STOP,
    ),
    OrgFSMState.PEER_ROSTRA_ARBITRATION: (
        OrgFSMState.MATRIX_EXECUTION,
        OrgFSMState.SOX_INDEPENDENT_AUDIT,
        OrgFSMState.FOUNDER_ONE_WAY_ESCALATION,
        OrgFSMState.ANDON_SECURITY_STOP,
    ),
    OrgFSMState.TOC_BOTTLENECK_RELIEF: (
        OrgFSMState.HORIZONTAL_SQUAD_DISPATCH,
        OrgFSMState.MATRIX_EXECUTION,
        OrgFSMState.FOUNDER_ONE_WAY_ESCALATION,
    ),
    OrgFSMState.ANDON_SECURITY_STOP: (
        OrgFSMState.SAFE_QUARANTINE,
        OrgFSMState.FOUNDER_ONE_WAY_ESCALATION,
        OrgFSMState.SOX_INDEPENDENT_AUDIT,
    ),
    OrgFSMState.SOX_INDEPENDENT_AUDIT: (
        OrgFSMState.ATTESTED_DELIVERY,
        OrgFSMState.MATRIX_EXECUTION,
        OrgFSMState.ANDON_SECURITY_STOP,
        OrgFSMState.FOUNDER_ONE_WAY_ESCALATION,
    ),
    OrgFSMState.FOUNDER_ONE_WAY_ESCALATION: (
        OrgFSMState.CSUITE_HOSHIN_ALIGNMENT,
        OrgFSMState.SOX_INDEPENDENT_AUDIT,
        OrgFSMState.SAFE_QUARANTINE,
        OrgFSMState.ATTESTED_DELIVERY,
    ),
    OrgFSMState.SAFE_QUARANTINE: (),
    OrgFSMState.ATTESTED_DELIVERY: (),
}

_BACK_EDGES: frozenset[tuple[OrgFSMState, OrgFSMState]] = frozenset(
    {
        (OrgFSMState.PEER_ROSTRA_ARBITRATION, OrgFSMState.MATRIX_EXECUTION),
        (OrgFSMState.TOC_BOTTLENECK_RELIEF, OrgFSMState.HORIZONTAL_SQUAD_DISPATCH),
        (OrgFSMState.SOX_INDEPENDENT_AUDIT, OrgFSMState.MATRIX_EXECUTION),
        (OrgFSMState.FOUNDER_ONE_WAY_ESCALATION, OrgFSMState.CSUITE_HOSHIN_ALIGNMENT),
    }
)


class _SplitMix64:
    def __init__(self, seed: int) -> None:
        self.state = seed & 0xFFFFFFFFFFFFFFFF

    def next_u64(self) -> int:
        self.state = (self.state + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
        z = self.state
        z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
        z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
        return (z ^ (z >> 31)) & 0xFFFFFFFFFFFFFFFF

    def rand_below(self, n: int) -> int:
        return 0 if n <= 1 else self.next_u64() % n


def _bfs_reachable(
    seeds: Iterable[OrgFSMState],
    adjacency: Mapping[OrgFSMState, Iterable[OrgFSMState]],
) -> set[OrgFSMState]:
    visited: set[OrgFSMState] = set(seeds)
    queue: deque[OrgFSMState] = deque(seeds)
    while queue:
        cur = queue.popleft()
        for nxt in adjacency[cur]:
            if nxt not in visited:
                visited.add(nxt)
                queue.append(nxt)
    return visited


def _build_reverse_adjacency(all_states: set[OrgFSMState]) -> dict[OrgFSMState, list[OrgFSMState]]:
    rev_adj: dict[OrgFSMState, list[OrgFSMState]] = {s: [] for s in all_states}
    for src, targets in ORG_FSM_TRANSITIONS.items():
        for tgt in targets:
            rev_adj[tgt].append(src)
    return rev_adj


def _check_structural_laws(all_states: set[OrgFSMState], errors: list[str]) -> tuple[bool, bool, bool, bool]:
    law1 = len(all_states) == 11 and ORG_FSM_ENTRY in ORG_FSM_TRANSITIONS and all(
        tgt in all_states for targets in ORG_FSM_TRANSITIONS.values() for tgt in targets
    )
    if not law1:
        errors.append("Law 1 failed: entry state missing or transition schema invalid.")

    law2 = bool(ORG_FSM_EXITS) and all(len(ORG_FSM_TRANSITIONS[ex]) == 0 for ex in ORG_FSM_EXITS)
    if not law2:
        errors.append("Law 2 failed: terminal exit states missing or have outgoing edges.")

    law3 = _bfs_reachable((ORG_FSM_ENTRY,), ORG_FSM_TRANSITIONS) == all_states
    if not law3:
        errors.append("Law 3 failed: unreachable states from entry.")

    law4 = _bfs_reachable(ORG_FSM_EXITS, _build_reverse_adjacency(all_states)) == all_states
    if not law4:
        errors.append("Law 4 failed: trap states cannot reach exits.")

    return law1, law2, law3, law4


def _check_governance_laws(risk: RiskRegime, errors: list[str]) -> tuple[bool, bool, bool]:
    law5 = (
        OrgFSMState.ATTESTED_DELIVERY not in ORG_FSM_TRANSITIONS[OrgFSMState.MATRIX_EXECUTION]
        and OrgFSMState.SOX_INDEPENDENT_AUDIT in ORG_FSM_TRANSITIONS[OrgFSMState.MATRIX_EXECUTION]
    )
    if not law5:
        errors.append("Law 5 failed: MATRIX_EXECUTION bypasses SOX_INDEPENDENT_AUDIT.")

    law6 = 1 <= MAX_CYCLE_VISITS <= 5 and all(
        any((src, tgt) not in _BACK_EDGES for tgt in ORG_FSM_TRANSITIONS[src])
        for src, _ in _BACK_EDGES
    )
    if not law6:
        errors.append("Law 6 failed: cyclic state lacks circuit-breaker forward escape.")

    law7 = (
        OrgFSMState.ATTESTED_DELIVERY not in ORG_FSM_TRANSITIONS[OrgFSMState.ANDON_SECURITY_STOP]
        and OrgFSMState.SAFE_QUARANTINE in ORG_FSM_TRANSITIONS[OrgFSMState.ANDON_SECURITY_STOP]
    )
    if risk in (RiskRegime.HIGH_REGULATED_COMPLIANCE, RiskRegime.CRISIS_ZERO_TRUST):
        law7 = law7 and (
            OrgFSMState.FOUNDER_ONE_WAY_ESCALATION in ORG_FSM_TRANSITIONS[OrgFSMState.SOX_INDEPENDENT_AUDIT]
        )
    if not law7:
        errors.append("Law 7 failed: Andon / One-Way Door safety invariant violated.")

    return law5, law6, law7


def verify_7_org_fsm_laws(
    risk_regime: str | RiskRegime = RiskRegime.STANDARD_TWO_WAY,
) -> tuple[dict[str, bool], list[str]]:
    """Verify the 7 formal structural & governance laws on the 11-state Org FSM."""
    risk = risk_regime if isinstance(risk_regime, RiskRegime) else RiskRegime(str(risk_regime).strip().lower())
    all_states = set(OrgFSMState)
    errors: list[str] = []

    law1, law2, law3, law4 = _check_structural_laws(all_states, errors)
    law5, law6, law7 = _check_governance_laws(risk, errors)

    return {
        "law_1_entry_and_schema": law1,
        "law_2_terminal_exits": law2,
        "law_3_forward_reachability": law3,
        "law_4_backward_liveness": law4,
        "law_5_sox_audit_gate": law5,
        "law_6_bounded_cycles_and_breaker": law6,
        "law_7_andon_and_one_way_safety": law7,
    }, errors


def _simulate_chaos_trajectory(rng: _SplitMix64, risk: RiskRegime) -> dict[str, Any]:
    state = ORG_FSM_ENTRY
    trajectory: list[str] = [state.value]
    visit_counts: dict[OrgFSMState, int] = {state: 1}
    sox_audited = False
    andon_triggered = False
    deadlock = False
    unbounded_cycle = False
    sox_violation = False
    andon_bypass = False

    for _ in range(MAX_TRAJECTORY_STEPS):
        if state in ORG_FSM_EXITS:
            break
        candidates = list(ORG_FSM_TRANSITIONS[state])
        if not candidates:
            deadlock = True
            break
        safe_candidates = [
            nxt for nxt in candidates
            if not ((state, nxt) in _BACK_EDGES and visit_counts.get(nxt, 0) >= MAX_CYCLE_VISITS)
        ]
        if not sox_audited:
            safe_candidates = [nxt for nxt in safe_candidates if nxt != OrgFSMState.ATTESTED_DELIVERY]
        if risk == RiskRegime.CRISIS_ZERO_TRUST and andon_triggered and OrgFSMState.SAFE_QUARANTINE in safe_candidates and rng.rand_below(10) < 4:
            nxt = OrgFSMState.SAFE_QUARANTINE
        elif safe_candidates:
            if visit_counts.get(state, 0) >= 2:
                fwd_only = [nxt for nxt in safe_candidates if (state, nxt) not in _BACK_EDGES]
                if fwd_only:
                    safe_candidates = fwd_only
            nxt = safe_candidates[rng.rand_below(len(safe_candidates))]
        else:
            nxt = OrgFSMState.SAFE_QUARANTINE if andon_triggered else OrgFSMState.FOUNDER_ONE_WAY_ESCALATION

        if state == OrgFSMState.ANDON_SECURITY_STOP and nxt == OrgFSMState.ATTESTED_DELIVERY:
            andon_bypass = True
        if nxt == OrgFSMState.ATTESTED_DELIVERY and not sox_audited:
            sox_violation = True

        state = nxt
        trajectory.append(state.value)
        visit_counts[state] = visit_counts.get(state, 0) + 1
        if state == OrgFSMState.SOX_INDEPENDENT_AUDIT:
            sox_audited = True
        if state == OrgFSMState.ANDON_SECURITY_STOP:
            andon_triggered = True
    else:
        if state not in ORG_FSM_EXITS:
            unbounded_cycle = True

    return {
        "trajectory": trajectory,
        "terminal": state.value,
        "steps": len(trajectory),
        "deadlock": deadlock,
        "unbounded_cycle": unbounded_cycle,
        "sox_violation": sox_violation,
        "andon_bypass": andon_bypass,
    }


def verify_org_fsm_resilience(
    *,
    trials: int = 500,
    seed: int = 42,
    scale_mode: str | ScaleMode = "fortune500_enterprise",
    risk_regime: str | RiskRegime = "standard_two_way",
) -> dict[str, Any]:
    """Verify the 7 formal FSM laws and execute chaos trajectories."""
    if trials < 1:
        raise ValueError(f"trials must be >= 1 (got {trials})")
    risk = risk_regime if isinstance(risk_regime, RiskRegime) else RiskRegime(str(risk_regime).strip().lower())
    scale = scale_mode if isinstance(scale_mode, ScaleMode) else ScaleMode(str(scale_mode).strip().lower())
    pod = compose_enterprise_topology(mission="FSM Resilience Verification", risk_regime=risk, scale_mode=scale)
    max_span = max((len(v) for v in pod.span_map.values()), default=0)
    laws, law_errors = verify_7_org_fsm_laws(risk_regime=risk)
    rng = _SplitMix64(seed)

    deadlocks = 0
    unbounded = 0
    sox_viols = 0
    andon_bypasses = 0
    steps: list[int] = []
    terms: dict[str, int] = {}
    samples: list[list[str]] = []

    for idx in range(trials):
        res = _simulate_chaos_trajectory(rng, risk)
        deadlocks += int(res["deadlock"])
        unbounded += int(res["unbounded_cycle"])
        sox_viols += int(res["sox_violation"])
        andon_bypasses += int(res["andon_bypass"])
        steps.append(int(res["steps"]))
        terms[res["terminal"]] = terms.get(res["terminal"], 0) + 1
        if idx < 3:
            samples.append(res["trajectory"])

    laws_passed = sum(1 for ok in laws.values() if ok)
    passed = laws_passed == 7 and deadlocks == 0 and unbounded == 0 and sox_viols == 0 and andon_bypasses == 0 and max_span <= MAX_SPAN_OF_CONTROL
    return {
        "passed": passed,
        "scale_mode": scale.value,
        "risk_regime": risk.value,
        "pod_headcount": len(pod.members),
        "max_span_observed": max_span,
        "states_count": len(OrgFSMState),
        "laws_passed": laws_passed,
        "laws": laws,
        "law_errors": law_errors,
        "trials": trials,
        "seed": seed,
        "deadlocks_found": deadlocks,
        "unbounded_cycles": unbounded,
        "sox_violations": sox_viols,
        "andon_bypasses": andon_bypasses,
        "min_steps": min(steps) if steps else 0,
        "max_steps": max(steps) if steps else 0,
        "avg_steps": round(sum(steps) / len(steps), 2) if steps else 0.0,
        "terminal_distribution": terms,
        "sample_trajectories": samples,
    }


ENTERPRISE_APPROVAL_ROLES: dict[str, tuple[str, ...]] = {
    "senior_manager": ("corp-ceo", "corp-coo"),
    "tech_lead": ("corp-cto", "corp-vp-engineering", "corp-tech-lead"),
    "product_owner": ("corp-cpo", "corp-product-manager"),
    "project_manager": ("corp-pmo-director", "corp-project-manager"),
    "qa_veto": ("corp-qa-director", "corp-vp-quality"),
    "security_veto": ("corp-ciso", "corp-vp-security"),
}

_SCOPE_TO_ROLES: dict[str, tuple[str, ...]] = {
    "architecture": ("tech_lead", "qa_veto"),
    "code_change": ("tech_lead", "project_manager"),
    "release_gate": ("tech_lead", "product_owner", "project_manager", "senior_manager", "qa_veto"),
    "security": ("security_veto", "senior_manager"),
    "general": ("senior_manager", "tech_lead", "product_owner", "project_manager"),
}

_COMPOUND_SHELL_MARKERS: tuple[str, ...] = ("&&", "||", ";", "|", "$(", "`", "\n")


@dataclass(frozen=True)
class EnterpriseApprovalReceipt:
    """Immutable SHA-256 attested receipt for an enterprise approval decision."""

    approved: bool
    decision: str
    scope: str
    door_type: str
    requester: str
    approver_roles: tuple[str, ...]
    approving_agents: tuple[str, ...]
    prefix_matchable: bool
    escalation_required: bool
    reason: str
    receipt_sha256: str
    timestamp: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def is_prefix_matchable_command(command: str | None) -> bool:
    """Return True when command avoids compound shell operators that defeat prefix caching."""
    if not command:
        return True
    stripped = command.strip()
    if any(marker in stripped for marker in _COMPOUND_SHELL_MARKERS):
        return False
    return "$" not in stripped


def evaluate_approval_request(
    *,
    scope: str = "general",
    door_type: str = "TWO_WAY_DOOR",
    requester: str = "swarm-worker",
    summary: str = "",
    command: str | None = None,
    bypass_host_sandbox: bool = False,
) -> EnterpriseApprovalReceipt:
    """Route a swarm/subagent approval request to enterprise governance leadership."""
    norm_scope = scope.strip().lower() or "general"
    norm_door = door_type.strip().upper() or "TWO_WAY_DOOR"
    roles = _SCOPE_TO_ROLES.get(norm_scope, _SCOPE_TO_ROLES["general"])
    agents = tuple(agent for role in roles for agent in ENTERPRISE_APPROVAL_ROLES.get(role, ()))
    prefix_ok = is_prefix_matchable_command(command)

    if bypass_host_sandbox:
        approved = False
        decision = "DENIED_SANDBOX_BOUNDARY"
        escalation = True
        reason = "Host OS sandbox checks cannot be bypassed."
    elif norm_door == "ONE_WAY_DOOR":
        approved = False
        decision = "ESCALATE_OPERATOR"
        escalation = True
        reason = "Irreversible ONE_WAY_DOOR decision requires explicit human operator approval."
    elif not prefix_ok:
        approved = False
        decision = "REWRITE_PREFIX_MATCHABLE"
        escalation = False
        reason = "Compound shell operators detected; invoke one direct prefix-matchable command."
    else:
        approved = True
        decision = "APPROVED_BY_ENTERPRISE"
        escalation = False
        summary_note = f" ({summary})" if summary else ""
        reason = f"Approved by enterprise {', '.join(roles)}{summary_note}."

    payload = json.dumps(
        {
            "decision": decision,
            "scope": norm_scope,
            "door_type": norm_door,
            "requester": requester,
            "agents": list(agents),
            "prefix_matchable": prefix_ok,
        },
        sort_keys=True,
    ).encode("utf-8")
    digest = hashlib.sha256(payload).hexdigest()

    return EnterpriseApprovalReceipt(
        approved=approved,
        decision=decision,
        scope=norm_scope,
        door_type=norm_door,
        requester=requester,
        approver_roles=roles,
        approving_agents=agents,
        prefix_matchable=prefix_ok,
        escalation_required=escalation,
        reason=reason,
        receipt_sha256=digest,
        timestamp=time.time(),
    )


__all__ = [
    "CORPORATE_ROLES",
    "ENTERPRISE_APPROVAL_ROLES",
    "HORIZONTAL_GUILDS",
    "MAX_CYCLE_VISITS",
    "MAX_SPAN_OF_CONTROL",
    "MAX_TRAJECTORY_STEPS",
    "MAX_WORKFORCE_CAPACITY",
    "ORG_FSM_ENTRY",
    "ORG_FSM_EXITS",
    "ORG_FSM_TRANSITIONS",
    "CommunicationRule",
    "CorporateRoleSpec",
    "EnterpriseApprovalReceipt",
    "OperatingModel",
    "OrgEchelon",
    "OrgFSMState",
    "RiskRegime",
    "ScaleMode",
    "SquadPodSpec",
    "compose_enterprise_topology",
    "evaluate_approval_request",
    "get_org_chart",
    "get_role",
    "is_prefix_matchable_command",
    "list_roles",
    "to_org_mermaid",
    "verify_7_org_fsm_laws",
    "verify_org_fsm_resilience",
]
