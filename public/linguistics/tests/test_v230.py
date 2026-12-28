"""v2.3.0 unit tests for 3-Way Federated Technical Lexicon Engine."""

from __future__ import annotations

import json
import sqlite3
import sys
import tempfile
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parents[1]
PACK_SRC = PACK_ROOT / "src"
if str(PACK_SRC) not in sys.path:
    sys.path.insert(0, str(PACK_SRC))

from tqr_domain_linguistics import (  # noqa: E402
    AILexiconEngine,
    CSSELexiconEngine,
    FederatedLexiconEngine,
    ITSecLexiconEngine,
)


def test_3way_lexicon_lookup_and_ro_stores() -> None:
    fed = FederatedLexiconEngine()
    d_ai = fed.lookup("bm25")
    assert d_ai.resolved is True
    assert d_ai.corpus == "ai"
    assert d_ai.confidence_tier == "EXACT"

    d_sec = fed.lookup("cwe-78")
    assert d_sec.resolved is True
    assert d_sec.corpus == "it_sec"

    d_cs = fed.lookup("sans-io")
    assert d_cs.resolved is True
    assert d_cs.corpus == "cs_se"
    assert "Sans-I/O" in d_cs.render_markdown()

    hits = fed.search("retrieval", limit=5)
    assert len(hits) >= 1
    assert hits[0]["entry"]["id"] == "ai-rag"

    with tempfile.TemporaryDirectory(prefix="tqr_lex3_") as tmp:
        tmp_dir = Path(tmp)
        json_p = tmp_dir / "ai.json"
        json_p.write_text(
            json.dumps(
                {
                    "entries": [
                        {
                            "id": "ai-custom",
                            "headword": "Speculative Decoding",
                            "domain": "llm_genai",
                            "definition": "Draft-model verification acceleration for autoregressive decoding.",
                        }
                    ]
                }
            ),
            encoding="utf-8",
        )
        fts_p = tmp_dir / "it_sec_fts.db"
        conn = sqlite3.connect(fts_p)
        conn.execute("CREATE VIRTUAL TABLE terms_fts USING fts5(title, body)")
        conn.execute(
            "INSERT INTO terms_fts(title, body) VALUES (?, ?)",
            ("TLS Mutual Auth", "Bidirectional X.509 certificate verification."),
        )
        conn.commit()
        conn.close()

        ai_eng = AILexiconEngine(json_path=json_p)
        assert ai_eng.lookup("Speculative Decoding").resolved is True

        sec_eng = ITSecLexiconEngine(fts_db_path=fts_p)
        fts_hits = sec_eng.search("mutual", limit=3)
        assert any("TLS Mutual Auth" in h[0].headword for h in fts_hits)
        assert CSSELexiconEngine().lookup("CRAP Score").resolved is True
