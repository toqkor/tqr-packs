"""Self-contained harness-pack/v1 plugin for deterministic decision making."""

from __future__ import annotations

import argparse
import hashlib
import importlib
import importlib.util
import json
import math
import sqlite3
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any, TypeVar, cast

PACK_NAME = "decision_making"
PACK_SLUG = "decision-making"
PACK_VERSION = "2.3.0"
PACK_PROTOCOL = "harness-pack/v1.1"
MAX_HOOK_CHARS = 8000
_IMPL_ATTR = "_harness_pack_v1_impl"

_F = TypeVar("_F", bound=Callable[..., Any])

_BLAST_RADIUS_WEIGHTS: dict[str, float] = {
    "local": 10.0,
    "service": 25.0,
    "organization": 40.0,
    "public": 55.0,
}


_HOOKIMPL_MARKER: Any = None
try:
    from tqr.sdk import hookimpl as _sdk_hookimpl

    _HOOKIMPL_MARKER = _sdk_hookimpl
except ImportError:
    try:
        import pluggy as _pluggy

        _HOOKIMPL_MARKER = _pluggy.HookimplMarker("harness_pack_v1")
    except ImportError:
        _HOOKIMPL_MARKER = None


def hookimpl(fn: _F) -> _F:
    """Attach harness_pack_v1 pluggy hookimpl metadata with pure-stdlib fallback."""
    if _HOOKIMPL_MARKER is not None:
        return cast(_F, _HOOKIMPL_MARKER(fn))
    setattr(fn, _IMPL_ATTR, {})
    return fn


def _canonical_sha256(payload: Mapping[str, Any]) -> str:
    """Compute a deterministic SHA-256 hex digest over canonical JSON."""
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def solve_dung_grounded(
    arguments: Sequence[str],
    attacks: Sequence[Sequence[str]],
) -> dict[str, Any]:
    """Compute Dung's unique grounded argumentation extension via fixed-point iteration."""
    arg_set: set[str] = set()
    for item in arguments:
        name = str(item).strip()
        if not name:
            raise ValueError("Argument names must be non-empty strings.")
        arg_set.add(name)

    if not arg_set:
        raise ValueError("At least one argument is required for Dung adjudication.")

    attackers_of: dict[str, set[str]] = {arg: set() for arg in arg_set}
    targets_of: dict[str, set[str]] = {arg: set() for arg in arg_set}
    normalized_attacks: list[tuple[str, str]] = []

    for pair in attacks:
        if len(pair) != 2:
            raise ValueError("Each attack edge must contain exactly [attacker, target].")
        attacker = str(pair[0]).strip()
        target = str(pair[1]).strip()
        if attacker not in arg_set or target not in arg_set:
            raise ValueError(
                f"Attack edge ({attacker!r} -> {target!r}) references an undeclared argument."
            )
        attackers_of[target].add(attacker)
        targets_of[attacker].add(target)
        normalized_attacks.append((attacker, target))

    accepted: set[str] = set()
    iterations = 0
    max_iters = len(arg_set) + 2

    while iterations < max_iters:
        iterations += 1
        next_accepted: set[str] = set()
        for arg in arg_set:
            defended = True
            for attacker in attackers_of[arg]:
                if not any(defender in accepted for defender in attackers_of[attacker]):
                    defended = False
                    break
            if defended:
                next_accepted.add(arg)
        if next_accepted == accepted:
            break
        accepted = next_accepted

    rejected: set[str] = set()
    for arg in accepted:
        rejected.update(targets_of[arg])

    undecided = sorted(arg_set - accepted - rejected)
    accepted_sorted = sorted(accepted)
    rejected_sorted = sorted(rejected)

    conflict_free = all(
        not (src in accepted and dst in accepted) for src, dst in normalized_attacks
    )

    core_result: dict[str, Any] = {
        "semantics": "dung_grounded",
        "arguments": sorted(arg_set),
        "attack_count": len(normalized_attacks),
        "accepted": accepted_sorted,
        "rejected": rejected_sorted,
        "undecided": undecided,
        "conflict_free": conflict_free,
        "iterations": iterations,
    }
    core_result["receipt_sha256"] = _canonical_sha256(core_result)
    return core_result


def _validate_mcda_alternatives(alternatives: Sequence[str]) -> list[str]:
    """Validate and normalize MCDA alternative names."""
    alt_names = [str(name).strip() for name in alternatives]
    if not alt_names or any(not name for name in alt_names):
        raise ValueError("Alternatives must contain at least one non-empty name.")
    if len(set(alt_names)) != len(alt_names):
        raise ValueError("Alternative names must be unique.")
    return alt_names


def _parse_mcda_criteria(
    criteria: Sequence[Mapping[str, Any]],
) -> tuple[list[str], list[float], list[str]]:
    """Validate criteria definitions and normalize criterion weights."""
    if not criteria:
        raise ValueError("Criteria list must contain at least one criterion.")

    crit_names: list[str] = []
    raw_weights: list[float] = []
    directions: list[str] = []
    for crit in criteria:
        cname = str(crit.get("name", "")).strip()
        if not cname:
            raise ValueError("Each criterion must specify a non-empty 'name'.")
        weight = float(crit.get("weight", 1.0))
        if not math.isfinite(weight) or weight <= 0.0:
            raise ValueError(f"Criterion {cname!r} weight must be positive and finite.")
        direction = str(crit.get("direction", "benefit")).strip().lower()
        if direction not in {"benefit", "cost"}:
            raise ValueError(
                f"Criterion {cname!r} direction must be 'benefit' or 'cost', got {direction!r}."
            )
        crit_names.append(cname)
        raw_weights.append(weight)
        directions.append(direction)

    weight_sum = sum(raw_weights)
    return crit_names, [w / weight_sum for w in raw_weights], directions


