"""Clean-room Mnemonic Palace Engine: Method of Loci, Imagines Agentes, cadence walker, 7-axis rhetoric calibrator, and EditionAndFreshnessGuard."""

from __future__ import annotations

import contextlib
import os
import re
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import quote

_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\n+")
_WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9'-]*")
_FILLER_WORD_PATTERNS: tuple[re.Pattern[str], ...] = tuple(
    re.compile(rf"\b{word}\b")
    for word in ("basically", "actually", "very", "really", "simply", "just")
)


def _quote_ident(ident: str) -> str:
    return '"' + ident.replace('"', '""') + '"'


def _ro_immutable_uri(db_path: Path) -> str:
    encoded = quote(str(db_path.resolve()), safe="/:")
    return f"file:{encoded}?mode=ro&immutable=1"

TRANSITION_MARKERS: frozenset[str] = frozenset(
    {
        "therefore",
        "however",
        "moreover",
        "consequently",
        "nevertheless",
        "furthermore",
        "meanwhile",
        "conversely",
        "specifically",
        "accordingly",
        "thus",
        "hence",
    }
)

SUPERSEDED_RHETORIC_EDITIONS: dict[str, tuple[str, str]] = {
    "ISO 24495-1:2020": ("ISO 24495-1:2023", "Use published ISO 24495-1:2023 Plain Language Principles."),
    "ASD-STE100 Issue 7": ("ASD-STE100 Issue 8/9", "Use current ASD-STE100 Issue 8 or Issue 9 controlled vocabulary."),
    "WCAG 2.0": ("WCAG 2.2", "Upgrade accessibility readability references to WCAG 2.2."),
}


def _default_xdg_data_home() -> Path:
    raw = os.environ.get("XDG_DATA_HOME", "").strip()
    if raw:
        return Path(raw)
    return Path.home() / ".local" / "share"


@dataclass(frozen=True, slots=True)
class ImagoAgens:
    """Vivid active-image mnemonic encoding (Imagines Agentes) bound to a concept."""

    concept: str
    action_image: str
    sensory_hook: str
    anchor_cue: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "concept": self.concept,
            "action_image": self.action_image,
            "sensory_hook": self.sensory_hook,
            "anchor_cue": self.anchor_cue,
        }


@dataclass(frozen=True, slots=True)
class Locus:
    """Single spatial station inside a MemoryPalace route."""

    index: int
    room: str
    landmark: str
    imago: ImagoAgens

    def to_dict(self) -> dict[str, Any]:
        return {
            "index": self.index,
            "room": self.room,
            "landmark": self.landmark,
            "imago": self.imago.to_dict(),
        }


@dataclass(slots=True)
class MemoryPalace:
    """Ordered architectural route of loci for structured speech or technical recall."""

    name: str
    loci: list[Locus] = field(default_factory=list)

    def place_locus(self, room: str, landmark: str, imago: ImagoAgens) -> Locus:
        locus = Locus(index=len(self.loci) + 1, room=room, landmark=landmark, imago=imago)
        self.loci.append(locus)
        return locus

    def walk(self) -> list[dict[str, Any]]:
        return [loc.to_dict() for loc in self.loci]

    def to_dict(self) -> dict[str, Any]:
        return {"name": self.name, "locus_count": len(self.loci), "loci": self.walk()}


def encode_imago_agens(concept: str, *, verb: str = "forges", hook: str = "bright brass bell") -> ImagoAgens:
    """Construct a vivid, concrete, action-oriented Imago Agens for a concept."""
    clean = " ".join(concept.split()).strip() or "core-claim"
    words = _WORD_RE.findall(clean)
    cue = "-".join(w.lower() for w in words[:3]) or "anchor"
    return ImagoAgens(
        concept=clean,
        action_image=f"A kinetic figure {verb} '{clean}' onto a stone pedestal.",
        sensory_hook=hook,
        anchor_cue=cue,
    )


def walk_speech_cadence(text: str) -> dict[str, Any]:
    """Analyze sentence-by-sentence speech-thread cadence, variance, and transition density."""
    sentences = [s.strip() for s in _SENTENCE_SPLIT_RE.split(text.strip()) if s.strip()]
    if not sentences:
        return {
            "sentence_count": 0,
            "word_counts": [],
            "avg_sentence_words": 0.0,
            "cadence_variety": 0.0,
            "transition_hits": 0,
            "rhythm_band": "EMPTY",
        }

    counts: list[int] = []
    transition_hits = 0
    for sent in sentences:
        words = _WORD_RE.findall(sent)
        counts.append(len(words))
        lower_words = {w.lower() for w in words}
        if lower_words & TRANSITION_MARKERS:
            transition_hits += 1

    avg = sum(counts) / len(counts)
    variance = sum((c - avg) ** 2 for c in counts) / len(counts)
    stdev = variance ** 0.5
    variety = round(min(1.0, stdev / max(avg, 1.0)), 4)

    if len(counts) >= 3 and variety >= 0.25 and avg <= 22.0:
        band = "DYNAMIC"
    elif avg > 28.0:
        band = "OVERLONG"
    else:
        band = "STEADY"

    return {
        "sentence_count": len(counts),
        "word_counts": counts,
        "avg_sentence_words": round(avg, 2),
        "cadence_variety": variety,
        "transition_hits": transition_hits,
        "rhythm_band": band,
    }


