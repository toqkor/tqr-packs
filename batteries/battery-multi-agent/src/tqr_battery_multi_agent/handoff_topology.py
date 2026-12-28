"""Handoff-tax and Conway role-boundary auditing for multi-agent workflows."""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Any


class HandoffJustification(StrEnum):
    """Justification categories (and failure mode) for multi-agent handoffs."""

    PARALLEL_DISJOINT_SLICE = "parallel_disjoint_slice"
    PERMISSION_BOUNDARY = "permission_boundary"
    INDEPENDENT_VERIFICATION = "independent_verification"
    UNJUSTIFIED_ROLE_SILO = "unjustified_role_silo"


@dataclass(frozen=True, slots=True)
class _NormalizedStep:
    """Normalized workflow step representation for topology and Bernstein checks."""

    step_id: str
    role: str
    agent_id: str
    wave: int
    write_set: tuple[str, ...]
    read_set: tuple[str, ...]
    permission_scope: str
    read_only: bool
    justification: HandoffJustification | None
    explicit_permission_scope: bool


def _normalize_paths(raw_value: Any) -> tuple[str, ...]:
    if raw_value is None:
        return ()
    if isinstance(raw_value, str):
        cleaned = raw_value.strip()
        return (cleaned,) if cleaned else ()
    if isinstance(raw_value, Iterable):
        items: list[str] = []
        for item in raw_value:
            text = str(item).strip()
            if text:
                items.append(text)
        return tuple(items)
    text = str(raw_value).strip()
    return (text,) if text else ()


def _parse_justification(raw_value: Any) -> HandoffJustification | None:
    if raw_value is None or raw_value == "":
        return None
    if isinstance(raw_value, HandoffJustification):
        return raw_value
    normalized = str(raw_value).strip().lower()
    if not normalized:
        return None
    try:
        return HandoffJustification(normalized)
    except ValueError:
        return None


def _normalize_step(raw: Mapping[str, Any], index: int) -> _NormalizedStep:
    step_id = str(raw.get("step_id") or raw.get("id") or f"step-{index}").strip()
    role = str(raw.get("role") or "").strip()
    agent_id = str(raw.get("agent_id") or raw.get("agent") or role or step_id).strip()

    raw_wave = raw.get("wave", 0)
    wave = raw_wave if isinstance(raw_wave, int) and not isinstance(raw_wave, bool) else 0

    raw_scope = raw.get("permission_scope")
    explicit_scope = raw_scope is not None and bool(str(raw_scope).strip())
    permission_scope = str(raw_scope).strip() if explicit_scope else "default"

    return _NormalizedStep(
        step_id=step_id,
        role=role,
        agent_id=agent_id,
        wave=wave,
        write_set=_normalize_paths(raw.get("write_set")),
        read_set=_normalize_paths(raw.get("read_set")),
        permission_scope=permission_scope,
        read_only=bool(raw.get("read_only", False)),
        justification=_parse_justification(raw.get("justification")),
        explicit_permission_scope=explicit_scope,
    )


def _build_unjustified_hop(
    *,
    wave_a: int,
    wave_b: int,
    src: _NormalizedStep,
    dst: _NormalizedStep,
    reason: str,
) -> dict[str, Any]:
    return {
        "flag": "CONWAY_VIRTUAL_EMPLOYEE_HANDOFF",
        "justification": HandoffJustification.UNJUSTIFIED_ROLE_SILO.value,
        "from_wave": wave_a,
        "to_wave": wave_b,
        "from_step": src.step_id,
        "to_step": dst.step_id,
        "from_agent": src.agent_id,
        "to_agent": dst.agent_id,
        "from_role": src.role,
        "to_role": dst.role,
        "permission_scope": dst.permission_scope,
        "reason": reason,
    }


