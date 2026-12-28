"""Deterministically sync cross-domain Dual-Ledger catalogs from the Eloquence corpus."""
from __future__ import annotations

import argparse
import contextlib
import json
import sqlite3
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

DEFAULT_INDEX_JSON = Path("${TQR_PACKS_ROOT}/eloquence/library/ELOQUENCE_LIBRARY_INDEX.json")
DEFAULT_FTS_DB = Path("~/.local/share/tqr/indexes/eloquence_library_fts.db")
DEFAULT_AI_ROOT = Path("~/.config/tqr")
GENERATED_AT = "2026-12-15T10:50:00Z"
STALE_AFTER = "2027-06-15"


@dataclass(frozen=True)
class DomainCatalogSpec:
    """Target specification for a cross-domain Dual-Ledger catalog."""

    domain: str
    rel_catalog_path: str
    symlink_name: str
    title: str
    description: str
    tags: tuple[str, ...]
    standard_ref: str
    scope_note: str


DOMAIN_SPECS: tuple[DomainCatalogSpec, ...] = (
    DomainCatalogSpec(
        domain="linguistics",
        rel_catalog_path="domains/linguistics/library/LINGUISTICS_TEXTOLOGY_AND_SEMIOTICS_CATALOG.md",
        symlink_name="eloquence_linguistics_converted_md",
        title="Linguistics, Textology & Semiotics Corpus -- Dual-Ledger Catalog",
        description=(
            "Cross-domain linguistics subset from the unified Eloquence library covering "
            "Meaning-Text Theory, critical textology, forensic linguistics, semiotics, and stylistics."
        ),
        tags=("tqr", "linguistics", "eloquence", "textology", "semiotics", "dual-ledger", "okf"),
        standard_ref="../ccm/standards/melchuk_meaning_text_and_forensic_linguistics.md",
        scope_note="Melchuk MTT, Reiser textology, Baranov forensic semantics, stylistics, and semiotics.",
    ),
    DomainCatalogSpec(
        domain="ideation",
        rel_catalog_path="domains/ideation/library/STORYTELLING_DRAMATURGY_AND_WORLDBUILDING_CATALOG.md",
        symlink_name="storytelling_dramaturgy_converted_md",
        title="Storytelling, Dramaturgy & Worldbuilding Corpus -- Dual-Ledger Catalog",
        description=(
            "Cross-domain ideation subset from the unified Eloquence library covering "
            "dramaturgy, value-charge scene architecture, character objectives, and worldbuilding."
        ),
        tags=("tqr", "ideation", "eloquence", "dramaturgy", "storytelling", "dual-ledger", "okf"),
        standard_ref="../ccm/standards/dramaturgy_conflict_and_narrative_worldbuilding.md",
        scope_note="McKee story architecture, Chubbuck conflict steps, Snyder beats, and ideation_core trade-off synthesis.",
    ),
    DomainCatalogSpec(
        domain="decision_making",
        rel_catalog_path="domains/decision_making/library/ARGUMENTATION_ERISTICS_AND_FORENSIC_RHETORIC_CATALOG.md",
        symlink_name="argumentation_eristics_converted_md",
        title="Argumentation, Eristics & Forensic Rhetoric Corpus -- Dual-Ledger Catalog",
        description=(
            "Cross-domain decision_making subset from the unified Eloquence library covering "
            "eristic defense, dispute theory, Walton schemes, KPA, and forensic rhetoric."
        ),
        tags=("tqr", "decision_making", "eloquence", "eristics", "argumentation", "dual-ledger", "okf"),
        standard_ref="../ccm/standards/eristic_defense_and_computational_argument_mining.md",
        scope_note="Schopenhauer 38 stratagems, Povarnin dispute defense, Walton schemes, and KPA/ArgBench.",
    ),
    DomainCatalogSpec(
        domain="enterprise",
        rel_catalog_path="domains/enterprise/library/EXECUTIVE_COMMUNICATION_AND_PERSUASION_CATALOG.md",
        symlink_name="executive_communication_converted_md",
        title="Executive Communication & Persuasion Corpus -- Dual-Ledger Catalog",
        description=(
            "Cross-domain enterprise subset from the unified Eloquence library covering "
            "plain-legal contracting, executive narrative memos, Sparkline pitches, PR, and VoC/KPA."
        ),
        tags=("tqr", "enterprise", "eloquence", "communication", "persuasion", "dual-ledger", "okf"),
        standard_ref="FORTUNE500_PRACTICES_AND_FRAMEWORKS_REGISTRY.md",
        scope_note="ISO 24495-2 plain-legal, Minto/Duarte Sparkline, Luhmann PR differentiation, KPA, and Stasis.",
    ),
)


