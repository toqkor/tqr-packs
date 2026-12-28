"""Ars Memoriae, Mnemonics, Major System, Memory Palace, FSRS v5 DSR & Vivid Imagery Engine (v2.0) for domain:eloquence."""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import math
import os
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import requests

try:
    from .ingest_target_resources import (
        HEADERS,
        REQUEST_TIMEOUT_S,
        validate_pdf_bytes,
    )
except ImportError:
    from ingest_target_resources import HEADERS, REQUEST_TIMEOUT_S, validate_pdf_bytes
try:
    from ._tqr_compat import (
        BasedAssociativeRecall,
        check_gate_0_invariants,
        create_quipu_attestation,
        pack_root,
    )
except ImportError:
    from _tqr_compat import (
        BasedAssociativeRecall,
        check_gate_0_invariants,
        create_quipu_attestation,
        pack_root,
    )

ENGINE_VERSION: str = "2.0.0"

EBBINGHAUS_SCHEDULE: tuple[str, ...] = ("15m", "2h", "1d", "3d", "7d", "21d")
_SLUG_DASH_RE = re.compile(r"[^a-z0-9]+")
_TRANSFER_Q_LEAD_RE = re.compile(
    r"^(?:how|why|what|when|predict|apply|design|compare|explain|yak|chomu|shcho|koly|zastosuy|poyasny)\b",
    re.IGNORECASE,
)
_OUTLINE_BULLET_RE = re.compile(r"^\s*(?:\d+[.)]|[-*])\s*")

# FSRS v5 canonical power-law constants & 19 default parameters (w0..w18).
FSRS_V5_DECAY: float = -0.5
FSRS_V5_FACTOR: float = 19.0 / 81.0
FSRS_V5_DEFAULT_WEIGHTS: tuple[float, ...] = (
    0.40255,
    1.18385,
    3.173,
    15.69105,
    7.1949,
    0.5345,
    1.4604,
    0.0046,
    1.54575,
    0.1192,
    1.01925,
    1.9395,
    0.11,
    0.29605,
    2.2698,
    0.2315,
    2.9898,
    0.51655,
    0.6621,
)

MAJOR_MAP_EN: dict[str, str] = {
    "0": "s/z",
    "1": "t/d",
    "2": "n",
    "3": "m",
    "4": "r",
    "5": "l",
    "6": "sh/ch/j",
    "7": "k/g",
    "8": "f/v",
    "9": "p/b",
}

MAJOR_MAP_UK: dict[str, str] = {
    "0": "s/z/ts",
    "1": "t/d",
    "2": "n",
    "3": "m",
    "4": "r",
    "5": "l",
    "6": "sh/zh/ch/shch",
    "7": "k/g/h",
    "8": "f/v",
    "9": "p/b",
}

_ABSTRACT_SUFFIX_RE = re.compile(
    r"\b[a-zA-Z]{4,}(?:tion|sion|ment|ness|ity|ization|isation)\b"
    r"|\b[a-yaA-YaiyiyegIYiYeG]{4,}(?:nnya|ttya|ist|atsiya|yzatsiya)\b",
    re.UNICODE,
)
_CONCRETE_SENSORY_RE = re.compile(
    r"\b(?:lock|queue|train|rails|spark|mutex|door|mirror|fridge|sofa|window|bench|red|blue|cold|hot|loud|"
    r"snapped|froze|traced|swapped|watched|ms|sec|kg|km|"
    r"zamok|cherha|potyah|reyky|iskra|dveri|dzerkalo|kholodylnyk|dyvan|vikno|lava|chervonyy|kholodnyy|"
    r"huchnyy|zamerz|spalakhnuv|mc|sek|kh|km)\b",
    re.IGNORECASE | re.UNICODE,
)
_WORD_RE = re.compile(r"[^\W_]+", re.UNICODE)
_LIST_ITEM_RE = re.compile(r"^\s*(?:[-*]|\d+[.)])\s+.+$", re.MULTILINE)
_STOPWORDS: frozenset[str] = frozenset(
    {
        "the",
        "and",
        "for",
        "with",
        "from",
        "that",
        "this",
        "into",
        "onto",
        "over",
        "under",
        "about",
        "using",
        "their",
        "there",
        "what",
        "when",
        "where",
        "which",
        "will",
        "have",
        "been",
        "were",
        "they",
        "pro",
        "dlya",
        "pry",
        "pid",
        "nad",
        "mizh",
        "abo",
        "ale",
        "yakyy",
        "yaka",
        "yake",
        "yaki",
        "cherez",
        "pislya",
    }
)
_CAUSAL_HINT_RE = re.compile(
    r"\b(?:because|causes|leads|drives|prevents|reduces|increases|enables|triggers|since|therefore|thus|"
    r"so that|due to|by|via|mechanism|result|effect|when|if|"
    r"tomu shcho|oskilky|sprychynyaye|pryzvodyt|zmenshuye|pidsylyuye|blokuye|mekhanizm|vnaslidok|cherez te)\b",
    re.IGNORECASE | re.UNICODE,
)

_AIVAZOVSKY_LAYER_SPECS: tuple[tuple[str, str], ...] = (
    (
        "Macro Silhouette & Spatial Geometry",
        "Reconstruct overall horizon, room boundaries, major silhouettes, and left-to-right spatial ratios with eyes closed.",
    ),
    (
        "Lighting, Color Palette & Contrast Anchors",
        "Interrogate dominant colors, light source angle, shadow edges, and high-contrast focal points.",
    ),
    (
        "Micro-Details, Counts & Typography",
        "Count exact discrete objects (windows, buttons, lines, faces), read visible numbers/labels, and locate textures.",
    ),
    (
        "Posture, Motion Vectors & Periphery",
        "Recall edge-of-frame landmarks, spatial gaps, posture cues, and implied movement directions.",
    ),
    (
        "Cross-Modal Co-Sensations (5D Lock-In)",
        "Bind sound, temperature, tactile grit, and scent cues (Dodonova/Matyugin co-sensation) to stabilize the mental plate.",
    ),
    (
        "Reverse-Clock Audit & Blind-Spot Diff",
        "Scan the recalled scene counter-clockwise to expose hazy blanks before reopening eyes for the corrective pass.",
    ),
)