def _parse_mcda_matrix(
    matrix: Sequence[Sequence[float]],
    num_alts: int,
    num_crit: int,
) -> list[list[float]]:
    """Validate matrix dimensions and convert all cells to finite floats."""
    if len(matrix) != num_alts:
        raise ValueError(
            f"Decision matrix row count ({len(matrix)}) must match alternatives ({num_alts})."
        )
    numeric_matrix: list[list[float]] = []
    for row_idx, row in enumerate(matrix):
        if len(row) != num_crit:
            raise ValueError(
                f"Matrix row {row_idx} length ({len(row)}) must match criteria ({num_crit})."
            )
        parsed_row: list[float] = []
        for col_idx, val in enumerate(row):
            num = float(val)
            if not math.isfinite(num):
                raise ValueError(f"Matrix cell ({row_idx}, {col_idx}) must be finite.")
            parsed_row.append(num)
        numeric_matrix.append(parsed_row)
    return numeric_matrix


def _column_extrema(
    matrix: Sequence[Sequence[float]],
    directions: Sequence[str],
) -> tuple[list[float], list[float]]:
    """Compute per-column best and worst values respecting benefit/cost direction."""
    num_alts = len(matrix)
    best: list[float] = []
    worst: list[float] = []
    for col, direction in enumerate(directions):
        col_vals = [matrix[r_idx][col] for r_idx in range(num_alts)]
        hi, lo = max(col_vals), min(col_vals)
        if direction == "benefit":
            best.append(hi)
            worst.append(lo)
        else:
            best.append(lo)
            worst.append(hi)
    return best, worst


def _compute_topsis_closeness(
    numeric_matrix: Sequence[Sequence[float]],
    weights: Sequence[float],
    directions: Sequence[str],
) -> list[float]:
    """Compute TOPSIS vector-normalized weighted matrix and relative closeness scores."""
    num_alts = len(numeric_matrix)
    num_crit = len(weights)
    col_norms = [
        math.sqrt(sum(numeric_matrix[r_idx][col] ** 2 for r_idx in range(num_alts)))
        for col in range(num_crit)
    ]
    weighted_norm = [
        [
            weights[col]
            * (numeric_matrix[r_idx][col] / col_norms[col] if col_norms[col] > 0.0 else 0.0)
            for col in range(num_crit)
        ]
        for r_idx in range(num_alts)
    ]
    ideal_best, ideal_worst = _column_extrema(weighted_norm, directions)

    scores: list[float] = []
    for r_idx in range(num_alts):
        d_pos = math.sqrt(
            sum((weighted_norm[r_idx][col] - ideal_best[col]) ** 2 for col in range(num_crit))
        )
        d_neg = math.sqrt(
            sum((weighted_norm[r_idx][col] - ideal_worst[col]) ** 2 for col in range(num_crit))
        )
        denom = d_pos + d_neg
        closeness = (d_neg / denom) if denom > 0.0 else 0.5
        scores.append(round(closeness, 6))
    return scores


def _compute_vikor_metrics(
    numeric_matrix: Sequence[Sequence[float]],
    weights: Sequence[float],
    directions: Sequence[str],
    v: float,
) -> tuple[list[float], list[float], list[float]]:
    """Compute VIKOR group utility (S), individual regret (R), and compromise (Q)."""
    num_alts = len(numeric_matrix)
    num_crit = len(weights)
    raw_best, raw_worst = _column_extrema(numeric_matrix, directions)

    vikor_s: list[float] = []
    vikor_r: list[float] = []
    for r_idx in range(num_alts):
        regrets = [
            0.0
            if abs(raw_best[col] - raw_worst[col]) == 0.0
            else weights[col]
            * abs(raw_best[col] - numeric_matrix[r_idx][col])
            / abs(raw_best[col] - raw_worst[col])
            for col in range(num_crit)
        ]
        vikor_s.append(sum(regrets))
        vikor_r.append(max(regrets))

    s_best, s_worst = min(vikor_s), max(vikor_s)
    r_best, r_worst = min(vikor_r), max(vikor_r)
    vikor_q = [
        round(
            v * (0.0 if s_worst == s_best else (vikor_s[r_idx] - s_best) / (s_worst - s_best))
            + (1.0 - v)
            * (0.0 if r_worst == r_best else (vikor_r[r_idx] - r_best) / (r_worst - r_best)),
            6,
        )
        for r_idx in range(num_alts)
    ]
    return vikor_s, vikor_r, vikor_q


def _build_mcda_rankings(
    alt_names: Sequence[str],
    topsis_scores: Sequence[float],
    vikor_s: Sequence[float],
    vikor_r: Sequence[float],
    vikor_q: Sequence[float],
) -> tuple[list[dict[str, Any]], str]:
    """Assemble deterministic TOPSIS and VIKOR ranking entries."""
    num_alts = len(alt_names)
    topsis_order = sorted(range(num_alts), key=lambda idx: (-topsis_scores[idx], alt_names[idx]))
    vikor_order = sorted(range(num_alts), key=lambda idx: (vikor_q[idx], alt_names[idx]))
    topsis_rank_map = {idx: rank for rank, idx in enumerate(topsis_order, start=1)}
    vikor_rank_map = {idx: rank for rank, idx in enumerate(vikor_order, start=1)}

    rankings = [
        {
            "alternative": alt_names[idx],
            "topsis_closeness": topsis_scores[idx],
            "topsis_rank": topsis_rank_map[idx],
            "vikor_s": round(vikor_s[idx], 6),
            "vikor_r": round(vikor_r[idx], 6),
            "vikor_q": vikor_q[idx],
            "vikor_rank": vikor_rank_map[idx],
        }
        for idx in topsis_order
    ]
    return rankings, alt_names[vikor_order[0]]


