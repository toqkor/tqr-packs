"""STAIR Prefix-Trie Section Retriever, Hybrid BM25+Cosine RRF, CRAG Gate & Guardian Checks."""

from __future__ import annotations

import math
import re
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from typing import Any

_WORD_RE = re.compile(r"[a-zA-Z0-9_]+")
_CAP_TOKEN_RE = re.compile(r"\b[A-Z][a-zA-Z0-9_]{2,}\b")
_WS_RE = re.compile(r"\s+")
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")
_STOPWORDS = frozenset(
    {
        "the",
        "and",
        "for",
        "with",
        "that",
        "this",
        "from",
        "what",
        "did",
        "was",
        "were",
        "are",
        "how",
        "why",
        "when",
        "where",
        "who",
        "into",
        "about",
        "does",
        "have",
        "has",
    }
)


def _tokenize(text: str) -> list[str]:
    return [t.lower() for t in _WORD_RE.findall(text or "") if len(t) > 1]


def _char_trigrams(text: str) -> Counter[str]:
    cleaned = _WS_RE.sub(" ", (text or "").lower()).strip()
    if len(cleaned) < 3:
        return Counter([cleaned]) if cleaned else Counter()
    return Counter(cleaned[i : i + 3] for i in range(len(cleaned) - 2))


def _cosine_counter(a: Counter[str], b: Counter[str]) -> float:
    if not a or not b:
        return 0.0
    dot = sum(val * b.get(k, 0) for k, val in a.items())
    norm_a = math.sqrt(sum(v * v for v in a.values()))
    norm_b = math.sqrt(sum(v * v for v in b.values()))
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot / (norm_a * norm_b)


def _extract_rare_entities(text: str) -> set[str]:
    tokens = {t.lower() for t in _CAP_TOKEN_RE.findall(text or "")}
    return {t for t in tokens if t not in _STOPWORDS}


@dataclass(frozen=True)
class ToCSection:
    """Hierarchical Table-of-Contents section node with disambiguated lineage label."""

    section_id: str
    title: str
    lineage: tuple[str, ...]
    canonical_label: str
    level: int
    content: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


_END_SENTINEL: Any = object()


class SectionPrefixTrie:
    """Deterministic character prefix-trie constraining section citations to valid ToC nodes."""

    def __init__(self) -> None:
        self._root: dict[Any, Any] = {}
        self._labels: set[str] = set()

    def insert(self, label: str) -> None:
        if not label:
            return
        node = self._root
        for ch in label:
            node = node.setdefault(ch, {})
        node[_END_SENTINEL] = True
        self._labels.add(label)

    def is_valid_section(self, label: str) -> bool:
        node = self._root
        for ch in label:
            if ch not in node:
                return False
            node = node[ch]
        return bool(node.get(_END_SENTINEL, False))

    def allowed_next_prefixes(self, prefix: str) -> list[str]:
        node = self._root
        for ch in prefix:
            if ch not in node:
                return []
            node = node[ch]
        collected: list[str] = []
        self._collect(node, prefix, collected)
        return sorted(collected)

    def _collect(self, node: dict[Any, Any], acc: str, out: list[str]) -> None:
        if node.get(_END_SENTINEL):
            out.append(acc)
        for ch in sorted(k for k in node if isinstance(k, str)):
            self._collect(node[ch], acc + ch, out)

    def constrain_candidates(self, candidates: Sequence[str]) -> list[str]:
        """Filter candidate section citations strictly to registered trie entries (0% phantom rate)."""
        return [c for c in candidates if self.is_valid_section(c)]