def audit_handoff_topology(
    steps: Sequence[Mapping[str, Any]],
    *,
    context_loss_per_hop: float = 0.12,
    latency_ms_per_hop: float = 1800.0,
) -> dict[str, Any]:
    """Audit multi-agent wave steps for handoff tax, Bernstein conflicts, and Conway role silos."""
    if not (0.0 <= context_loss_per_hop <= 1.0):
        raise ValueError("context_loss_per_hop must be between 0.0 and 1.0")
    if latency_ms_per_hop < 0.0:
        raise ValueError("latency_ms_per_hop must be non-negative")

    from .plugin import detect_write_set_conflicts

    normalized_steps = [_normalize_step(raw, idx) for idx, raw in enumerate(steps)]
    bernstein_assignments = [
        {
            "agent": step.agent_id or step.step_id,
            "wave": step.wave,
            "write_set": list(step.write_set),
            "read_set": list(step.read_set),
        }
        for step in normalized_steps
    ]
    bernstein_res = detect_write_set_conflicts(bernstein_assignments)

    by_wave: dict[int, list[_NormalizedStep]] = {}
    for step in normalized_steps:
        by_wave.setdefault(step.wave, []).append(step)

    sorted_waves = sorted(by_wave)
    distinct_agents = sorted({step.agent_id for step in normalized_steps if step.agent_id})

    sequential_handoffs = 0
    hops: list[dict[str, Any]] = []
    unjustified_hops: list[dict[str, Any]] = []

    for wave_idx in range(len(sorted_waves) - 1):
        wave_a = sorted_waves[wave_idx]
        wave_b = sorted_waves[wave_idx + 1]
        steps_a = by_wave[wave_a]
        steps_b = by_wave[wave_b]

        if len(steps_a) == 1 and len(steps_b) == 1:
            src = steps_a[0]
            dst = steps_b[0]
            explicit_silo = (
                src.justification == HandoffJustification.UNJUSTIFIED_ROLE_SILO
                or dst.justification == HandoffJustification.UNJUSTIFIED_ROLE_SILO
            )
            if src.agent_id == dst.agent_id and not explicit_silo:
                continue

            sequential_handoffs += 1
            if explicit_silo:
                hop_justification = HandoffJustification.UNJUSTIFIED_ROLE_SILO
                reason = (
                    f"Step {src.step_id} -> {dst.step_id} explicitly marked as "
                    f"{HandoffJustification.UNJUSTIFIED_ROLE_SILO.value}."
                )
                unjustified_hops.append(
                    _build_unjustified_hop(
                        wave_a=wave_a, wave_b=wave_b, src=src, dst=dst, reason=reason
                    )
                )
            elif dst.read_only or dst.justification == HandoffJustification.INDEPENDENT_VERIFICATION:
                hop_justification = HandoffJustification.INDEPENDENT_VERIFICATION
            elif (
                src.permission_scope != dst.permission_scope
                or (
                    dst.justification == HandoffJustification.PERMISSION_BOUNDARY
                    and not (src.explicit_permission_scope and dst.explicit_permission_scope)
                )
                or (src.read_only and not dst.read_only)
            ):
                hop_justification = HandoffJustification.PERMISSION_BOUNDARY
            else:
                hop_justification = HandoffJustification.UNJUSTIFIED_ROLE_SILO
                reason = (
                    f"Sequential handoff from {src.step_id} ({src.agent_id}) to "
                    f"{dst.step_id} ({dst.agent_id}) uses non-parallel writers sharing "
                    f"permission_scope={dst.permission_scope!r} without parallel disjoint "
                    "slices, a permission boundary, or read-only verification."
                )
                unjustified_hops.append(
                    _build_unjustified_hop(
                        wave_a=wave_a, wave_b=wave_b, src=src, dst=dst, reason=reason
                    )
                )

            hops.append(
                {
                    "from_wave": wave_a,
                    "to_wave": wave_b,
                    "from_agents": [src.agent_id],
                    "to_agents": [dst.agent_id],
                    "pattern": "sequential_1_to_1",
                    "justification": hop_justification.value,
                    "justified": hop_justification != HandoffJustification.UNJUSTIFIED_ROLE_SILO,
                }
            )
            continue

        agents_a = {s.agent_id for s in steps_a}
        agents_b = {s.agent_id for s in steps_b}
        if agents_a != agents_b or len(agents_a) > 1 or len(agents_b) > 1:
            sequential_handoffs += 1

        explicit_silo_step = next(
            (s for s in steps_b if s.justification == HandoffJustification.UNJUSTIFIED_ROLE_SILO),
            None,
        )
        if explicit_silo_step is not None:
            hop_justification = HandoffJustification.UNJUSTIFIED_ROLE_SILO
            unjustified_hops.append(
                _build_unjustified_hop(
                    wave_a=wave_a,
                    wave_b=wave_b,
                    src=steps_a[0],
                    dst=explicit_silo_step,
                    reason=(
                        f"Wave transition {wave_a} -> {wave_b} step "
                        f"{explicit_silo_step.step_id} marked as unjustified_role_silo."
                    ),
                )
            )
        elif len(steps_b) == 1 and (
            steps_b[0].read_only
            or steps_b[0].justification == HandoffJustification.INDEPENDENT_VERIFICATION
        ):
            hop_justification = HandoffJustification.INDEPENDENT_VERIFICATION
        elif len(steps_a) == 1 and len(steps_b) == 1 and (
            steps_a[0].permission_scope != steps_b[0].permission_scope
        ):
            hop_justification = HandoffJustification.PERMISSION_BOUNDARY
        else:
            hop_justification = HandoffJustification.PARALLEL_DISJOINT_SLICE

        pattern = (
            "parallel_fan_in"
            if len(steps_a) > 1 and len(steps_b) == 1
            else ("parallel_fan_out" if len(steps_a) == 1 and len(steps_b) > 1 else "parallel_wave")
        )
        hops.append(
            {
                "from_wave": wave_a,
                "to_wave": wave_b,
                "from_agents": sorted(agents_a),
                "to_agents": sorted(agents_b),
                "pattern": pattern,
                "justification": hop_justification.value,
                "justified": hop_justification != HandoffJustification.UNJUSTIFIED_ROLE_SILO,
            }
        )

    context_retention = float((1.0 - context_loss_per_hop) ** sequential_handoffs)
    latency_overhead_ms = float(sequential_handoffs * latency_ms_per_hop)
    bernstein_disjoint = bool(bernstein_res["disjoint"])
    valid = bernstein_disjoint and len(unjustified_hops) == 0

    if not valid or len(distinct_agents) <= 1:
        recommended_mode = "single_generalist_with_playbook"
    else:
        recommended_mode = "justified_multi_agent"

    flags: list[str] = []
    if unjustified_hops:
        flags.append("CONWAY_VIRTUAL_EMPLOYEE_HANDOFF")
    if not bernstein_disjoint:
        flags.append("BERNSTEIN_WRITE_CONFLICT")

    recommendations: list[str] = []
    if not bernstein_disjoint:
        recommendations.append(
            "Resolve overlapping write_set or write_read paths within concurrent waves "
            "or serialize conflicting steps across distinct waves."
        )
    if unjustified_hops:
        recommendations.append(
            "Collapse sequential same-scope writer handoffs into one generalist agent "
            "with a structured playbook, paired with an independent read_only verifier."
        )
    if not recommendations:
        if recommended_mode == "single_generalist_with_playbook":
            recommendations.append(
                "Single generalist execution avoids cross-agent handoff tax while retaining 100% context."
            )
        else:
            recommendations.append(
                "Multi-agent topology is justified by parallel disjoint slices, permission "
                "boundaries, or independent verification."
            )

    return {
        "valid": valid,
        "step_count": len(normalized_steps),
        "wave_count": len(sorted_waves),
        "waves": sorted_waves,
        "distinct_agents": distinct_agents,
        "recommended_mode": recommended_mode,
        "bernstein": bernstein_res,
        "handoff_tax": {
            "sequential_handoffs": sequential_handoffs,
            "context_loss_per_hop": context_loss_per_hop,
            "context_retention": context_retention,
            "context_loss_fraction": 1.0 - context_retention,
            "latency_ms_per_hop": latency_ms_per_hop,
            "latency_overhead_ms": latency_overhead_ms,
        },
        "hops": hops,
        "unjustified_hops": unjustified_hops,
        "flags": flags,
        "recommendations": recommendations,
    }
