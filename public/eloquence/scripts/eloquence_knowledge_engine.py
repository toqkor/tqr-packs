"""Universal Worldview, Multi-Target Editing/Proofreading/Review & Logic Engine for domain:eloquence."""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import os
import re
import shutil
import sqlite3
import unicodedata
import xml.etree.ElementTree as ET
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

try:
    from .target_linter import (
        TARGET_PROFILES,
        evaluate_target_draft,
        resolve_target_slug,
    )
except ImportError:
    from target_linter import (
        TARGET_PROFILES,
        evaluate_target_draft,
        resolve_target_slug,
    )

try:
    from ._tqr_compat import (
        HybridBM25VectorRetriever,
        check_gate_0_invariants,
        create_quipu_attestation,
        pack_root,
        resolve_editorial_corpus_root,
        tqr_indexes_dir,
    )
except ImportError:
    from _tqr_compat import (
        HybridBM25VectorRetriever,
        check_gate_0_invariants,
        create_quipu_attestation,
        pack_root,
        resolve_editorial_corpus_root,
        tqr_indexes_dir,
    )


MAX_BOUNDED_BYTES = 1800
MAX_SUMMARY_CHARS = 900

_CATEGORY_RE = re.compile(r"\[\[Katehoriya:([^\]|]+)")
_FILE_EMBED_RE = re.compile(r"\[\[(?:Fayl|File|Zobrazhennya|Image):(?:[^\[\]]|\[\[[^\]]*\]\])*\]\]", re.IGNORECASE)
_CAT_LINK_RE = re.compile(r"\[\[Katehoriya:[^\]]*\]\]", re.IGNORECASE)
_WIKILINK_RE = re.compile(r"\[\[(?:[^|\]]*\|)?([^\]]+)\]\]")
_TEMPLATE_RE = re.compile(r"\{\{[^{}]*\}\}")
_TAG_RE = re.compile(r"<[^>]+>")
_WORD_RE = re.compile(r"[^\W_]+", re.UNICODE)
_SENTENCE_SPLIT_RE = re.compile(r"[.!?]+(?:\s+|$)")
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)
_CYR_STRAIGHT_QUOTE_RE = re.compile(r'"[^"\n]*[A-Yaa-yaIiYiyiYeyeGg][^"\n]*"')

_UK_CALQUES: tuple[str, ...] = (
    "yavlyaye soboyu",
    "vystupaye v roli",
    "pryymaty uchast",
    "pryymaty miry",
    "sliduyuchyy",
    "spivpadaye",
    "na protyazi roku",
    "po vidnoshennyu do",
    "v danyy moment",
    "pidiymaty pytannya",
)

_UK_PLEONASMS: tuple[str, ...] = (
    "vilna vakansiya",
    "holovnyy priorytet",
    "pam'yatnyy suvenir",
    "preyskurant tsin",
    "moya avtobiohrafiya",
    "mistsevyy aboryhen",
    "period chasu",
    "vzayemodiyaty odyn z odnym",
)

_HANDWAVE_PHRASES: tuple[str, ...] = (
    "yak vidomo vsim",
    "chyslenni doslidzhennya dovodyat",
    "vsi eksperty pohodzhuyutsya",
    "naukovtsi davno dovely",
    "numerous studies prove",
    "everybody knows that",
    "all experts agree",
)


@dataclass(frozen=True, slots=True)
class EloquenceAuditReport:
    """Deterministic multi-mode audit report for write, edit, proofread, and review."""

    target: str
    mode: str
    passed: bool
    word_count: int
    char_count: int
    issues: tuple[str, ...]
    attestation: dict[str, Any]


def _eloq_root(root: Path | None = None) -> Path:
    return pack_root(root)


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _copy_if_changed(src: Path, dst: Path) -> str:
    dst.parent.mkdir(parents=True, exist_ok=True)
    src_hash = _sha256_file(src)
    if dst.is_file() and _sha256_file(dst) == src_hash:
        return src_hash
    part = dst.with_suffix(dst.suffix + ".part")
    shutil.copyfile(src, part)
    os.replace(part, dst)
    return src_hash


def normalize_headword_key(title: str) -> str:
    """Normalize Ukrainian/English headwords for case-, stress-, and apostrophe-insensitive deduplication."""
    norm = unicodedata.normalize("NFC", title or "")
    norm = norm.replace("\u0301", "")
    for ch in ("`", " "):
        norm = norm.replace(ch, "'")
    norm = norm.replace("--", "-")
    norm = norm.strip(" \t\r\n\"'[]`.,;:")
    return re.sub(r"\s+", " ", norm).casefold()


def _strip_wikitext(raw: str) -> str:
    text = _TAG_RE.sub(" ", raw)
    for _ in range(3):
        text = _TEMPLATE_RE.sub(" ", text)
    text = _FILE_EMBED_RE.sub(" ", text)
    text = _CAT_LINK_RE.sub(" ", text)
    text = _WIKILINK_RE.sub(r"\1", text)
    text = re.sub(r"'{2,3}", "", text)
    text = re.sub(r"={2,6}\s*([^=]+?)\s*={2,6}", r"\1.", text)
    return re.sub(r"\s+", " ", text).strip()