@dataclass(frozen=True)
class DocEntry:
    """Normalized document record from Eloquence index or FTS metadata."""

    doc_id: str
    title: str
    author: str
    year: int
    category_id: str
    primary_domain: str
    secondary_domains: tuple[str, ...]
    rhetorical_canon: str
    freshness_status: str
    language: str
    word_count: int
    format: str
    conversion_status: str
    rel_path: str
    md_path: str


def _parse_domains(raw: Any) -> tuple[str, ...]:
    """Parse secondary_domains from JSON list, JSON string, or comma-separated text."""
    if isinstance(raw, list):
        return tuple(str(x).strip() for x in raw if str(x).strip())
    if isinstance(raw, str):
        stripped = raw.strip()
        if not stripped:
            return ()
        if stripped.startswith("["):
            try:
                parsed = json.loads(stripped)
                if isinstance(parsed, list):
                    return tuple(str(x).strip() for x in parsed if str(x).strip())
            except json.JSONDecodeError:
                pass
        return tuple(part.strip() for part in stripped.split(",") if part.strip())
    return ()


def _to_doc_entry(row: dict[str, Any]) -> DocEntry:
    """Convert a JSON dict or SQLite row dict into a normalized DocEntry."""
    return DocEntry(
        doc_id=str(row.get("doc_id", "")),
        title=str(row.get("title", "")).strip() or str(row.get("doc_id", "Untitled")),
        author=str(row.get("author", "")).strip() or "Unknown",
        year=int(row.get("year") or 0),
        category_id=str(row.get("category_id", "")).strip() or "uncategorized",
        primary_domain=str(row.get("primary_domain", "")).strip() or "eloquence",
        secondary_domains=_parse_domains(row.get("secondary_domains")),
        rhetorical_canon=str(row.get("rhetorical_canon", "")).strip() or "inventio",
        freshness_status=str(row.get("freshness_status", "")).strip() or "active_modern",
        language=str(row.get("language", "")).strip() or "uk",
        word_count=int(row.get("word_count") or 0),
        format=str(row.get("format", "")).strip() or "md",
        conversion_status=str(row.get("conversion_status", "")).strip() or "converted",
        rel_path=str(row.get("rel_path", "")).strip(),
        md_path=str(row.get("md_path", "")).strip(),
    )


def load_documents(index_json: Path, fts_db: Path) -> tuple[list[DocEntry], str]:
    """Load documents from ELOQUENCE_LIBRARY_INDEX.json or eloquence_library_fts.db."""
    if index_json.is_file():
        data = json.loads(index_json.read_text(encoding="utf-8"))
        raw_docs = data.get("documents", [])
        if isinstance(raw_docs, list):
            return [_to_doc_entry(d) for d in raw_docs if isinstance(d, dict)], f"json:{index_json.name}"

    if fts_db.is_file():
        with contextlib.closing(sqlite3.connect(str(fts_db))) as conn:
            conn.row_factory = sqlite3.Row
            cur = conn.execute("SELECT * FROM eloquence_docs_meta")
            rows = [dict(r) for r in cur.fetchall()]
            return [_to_doc_entry(r) for r in rows], f"sqlite:{fts_db.name}"

    return [], "placeholder:corpus_index_pending"


def filter_for_domain(docs: list[DocEntry], domain: str) -> list[DocEntry]:
    """Filter documents whose primary_domain or secondary_domains match `domain`."""
    matched = [
        d for d in docs if d.primary_domain == domain or domain in d.secondary_domains
    ]
    return sorted(matched, key=lambda d: (d.title.casefold(), d.doc_id))


def _md_link(doc: DocEntry, symlink_name: str) -> str:
    """Build a safe local markdown link targeting the domain's converted_md symlink."""
    filename = Path(doc.md_path).name if doc.md_path else f"{doc.doc_id}.md"
    label = f"{doc.author} -- {doc.title}" if doc.author != "Unknown" else doc.title
    safe_label = label.replace("[", "(").replace("]", ")")
    return f"[{safe_label}]({symlink_name}/{filename})"


