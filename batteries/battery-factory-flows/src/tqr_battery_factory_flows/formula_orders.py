"""Formula v2 DAG compiler, Automation Orders, and Bounded Convergence primitives."""

from __future__ import annotations

from collections import deque
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

from .meow_engine import evaluate_condition


@dataclass(frozen=True, slots=True)
class FormulaStepSpec:
    """Declarative step specification for a Formula v2 execution graph."""

    step_id: str
    title: str
    needs: tuple[str, ...] = ()
    write_set: tuple[str, ...] = ()
    read_set: tuple[str, ...] = ()
    pool_archetype: str = "worker"
    skill_chain: str = ""
    max_retries: int = 1
    check_gate: str = ""

    @classmethod
    def from_mapping(cls, raw: Mapping[str, Any]) -> FormulaStepSpec:
        """Build a FormulaStepSpec from a mapping payload."""
        return cls(
            step_id=str(raw.get("step_id") or "").strip(),
            title=str(raw.get("title") or raw.get("step_id") or "").strip(),
            needs=tuple(str(x).strip() for x in (raw.get("needs") or ()) if str(x).strip()),
            write_set=tuple(str(x).strip().rstrip("/") for x in (raw.get("write_set") or ()) if str(x).strip()),
            read_set=tuple(str(x).strip().rstrip("/") for x in (raw.get("read_set") or ()) if str(x).strip()),
            pool_archetype=str(raw.get("pool_archetype") or "worker").strip(),
            skill_chain=str(raw.get("skill_chain") or "").strip(),
            max_retries=max(0, int(raw.get("max_retries", 1))),
            check_gate=str(raw.get("check_gate") or "").strip(),
        )

    def to_dict(self) -> dict[str, Any]:
        """Serialize the step specification to a JSON-compatible dictionary."""
        return {
            "step_id": self.step_id,
            "title": self.title,
            "needs": list(self.needs),
            "write_set": list(self.write_set),
            "read_set": list(self.read_set),
            "pool_archetype": self.pool_archetype,
            "skill_chain": self.skill_chain,
            "max_retries": self.max_retries,
            "check_gate": self.check_gate,
        }


def _paths_overlap(path_a: str, path_b: str) -> bool:
    a = path_a.strip().rstrip("/")
    b = path_b.strip().rstrip("/")
    if not a or not b:
        return False
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def _check_wave_bernstein_disjointness(wave_idx: int, wave_steps: Sequence[FormulaStepSpec]) -> list[dict[str, Any]]:
    """Verify Bernstein write-write and write-read disjointness within a single wave."""
    conflicts: list[dict[str, Any]] = []
    for i, step_a in enumerate(wave_steps):
        for step_b in wave_steps[i + 1 :]:
            for wa in step_a.write_set:
                for wb in step_b.write_set:
                    if _paths_overlap(wa, wb):
                        conflicts.append(
                            {
                                "wave": wave_idx,
                                "kind": "write_write",
                                "step_a": step_a.step_id,
                                "step_b": step_b.step_id,
                                "path_a": wa,
                                "path_b": wb,
                            }
                        )
                for rb in step_b.read_set:
                    if _paths_overlap(wa, rb):
                        conflicts.append(
                            {
                                "wave": wave_idx,
                                "kind": "write_read",
                                "step_a": step_a.step_id,
                                "step_b": step_b.step_id,
                                "path_a": wa,
                                "path_b": rb,
                            }
                        )
            for wb in step_b.write_set:
                for ra in step_a.read_set:
                    if _paths_overlap(wb, ra):
                        conflicts.append(
                            {
                                "wave": wave_idx,
                                "kind": "read_write",
                                "step_a": step_a.step_id,
                                "step_b": step_b.step_id,
                                "path_a": ra,
                                "path_b": wb,
                            }
                        )
    return conflicts


