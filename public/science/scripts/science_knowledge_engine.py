"""Scientific Knowledge, Edition-Freshness, Causal Logic & Manuscript Audit Engine for domain:science."""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import re
import sqlite3
import sys
from collections.abc import Iterator, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

AI_ROOT = Path(__file__).resolve().parents[3]
if str(AI_ROOT) not in sys.path:
    sys.path.insert(0, str(AI_ROOT))

DEFAULT_FTS_DB = AI_ROOT / "var" / "indexes" / "science_library_fts.db"

SUBSYSTEMS: tuple[str, ...] = (
    "theories",
    "logic",
    "canons",
    "communication",
    "targets",
    "personas",
    "memory",
    "editing",
    "linguistics",
    "practices_and_examples",
    "scripts",
)

SUPERSEDED_EDITIONS: dict[str, str] = {
    "dsm-iv": "Superseded by DSM-5-TR (2022) and ICD-11 (2022).",
    "dsm-iv-tr": "Superseded by DSM-5-TR (2022) and ICD-11 (2022).",
    "dsm-5": "Consider updating to DSM-5-TR (2022) for current clinical criteria.",
    "icd-10": "Superseded by ICD-11 (effective 2022) for international clinical reporting.",
    "prisma 2009": "Superseded by PRISMA 2020 statement.",
    "dstu host 7.1": "Superseded in Ukraine by DSTU 8302:2015.",
    "orthography 1993": "Superseded by Ukrayinskyy orthography (2019/2026).",
    "orthography 2019": "Check alignment with consolidated Ukrayinskyy orthography 2026.",
}

_UK_CALQUES: tuple[str, ...] = (
    "yavlyaye soboyu",
    "pryymaty uchast",
    "na protyazi",
    "po vidnoshennyu do",
    "v danyy moment",
    "daniy roboti",
    "isnuyuchykh modeley",
    "bulo provedeno otsinyuvannya",
)

_HYPE_PHRASES: tuple[str, ...] = (
    "proves beyond doubt",
    "scientifically proven to cure",
    "everybody knows",
    "vsi naukovtsi dovely",
    "absolyutno dovedeno",
)

_WORD_RE = re.compile(r"[^\W_]+", re.UNICODE)
_IN_TEXT_CITE_RE = re.compile(r"\[(\d+)\]")
_P_VAL_LESS_ONLY_RE = re.compile(r"\bp\s*<\s*0\.05\b", re.IGNORECASE)
_P_VAL_ZERO_RE = re.compile(r"\bp\s*=\s*0\.000\b", re.IGNORECASE)
_FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)
_URL_RE = re.compile(r"https?://[^\s\)\]>\"']+")
_DOI_RE = re.compile(r"\b10\.\d{4,9}/[-._;()/:A-Za-z0-9]+\b")

_SOTA_CHECKLIST: dict[str, tuple[str, ...]] = {
    "ai4science_ro_crate_fair4rs": ("ccm/standards/ai4science_ro_crate_and_fair4rs.md",),
    "consort2025_multiverse_llm": ("ccm/standards/consort2025_multiverse_and_llm_synthesis_guards.md",),
    "ai4science_methodology": ("methodologies/ai4science_agentic_discovery_and_reproducibility.md",),
    "srb08_rules": (
        "rules/08-ai4science-fair4rs-and-multiverse-reproducibility.md",
        "rules/science_rules_catalog.json",
    ),
    "ai4science_runbook": ("runbooks/sop_ai4science_ro_crate_and_multiverse_audit.md",),
    "llm_firewall_playbook": ("playbooks/llm_assisted_research_and_hallucination_firewall_matrix.md",),
    "deep_research_2026_gaps": ("references/firecrawl_deep_research_2026_sota_science_gaps.md",),
}

_ALLOWED_META_COLS: tuple[str, ...] = (
    "doc_id",
    "title",
    "author",
    "year",
    "edition_status",
    "superseded_by",
    "domains",
    "pillar",
    "source_corpus",
    "md_path",
    "category",
    "freshness_status",
)