def render_catalog(spec: DomainCatalogSpec, docs: list[DocEntry], source_tag: str) -> str:
    """Render a deterministic OKF v0.3 Dual-Ledger markdown catalog."""
    tags_yaml = ", ".join(spec.tags)
    total_words = sum(d.word_count for d in docs)
    cat_groups: dict[str, list[DocEntry]] = defaultdict(list)
    freshness_counts: Counter[str] = Counter()
    lang_counts: Counter[str] = Counter()

    for doc in docs:
        cat_groups[doc.category_id].append(doc)
        freshness_counts[doc.freshness_status] += 1
        lang_counts[doc.language] += 1

    lines: list[str] = [
        "---",
        "type: Reference",
        f'title: "{spec.title} ({len(docs)} Documents)"',
        f'description: "{spec.description}"',
        f"tags: [{tags_yaml}]",
        "status: stable",
        f'generated: {{ by: "tqr:sync_cross_domain_catalogs", at: "{GENERATED_AT}" }}',
        "verified: []",
        f'stale_after: "{STALE_AFTER}"',
        "x-tqr-ccm-layer: materials",
        "x-tqr-memory-class: semantic",
        "---",
        "",
        f"# {spec.title} ({len(docs)} Documents)",
        "",
        f"> **Domain:** `domain:{spec.domain}` . **Source Mode:** `{source_tag}`  ",
        f"> **Indexed Documents:** `{len(docs)}` . **Total Words:** `{total_words:,}`  ",
        f"> **Converted Corpus Link:** `{spec.symlink_name}` . **Normative Reference:** [`{Path(spec.standard_ref).name}`]({spec.standard_ref})  ",
        f"> **Scope:** {spec.scope_note}",
        "",
        "---",
        "",
        "## Part A -- Grouped Thematic & Provenance Summary",
        "",
    ]

    if docs:
        lines.extend([
            "| # | Category (`category_id`) | Docs | Words | Primary Canons |",
            "| :---: | :--- | :---: | ---: | :--- |",
        ])
        for idx, cat in enumerate(sorted(cat_groups.keys()), start=1):
            group = cat_groups[cat]
            words = sum(d.word_count for d in group)
            canons = ", ".join(sorted({d.rhetorical_canon for d in group}))
            lines.append(f"| {idx} | `{cat}` | {len(group)} | {words:,} | `{canons}` |")

        lines.extend([
            "",
            "### Freshness & Language Distribution",
            "",
            "| Dimension | Breakdown |",
            "| :--- | :--- |",
            f"| **Freshness** | {', '.join(f'`{k}`: {v}' for k, v in sorted(freshness_counts.items()))} |",
            f"| **Languages** | {', '.join(f'`{k}`: {v}' for k, v in sorted(lang_counts.items()))} |",
        ])
    else:
        lines.extend([
            "> [!NOTE]",
            "> **Corpus Index Pending:** `ELOQUENCE_LIBRARY_INDEX.json` and `eloquence_library_fts.db` are currently building or not yet present in this workspace. Re-run `python3 domains/eloquence/scripts/sync_cross_domain_catalogs.py` after corpus conversion completes to populate all records deterministically.",
            "",
            "| # | Category (`category_id`) | Docs | Words | Status |",
            "| :---: | :--- | :---: | ---: | :--- |",
            f"| 1 | `{spec.domain}_pending` | 0 | 0 | `awaiting_index` |",
        ])

    lines.extend([
        "",
        "---",
        "",
        "## Part B -- Full Untruncated Alphabetical Register (A-Z / A-Ya)",
        "",
    ])

    if docs:
        for idx, doc in enumerate(docs, start=1):
            link = _md_link(doc, spec.symlink_name)
            sec = ", ".join(doc.secondary_domains) if doc.secondary_domains else "none"
            lines.append(
                f"{idx}. {link} -- `{doc.format}`, `{doc.word_count:,}` words, "
                f"`{doc.language}`, `{doc.freshness_status}`, primary: `{doc.primary_domain}`, "
                f"secondary: `{sec}` (`{doc.conversion_status}`)"
            )
    else:
        lines.append("1. *No documents indexed yet (`awaiting_index`).*")

    lines.append("")
    return "\n".join(lines)


def sync_all(
    ai_root: Path = DEFAULT_AI_ROOT,
    index_json: Path = DEFAULT_INDEX_JSON,
    fts_db: Path = DEFAULT_FTS_DB,
) -> dict[str, int]:
    """Generate all four cross-domain Dual-Ledger catalogs and return doc counts."""
    docs, source_tag = load_documents(index_json=index_json, fts_db=fts_db)
    counts: dict[str, int] = {}
    for spec in DOMAIN_SPECS:
        matched = filter_for_domain(docs, spec.domain)
        out_path = ai_root / spec.rel_catalog_path
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(render_catalog(spec, matched, source_tag), encoding="utf-8")
        counts[spec.domain] = len(matched)
    return counts


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for syncing cross-domain Eloquence catalogs."""
    parser = argparse.ArgumentParser(description="Sync cross-domain Dual-Ledger catalogs.")
    parser.add_argument("--ai-root", type=Path, default=DEFAULT_AI_ROOT)
    parser.add_argument("--index-json", type=Path, default=DEFAULT_INDEX_JSON)
    parser.add_argument("--fts-db", type=Path, default=DEFAULT_FTS_DB)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    counts = sync_all(ai_root=args.ai_root, index_json=args.index_json, fts_db=args.fts_db)
    if args.json:
        print(json.dumps({"status": "OK", "counts": counts}, indent=2))
    else:
        summary = ", ".join(f"{k}={v}" for k, v in counts.items())
        print(f"[sync_cross_domain_catalogs] status=OK {summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