def score_mcda_topsis_vikor(
    alternatives: Sequence[str],
    criteria: Sequence[Mapping[str, Any]],
    matrix: Sequence[Sequence[float]],
    *,
    v: float = 0.5,
) -> dict[str, Any]:
    """Rank alternatives deterministically with paired TOPSIS closeness and VIKOR compromise."""
    alt_names = _validate_mcda_alternatives(alternatives)
    if not (0.0 <= v <= 1.0):
        raise ValueError(f"VIKOR strategy weight v must lie in [0.0, 1.0], got {v}.")

    crit_names, weights, directions = _parse_mcda_criteria(criteria)
    numeric_matrix = _parse_mcda_matrix(matrix, len(alt_names), len(crit_names))
    topsis_scores = _compute_topsis_closeness(numeric_matrix, weights, directions)
    vikor_s, vikor_r, vikor_q = _compute_vikor_metrics(numeric_matrix, weights, directions, v)
    rankings, vikor_best = _build_mcda_rankings(
        alt_names, topsis_scores, vikor_s, vikor_r, vikor_q
    )

    result: dict[str, Any] = {
        "method": "topsis_vikor",
        "strategy_v": round(v, 4),
        "normalized_weights": {
            crit_names[col]: round(weights[col], 6) for col in range(len(crit_names))
        },
        "rankings": rankings,
        "recommended_alternative": rankings[0]["alternative"],
        "vikor_best_alternative": vikor_best,
    }
    result["receipt_sha256"] = _canonical_sha256(result)
    return result


def classify_door_reversibility(
    action: str,
    *,
    reversible: bool = True,
    rollback_hours: float = 1.0,
    blast_radius: str = "local",
    affects_external_state: bool = False,
    compliance_impact: bool = False,
) -> dict[str, Any]:
    """Classify a candidate decision as ONE_WAY_DOOR or TWO_WAY_DOOR."""
    clean_action = str(action).strip()
    if not clean_action:
        raise ValueError("Action description must be a non-empty string.")

    radius = str(blast_radius).strip().lower()
    if radius not in _BLAST_RADIUS_WEIGHTS:
        raise ValueError(
            f"Unsupported blast_radius {blast_radius!r}; expected one of "
            f"{sorted(_BLAST_RADIUS_WEIGHTS)}."
        )

    hours = float(rollback_hours)
    if not math.isfinite(hours) or hours < 0.0:
        raise ValueError("rollback_hours must be finite and non-negative.")

    risk_score = _BLAST_RADIUS_WEIGHTS[radius]
    factors: list[str] = [f"blast_radius:{radius}"]

    if not reversible:
        risk_score += 45.0
        factors.append("irreversible_change")
    if hours > 24.0:
        risk_score += 20.0
        factors.append("rollback_exceeds_24h")
    elif hours > 4.0:
        risk_score += 10.0
        factors.append("rollback_exceeds_4h")
    if affects_external_state:
        risk_score += 25.0
        factors.append("mutates_external_state")
    if compliance_impact:
        risk_score += 25.0
        factors.append("compliance_or_security_impact")

    bounded_risk = round(min(100.0, risk_score), 2)
    is_one_way = (
        (not reversible)
        or radius == "public"
        or affects_external_state
        or compliance_impact
        or hours > 24.0
        or bounded_risk >= 50.0
    )
    door_type = "ONE_WAY_DOOR" if is_one_way else "TWO_WAY_DOOR"
    recommendation = (
        "Halt at WAITING_HUMAN for explicit approval and rollback rehearsal."
        if is_one_way
        else "Proceed autonomously under automated verification and rollback receipt."
    )

    result: dict[str, Any] = {
        "action": clean_action,
        "door_type": door_type,
        "requires_human_approval": is_one_way,
        "risk_score": bounded_risk,
        "factors": factors,
        "recommendation": recommendation,
    }
    result["receipt_sha256"] = _canonical_sha256(result)
    return result


def _handle_decision_adjudicate(arguments: dict[str, Any]) -> dict[str, Any]:
    """Execute MCP or REST decision adjudication combining Dung semantics and door typing."""
    raw_args = arguments.get("arguments", [])
    raw_attacks = arguments.get("attacks", [])
    if not isinstance(raw_args, list) or not isinstance(raw_attacks, list):
        raise ValueError("'arguments' and 'attacks' must be JSON lists.")

    dung = solve_dung_grounded(raw_args, raw_attacks)
    output: dict[str, Any] = {"pack": PACK_NAME, "adjudication": dung}

    if "action" in arguments and str(arguments.get("action", "")).strip():
        output["door"] = classify_door_reversibility(
            str(arguments["action"]),
            reversible=bool(arguments.get("reversible", True)),
            rollback_hours=float(arguments.get("rollback_hours", 1.0)),
            blast_radius=str(arguments.get("blast_radius", "local")),
            affects_external_state=bool(arguments.get("affects_external_state", False)),
            compliance_impact=bool(arguments.get("compliance_impact", False)),
        )
    return output


def _handle_decision_mcda_rank(arguments: dict[str, Any]) -> dict[str, Any]:
    """Execute MCP or REST TOPSIS/VIKOR MCDA matrix ranking."""
    alternatives = arguments.get("alternatives", [])
    criteria = arguments.get("criteria", [])
    matrix = arguments.get("matrix", [])
    v_weight = float(arguments.get("v", 0.5))
    if not isinstance(alternatives, list) or not isinstance(criteria, list) or not isinstance(matrix, list):
        raise ValueError("'alternatives', 'criteria', and 'matrix' must be JSON lists.")
    scored = score_mcda_topsis_vikor(alternatives, criteria, matrix, v=v_weight)
    return {"pack": PACK_NAME, "mcda": scored}


def query_decision_vault(
    query: str,
    *,
    limit: int = 10,
    legacy_root: Path | None = None,
    indexes_dir: Path | None = None,
    config: Any | None = None,
) -> dict[str, Any]:
    """Query the read-only experiences index via VaultMountService with safe fallback."""
    cleaned = query.strip()
    fallback: dict[str, Any] = {
        "pack": PACK_NAME,
        "index_id": "experiences",
        "query": cleaned,
        "mounted": False,
        "hits": [],
        "fallback": True,
    }
    if not cleaned:
        return fallback
    try:
        vaults_mod = importlib.import_module("tqr.vaults.service")
    except (ImportError, ModuleNotFoundError):
        return fallback

    service_cls = getattr(vaults_mod, "VaultMountService", None)
    if service_cls is None:
        return fallback

    try:
        svc = service_cls(config=config, legacy_root=legacy_root, indexes_dir=indexes_dir)
        result = svc.search_index("experiences", cleaned, limit=limit)
        payload = dict(result)
        payload.setdefault("pack", PACK_NAME)
        payload.setdefault("index_id", "experiences")
        return payload
    except (OSError, RuntimeError, TypeError, ValueError, LookupError, sqlite3.Error) as exc:
        fallback["status"] = "error"
        fallback["error"] = f"{type(exc).__name__}: {exc}"
        return fallback


