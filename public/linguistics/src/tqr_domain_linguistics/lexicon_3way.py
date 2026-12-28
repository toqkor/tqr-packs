"""Clean-room 3-Way Federated Technical Lexicon Engine (AI, IT-Sec, CS-SE) with RO XDG FTS5/JSON and BM25+prefix scoring."""

from __future__ import annotations

import contextlib
import json
import math
import os
import re
import sqlite3
import unicodedata
from collections import Counter
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import quote

MAX_DOSSIER_CHARS = 8000
_CYRILLIC_RE = re.compile(r"[\u0400-\u04FF]")
_TYPOGRAPHIC_ASCII_MAP = str.maketrans(
    {
        "\u2013": "-",
        "\u2014": "-",
        "\u2212": "-",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2026": "...",
        "\u2192": "->",
        "\u2190": "<-",
        "\u2194": "<->",
        "\u2264": "<=",
        "\u2265": ">=",
        "\u2260": "!=",
        "\u00d7": "x",
        "\u00a0": " ",
    }
)


def _quote_ident(ident: str) -> str:
    return '"' + ident.replace('"', '""') + '"'


def _ro_immutable_uri(db_path: Path) -> str:
    encoded = quote(str(db_path.resolve()), safe="/:")
    return f"file:{encoded}?mode=ro&immutable=1"


def _to_clean_english_ascii(text: str) -> str:
    if not text:
        return ""
    scrubbed = re.sub(r"\s*\([^)]*[\u0400-\u04FF][^)]*\)", "", text)
    scrubbed = _CYRILLIC_RE.sub("", scrubbed)
    mapped = scrubbed.translate(_TYPOGRAPHIC_ASCII_MAP)
    if mapped.isascii():
        return re.sub(r"\s+", " ", mapped).strip(" -;:,")
    nfkd = unicodedata.normalize("NFKD", mapped)
    cleaned = nfkd.encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", cleaned).strip(" -;:,")


def _resolve_default_lexicon_json(xdg_data: Path, corpus_name: str) -> Path:
    candidates = (
        xdg_data / "tqr" / "references" / f"{corpus_name}_lexicon" / "lexicon.json",
        xdg_data / "tqr" / "lexicons" / f"{corpus_name}_lexicon.json",
        xdg_data
        / "tqr"
        / "vaults"
        / "coding-codegraph-vault"
        / "lexicons"
        / f"{corpus_name}_lexicon"
        / "lexicon.json",
    )
    for cand in candidates:
        if cand.is_file():
            return cand
    return candidates[0]


_NON_ALNUM_WS_RE = re.compile(r"[^a-z0-9\s\-_]+")
_MULTI_WS_RE = re.compile(r"\s+")
_TOKEN_SPLIT_RE = re.compile(r"[\s\-_]+")


def _normalize(text: str) -> str:
    nfkc = unicodedata.normalize("NFKC", text or "").lower().strip()
    cleaned = _NON_ALNUM_WS_RE.sub(" ", nfkc)
    return _MULTI_WS_RE.sub(" ", cleaned).strip()


def _tokenize(text: str) -> list[str]:
    return [t for t in _TOKEN_SPLIT_RE.split(_normalize(text)) if len(t) >= 2]


def _default_xdg_data_home() -> Path:
    raw = os.environ.get("XDG_DATA_HOME", "").strip()
    if raw:
        return Path(raw)
    return Path.home() / ".local" / "share"


@dataclass(frozen=True, slots=True)
class LexiconEntry:
    """Canonical ASCII-English technical lexicon record."""

    id: str
    headword: str
    corpus: str
    domain: str
    definition: str
    aliases: tuple[str, ...] = ()
    mechanism: str = ""
    disambiguation: str = ""
    pitfalls: tuple[str, ...] = ()
    related_terms: tuple[str, ...] = ()
    sources: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "headword": self.headword,
            "corpus": self.corpus,
            "domain": self.domain,
            "definition": self.definition,
            "aliases": list(self.aliases),
            "mechanism": self.mechanism,
            "disambiguation": self.disambiguation,
            "pitfalls": list(self.pitfalls),
            "related_terms": list(self.related_terms),
            "sources": list(self.sources),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any], *, default_corpus: str = "ai") -> LexiconEntry:
        headword = str(data.get("headword") or data.get("headword_en") or "").strip()
        definition = str(data.get("definition") or data.get("definition_en") or "").strip()
        return cls(
            id=str(data.get("id", "")).strip(),
            headword=headword,
            corpus=str(data.get("corpus", default_corpus)).strip() or default_corpus,
            domain=str(data.get("domain", "foundations")).strip() or "foundations",
            definition=definition,
            aliases=tuple(str(a).strip() for a in data.get("aliases", ()) if str(a).strip()),
            mechanism=str(data.get("mechanism", "")).strip(),
            disambiguation=str(data.get("disambiguation", "")).strip(),
            pitfalls=tuple(str(p).strip() for p in data.get("pitfalls", ()) if str(p).strip()),
            related_terms=tuple(str(r).strip() for r in data.get("related_terms", ()) if str(r).strip()),
            sources=tuple(str(s).strip() for s in data.get("sources", ()) if str(s).strip()),
        )