def verify_formula_fsm_statefuzz(
    states: Sequence[str],
    transitions: Sequence[Sequence[str]],
    initial_state: str,
    *,
    force_fallback: bool = False,
) -> dict[str, Any]:
    """Verify Formula v2 transition graph via bridge_statefuzz_verify with stdlib BFS fallback."""
    if not force_fallback:
        try:
            from tqr.bridges.siblings import bridge_statefuzz_verify

            return dict(
                bridge_statefuzz_verify(
                    states=states,
                    transitions=transitions,
                    initial_state=initial_state,
                )
            )
        except ImportError:
            pass

    state_set = {str(s).strip() for s in states if str(s).strip()}
    init_clean = initial_state.strip()
    errors: list[str] = []
    if init_clean not in state_set:
        errors.append(f"Initial state {init_clean!r} is not declared in states.")

    adj: dict[str, list[str]] = {s: [] for s in state_set}
    for edge in transitions:
        if len(edge) < 2:
            errors.append(f"Invalid transition {edge!r}: expected [src, dst].")
            continue
        src, dst = str(edge[0]).strip(), str(edge[1]).strip()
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


def compile_formula_v2_graph(
    formula_id: str,
    steps: Sequence[Mapping[str, Any] | FormulaStepSpec],
) -> dict[str, Any]:
    """Topologically sort Formula v2 steps into waves, check Bernstein disjointness, and emit Work+Control nodes."""
    clean_formula_id = str(formula_id).strip() or "formula_v2"
    parsed: list[FormulaStepSpec] = []
    errors: list[str] = []
    seen_ids: set[str] = set()

    for raw in steps:
        spec = raw if isinstance(raw, FormulaStepSpec) else FormulaStepSpec.from_mapping(raw)
        if not spec.step_id:
            errors.append("Formula step missing non-empty step_id.")
            continue
        if spec.step_id in seen_ids:
            errors.append(f"Duplicate step_id: {spec.step_id!r}.")
            continue
        seen_ids.add(spec.step_id)
        parsed.append(spec)

    by_id: dict[str, FormulaStepSpec] = {s.step_id: s for s in parsed}
    in_degree: dict[str, int] = {s.step_id: 0 for s in parsed}
    dependents: dict[str, list[str]] = {s.step_id: [] for s in parsed}

    for spec in parsed:
        for dep in spec.needs:
            if dep not in by_id:
                errors.append(f"Step {spec.step_id!r} depends on unknown step {dep!r}.")
            else:
                in_degree[spec.step_id] += 1
                dependents[dep].append(spec.step_id)

    if errors:
        return {
            "formula_id": clean_formula_id,
            "valid": False,
            "cycle_detected": False,
            "errors": errors,
            "waves": [],
            "nodes": [],
            "edges": [],
            "bernstein_conflicts": [],
            "fsm_verification": {"valid": False, "errors": list(errors)},
        }

    waves: list[list[FormulaStepSpec]] = []
    ready = sorted(sid for sid, deg in in_degree.items() if deg == 0)
    visited_count = 0

    while ready:
        wave_steps = [by_id[sid] for sid in ready]
        waves.append(wave_steps)
        visited_count += len(wave_steps)
        next_ready: list[str] = []
        for sid in ready:
            for nxt in dependents[sid]:
                in_degree[nxt] -= 1
                if in_degree[nxt] == 0:
                    next_ready.append(nxt)
        ready = sorted(next_ready)

    if visited_count != len(parsed):
        cycle_err = "Cycle detected in Formula v2 step dependencies."
        return {
            "formula_id": clean_formula_id,
            "valid": False,
            "cycle_detected": True,
            "errors": [cycle_err],
            "waves": [],
            "nodes": [],
            "edges": [],
            "bernstein_conflicts": [],
            "fsm_verification": {"valid": False, "errors": [cycle_err]},
        }

    bernstein_conflicts: list[dict[str, Any]] = []
    for w_idx, wave_steps in enumerate(waves):
        bernstein_conflicts.extend(_check_wave_bernstein_disjointness(w_idx, wave_steps))

    nodes: list[dict[str, Any]] = []
    edges: list[list[str]] = []
    scope_id = f"{clean_formula_id}:scope_check"
    drain_id = f"{clean_formula_id}:drain"
    nodes.append({"node_id": scope_id, "kind": "scope_check", "wave": 0})

    prev_control_id = scope_id
    for w_idx, wave_steps in enumerate(waves):
        fan_out_id = f"{clean_formula_id}:fan_out:w{w_idx}"
        tally_id = f"{clean_formula_id}:tally:w{w_idx}"
        nodes.append(
            {
                "node_id": fan_out_id,
                "kind": "fan_out",
                "wave": w_idx,
                "steps": [s.step_id for s in wave_steps],
            }
        )
        edges.append([prev_control_id, fan_out_id])

        for spec in wave_steps:
            work_id = f"{spec.step_id}:work"
            check_id = f"{spec.step_id}:check"
            nodes.append(
                {
                    "node_id": work_id,
                    "kind": "work",
                    "step_id": spec.step_id,
                    "wave": w_idx,
                    "pool_archetype": spec.pool_archetype,
                    "skill_chain": spec.skill_chain,
                }
            )
            nodes.append(
                {
                    "node_id": check_id,
                    "kind": "check",
                    "step_id": spec.step_id,
                    "wave": w_idx,
                    "check_gate": spec.check_gate,
                }
            )
            edges.append([fan_out_id, work_id])
            edges.append([work_id, check_id])
            edges.append([check_id, tally_id])
            if spec.max_retries > 0:
                retry_id = f"{spec.step_id}:retry"
                nodes.append(
                    {
                        "node_id": retry_id,
                        "kind": "retry",
                        "step_id": spec.step_id,
                        "wave": w_idx,
                        "max_retries": spec.max_retries,
                    }
                )
                edges.append([check_id, retry_id])
                edges.append([retry_id, work_id])

        nodes.append({"node_id": tally_id, "kind": "tally", "wave": w_idx})
        prev_control_id = tally_id

    nodes.append({"node_id": drain_id, "kind": "drain", "wave": len(waves)})
    edges.append([prev_control_id, drain_id])

    node_ids = [str(n["node_id"]) for n in nodes]
    fsm_verification = verify_formula_fsm_statefuzz(node_ids, edges, scope_id)
    valid = len(bernstein_conflicts) == 0 and bool(fsm_verification.get("valid", False))

    return {
        "formula_id": clean_formula_id,
        "valid": valid,
        "cycle_detected": False,
        "errors": [],
        "wave_count": len(waves),
        "waves": [[s.to_dict() for s in w] for w in waves],
        "nodes": nodes,
        "edges": edges,
        "bernstein_disjoint": len(bernstein_conflicts) == 0,
        "bernstein_conflicts": bernstein_conflicts,
        "fsm_verification": fsm_verification,
    }