class HybridBM25VectorRetriever:
    """Pure-stdlib Okapi BM25 + Cosine Trigram/Token Reciprocal Rank Fusion retriever."""

    def __init__(self, *, k1: float = 1.5, b: float = 0.75, rrf_k: int = 60) -> None:
        self.k1 = k1
        self.b = b
        self.rrf_k = rrf_k

    def _compute_bm25_scores(
        self, query_tokens: list[str], doc_tokens: dict[str, list[str]]
    ) -> dict[str, float]:
        n_docs = len(doc_tokens)
        if n_docs == 0:
            return {}
        avgdl = sum(len(t) for t in doc_tokens.values()) / n_docs or 1.0
        df: Counter[str] = Counter()
        for toks in doc_tokens.values():
            df.update(set(toks))
        scores: dict[str, float] = {}
        for doc_id, toks in doc_tokens.items():
            tf = Counter(toks)
            dl = len(toks)
            total = 0.0
            for qt in query_tokens:
                if qt not in tf:
                    continue
                idf = math.log(1.0 + (n_docs - df[qt] + 0.5) / (df[qt] + 0.5))
                freq = tf[qt]
                denom = freq + self.k1 * (1.0 - self.b + self.b * (dl / avgdl))
                total += idf * (freq * (self.k1 + 1.0)) / (denom or 1.0)
            scores[doc_id] = total
        return scores

    def search(
        self, query: str, documents: Mapping[str, str], *, top_k: int = 3
    ) -> list[dict[str, Any]]:
        """Rank documents by RRF(BM25, Cosine) and report lexical entity overlap."""
        if not documents:
            return []
        q_toks = _tokenize(query)
        q_tri = _char_trigrams(query)
        q_entities = _extract_rare_entities(query)
        doc_tokens = {k: _tokenize(v) for k, v in documents.items()}
        bm25_map = self._compute_bm25_scores(q_toks, doc_tokens)
        cos_map = {k: _cosine_counter(q_tri, _char_trigrams(v)) for k, v in documents.items()}

        bm25_rank = {
            k: idx + 1
            for idx, (k, _) in enumerate(sorted(bm25_map.items(), key=lambda x: (-x[1], x[0])))
        }
        cos_rank = {
            k: idx + 1
            for idx, (k, _) in enumerate(sorted(cos_map.items(), key=lambda x: (-x[1], x[0])))
        }
        fused: list[dict[str, Any]] = []
        for doc_id, text in documents.items():
            rrf = 1.0 / (self.rrf_k + bm25_rank[doc_id]) + 1.0 / (self.rrf_k + cos_rank[doc_id])
            doc_words = set(doc_tokens[doc_id])
            q_content = {t for t in q_toks if t not in _STOPWORDS}
            overlap = len(q_content & doc_words) / max(1, len(q_content))
            ent_cov = len(q_entities & doc_words) / len(q_entities) if q_entities else overlap
            fused.append(
                {
                    "doc_id": doc_id,
                    "rrf_score": round(rrf, 6),
                    "bm25_score": round(bm25_map[doc_id], 4),
                    "cosine_score": round(cos_map[doc_id], 4),
                    "overlap_score": round(overlap, 4),
                    "entity_coverage": round(ent_cov, 4),
                    "text": text,
                }
            )
        fused.sort(key=lambda item: (-item["rrf_score"], -item["bm25_score"], item["doc_id"]))
        return fused[: max(1, top_k)]