@dataclass(frozen=True, slots=True)
class TermDossier:
    """Structured technical terminology dossier returned by lexicon lookup."""

    query: str
    resolved: bool
    confidence_tier: str
    score: float
    corpus: str
    entry: LexiconEntry | None = None
    nearest_candidates: tuple[tuple[LexiconEntry, float, str], ...] = ()
    guidance: str = ""

    def render_markdown(self, max_chars: int = MAX_DOSSIER_CHARS) -> str:
        if not self.resolved or self.entry is None:
            lines = [
                f"## Term Dossier: `{self.query}` - `UNRESOLVED`",
                "",
                self.guidance or "Term not found in verified lexicon registry; abstaining.",
            ]
            if self.nearest_candidates:
                lines.append("")
                lines.append("### Nearest Candidates")
                for cand, score, reason in self.nearest_candidates[:5]:
                    lines.append(f"- **{cand.headword}** [`{cand.id}`, {cand.corpus}, {reason}, score={score:.2f}]")
            return "\n".join(lines)[:max_chars]

        e = self.entry
        lines = [
            f"## {e.headword}",
            f"- **ID:** `{e.id}` | **Corpus:** `{e.corpus}` | **Domain:** `{e.domain}` | **Confidence:** `{self.confidence_tier}`",
        ]
        if e.aliases:
            lines.append(f"- **Aliases:** {', '.join(e.aliases)}")
        lines.extend(["", "### Definition", e.definition])
        if e.mechanism:
            lines.extend(["", "### Mechanism", e.mechanism])
        if e.disambiguation:
            lines.extend(["", "### Disambiguation", e.disambiguation])
        if e.pitfalls:
            lines.extend(["", "### Pitfalls", *(f"- {p}" for p in e.pitfalls)])
        return "\n".join(lines)[:max_chars]

    def to_dict(self) -> dict[str, Any]:
        return {
            "query": self.query,
            "resolved": self.resolved,
            "confidence_tier": self.confidence_tier,
            "score": round(self.score, 4),
            "corpus": self.corpus,
            "entry": self.entry.to_dict() if self.entry is not None else None,
            "nearest_candidates": [
                {"entry": c.to_dict(), "score": round(s, 4), "reason": r}
                for c, s, r in self.nearest_candidates
            ],
            "guidance": self.guidance,
            "rendered_markdown": self.render_markdown(),
        }


_AI_SEEDS: tuple[LexiconEntry, ...] = (
    LexiconEntry(
        id="ai-bm25",
        headword="BM25",
        corpus="ai",
        domain="rag_memory",
        definition="Probabilistic bag-of-words ranking function with term-frequency saturation and length normalization.",
        aliases=("okapi-bm25", "best-matching-25"),
        mechanism="Weights inverse document frequency against saturated term frequency and document length.",
        disambiguation="Sparse lexical ranker distinct from dense cosine vector similarity.",
        pitfalls=("Fails on pure synonym mismatch without query expansion or hybrid dense retrieval.",),
        related_terms=("ai-rag", "ai-reciprocal-rank-fusion"),
        sources=("Robertson & Zaragoza 2009",),
    ),
    LexiconEntry(
        id="ai-rag",
        headword="Retrieval-Augmented Generation",
        corpus="ai",
        domain="rag_memory",
        definition="Architecture grounding language model generation in dynamically retrieved external evidence.",
        aliases=("rag", "grounded-generation"),
        mechanism="Retrieves top-k passages from an external index and injects them into bounded context.",
        disambiguation="Avoids baking mutable factual corpora into static model weights.",
        pitfalls=("Context stuffing without citation checks still permits unsupported claims.",),
        related_terms=("ai-bm25", "ai-abstention"),
        sources=("Lewis et al. 2020",),
    ),
    LexiconEntry(
        id="ai-abstention",
        headword="Epistemic Abstention",
        corpus="ai",
        domain="alignment_post_training",
        definition="Explicit refusal to emit an unverified claim when evidence falls below threshold.",
        aliases=("selective-abstention", "grounded-refusal"),
        mechanism="Gates output emission on source sufficiency and contradiction checks.",
        disambiguation="Distinct from safety policy refusal; triggered by insufficient evidence.",
        pitfalls=("Over-confident guessing on missing context degrades calibration.",),
        related_terms=("ai-rag",),
        sources=("NIST AI RMF 1.0",),
    ),
    LexiconEntry(
        id="ai-mcp",
        headword="Model Context Protocol",
        corpus="ai",
        domain="protocols_interop",
        definition="Open JSON-RPC protocol standardizing tool, resource, and prompt exchange for AI hosts.",
        aliases=("mcp",),
        mechanism="Separates host orchestration from stateless/stateful tool servers via typed schemas.",
        disambiguation="Tool-layer protocol rather than an agent-to-agent negotiation protocol.",
        pitfalls=("Oversized tool descriptions bloat host context budgets.",),
        related_terms=("ai-rag",),
        sources=("MCP Specification",),
    ),
)