class OrderTriggerKind(StrEnum):
    """Trigger kinds supported by Automation Orders."""

    SCHEDULE = "schedule"
    EVENT = "event"
    CONDITION = "condition"
    MANUAL = "manual"


@dataclass(frozen=True, slots=True)
class OrderSpec:
    """Declarative Automation Order binding a Formula v2 to a trigger and door policy."""

    order_id: str
    formula_id: str
    trigger_kind: OrderTriggerKind | str = OrderTriggerKind.MANUAL
    workspace_target: str = "default"
    cooldown_seconds: int = 0
    condition_expr: str = ""
    event_match: str = ""
    door_type: str = "TWO_WAY_DOOR"
    enabled: bool = True

    @classmethod
    def from_mapping(cls, raw: Mapping[str, Any]) -> OrderSpec:
        """Build an OrderSpec from a mapping payload."""
        raw_kind = str(raw.get("trigger_kind") or OrderTriggerKind.MANUAL.value).strip().lower()
        kind: OrderTriggerKind | str
        try:
            kind = OrderTriggerKind(raw_kind)
        except ValueError:
            kind = raw_kind
        return cls(
            order_id=str(raw.get("order_id") or "").strip(),
            formula_id=str(raw.get("formula_id") or "").strip(),
            trigger_kind=kind,
            workspace_target=str(raw.get("workspace_target") or "default").strip(),
            cooldown_seconds=max(0, int(raw.get("cooldown_seconds", 0))),
            condition_expr=str(raw.get("condition_expr") or "").strip(),
            event_match=str(raw.get("event_match") or "").strip(),
            door_type=str(raw.get("door_type") or "TWO_WAY_DOOR").strip().upper(),
            enabled=bool(raw.get("enabled", True)),
        )