_KINETIC_ACTIONS: tuple[str, ...] = (
    "shatters glowing glass against",
    "welds a humming brass gear onto",
    "floods cold neon ink across",
    "hammers a ringing copper bell into",
    "spins an oversized prism above",
    "catapults crackling sparks over",
)


@dataclass(frozen=True, slots=True)
class MemoryPalacePlan:
    """Ordered Memory Palace walk sheet with Quintus Locus markers and Ebbinghaus schedule."""

    stations: tuple[dict[str, Any], ...]
    ebbinghaus_schedule: tuple[str, ...]
    attestation: dict[str, Any]


@dataclass(frozen=True, slots=True)
class ImageryAuditReport:
    """Audit report measuring concrete *Imagines Agentes* vividness vs abstract nominalizations."""

    passed: bool
    vividness_score: int
    abstract_count: int
    concrete_count: int
    max_list_items: int
    issues: tuple[str, ...]
    attestation: dict[str, Any]


@dataclass(frozen=True, slots=True)
class FSRSState:
    """Immutable FSRS v5 Difficulty-Stability-Retrievability (DSR) card/locus memory state."""

    difficulty: float = 5.0
    stability: float = 0.0
    reps: int = 0
    lapses: int = 0

    def __post_init__(self) -> None:
        if not (1.0 <= self.difficulty <= 10.0):
            raise ValueError(f"FSRS difficulty must lie in [1.0, 10.0], got {self.difficulty!r}")
        if self.stability < 0.0:
            raise ValueError(f"FSRS stability must be >= 0.0, got {self.stability!r}")
        if self.reps < 0 or self.lapses < 0:
            raise ValueError(f"FSRS reps and lapses must be >= 0, got reps={self.reps}, lapses={self.lapses}")


def _memory_dir(root: Path | None = None) -> Path:
    return pack_root(root) / "memory"


def _clamp_difficulty(value: float) -> float:
    return max(1.0, min(10.0, float(value)))


def _content_tokens(text: str) -> set[str]:
    return {
        tok.casefold()
        for tok in _WORD_RE.findall(text or "")
        if len(tok) >= 3 and tok.casefold() not in _STOPWORDS
    }


def fsrs_retrievability(
    elapsed_days: float,
    stability: float,
    decay: float = FSRS_V5_DECAY,
    factor: float = FSRS_V5_FACTOR,
) -> float:
    """Compute FSRS v5 power-law recall probability R(t, S) = (1 + factor * t / S) ** decay."""
    if elapsed_days < 0.0:
        raise ValueError(f"elapsed_days must be >= 0.0, got {elapsed_days!r}")
    if stability <= 0.0:
        raise ValueError(f"stability must be > 0.0, got {stability!r}")
    if decay >= 0.0:
        raise ValueError(f"decay must be < 0.0, got {decay!r}")
    if factor <= 0.0:
        raise ValueError(f"factor must be > 0.0, got {factor!r}")
    return float((1.0 + factor * (elapsed_days / stability)) ** decay)


def fsrs_next_interval(
    stability: float,
    desired_retention: float = 0.90,
    decay: float = FSRS_V5_DECAY,
    factor: float = FSRS_V5_FACTOR,
) -> float:
    """Invert FSRS v5 power-law forgetting curve to compute next interval in days for target retention."""
    if stability <= 0.0:
        raise ValueError(f"stability must be > 0.0, got {stability!r}")
    if not (0.0 < desired_retention < 1.0):
        raise ValueError(f"desired_retention must lie strictly in (0, 1), got {desired_retention!r}")
    if decay >= 0.0:
        raise ValueError(f"decay must be < 0.0, got {decay!r}")
    if factor <= 0.0:
        raise ValueError(f"factor must be > 0.0, got {factor!r}")
    return float((stability / factor) * ((desired_retention ** (1.0 / decay)) - 1.0))


def fsrs_review(
    state: FSRSState | None,
    rating: int,
    elapsed_days: float = 0.0,
    desired_retention: float = 0.90,
    weights: Sequence[float] = FSRS_V5_DEFAULT_WEIGHTS,
) -> dict[str, Any]:
    """Execute one FSRS v5 DSR state transition for rating in {1:Again, 2:Hard, 3:Good, 4:Easy}."""
    if rating not in (1, 2, 3, 4):
        raise ValueError(f"FSRS rating must be 1 (Again), 2 (Hard), 3 (Good), or 4 (Easy); got {rating!r}")
    if elapsed_days < 0.0:
        raise ValueError(f"elapsed_days must be >= 0.0, got {elapsed_days!r}")
    if len(weights) < 19:
        raise ValueError(f"FSRS v5 requires 19 weights (w0..w18), got {len(weights)}")

    w = tuple(float(x) for x in weights[:19])
    if state is None or state.reps == 0 or state.stability <= 0.0:
        init_s = max(0.01, w[rating - 1])
        init_d = _clamp_difficulty(w[4] - math.exp(w[5] * float(rating - 1)) + 1.0)
        prev_reps = state.reps if state is not None else 0
        prev_lapses = state.lapses if state is not None else 0
        new_state = FSRSState(
            difficulty=round(init_d, 6),
            stability=round(init_s, 6),
            reps=prev_reps + 1,
            lapses=prev_lapses + (1 if rating == 1 else 0),
        )
        r_before = 1.0
    else:
        r_before = fsrs_retrievability(elapsed_days, state.stability)
        d0_easy = _clamp_difficulty(w[4] - math.exp(w[5] * 3.0) + 1.0)
        delta_d = -w[6] * float(rating - 3)
        d_linear = state.difficulty + delta_d * ((10.0 - state.difficulty) / 9.0)
        new_d = _clamp_difficulty(w[7] * d0_easy + (1.0 - w[7]) * d_linear)

        if elapsed_days < 1.0:
            # FSRS-5 same-day / short-term stability transition.
            s_short = state.stability * math.exp(w[17] * (float(rating - 3) + w[18]))
            new_s = max(0.01, min(state.stability, s_short)) if rating == 1 else max(0.01, s_short)
            new_lapses = state.lapses + (1 if rating == 1 else 0)
        elif rating == 1:
            # Post-lapse stability retains partial savings instead of SM-2 Ease Hell reset.
            s_fail = (
                w[11]
                * (new_d ** (-w[12]))
                * (((state.stability + 1.0) ** w[13]) - 1.0)
                * math.exp(w[14] * (1.0 - r_before))
            )
            new_s = max(0.01, min(state.stability, s_fail))
            new_lapses = state.lapses + 1
        else:
            hard_penalty = w[15] if rating == 2 else 1.0
            easy_bonus = w[16] if rating == 4 else 1.0
            growth = 1.0 + (
                math.exp(w[8])
                * (11.0 - new_d)
                * (state.stability ** (-w[9]))
                * (math.exp(w[10] * (1.0 - r_before)) - 1.0)
                * hard_penalty
                * easy_bonus
            )
            new_s = max(state.stability, state.stability * growth)
            new_lapses = state.lapses

        new_state = FSRSState(
            difficulty=round(new_d, 6),
            stability=round(new_s, 6),
            reps=state.reps + 1,
            lapses=new_lapses,
        )

    next_interval = fsrs_next_interval(new_state.stability, desired_retention)
    payload = json.dumps(
        {
            "difficulty": new_state.difficulty,
            "stability": new_state.stability,
            "reps": new_state.reps,
            "lapses": new_state.lapses,
            "rating": rating,
            "elapsed_days": elapsed_days,
            "next_interval_days": round(next_interval, 4),
        },
        sort_keys=True,
    )
    return {
        "state": new_state,
        "difficulty": new_state.difficulty,
        "stability": new_state.stability,
        "reps": new_state.reps,
        "lapses": new_state.lapses,
        "rating": rating,
        "elapsed_days": elapsed_days,
        "retrievability_before": round(r_before, 6),
        "desired_retention": desired_retention,
        "next_interval_days": round(next_interval, 4),
        "attestation": create_quipu_attestation(payload, signer="eloquence.memory.fsrs_v5"),
    }