def _load_sibling_bridge_callable(attr_name: str) -> Callable[..., Any] | None:
    """Import tqr.bridges.siblings optionally and return the requested callable."""
    try:
        siblings_mod = importlib.import_module("tqr.bridges.siblings")
    except (ImportError, ModuleNotFoundError):
        return None
    fn = getattr(siblings_mod, attr_name, None)
    return cast(Callable[..., Any], fn) if callable(fn) else None


def probe_rostra_bridge(*, force_fallback: bool = False) -> dict[str, Any]:
    """Probe optional rostra sibling package via tqr.bridges.siblings or importlib."""
    if force_fallback:
        return {
            "pack": PACK_NAME,
            "bridge": "rostra",
            "available": False,
            "backend": "stdlib_fallback",
        }
    runtime_error: str | None = None
    probe_fn = _load_sibling_bridge_callable("probe_sibling_bridges")
    if probe_fn is not None:
        try:
            probed = probe_fn(force_fallback=False)
            entry = probed.get("rostra") if isinstance(probed, Mapping) else None
            if isinstance(entry, dict):
                avail = bool(entry.get("available", False))
                return {
                    "pack": PACK_NAME,
                    "bridge": "rostra",
                    "available": avail,
                    "backend": "rostra" if avail else "stdlib_fallback",
                    "details": entry,
                }
        except (OSError, RuntimeError, TypeError, ValueError, LookupError, AttributeError) as exc:
            runtime_error = f"{type(exc).__name__}: {exc}"

    avail = importlib.util.find_spec("rostra") is not None
    fallback: dict[str, Any] = {
        "pack": PACK_NAME,
        "bridge": "rostra",
        "available": avail,
        "backend": "rostra" if avail else "stdlib_fallback",
    }
    if runtime_error is not None:
        fallback["status"] = "error"
        fallback["error"] = runtime_error
    return fallback


def adjudicate_with_bridge(
    arguments: Sequence[str],
    attacks: Sequence[Sequence[str]],
    *,
    force_fallback: bool = False,
) -> dict[str, Any]:
    """Compute Dung grounded extension delegating optionally to rostra bridge."""
    baseline = solve_dung_grounded(arguments, attacks)
    bridge_meta = probe_rostra_bridge(force_fallback=force_fallback)
    if not force_fallback:
        adjudicate_fn = _load_sibling_bridge_callable("bridge_rostra_adjudicate")
        if adjudicate_fn is not None:
            try:
                bridged = adjudicate_fn(list(arguments), [list(a) for a in attacks])
                if isinstance(bridged, dict) and "accepted" in bridged:
                    baseline["bridge_backend"] = str(bridged.get("backend", bridge_meta["backend"]))
                    baseline["bridge_available"] = bool(bridge_meta["available"])
                    return baseline
            except (OSError, RuntimeError, TypeError, ValueError, LookupError, AttributeError) as exc:
                baseline["bridge_status"] = "error"
                baseline["bridge_error"] = f"{type(exc).__name__}: {exc}"
    baseline["bridge_backend"] = str(bridge_meta["backend"])
    baseline["bridge_available"] = bool(bridge_meta["available"])
    return baseline


def run_decision_crucible(
    action: str,
    *,
    reversible: bool = True,
    rollback_hours: float = 1.0,
    blast_radius: str = "local",
    ruin_probability: float = 0.0,
    max_tolerable_ruin: float = 0.01,
    alternatives: Sequence[str] | None = None,
    criteria: Sequence[Mapping[str, Any]] | None = None,
    matrix: Sequence[Sequence[float]] | None = None,
) -> dict[str, Any]:
    """Run deterministic Zero-Ruin + Door + TOPSIS/VIKOR Decision Crucible."""
    if not (0.0 <= ruin_probability <= 1.0):
        raise ValueError("ruin_probability must lie in [0.0, 1.0].")
    if not (0.0 <= max_tolerable_ruin <= 1.0):
        raise ValueError("max_tolerable_ruin must lie in [0.0, 1.0].")

    door = classify_door_reversibility(
        action,
        reversible=reversible,
        rollback_hours=rollback_hours,
        blast_radius=blast_radius,
    )
    vetoed = ruin_probability > max_tolerable_ruin
    alts = list(alternatives) if alternatives is not None else ["option_a", "option_b", "status_quo"]
    crits = (
        list(criteria)
        if criteria is not None
        else [
            {"name": "reliability", "weight": 0.6, "direction": "benefit"},
            {"name": "cost", "weight": 0.4, "direction": "cost"},
        ]
    )
    mat = (
        [list(row) for row in matrix]
        if matrix is not None
        else [[9.0, 3.0], [7.0, 5.0], [6.0, 2.0]]
    )
    mcda = score_mcda_topsis_vikor(alts, crits, mat)

    if vetoed:
        verdict = "VETOED_ZERO_RUIN"
    elif door["door_type"] == "ONE_WAY_DOOR":
        verdict = "WAITING_HUMAN"
    else:
        verdict = "PROCEED_TWO_WAY"

    result: dict[str, Any] = {
        "pack": PACK_NAME,
        "action": action.strip(),
        "zero_ruin_passed": not vetoed,
        "ruin_probability": round(ruin_probability, 6),
        "max_tolerable_ruin": round(max_tolerable_ruin, 6),
        "verdict": verdict,
        "door": door,
        "mcda": mcda,
    }
    result["receipt_sha256"] = _canonical_sha256(result)
    return result


