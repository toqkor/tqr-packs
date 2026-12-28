"""v2.3.0 unit tests for MnemonicPalaceEngine and 37-Article Monograph Compendium."""

from __future__ import annotations

import re
import sqlite3
import sys
import tempfile
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parents[1]
PACK_SRC = PACK_ROOT / "src"
if str(PACK_SRC) not in sys.path:
    sys.path.insert(0, str(PACK_SRC))

from tqr_domain_eloquence import (  # noqa: E402
    EditionAndFreshnessGuard,
    MnemonicPalaceEngine,
    calibrate_rhetoric_7axis,
    walk_speech_cadence,
)


def test_mnemonic_palace_and_7axis_calibrator() -> None:
    engine = MnemonicPalaceEngine()
    palace = engine.build_palace(
        "Architecture Briefing",
        [
            ("Atrium", "Bronze Gate", "Zero-Trust Boundary"),
            ("Gallery", "Marble Pillar", "Deterministic Audit"),
        ],
    )
    walked = palace.walk()
    assert len(walked) == 2
    assert walked[0]["index"] == 1
    assert walked[1]["imago"]["anchor_cue"] == "deterministic-audit"

    speech = (
        "Clear evidence anchors every technical decision. "
        "Therefore, we measure latency before and after every change. "
        "Because readers value clarity, concise prose protects trust."
    )
    cadence = walk_speech_cadence(speech)
    assert cadence["sentence_count"] == 3
    assert cadence["transition_hits"] >= 1

    cal = calibrate_rhetoric_7axis(speech)
    assert len(cal["axes"]) == 7
    assert cal["composite_score"] >= 50.0

    analysis = engine.analyze_speech(speech)
    assert analysis["passed"] is True

    with tempfile.TemporaryDirectory(prefix="tqr_elq_fts_") as tmp:
        db_path = Path(tmp) / "eloquence_library_fts.db"
        conn = sqlite3.connect(db_path)
        conn.execute("CREATE VIRTUAL TABLE docs_fts USING fts5(title, body)")
        conn.execute(
            "INSERT INTO docs_fts(title, body) VALUES (?, ?)",
            ("Quintilian Canons", "Inventio, dispositio, elocutio, memoria, actio."),
        )
        conn.commit()
        conn.close()

        guard = EditionAndFreshnessGuard(fts_db_path=db_path)
        assert guard.check_editions("ISO 24495-1:2020")["passed"] is False
        assert len(guard.query_library("Quintilian")) == 1


def test_monograph_37_articles_complete_and_ascii() -> None:
    monograph_dir = PACK_ROOT / "monograph"
    assert (monograph_dir / "INDEX.md").is_file()
    found_articles: set[str] = set()
    for md in sorted(monograph_dir.glob("*.md")):
        raw = md.read_bytes()
        assert len(raw) <= 20_000
        text = raw.decode("ascii")
        found_articles.update(re.findall(r"ART-\d{2}", text))
    expected = {f"ART-{i:02d}" for i in range(1, 38)}
    assert found_articles == expected