@dataclass(frozen=True, slots=True)
class ScienceAuditReport:
    """Deterministic audit report for a scientific manuscript."""

    target: str
    language: str
    passed: bool
    word_count: int
    issues: tuple[str, ...]
    warnings: tuple[str, ...]
    sha256: str


def _science_root(root: Path | None = None) -> Path:
    return (root or AI_ROOT) / "domains" / "science"


@contextlib.contextmanager
def _open_readonly_sqlite(db_path: Path) -> Iterator[sqlite3.Connection | None]:
    """Open SQLite DB strictly in read-only mode iff it exists and has st_size > 0."""
    if not db_path.is_file():
        yield None
        return
    try:
        if db_path.stat().st_size <= 0:
            yield None
            return
    except OSError:
        yield None
        return
    uri = f"file:{db_path.resolve()}?mode=ro"
    with contextlib.closing(sqlite3.connect(uri, uri=True)) as conn:
        conn.row_factory = sqlite3.Row
        yield conn


def _format_fts_query(query: str) -> str:
    tokens = [tok for tok in _WORD_RE.findall(query) if len(tok) >= 2]
    if not tokens:
        return ""
    return " AND ".join(f'"{tok}"' for tok in tokens[:8])


def _table_columns(conn: sqlite3.Connection, table_name: str) -> set[str]:
    if table_name not in {"science_docs_meta", "science_docs_fts"}:
        return set()
    rows = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
    return {str(row[1]) for row in rows}


def verify_all(root: Path | None = None, db_path: Path | None = None) -> dict[str, Any]:
    """Verify all 11 science subsystems, OKF frontmatter invariants, and FTS DB readiness."""
    sci_root = _science_root(root)
    target_db = db_path or DEFAULT_FTS_DB
    missing_subsystems: list[str] = []
    frontmatter_errors: list[str] = []
    md_count = 0

    for sub in SUBSYSTEMS:
        sub_dir = sci_root / sub
        if not sub_dir.is_dir():
            missing_subsystems.append(sub)
            continue
        if sub != "scripts" and not (sub_dir / "README.md").is_file():
            frontmatter_errors.append(f"{sub}/README.md missing")

    for md_file in sorted(sci_root.rglob("*.md")):
        if not any(part in SUBSYSTEMS for part in md_file.relative_to(sci_root).parts):
            continue
        md_count += 1
        text = md_file.read_text(encoding="utf-8", errors="replace")
        m = _FRONTMATTER_RE.match(text)
        if not m:
            frontmatter_errors.append(f"{md_file.relative_to(sci_root)}: missing YAML frontmatter")
            continue
        fm = m.group(1)
        if "okf_version" in fm:
            frontmatter_errors.append(f"{md_file.relative_to(sci_root)}: forbidden okf_version key")
        if "verified:" not in fm:
            frontmatter_errors.append(f"{md_file.relative_to(sci_root)}: missing verified key")

    db_ready = False
    db_size = 0
    with _open_readonly_sqlite(target_db) as conn:
        if conn is not None:
            db_size = target_db.stat().st_size
            db_ready = True

    passed = not missing_subsystems and not frontmatter_errors
    return {
        "passed": passed,
        "science_root": str(sci_root),
        "subsystems_checked": len(SUBSYSTEMS),
        "markdown_files_checked": md_count,
        "missing_subsystems": missing_subsystems,
        "frontmatter_errors": frontmatter_errors,
        "fts_db_path": str(target_db),
        "fts_db_ready": db_ready,
        "fts_db_bytes": db_size,
    }