def validate_pdd_rationale(
    action: str,
    *,
    door_type: str = "TWO_WAY_DOOR",
    layers: Sequence[str] | None = None,
    has_kill_criteria: bool = True,
) -> dict[str, Any]:
    """Validate 5-layer (L1-L5) First-Principles PDD rationale contract."""
    clean_action = action.strip()
    if not clean_action:
        raise ValueError("action must be a non-empty string.")
    norm_door = door_type.strip().upper()
    if norm_door not in {"TWO_WAY_DOOR", "ONE_WAY_DOOR"}:
        raise ValueError("door_type must be TWO_WAY_DOOR or ONE_WAY_DOOR.")

    required_layers = ("L1", "L2", "L3", "L4", "L5")
    present_layers = (
        tuple(str(item).strip().upper() for item in layers)
        if layers is not None
        else required_layers
    )
    missing_layers = [layer for layer in required_layers if layer not in set(present_layers)]
    passed = len(missing_layers) == 0 and has_kill_criteria

    result: dict[str, Any] = {
        "pack": PACK_NAME,
        "action": clean_action,
        "door_type": norm_door,
        "requires_human_approval": norm_door == "ONE_WAY_DOOR",
        "required_layers": list(required_layers),
        "present_layers": list(present_layers),
        "missing_layers": missing_layers,
        "has_kill_criteria": has_kill_criteria,
        "passed": passed,
    }
    result["receipt_sha256"] = _canonical_sha256(result)
    return result


