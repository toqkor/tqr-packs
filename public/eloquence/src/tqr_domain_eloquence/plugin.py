"""Self-contained harness-pack/v1 plugin for prose auditing and ASD-STE100 scoring."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import logging
import re
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any, TypeVar, cast

PACK_NAME = "eloquence"
PACK_SLUG = "eloquence"
PACK_VERSION = "2.3.0"
PACK_PROTOCOL = "harness-pack/v1.1"
MAX_HOOK_CHARS = 8000
_IMPL_ATTR = "_harness_pack_v1_impl"

_F = TypeVar("_F", bound=Callable[..., Any])

_FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)
_INLINE_CODE_RE = re.compile(r"`[^`]+`")
_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
_MD_TABLE_LINE_RE = re.compile(r"^\s*\|")
_MD_BADGE_LINE_RE = re.compile(r"^\s*\[!\[")
_MD_HR_LINE_RE = re.compile(r"^\s*---+")
_WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9'-]*")
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\n+")

_PASSIVE_VOICE_RE = re.compile(
    r"\b(?:am|is|are|was|were|be|been|being)\s+"
    r"(?:(?:not|never|always|often|currently|already|usually)\s+)?"
    r"(?:[a-z]{3,}ed|built|chosen|done|drawn|driven|found|given|held|known|made|"
    r"paid|put|read|run|said|seen|sent|set|shown|spoken|taken|told|written)\b",
    re.IGNORECASE,
)

_STOPWORDS: frozenset[str] = frozenset(
    {
        "a",
        "an",
        "and",
        "as",
        "at",
        "by",
        "for",
        "from",
        "in",
        "into",
        "it",
        "its",
        "of",
        "on",
        "or",
        "that",
        "the",
        "their",
        "this",
        "to",
        "with",
    }
)

_DIATAXIS_SIGNALS: dict[str, tuple[str, ...]] = {
    "tutorial": ("step 1", "step 2", "quickstart", "onboarding", "learn", "walkthrough", "lesson"),
    "howto": ("how to", "runbook", "troubleshoot", "fix", "configure", "deploy", "verify"),
    "reference": ("schema", "endpoint", "parameter", "specification", "exit code", "return", "cli"),
    "explanation": ("architecture", "because", "therefore", "trade-off", "rationale", "why", "design"),
}

_SLOP_CATEGORIES_21: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("cat01_delve_buzzwords", re.compile(r"\b(?:delve|delving|embark|unleash|unlock)\b", re.IGNORECASE)),
    ("cat02_tapestry_metaphors", re.compile(r"\b(?:tapestry|beacon|symphony|mosaic|crucible of)\b", re.IGNORECASE)),
    ("cat03_filler_openers", re.compile(r"\b(?:in today's fast-paced|in the ever-evolving|at the end of the day)\b", re.IGNORECASE)),
    ("cat04_hedge_padding", re.compile(r"\b(?:it is important to note that|it should be noted that|needless to say)\b", re.IGNORECASE)),
    ("cat05_sycophantic_closers", re.compile(r"\b(?:hope this helps|feel free to reach out|happy coding)\b", re.IGNORECASE)),
    ("cat06_inflated_adverbs", re.compile(r"\b(?:seamlessly|effortlessly|fundamentally|dramatically|remarkably)\b", re.IGNORECASE)),
    ("cat07_generic_transitions", re.compile(r"\b(?:furthermore|moreover|additionally|consequently)\b", re.IGNORECASE)),
    ("cat08_vague_superlatives", re.compile(r"\b(?:cutting-edge|state-of-the-art|world-class|best-in-class|next-generation)\b", re.IGNORECASE)),
    ("cat09_throat_clearing", re.compile(r"\b(?:in order to|for the purpose of|with respect to)\b", re.IGNORECASE)),
    ("cat10_nominalization_chains", re.compile(r"\b(?:utilization|implementation|optimization|operationalization|facilitating)\b", re.IGNORECASE)),
    ("cat11_empty_emphasis", re.compile(r"\b(?:crucial|pivotal|paramount|vital|imperative)\b", re.IGNORECASE)),
    ("cat12_redundant_pairs", re.compile(r"\b(?:each and every|first and foremost|null and void|various different)\b", re.IGNORECASE)),
    ("cat13_bureaucratic_phrases", re.compile(r"\b(?:pursuant to|heretofore|aforementioned|in accordance with)\b", re.IGNORECASE)),
    ("cat14_cliche_framings", re.compile(r"\b(?:game-changer|paradigm shift|silver bullet|double-edged sword)\b", re.IGNORECASE)),
    ("cat15_meta_commentary", re.compile(r"\b(?:in this section we will|as mentioned earlier|let us dive into)\b|(?:^|\n)\s*[*_]{0,2}diataxis\s+register\s*:", re.IGNORECASE)),
    ("cat16_pseudo_urgency", re.compile(r"\b(?:now more than ever|in an era where|cannot be overstated)\b", re.IGNORECASE)),
    ("cat17_marketing_hype", re.compile(r"\b(?:revolutionize|supercharge|empower|elevate|transformative)\b", re.IGNORECASE)),
    ("cat18_weasel_quantifiers", re.compile(r"\b(?:arguably|virtually|practically|essentially|basically)\b", re.IGNORECASE)),
    ("cat19_padding_conjunctions", re.compile(r"\b(?:due to the fact that|in light of the fact that|on the basis of)\b", re.IGNORECASE)),
    ("cat20_rhetorical_triads", re.compile(r"\b(?:robust, scalable, and|fast, reliable, and|simple, clean, and)\b", re.IGNORECASE)),
    ("cat21_em_dash_overuse", re.compile("\u2014")),
)

_STE100_UNAPPROVED_MAP: dict[str, str] = {
    "utilize": "use",
    "facilitate": "help",
    "commence": "start",
    "terminate": "stop",
    "subsequently": "then",
    "approximately": "about",
    "ascertain": "find",
    "endeavor": "try",
    "demonstrate": "show",
    "modification": "change",
}

_DEFAULT_DRY_RUN_SAMPLE = (
    "Run the verification check before publishing documentation. "
    "The audit engine measures active voice, sentence length, and cohesion clearly."
)


_HOOKIMPL_MARKER: Any = None
try:
    from tqr.sdk import hookimpl as _sdk_hookimpl

    _HOOKIMPL_MARKER = _sdk_hookimpl
except ImportError:
    try:
        import pluggy as _pluggy

        _HOOKIMPL_MARKER = _pluggy.HookimplMarker("harness_pack_v1")
    except ImportError:
        _HOOKIMPL_MARKER = None


def hookimpl(fn: _F) -> _F:
    """Attach harness_pack_v1 pluggy hookimpl metadata with pure-stdlib fallback."""
    if _HOOKIMPL_MARKER is not None:
        return cast(_F, _HOOKIMPL_MARKER(fn))
    setattr(fn, _IMPL_ATTR, {})
    return fn


def _strip_code_blocks(text: str) -> str:
    """Remove fenced code blocks while keeping line counts roughly aligned."""
    return _FENCED_CODE_RE.sub("", text)


def _strip_markdown_non_prose(text: str) -> str:
    """Drop Markdown table, badge, and horizontal-rule lines outside fenced blocks."""
    kept: list[str] = []
    for line in _strip_code_blocks(text).splitlines():
        if (
            _MD_TABLE_LINE_RE.match(line)
            or _MD_BADGE_LINE_RE.match(line)
            or _MD_HR_LINE_RE.match(line)
        ):
            continue
        kept.append(line)
    return "\n".join(kept)


def _extract_sentences(text: str) -> list[str]:
    """Split stripped prose into non-empty sentences."""
    prose = _strip_markdown_non_prose(text)
    prose = _MD_LINK_RE.sub(r"\1", prose)
    cleaned = _INLINE_CODE_RE.sub("code", prose)
    sentences: list[str] = []
    for chunk in _SENTENCE_SPLIT_RE.split(cleaned):
        candidate = chunk.strip().lstrip("#*-0123456789. ").strip()
        if candidate and len(_WORD_RE.findall(candidate)) >= 2:
            sentences.append(candidate)
    return sentences


def emit_quipu_receipt(subject: str, payload: Mapping[str, Any]) -> dict[str, Any]:
    """Emit a deterministic SHA-256 QUIPU receipt over a canonical JSON payload."""
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return {
        "knot_id": f"quipu-{digest[:12]}",
        "subject": subject,
        "signer": "tqr_domain_eloquence",
        "sha256": digest,
        "payload_bytes": len(canonical.encode("utf-8")),
    }


def classify_diataxis_register(text: str) -> dict[str, Any]:
    """Classify Markdown or prose strictly into one of the four Diataxis quadrants."""
    lowered = _strip_code_blocks(text).lower()
    scores: dict[str, int] = {}
    for quadrant, cues in _DIATAXIS_SIGNALS.items():
        scores[quadrant] = sum(lowered.count(cue) for cue in cues)

    if "|" in text and "---" in text:
        scores["reference"] += 2
    if "step 1" in lowered:
        scores["tutorial"] += 2

    total_hits = sum(scores.values())
    ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
    best_quadrant, best_score = ranked[0]
    if total_hits == 0:
        best_quadrant = "reference"
        confidence = 0.25
    else:
        confidence = round(best_score / total_hits, 4)

    return {
        "quadrant": best_quadrant,
        "confidence": confidence,
        "signal_scores": scores,
    }


def analyze_williams_cohesion_and_passive(text: str) -> dict[str, Any]:
    """Measure Williams adjacent-sentence topic overlap and detect passive voice."""
    prose = _strip_code_blocks(text)
    sentences = _extract_sentences(prose)

    overlap_scores: list[float] = []
    prev_terms: set[str] = set()
    for sentence in sentences:
        terms = {
            word.lower()
            for word in _WORD_RE.findall(sentence)
            if word.lower() not in _STOPWORDS and len(word) >= 3
        }
        if prev_terms and terms:
            shared = len(prev_terms & terms)
            denom = max(1, min(len(prev_terms), len(terms)))
            overlap_scores.append(shared / denom)
        prev_terms = terms

    cohesion_index = round(sum(overlap_scores) / len(overlap_scores), 4) if overlap_scores else 1.0

    passive_findings: list[dict[str, Any]] = []
    for lineno, line in enumerate(prose.splitlines(), start=1):
        if (
            _MD_TABLE_LINE_RE.match(line)
            or _MD_BADGE_LINE_RE.match(line)
            or _MD_HR_LINE_RE.match(line)
        ):
            continue
        clean_line = _INLINE_CODE_RE.sub("code", _MD_LINK_RE.sub(r"\1", line))
        for match in _PASSIVE_VOICE_RE.finditer(clean_line):
            passive_findings.append(
                {
                    "line": lineno,
                    "match": match.group(0),
                }
            )

    return {
        "sentence_count": len(sentences),
        "williams_cohesion_index": cohesion_index,
        "passive_voice_hits": len(passive_findings),
        "passive_findings": passive_findings,
    }


def lint_anti_slop_21(text: str) -> dict[str, Any]:
    """Scan text against 21 anti-AI-slop categories and count em-dashes."""
    prose = _strip_code_blocks(text)
    hits_by_category: dict[str, int] = {}
    findings: list[dict[str, Any]] = []

    for cat_id, pattern in _SLOP_CATEGORIES_21:
        cat_hits = 0
        for lineno, line in enumerate(prose.splitlines(), start=1):
            matches = pattern.findall(line)
            if matches:
                cat_hits += len(matches)
                for token in matches:
                    findings.append(
                        {
                            "category": cat_id,
                            "line": lineno,
                            "match": "\\u2014" if token == "\u2014" else str(token),
                        }
                    )
        if cat_hits > 0:
            hits_by_category[cat_id] = cat_hits

    em_dash_count = prose.count("\u2014")
    total_slop_hits = sum(hits_by_category.values())

    return {
        "categories_checked": len(_SLOP_CATEGORIES_21),
        "total_slop_hits": total_slop_hits,
        "em_dash_count": em_dash_count,
        "hits_by_category": hits_by_category,
        "findings": findings,
    }


def score_ste100_clarity(text: str, *, mode: str = "procedural") -> dict[str, Any]:
    """Evaluate ASD-STE100 sentence length, active voice, and approved technical verbs."""
    norm_mode = mode.strip().lower()
    if norm_mode not in {"procedural", "descriptive"}:
        raise ValueError("ASD-STE100 mode must be 'procedural' or 'descriptive'.")

    max_words = 20 if norm_mode == "procedural" else 25
    sentences = _extract_sentences(text)
    long_sentences: list[dict[str, Any]] = []
    multi_action_hits: list[str] = []
    vocabulary_flags: list[dict[str, str]] = []

    for idx, sentence in enumerate(sentences, start=1):
        words = _WORD_RE.findall(sentence)
        if len(words) > max_words:
            long_sentences.append(
                {"sentence_index": idx, "word_count": len(words), "limit": max_words}
            )
        lowered = sentence.lower()
        if norm_mode == "procedural" and (" and then " in lowered or "; " in sentence):
            multi_action_hits.append(sentence[:80])
        for word in words:
            wlow = word.lower()
            if wlow in _STE100_UNAPPROVED_MAP:
                vocabulary_flags.append(
                    {"word": wlow, "suggested": _STE100_UNAPPROVED_MAP[wlow]}
                )

    cohesion = analyze_williams_cohesion_and_passive(text)
    passive_hits = int(cohesion["passive_voice_hits"])

    penalty = (
        len(long_sentences) * 8.0
        + passive_hits * 10.0
        + len(multi_action_hits) * 6.0
        + len(vocabulary_flags) * 4.0
    )
    score = round(max(0.0, 100.0 - penalty), 2)
    passed = score >= 80.0 and passive_hits == 0 and len(long_sentences) == 0

    body: dict[str, Any] = {
        "standard": "ASD-STE100",
        "mode": norm_mode,
        "max_words_limit": max_words,
        "sentence_count": len(sentences),
        "long_sentences_count": len(long_sentences),
        "long_sentences": long_sentences,
        "passive_voice_hits": passive_hits,
        "multi_action_count": len(multi_action_hits),
        "vocabulary_flags": vocabulary_flags,
        "score": score,
        "passed": passed,
    }
    body["quipu_receipt"] = emit_quipu_receipt("eloquence.ste100", body)
    return body


def audit_eloquence(text: str, *, mode: str = "descriptive") -> dict[str, Any]:
    """Run complete Eloquence audit uniting Diataxis, Williams, 21-category slop, and STE-100."""
    diataxis = classify_diataxis_register(text)
    cohesion = analyze_williams_cohesion_and_passive(text)
    slop = lint_anti_slop_21(text)
    ste100 = score_ste100_clarity(text, mode=mode)

    passive_hits = int(cohesion["passive_voice_hits"])
    slop_hits = int(slop["total_slop_hits"])
    em_dashes = int(slop["em_dash_count"])

    score = 100.0
    score -= passive_hits * 12.0
    score -= slop_hits * 6.0
    score -= em_dashes * 5.0
    score -= int(ste100["long_sentences_count"]) * 4.0
    score -= len(ste100["vocabulary_flags"]) * 2.0
    if float(cohesion["williams_cohesion_index"]) < 0.05 and int(cohesion["sentence_count"]) >= 3:
        score -= 4.0

    final_score = round(max(0.0, min(100.0, score)), 2)
    passed = final_score >= 80.0 and passive_hits == 0 and slop_hits == 0 and em_dashes == 0

    report: dict[str, Any] = {
        "pack": PACK_NAME,
        "passed": passed,
        "score": final_score,
        "diataxis": diataxis,
        "williams": cohesion,
        "anti_slop": slop,
        "ste100": {
            "mode": ste100["mode"],
            "score": ste100["score"],
            "passed": ste100["passed"],
            "long_sentences_count": ste100["long_sentences_count"],
            "vocabulary_flags": ste100["vocabulary_flags"],
        },
        "passive_voice_hits": passive_hits,
        "ai_slop_hits": slop_hits,
        "em_dashes": em_dashes,
    }
    report["quipu_receipt"] = emit_quipu_receipt("eloquence.audit", report)
    return report


def _resolve_cli_text(args: argparse.Namespace) -> tuple[str, bool]:
    raw_file = getattr(args, "file", None)
    if raw_file is not None:
        return Path(str(raw_file)).read_text(encoding="utf-8"), False
    raw_text = getattr(args, "text", None)
    if isinstance(raw_text, str) and raw_text.strip():
        return raw_text, False
    return _DEFAULT_DRY_RUN_SAMPLE, True


def query_eloquence_vault(
    query: str,
    *,
    limit: int = 10,
    legacy_root: Path | None = None,
    indexes_dir: Path | None = None,
    config: Any | None = None,
) -> dict[str, Any]:
    """Query the read-only eloquence_library_fts index via VaultMountService with fallback."""
    cleaned = query.strip()
    fallback: dict[str, Any] = {
        "pack": PACK_NAME,
        "index_id": "eloquence_library_fts",
        "query": cleaned,
        "mounted": False,
        "hits": [],
        "fallback": True,
    }
    if not cleaned:
        return fallback
    try:
        from tqr.vaults.service import VaultMountService
    except (ImportError, ModuleNotFoundError):
        return fallback
    try:
        svc = VaultMountService(config=config, legacy_root=legacy_root, indexes_dir=indexes_dir)
        result = svc.search_index("eloquence_library_fts", cleaned, limit=limit)
        payload = dict(result)
        payload.setdefault("pack", PACK_NAME)
        payload.setdefault("index_id", "eloquence_library_fts")
        return payload
    except Exception as exc:
        logging.getLogger(__name__).warning("VaultMountService search failed: %s", exc)
        return {**fallback, "status": "error", "error": f"{type(exc).__name__}: {exc}"}


def probe_eloquence_bridges(*, force_fallback: bool = False) -> dict[str, Any]:
    """Probe optional eloquence_engine and rostra sibling packages with stdlib fallback."""
    if force_fallback:
        return {
            "pack": PACK_NAME,
            "eloquence_engine": {"available": False, "backend": "stdlib_fallback"},
            "rostra": {"available": False, "backend": "stdlib_fallback"},
        }
    probed_core: dict[str, Any] = {}
    bridge_error: str | None = None
    try:
        from tqr.bridges.siblings import probe_sibling_bridges
    except (ImportError, ModuleNotFoundError):
        probe_sibling_bridges = None  # type: ignore[assignment]
    if probe_sibling_bridges is not None:
        try:
            probed_core = probe_sibling_bridges(force_fallback=False)
        except Exception as exc:
            logging.getLogger(__name__).warning("probe_sibling_bridges failed: %s", exc)
            bridge_error = f"{type(exc).__name__}: {exc}"
            probed_core = {}

    bridges_out: dict[str, Any] = {"pack": PACK_NAME}
    if bridge_error is not None:
        bridges_out["status"] = "error"
        bridges_out["error"] = bridge_error
    for name in ("eloquence_engine", "rostra"):
        entry = probed_core.get(name)
        if isinstance(entry, dict):
            avail = bool(entry.get("available", False))
            bridges_out[name] = {
                "available": avail,
                "backend": name if avail else "stdlib_fallback",
            }
        else:
            avail = importlib.util.find_spec(name) is not None
            bridges_out[name] = {
                "available": avail,
                "backend": name if avail else "stdlib_fallback",
            }
    return bridges_out


def audit_eloquence_with_bridge(
    text: str,
    *,
    mode: str = "descriptive",
    force_fallback: bool = False,
) -> dict[str, Any]:
    """Run Eloquence audit, optionally delegating through tqr.bridges.siblings."""
    baseline = audit_eloquence(text, mode=mode)
    probes = probe_eloquence_bridges(force_fallback=force_fallback)
    eng_info = probes["eloquence_engine"]
    if not force_fallback:
        try:
            from tqr.bridges.siblings import bridge_eloquence_audit
        except (ImportError, ModuleNotFoundError):
            bridge_eloquence_audit = None  # type: ignore[assignment]
        if bridge_eloquence_audit is not None:
            try:
                bridged = bridge_eloquence_audit(text)
                if isinstance(bridged, dict) and "score" in bridged:
                    baseline["bridge_backend"] = str(bridged.get("backend", eng_info["backend"]))
                    baseline["bridge_available"] = bool(eng_info["available"])
                    return baseline
            except Exception as exc:
                logging.getLogger(__name__).warning("bridge_eloquence_audit failed: %s", exc)
                baseline["bridge_status"] = "error"
                baseline["bridge_error"] = f"{type(exc).__name__}: {exc}"
    baseline["bridge_backend"] = str(eng_info["backend"])
    baseline["bridge_available"] = bool(eng_info["available"])
    return baseline


def _cmd_eloquence_cli(args: argparse.Namespace) -> int:
    action = str(getattr(args, "eloquence_action", "") or "audit")
    as_json = bool(getattr(args, "json", False))
    strict = bool(getattr(args, "strict", False))

    if action == "search":
        result = query_eloquence_vault(
            query=str(getattr(args, "query", "clarity")),
            limit=int(getattr(args, "limit", 10)),
        )
        if as_json:
            print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=True))
        else:
            print(f"[eloquence search] mounted={result.get('mounted')} hits={len(result.get('hits', []))}")
        return 0

    if action == "bridge":
        result = probe_eloquence_bridges(force_fallback=bool(getattr(args, "fallback", False)))
        if as_json:
            print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=True))
        else:
            print(f"[eloquence bridge] eloquence_engine={result['eloquence_engine']['backend']}")
        return 0

    text, used_sample = _resolve_cli_text(args)

    if action == "ste100":
        mode = str(getattr(args, "mode", "procedural"))
        result = score_ste100_clarity(text, mode=mode)
    else:
        mode = str(getattr(args, "mode", "descriptive"))
        result = audit_eloquence(text, mode=mode)

    result["dry_run_sample"] = used_sample
    if as_json:
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=True))
    else:
        status = "PASS" if result["passed"] else "FAIL"
        print(
            f"[eloquence {action}] {status} score={result['score']} "
            f"passive={result['passive_voice_hits']} "
            f"receipt={result['quipu_receipt']['knot_id']}"
        )

    if strict and not result["passed"]:
        return 1
    return 0


def _handle_mcp_audit(arguments: dict[str, Any]) -> dict[str, Any]:
    text = str(arguments.get("text", "")).strip()
    if not text:
        raise ValueError("Parameter 'text' must be a non-empty string.")
    mode = str(arguments.get("mode", "descriptive"))
    return audit_eloquence(text, mode=mode)


def _handle_mcp_ste100(arguments: dict[str, Any]) -> dict[str, Any]:
    text = str(arguments.get("text", "")).strip()
    if not text:
        raise ValueError("Parameter 'text' must be a non-empty string.")
    mode = str(arguments.get("mode", "procedural"))
    return score_ste100_clarity(text, mode=mode)


def _build_fastapi_router() -> Any | None:
    """Build the FastAPI APIRouter for /api/v1/packs/eloquence/*."""
    try:
        from fastapi import APIRouter, HTTPException
    except ImportError:  # pragma: no cover - optional server extra
        return None

    router = APIRouter()

    @router.get("/status")
    def pack_status() -> dict[str, Any]:
        return {
            "status": "ok",
            "pack": PACK_NAME,
            "slug": PACK_SLUG,
            "version": PACK_VERSION,
            "protocol": PACK_PROTOCOL,
            "capabilities": [
                "diataxis_classifier",
                "williams_cohesion_passive_detector",
                "anti_slop_21_linter",
                "asd_ste100_scorer",
                "quipu_sha256_receipt",
            ],
            "endpoints": ["/status", "/audit", "/ste100"],
        }

    @router.post("/audit")
    def audit_endpoint(payload: dict[str, Any]) -> dict[str, Any]:
        try:
            return _handle_mcp_audit(payload)
        except (ValueError, TypeError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @router.post("/ste100")
    def ste100_endpoint(payload: dict[str, Any]) -> dict[str, Any]:
        try:
            return _handle_mcp_ste100(payload)
        except (ValueError, TypeError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    return router


class EloquencePackPlugin:
    """HarnessPack v1 plugin for prose auditing, ASD-STE100 clarity, and publication workflows."""

    name = PACK_NAME
    version = PACK_VERSION
    tier = "public"
    pack_protocol = PACK_PROTOCOL
    private_quarantined = False
    allow_public_release = True

    @hookimpl
    def register_cli_commands(self, subparsers: Any) -> list[str]:
        """Attach the `eloquence` CLI subcommand (`audit`, `ste100`, `--json`)."""
        p_eloq = subparsers.add_parser(
            "eloquence",
            help="Audit prose clarity, anti-AI-slop rules, and ASD-STE100 compliance.",
        )
        p_eloq.add_argument(
            "--json",
            action="store_true",
            default=argparse.SUPPRESS,
            help="Emit JSON output.",
        )
        p_eloq.set_defaults(func=_cmd_eloquence_cli)

        eloq_sub = p_eloq.add_subparsers(dest="eloquence_action")

        p_audit = eloq_sub.add_parser(
            "audit",
            help="Run Diataxis, Williams cohesion, passive-voice, and 21-category slop audit.",
        )
        p_audit.add_argument("--text", type=str, default=None, help="Inline text to audit.")
        p_audit.add_argument("--file", type=Path, default=None, help="Markdown file path to audit.")
        p_audit.add_argument(
            "--mode",
            choices=["descriptive", "procedural"],
            default="descriptive",
            help="Sentence length ceiling mode.",
        )
        p_audit.add_argument("--strict", action="store_true", help="Exit 1 if audit fails.")
        p_audit.add_argument(
            "--json",
            action="store_true",
            default=argparse.SUPPRESS,
            help="Emit structured JSON report.",
        )
        p_audit.set_defaults(func=_cmd_eloquence_cli)

        p_ste = eloq_sub.add_parser(
            "ste100",
            help="Score ASD-STE100 procedural clarity and approved vocabulary compliance.",
        )
        p_ste.add_argument("--text", type=str, default=None, help="Inline text to score.")
        p_ste.add_argument("--file", type=Path, default=None, help="Markdown file path to score.")
        p_ste.add_argument(
            "--mode",
            choices=["procedural", "descriptive"],
            default="procedural",
            help="ASD-STE100 sentence length rule mode.",
        )
        p_ste.add_argument("--strict", action="store_true", help="Exit 1 if score fails.")
        p_ste.add_argument(
            "--json",
            action="store_true",
            default=argparse.SUPPRESS,
            help="Emit structured JSON report.",
        )
        p_ste.set_defaults(func=_cmd_eloquence_cli)

        p_search = eloq_sub.add_parser(
            "search",
            help="Query read-only eloquence_library_fts vault.",
        )
        p_search.add_argument("--query", default="clarity")
        p_search.add_argument("--limit", type=int, default=10)
        p_search.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_search.set_defaults(func=_cmd_eloquence_cli)

        p_bridge = eloq_sub.add_parser(
            "bridge",
            help="Inspect optional eloquence_engine and rostra sibling bridges.",
        )
        p_bridge.add_argument("--fallback", action="store_true")
        p_bridge.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_bridge.set_defaults(func=_cmd_eloquence_cli)

        return ["eloquence"]

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose eloquence_audit and eloquence_ste100 over JSON-RPC 2.0 MCP."""
        return [
            {
                "name": "eloquence_audit",
                "description": (
                    "Audit prose for Diataxis register, Williams cohesion, passive voice, "
                    "21 anti-AI-slop categories, em-dashes, and SHA-256 QUIPU receipt."
                ),
                "inputSchema": {
                    "type": "object",
                    "required": ["text"],
                    "properties": {
                        "text": {"type": "string"},
                        "mode": {"type": "string", "enum": ["descriptive", "procedural"]},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_mcp_audit,
                "source": PACK_NAME,
            },
            {
                "name": "eloquence_ste100",
                "description": (
                    "Score ASD-STE100 procedural clarity, sentence word limits, active voice, "
                    "and approved vocabulary replacements with QUIPU receipt."
                ),
                "inputSchema": {
                    "type": "object",
                    "required": ["text"],
                    "properties": {
                        "text": {"type": "string"},
                        "mode": {"type": "string", "enum": ["procedural", "descriptive"]},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_mcp_ste100,
                "source": PACK_NAME,
            },
        ]

    @hookimpl
    def register_fastapi_routers(self) -> list[Any]:
        """Mount /api/v1/packs/eloquence/{status,audit,ste100}."""
        router = _build_fastapi_router()
        if router is None:
            return []
        return [(PACK_SLUG, router)]

    @hookimpl
    def register_workbench_views(self) -> list[dict[str, Any]]:
        """Register Eloquence Workbench UI tab descriptor."""
        return [
            {
                "id": "pack-eloquence",
                "label": "Eloquence",
                "route": "#view=pack-eloquence",
                "endpoint": "/api/v1/packs/eloquence/status",
                "pack": PACK_NAME,
                "description": (
                    "Diataxis register classification, 21-category anti-slop audit, "
                    "ASD-STE100 scorer, and QUIPU receipts."
                ),
            }
        ]

    @hookimpl
    def register_data_vaults(self) -> list[dict[str, Any]]:
        """Declare read-only FTS5 data vault for eloquence_library_fts."""
        return [
            {
                "vault_id": "eloquence_library_fts",
                "relative_path": "vaults/eloquence",
                "pack": PACK_NAME,
                "tier": "public",
                "read_only": True,
                "engine": "sqlite_fts5",
                "source_index": "eloquence_library_fts",
                "source_relpath": "var/indexes/eloquence_library_fts.db",
                "env_var": "TQR_ELOQUENCE_LIBRARY_FTS",
                "description": (
                    "Read-only FTS5 index covering rhetoric, Diataxis, clarity, "
                    "storytelling dramaturgy, and ASD-STE100 references."
                ),
            }
        ]

    @hookimpl
    def register_palace_wings(self) -> list[dict[str, Any]]:
        """Register the eloquence wing and canonical 8-field public Palace tunnels."""
        return [
            {
                "id": PACK_NAME,
                "name": "Eloquence Wing",
                "pack": PACK_NAME,
                "tier": "public",
                "halls": [
                    "evidentiary",
                    "mnemonic_index",
                    "formal_isomorphism",
                    "methodological",
                    "verification_gate",
                ],
                "tunnels": [
                    {
                        "id": "tunnel_linguistics_eloquence_latinitas",
                        "domain_a": "linguistics",
                        "domain_b": "eloquence",
                        "type": "peer_association",
                        "hall": "evidentiary",
                        "weight": 0.95,
                        "bidirectional": True,
                        "corpus_lending": ["eloquence", "science"],
                        "boundary_object": "Kurylo/Ponomariv Euphony, ISO 24495 Plain Language & ASD-STE100",
                        "node_a": "domains/linguistics/ccm/workflows/README.md",
                        "node_b": "domains/eloquence/linguistics/README.md",
                        "description": "Connects structural linguistics invariance with Eloquence library and living prose.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_eloquence_science_sainani_mnemonics",
                        "domain_a": "eloquence",
                        "domain_b": "science",
                        "type": "operational_bridge",
                        "hall": "mnemonic_index",
                        "weight": 0.94,
                        "bidirectional": True,
                        "corpus_lending": ["science", "eloquence"],
                        "boundary_object": "Ars Memoriae Method of Loci <-> Cognitive Neuroscience & FSRS v5",
                        "node_a": "domains/eloquence/memory/README.md",
                        "node_b": "domains/science/ccm/README.md",
                        "description": "Bridges Eloquence memory/keynote rhetoric and scientific writing with cognitive science.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_eloquence_decision_rhetoric_debate",
                        "domain_a": "eloquence",
                        "domain_b": "decision_making",
                        "type": "operational_bridge",
                        "hall": "formal_isomorphism",
                        "weight": 0.91,
                        "bidirectional": True,
                        "corpus_lending": ["eloquence"],
                        "boundary_object": "Classical 5+3 Canons <-> Parliamentary Factions & Formal Logic",
                        "node_a": "domains/eloquence/logic/README.md",
                        "node_b": "domains/decision_making/ccm/standards/dialectical_argumentation_and_negotiation.md",
                        "description": "Connects forensic rhetoric and logic canons to parliamentary debate and Dung adjudication.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_okf_eloquence_editorial_laws",
                        "domain_a": "okf",
                        "domain_b": "eloquence",
                        "type": "peer_association",
                        "hall": "methodological",
                        "weight": 0.86,
                        "bidirectional": True,
                        "corpus_lending": ["eloquence", "experiences"],
                        "boundary_object": "ACI Ergonomics <-> Human Presentation & Anti-Slop Laws",
                        "node_a": "okf/standards/aci_ergonomics.md",
                        "node_b": "domains/eloquence/architecture/human_presentation_and_formatting_laws.md",
                        "description": "Harmonizes machine-dense OKF/ACI ergonomics with human-facing Eloquence prose laws.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_eloquence_evals_anti_slop_rubric",
                        "domain_a": "eloquence",
                        "domain_b": "evals_governance",
                        "type": "governance_gate",
                        "hall": "verification_gate",
                        "weight": 0.88,
                        "bidirectional": True,
                        "corpus_lending": ["eloquence", "experiences"],
                        "boundary_object": "5D Anti-Slop Rubric, Burstiness Variance & Judge Calibration",
                        "node_a": "domains/eloquence/references/human_writing_and_anti_ai_skills_guide.md",
                        "node_b": "domains/evals_governance/ccm/standards/overview.md",
                        "description": "Turns Eloquence prose diagnostics into deterministic evaluation harness gates.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_software_factory_eloquence_spec_and_pr",
                        "domain_a": "software_factory",
                        "domain_b": "eloquence",
                        "type": "operational_bridge",
                        "hall": "methodological",
                        "weight": 0.89,
                        "bidirectional": True,
                        "corpus_lending": ["eloquence", "quality"],
                        "boundary_object": "EvidenceBundle Human Audit & 3-Part PR-Merge-Danger Prose",
                        "node_a": "domains/software_factory/ccm/README.md",
                        "node_b": "domains/eloquence/ccm/README.md",
                        "description": "Routes EvidenceBundle summaries, SDD specs, and PR descriptions through Eloquence anti-slop and orthography gates.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                ],
                "description": (
                    "Technical prose quality, Diataxis isolation, ASD-STE100 clarity, "
                    "and publication witness receipts."
                ),
            }
        ]

    @hookimpl
    def register_host_assets(self) -> dict[str, Any]:
        """Register bounded host IDE skills, governance rules, and workflows."""
        return {
            "pack": PACK_NAME,
            "protocol": PACK_PROTOCOL,
            "max_hook_chars": MAX_HOOK_CHARS,
            "skills": ["skills/eloquence/SKILL.md"],
            "rules": ["rules/eloquence-governance.md"],
            "agents": [],
            "workflows": ["workflows/eloquence_flow.yaml"],
            "hooks": [],
        }

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Register Open Factory Spec production line metadata."""
        return [
            {
                "id": "eloquence-line",
                "line_id": "eloquence-line",
                "name": "eloquence-line",
                "pack": PACK_NAME,
                "factory_spec": "factory.yaml",
                "spec": "factory.yaml",
                "ofs_version": "ofs/v1",
                "archetype": "harness-pack-public",
                "stages": [
                    "intake",
                    "spec",
                    "qloom-wave",
                    "implement",
                    "holdout-qa",
                    "doc-publish",
                    "release",
                ],
                "private_quarantined": False,
                "allow_public_release": True,
            }
        ]

    @hookimpl
    def register_workflows(self) -> list[dict[str, Any]]:
        """Register eloquence_doc_publication_flow workflow descriptor."""
        return [
            {
                "id": "eloquence_doc_publication_flow",
                "pack": PACK_NAME,
                "protocol": PACK_PROTOCOL,
                "spec": "workflows/eloquence_flow.yaml",
            }
        ]


__all__ = [
    "MAX_HOOK_CHARS",
    "PACK_NAME",
    "PACK_PROTOCOL",
    "PACK_SLUG",
    "PACK_VERSION",
    "EloquencePackPlugin",
    "analyze_williams_cohesion_and_passive",
    "audit_eloquence",
    "audit_eloquence_with_bridge",
    "classify_diataxis_register",
    "emit_quipu_receipt",
    "lint_anti_slop_21",
    "probe_eloquence_bridges",
    "query_eloquence_vault",
    "score_ste100_clarity",
]
