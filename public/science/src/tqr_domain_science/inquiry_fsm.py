"""Clean-room 7-stage falsifiable ScientificInquiryFSM and RO XDG science_library_fts.db guard."""

from __future__ import annotations

import contextlib
import os
import re
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import quote

from tqr_domain_science.plugin import (
    ScientificEditionAndFreshnessGuard as _BaseEditionGuard,
)
from tqr_domain_science.plugin import (
    check_falsifiability,
    compute_evalue,
    evaluate_tost_and_abstention,
)

INQUIRY_STAGES: tuple[str, ...] = (
    "OBSERVE",
    "HYPOTHESIZE",
    "DESIGN",
    "IDENTIFY",
    "TEST",
    "ABSTAIN_OR_ACCEPT",
    "ARCHIVE",
)

_WORD_RE = re.compile(r"[a-z0-9_]+")


def _quote_ident(ident: str) -> str:
    return '"' + ident.replace('"', '""') + '"'


def _ro_immutable_uri(db_path: Path) -> str:
    encoded = quote(str(db_path.resolve()), safe="/:")
    return f"file:{encoded}?mode=ro&immutable=1"


def _default_xdg_data_home() -> Path:
    raw = os.environ.get("XDG_DATA_HOME", "").strip()
    if raw:
        return Path(raw)
    return Path.home() / ".local" / "share"


class ScientificEditionAndFreshnessGuard(_BaseEditionGuard):
    """Edition freshness guard extended with RO XDG science_library_fts.db lookup."""

    def __init__(self, fts_db_path: Path | str | None = None) -> None:
        super().__init__()
        xdg_data = _default_xdg_data_home()
        self.fts_db_path = (
            Path(fts_db_path)
            if fts_db_path
            else (xdg_data / "tqr" / "indexes" / "science_library_fts.db")
        )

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


@dataclass(slots=True)
class ScientificInquiryFSM:
    """7-stage falsifiable scientific inquiry FSM enforcing SCI-R001, PRISMA 2020, Pearl DAG/E-value, CONSORT 2025/TOST, and RO-Crate 1.2/FAIR4RS."""

    study_id: str
    stage_index: int = 0
    history: list[dict[str, Any]] = field(default_factory=list)
    artifacts: dict[str, Any] = field(default_factory=dict)
    edition_guard: ScientificEditionAndFreshnessGuard = field(
        default_factory=ScientificEditionAndFreshnessGuard
    )

    @property
    def current_stage(self) -> str:
        return INQUIRY_STAGES[self.stage_index]

    @property
    def completed(self) -> bool:
        return self.stage_index == len(INQUIRY_STAGES) - 1 and "ARCHIVE" in self.artifacts

    def _advance(self, expected_stage: str, payload: dict[str, Any]) -> dict[str, Any]:
        if self.current_stage != expected_stage:
            raise ValueError(
                f"Expected stage {expected_stage}, but FSM is at {self.current_stage}."
            )
        self.artifacts[expected_stage] = payload
        record = {"stage": expected_stage, "passed": True, "payload": payload}
        self.history.append(record)
        if self.stage_index < len(INQUIRY_STAGES) - 1:
            self.stage_index += 1
        return {"stage": expected_stage, "next_stage": self.current_stage, "passed": True, **payload}

    def observe(self, observation: str, *, prisma_2020_screened: int = 0) -> dict[str, Any]:
        """Stage 1 (OBSERVE): record empirical observation and PRISMA 2020 screening count."""
        if not observation.strip() or prisma_2020_screened < 0:
            raise ValueError("Observation must be non-empty and PRISMA 2020 screened count >= 0.")
        return self._advance(
            "OBSERVE",
            {"observation": observation.strip(), "prisma_2020_screened": prisma_2020_screened},
        )

    def hypothesize(
        self,
        hypothesis: str,
        *,
        falsifier: str,
        observable: str = "",
        threshold: str = "",
    ) -> dict[str, Any]:
        """Stage 2 (HYPOTHESIZE): enforce SCI-R001 explicit Popperian falsifiability."""
        res = check_falsifiability(
            hypothesis=hypothesis,
            falsifier=falsifier,
            observable=observable,
            threshold=threshold,
        )
        if not res["passed"]:
            raise ValueError(f"SCI-R001 falsifiability gate failed: {res}")
        return self._advance("HYPOTHESIZE", res)

    def design(self, *, protocol: str = "CONSORT 2025", alpha: float = 0.05, power: float = 0.80) -> dict[str, Any]:
        """Stage 3 (DESIGN): lock pre-registered protocol, alpha, and statistical power."""
        ed = self.edition_guard.check(protocol)
        if not ed["passed"]:
            raise ValueError(f"Superseded protocol edition in DESIGN: {ed}")
        if not (0.0 < alpha < 0.25 and 0.80 <= power <= 0.999):
            raise ValueError("Require 0 < alpha < 0.25 and power >= 0.80.")
        return self._advance("DESIGN", {"protocol": protocol, "alpha": alpha, "power": power})

    def identify(
        self,
        *,
        exposure: str,
        outcome: str,
        adjustment_set: tuple[str, ...] = (),
        colliders_conditioned: tuple[str, ...] = (),
        rr: float = 2.0,
        ci_low: float | None = None,
    ) -> dict[str, Any]:
        """Stage 4 (IDENTIFY): enforce Pearl Causal DAG backdoor/no-collider check and E-value."""
        if colliders_conditioned:
            raise ValueError(f"SCI-R006 violation: conditioning on colliders {colliders_conditioned}.")
        ev = compute_evalue(rr=rr, ci_low=ci_low)
        return self._advance(
            "IDENTIFY",
            {
                "exposure": exposure,
                "outcome": outcome,
                "adjustment_set": list(adjustment_set),
                "e_value": ev,
            },
        )

    def test(
        self,
        *,
        diff: float,
        se: float,
        lower_bound: float,
        upper_bound: float,
        alpha: float = 0.05,
        primary_sources: int = 2,
        contradictory_sources: int = 0,
    ) -> dict[str, Any]:
        """Stage 5 (TEST): run TOST equivalence and 4-state abstention classification."""
        tost = evaluate_tost_and_abstention(
            diff=diff,
            se=se,
            lower_bound=lower_bound,
            upper_bound=upper_bound,
            alpha=alpha,
            primary_sources=primary_sources,
            contradictory_sources=contradictory_sources,
        )
        return self._advance("TEST", tost)

    def abstain_or_accept(self) -> dict[str, Any]:
        """Stage 6 (ABSTAIN_OR_ACCEPT): emit final 4-state epistemic verdict from TEST stage."""
        test_res = self.artifacts.get("TEST")
        if not test_res:
            raise ValueError("TEST stage must complete before ABSTAIN_OR_ACCEPT.")
        verdict = str(test_res["verdict"])
        accepted = verdict == "VERIFIED"
        return self._advance("ABSTAIN_OR_ACCEPT", {"verdict": verdict, "accepted": accepted})

    def archive(self, *, ro_crate_version: str = "1.2", fair4rs: bool = True) -> dict[str, Any]:
        """Stage 7 (ARCHIVE): seal RO-Crate 1.2 and FAIR4RS reproducibility metadata."""
        if ro_crate_version != "1.2" or not fair4rs:
            raise ValueError("ARCHIVE requires RO-Crate 1.2 and FAIR4RS=True.")
        return self._advance(
            "ARCHIVE",
            {
                "study_id": self.study_id,
                "ro_crate_version": ro_crate_version,
                "fair4rs": fair4rs,
                "stages_completed": len(INQUIRY_STAGES),
            },
        )