def calibrate_rhetoric_7axis(text: str) -> dict[str, Any]:
    """Score prose along 7 rhetorical axes: clarity, cohesion, cadence, ethos, logos, pathos, conciseness."""
    words = _WORD_RE.findall(text)
    word_count = len(words)
    cadence = walk_speech_cadence(text)
    avg_len = float(cadence["avg_sentence_words"])
    lower_text = text.lower()

    clarity = max(0.0, min(100.0, 100.0 - max(0.0, avg_len - 18.0) * 3.0))
    cohesion = min(100.0, 55.0 + cadence["transition_hits"] * 15.0)
    cadence_score = min(100.0, 60.0 + cadence["cadence_variety"] * 80.0)

    ethos_markers = sum(1 for k in ("evidence", "source", "standard", "iso", "verified", "audit") if k in lower_text)
    logos_markers = sum(1 for k in ("because", "therefore", "if", "then", "measure", "data", "ratio") if k in lower_text)
    pathos_markers = sum(1 for k in ("vital", "urgent", "clear", "trust", "protect", "reader") if k in lower_text)

    ethos = min(100.0, 50.0 + ethos_markers * 12.5)
    logos = min(100.0, 50.0 + logos_markers * 12.5)
    pathos = min(100.0, 45.0 + pathos_markers * 12.5)

    filler_hits = sum(1 for pat in _FILLER_WORD_PATTERNS if pat.search(lower_text))
    conciseness = max(0.0, min(100.0, 95.0 - filler_hits * 10.0 - max(0.0, avg_len - 22.0) * 2.0))

    axes = {
        "clarity": round(clarity, 2),
        "cohesion": round(cohesion, 2),
        "cadence": round(cadence_score, 2),
        "ethos": round(ethos, 2),
        "logos": round(logos, 2),
        "pathos": round(pathos, 2),
        "conciseness": round(conciseness, 2),
    }
    composite = round(sum(axes.values()) / 7.0, 2) if word_count > 0 else 0.0
    return {
        "word_count": word_count,
        "axes": axes,
        "composite_score": composite,
        "cadence": cadence,
    }


class EditionAndFreshnessGuard:
    """Read-only XDG FTS5 eloquence library guard and edition freshness checker."""

    def __init__(self, fts_db_path: Path | str | None = None) -> None:
        xdg_data = _default_xdg_data_home()
        self.fts_db_path = Path(fts_db_path) if fts_db_path else (xdg_data / "tqr" / "indexes" / "eloquence_library_fts.db")

    def check_editions(self, text: str) -> dict[str, Any]:
        findings: list[dict[str, str]] = []
        for old_ed, (replacement, note) in SUPERSEDED_RHETORIC_EDITIONS.items():
            if old_ed.lower() in text.lower():
                findings.append({"edition": old_ed, "replacement": replacement, "note": note})
        return {
            "passed": len(findings) == 0,
            "status": "ACTIVE" if not findings else "SUPERSEDED",
            "superseded_findings": findings,
        }

    def query_library(self, query: str, *, limit: int = 5) -> list[dict[str, str]]:
        if not self.fts_db_path.is_file():
            return []
        tokens = _WORD_RE.findall(query.lower())
        if not tokens:
            return []
        fts_query = " OR ".join('"' + t.replace('"', '""') + '"' for t in tokens[:6])
        results: list[dict[str, str]] = []
        try:
            with contextlib.closing(
                sqlite3.connect(_ro_immutable_uri(self.fts_db_path), uri=True, timeout=5.0)
            ) as conn:
                cur = conn.cursor()
                cur.execute("PRAGMA query_only=ON")
                tables = cur.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%fts%'"
                ).fetchall()
                if not tables:
                    return []
                table = str(tables[0][0])
                q_table = _quote_ident(table)
                cols = [
                    str(c[1])
                    for c in cur.execute(f"PRAGMA table_info({q_table})").fetchall()
                ]
                if not cols:
                    return []
                sel = ", ".join(_quote_ident(col) for col in cols[:3])
                rows = cur.execute(
                    f"SELECT {sel} FROM {q_table} WHERE {q_table} MATCH ? LIMIT ?",
                    (fts_query, limit),
                ).fetchall()
                for row in rows:
                    title = str(row[0] or "").strip()
                    snippet = " ".join(str(x or "") for x in row[1:]).strip()
                    if title.isascii() and snippet.isascii():
                        results.append({"title": title[:120], "snippet": snippet[:320]})
        except (sqlite3.Error, OSError):
            return []
        return results


class MnemonicPalaceEngine:
    """High-level facade combining MemoryPalace, cadence walking, 7-axis calibration, and freshness guard."""

    def __init__(self, fts_db_path: Path | str | None = None) -> None:
        self.guard = EditionAndFreshnessGuard(fts_db_path=fts_db_path)

    def build_palace(self, name: str, points: list[tuple[str, str, str]]) -> MemoryPalace:
        palace = MemoryPalace(name=name)
        for room, landmark, concept in points:
            imago = encode_imago_agens(concept)
            palace.place_locus(room=room, landmark=landmark, imago=imago)
        return palace

    def analyze_speech(self, text: str) -> dict[str, Any]:
        calibration = calibrate_rhetoric_7axis(text)
        freshness = self.guard.check_editions(text)
        return {
            "calibration": calibration,
            "freshness": freshness,
            "passed": freshness["passed"] and calibration["composite_score"] >= 50.0,
        }