def _emit_cli(payload: dict[str, Any], *, as_json: bool, prefix: str = "decision") -> int:
    if as_json:
        sys.stdout.write(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    else:
        summary = ", ".join(
            f"{k}={v}" for k, v in payload.items() if not isinstance(v, (list, dict))
        )
        sys.stdout.write(f"[{prefix}] {summary}\n")
    return 0


def _cmd_decision_cli(args: argparse.Namespace) -> int:
    action = str(getattr(args, "decision_action", "") or "status")
    as_json = bool(getattr(args, "json", False))

    if action == "argue":
        raw_args = str(getattr(args, "arguments", "a,b,c"))
        raw_attacks = str(getattr(args, "attacks", "c:b,b:a"))
        arg_list = [tok.strip() for tok in raw_args.split(",") if tok.strip()]
        attack_list: list[list[str]] = []
        for pair in raw_attacks.split(","):
            cleaned = pair.strip()
            if ":" in cleaned:
                src, dst = cleaned.split(":", 1)
                attack_list.append([src.strip(), dst.strip()])
        res = adjudicate_with_bridge(
            arg_list,
            attack_list,
            force_fallback=bool(getattr(args, "fallback", False)),
        )
        return _emit_cli(res, as_json=as_json)

    if action == "mcda":
        res = score_mcda_topsis_vikor(
            alternatives=["alpha", "beta", "gamma"],
            criteria=[
                {"name": "quality", "weight": 0.6, "direction": "benefit"},
                {"name": "cost", "weight": 0.4, "direction": "cost"},
            ],
            matrix=[[9.0, 2.0], [5.0, 8.0], [7.0, 5.0]],
            v=float(getattr(args, "v", 0.5)),
        )
        return _emit_cli(res, as_json=as_json)

    if action in {"door", "triage"}:
        res = classify_door_reversibility(
            str(getattr(args, "action", "Update local threshold")),
            reversible=not bool(getattr(args, "irreversible", False)),
            rollback_hours=float(getattr(args, "rollback_hours", 1.0)),
            blast_radius=str(getattr(args, "blast_radius", "local")),
            affects_external_state=bool(getattr(args, "external", False)),
            compliance_impact=bool(getattr(args, "compliance", False)),
        )
        return _emit_cli(res, as_json=as_json)

    if action == "bridge":
        res = probe_rostra_bridge(force_fallback=bool(getattr(args, "fallback", False)))
        return _emit_cli(res, as_json=as_json)

    payload: dict[str, Any] = {
        "pack": PACK_NAME,
        "version": PACK_VERSION,
        "protocol": PACK_PROTOCOL,
        "commands": ["argue", "mcda", "door", "triage", "bridge"],
        "status": "ready",
    }
    return _emit_cli(payload, as_json=as_json)


def _cmd_crucible_cli(args: argparse.Namespace) -> int:
    action = str(getattr(args, "crucible_action", "") or "evaluate")
    as_json = bool(getattr(args, "json", False))
    if action == "status":
        payload: dict[str, Any] = {
            "pack": PACK_NAME,
            "engine": "decision_crucible",
            "axioms": 15,
            "status": "ready",
        }
        return _emit_cli(payload, as_json=as_json, prefix="crucible")

    res = run_decision_crucible(
        str(getattr(args, "action", "Evaluate release candidate")),
        reversible=not bool(getattr(args, "irreversible", False)),
        rollback_hours=float(getattr(args, "rollback_hours", 1.0)),
        blast_radius=str(getattr(args, "blast_radius", "local")),
        ruin_probability=float(getattr(args, "ruin_prob", 0.0)),
        max_tolerable_ruin=float(getattr(args, "max_ruin", 0.01)),
    )
    return _emit_cli(res, as_json=as_json, prefix="crucible")


def _cmd_pdd_cli(args: argparse.Namespace) -> int:
    action = str(getattr(args, "pdd_action", "") or "rationale")
    as_json = bool(getattr(args, "json", False))
    if action == "door":
        res = classify_door_reversibility(
            str(getattr(args, "action", "Update specification")),
            reversible=not bool(getattr(args, "irreversible", False)),
            rollback_hours=float(getattr(args, "rollback_hours", 1.0)),
            blast_radius=str(getattr(args, "blast_radius", "local")),
        )
        return _emit_cli(res, as_json=as_json, prefix="pdd")

    raw_layers = getattr(args, "layers", None)
    layers_seq: list[str] | None = None
    if isinstance(raw_layers, str) and raw_layers.strip():
        layers_seq = [tok.strip() for tok in raw_layers.split(",") if tok.strip()]
    res = validate_pdd_rationale(
        str(getattr(args, "action", "Approve architecture specification")),
        door_type=str(getattr(args, "door", "TWO_WAY_DOOR")),
        layers=layers_seq,
        has_kill_criteria=not bool(getattr(args, "no_kill_criteria", False)),
    )
    return _emit_cli(res, as_json=as_json, prefix="pdd")


def _build_fastapi_router() -> Any | None:
    """Build the FastAPI APIRouter for /api/v1/packs/decision-making/*."""
    try:
        from fastapi import APIRouter, HTTPException
    except ImportError:  # pragma: no cover - optional server extra
        return None

    router = APIRouter()

    @router.get("/status")
    def pack_status() -> dict[str, Any]:
        return {
            "status": "ok",
            "pack": PACK_NAME,
            "slug": PACK_SLUG,
            "version": PACK_VERSION,
            "protocol": PACK_PROTOCOL,
            "capabilities": [
                "dung_grounded_argumentation",
                "mcda_topsis_vikor",
                "door_reversibility_classifier",
            ],
            "endpoints": ["/status", "/adjudicate", "/mcda"],
        }

    @router.post("/adjudicate")
    def adjudicate_endpoint(payload: dict[str, Any]) -> dict[str, Any]:
        try:
            return _handle_decision_adjudicate(payload)
        except (ValueError, TypeError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @router.post("/mcda")
    def mcda_endpoint(payload: dict[str, Any]) -> dict[str, Any]:
        try:
            return _handle_decision_mcda_rank(payload)
        except (ValueError, TypeError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    return router


class DecisionMakingPackPlugin:
    """HarnessPack v1 plugin for deterministic argumentation and MCDA decisioning."""

    name = PACK_NAME
    version = PACK_VERSION
    tier = "public"
    pack_protocol = PACK_PROTOCOL
    private_quarantined = False
    allow_public_release = True

    @hookimpl
    def register_cli_commands(self, subparsers: Any) -> list[str]:
        """Attach `decision`, `crucible`, and `pdd` CLI subcommands."""
        p_dec = subparsers.add_parser(
            "decision",
            help="Run Dung argumentation, TOPSIS/VIKOR MCDA, and door reversibility triage.",
        )
        p_dec.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_dec.set_defaults(func=_cmd_decision_cli)
        d_sub = p_dec.add_subparsers(dest="decision_action")

        p_argue = d_sub.add_parser("argue", help="Compute Dung grounded extension.")
        p_argue.add_argument("--arguments", default="a,b,c")
        p_argue.add_argument("--attacks", default="c:b,b:a")
        p_argue.add_argument("--fallback", action="store_true")
        p_argue.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_argue.set_defaults(func=_cmd_decision_cli)

        p_mcda = d_sub.add_parser("mcda", help="Run TOPSIS/VIKOR MCDA scoring.")
        p_mcda.add_argument("--v", type=float, default=0.5)
        p_mcda.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_mcda.set_defaults(func=_cmd_decision_cli)

        for door_cmd in ("door", "triage"):
            p_door = d_sub.add_parser(door_cmd, help="Classify ONE_WAY_DOOR vs TWO_WAY_DOOR.")
            p_door.add_argument("--action", default="Adjust local threshold")
            p_door.add_argument("--irreversible", action="store_true")
            p_door.add_argument("--rollback-hours", type=float, default=1.0)
            p_door.add_argument(
                "--blast-radius",
                choices=["local", "service", "organization", "public"],
                default="local",
            )
            p_door.add_argument("--external", action="store_true")
            p_door.add_argument("--compliance", action="store_true")
            p_door.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
            p_door.set_defaults(func=_cmd_decision_cli)

        p_br = d_sub.add_parser("bridge", help="Inspect optional rostra sibling bridge.")
        p_br.add_argument("--fallback", action="store_true")
        p_br.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_br.set_defaults(func=_cmd_decision_cli)

        p_cruc = subparsers.add_parser(
            "crucible",
            help="Run Zero-Ruin + Door + TOPSIS/VIKOR Decision Crucible evaluation.",
        )
        p_cruc.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_cruc.set_defaults(func=_cmd_crucible_cli)
        c_sub = p_cruc.add_subparsers(dest="crucible_action")

        p_ceval = c_sub.add_parser("evaluate", help="Evaluate candidate action through crucible.")
        p_ceval.add_argument("--action", default="Evaluate candidate release")
        p_ceval.add_argument("--irreversible", action="store_true")
        p_ceval.add_argument("--rollback-hours", type=float, default=1.0)
        p_ceval.add_argument(
            "--blast-radius",
            choices=["local", "service", "organization", "public"],
            default="local",
        )
        p_ceval.add_argument("--ruin-prob", type=float, default=0.0)
        p_ceval.add_argument("--max-ruin", type=float, default=0.01)
        p_ceval.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_ceval.set_defaults(func=_cmd_crucible_cli)

        p_cstat = c_sub.add_parser("status", help="Inspect Decision Crucible status.")
        p_cstat.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_cstat.set_defaults(func=_cmd_crucible_cli)

        p_pdd = subparsers.add_parser(
            "pdd",
            help="Validate 5-layer First-Principles Rationale and door reversibility specs.",
        )
        p_pdd.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_pdd.set_defaults(func=_cmd_pdd_cli)
        pdd_sub = p_pdd.add_subparsers(dest="pdd_action")

        for rat_cmd in ("rationale", "spec-check"):
            p_rat = pdd_sub.add_parser(rat_cmd, help="Validate L1-L5 ADR rationale contract.")
            p_rat.add_argument("--action", default="Approve architecture specification")
            p_rat.add_argument("--door", choices=["TWO_WAY_DOOR", "ONE_WAY_DOOR"], default="TWO_WAY_DOOR")
            p_rat.add_argument("--layers", default=None)
            p_rat.add_argument("--no-kill-criteria", action="store_true")
            p_rat.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
            p_rat.set_defaults(func=_cmd_pdd_cli)

        p_pdoor = pdd_sub.add_parser("door", help="Classify specification change door type.")
        p_pdoor.add_argument("--action", default="Update specification")
        p_pdoor.add_argument("--irreversible", action="store_true")
        p_pdoor.add_argument("--rollback-hours", type=float, default=1.0)
        p_pdoor.add_argument(
            "--blast-radius",
            choices=["local", "service", "organization", "public"],
            default="local",
        )
        p_pdoor.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_pdoor.set_defaults(func=_cmd_pdd_cli)

        return ["decision", "crucible", "pdd"]

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose decision_adjudicate and decision_mcda_rank over JSON-RPC 2.0 MCP."""
        return [
            {
                "name": "decision_adjudicate",
                "description": (
                    "Compute Dung grounded argumentation extension and optional "
                    "ONE_WAY_DOOR vs TWO_WAY_DOOR reversibility classification."
                ),
                "inputSchema": {
                    "type": "object",
                    "required": ["arguments", "attacks"],
                    "properties": {
                        "arguments": {"type": "array", "items": {"type": "string"}},
                        "attacks": {
                            "type": "array",
                            "items": {
                                "type": "array",
                                "items": {"type": "string"},
                                "minItems": 2,
                                "maxItems": 2,
                            },
                        },
                        "action": {"type": "string"},
                        "reversible": {"type": "boolean"},
                        "rollback_hours": {"type": "number"},
                        "blast_radius": {
                            "type": "string",
                            "enum": ["local", "service", "organization", "public"],
                        },
                        "affects_external_state": {"type": "boolean"},
                        "compliance_impact": {"type": "boolean"},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_decision_adjudicate,
                "source": PACK_NAME,
            },
            {
                "name": "decision_mcda_rank",
                "description": (
                    "Rank decision alternatives deterministically using TOPSIS closeness "
                    "and VIKOR compromise scoring."
                ),
                "inputSchema": {
                    "type": "object",
                    "required": ["alternatives", "criteria", "matrix"],
                    "properties": {
                        "alternatives": {"type": "array", "items": {"type": "string"}},
                        "criteria": {
                            "type": "array",
                            "items": {
                                "type": "object",
                                "required": ["name", "weight"],
                                "properties": {
                                    "name": {"type": "string"},
                                    "weight": {"type": "number"},
                                    "direction": {
                                        "type": "string",
                                        "enum": ["benefit", "cost"],
                                    },
                                },
                            },
                        },
                        "matrix": {
                            "type": "array",
                            "items": {"type": "array", "items": {"type": "number"}},
                        },
                        "v": {"type": "number"},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_decision_mcda_rank,
                "source": PACK_NAME,
            },
        ]

    @hookimpl
    def register_fastapi_routers(self) -> list[Any]:
        """Mount /api/v1/packs/decision-making/{status,adjudicate,mcda}."""
        router = _build_fastapi_router()
        if router is None:
            return []
        return [(PACK_SLUG, router)]

    @hookimpl
    def register_workbench_views(self) -> list[dict[str, Any]]:
        """Register Decision Making Workbench UI tab descriptor."""
        return [
            {
                "id": "pack-decision-making",
                "label": "Decision Making",
                "route": "#view=pack-decision-making",
                "endpoint": "/api/v1/packs/decision-making/status",
                "pack": PACK_NAME,
                "description": (
                    "Dung grounded argumentation solver, TOPSIS/VIKOR MCDA matrix, "
                    "and reversibility door classifier."
                ),
            }
        ]

    @hookimpl
    def register_data_vaults(self) -> list[dict[str, Any]]:
        """Declare read-only decision precedent and experience vault."""
        return [
            {
                "vault_id": "decision_making_adr_vault",
                "relative_path": "vaults/decision_making",
                "pack": PACK_NAME,
                "tier": "public",
                "read_only": True,
                "engine": "sqlite_fts5",
                "source_index": "experiences",
                "source_relpath": "var/indexes/experiences.db",
                "env_var": "TQR_DECISION_EXPERIENCES_DB",
                "description": (
                    "Read-only experience and ADR precedent index supporting "
                    "calibration and pre-mortem checks."
                ),
            }
        ]

    @hookimpl
    def register_palace_wings(self) -> list[dict[str, Any]]:
        """Register the decision_making wing and canonical 8-field public Palace tunnels."""
        return [
            {
                "id": PACK_NAME,
                "name": "Decision Making Wing",
                "pack": PACK_NAME,
                "tier": "public",
                "halls": [
                    "formal_isomorphism",
                    "algedonic_bypass",
                    "verification_gate",
                    "methodological",
                    "mnemonic_index",
                ],
                "tunnels": [
                    {
                        "id": "tunnel_eloquence_decision_rhetoric_debate",
                        "domain_a": "eloquence",
                        "domain_b": "decision_making",
                        "type": "operational_bridge",
                        "hall": "formal_isomorphism",
                        "weight": 0.91,
                        "bidirectional": True,
                        "corpus_lending": ["eloquence"],
                        "boundary_object": "Classical 5+3 Canons <-> Parliamentary Factions & Formal Logic",
                        "node_a": "domains/eloquence/logic/README.md",
                        "node_b": "domains/decision_making/ccm/standards/dialectical_argumentation_and_negotiation.md",
                        "description": "Connects forensic rhetoric and logic canons to parliamentary debate and Dung adjudication.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_quality_decision_deming_funnel",
                        "domain_a": "quality",
                        "domain_b": "decision_making",
                        "type": "governance_gate",
                        "hall": "algedonic_bypass",
                        "weight": 0.93,
                        "bidirectional": True,
                        "corpus_lending": ["quality", "science"],
                        "boundary_object": "Deming Funnel Rule 1 Anti-Tampering & MSA %GRR Gate",
                        "node_a": "domains/quality/ccm/README.md",
                        "node_b": "domains/decision_making/ccm/standards/deming_variation_tampering_and_msa_gates.md",
                        "description": "Prevents reactive tampering on common-cause noise during MCDA and executive arbitration.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_science_decision_pearl_do_calculus",
                        "domain_a": "science",
                        "domain_b": "decision_making",
                        "type": "operational_bridge",
                        "hall": "formal_isomorphism",
                        "weight": 0.96,
                        "bidirectional": True,
                        "corpus_lending": ["science"],
                        "boundary_object": "Pearl SCM do(X), Bayes Updating & Dung Hypothesis Adjudication",
                        "node_a": "domains/science/ccm/README.md",
                        "node_b": "domains/decision_making/ccm/standards/causal_and_game_theoretic_arbitration.md",
                        "description": "Couples scientific causal identification with constitutional decision arbitration.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_decision_coding_adr_doors",
                        "domain_a": "decision_making",
                        "domain_b": "coding",
                        "type": "governance_gate",
                        "hall": "algedonic_bypass",
                        "weight": 0.91,
                        "bidirectional": True,
                        "corpus_lending": ["quality", "experiences"],
                        "boundary_object": "One-Way vs Two-Way Door Taxonomy & 5-Layer Architecture ADR",
                        "node_a": "domains/decision_making/ccm/standards/decision_taxonomy_and_routing_fsm.md",
                        "node_b": "domains/coding/ccm/README.md",
                        "description": "Routes irreversible software architecture changes through One-Way Door human approval.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_decision_evals_eu_ai_governance",
                        "domain_a": "decision_making",
                        "domain_b": "evals_governance",
                        "type": "governance_gate",
                        "hall": "verification_gate",
                        "weight": 0.92,
                        "bidirectional": True,
                        "corpus_lending": ["experiences"],
                        "boundary_object": "4-Role Enterprise Governance & EU AI Act Risk-Tier Conformity",
                        "node_a": "domains/decision_making/ccm/standards/enterprise_governance_and_eu_ai_act.md",
                        "node_b": "domains/evals_governance/ccm/README.md",
                        "description": "Links constitutional decision governance with sealed evaluation compliance receipts.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_decision_software_factory_mcda_gate",
                        "domain_a": "decision_making",
                        "domain_b": "software_factory",
                        "type": "operational_bridge",
                        "hall": "methodological",
                        "weight": 0.89,
                        "bidirectional": True,
                        "corpus_lending": ["quality"],
                        "boundary_object": "Stage-3 Rationale/MCDA/Rostra Conveyor Gate",
                        "node_a": "domains/decision_making/ccm/standards/mcda_bwm_and_fire_filters_crucible.md",
                        "node_b": "domains/software_factory/architecture/production_line_blueprint.md",
                        "description": "Embeds BWM/TOPSIS/VIKOR MCDA arbitration into Stage 3 of the production conveyor.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_decision_okf_constitutional_axioms",
                        "domain_a": "decision_making",
                        "domain_b": "okf",
                        "type": "governance_gate",
                        "hall": "formal_isomorphism",
                        "weight": 0.90,
                        "bidirectional": True,
                        "corpus_lending": ["experiences"],
                        "boundary_object": "15 Constitutional Decision Axioms <-> Autonomous Decision Engine",
                        "node_a": "domains/decision_making/ccm/standards/axioms_and_first_principles.md",
                        "node_b": "okf/index.md",
                        "description": "Grounds OKF autonomous decision standards in formal constitutional axioms.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_artifacts_decision_adr_archive",
                        "domain_a": "artifacts",
                        "domain_b": "decision_making",
                        "type": "peer_association",
                        "hall": "mnemonic_index",
                        "weight": 0.87,
                        "bidirectional": True,
                        "corpus_lending": ["experiences"],
                        "boundary_object": "5-Layer ADR Archive & Reconsider Trigger Memory",
                        "node_a": "artifacts/README.md",
                        "node_b": "domains/decision_making/materials/templates/decision_adr_5layer_template.md",
                        "description": "Indexes architectural and strategic ADRs in durable SDD artifact memory.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_linguistics_decision_formal_logic_ast",
                        "domain_a": "linguistics",
                        "domain_b": "decision_making",
                        "type": "operational_bridge",
                        "hall": "formal_isomorphism",
                        "weight": 0.89,
                        "bidirectional": True,
                        "corpus_lending": ["science", "eloquence"],
                        "boundary_object": "EXCEPT/UNLESS Deontic Logic AST <-> Formal Decision Calculi",
                        "node_a": "domains/linguistics/ccm/standards/overview.md",
                        "node_b": "domains/decision_making/ccm/standards/philosophical_and_formal_logic_decision_systems.md",
                        "description": "Maps linguistic exception clauses into unambiguous formal logic decision trees.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                ],
                "description": (
                    "Structured argumentation semantics, MCDA matrix synthesis, "
                    "and reversibility governance."
                ),
            }
        ]

    @hookimpl
    def register_host_assets(self) -> dict[str, Any]:
        """Register bounded host IDE skills, governance rules, and workflows."""
        return {
            "pack": PACK_NAME,
            "protocol": PACK_PROTOCOL,
            "max_hook_chars": MAX_HOOK_CHARS,
            "skills": ["skills/decision-making/SKILL.md"],
            "rules": ["rules/decision-making-governance.md"],
            "agents": [],
            "workflows": ["workflows/decision_making_flow.yaml"],
            "hooks": [],
        }

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Register Open Factory Spec production line metadata."""
        return [
            {
                "id": "decision-making-line",
                "line_id": "decision-making-line",
                "name": "decision-making-line",
                "pack": PACK_NAME,
                "factory_spec": "factory.yaml",
                "spec": "factory.yaml",
                "ofs_version": "ofs/v1",
                "archetype": "harness-pack-public",
                "stages": [
                    "intake",
                    "spec",
                    "qloom-wave",
                    "implement",
                    "holdout-qa",
                    "doc-publish",
                    "release",
                ],
                "private_quarantined": False,
                "allow_public_release": True,
            }
        ]

    @hookimpl
    def register_workflows(self) -> list[dict[str, Any]]:
        """Register declarative decision-adjudication workflow formula."""
        return [
            {
                "id": "decision_making_flow",
                "pack": PACK_NAME,
                "protocol": PACK_PROTOCOL,
                "spec": "workflows/decision_making_flow.yaml",
            }
        ]


__all__ = [
    "MAX_HOOK_CHARS",
    "PACK_NAME",
    "PACK_PROTOCOL",
    "PACK_SLUG",
    "PACK_VERSION",
    "DecisionMakingPackPlugin",
    "adjudicate_with_bridge",
    "classify_door_reversibility",
    "probe_rostra_bridge",
    "query_decision_vault",
    "run_decision_crucible",
    "score_mcda_topsis_vikor",
    "solve_dung_grounded",
    "validate_pdd_rationale",
]