_ITSEC_SEEDS: tuple[LexiconEntry, ...] = (
    LexiconEntry(
        id="itsec-cwe78",
        headword="OS Command Injection",
        corpus="it_sec",
        domain="appsec_devsecops",
        definition="Vulnerability where untrusted input alters an operating system command executed via a shell.",
        aliases=("cwe-78", "command-injection"),
        mechanism="Shell metacharacters break out of intended argument boundaries when shell=True is enabled.",
        disambiguation="Mitigated by passing explicit argv lists with shell=False.",
        pitfalls=("String interpolation into bash -c remains vulnerable even with naive quoting.",),
        related_terms=("itsec-zero-trust", "itsec-least-privilege"),
        sources=("MITRE CWE-78",),
    ),
    LexiconEntry(
        id="itsec-zero-trust",
        headword="Zero Trust Architecture",
        corpus="it_sec",
        domain="iam_zero_trust",
        definition="Security model requiring continuous explicit verification regardless of network location.",
        aliases=("zta", "zero-trust"),
        mechanism="Enforces per-request identity, device posture, and least-privilege policy decisions.",
        disambiguation="Replaces implicit perimeter trust with micro-segmented authorization.",
        pitfalls=("Deploying mTLS without short-lived credentials leaves static lateral-movement risk.",),
        related_terms=("itsec-least-privilege",),
        sources=("NIST SP 800-207",),
    ),
    LexiconEntry(
        id="itsec-least-privilege",
        headword="Principle of Least Privilege",
        corpus="it_sec",
        domain="iam_zero_trust",
        definition="Granting a subject only the minimum capabilities and duration required for its task.",
        aliases=("polp", "least-privilege"),
        mechanism="Restricts filesystem, network, and token scopes to explicit allowlists.",
        disambiguation="Complements defense-in-depth by bounding blast radius on compromise.",
        pitfalls=("Broad wildcard permissions defeat capability isolation.",),
        related_terms=("itsec-zero-trust",),
        sources=("NIST SP 800-53 AC-6",),
    ),
)

_CSSE_SEEDS: tuple[LexiconEntry, ...] = (
    LexiconEntry(
        id="csse-sans-io",
        headword="Sans-I/O Architecture",
        corpus="cs_se",
        domain="software_design_architecture",
        definition="Protocol and state-machine design pattern isolating pure state transitions from socket or disk I/O.",
        aliases=("sans-io", "functional-core"),
        mechanism="Accepts bytes or events in memory and returns output buffers and state transitions deterministically.",
        disambiguation="Enables synchronous, async, and fuzz testing without mocking network sockets.",
        pitfalls=("Leaking time.sleep or file handles inside state transitions breaks determinism.",),
        related_terms=("csse-crap", "csse-diataxis"),
        sources=("Sans-I/O Guidelines",),
    ),
    LexiconEntry(
        id="csse-crap",
        headword="CRAP Score",
        corpus="cs_se",
        domain="testing_verification_qa",
        definition="Change Risk Anti-Patterns metric combining cyclomatic complexity and test coverage.",
        aliases=("crap-score", "change-risk-anti-patterns"),
        mechanism="Computes comp^2 * (1 - cov)^3 + comp so untested complex functions score exponentially higher.",
        disambiguation="Measures maintainability risk rather than runtime asymptotic complexity.",
        pitfalls=("High coverage alone does not simplify deeply nested branches.",),
        related_terms=("csse-sans-io",),
        sources=("Savoia & Evans 2007",),
    ),
    LexiconEntry(
        id="csse-diataxis",
        headword="Diataxis Framework",
        corpus="cs_se",
        domain="technical_publishing_pedagogy",
        definition="Four-quadrant documentation taxonomy separating tutorials, how-to guides, reference, and explanation.",
        aliases=("diataxis",),
        mechanism="Maps documents along practical/theoretical and study/work axes to prevent mixed registers.",
        disambiguation="Functional structure rather than a prose style guide.",
        pitfalls=("Blending reference specs with tutorial narration confuses both learners and operators.",),
        related_terms=("csse-sans-io",),
        sources=("Diataxis Specification",),
    ),
)


