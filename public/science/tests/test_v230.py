"""v2.3.0 unit tests for ScientificInquiryFSM and SCI-R001..R160 canons."""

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

from tqr_domain_science import (  # noqa: E402
    INQUIRY_STAGES,
    InquiryEditionAndFreshnessGuard,
    ScientificInquiryFSM,
)


def test_inquiry_fsm_full_lifecycle_and_gates() -> None:
    assert len(INQUIRY_STAGES) == 7
    fsm = ScientificInquiryFSM(study_id="study-2026-01")
    assert fsm.current_stage == "OBSERVE"

    fsm.observe("Observed lower latency under batched index.", prisma_2020_screened=42)
    fsm.hypothesize(
        "Batching reduces p95 latency by at least 15ms.",
        falsifier="Refuted if p95 reduction < 15ms or p >= 0.05.",
        observable="p95 latency ms",
        threshold="p < 0.05",
    )
    fsm.design(protocol="CONSORT 2025", alpha=0.05, power=0.85)
    fsm.identify(exposure="batch_mode", outcome="p95_ms", adjustment_set=("load",), rr=2.2, ci_low=1.4)
    fsm.test(diff=0.01, se=0.04, lower_bound=-0.2, upper_bound=0.2, primary_sources=2)
    verdict = fsm.abstain_or_accept()
    assert verdict["verdict"] == "VERIFIED"
    assert verdict["accepted"] is True
    fsm.archive(ro_crate_version="1.2", fair4rs=True)
    assert fsm.completed is True

    with tempfile.TemporaryDirectory(prefix="tqr_sci_fts_") as tmp:
        db_path = Path(tmp) / "science_library_fts.db"
        conn = sqlite3.connect(db_path)
        conn.execute("CREATE VIRTUAL TABLE sci_fts USING fts5(title, body)")
        conn.execute(
            "INSERT INTO sci_fts(title, body) VALUES (?, ?)",
            ("PRISMA 2020", "Transparent reporting of systematic reviews."),
        )
        conn.commit()
        conn.close()
        guard = InquiryEditionAndFreshnessGuard(fts_db_path=db_path)
        assert len(guard.query_library("PRISMA")) == 1


def test_canons_160_rules_complete_and_ascii() -> None:
    canons_dir = PACK_ROOT / "canons"
    assert (canons_dir / "INDEX.md").is_file()
    found_rules: set[str] = set()
    for md in sorted(canons_dir.glob("*.md")):
        raw = md.read_bytes()
        assert len(raw) <= 20_000
        text = raw.decode("ascii")
        found_rules.update(re.findall(r"SCI-R\d{3}", text))
    expected = {f"SCI-R{i:03d}" for i in range(1, 161)}
    assert found_rules == expected