def build_aivazovsky_drill(
    scene_label: str,
    observation_seconds: int = 30,
    recall_layers: int = 3,
) -> dict[str, Any]:
    """Build a structured Aivazovsky Visual Snapshot Drill (observe -> eyes-closed layered recall -> reality diff)."""
    clean_scene = (scene_label or "").strip()
    if not clean_scene:
        raise ValueError("scene_label must be a non-empty string.")
    if observation_seconds < 1 or observation_seconds > 600:
        raise ValueError(f"observation_seconds must be in [1, 600], got {observation_seconds!r}")
    if recall_layers < 1 or recall_layers > len(_AIVAZOVSKY_LAYER_SPECS):
        raise ValueError(
            f"recall_layers must be in [1, {len(_AIVAZOVSKY_LAYER_SPECS)}], got {recall_layers!r}"
        )

    layers = [
        {
            "layer": idx,
            "focus": focus,
            "eyes_closed_prompt": f"[{clean_scene}] {prompt}",
        }
        for idx, (focus, prompt) in enumerate(_AIVAZOVSKY_LAYER_SPECS[:recall_layers], start=1)
    ]
    phases = [
        {
            "phase": 1,
            "name": "Snapshot Observation",
            "duration_seconds": observation_seconds,
            "instruction": (
                f"Fix steady gaze on '{clean_scene}' for {observation_seconds}s without writing; "
                "scan clockwise from central anchor to perimeter."
            ),
        },
        {
            "phase": 2,
            "name": "Eyes-Closed Layered Interrogation",
            "duration_seconds": max(15, observation_seconds * recall_layers),
            "instruction": "Close eyes and reconstruct the visual plate layer by layer, interrogating missing spots.",
            "layers": layers,
        },
        {
            "phase": 3,
            "name": "Corrective Re-Inspection & Blind-Spot Lock",
            "duration_seconds": max(5, observation_seconds // 3),
            "instruction": (
                "Reopen eyes, diff recalled plate against physical reality, isolate omitted micro-details, "
                "and re-close eyes for a 5-second corrective imprint."
            ),
        },
    ]
    seed_review = fsrs_review(None, rating=3, elapsed_days=0.0)
    payload = json.dumps(
        {
            "scene_label": clean_scene,
            "observation_seconds": observation_seconds,
            "recall_layers": recall_layers,
            "phases": phases,
        },
        sort_keys=True,
        ensure_ascii=False,
    )
    return {
        "drill": "aivazovsky_visual_snapshot",
        "scene_label": clean_scene,
        "observation_seconds": observation_seconds,
        "recall_layers": recall_layers,
        "phases": phases,
        "layers": layers,
        "recommended_first_fsrs_recheck_days": seed_review["next_interval_days"],
        "attestation": create_quipu_attestation(payload, signer="eloquence.memory.aivazovsky"),
    }


def _normalize_mindmap_branches(
    branches: Mapping[str, Sequence[str]] | Sequence[tuple[str, Sequence[str]]] | Sequence[Mapping[str, Any]],
) -> list[tuple[str, list[str]]]:
    normalized: list[tuple[str, list[str]]] = []
    if isinstance(branches, Mapping):
        for branch_name, nodes in branches.items():
            b_clean = str(branch_name).strip()
            n_list = [str(n).strip() for n in nodes if str(n).strip()]
            if b_clean:
                normalized.append((b_clean, n_list or [b_clean]))
    else:
        for entry in branches:
            if isinstance(entry, Mapping):
                b_clean = str(entry.get("branch") or entry.get("name") or "").strip()
                raw_nodes = entry.get("nodes") or entry.get("children") or entry.get("items") or []
                n_list = [str(n).strip() for n in raw_nodes if str(n).strip()]
                if b_clean:
                    normalized.append((b_clean, n_list or [b_clean]))
            else:
                b_name, raw_nodes = entry
                b_clean = str(b_name).strip()
                n_list = [str(n).strip() for n in raw_nodes if str(n).strip()]
                if b_clean:
                    normalized.append((b_clean, n_list or [b_clean]))
    return normalized


def compile_mindmap_to_palace(
    root_topic: str,
    branches: Mapping[str, Sequence[str]] | Sequence[tuple[str, Sequence[str]]] | Sequence[Mapping[str, Any]],
    clockwise: bool = True,
) -> dict[str, Any]:
    """Compile a Buzan radiant mind-map into ordered non-crossing clockwise Room/Locus sequences with eidetic cues."""
    clean_root = (root_topic or "").strip()
    if not clean_root:
        raise ValueError("root_topic must be a non-empty string.")
    norm_branches = _normalize_mindmap_branches(branches)
    if not norm_branches:
        raise ValueError("branches must contain at least one non-empty branch.")

    direction = "clockwise" if clockwise else "counterclockwise"
    step_deg = 360.0 / float(len(norm_branches))
    rooms: list[dict[str, Any]] = []
    compiled_stations: list[dict[str, Any]] = []
    outline_lines: list[str] = []
    loci_labels: list[str] = []
    angles_seen: list[float] = []
    global_idx = 0

    for b_idx, (branch_name, sub_nodes) in enumerate(norm_branches, start=1):
        raw_angle = (b_idx - 1) * step_deg if clockwise else (360.0 - ((b_idx - 1) * step_deg)) % 360.0
        sector_angle = round(raw_angle, 2)
        angles_seen.append(sector_angle)
        room_slug = _SLUG_DASH_RE.sub("-", branch_name.casefold()).strip("-") or f"room-{b_idx:02d}"
        room_name = f"Room-{b_idx:02d}:{branch_name}"
        room_loci: list[dict[str, Any]] = []

        for n_idx, node_text in enumerate(sub_nodes, start=1):
            global_idx += 1
            tokens = [t for t in _WORD_RE.findall(node_text) if len(t) >= 3][:3]
            pictogram_symbol = " + ".join(t.upper() for t in tokens) if tokens else node_text[:18].upper()
            action = _KINETIC_ACTIONS[(global_idx - 1) % len(_KINETIC_ACTIONS)]
            locus_name = f"{room_name} / Corner-{n_idx:02d}"
            bizarre_cue = (
                f"Eidetic pictogram [{pictogram_symbol}] {action} {locus_name} "
                f"(anchored to central hub '{clean_root}')."
            )
            station_entry = {
                "global_index": global_idx,
                "room_index": b_idx,
                "room_slug": room_slug,
                "room_name": room_name,
                "branch": branch_name,
                "node_index": n_idx,
                "sub_node": node_text,
                "locus": locus_name,
                "sector_angle_deg": sector_angle,
                "traversal_direction": direction,
                "quintus_locus": global_idx % 5 == 0,
                "eidetic_pictogram": pictogram_symbol,
                "bizarre_interaction_cue": bizarre_cue,
            }
            room_loci.append(station_entry)
            compiled_stations.append(station_entry)
            outline_lines.append(f"{global_idx}. [{branch_name}] {node_text}")
            loci_labels.append(locus_name)

        rooms.append(
            {
                "room_index": b_idx,
                "room_slug": room_slug,
                "room_name": room_name,
                "branch": branch_name,
                "sector_angle_deg": sector_angle,
                "loci_count": len(room_loci),
                "loci": room_loci,
            }
        )

    # Verify strict non-crossing invariant: unique angles in strict monotonic progression & unique locus names.
    if clockwise:
        monotonic_angles = all(angles_seen[i] < angles_seen[i + 1] for i in range(len(angles_seen) - 1))
    else:
        tail = angles_seen[1:]
        monotonic_angles = all(tail[i] > tail[i + 1] for i in range(len(tail) - 1)) if len(tail) > 1 else True
    unique_loci = len(set(loci_labels)) == len(loci_labels)
    non_crossing_ok = monotonic_angles and unique_loci

    palace_plan = build_memory_palace("\n".join(outline_lines), loci=loci_labels)
    payload = json.dumps(
        {
            "root_topic": clean_root,
            "clockwise": clockwise,
            "rooms_count": len(rooms),
            "loci_count": len(compiled_stations),
            "non_crossing_verified": non_crossing_ok,
            "loci_labels": loci_labels,
        },
        sort_keys=True,
        ensure_ascii=False,
    )
    return {
        "root_topic": clean_root,
        "clockwise": clockwise,
        "traversal_direction": direction,
        "non_crossing_verified": non_crossing_ok,
        "total_rooms": len(rooms),
        "total_loci": len(compiled_stations),
        "rooms": rooms,
        "stations": compiled_stations,
        "palace_plan": palace_plan,
        "attestation": create_quipu_attestation(payload, signer="eloquence.memory.mindmap_compiler"),
    }


def detect_palace_ghosting(
    palace_assignments: Sequence[Mapping[str, Any]],
    decay_window_days: float = 7.0,
    overlap_threshold: float = 0.35,
) -> dict[str, Any]:
    """Detect Palace Ghosting (locus reuse collisions) and Ugly Sister lexical interference within decay windows."""
    if decay_window_days < 0.0:
        raise ValueError(f"decay_window_days must be >= 0.0, got {decay_window_days!r}")
    if not (0.0 < overlap_threshold <= 1.0):
        raise ValueError(f"overlap_threshold must lie in (0, 1], got {overlap_threshold!r}")

    normalized: list[dict[str, Any]] = []
    for idx, item in enumerate(palace_assignments):
        palace_name = str(item.get("palace") or "default").strip() or "default"
        locus_raw = str(item.get("locus") or item.get("locus_id") or item.get("room") or "").strip()
        if not locus_raw:
            raise ValueError(f"Assignment at index {idx} is missing a non-empty 'locus' identifier.")
        content_raw = str(
            item.get("content") or item.get("beat") or item.get("image") or item.get("payload") or ""
        ).strip()
        day_val = item.get("day", item.get("timestamp_days", item.get("assigned_day", 0.0)))
        day_float = float(day_val)
        normalized.append(
            {
                "idx": idx,
                "palace": palace_name,
                "palace_key": palace_name.casefold(),
                "locus": locus_raw,
                "locus_key": locus_raw.casefold(),
                "content": content_raw,
                "tokens": _content_tokens(content_raw),
                "day": day_float,
            }
        )

    locus_collisions: list[dict[str, Any]] = []
    lexical_interferences: list[dict[str, Any]] = []

    for i in range(len(normalized)):
        a = normalized[i]
        for j in range(i + 1, len(normalized)):
            b = normalized[j]
            if a["palace_key"] != b["palace_key"]:
                continue
            delta_days = abs(b["day"] - a["day"])
            if delta_days > decay_window_days:
                continue

            if a["locus_key"] == b["locus_key"]:
                severity = "critical" if delta_days < 1.0 else "high"
                locus_collisions.append(
                    {
                        "palace": a["palace"],
                        "locus": a["locus"],
                        "indices": [a["idx"], b["idx"]],
                        "previous_content": a["content"],
                        "new_content": b["content"],
                        "delta_days": round(delta_days, 3),
                        "severity": severity,
                        "mechanism": "proactive_interference_palace_ghosting",
                    }
                )

            union = a["tokens"] | b["tokens"]
            if union:
                shared = sorted(a["tokens"] & b["tokens"])
                jaccard = len(shared) / float(len(union))
                if jaccard >= overlap_threshold and shared:
                    lexical_interferences.append(
                        {
                            "palace": a["palace"],
                            "locus_a": a["locus"],
                            "locus_b": b["locus"],
                            "indices": [a["idx"], b["idx"]],
                            "jaccard_overlap": round(jaccard, 4),
                            "shared_tokens": shared,
                            "delta_days": round(delta_days, 3),
                            "mechanism": "ugly_sister_lexical_blocking",
                        }
                    )

    mitigations: list[str] = []
    if locus_collisions:
        mitigations.append(
            f"Rotate overlapping items to a disjoint palace or enforce >= {decay_window_days:g}-day cooldown + empty-room reset walk."
        )
    if lexical_interferences:
        mitigations.append(
            "Replace colliding lexical cues with distinct multisensory Imagines Agentes to prevent Ugly Sister blocking."
        )

    risk_score = min(100, (len(locus_collisions) * 35) + (len(lexical_interferences) * 20))
    passed = len(locus_collisions) == 0 and len(lexical_interferences) == 0
    payload = json.dumps(
        {
            "checked_assignments": len(normalized),
            "decay_window_days": decay_window_days,
            "passed": passed,
            "risk_score": risk_score,
            "locus_collisions": len(locus_collisions),
            "lexical_interferences": len(lexical_interferences),
        },
        sort_keys=True,
    )
    return {
        "passed": passed,
        "checked_assignments": len(normalized),
        "decay_window_days": decay_window_days,
        "overlap_threshold": overlap_threshold,
        "ghosting_risk_score": risk_score,
        "locus_collisions": locus_collisions,
        "lexical_interferences": lexical_interferences,
        "recommended_mitigations": mitigations,
        "attestation": create_quipu_attestation(payload, signer="eloquence.memory.ghosting_guard"),
    }


def validate_conceptual_transfer(locus_entries: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Validate that rote mnemonic pegs are paired with causal why_link and applied transfer_question hooks."""
    if not locus_entries:
        raise ValueError("locus_entries must contain at least one entry.")

    violations: list[dict[str, Any]] = []
    valid_count = 0

    for idx, entry in enumerate(locus_entries):
        locus_id = str(entry.get("locus") or entry.get("locus_id") or f"Locus-{idx + 1}").strip()
        why_link = str(entry.get("why_link") or "").strip()
        transfer_q = str(entry.get("transfer_question") or "").strip()
        entry_issues: list[str] = []

        if len(why_link) < 12:
            entry_issues.append("missing_or_trivial_why_link")
        elif not _CAUSAL_HINT_RE.search(why_link) and len(_WORD_RE.findall(why_link)) < 5:
            entry_issues.append("weak_non_causal_why_link")

        if len(transfer_q) < 12:
            entry_issues.append("missing_or_trivial_transfer_question")
        elif "?" not in transfer_q and not _TRANSFER_Q_LEAD_RE.match(transfer_q):
            entry_issues.append("transfer_question_not_interrogative_or_applied")

        if entry_issues:
            violations.append(
                {
                    "index": idx,
                    "locus": locus_id,
                    "defect_class": "isolated_rote_node",
                    "issues": entry_issues,
                }
            )
        else:
            valid_count += 1

    total = len(locus_entries)
    coverage_ratio = round(valid_count / float(total), 4)
    passed = len(violations) == 0
    payload = json.dumps(
        {
            "checked_count": total,
            "valid_count": valid_count,
            "coverage_ratio": coverage_ratio,
            "passed": passed,
        },
        sort_keys=True,
    )
    return {
        "passed": passed,
        "checked_count": total,
        "valid_count": valid_count,
        "coverage_ratio": coverage_ratio,
        "violations": violations,
        "attestation": create_quipu_attestation(payload, signer="eloquence.memory.transfer_guard"),
    }


def encode_major_number(number_str: str, *, lang: str = "uk") -> dict[str, Any]:
    """Encode a digit string into Major System consonant classes (Ukrainian or English)."""
    digits = re.sub(r"\D", "", number_str or "")
    if not digits:
        raise ValueError("Provide at least one digit for Major System encoding.")
    mapping = MAJOR_MAP_UK if lang == "uk" else MAJOR_MAP_EN
    classes = [mapping[d] for d in digits]
    pao_chunks = [digits[i : i + 2] for i in range(0, len(digits), 2)]
    return {
        "digits": digits,
        "lang": lang,
        "consonant_classes": classes,
        "pao_pairs": pao_chunks,
        "mnemonic_skeleton": " - ".join(classes),
    }


def verify_piphilology(phrase: str, target_digits: str) -> dict[str, Any]:
    """Verify a Piphilology phrase where each word's letter count encodes a digit (10 -> 0)."""
    words = _WORD_RE.findall(phrase or "")
    observed = "".join(str(len(w) % 10) for w in words)
    expected = re.sub(r"\D", "", target_digits or "")
    return {
        "passed": observed == expected and len(expected) > 0,
        "expected_digits": expected,
        "observed_digits": observed,
        "word_lengths": [len(w) for w in words],
    }


def build_memory_palace(outline_text: str, *, loci: Sequence[str] | None = None) -> MemoryPalacePlan:
    """Map an outline or speech beats onto an ordered Memory Palace with Quintus Locus milestones."""
    raw_beats = [_OUTLINE_BULLET_RE.sub("", ln).strip() for ln in outline_text.splitlines() if ln.strip()]
    if not raw_beats:
        raise ValueError("Outline text must contain at least one beat.")

    default_loci = [
        "1. Front door",
        "2. Hallway mirror",
        "3. Kitchen fridge",
        "4. Living room sofa",
        "5. Balcony window",
        "6. Building elevator",
        "7. Courtyard bench",
        "8. Corner bakery",
        "9. Park fountain",
        "10. Metro escalator",
    ]
    chosen_loci = list(loci) if loci else default_loci

    recall = BasedAssociativeRecall(dim=8, window_size=16)
    stations: list[dict[str, Any]] = []
    for idx, beat in enumerate(raw_beats, start=1):
        locus_name = chosen_loci[idx - 1] if idx - 1 < len(chosen_loci) else f"Locus-{idx}"
        is_quintus = idx % 5 == 0
        recall.ingest(f"locus_{idx}", beat)
        stations.append(
            {
                "index": idx,
                "locus": locus_name,
                "quintus_locus": is_quintus,
                "beat": beat,
                "encoding_rule": "Hyperbolized kinetic collision + sound/smell + interaction with locus",
            }
        )

    payload = json.dumps(stations, sort_keys=True, ensure_ascii=False)
    return MemoryPalacePlan(
        stations=tuple(stations),
        ebbinghaus_schedule=EBBINGHAUS_SCHEDULE,
        attestation=create_quipu_attestation(payload, signer="eloquence.memory.palace"),
    )


def audit_imagery(text: str) -> ImageryAuditReport:
    """Audit prose for concrete *Imagines Agentes* vs abstract nominalization deserts and >7-item lists."""
    clean = (text or "").strip()
    issues: list[str] = []

    is_violation, fail_desc = check_gate_0_invariants(clean)
    if is_violation:
        issues.append(f"gate0_violation:{fail_desc}")

    abstract_hits = _ABSTRACT_SUFFIX_RE.findall(clean)
    concrete_hits = _CONCRETE_SENSORY_RE.findall(clean)
    digit_hits = re.findall(r"\b\d+\b", clean)

    abstract_count = len(abstract_hits)
    concrete_count = len(concrete_hits) + min(3, len(digit_hits))

    list_items = _LIST_ITEM_RE.findall(clean)
    max_list_items = len(list_items)
    if max_list_items > 7:
        issues.append(f"miller_chunk_overflow:{max_list_items}_items_exceeds_7_chunk_limit")

    if abstract_count >= 4 and concrete_count < abstract_count:
        issues.append(f"abstract_nominalization_desert:abstract={abstract_count}_vs_concrete={concrete_count}")

    score = max(0, min(100, 60 + (concrete_count * 8) - (abstract_count * 7) - (15 if max_list_items > 7 else 0)))
    if score < 60 and not issues:
        issues.append(f"low_vividness_score:{score}_below_60")

    return ImageryAuditReport(
        passed=len(issues) == 0,
        vividness_score=score,
        abstract_count=abstract_count,
        concrete_count=concrete_count,
        max_list_items=max_list_items,
        issues=tuple(issues),
        attestation=create_quipu_attestation(clean, signer="eloquence.memory.imagery"),
    )


def ingest_memory_pdf(
    *,
    url: str,
    filename: str,
    title: str,
    author: str = "",
    year: int = 2022,
    notes: str = "",
    root: Path | None = None,
) -> dict[str, Any]:
    """Download and verify an open-access PDF into domains/eloquence/memory/resources/."""
    if not filename.endswith(".pdf") or "/" in filename or "\\" in filename or " " in filename:
        raise ValueError(f"Filename must be snake_case .pdf without spaces: {filename!r}")

    res_dir = _memory_dir(root) / "resources"
    res_dir.mkdir(parents=True, exist_ok=True)
    dest_path = res_dir / filename

    resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT_S, allow_redirects=True)
    resp.raise_for_status()
    raw = resp.content
    pages = validate_pdf_bytes(raw)
    sha256 = hashlib.sha256(raw).hexdigest()

    part = dest_path.with_suffix(".pdf.part")
    part.write_bytes(raw)
    os.replace(part, dest_path)

    manifest_path = res_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.is_file() else {"resources": []}
    resources = [r for r in manifest.get("resources", []) if r.get("filename") != filename]
    entry = {
        "filename": filename,
        "title": title,
        "author": author,
        "year": year,
        "source_url": url,
        "pages": pages,
        "bytes": len(raw),
        "sha256": sha256,
        "notes": notes,
    }
    resources.append(entry)
    resources.sort(key=lambda item: item["filename"])
    manifest["updated_at"] = datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    manifest["resources"] = resources
    manifest["attestation"] = create_quipu_attestation(
        json.dumps(resources, sort_keys=True, ensure_ascii=False),
        signer="eloquence.memory.resources",
    )
    tmp_m = manifest_path.with_suffix(".json.part")
    tmp_m.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp_m, manifest_path)
    return entry