class _BaseLexiconEngine:
    """Base BM25 + prefix + exact lexicon engine with optional RO XDG FTS5/JSON hydration."""

    corpus_name: str = "ai"
    default_seeds: tuple[LexiconEntry, ...] = ()

    def __init__(
        self,
        *,
        json_path: Path | str | None = None,
        fts_db_path: Path | str | None = None,
    ) -> None:
        xdg_data = _default_xdg_data_home()
        self._json_path = (
            Path(json_path)
            if json_path
            else _resolve_default_lexicon_json(xdg_data, self.corpus_name)
        )
        self._explicit_fts = fts_db_path is not None
        self._fts_db_path = (
            Path(fts_db_path)
            if fts_db_path
            else (xdg_data / "tqr" / "indexes" / f"{self.corpus_name}_lexicon_fts.db")
        )
        self._entries: dict[str, LexiconEntry] = {}
        self._seed_ids: frozenset[str] = frozenset(s.id for s in self.default_seeds)
        self._exact_index: dict[str, str] = {}
        self._doc_tokens: dict[str, Counter[str]] = {}
        self._doc_lens: dict[str, int] = {}
        self._doc_freqs: Counter[str] = Counter()
        self._avg_dl: float = 1.0
        self._load_all()

    def _add_entry(self, entry: LexiconEntry) -> None:
        if not entry.id or not entry.headword:
            return
        self._entries[entry.id] = entry
        for surface in (entry.id, entry.headword, *entry.aliases):
            norm = _normalize(surface)
            if norm:
                self._exact_index[norm] = entry.id

    def _load_all(self) -> None:
        if self._json_path.is_file():
            try:
                raw = json.loads(self._json_path.read_text(encoding="utf-8"))
                items: Any = raw
                if isinstance(raw, dict):
                    for key in ("entries", "terms", "items", "records"):
                        if isinstance(raw.get(key), list):
                            items = raw[key]
                            break
                if isinstance(items, list):
                    for item in items:
                        if isinstance(item, dict):
                            raw_hw = str(item.get("headword") or item.get("headword_en") or "").strip()
                            raw_def = str(item.get("definition") or item.get("definition_en") or "").strip()
                            clean_hw = _to_clean_english_ascii(raw_hw)
                            clean_def = _to_clean_english_ascii(raw_def)
                            if not clean_hw or not clean_def:
                                continue
                            normalized_item = dict(item)
                            normalized_item["headword"] = clean_hw
                            normalized_item["definition"] = clean_def
                            normalized_item["mechanism"] = _to_clean_english_ascii(
                                str(item.get("mechanism") or item.get("mechanism_en") or "")
                            )
                            normalized_item["disambiguation"] = _to_clean_english_ascii(
                                str(item.get("disambiguation") or item.get("disambiguation_en") or "")
                            )
                            raw_aliases = item.get("aliases") or item.get("aliases_en") or ()
                            if isinstance(raw_aliases, (list, tuple)):
                                normalized_item["aliases"] = [
                                    c for c in (_to_clean_english_ascii(str(a)) for a in raw_aliases) if c
                                ]
                            entry = LexiconEntry.from_dict(
                                normalized_item, default_corpus=self.corpus_name
                            )
                            if entry.headword.isascii() and entry.definition.isascii():
                                self._add_entry(entry)
            except (OSError, json.JSONDecodeError):
                pass

        for seed in self.default_seeds:
            self._add_entry(seed)

        self._rebuild_bm25()

    def _rebuild_bm25(self) -> None:
        self._doc_tokens.clear()
        self._doc_lens.clear()
        self._doc_freqs.clear()
        for eid, entry in self._entries.items():
            text = " ".join(
                (entry.headword, " ".join(entry.aliases), entry.domain, entry.definition, entry.mechanism)
            )
            tokens = _tokenize(text)
            counts = Counter(tokens)
            self._doc_tokens[eid] = counts
            self._doc_lens[eid] = sum(counts.values())
            for tok in counts:
                self._doc_freqs[tok] += 1
        total_len = sum(self._doc_lens.values())
        self._avg_dl = (total_len / len(self._entries)) if self._entries else 1.0

    def _query_ro_fts(self, query: str, limit: int) -> list[LexiconEntry]:
        if not self._fts_db_path.is_file():
            return []
        tokens = _tokenize(query)
        if not tokens:
            return []
        fts_query = " OR ".join('"' + t.replace('"', '""') + '"' for t in tokens[:6])
        results: list[LexiconEntry] = []
        try:
            with contextlib.closing(
                sqlite3.connect(_ro_immutable_uri(self._fts_db_path), uri=True, timeout=5.0)
            ) as conn:
                cur = conn.cursor()
                cur.execute("PRAGMA query_only=ON")
                rows = cur.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%fts%'"
                ).fetchall()
                if not rows:
                    return []
                table = str(rows[0][0])
                q_table = _quote_ident(table)
                cols_info = cur.execute(f"PRAGMA table_info({q_table})").fetchall()
                col_names = [str(c[1]) for c in cols_info]
                if not col_names:
                    return []
                select_cols = ", ".join(_quote_ident(col) for col in col_names[:4])
                hits = cur.execute(
                    f"SELECT {select_cols} FROM {q_table} WHERE {q_table} MATCH ? LIMIT ?",
                    (fts_query, limit),
                ).fetchall()
                for idx, row in enumerate(hits):
                    title = str(row[0] or "").strip()
                    body = " ".join(str(x or "") for x in row[1:]).strip()
                    if title and title.isascii() and body.isascii():
                        results.append(
                            LexiconEntry(
                                id=f"{self.corpus_name}-fts-{idx}",
                                headword=title[:120],
                                corpus=self.corpus_name,
                                domain="xdg_fts",
                                definition=body[:400],
                            )
                        )
        except (sqlite3.Error, OSError):
            return []
        return results

    def search(self, query: str, *, limit: int = 10) -> list[tuple[LexiconEntry, float, str]]:
        norm_q = _normalize(query)
        q_tokens = _tokenize(query)
        if not norm_q:
            return [(e, 1.0, "catalog") for e in list(self._entries.values())[:limit]]

        n_docs = max(1, len(self._entries))
        k1 = 1.5
        b = 0.75
        scored: dict[str, tuple[float, str]] = {}

        if norm_q in self._exact_index:
            eid = self._exact_index[norm_q]
            scored[eid] = (100.0, "exact")

        for eid, entry in self._entries.items():
            surfaces = [_normalize(s) for s in (entry.headword, *entry.aliases)]
            if any(s.startswith(norm_q) for s in surfaces if s):
                prev_s, _ = scored.get(eid, (0.0, ""))
                if prev_s < 50.0:
                    scored[eid] = (50.0, "prefix")

            tf_map = self._doc_tokens.get(eid, Counter())
            dl = self._doc_lens.get(eid, 1)
            bm25 = 0.0
            for tok in q_tokens:
                tf = tf_map.get(tok, 0)
                if tf <= 0:
                    continue
                df = self._doc_freqs.get(tok, 0)
                idf = math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))
                denom = tf + k1 * (1.0 - b + b * (dl / self._avg_dl))
                bm25 += idf * ((tf * (k1 + 1.0)) / denom)
            if bm25 > 0.0:
                prev_s, prev_r = scored.get(eid, (0.0, "bm25"))
                scored[eid] = (prev_s + bm25, prev_r or "bm25")

        for seed_id in self._seed_ids:
            if seed_id in scored:
                s_val, s_rsn = scored[seed_id]
                scored[seed_id] = (s_val + 25.0, s_rsn)

        fts_entries = self._query_ro_fts(query, max(3, limit))
        fts_boost = 95.0 if self._explicit_fts else 5.0
        ranked_items: list[tuple[LexiconEntry, float, str]] = [
            (self._entries[eid], sc, rsn) for eid, (sc, rsn) in scored.items()
        ]
        for fts_entry in fts_entries:
            ranked_items.append((fts_entry, fts_boost, "fts5_ro"))
        ranked = sorted(
            ranked_items,
            key=lambda item: (-item[1], item[0].id),
        )
        return ranked[:limit]

    def lookup(self, query: str) -> TermDossier:
        hits = self.search(query, limit=5)
        if not hits:
            return TermDossier(
                query=query,
                resolved=False,
                confidence_tier="UNRESOLVED",
                score=0.0,
                corpus=self.corpus_name,
            )
        top_entry, top_score, reason = hits[0]
        if reason == "exact":
            tier = "EXACT"
        elif reason == "prefix":
            tier = "PREFIX"
        elif top_score >= 0.4:
            tier = "BM25"
        else:
            tier = "UNRESOLVED"

        resolved = tier != "UNRESOLVED"
        return TermDossier(
            query=query,
            resolved=resolved,
            confidence_tier=tier,
            score=top_score,
            corpus=self.corpus_name,
            entry=top_entry if resolved else None,
            nearest_candidates=tuple(hits),
        )