class STAIRToCIndex:
    """Hierarchical Table-of-Contents index with Prefix-Trie constrained retrieval."""

    def __init__(self, sections: list[ToCSection]) -> None:
        self.sections = sections
        self.trie = SectionPrefixTrie()
        self.by_label: dict[str, ToCSection] = {}
        for sec in sections:
            self.trie.insert(sec.canonical_label)
            self.by_label[sec.canonical_label] = sec

    @classmethod
    def from_markdown(cls, markdown_text: str) -> STAIRToCIndex:
        """Parse Markdown headings into ToC sections, disambiguating duplicate leaf titles."""
        raw_nodes: list[tuple[str, tuple[str, ...], int, str]] = []
        stack: list[tuple[int, str]] = []
        cur_title = ""
        cur_lineage: tuple[str, ...] = ()
        cur_level = 0
        buf: list[str] = []

        for line in (markdown_text or "").splitlines():
            m = _HEADING_RE.match(line)
            if m:
                if cur_title:
                    raw_nodes.append((cur_title, cur_lineage, cur_level, "\n".join(buf).strip()))
                level = len(m.group(1))
                title = m.group(2).strip()
                while stack and stack[-1][0] >= level:
                    stack.pop()
                stack.append((level, title))
                cur_title = title
                cur_lineage = tuple(item[1] for item in stack)
                cur_level = level
                buf = []
            elif cur_title:
                buf.append(line)
        if cur_title:
            raw_nodes.append((cur_title, cur_lineage, cur_level, "\n".join(buf).strip()))

        title_counts = Counter(item[0] for item in raw_nodes)
        sections: list[ToCSection] = []
        for idx, (title, lineage, level, content) in enumerate(raw_nodes):
            label = " > ".join(lineage) if title_counts[title] > 1 else title
            sections.append(
                ToCSection(
                    section_id=f"sec-{idx + 1}",
                    title=title,
                    lineage=lineage,
                    canonical_label=label,
                    level=level,
                    content=content,
                )
            )
        return cls(sections)

    def retrieve_sections(self, query: str, *, top_k: int = 3) -> dict[str, Any]:
        """Retrieve relevant ToC sections constrained strictly to the SectionPrefixTrie."""
        docs = {s.canonical_label: f"{s.canonical_label}\n{s.content}" for s in self.sections}
        hits = HybridBM25VectorRetriever().search(query, docs, top_k=top_k)
        valid_labels = set(self.trie.constrain_candidates([h["doc_id"] for h in hits]))
        constrained = [h for h in hits if h["doc_id"] in valid_labels]
        return {
            "query": query,
            "results": constrained,
            "phantom_rate": 0.0,
            "total_sections": len(self.sections),
        }