def search_library(
    *,
    query: str = "",
    domain: str = "",
    pillar: str = "",
    limit: int = 10,
    include_historical: bool = False,
    db_path: Path | None = None,
) -> dict[str, Any]:
    """Search science_library_fts.db in strict read-only mode."""
    target_db = db_path or DEFAULT_FTS_DB
    with _open_readonly_sqlite(target_db) as conn:
        if conn is None:
            return {
                "passed": True,
                "backend": "sqlite_unavailable",
                "db_path": str(target_db),
                "query": query,
                "count": 0,
                "results": [],
                "note": "Read-only FTS5 database not present or empty (st_size == 0).",
            }

        tables = {
            str(r[0])
            for r in conn.execute("SELECT name FROM sqlite_master WHERE type IN ('table', 'view')").fetchall()
        }
        has_fts = "science_docs_fts" in tables
        has_meta = "science_docs_meta" in tables
        if not has_fts and not has_meta:
            return {
                "passed": True,
                "backend": "sqlite_empty",
                "db_path": str(target_db),
                "query": query,
                "count": 0,
                "results": [],
            }

        clauses: list[str] = []
        params: list[Any] = []
        cols = _table_columns(conn, "science_docs_meta" if has_meta else "science_docs_fts")
        if not include_historical and "edition_status" in cols:
            clauses.append("LOWER(COALESCE(edition_status, '')) NOT IN (?, ?)")
            params.extend(["historical_reference", "superseded"])
        if domain.strip() and "domains" in cols:
            clauses.append("LOWER(COALESCE(domains, '')) LIKE ?")
            params.append(f"%{domain.strip().lower()}%")
        if pillar.strip() and "pillar" in cols:
            clauses.append("LOWER(COALESCE(pillar, '')) = ?")
            params.append(pillar.strip().lower())

        fts_expr = _format_fts_query(query) if query.strip() else ""
        if fts_expr and has_fts:
            fts_cols = _table_columns(conn, "science_docs_fts")
            select_cols = [c for c in _ALLOWED_META_COLS if c in fts_cols]
            where_parts = ["science_docs_fts MATCH ?", *clauses]
            sql = (
                f"SELECT {', '.join(select_cols)}, bm25(science_docs_fts) AS rank "
                "FROM science_docs_fts "
                f"WHERE {' AND '.join(where_parts)} "
                "ORDER BY rank ASC LIMIT ?"
            )
            rows = conn.execute(sql, [fts_expr, *params, limit]).fetchall()
        else:
            source = "science_docs_meta" if has_meta else "science_docs_fts"
            select_cols = [c for c in _ALLOWED_META_COLS if c in cols]
            where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
            sql = f"SELECT {', '.join(select_cols)} FROM {source} {where_sql} ORDER BY title ASC LIMIT ?"
            rows = conn.execute(sql, [*params, limit]).fetchall()

        results = [dict(row) for row in rows]
        return {
            "passed": True,
            "backend": "sqlite_fts5",
            "db_path": str(target_db),
            "query": query,
            "count": len(results),
            "results": results,
        }


_FACET_COUNT_SQL: dict[str, str] = {
    "frascati_fos": (
        "SELECT COALESCE(frascati_fos, 'unknown') AS val, COUNT(*) AS cnt "
        "FROM science_docs_meta GROUP BY frascati_fos ORDER BY cnt DESC"
    ),
    "openalex_domain": (
        "SELECT COALESCE(openalex_domain, 'unknown') AS val, COUNT(*) AS cnt "
        "FROM science_docs_meta GROUP BY openalex_domain ORDER BY cnt DESC"
    ),
    "epistemic_tier": (
        "SELECT COALESCE(epistemic_tier, 'unknown') AS val, COUNT(*) AS cnt "
        "FROM science_docs_meta GROUP BY epistemic_tier ORDER BY cnt DESC"
    ),
    "collection": (
        "SELECT COALESCE(collection, 'unknown') AS val, COUNT(*) AS cnt "
        "FROM science_docs_meta GROUP BY collection ORDER BY cnt DESC"
    ),
}