class AILexiconEngine(_BaseLexiconEngine):
    """Canonical AI / ML / LLM / Agentic Workflows lexicon engine."""

    corpus_name = "ai"
    default_seeds = _AI_SEEDS


class ITSecLexiconEngine(_BaseLexiconEngine):
    """Canonical IT, Communications, and Information Security lexicon engine."""

    corpus_name = "it_sec"
    default_seeds = _ITSEC_SEEDS


class CSSELexiconEngine(_BaseLexiconEngine):
    """Canonical Computer Science, Software Engineering, and Technical Writing lexicon engine."""

    corpus_name = "cs_se"
    default_seeds = _CSSE_SEEDS


class FederatedLexiconEngine:
    """3-way federated technical lexicon across AI, IT-Sec, and CS-SE corpora."""

    def __init__(
        self,
        *,
        ai_engine: AILexiconEngine | None = None,
        itsec_engine: ITSecLexiconEngine | None = None,
        csse_engine: CSSELexiconEngine | None = None,
    ) -> None:
        self.ai = ai_engine or AILexiconEngine()
        self.it_sec = itsec_engine or ITSecLexiconEngine()
        self.cs_se = csse_engine or CSSELexiconEngine()
        self._engines: dict[str, _BaseLexiconEngine] = {
            "ai": self.ai,
            "it_sec": self.it_sec,
            "cs_se": self.cs_se,
        }

    def search(
        self,
        query: str,
        *,
        corpora: tuple[str, ...] = ("ai", "it_sec", "cs_se"),
        limit: int = 10,
    ) -> list[dict[str, Any]]:
        merged: list[tuple[LexiconEntry, float, str]] = []
        for corp in corpora:
            eng = self._engines.get(corp)
            if eng is not None:
                merged.extend(eng.search(query, limit=limit))
        merged.sort(key=lambda item: (-item[1], item[0].corpus, item[0].id))
        return [
            {
                "corpus": entry.corpus,
                "score": round(score, 4),
                "match_reason": reason,
                "entry": entry.to_dict(),
            }
            for entry, score, reason in merged[:limit]
        ]

    def lookup(self, query: str, *, corpus: str | None = None) -> TermDossier:
        if corpus and corpus in self._engines:
            return self._engines[corpus].lookup(query)

        dossiers = [eng.lookup(query) for eng in self._engines.values()]
        resolved = [d for d in dossiers if d.resolved]
        if resolved:
            tier_rank = {"EXACT": 3, "PREFIX": 2, "BM25": 1}
            resolved.sort(
                key=lambda d: (
                    -tier_rank.get(d.confidence_tier, 0),
                    -d.score,
                )
            )
            return resolved[0]

        all_cands: list[tuple[LexiconEntry, float, str]] = []
        for d in dossiers:
            all_cands.extend(d.nearest_candidates)
        all_cands.sort(key=lambda item: -item[1])
        return TermDossier(
            query=query,
            resolved=False,
            confidence_tier="UNRESOLVED",
            score=0.0,
            corpus="federated",
            nearest_candidates=tuple(all_cands[:5]),
        )


def load_three_way_lexicon(corpus: str = "all") -> dict[str, LexiconEntry]:
    """Load hydrated LexiconEntry mapping for 'ai', 'it_sec', 'cs_se', or 'all'."""
    fed = FederatedLexiconEngine()
    key = corpus.strip().lower()
    if key in fed._engines:
        return dict(fed._engines[key]._entries)
    merged: dict[str, LexiconEntry] = {}
    for eng in fed._engines.values():
        merged.update(eng._entries)
    return merged