def evaluate_order_dispatch(
    order: OrderSpec | Mapping[str, Any],
    *,
    now_ts: float,
    last_fired_at: float | None = None,
    event_type: str = "",
    context: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Evaluate whether an Automation Order may dispatch now."""
    spec = order if isinstance(order, OrderSpec) else OrderSpec.from_mapping(order)
    kind_val = spec.trigger_kind.value if isinstance(spec.trigger_kind, OrderTriggerKind) else str(spec.trigger_kind).lower()
    door_upper = spec.door_type.strip().upper()

    def _result(dispatch: bool, reason: str) -> dict[str, Any]:
        return {
            "order_id": spec.order_id,
            "formula_id": spec.formula_id,
            "trigger_kind": kind_val,
            "workspace_target": spec.workspace_target,
            "door_type": door_upper,
            "dispatch": dispatch,
            "reason": reason,
        }

    if not spec.enabled:
        return _result(False, "order_disabled")
    if door_upper == "ONE_WAY_DOOR":
        return _result(False, "one_way_door_blocked")
    if last_fired_at is not None and (now_ts - last_fired_at) < float(spec.cooldown_seconds):
        return _result(False, "cooldown_active")
    if kind_val == OrderTriggerKind.EVENT.value and spec.event_match and event_type.strip() != spec.event_match:
        return _result(False, "event_mismatch")
    if spec.condition_expr:
        if not evaluate_condition(spec.condition_expr, dict(context or {})):
            return _result(False, "condition_not_met")
    elif kind_val == OrderTriggerKind.CONDITION.value:
        return _result(False, "condition_expr_missing")
    return _result(True, "dispatched")


@dataclass(frozen=True, slots=True)
class ConvergencePolicy:
    """Bounded convergence policy with stall and circuit-breaker limits."""

    max_iterations: int = 5
    max_stall_turns: int = 3
    circuit_breaker_strikes: int = 3

    @classmethod
    def from_mapping(cls, raw: Mapping[str, Any]) -> ConvergencePolicy:
        """Build a ConvergencePolicy from a mapping payload."""
        return cls(
            max_iterations=max(1, int(raw.get("max_iterations", 5))),
            max_stall_turns=max(1, int(raw.get("max_stall_turns", 3))),
            circuit_breaker_strikes=max(1, int(raw.get("circuit_breaker_strikes", 3))),
        )


def evaluate_convergence_step(
    policy: ConvergencePolicy | Mapping[str, Any],
    *,
    iteration: int,
    gate_passed: bool,
    progress_delta: float,
    consecutive_failures: int,
    stall_turns: int = 0,
) -> dict[str, Any]:
    """Evaluate a single bounded convergence iteration and return a deterministic verdict."""
    pol = policy if isinstance(policy, ConvergencePolicy) else ConvergencePolicy.from_mapping(policy)
    effective_stall = stall_turns if stall_turns > 0 else (iteration if progress_delta <= 0.0 else 0)

    if gate_passed:
        verdict = "converged"
        reason = "gate_passed"
    elif consecutive_failures >= pol.circuit_breaker_strikes:
        verdict = "halt_andon_quarantine"
        reason = "circuit_breaker_tripped"
    elif iteration >= pol.max_iterations:
        verdict = "halt_andon_quarantine"
        reason = "max_iterations_exceeded"
    elif effective_stall >= pol.max_stall_turns:
        verdict = "halt_andon_quarantine"
        reason = "max_stall_turns_exceeded"
    else:
        verdict = "retry_refine"
        reason = "retry_bounded"

    return {
        "verdict": verdict,
        "reason": reason,
        "iteration": iteration,
        "gate_passed": gate_passed,
        "progress_delta": progress_delta,
        "consecutive_failures": consecutive_failures,
        "stall_turns": effective_stall,
    }


__all__ = [
    "ConvergencePolicy",
    "FormulaStepSpec",
    "OrderSpec",
    "OrderTriggerKind",
    "compile_formula_v2_graph",
    "evaluate_convergence_step",
    "evaluate_order_dispatch",
    "verify_formula_fsm_statefuzz",
]