def list_facets(db_path: Path | None = None, root: Path | None = None) -> dict[str, Any]:
    """List facet distributions from science_library_fts.db or local subsystems."""
    target_db = db_path or DEFAULT_FTS_DB
    with _open_readonly_sqlite(target_db) as conn:
        if conn is not None:
            tables = {
                str(r[0])
                for r in conn.execute("SELECT name FROM sqlite_master WHERE type IN ('table', 'view')").fetchall()
            }
            if "science_docs_meta" in tables:
                total = int(conn.execute("SELECT COUNT(*) FROM science_docs_meta").fetchone()[0])
                meta_cols = _table_columns(conn, "science_docs_meta")
                facets: dict[str, dict[str, int]] = {}
                for col, sql_query in _FACET_COUNT_SQL.items():
                    if col in meta_cols:
                        rows = conn.execute(sql_query).fetchall()
                        facets[col] = {str(r["val"]): int(r["cnt"]) for r in rows}
                return {
                    "passed": True,
                    "backend": "sqlite_fts5",
                    "db_path": str(target_db),
                    "total_docs": total,
                    "facets": facets,
                }

    sci_root = _science_root(root)
    subsystem_counts: dict[str, int] = {}
    for sub in SUBSYSTEMS:
        sub_dir = sci_root / sub
        if sub_dir.is_dir():
            subsystem_counts[sub] = len(list(sub_dir.rglob("*.md")))
    return {
        "passed": True,
        "backend": "local_filesystem",
        "science_root": str(sci_root),
        "total_docs": sum(subsystem_counts.values()),
        "facets": {"subsystem_markdown_counts": subsystem_counts},
    }


def check_edition(text: str) -> dict[str, Any]:
    """Check text or identifier for superseded scientific, clinical, legal, or citation editions."""
    lowered = text.casefold()
    findings: list[dict[str, str]] = []
    for key, advice in SUPERSEDED_EDITIONS.items():
        if key in lowered:
            findings.append({"matched": key, "status": "superseded", "guidance": advice})
    return {
        "passed": len(findings) == 0,
        "findings_count": len(findings),
        "findings": findings,
    }


def query_theories(
    query: str,
    *,
    subsystem: str = "",
    top_k: int = 5,
    root: Path | None = None,
) -> dict[str, Any]:
    """Search local domain:science markdown synthesis files deterministically."""
    sci_root = _science_root(root)
    tokens = [t.casefold() for t in _WORD_RE.findall(query) if len(t) >= 2]
    search_dirs = [sci_root / subsystem] if subsystem.strip() else [sci_root / s for s in SUBSYSTEMS if s != "scripts"]
    matches: list[tuple[int, dict[str, Any]]] = []

    for sdir in search_dirs:
        if not sdir.is_dir():
            continue
        for md_file in sorted(sdir.rglob("*.md")):
            content = md_file.read_text(encoding="utf-8", errors="replace")
            low = content.casefold()
            score = sum(low.count(tok) for tok in tokens) if tokens else 1
            if tokens and score == 0:
                continue
            first_heading = next(
                (line.lstrip("# ").strip() for line in content.splitlines() if line.startswith("# ")),
                md_file.name,
            )
            matches.append(
                (
                    score,
                    {
                        "path": str(md_file.relative_to(sci_root)),
                        "title": first_heading,
                        "score": score,
                    },
                )
            )

    matches.sort(key=lambda item: (-item[0], item[1]["path"]))
    results = [item[1] for item in matches[:top_k]]
    return {
        "passed": True,
        "query": query,
        "subsystem": subsystem or "all",
        "count": len(results),
        "results": results,
    }


def audit_manuscript(
    text: str,
    *,
    target: str = "imrad_research_paper",
    language: str = "auto",
) -> ScienceAuditReport:
    """Audit a scientific manuscript for edition freshness, statistical reporting, calques, and hype."""
    issues: list[str] = []
    warnings: list[str] = []
    lowered = text.casefold()

    ed_res = check_edition(text)
    for finding in ed_res["findings"]:
        issues.append(f"Superseded edition '{finding['matched']}': {finding['guidance']}")

    if _P_VAL_LESS_ONLY_RE.search(text):
        warnings.append("Found 'p < 0.05' without exact p-value; SAMPL recommends exact p-values and 95% CIs.")
    if _P_VAL_ZERO_RE.search(text):
        issues.append("Found 'p = 0.000'; report 'p < 0.001' instead.")

    for phrase in _HYPE_PHRASES:
        if phrase in lowered:
            issues.append(f"Epistemic overclaim / hype phrase detected: '{phrase}'.")

    for calque in _UK_CALQUES:
        if calque in lowered:
            issues.append(f"Ukrainian scientific calque / passive pattern detected (DSTU 3966): '{calque}'.")

    cites = [int(m) for m in _IN_TEXT_CITE_RE.findall(text)]
    if cites:
        max_c = max(cites)
        missing = sorted(set(range(1, max_c + 1)) - set(cites))
        if missing:
            warnings.append(f"Non-contiguous numbered citations; missing indices: {missing[:10]}.")

    words = _WORD_RE.findall(text)
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    return ScienceAuditReport(
        target=target,
        language=language,
        passed=len(issues) == 0,
        word_count=len(words),
        issues=tuple(issues),
        warnings=tuple(warnings),
        sha256=digest,
    )