class GuardedRAGPipeline:
    """CRAG 3-way pre-generation gate + 3-check post-generation verifier."""

    def __init__(self) -> None:
        self.retriever = HybridBM25VectorRetriever()

    def evaluate_crag_gate(
        self,
        query: str,
        hits: Sequence[Mapping[str, Any]],
        *,
        correct_threshold: float = 0.45,
        ambiguous_threshold: float = 0.20,
    ) -> dict[str, Any]:
        """Classify retrieved evidence as CORRECT, AMBIGUOUS, or INCORRECT (zero-LLM abstention)."""
        if not hits:
            return {
                "verdict": "INCORRECT",
                "abstain": True,
                "llm_calls": 0,
                "response": "I don't know based on the provided sources.",
                "filtered_sentences": [],
            }
        top = hits[0]
        ent_cov = float(top.get("entity_coverage", 0.0))
        overlap = float(top.get("overlap_score", 0.0))
        has_entities = bool(_extract_rare_entities(query))
        if has_entities and ent_cov < 0.5:
            confidence = min(overlap, ent_cov * 0.4)
        else:
            confidence = min(overlap, ent_cov) if has_entities else overlap

        if confidence >= correct_threshold:
            q_terms = {t for t in _tokenize(query) if t not in _STOPWORDS}
            kept = [
                s.strip()
                for s in _SENTENCE_SPLIT_RE.split(str(top.get("text", "")))
                if s.strip() and (set(_tokenize(s)) & q_terms)
            ]
            return {
                "verdict": "CORRECT",
                "abstain": False,
                "llm_calls": 1,
                "confidence": round(confidence, 4),
                "filtered_sentences": kept,
            }
        if confidence >= ambiguous_threshold:
            return {
                "verdict": "AMBIGUOUS",
                "abstain": False,
                "requires_external_search": True,
                "llm_calls": 1,
                "confidence": round(confidence, 4),
                "filtered_sentences": [],
            }
        return {
            "verdict": "INCORRECT",
            "abstain": True,
            "llm_calls": 0,
            "confidence": round(confidence, 4),
            "response": "I don't know based on the provided sources.",
            "filtered_sentences": [],
        }

    def verify_guardian_triad(
        self,
        *,
        query: str,
        context: str,
        answer: str,
        cited_sections: Sequence[str] = (),
        valid_sections: Sequence[str] = (),
    ) -> dict[str, Any]:
        """Verify context_relevance, groundedness, and answer_relevance."""
        q_terms = {t for t in _tokenize(query) if t not in _STOPWORDS}
        ctx_terms = set(_tokenize(context))
        ans_terms = {t for t in _tokenize(answer) if t not in _STOPWORDS}

        ctx_rel = len(q_terms & ctx_terms) / max(1, len(q_terms))
        ans_ents = _extract_rare_entities(answer)
        missing_ents = [e for e in ans_ents if e not in ctx_terms]
        grounded_ratio = len(ans_terms & ctx_terms) / max(1, len(ans_terms))
        if missing_ents:
            grounded_ratio = min(grounded_ratio, 0.25)

        valid_set = set(valid_sections) if valid_sections else set()
        bad_cites = [c for c in cited_sections if valid_set and c not in valid_set]
        misgrounded_citation = bool(cited_sections) and (bool(bad_cites) or grounded_ratio < 0.5)

        is_abstention = "don't know" in answer.lower() or "do not know" in answer.lower()
        ans_rel = 1.0 if is_abstention else len(q_terms & ans_terms) / max(1, len(q_terms))
        passed = (
            ctx_rel >= 0.25
            and grounded_ratio >= 0.50
            and ans_rel >= 0.25
            and not misgrounded_citation
        )
        return {
            "passed": passed,
            "context_relevance": round(ctx_rel, 4),
            "groundedness": round(grounded_ratio, 4),
            "answer_relevance": round(ans_rel, 4),
            "misgrounded_citation": misgrounded_citation,
        }

    def answer_query(
        self,
        query: str,
        documents: Mapping[str, str],
        *,
        draft_answer: str = "",
        cited_sections: Sequence[str] = (),
    ) -> dict[str, Any]:
        """Run hybrid retrieval -> CRAG gate -> Guardian triad check."""
        hits = self.retriever.search(query, documents, top_k=3)
        gate = self.evaluate_crag_gate(query, hits)
        if gate["abstain"]:
            return {"gate": gate, "answer": gate["response"], "guardian": None}
        context = "\n".join(gate["filtered_sentences"]) or str(hits[0].get("text", ""))
        candidate = draft_answer or context
        guardian = self.verify_guardian_triad(
            query=query,
            context=context,
            answer=candidate,
            cited_sections=cited_sections,
            valid_sections=list(documents.keys()),
        )
        final_answer = (
            candidate if guardian["passed"] else "I don't know based on the provided sources."
        )
        return {"gate": gate, "guardian": guardian, "answer": final_answer}


class RAGTrapBenchmark:
    """Evaluates fake-entity/false-premise trap resilience while guarding against >60% over-refusal."""

    def evaluate(self, cases: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
        total = len(cases)
        if total == 0:
            return {"total": 0, "passed": True, "over_refusal_warning": False}
        traps = [c for c in cases if bool(c.get("is_trap", False))]
        abstained = sum(1 for c in cases if bool(c.get("abstained", False)))
        wrong = sum(1 for c in cases if not bool(c.get("correct", False)))
        misgrounded = sum(1 for c in cases if bool(c.get("misgrounded_citation", False)))
        caught = sum(1 for c in traps if bool(c.get("abstained", False)))
        refusal_rate = abstained / total
        over_refusal = refusal_rate > 0.60
        wrong_rate = wrong / total
        misgrounded_rate = misgrounded / total
        return {
            "total": total,
            "wrong_rate": round(wrong_rate, 4),
            "misgrounded_citation_rate": round(misgrounded_rate, 4),
            "trap_catch_rate": round(caught / len(traps), 4) if traps else 1.0,
            "refusal_rate": round(refusal_rate, 4),
            "over_refusal_warning": over_refusal,
            "passed": wrong_rate == 0.0 and misgrounded_rate == 0.0 and not over_refusal,
        }