def verify_memory_resources(root: Path | None = None) -> dict[str, Any]:
    """Verify all PDFs in domains/eloquence/memory/resources/manifest.json."""
    res_dir = _memory_dir(root) / "resources"
    manifest_path = res_dir / "manifest.json"
    if not manifest_path.is_file():
        return {"passed": False, "count": 0, "issues": ["manifest_missing"]}

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    entries = manifest.get("resources", [])
    issues: list[str] = []
    for entry in entries:
        pdf_path = res_dir / entry["filename"]
        if not pdf_path.is_file():
            issues.append(f"missing:{entry['filename']}")
            continue
        raw = pdf_path.read_bytes()
        try:
            pages = validate_pdf_bytes(raw)
        except Exception as exc:
            issues.append(f"invalid:{entry['filename']}:{exc}")
            continue
        if hashlib.sha256(raw).hexdigest() != entry.get("sha256"):
            issues.append(f"sha_mismatch:{entry['filename']}")
        if pages != entry.get("pages"):
            issues.append(f"page_mismatch:{entry['filename']}")

    return {"passed": len(issues) == 0 and len(entries) >= 2, "count": len(entries), "issues": issues}


def compile_palace_to_aaak(
    plan: MemoryPalacePlan,
    *,
    wing: str = "eloquence",
    emotion: str = "fierce",
) -> str:
    """Compile a MemoryPalacePlan into MemPalace AAAK compressed wake-up format."""
    lines = [f"WING:{wing} | HALL:hall_discoveries | *{emotion}*"]
    for st in plan.stations:
        stars = "*****" if st.get("quintus_locus") else "*"
        locus_slug = _SLUG_DASH_RE.sub("-", str(st["locus"]).lower()).strip("-") or f"locus-{st['index']}"
        code = f"L{st['index']:02d}"
        lines.append(f"{code}({locus_slug}) | *{emotion}* {st['beat']} | {stars}")
    lines.append(f"SCHED: {'->'.join(plan.ebbinghaus_schedule)} | KNOT:{plan.attestation.get('knot_id', '')}")
    return "\n".join(lines)