def check_sota_gaps(root: Path | None = None) -> dict[str, Any]:
    """Check presence of 2025-2026 SOTA artifacts and 160-rule catalog in domain:science."""
    sci_root = _science_root(root)
    missing: list[str] = []
    present: list[str] = []

    for key, rel_paths in _SOTA_CHECKLIST.items():
        if all((sci_root / rel).is_file() for rel in rel_paths):
            present.append(key)
        else:
            missing.append(key)

    catalog_path = sci_root / "rules" / "science_rules_catalog.json"
    total_rules = 0
    if catalog_path.is_file():
        try:
            cat_data = json.loads(catalog_path.read_text(encoding="utf-8"))
            total_rules = int(cat_data.get("total_rules", 0))
        except (OSError, ValueError, TypeError):
            total_rules = 0

    if total_rules < 160:
        missing.append(f"catalog_160_rules (found {total_rules})")

    return {
        "passed": len(missing) == 0,
        "science_root": str(sci_root),
        "present_checks": present,
        "missing_checks": missing,
        "catalog_total_rules": total_rules,
    }


def verify_citations(text: str) -> dict[str, Any]:
    """Detect search-engine redirects, bare domain roots, and unverified/placeholder DOIs."""
    urls = _URL_RE.findall(text)
    dois = _DOI_RE.findall(text)
    redirect_urls: list[str] = []
    bare_domain_urls: list[str] = []
    unverified_dois: list[str] = []

    for raw_url in urls:
        cleaned = raw_url.rstrip(".,;:)")
        parsed = urlparse(cleaned)
        host = parsed.netloc.lower()
        if "vertexaisearch.cloud.google.com" in host or "/grounding-api-redirect/" in parsed.path:
            redirect_urls.append(cleaned)
            continue
        if parsed.path in ("", "/") and not parsed.query:
            bare_domain_urls.append(cleaned)

    for doi in dois:
        if doi.startswith("10.0000/") or "example" in doi.lower() or len(doi) < 10:
            unverified_dois.append(doi)

    passed = not redirect_urls and not bare_domain_urls and not unverified_dois
    return {
        "passed": passed,
        "urls_scanned": len(urls),
        "dois_scanned": len(dois),
        "redirect_urls": redirect_urls,
        "bare_domain_urls": bare_domain_urls,
        "unverified_dois": unverified_dois,
    }