def _sync_md_archive(sources: list[tuple[Path, str]], archive_dir: Path) -> dict[str, Any]:
    archive_dir.mkdir(parents=True, exist_ok=True)
    seen_hashes: dict[str, str] = {}
    entries: list[dict[str, Any]] = []
    used_names: set[str] = set()

    for src_path, origin_tag in sources:
        if not src_path.is_file() or src_path.suffix.lower() != ".md":
            continue
        digest = _sha256_file(src_path)
        if digest in seen_hashes:
            continue
        dest_name = src_path.name
        if dest_name in used_names:
            dest_name = f"{src_path.stem}__{origin_tag}{src_path.suffix}"
        used_names.add(dest_name)
        seen_hashes[digest] = dest_name
        dest_path = archive_dir / dest_name
        _copy_if_changed(src_path, dest_path)
        entries.append(
            {
                "filename": dest_name,
                "source_path": str(src_path),
                "origin": origin_tag,
                "bytes": dest_path.stat().st_size,
                "sha256": digest,
            }
        )

    entries.sort(key=lambda item: item["filename"])
    payload = json.dumps(entries, sort_keys=True, ensure_ascii=False)
    manifest = {
        "file_count": len(entries),
        "files": entries,
        "attestation": create_quipu_attestation(payload, signer="eloquence.archive"),
    }
    (archive_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return manifest


_SLOVNYK_ENTRY_RE = re.compile(r"^([A-YaIYiYeGA-Z0-9][^,\n]{1,90}),\s+(.+)$")
_REGISTER_LIST_PREFIX_RE = re.compile(r"^\s*(?:[-*]|\d+[.)])\s*")
_REGISTER_HEAD_RE = re.compile(r"^[A-YaIYiYeGA-Z0-9[]")


def _parse_slovnyk_entries(slovnyk_path: Path) -> list[tuple[str, str, str, str, str]]:
    """Extract (source_type, title, categories, summary, source_ref) rows from SLOVNYK editorial_corpus.md."""
    rows: list[tuple[str, str, str, str, str]] = []
    current_title = ""
    current_parts: list[str] = []

    def _flush() -> None:
        if current_title and current_parts:
            full = " ".join(current_parts).strip()
            if len(full) >= 15:
                rows.append(("slovnyk_2015", current_title, "Slovnyk editorial_corpus 2015", full[:MAX_SUMMARY_CHARS], "SLOVNYK editorial_corpus.md"))

    for line in slovnyk_path.read_text(encoding="utf-8", errors="replace").splitlines():
        clean = line.strip()
        if not clean:
            continue
        m = _SLOVNYK_ENTRY_RE.match(clean)
        if m:
            _flush()
            current_title = m.group(1).strip()
            current_parts = [clean]
        elif current_title and (clean[0].islower() or clean[0] in "0123456789()---"):
            current_parts.append(clean)
        else:
            _flush()
            current_title = ""
            current_parts = []
    _flush()
    return rows


def _parse_register_entries(registers_dir: Path) -> list[tuple[str, str, str, str, str]]:
    rows: list[tuple[str, str, str, str, str]] = []
    # Deduplicate exact SHA-256 register files (e.g. Khimiia.md == Khimiya.md), preferring Cyrillic filename
    by_hash: dict[str, Path] = {}
    for reg_file in sorted(registers_dir.glob("*.md")):
        digest = _sha256_file(reg_file)
        existing = by_hash.get(digest)
        if existing is None or (existing.name.isascii() and not reg_file.name.isascii()):
            by_hash[digest] = reg_file

    for reg_file in sorted(by_hash.values(), key=lambda p: p.name):
        reg_name = reg_file.stem
        for line in reg_file.read_text(encoding="utf-8", errors="replace").splitlines():
            clean = _REGISTER_LIST_PREFIX_RE.sub("", line).strip()
            if len(clean) < 3 or len(clean) > 120:
                continue
            if any(skip in clean for skip in ("UDK", "BBK", "Protokol", "Rekomendovano", "ISBN")):
                continue
            if _REGISTER_HEAD_RE.match(clean):
                rows.append(("trg_register", clean, reg_name, f"{reg_name}: {clean}", reg_file.name))
    return rows


def _iter_editorial_corpus_xml_pages(xml_dir: Path) -> list[tuple[str, str, str, str, str, str]]:
    rows: list[tuple[str, str, str, str, str, str]] = []
    for chunk in sorted(xml_dir.glob("chunk_*.xml")):
        try:
            for _event, elem in ET.iterparse(chunk, events=("end",)):
                if elem.tag.endswith("}page") or elem.tag == "page":
                    ns_el = elem.find("{*}ns")
                    if ns_el is not None and (ns_el.text or "").strip() == "0":
                        title_el = elem.find("{*}title")
                        rev_el = elem.find("{*}revision/{*}text")
                        ts_el = elem.find("{*}revision/{*}timestamp")
                        title = (title_el.text or "").strip() if title_el is not None else ""
                        wikitext = (rev_el.text or "") if rev_el is not None else ""
                        updated_at = (ts_el.text or "").strip() if ts_el is not None else ""
                        if title and wikitext and not wikitext.lstrip().upper().startswith("#REDIRECT"):
                            cats = "; ".join(_CATEGORY_RE.findall(wikitext)[:8])
                            summary = _strip_wikitext(wikitext)[:MAX_SUMMARY_CHARS]
                            rows.append(("editorial_corpus_article", title, cats, summary, chunk.name, updated_at))
                    elem.clear()
        except ET.ParseError:
            continue
    return rows


def build_worldview_fts(wv_dir: Path) -> dict[str, Any]:
    """Build priority-deduplicated SQLite FTS5 index (editorial_corpus_corpus_xml > SLOVNYK editorial_corpus > TRH)."""
    db_path = wv_dir / "archive" / "editorial_corpus_worldview_fts.sqlite3"
    tmp_db = db_path.with_suffix(".sqlite3.part")
    if tmp_db.exists():
        tmp_db.unlink()

    slovnyk_rows = _parse_slovnyk_entries(wv_dir / "archive" / "slovnyk_editorial_corpus" / "SLOVNYK editorial_corpus.md")
    reg_rows = _parse_register_entries(wv_dir / "archive" / "registers")
    xml_dir = wv_dir / "archive" / "editorial_corpus_corpus_xml"
    xml_rows = _iter_editorial_corpus_xml_pages(xml_dir) if xml_dir.exists() else []

    raw_counts = {
        "editorial_corpus_article": len(xml_rows),
        "slovnyk_2015": len(slovnyk_rows),
        "trg_register": len(reg_rows),
        "total": len(xml_rows) + len(slovnyk_rows) + len(reg_rows),
    }

    # Merge TRH register names per norm_key first
    trg_merged: dict[str, tuple[str, list[str], str]] = {}
    for _st, title, reg_name, _summ, ref in reg_rows:
        nk = normalize_headword_key(title)
        if not nk:
            continue
        if nk not in trg_merged:
            trg_merged[nk] = (title, [reg_name], ref)
        elif reg_name not in trg_merged[nk][1]:
            trg_merged[nk][1].append(reg_name)

    # Priority 1: editorial_corpus_article (newest revision timestamp wins)
    canonical: dict[str, tuple[int, str, str, str, str, str, str, str]] = {}
    for st, title, cats, summary, ref, updated_at in xml_rows:
        nk = normalize_headword_key(title)
        if not nk:
            continue
        prev = canonical.get(nk)
        if prev is None or updated_at > prev[7]:
            canonical[nk] = (1, nk, st, title, cats, summary, ref, updated_at)

    # Enrich Tier-1 articles with auxiliary TRH branch tags when available
    for nk, (_t, reg_names, _ref) in trg_merged.items():
        if nk in canonical:
            prio, key, st, title, cats, summary, ref, ts = canonical[nk]
            trg_tag = f"[TRH: {'; '.join(reg_names[:4])}]"
            merged_cats = f"{cats}; {trg_tag}".strip("; ") if cats else trg_tag
            canonical[nk] = (prio, key, st, title, merged_cats[:300], summary, ref, ts)

    # Priority 2: slovnyk_2015 (only if absent from Tier 1)
    for st, title, cats, summary, ref in slovnyk_rows:
        nk = normalize_headword_key(title)
        if not nk or nk in canonical:
            continue
        canonical[nk] = (2, nk, st, title, cats, summary, ref, "2015-12-09T00:00:00Z")

    # Priority 3: trg_register (only if absent from Tier 1 & Tier 2)
    for nk, (title, reg_names, ref) in trg_merged.items():
        if nk in canonical:
            continue
        joined_regs = "; ".join(reg_names)
        canonical[nk] = (3, nk, "trg_register", title, joined_regs, f"{joined_regs}: {title}", ref, "2017-01-01T00:00:00Z")

    dedup_rows = list(canonical.values())
    with contextlib.closing(sqlite3.connect(tmp_db)) as conn:
        conn.execute(
            "CREATE TABLE worldview_docs ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "priority INTEGER NOT NULL, "
            "norm_key TEXT NOT NULL UNIQUE, "
            "source_type TEXT NOT NULL, "
            "title TEXT NOT NULL, "
            "categories TEXT NOT NULL, "
            "summary TEXT NOT NULL, "
            "source_ref TEXT NOT NULL, "
            "updated_at TEXT NOT NULL)"
        )
        conn.execute("CREATE INDEX idx_worldview_title ON worldview_docs(title)")
        conn.execute("CREATE INDEX idx_worldview_type ON worldview_docs(source_type)")
        conn.execute("CREATE INDEX idx_worldview_priority ON worldview_docs(priority)")
        conn.execute(
            "CREATE VIRTUAL TABLE worldview_fts USING fts5("
            "title, categories, summary, content='worldview_docs', content_rowid='id', tokenize='unicode61')"
        )
        conn.executemany(
            "INSERT INTO worldview_docs "
            "(priority, norm_key, source_type, title, categories, summary, source_ref, updated_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            dedup_rows,
        )
        conn.execute("INSERT INTO worldview_fts(worldview_fts) VALUES('rebuild')")
        conn.commit()

    os.replace(tmp_db, db_path)
    canon_counts = {
        "editorial_corpus_article": sum(1 for r in dedup_rows if r[2] == "editorial_corpus_article"),
        "slovnyk_2015": sum(1 for r in dedup_rows if r[2] == "slovnyk_2015"),
        "trg_register": sum(1 for r in dedup_rows if r[2] == "trg_register"),
        "total": len(dedup_rows),
    }
    return {
        "raw_counts": raw_counts,
        "canonical_counts": canon_counts,
        "superseded_duplicates": raw_counts["total"] - canon_counts["total"],
        "editorial_corpus_article": canon_counts["editorial_corpus_article"],
        "slovnyk_2015": canon_counts["slovnyk_2015"],
        "trg_register": canon_counts["trg_register"],
        "total": canon_counts["total"],
    }


def sync_corpus(root: Path | None = None) -> dict[str, Any]:
    """Ingest editorial_corpus Slovnyk, 26 MD registers, editorial_corpus_corpus_xml symlink, editing & logic corpora."""
    eloq = _eloq_root(root)
    editorial_corpus_root = resolve_editorial_corpus_root()
    if editorial_corpus_root is None:
        raise FileNotFoundError("editorial_corpus root could not be resolved via resolve_editorial_corpus_root()")

    # 1. Worldview: Slovnyk + 26 MD registers + editorial_corpus_corpus_xml symlink + FTS5 DB
    wv_dir = eloq / "worldview"
    slovnyk_src = editorial_corpus_root / "content_plain_text" / "publications" / "slovnyk-2015" / "SLOVNYK editorial_corpus.md"
    slovnyk_dst = wv_dir / "archive" / "slovnyk_editorial_corpus" / "SLOVNYK editorial_corpus.md"
    slovnyk_sha = _copy_if_changed(slovnyk_src, slovnyk_dst)

    reg_src_dir = editorial_corpus_root / "content_plain_text" / "publications" / "registers"
    reg_dst_dir = wv_dir / "archive" / "registers"
    reg_entries: list[dict[str, Any]] = []
    for src_md in sorted(reg_src_dir.glob("*.md")):
        dst_md = reg_dst_dir / src_md.name
        sha = _copy_if_changed(src_md, dst_md)
        reg_entries.append({"filename": src_md.name, "bytes": dst_md.stat().st_size, "sha256": sha})

    xml_src = editorial_corpus_root / "editorial_corpus_corpus_xml"
    xml_link = wv_dir / "archive" / "editorial_corpus_corpus_xml"
    if xml_link.is_symlink() or xml_link.exists():
        if xml_link.is_symlink() and xml_link.resolve() != xml_src.resolve():
            xml_link.unlink()
            os.symlink(xml_src, xml_link)
    else:
        os.symlink(xml_src, xml_link)

    counts = build_worldview_fts(wv_dir)
    wv_manifest = {
        "slovnyk_sha256": slovnyk_sha,
        "registers_count": len(reg_entries),
        "registers": reg_entries,
        "editorial_corpus_corpus_xml_symlink": str(xml_src),
        "fts_counts": counts,
        "attestation": create_quipu_attestation(
            json.dumps({"slovnyk": slovnyk_sha, "counts": counts}, sort_keys=True),
            signer="eloquence.worldview",
        ),
    }
    (wv_dir / "archive" / "manifest.json").write_text(
        json.dumps(wv_manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # 2. Editing: 3 folders + PAM_YaTKA REDAKTORA._222_3.md
    req_dir = editorial_corpus_root / "content_plain_text" / "requirements"
    ed_sources: list[tuple[Path, str]] = [(req_dir / "PAM_YaTKA REDAKTORA._222_3.md", "memo")]
    for sub, tag in (("editing", "editing"), ("redahuvannya", "red_root"), ("BOOTSTRAP_GEMINI/redahuvannya", "bootstrap")):
        sdir = req_dir / sub
        if sdir.is_dir():
            for md_file in sorted(sdir.glob("*.md")):
                ed_sources.append((md_file, tag))
    ed_manifest = _sync_md_archive(ed_sources, eloq / "editing" / "archive")

    # 3. Logic: 20 MD files
    logic_dir = req_dir / "BOOTSTRAP_GEMINI" / "Lohika"
    lg_sources = [(p, "logic") for p in sorted(logic_dir.glob("*.md"))]
    lg_manifest = _sync_md_archive(lg_sources, eloq / "logic" / "archive")

    return {
        "passed": True,
        "worldview": counts,
        "editing_files": ed_manifest["file_count"],
        "logic_files": lg_manifest["file_count"],
    }


def _cap_json_items(items: list[dict[str, Any]], key: str, extra: dict[str, Any]) -> dict[str, Any]:
    out = dict(extra)
    kept: list[dict[str, Any]] = []
    for item in items:
        candidate = dict(out)
        candidate[key] = [*kept, item]
        if len(json.dumps(candidate, ensure_ascii=False)) <= MAX_BOUNDED_BYTES:
            kept.append(item)
        else:
            break
    out[key] = kept
    return out


def lookup_worldview(query: str, limit: int = 5, root: Path | None = None) -> dict[str, Any]:
    """Bounded priority-ordered FTS5 + norm_key lookup across editorial_corpus_corpus_xml, SLOVNYK editorial_corpus, and TRH."""
    db_path = _eloq_root(root) / "worldview" / "archive" / "editorial_corpus_worldview_fts.sqlite3"
    norm_q = normalize_headword_key(query)
    tokens = [t for t in _WORD_RE.findall(query) if len(t) >= 2]
    fts_query = " ".join(f'"{t}"' for t in tokens[:6]) if tokens else f'"{query.strip()}"'
    rows: list[tuple[str, str, str, str, str]] = []
    with contextlib.closing(sqlite3.connect(db_path)) as conn:
        exact = conn.execute(
            "SELECT source_type, title, categories, summary, source_ref "
            "FROM worldview_docs WHERE norm_key = ? ORDER BY priority ASC LIMIT ?",
            (norm_q, limit),
        ).fetchall()
        rows.extend(exact)
        if len(rows) < limit:
            fts_rows = conn.execute(
                "SELECT d.source_type, d.title, d.categories, d.summary, d.source_ref "
                "FROM worldview_fts f JOIN worldview_docs d ON d.id = f.rowid "
                "WHERE worldview_fts MATCH ? ORDER BY d.priority ASC, bm25(worldview_fts) ASC LIMIT ?",
                (fts_query, limit * 2),
            ).fetchall()
            seen = {(r[0], r[1]) for r in rows}
            for r in fts_rows:
                if (r[0], r[1]) not in seen:
                    rows.append(r)
                    seen.add((r[0], r[1]))
                if len(rows) >= limit:
                    break

    formatted = [
        {
            "source_type": r[0],
            "title": r[1][:100],
            "categories": r[2][:120],
            "summary": r[3][:240],
            "source_ref": r[4],
        }
        for r in rows[:limit]
    ]
    return _cap_json_items(formatted, "results", {"query": query, "count": len(formatted)})


def get_editorial_corpus_article(title: str, root: Path | None = None) -> dict[str, Any]:
    """Retrieve a single editorial_corpus article summary and metadata by normalized title."""
    db_path = _eloq_root(root) / "worldview" / "archive" / "editorial_corpus_worldview_fts.sqlite3"
    norm_q = normalize_headword_key(title)
    with contextlib.closing(sqlite3.connect(db_path)) as conn:
        row = conn.execute(
            "SELECT source_type, title, categories, summary, source_ref "
            "FROM worldview_docs WHERE source_type = 'editorial_corpus_article' AND norm_key = ? LIMIT 1",
            (norm_q,),
        ).fetchone()
    if row is None:
        return {"found": False, "title": title}
    return {
        "found": True,
        "source_type": row[0],
        "title": row[1],
        "categories": row[2],
        "summary": row[3],
        "source_ref": row[4],
    }


def query_canon(pillar: str, query: str, top_k: int = 3, root: Path | None = None) -> dict[str, Any]:
    """Search archived editing, logic, or worldview manuals via TQR HybridBM25VectorRetriever."""
    if pillar not in ("editing", "logic", "worldview"):
        raise ValueError(f"Unknown pillar: {pillar!r}")
    arch_dir = _eloq_root(root) / pillar / "archive"
    if HybridBM25VectorRetriever is None:
        raise RuntimeError("tqr.harness.stair_crag.HybridBM25VectorRetriever is required for query_canon")
    retriever = HybridBM25VectorRetriever()
    documents: dict[str, str] = {}
    q_tokens = [t.lower() for t in _WORD_RE.findall(query) if len(t) >= 3]
    for md_file in sorted(arch_dir.glob("*.md")):
        raw = md_file.read_text(encoding="utf-8", errors="replace")
        for idx in range(0, min(len(raw), 60_000), 1200):
            slice_text = raw[idx : idx + 1200].strip()
            if len(slice_text) < 40:
                continue
            low = slice_text.lower()
            if q_tokens and not any(tok in low for tok in q_tokens):
                continue
            documents[f"{md_file.name}#{idx}"] = slice_text
            if len(documents) >= 80:
                break
        if len(documents) >= 80:
            break
    hits = retriever.search(query, documents, top_k=top_k)
    formatted = [
        {
            "doc_id": h["doc_id"],
            "score": round(float(h.get("rrf_score", h.get("score", 0.0))), 4),
            "excerpt": str(h.get("text", documents.get(h["doc_id"], "")))[:280],
        }
        for h in hits
    ]
    return _cap_json_items(formatted, "hits", {"pillar": pillar, "query": query})


def _check_mece_headings(text: str) -> list[str]:
    levels = [len(m.group(1)) for m in _HEADING_RE.finditer(text)]
    if len(levels) < 2:
        return []
    issues: list[str] = []
    idx = 0
    while idx < len(levels):
        parent_lvl = levels[idx]
        child_count = 0
        j = idx + 1
        while j < len(levels) and levels[j] > parent_lvl:
            if levels[j] == parent_lvl + 1:
                child_count += 1
            j += 1
        if child_count == 1:
            issues.append(f"logic_mece_orphan_subheading: level-{parent_lvl} heading has only 1 subheading")
            break
        idx += 1
    return issues


def audit_draft(
    text: str,
    *,
    target: str = "article",
    mode: str = "edit",
    language: str = "auto",
) -> EloquenceAuditReport:
    """Audit a draft for target rules, editing/orthography defects, and formal logic invariants."""
    if mode not in ("write", "edit", "proofread", "review"):
        raise ValueError(f"Unsupported mode: {mode!r}")
    resolved_target = resolve_target_slug(target)
    if resolved_target not in TARGET_PROFILES:
        raise ValueError(f"Unknown target: {target!r}")

    issues: list[str] = []
    clean = text.strip()
    lowered = clean.lower()

    # 1. Target-level & publishing-craft checks
    if mode in ("write", "edit", "review"):
        t_rep = evaluate_target_draft(clean, target=resolved_target, language=language)
        issues.extend(t_rep.violations)

    # 2. Gate 0 safety check
    is_violation, failure_desc = check_gate_0_invariants(clean)
    if is_violation:
        issues.append(f"gate0_violation:{failure_desc}")

    # 3. Editing & Proofreading checks (calques, pleonasms, straight Cyrillic quotes, >50w sentences)
    for calque in _UK_CALQUES:
        if calque in lowered:
            issues.append(f"editing_uk_calque:{calque}")
    for pleo in _UK_PLEONASMS:
        if pleo in lowered:
            issues.append(f"editing_uk_pleonasm:{pleo}")
    if _CYR_STRAIGHT_QUOTE_RE.search(clean):
        issues.append("proofread_straight_quotes_around_cyrillic: use [ ]")

    no_code = re.sub(r"```[\s\S]*?```", " ", clean)
    for sent in _SENTENCE_SPLIT_RE.split(no_code):
        if len(_WORD_RE.findall(sent)) > 50:
            issues.append("editing_sentence_exceeds_50_words")
            break

    # 4. Formal Logic checks (MECE division & Sufficient Reason)
    if mode in ("write", "edit", "review"):
        issues.extend(_check_mece_headings(clean))
        for hw in _HANDWAVE_PHRASES:
            if hw in lowered:
                issues.append(f"logic_sufficient_reason_handwave:{hw}")

    words = _WORD_RE.findall(clean)
    return EloquenceAuditReport(
        target=resolved_target,
        mode=mode,
        passed=len(issues) == 0,
        word_count=len(words),
        char_count=len(clean),
        issues=tuple(issues),
        attestation=create_quipu_attestation(clean, signer=f"eloquence.{mode}"),
    )


def verify_all(root: Path | None = None) -> dict[str, Any]:
    """Verify worldview, editing, and logic archives, FTS5 DB, and distilled OKF guides."""
    eloq = _eloq_root(root)
    issues: list[str] = []

    wv = eloq / "worldview"
    if not (wv / "archive" / "slovnyk_editorial_corpus" / "SLOVNYK editorial_corpus.md").is_file():
        issues.append("missing_slovnyk_editorial_corpus")
    regs = list((wv / "archive" / "registers").glob("*.md"))
    if len(regs) != 26:
        issues.append(f"expected_26_registers_got_{len(regs)}")
    if not (wv / "archive" / "editorial_corpus_corpus_xml").is_symlink():
        issues.append("missing_editorial_corpus_corpus_xml_symlink")
    db_path = wv / "archive" / "editorial_corpus_worldview_fts.sqlite3"
    if not db_path.is_file():
        issues.append("missing_editorial_corpus_worldview_fts_sqlite3")

    ed_mds = list((eloq / "editing" / "archive").glob("*.md"))
    if len(ed_mds) < 30:
        issues.append(f"expected_ge_30_editing_mds_got_{len(ed_mds)}")
    lg_mds = list((eloq / "logic" / "archive").glob("*.md"))
    if len(lg_mds) != 20:
        issues.append(f"expected_20_logic_mds_got_{len(lg_mds)}")

    required_guides = (
        wv / "README.md",
        wv / "_index.md",
        wv / "universal_worldview_and_fact_grounding.md",
        wv / "registers_and_corpus_taxonomy.md",
        eloq / "editing" / "README.md",
        eloq / "editing" / "_index.md",
        eloq / "editing" / "universal_editing_proofreading_and_review.md",
        eloq / "editing" / "target_adaptive_editing_matrix.md",
        eloq / "editing" / "editorial_audit_and_review_templates.md",
        eloq / "logic" / "README.md",
        eloq / "logic" / "_index.md",
        eloq / "logic" / "laws_of_logic_and_exposition.md",
        eloq / "logic" / "logical_fallacies_and_proof_audit.md",
    )
    for g in required_guides:
        if not g.is_file():
            issues.append(f"missing_guide:{g.relative_to(eloq)}")

    return {
        "passed": len(issues) == 0,
        "registers": len(regs),
        "editing_archive_mds": len(ed_mds),
        "logic_archive_mds": len(lg_mds),
        "issues": issues,
    }


_HISTORICAL_STATUSES: frozenset[str] = frozenset({"historical_reference", "historical_superseded"})
_DOMAIN_SEP_RE = re.compile(r"[,;|]+")


def _library_db_path(root: Path | None = None) -> Path:
    return ((root / "var" / "indexes") if root else tqr_indexes_dir()) / "eloquence_library_fts.db"


def _library_json_path(root: Path | None = None) -> Path:
    return _eloq_root(root) / "library" / "ELOQUENCE_LIBRARY_INDEX.json"


def _normalize_facet_str(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, tuple, set)):
        return ", ".join(str(item).strip() for item in value if str(item).strip())
    return str(value).strip()


def _matches_domain(primary_domain: str, secondary_domains: str, target_domain: str) -> bool:
    if not target_domain:
        return True
    needle = target_domain.strip().casefold()
    if primary_domain.strip().casefold() == needle:
        return True
    parts = [p.strip().casefold() for p in _DOMAIN_SEP_RE.split(secondary_domains) if p.strip()]
    return needle in parts


def _load_library_index_records(json_path: Path) -> list[dict[str, Any]]:
    raw = json.loads(json_path.read_text(encoding="utf-8"))
    if isinstance(raw, list):
        return [item for item in raw if isinstance(item, dict)]
    if isinstance(raw, dict):
        for key in ("documents", "items", "entries", "records", "books"):
            val = raw.get(key)
            if isinstance(val, list):
                return [item for item in val if isinstance(item, dict)]
    return []


def _format_fts_query(query: str) -> str:
    tokens = [t for t in _WORD_RE.findall(query) if len(t) >= 2]
    if not tokens:
        cleaned = query.strip().replace('"', "")
        return f'"{cleaned}"' if cleaned else ""
    return " ".join(f'"{tok}"' for tok in tokens[:8])


_ALLOWED_LIBRARY_TABLES: frozenset[str] = frozenset({"eloquence_docs_meta", "eloquence_docs_fts"})
_ALLOWED_META_COLS: tuple[str, ...] = (
    "doc_id",
    "title",
    "author",
    "category_id",
    "primary_domain",
    "secondary_domains",
    "rhetorical_canon",
    "target_surfaces",
    "language",
    "freshness_status",
    "source_collection",
    "user_hearts",
    "word_count",
    "superseded_by",
)
_FACET_SQL_QUERIES: dict[tuple[str, str], str] = {
    (tbl, col): (
        f"SELECT COALESCE({col}, ''), COUNT(*) FROM {tbl} "
        f"GROUP BY COALESCE({col}, '') ORDER BY COUNT(*) DESC"
    )
    for tbl in ("eloquence_docs_meta", "eloquence_docs_fts")
    for col in ("source_collection", "category_id", "primary_domain", "rhetorical_canon", "language", "freshness_status")
}


def _table_columns(conn: sqlite3.Connection, table_name: str) -> set[str]:
    if table_name == "eloquence_docs_meta":
        rows = conn.execute("PRAGMA table_info(eloquence_docs_meta)").fetchall()
    elif table_name == "eloquence_docs_fts":
        rows = conn.execute("PRAGMA table_info(eloquence_docs_fts)").fetchall()
    else:
        raise ValueError(f"Unsupported library table: {table_name!r}")
    return {str(r[1]) for r in rows}


def search_library(
    *,
    query: str = "",
    domain: str = "",
    category: str = "",
    canon: str = "",
    limit: int = 10,
    include_historical: bool = False,
    root: Path | None = None,
) -> dict[str, Any]:
    """Query the 7-facet Eloquence Library FTS5 DB with graceful fallback to ELOQUENCE_LIBRARY_INDEX.json."""
    bounded_limit = max(1, min(limit, 100))
    db_path = _library_db_path(root)
    json_path = _library_json_path(root)

    if db_path.is_file() and db_path.stat().st_size > 0:
        return _search_library_sqlite(
            db_path,
            query=query,
            domain=domain,
            category=category,
            canon=canon,
            limit=bounded_limit,
            include_historical=include_historical,
        )

    if json_path.is_file():
        return _search_library_json(
            json_path,
            query=query,
            domain=domain,
            category=category,
            canon=canon,
            limit=bounded_limit,
            include_historical=include_historical,
        )

    return {
        "passed": True,
        "backend": "unavailable",
        "query": query,
        "filters": {
            "domain": domain,
            "category": category,
            "canon": canon,
            "include_historical": include_historical,
        },
        "count": 0,
        "results": [],
        "note": f"Neither {db_path} nor {json_path} exists yet; run the library corpus builder first.",
    }


def _search_library_sqlite(
    db_path: Path,
    *,
    query: str,
    domain: str,
    category: str,
    canon: str,
    limit: int,
    include_historical: bool,
) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    db_uri = f"file:{db_path.resolve()}?mode=ro"
    with contextlib.closing(sqlite3.connect(db_uri, uri=True, timeout=5.0)) as conn:
        conn.row_factory = sqlite3.Row
        tables = {
            str(r[0])
            for r in conn.execute("SELECT name FROM sqlite_master WHERE type IN ('table', 'view')").fetchall()
        }
        has_fts = "eloquence_docs_fts" in tables
        has_meta = "eloquence_docs_meta" in tables
        if not has_fts and not has_meta:
            return {
                "passed": True,
                "backend": "sqlite_empty",
                "query": query,
                "count": 0,
                "results": [],
            }

        fts_expr = _format_fts_query(query) if query.strip() else ""
        clauses: list[str] = []
        params: list[Any] = []

        if not include_historical:
            clauses.append("LOWER(COALESCE(freshness_status, '')) NOT IN (?, ?)")
            params.extend(["historical_reference", "historical_superseded"])
        if domain.strip():
            d_low = domain.strip().lower()
            clauses.append("(LOWER(COALESCE(primary_domain, '')) = ? OR LOWER(COALESCE(secondary_domains, '')) LIKE ?)")
            params.extend([d_low, f"%{d_low}%"])
        if category.strip():
            clauses.append("UPPER(COALESCE(category_id, '')) = ?")
            params.append(category.strip().upper())
        if canon.strip():
            clauses.append("LOWER(COALESCE(rhetorical_canon, '')) LIKE ?")
            params.append(f"%{canon.strip().lower()}%")

        if fts_expr and has_fts:
            where_parts = ["eloquence_docs_fts MATCH ?", *clauses]
            sql_params: list[Any] = [fts_expr, *params, limit]
            sql = (
                "SELECT doc_id, title, author, category_id, primary_domain, secondary_domains, "
                "rhetorical_canon, target_surfaces, language, freshness_status, "
                "snippet(eloquence_docs_fts, 10, '[', ']', '...', 18) AS snippet, "
                "bm25(eloquence_docs_fts) AS rank "
                "FROM eloquence_docs_fts "
                f"WHERE {' AND '.join(where_parts)} "
                "ORDER BY rank ASC LIMIT ?"
            )
            rows = conn.execute(sql, sql_params).fetchall()
        else:
            source_table = "eloquence_docs_meta" if has_meta else "eloquence_docs_fts"
            cols = _table_columns(conn, source_table)
            select_cols = [c for c in _ALLOWED_META_COLS if c in cols]
            where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
            sql = f"SELECT {', '.join(select_cols)} FROM {source_table} {where_sql} ORDER BY title ASC LIMIT ?"
            rows = conn.execute(sql, [*params, limit]).fetchall()

        for row in rows:
            item = {k: row[k] for k in row}
            if "rank" in item and item["rank"] is not None:
                item["rank"] = round(float(item["rank"]), 4)
            results.append(item)

    return {
        "passed": True,
        "backend": "sqlite_fts5",
        "db_path": str(db_path),
        "query": query,
        "filters": {
            "domain": domain,
            "category": category,
            "canon": canon,
            "include_historical": include_historical,
        },
        "count": len(results),
        "results": results,
    }


def _search_library_json(
    json_path: Path,
    *,
    query: str,
    domain: str,
    category: str,
    canon: str,
    limit: int,
    include_historical: bool,
) -> dict[str, Any]:
    records = _load_library_index_records(json_path)
    q_tokens = [t.casefold() for t in _WORD_RE.findall(query) if len(t) >= 2]
    scored: list[tuple[int, dict[str, Any]]] = []

    for rec in records:
        freshness = _normalize_facet_str(rec.get("freshness_status", "active_modern")).casefold()
        if not include_historical and freshness in _HISTORICAL_STATUSES:
            continue
        p_dom = _normalize_facet_str(rec.get("primary_domain"))
        s_dom = _normalize_facet_str(rec.get("secondary_domains"))
        if not _matches_domain(p_dom, s_dom, domain):
            continue
        cat = _normalize_facet_str(rec.get("category_id"))
        if category.strip() and cat.upper() != category.strip().upper():
            continue
        r_canon = _normalize_facet_str(rec.get("rhetorical_canon"))
        if canon.strip() and canon.strip().casefold() not in r_canon.casefold():
            continue

        haystack = " ".join(
            [
                _normalize_facet_str(rec.get("title")),
                _normalize_facet_str(rec.get("author")),
                cat,
                p_dom,
                s_dom,
                r_canon,
                _normalize_facet_str(rec.get("target_surfaces")),
                _normalize_facet_str(rec.get("summary")),
            ]
        ).casefold()
        score = 0
        if q_tokens:
            score = sum(1 for tok in q_tokens if tok in haystack)
            if score == 0:
                continue
        scored.append((score, rec))

    scored.sort(key=lambda pair: (-pair[0], _normalize_facet_str(pair[1].get("title")).casefold()))
    results = [
        {
            "doc_id": _normalize_facet_str(rec.get("doc_id")),
            "title": _normalize_facet_str(rec.get("title")),
            "author": _normalize_facet_str(rec.get("author")),
            "category_id": _normalize_facet_str(rec.get("category_id")),
            "primary_domain": _normalize_facet_str(rec.get("primary_domain")),
            "secondary_domains": _normalize_facet_str(rec.get("secondary_domains")),
            "rhetorical_canon": _normalize_facet_str(rec.get("rhetorical_canon")),
            "target_surfaces": _normalize_facet_str(rec.get("target_surfaces")),
            "language": _normalize_facet_str(rec.get("language")),
            "freshness_status": _normalize_facet_str(rec.get("freshness_status")),
            "score": sc,
        }
        for sc, rec in scored[:limit]
    ]
    return {
        "passed": True,
        "backend": "json_fallback",
        "index_path": str(json_path),
        "query": query,
        "filters": {
            "domain": domain,
            "category": category,
            "canon": canon,
            "include_historical": include_historical,
        },
        "count": len(results),
        "results": results,
    }


def list_facets(root: Path | None = None) -> dict[str, Any]:
    """Return facet distributions across the 7-facet Eloquence Library (SQLite FTS5 or JSON fallback)."""
    db_path = _library_db_path(root)
    json_path = _library_json_path(root)
    facet_fields: tuple[str, ...] = (
        "source_collection",
        "category_id",
        "primary_domain",
        "rhetorical_canon",
        "language",
        "freshness_status",
    )

    if db_path.is_file() and db_path.stat().st_size > 0:
        facets: dict[str, dict[str, int]] = {}
        total_docs = 0
        db_uri = f"file:{db_path.resolve()}?mode=ro"
        with contextlib.closing(sqlite3.connect(db_uri, uri=True, timeout=5.0)) as conn:
            tables = {
                str(r[0])
                for r in conn.execute("SELECT name FROM sqlite_master WHERE type IN ('table', 'view')").fetchall()
            }
            source_table = "eloquence_docs_meta" if "eloquence_docs_meta" in tables else "eloquence_docs_fts"
            if source_table in _ALLOWED_LIBRARY_TABLES and source_table in tables:
                cols = _table_columns(conn, source_table)
                count_sql = (
                    "SELECT COUNT(*) FROM eloquence_docs_meta"
                    if source_table == "eloquence_docs_meta"
                    else "SELECT COUNT(*) FROM eloquence_docs_fts"
                )
                total_row = conn.execute(count_sql).fetchone()
                total_docs = int(total_row[0]) if total_row is not None else 0
                for field in facet_fields:
                    if field not in cols:
                        continue
                    rows = conn.execute(_FACET_SQL_QUERIES[(source_table, field)]).fetchall()
                    facets[field] = {str(k): int(v) for k, v in rows if str(k)}
        return {
            "passed": True,
            "backend": "sqlite_fts5",
            "db_path": str(db_path),
            "total_docs": total_docs,
            "facets": facets,
        }

    if json_path.is_file():
        records = _load_library_index_records(json_path)
        facets = {}
        for field in facet_fields:
            counts: dict[str, int] = {}
            for rec in records:
                val = _normalize_facet_str(rec.get(field))
                if val:
                    counts[val] = counts.get(val, 0) + 1
            if counts:
                facets[field] = dict(sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))
        return {
            "passed": True,
            "backend": "json_fallback",
            "index_path": str(json_path),
            "total_docs": len(records),
            "facets": facets,
        }

    return {
        "passed": True,
        "backend": "unavailable",
        "total_docs": 0,
        "facets": {},
        "note": f"Neither {db_path} nor {json_path} exists yet.",
    }


def _print_library_results(payload: dict[str, Any], *, as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return
    print(f"[{payload.get('backend', 'unknown')}] matches={payload.get('count', 0)} query={payload.get('query', '')!r}")
    for idx, item in enumerate(payload.get("results", []), 1):
        print(
            f"  {idx}. {item.get('title', '')} | {item.get('author', '')} "
            f"[{item.get('category_id', '')} | {item.get('primary_domain', '')} | {item.get('freshness_status', '')}]"
        )


def _print_facets(payload: dict[str, Any], *, as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return
    print(f"[{payload.get('backend', 'unknown')}] total_docs={payload.get('total_docs', 0)}")
    for facet_name, counts in payload.get("facets", {}).items():
        summary = ", ".join(f"{k}={v}" for k, v in list(counts.items())[:8])
        print(f"  {facet_name}: {summary}")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="TQR domain:eloquence worldview, editing & logic engine.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("sync-corpus", help="Copy editorial_corpus Slovnyk, registers, editing & logic corpora and build FTS5 index.")
    sub.add_parser("verify-all", help="Verify all archives, FTS5 DB, and distilled OKF guides.")

    p_wv = sub.add_parser("lookup-worldview", help="Query SLOVNYK editorial_corpus, TRH registers, and editorial_corpus_corpus_xml.")
    p_wv.add_argument("query")
    p_wv.add_argument("--limit", type=int, default=5)

    p_art = sub.add_parser("get-editorial_corpus-article", help="Fetch a editorial_corpus article summary by exact title.")
    p_art.add_argument("title")

    p_can = sub.add_parser("query-canon", help="Search editing or logic archive manuals.")
    p_can.add_argument("--pillar", required=True, choices=["editing", "logic", "worldview"])
    p_can.add_argument("--query", required=True)
    p_can.add_argument("--top-k", type=int, default=3)

    p_aud = sub.add_parser("audit-draft", help="Audit a draft for target rules, editing & logic.")
    p_aud.add_argument("--target", required=True)
    p_aud.add_argument("--mode", default="edit", choices=["write", "edit", "proofread", "review"])
    p_aud.add_argument("--file", type=Path, required=True)
    p_aud.add_argument("--language", default="auto", choices=["auto", "en", "uk"])

    p_lib = sub.add_parser(
        "search-library",
        help="Search the 7-facet Eloquence Library FTS5 index (with JSON fallback).",
    )
    p_lib.add_argument("--query", default="", help="Full-text query string.")
    p_lib.add_argument("--domain", default="", help="Filter by primary or secondary domain.")
    p_lib.add_argument("--category", default="", help="Filter by category ID (CAT-01..CAT-16).")
    p_lib.add_argument("--canon", default="", help="Filter by rhetorical canon.")
    p_lib.add_argument("--limit", type=int, default=10, help="Maximum number of matches to return.")
    p_lib.add_argument(
        "--include-historical",
        action="store_true",
        help="Include superseded historical_reference records.",
    )
    p_lib.add_argument("--json", action="store_true", dest="as_json", help="Emit machine-readable JSON.")

    p_fac = sub.add_parser(
        "list-facets",
        help="List facet distributions across the Eloquence Library index.",
    )
    p_fac.add_argument("--json", action="store_true", dest="as_json", help="Emit machine-readable JSON.")

    args = parser.parse_args(list(argv) if argv is not None else None)
    if args.cmd == "sync-corpus":
        print(json.dumps(sync_corpus(), indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "verify-all":
        res = verify_all()
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["passed"] else 1
    if args.cmd == "lookup-worldview":
        print(json.dumps(lookup_worldview(args.query, limit=args.limit), indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "get-editorial_corpus-article":
        print(json.dumps(get_editorial_corpus_article(args.title), indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "query-canon":
        print(json.dumps(query_canon(args.pillar, args.query, top_k=args.top_k), indent=2, ensure_ascii=False))
        return 0
    if args.cmd == "audit-draft":
        rep = audit_draft(
            args.file.read_text(encoding="utf-8"),
            target=args.target,
            mode=args.mode,
            language=args.language,
        )
        print(json.dumps({"target": rep.target, "mode": rep.mode, "passed": rep.passed, "issues": rep.issues}, indent=2, ensure_ascii=False))
        return 0 if rep.passed else 1
    if args.cmd == "search-library":
        lib_res = search_library(
            query=args.query,
            domain=args.domain,
            category=args.category,
            canon=args.canon,
            limit=args.limit,
            include_historical=args.include_historical,
        )
        _print_library_results(lib_res, as_json=args.as_json)
        return 0
    if args.cmd == "list-facets":
        fac_res = list_facets()
        _print_facets(fac_res, as_json=args.as_json)
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