def export_palace_to_mempalace_spec(
    plan: MemoryPalacePlan,
    *,
    wing: str = "eloquence",
    room_prefix: str = "speech",
) -> dict[str, Any]:
    """Export a MemoryPalacePlan into MemPalace drawers + cross-wing tunnels specification."""
    drawers: list[dict[str, Any]] = []
    for st in plan.stations:
        room = f"{room_prefix}-locus-{st['index']:02d}"
        drawers.append(
            {
                "wing": wing,
                "room": room,
                "quintus_locus": bool(st.get("quintus_locus")),
                "content": f"[{st['locus']}] {st['beat']} -- {st['encoding_rule']}",
            }
        )
    tunnels = [
        {
            "source_wing": "editorial_corpus",
            "source_room": "editorial_corpus",
            "target_wing": wing,
            "target_room": f"{room_prefix}-locus-01",
            "label": "Worldview fact grounding linked to Memory Palace opening locus",
        },
        {
            "source_wing": wing,
            "source_room": f"{room_prefix}-locus-01",
            "target_wing": wing,
            "target_room": f"{room_prefix}-locus-{len(plan.stations):02d}",
            "label": "Throughline loop connecting Exordium to Peroratio",
        },
    ]
    payload = json.dumps({"wing": wing, "drawers": drawers, "tunnels": tunnels}, sort_keys=True, ensure_ascii=False)
    return {
        "wing": wing,
        "room_prefix": room_prefix,
        "drawers": drawers,
        "tunnels": tunnels,
        "aaak": compile_palace_to_aaak(plan, wing=wing),
        "attestation": create_quipu_attestation(payload, signer="eloquence.mempalace.bridge"),
    }