def multiverse_checklist(text: str = "") -> dict[str, Any]:
    """Return 2025-2026 Multiverse/DML/SBI checklist and optionally audit supplied text."""
    criteria: tuple[tuple[str, tuple[str, ...]], ...] = (
        ("pre_specified_forks", ("pre-specified", "prespecified", "defensible", "specification")),
        ("robustness_summary", ("median", "iqr", "specification curve", "multiverse")),
        ("dml_cross_fitting", ("cross-fitting", "neyman-orthogonal", "dml", "debiased")),
        ("sbi_calibration", ("simulation-based calibration", "sbc", "sbi")),
    )
    if not text.strip():
        return {
            "passed": True,
            "mode": "template",
            "checklist": [name for name, _ in criteria],
            "note": "Provide --file or --text to evaluate multiverse/DML/SBI coverage.",
        }

    low = text.casefold()
    matched = [name for name, kws in criteria if any(kw in low for kw in kws)]
    missing = [name for name, _ in criteria if name not in matched]
    return {
        "passed": len(missing) <= 1,
        "mode": "audit",
        "matched": matched,
        "missing": missing,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="TQR domain:science knowledge & audit engine.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("verify-all", help="Verify all 11 science subsystems, OKF frontmatter, and FTS DB.")

    p_lib = sub.add_parser("search-library", help="Read-only search against science_library_fts.db.")
    p_lib.add_argument("--query", default="")
    p_lib.add_argument("--domain", default="")
    p_lib.add_argument("--pillar", default="")
    p_lib.add_argument("--limit", type=int, default=10)
    p_lib.add_argument("--include-historical", action="store_true")
    p_lib.add_argument("--json", action="store_true", dest="as_json")

    p_fac = sub.add_parser("list-facets", help="List facet counts from DB or local subsystems.")
    p_fac.add_argument("--json", action="store_true", dest="as_json")

    p_ed = sub.add_parser("check-edition", help="Check text for superseded scientific/clinical/legal editions.")
    p_ed.add_argument("--text", required=True)
    p_ed.add_argument("--json", action="store_true", dest="as_json")

    p_th = sub.add_parser("query-theories", help="Search local domain:science synthesis files.")
    p_th.add_argument("--query", required=True)
    p_th.add_argument("--subsystem", default="")
    p_th.add_argument("--top-k", type=int, default=5)
    p_th.add_argument("--json", action="store_true", dest="as_json")

    p_aud = sub.add_parser("audit-manuscript", help="Audit a scientific manuscript file or text.")
    p_aud.add_argument("--file", type=Path, default=None)
    p_aud.add_argument("--text", default="")
    p_aud.add_argument("--target", default="imrad_research_paper")
    p_aud.add_argument("--language", default="auto")
    p_aud.add_argument("--json", action="store_true", dest="as_json")

    p_sota = sub.add_parser("check-sota-gaps", help="Verify 2025-2026 SOTA standards and 160-rule catalog.")
    p_sota.add_argument("--json", action="store_true", dest="as_json")

    p_cit = sub.add_parser("verify-citations", help="Detect search redirects, bare domain roots, and unverified DOIs.")
    p_cit.add_argument("--file", type=Path, default=None)
    p_cit.add_argument("--text", default="")
    p_cit.add_argument("--json", action="store_true", dest="as_json")

    p_mv = sub.add_parser("multiverse-checklist", help="Evaluate Multiverse/DML/SBI robustness checklist.")
    p_mv.add_argument("--file", type=Path, default=None)
    p_mv.add_argument("--text", default="")
    p_mv.add_argument("--json", action="store_true", dest="as_json")

    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.cmd == "verify-all":
        res = verify_all()
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["passed"] else 1
    if args.cmd == "search-library":
        res = search_library(
            query=args.query,
            domain=args.domain,
            pillar=args.pillar,
            limit=args.limit,
            include_historical=args.include_historical,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "list-facets":
        res = list_facets()
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "check-edition":
        res = check_edition(args.text)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["passed"] else 1
    if args.cmd == "query-theories":
        res = query_theories(args.query, subsystem=args.subsystem, top_k=args.top_k)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "audit-manuscript":
        content = args.file.read_text(encoding="utf-8") if args.file is not None else args.text
        rep = audit_manuscript(content, target=args.target, language=args.language)
        print(
            json.dumps(
                {
                    "target": rep.target,
                    "language": rep.language,
                    "passed": rep.passed,
                    "word_count": rep.word_count,
                    "issues": list(rep.issues),
                    "warnings": list(rep.warnings),
                    "sha256": rep.sha256,
                },
                indent=2,
                ensure_ascii=False,
            )
        )
        return 0 if rep.passed else 1
    if args.cmd == "check-sota-gaps":
        res = check_sota_gaps()
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["passed"] else 1
    if args.cmd == "verify-citations":
        content = args.file.read_text(encoding="utf-8") if args.file is not None else args.text
        res = verify_citations(content)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["passed"] else 1
    if args.cmd == "multiverse-checklist":
        content = args.file.read_text(encoding="utf-8") if args.file is not None else args.text
        res = multiverse_checklist(content)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["passed"] else 1
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