def query_locus_by_cue(
    plan_or_outline: MemoryPalacePlan | str,
    cue: str,
    *,
    top_k: int = 3,
) -> dict[str, Any]:
    """Query a Memory Palace by cue using BasedAssociativeRecall (O(W*d + d^2) Taylor-2 + SWA)."""
    clean_cue = (cue or "").strip()
    if not clean_cue:
        raise ValueError("Cue must be a non-empty string.")

    plan = build_memory_palace(plan_or_outline) if isinstance(plan_or_outline, str) else plan_or_outline
    if not plan.stations:
        raise ValueError("MemoryPalacePlan must contain at least one station.")

    recall = BasedAssociativeRecall(dim=8, window_size=16)
    for st in plan.stations:
        key = f"locus_{st['index']}:{st['locus']}"
        value = str(st["beat"])
        recall.ingest(key, value)

    result = recall.query(clean_cue, top_k=max(1, top_k))
    payload = json.dumps(
        {
            "cue": clean_cue,
            "steps_ingested": result["steps_ingested"],
            "linear_readout_top_key": result["linear_readout_top_key"],
            "window_matches": result["window_matches"],
        },
        sort_keys=True,
        ensure_ascii=False,
    )
    result["plan_knot_id"] = plan.attestation.get("knot_id", "")
    result["attestation"] = create_quipu_attestation(payload, signer="eloquence.memory.cue_recall")
    return result


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ars Memoriae, Mnemonics, FSRS v5 & Vivid Imagery Engine (v2.0).")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_maj = sub.add_parser("encode-major", help="Encode digits with UK/EN Major System.")
    p_maj.add_argument("digits")
    p_maj.add_argument("--lang", default="uk", choices=["uk", "en"])

    p_pi = sub.add_parser("check-piphilology", help="Verify a Piphilology phrase against target digits.")
    p_pi.add_argument("phrase")
    p_pi.add_argument("digits")

    p_pal = sub.add_parser("build-palace", help="Map an outline file onto a Memory Palace.")
    p_pal.add_argument("--file", type=Path, required=True)

    p_img = sub.add_parser("audit-imagery", help="Audit draft prose for vividness vs abstract deserts.")
    p_img.add_argument("--file", type=Path, required=True)

    p_ing = sub.add_parser("ingest-pdf", help="Download and verify a PDF into memory/resources/.")
    p_ing.add_argument("--url", required=True)
    p_ing.add_argument("--filename", required=True)
    p_ing.add_argument("--title", required=True)
    p_ing.add_argument("--author", default="")
    p_ing.add_argument("--year", type=int, default=2022)
    p_ing.add_argument("--notes", default="")

    sub.add_parser("verify-resources", help="Verify memory/resources/manifest.json and PDFs.")

    p_aaak = sub.add_parser("export-aaak", help="Compile an outline file into MemPalace AAAK format.")
    p_aaak.add_argument("--file", type=Path, required=True)
    p_aaak.add_argument("--wing", default="eloquence")
    p_aaak.add_argument("--emotion", default="fierce")

    p_mp = sub.add_parser("export-mempalace", help="Export an outline file into MemPalace drawers + tunnels JSON.")
    p_mp.add_argument("--file", type=Path, required=True)
    p_mp.add_argument("--wing", default="eloquence")
    p_mp.add_argument("--room-prefix", default="speech")

    p_qc = sub.add_parser("query-cue", help="Query a Memory Palace outline by cue via BasedAssociativeRecall.")
    p_qc.add_argument("--file", type=Path, required=True)
    p_qc.add_argument("--cue", required=True)
    p_qc.add_argument("--top-k", type=int, default=3)

    p_fsrs = sub.add_parser("fsrs-review", help="Compute FSRS v5 DSR state transition and next review interval.")
    p_fsrs.add_argument("--rating", type=int, required=True, choices=[1, 2, 3, 4])
    p_fsrs.add_argument("--elapsed-days", type=float, default=0.0)
    p_fsrs.add_argument("--difficulty", type=float, default=5.0)
    p_fsrs.add_argument("--stability", type=float, default=0.0)
    p_fsrs.add_argument("--reps", type=int, default=0)
    p_fsrs.add_argument("--lapses", type=int, default=0)
    p_fsrs.add_argument("--retention", type=float, default=0.90)

    p_aiv = sub.add_parser("aivazovsky-drill", help="Generate an Aivazovsky Visual Snapshot Drill protocol.")
    p_aiv.add_argument("--scene", required=True)
    p_aiv.add_argument("--seconds", type=int, default=30)
    p_aiv.add_argument("--layers", type=int, default=3)

    p_mm = sub.add_parser("compile-mindmap", help="Compile a JSON Buzan mind-map into a clockwise Memory Palace.")
    p_mm.add_argument("--root", required=True)
    p_mm.add_argument("--file", type=Path, required=True)
    p_mm.add_argument("--counterclockwise", action="store_true")

    p_gh = sub.add_parser("detect-ghosting", help="Detect Palace Ghosting collisions and Ugly Sister interference.")
    p_gh.add_argument("--file", type=Path, required=True)
    p_gh.add_argument("--window-days", type=float, default=7.0)
    p_gh.add_argument("--overlap", type=float, default=0.35)

    p_tr = sub.add_parser("validate-transfer", help="Validate causal why_link and transfer_question hooks.")
    p_tr.add_argument("--file", type=Path, required=True)

    args = parser.parse_args(list(argv) if argv is not None else None)
    if args.cmd == "encode-major":
        print(json.dumps(encode_major_number(args.digits, lang=args.lang), indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "check-piphilology":
        res = verify_piphilology(args.phrase, args.digits)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["passed"] else 1
    if args.cmd == "build-palace":
        plan = build_memory_palace(args.file.read_text(encoding="utf-8"))
        print(json.dumps({"stations": plan.stations, "ebbinghaus": plan.ebbinghaus_schedule}, indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "audit-imagery":
        rep = audit_imagery(args.file.read_text(encoding="utf-8"))
        print(json.dumps({"passed": rep.passed, "vividness_score": rep.vividness_score, "issues": rep.issues}, indent=2))
        return 0 if rep.passed else 1
    if args.cmd == "ingest-pdf":
        entry = ingest_memory_pdf(
            url=args.url,
            filename=args.filename,
            title=args.title,
            author=args.author,
            year=args.year,
            notes=args.notes,
        )
        print(json.dumps(entry, indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "verify-resources":
        res_rep = verify_memory_resources()
        print(json.dumps(res_rep, indent=2, ensure_ascii=False))
        return 0 if res_rep["passed"] else 1
    if args.cmd == "export-aaak":
        plan = build_memory_palace(args.file.read_text(encoding="utf-8"))
        print(compile_palace_to_aaak(plan, wing=args.wing, emotion=args.emotion))
        return 0
    if args.cmd == "export-mempalace":
        plan = build_memory_palace(args.file.read_text(encoding="utf-8"))
        print(json.dumps(export_palace_to_mempalace_spec(plan, wing=args.wing, room_prefix=args.room_prefix), indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "query-cue":
        res = query_locus_by_cue(args.file.read_text(encoding="utf-8"), args.cue, top_k=args.top_k)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "fsrs-review":
        prev = (
            FSRSState(
                difficulty=args.difficulty,
                stability=args.stability,
                reps=args.reps,
                lapses=args.lapses,
            )
            if args.reps > 0 or args.stability > 0.0
            else None
        )
        fsrs_out = fsrs_review(prev, args.rating, args.elapsed_days, desired_retention=args.retention)
        serializable = {k: v for k, v in fsrs_out.items() if k != "state"}
        print(json.dumps(serializable, indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "aivazovsky-drill":
        drill_out = build_aivazovsky_drill(args.scene, args.seconds, args.layers)
        print(json.dumps(drill_out, indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "compile-mindmap":
        branches_data = json.loads(args.file.read_text(encoding="utf-8"))
        mm_out = compile_mindmap_to_palace(args.root, branches_data, clockwise=not args.counterclockwise)
        serializable = {k: v for k, v in mm_out.items() if k != "palace_plan"}
        print(json.dumps(serializable, indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "detect-ghosting":
        assignments = json.loads(args.file.read_text(encoding="utf-8"))
        gh_out = detect_palace_ghosting(assignments, decay_window_days=args.window_days, overlap_threshold=args.overlap)
        print(json.dumps(gh_out, indent=2, ensure_ascii=False))
        return 0 if gh_out["passed"] else 1
    if args.cmd == "validate-transfer":
        entries = json.loads(args.file.read_text(encoding="utf-8"))
        tr_out = validate_conceptual_transfer(entries)
        print(json.dumps(tr_out, indent=2, ensure_ascii=False))
        return 0 if tr_out["passed"] else 1
    return 1


__all__ = [
    "EBBINGHAUS_SCHEDULE",
    "ENGINE_VERSION",
    "FSRS_V5_DECAY",
    "FSRS_V5_DEFAULT_WEIGHTS",
    "FSRS_V5_FACTOR",
    "MAJOR_MAP_EN",
    "MAJOR_MAP_UK",
    "FSRSState",
    "ImageryAuditReport",
    "MemoryPalacePlan",
    "audit_imagery",
    "build_aivazovsky_drill",
    "build_memory_palace",
    "compile_mindmap_to_palace",
    "compile_palace_to_aaak",
    "detect_palace_ghosting",
    "encode_major_number",
    "export_palace_to_mempalace_spec",
    "fsrs_next_interval",
    "fsrs_retrievability",
    "fsrs_review",
    "ingest_memory_pdf",
    "main",
    "query_locus_by_cue",
    "validate_conceptual_transfer",
    "verify_memory_resources",
    "verify_piphilology",
]


if __name__ == "__main__":
    raise SystemExit(main())
