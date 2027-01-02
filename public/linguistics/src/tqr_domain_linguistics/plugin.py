"""Self-contained harness-pack/v1 plugin for English CNL, orthography, and Markov drift."""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import math
import re
from collections import Counter
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any, TypeVar, cast

PACK_NAME = "linguistics"
PACK_SLUG = "linguistics"
PACK_VERSION = "2.6.0"
PACK_PROTOCOL = "harness-pack/v1.1"
MAX_HOOK_CHARS = 8000
_IMPL_ATTR = "_harness_pack_v1_impl"

_F = TypeVar("_F", bound=Callable[..., Any])

_FENCED_CODE_RE = re.compile(r"```.*?```", re.DOTALL)
_INLINE_CODE_RE = re.compile(r"`[^`]+`")
_WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9'-]*")
_ALPHA_TOKEN_RE = re.compile(r"[A-Za-z]{2,}")
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+|\n+")
_DUPLICATE_WORD_RE = re.compile(r"\b([A-Za-z]{2,})\s+\1\b", re.IGNORECASE)
_DOUBLE_SPACE_RE = re.compile(r"(?<=\S)  +(?=\S)")
_MISSING_SPACE_PUNCT_RE = re.compile(r"(?<=[a-z])[.!?][A-Z]")
_SMART_PUNCT_RE = re.compile("[\u2014\u2018\u2019\u201c\u201d]")
_EXCEPTION_CLAUSE_RE = re.compile(r"\b(?:except|unless|only\s+if)\b", re.IGNORECASE)
_MODAL_RE = re.compile(r"\b(?:must\s+not|shall\s+not|must|shall|should|may)\b", re.IGNORECASE)
_PASSIVE_VOICE_RE = re.compile(
    r"\b(?:am|is|are|was|were|be|been|being)\s+"
    r"(?:(?:not|never|always|often|currently|already|usually)\s+)?"
    r"(?:[a-z]{3,}ed|built|chosen|done|drawn|driven|found|given|held|known|made|"
    r"paid|put|read|run|said|seen|sent|set|shown|spoken|taken|told|written)\b",
    re.IGNORECASE,
)

_CANON_SPELLING_MAP: dict[str, str] = {
    "accomodate": "accommodate",
    "definately": "definitely",
    "enviroment": "environment",
    "occured": "occurred",
    "recieve": "receive",
    "refered": "referred",
    "seperate": "separate",
    "teh": "the",
    "untill": "until",
    "wiht": "with",
}
_CANON_SPELLING_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = tuple(
    (re.compile(rf"\b{re.escape(bad)}\b", re.IGNORECASE), good)
    for bad, good in _CANON_SPELLING_MAP.items()
)

_DEFAULT_SAMPLE_TEXT = (
    "Run orthography checks before publishing technical specifications. "
    "Clear sentences keep terminology consistent across every repository."
)
_DEFAULT_BASELINE_CORPUS = (
    "harness pack protocol defines registry hooks and deterministic schema checks "
    "protocol defines registry validation and schema checks across modules"
)
_DEFAULT_TARGET_CORPUS = (
    "harness pack protocol defines registry hooks and deterministic schema checks "
    "protocol defines registry verification and schema checks across modules"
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


def _canonical_sha256(payload: Mapping[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def _strip_code_blocks(text: str) -> str:
    return _FENCED_CODE_RE.sub("", text)


def _extract_sentences(text: str) -> list[str]:
    cleaned = _INLINE_CODE_RE.sub("code", _strip_code_blocks(text))
    sentences: list[str] = []
    for chunk in _SENTENCE_SPLIT_RE.split(cleaned):
        candidate = chunk.strip().lstrip("#*-0123456789. ").strip()
        if candidate and len(_WORD_RE.findall(candidate)) >= 2:
            sentences.append(candidate)
    return sentences


def check_cnl_ste100(
    text: str,
    *,
    max_sentence_words: int = 20,
) -> dict[str, Any]:
    """Check English Controlled Natural Language sentence length and active voice."""
    if max_sentence_words <= 0:
        raise ValueError("max_sentence_words must be strictly positive.")

    prose = _strip_code_blocks(text)
    sentences = _extract_sentences(prose)
    long_sentences: list[dict[str, Any]] = []
    for idx, sentence in enumerate(sentences, start=1):
        count = len(_WORD_RE.findall(sentence))
        if count > max_sentence_words:
            long_sentences.append(
                {
                    "sentence_index": idx,
                    "word_count": count,
                    "limit": max_sentence_words,
                }
            )

    passive_findings: list[dict[str, Any]] = []
    for lineno, line in enumerate(prose.splitlines(), start=1):
        clean_line = _INLINE_CODE_RE.sub("", line)
        for match in _PASSIVE_VOICE_RE.finditer(clean_line):
            passive_findings.append({"line": lineno, "match": match.group(0)})

    penalty = len(long_sentences) * 8.0 + len(passive_findings) * 12.0
    score = round(max(0.0, 100.0 - penalty), 2)
    passed = len(long_sentences) == 0 and len(passive_findings) == 0

    result: dict[str, Any] = {
        "standard": "CNL/ASD-STE100",
        "max_sentence_words": max_sentence_words,
        "sentence_count": len(sentences),
        "long_sentences_count": len(long_sentences),
        "long_sentences": long_sentences,
        "passive_voice_hits": len(passive_findings),
        "passive_findings": passive_findings,
        "score": score,
        "passed": passed,
    }
    result["receipt_sha256"] = _canonical_sha256(result)
    return result


def check_orthography_and_typography(text: str) -> dict[str, Any]:
    """Run deterministic English orthography and typography checks."""
    prose = _strip_code_blocks(text)
    findings: list[dict[str, Any]] = []
    normalized_lines: list[str] = []

    for lineno, line in enumerate(prose.splitlines(), start=1):
        clean_line = _INLINE_CODE_RE.sub("", line)

        for dup in _DUPLICATE_WORD_RE.finditer(clean_line):
            findings.append(
                {
                    "rule_id": "ORTHO-001",
                    "line": lineno,
                    "message": f"Repeated adjacent word '{dup.group(1)}'.",
                }
            )

        if _DOUBLE_SPACE_RE.search(clean_line):
            findings.append(
                {
                    "rule_id": "ORTHO-002",
                    "line": lineno,
                    "message": "Multiple consecutive spaces detected inside prose line.",
                }
            )

        if clean_line.count("(") != clean_line.count(")") or clean_line.count("[") != clean_line.count("]"):
            findings.append(
                {
                    "rule_id": "ORTHO-003",
                    "line": lineno,
                    "message": "Unbalanced parentheses or brackets detected.",
                }
            )

        if _SMART_PUNCT_RE.search(clean_line):
            findings.append(
                {
                    "rule_id": "ORTHO-004",
                    "line": lineno,
                    "message": "Non-ASCII em-dash or curly quote detected; use plain ASCII punctuation.",
                }
            )

        for word_match in _WORD_RE.finditer(clean_line):
            raw_word = word_match.group(0)
            lowered = raw_word.lower()
            if lowered in _CANON_SPELLING_MAP:
                findings.append(
                    {
                        "rule_id": "ORTHO-005",
                        "line": lineno,
                        "message": (
                            f"Spelling deviation '{raw_word}'; "
                            f"use '{_CANON_SPELLING_MAP[lowered]}'."
                        ),
                    }
                )

        if _MISSING_SPACE_PUNCT_RE.search(clean_line):
            findings.append(
                {
                    "rule_id": "ORTHO-006",
                    "line": lineno,
                    "message": "Missing space after sentence punctuation.",
                }
            )

        fixed = _DOUBLE_SPACE_RE.sub(" ", line)
        fixed = fixed.replace("\u2014", " - ")
        fixed = fixed.replace("\u201c", '"').replace("\u201d", '"')
        fixed = fixed.replace("\u2018", "'").replace("\u2019", "'")
        fixed = _DUPLICATE_WORD_RE.sub(r"\1", fixed)
        for pattern, good in _CANON_SPELLING_PATTERNS:
            fixed = pattern.sub(good, fixed)
        normalized_lines.append(fixed)

    normalized_text = "\n".join(normalized_lines)
    result: dict[str, Any] = {
        "engine": "orthography_typography_v1",
        "finding_count": len(findings),
        "findings": findings,
        "passed": len(findings) == 0,
        "normalized_text": normalized_text,
    }
    result["receipt_sha256"] = _canonical_sha256(result)
    return result


def _bigram_distribution(text: str) -> dict[str, float]:
    tokens = [tok.lower() for tok in _ALPHA_TOKEN_RE.findall(_strip_code_blocks(text))]
    if len(tokens) < 2:
        return {}
    counts: Counter[str] = Counter(
        f"{tokens[idx]}->{tokens[idx + 1]}" for idx in range(len(tokens) - 1)
    )
    total = float(sum(counts.values()))
    return {bigram: count / total for bigram, count in counts.items()}


def detect_markov_terminology_drift(
    baseline_text: str,
    target_text: str,
    *,
    threshold: float = 0.35,
) -> dict[str, Any]:
    """Compute first-order Markov bigram Jensen-Shannon divergence between two texts."""
    if not math.isfinite(threshold) or not (0.0 < threshold <= 1.0):
        raise ValueError("threshold must lie in (0.0, 1.0].")

    p_dist = _bigram_distribution(baseline_text)
    q_dist = _bigram_distribution(target_text)
    if not p_dist or not q_dist:
        raise ValueError("Both baseline_text and target_text require at least two alphabetic words.")

    all_bigrams = sorted(set(p_dist) | set(q_dist))

    js_div = 0.0
    l1_sum = 0.0
    deltas: list[tuple[float, str, float, float]] = []

    for bigram in all_bigrams:
        p_val = p_dist.get(bigram, 0.0)
        q_val = q_dist.get(bigram, 0.0)
        m_val = 0.5 * (p_val + q_val)
        if p_val > 0.0 and m_val > 0.0:
            js_div += 0.5 * p_val * math.log2(p_val / m_val)
        if q_val > 0.0 and m_val > 0.0:
            js_div += 0.5 * q_val * math.log2(q_val / m_val)
        diff = abs(p_val - q_val)
        l1_sum += diff
        if diff > 0.0:
            deltas.append((diff, bigram, p_val, q_val))

    deltas.sort(key=lambda item: (-item[0], item[1]))
    top_drifted = [
        {
            "transition": bigram,
            "baseline_prob": round(p_val, 6),
            "target_prob": round(q_val, 6),
            "abs_delta": round(diff, 6),
        }
        for diff, bigram, p_val, q_val in deltas[:10]
    ]

    js_rounded = round(max(0.0, min(1.0, js_div)), 6)
    l1_rounded = round(0.5 * l1_sum, 6)
    drift_detected = js_rounded >= threshold

    result: dict[str, Any] = {
        "model": "first_order_markov_bigram",
        "baseline_unique_bigrams": len(p_dist),
        "target_unique_bigrams": len(q_dist),
        "novel_bigrams_count": len(set(q_dist) - set(p_dist)),
        "dropped_bigrams_count": len(set(p_dist) - set(q_dist)),
        "js_divergence": js_rounded,
        "l1_distance": l1_rounded,
        "threshold": round(threshold, 6),
        "drift_detected": drift_detected,
        "passed": not drift_detected,
        "top_drifted_transitions": top_drifted,
    }
    result["receipt_sha256"] = _canonical_sha256(result)
    return result


def _handle_linguistics_check(arguments: dict[str, Any]) -> dict[str, Any]:
    text = str(arguments.get("text", "")).strip()
    if not text:
        raise ValueError("Parameter 'text' must be a non-empty string.")
    max_words = int(arguments.get("max_sentence_words", 20))
    ortho = check_orthography_and_typography(text)
    cnl = check_cnl_ste100(text, max_sentence_words=max_words)
    return {
        "pack": PACK_NAME,
        "passed": bool(ortho["passed"] and cnl["passed"]),
        "orthography": ortho,
        "cnl": cnl,
    }


def _handle_linguistics_drift(arguments: dict[str, Any]) -> dict[str, Any]:
    baseline_text = str(arguments.get("baseline_text", "")).strip()
    target_text = str(arguments.get("target_text", "")).strip()
    if not baseline_text or not target_text:
        raise ValueError("Parameters 'baseline_text' and 'target_text' must be non-empty.")
    threshold = float(arguments.get("threshold", 0.35))
    drift = detect_markov_terminology_drift(baseline_text, target_text, threshold=threshold)
    return {"pack": PACK_NAME, "passed": drift["passed"], "drift": drift}


def _resolve_text_input(args: argparse.Namespace) -> tuple[str, bool]:
    file_arg = getattr(args, "file", None)
    if file_arg is not None:
        return Path(str(file_arg)).read_text(encoding="utf-8"), False
    text_arg = getattr(args, "text", None)
    if isinstance(text_arg, str) and text_arg.strip():
        return text_arg, False
    return _DEFAULT_SAMPLE_TEXT, True


def query_linguistics_vault(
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


def discover_context_codecs(registry: Any | None = None) -> list[dict[str, Any]]:
    """Dynamically discover mounted ContextCodec plugins via tqr.sdk without hardcoding codecs."""
    import importlib

    try:
        bridges_mod = importlib.import_module("tqr.sdk.bridges")
    except (ImportError, ModuleNotFoundError):
        return []
    collector = getattr(bridges_mod, "collect_context_codecs", None)
    if not (callable(collector) and registry is not None):
        return []
    try:
        raw = collector(registry)
    except Exception as exc:
        logging.getLogger(__name__).warning("discover_context_codecs failed: %s", exc)
        return []
    if not isinstance(raw, list):
        return []
    return [
        {
            "codec_id": str(item.get("codec_id") or item.get("id") or item.get("name") or ""),
            "pack": str(item.get("pack") or ""),
            "version": str(item.get("version") or ""),
            "media_type": str(item.get("media_type") or ""),
            "extensions": list(item.get("extensions") or []),
            "description": str(item.get("description") or ""),
        }
        for item in raw
        if isinstance(item, Mapping)
    ]


def probe_orthography_bridge(*, force_fallback: bool = False) -> dict[str, Any]:
    """Probe optional orthography sibling bridge via tqr.bridges.siblings with stdlib fallback."""
    fallback: dict[str, Any] = {
        "pack": PACK_NAME,
        "bridge": "orthography",
        "available": False,
        "backend": "stdlib_fallback",
    }
    if force_fallback:
        return fallback
    try:
        from tqr.bridges.siblings import probe_sibling_bridges
    except (ImportError, ModuleNotFoundError):
        return fallback
    try:
        probed = probe_sibling_bridges(force_fallback=False)
        entry = probed.get("orthography")
        if isinstance(entry, dict):
            avail = bool(entry.get("available", False))
            return {
                "pack": PACK_NAME,
                "bridge": "orthography",
                "available": avail,
                "backend": str(entry.get("backend", "orthography" if avail else "stdlib_fallback")),
                "details": entry,
            }
        return fallback
    except Exception as exc:
        logging.getLogger(__name__).warning("probe_orthography_bridge failed: %s", exc)
        return {**fallback, "status": "error", "error": f"{type(exc).__name__}: {exc}"}


def check_orthography_with_bridge(
    text: str,
    *,
    force_fallback: bool = False,
) -> dict[str, Any]:
    """Run orthography check delegating optionally through tqr.bridges.siblings."""
    baseline = check_orthography_and_typography(text)
    bridge_meta = probe_orthography_bridge(force_fallback=force_fallback)
    if not force_fallback:
        try:
            from tqr.bridges.siblings import bridge_orthography_check
        except (ImportError, ModuleNotFoundError):
            bridge_orthography_check = None  # type: ignore[assignment]
        if bridge_orthography_check is not None:
            try:
                bridged = bridge_orthography_check(text)
                if isinstance(bridged, dict) and "passed" in bridged:
                    baseline["bridge_backend"] = str(bridged.get("backend", bridge_meta["backend"]))
                    baseline["bridge_available"] = bool(bridge_meta["available"])
                    return baseline
            except Exception as exc:
                logging.getLogger(__name__).warning("bridge_orthography_check failed: %s", exc)
                baseline["bridge_status"] = "error"
                baseline["bridge_error"] = f"{type(exc).__name__}: {exc}"
    baseline["bridge_backend"] = str(bridge_meta["backend"])
    baseline["bridge_available"] = bool(bridge_meta["available"])
    return baseline


def normalize_convergence_text(text: str) -> dict[str, Any]:
    """Normalize text deterministically and verify P(P(x)) == P(x) idempotence (L_cyc = 1)."""
    first = check_orthography_and_typography(text)
    norm_1 = str(first["normalized_text"]).strip()
    second = check_orthography_and_typography(norm_1)
    norm_2 = str(second["normalized_text"]).strip()
    idempotent = norm_1 == norm_2
    result: dict[str, Any] = {
        "engine": "convergence_normalizer_v1",
        "changed": norm_1 != text.strip(),
        "idempotent": idempotent,
        "cycle_length": 1 if idempotent else 2,
        "normalized_text": norm_1,
        "exception_depth": len(_EXCEPTION_CLAUSE_RE.findall(norm_1)),
        "modals": sorted({m.group(0).upper() for m in _MODAL_RE.finditer(norm_1)}),
        "passed": idempotent,
    }
    result["receipt_sha256"] = _canonical_sha256(result)
    return result


def verify_convergence(
    anchor: str,
    candidate: str,
    *,
    max_expansion_ratio: float = 1.15,
) -> dict[str, Any]:
    """Verify idempotence, word expansion ratio, and EXCEPT/UNLESS depth preservation."""
    if not math.isfinite(max_expansion_ratio) or max_expansion_ratio <= 0.0:
        raise ValueError("max_expansion_ratio must be positive and finite.")
    anchor_words = _WORD_RE.findall(_strip_code_blocks(anchor))
    cand_words = _WORD_RE.findall(_strip_code_blocks(candidate))
    if not anchor_words or not cand_words:
        raise ValueError("Both anchor and candidate must contain at least one word.")

    norm_cand = normalize_convergence_text(candidate)
    anchor_exc = len(_EXCEPTION_CLAUSE_RE.findall(anchor))
    cand_exc = len(_EXCEPTION_CLAUSE_RE.findall(candidate))
    exception_depth_preserved = anchor_exc == cand_exc

    ratio = len(cand_words) / float(len(anchor_words))
    expansion_within_bound = ratio <= max_expansion_ratio
    idempotent = bool(norm_cand["idempotent"])
    passed = idempotent and exception_depth_preserved and expansion_within_bound
    l_cyc_score = 1.0 if passed else (0.5 if idempotent else 0.0)

    result: dict[str, Any] = {
        "engine": "convergence_verifier_v1",
        "anchor_words": len(anchor_words),
        "candidate_words": len(cand_words),
        "word_expansion_ratio": round(ratio, 4),
        "max_expansion_ratio": round(max_expansion_ratio, 4),
        "expansion_within_bound": expansion_within_bound,
        "anchor_exception_depth": anchor_exc,
        "candidate_exception_depth": cand_exc,
        "exception_depth_preserved": exception_depth_preserved,
        "idempotent": idempotent,
        "cycle_length": int(norm_cand["cycle_length"]),
        "l_cyc_score": l_cyc_score,
        "passed": passed,
    }
    result["receipt_sha256"] = _canonical_sha256(result)
    return result


def _cmd_orthography_cli(args: argparse.Namespace) -> int:
    action = str(getattr(args, "orthography_action", "") or "check")
    as_json = bool(getattr(args, "json", False))
    strict = bool(getattr(args, "strict", False))

    if action == "bridge":
        result = probe_orthography_bridge(force_fallback=bool(getattr(args, "fallback", False)))
        if as_json:
            print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=True))
        else:
            print(f"[orthography bridge] backend={result['backend']}")
        return 0

    if action == "drift":
        base = getattr(args, "baseline", None) or _DEFAULT_BASELINE_CORPUS
        targ = getattr(args, "target", None) or _DEFAULT_TARGET_CORPUS
        threshold = float(getattr(args, "threshold", 0.35))
        result = detect_markov_terminology_drift(str(base), str(targ), threshold=threshold)
        result["dry_run_sample"] = getattr(args, "baseline", None) is None
    elif action == "cnl":
        text, used_sample = _resolve_text_input(args)
        max_words = int(getattr(args, "max_words", 20))
        result = check_cnl_ste100(text, max_sentence_words=max_words)
        result["dry_run_sample"] = used_sample
    else:
        text, used_sample = _resolve_text_input(args)
        ortho = check_orthography_with_bridge(text)
        cnl = check_cnl_ste100(text)
        result = {
            "pack": PACK_NAME,
            "action": "check",
            "passed": bool(ortho["passed"] and cnl["passed"]),
            "orthography": ortho,
            "cnl": cnl,
            "dry_run_sample": used_sample,
        }

    if as_json:
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=True))
    else:
        status = "PASS" if result["passed"] else "FAIL"
        print(f"[orthography {action}] {status}")

    if strict and not result["passed"]:
        return 1
    return 0


def _cmd_linguistics_cli(args: argparse.Namespace) -> int:
    action = str(getattr(args, "linguistics_action", "") or "status")
    as_json = bool(getattr(args, "json", False))
    strict = bool(getattr(args, "strict", False))

    if action == "check":
        text, used_sample = _resolve_text_input(args)
        ortho = check_orthography_with_bridge(text)
        cnl = check_cnl_ste100(text)
        result: dict[str, Any] = {
            "pack": PACK_NAME,
            "action": "check",
            "passed": bool(ortho["passed"] and cnl["passed"]),
            "orthography": ortho,
            "cnl": cnl,
            "dry_run_sample": used_sample,
        }
    elif action == "drift":
        base = getattr(args, "baseline", None) or _DEFAULT_BASELINE_CORPUS
        targ = getattr(args, "target", None) or _DEFAULT_TARGET_CORPUS
        result = detect_markov_terminology_drift(
            str(base), str(targ), threshold=float(getattr(args, "threshold", 0.35))
        )
    elif action == "bridge":
        result = probe_orthography_bridge(force_fallback=bool(getattr(args, "fallback", False)))
    elif action == "search":
        result = query_linguistics_vault(
            query=str(getattr(args, "query", "terminology")),
            limit=int(getattr(args, "limit", 10)),
        )
    else:
        result = {
            "pack": PACK_NAME,
            "version": PACK_VERSION,
            "protocol": PACK_PROTOCOL,
            "commands": ["check", "drift", "bridge", "search", "status"],
            "status": "ready",
        }

    if as_json:
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=True))
    else:
        print(f"[linguistics {action}] ok")
    if strict and result.get("passed") is False:
        return 1
    return 0


def _cmd_convergence_cli(args: argparse.Namespace) -> int:
    action = str(getattr(args, "convergence_action", "") or "normalize")
    as_json = bool(getattr(args, "json", False))
    strict = bool(getattr(args, "strict", False))

    if action == "verify":
        anchor = str(
            getattr(args, "anchor", None)
            or "Operators MUST check receipts unless an emergency halt applies."
        )
        candidate = str(getattr(args, "candidate", None) or anchor)
        result = verify_convergence(
            anchor,
            candidate,
            max_expansion_ratio=float(getattr(args, "max_expansion_ratio", 1.15)),
        )
    else:
        text, _used_sample = _resolve_text_input(args)
        result = normalize_convergence_text(text)

    if as_json:
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=True))
    else:
        status = "PASS" if result["passed"] else "FAIL"
        print(f"[convergence {action}] {status} cycle_length={result['cycle_length']}")
    if strict and not result["passed"]:
        return 1
    return 0


def _build_fastapi_router() -> Any | None:
    """Build the FastAPI APIRouter for /api/v1/packs/linguistics/*."""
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
                "cnl_ste100_checker",
                "orthography_typography_engine",
                "markov_terminology_drift",
            ],
            "endpoints": ["/status", "/orthography", "/drift"],
        }

    @router.post("/orthography")
    def orthography_endpoint(payload: dict[str, Any]) -> dict[str, Any]:
        try:
            return _handle_linguistics_check(payload)
        except (ValueError, TypeError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @router.post("/drift")
    def drift_endpoint(payload: dict[str, Any]) -> dict[str, Any]:
        try:
            return _handle_linguistics_drift(payload)
        except (ValueError, TypeError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    return router


class LinguisticsPackPlugin:
    """HarnessPack v1 plugin for English CNL, orthography, typography, and Markov drift."""

    name = PACK_NAME
    version = PACK_VERSION
    tier = "public"
    pack_protocol = PACK_PROTOCOL
    private_quarantined = False
    allow_public_release = True

    @hookimpl
    def register_cli_commands(self, subparsers: Any) -> list[str]:
        """Attach the `orthography` CLI subcommand (`check`, `cnl`, `drift`, `--json`)."""
        p_ortho = subparsers.add_parser(
            "orthography",
            help="Run deterministic English orthography, CNL/STE100, and Markov drift checks.",
        )
        p_ortho.add_argument(
            "--json",
            action="store_true",
            default=argparse.SUPPRESS,
            help="Emit JSON output.",
        )
        p_ortho.set_defaults(func=_cmd_orthography_cli)

        ortho_sub = p_ortho.add_subparsers(dest="orthography_action")

        p_check = ortho_sub.add_parser(
            "check",
            help="Check orthography, typography, and CNL active-voice compliance.",
        )
        p_check.add_argument("--text", type=str, default=None, help="Inline text to inspect.")
        p_check.add_argument("--file", type=Path, default=None, help="File path to inspect.")
        p_check.add_argument("--strict", action="store_true", help="Exit 1 when violations exist.")
        p_check.add_argument(
            "--json",
            action="store_true",
            default=argparse.SUPPRESS,
            help="Emit structured JSON report.",
        )
        p_check.set_defaults(func=_cmd_orthography_cli)

        p_cnl = ortho_sub.add_parser(
            "cnl",
            help="Check Controlled Natural Language sentence length and active voice.",
        )
        p_cnl.add_argument("--text", type=str, default=None, help="Inline text to inspect.")
        p_cnl.add_argument("--file", type=Path, default=None, help="File path to inspect.")
        p_cnl.add_argument("--max-words", type=int, default=20, help="Max words per sentence.")
        p_cnl.add_argument("--strict", action="store_true", help="Exit 1 when violations exist.")
        p_cnl.add_argument(
            "--json",
            action="store_true",
            default=argparse.SUPPRESS,
            help="Emit structured JSON report.",
        )
        p_cnl.set_defaults(func=_cmd_orthography_cli)

        p_drift = ortho_sub.add_parser(
            "drift",
            help="Measure Markov bigram terminology drift between baseline and target texts.",
        )
        p_drift.add_argument("--baseline", type=str, default=None, help="Baseline corpus text.")
        p_drift.add_argument("--target", type=str, default=None, help="Target corpus text.")
        p_drift.add_argument("--threshold", type=float, default=0.35, help="JS divergence limit.")
        p_drift.add_argument("--strict", action="store_true", help="Exit 1 when drift exceeds limit.")
        p_drift.add_argument(
            "--json",
            action="store_true",
            default=argparse.SUPPRESS,
            help="Emit structured JSON report.",
        )
        p_drift.set_defaults(func=_cmd_orthography_cli)

        p_obridge = ortho_sub.add_parser(
            "bridge",
            help="Inspect optional orthography sibling bridge.",
        )
        p_obridge.add_argument("--fallback", action="store_true")
        p_obridge.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_obridge.set_defaults(func=_cmd_orthography_cli)

        p_ling = subparsers.add_parser(
            "linguistics",
            help="Inspect linguistics domain status, checks, drift, and corpus vault.",
        )
        p_ling.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_ling.set_defaults(func=_cmd_linguistics_cli)
        ling_sub = p_ling.add_subparsers(dest="linguistics_action")

        p_lcheck = ling_sub.add_parser("check", help="Run orthography and CNL lint.")
        p_lcheck.add_argument("--text", type=str, default=None)
        p_lcheck.add_argument("--file", type=Path, default=None)
        p_lcheck.add_argument("--strict", action="store_true")
        p_lcheck.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_lcheck.set_defaults(func=_cmd_linguistics_cli)

        p_ldrift = ling_sub.add_parser("drift", help="Run Markov terminology-drift audit.")
        p_ldrift.add_argument("--baseline", type=str, default=None)
        p_ldrift.add_argument("--target", type=str, default=None)
        p_ldrift.add_argument("--threshold", type=float, default=0.35)
        p_ldrift.add_argument("--strict", action="store_true")
        p_ldrift.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_ldrift.set_defaults(func=_cmd_linguistics_cli)

        p_lbridge = ling_sub.add_parser("bridge", help="Inspect optional orthography bridge.")
        p_lbridge.add_argument("--fallback", action="store_true")
        p_lbridge.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_lbridge.set_defaults(func=_cmd_linguistics_cli)

        p_lsearch = ling_sub.add_parser("search", help="Query read-only linguistic FTS5 vault.")
        p_lsearch.add_argument("--query", default="terminology")
        p_lsearch.add_argument("--limit", type=int, default=10)
        p_lsearch.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_lsearch.set_defaults(func=_cmd_linguistics_cli)

        p_lstat = ling_sub.add_parser("status", help="Show linguistics pack status.")
        p_lstat.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_lstat.set_defaults(func=_cmd_linguistics_cli)

        p_conv = subparsers.add_parser(
            "convergence",
            help="Normalize text idempotently (P^2 = P) and verify EXCEPT/UNLESS convergence.",
        )
        p_conv.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_conv.set_defaults(func=_cmd_convergence_cli)
        conv_sub = p_conv.add_subparsers(dest="convergence_action")

        p_cnorm = conv_sub.add_parser("normalize", help="Normalize text and verify L_cyc = 1.")
        p_cnorm.add_argument("--text", type=str, default=None)
        p_cnorm.add_argument("--file", type=Path, default=None)
        p_cnorm.add_argument("--strict", action="store_true")
        p_cnorm.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_cnorm.set_defaults(func=_cmd_convergence_cli)

        p_cver = conv_sub.add_parser(
            "verify",
            help="Verify anchor/candidate expansion bound and exception-depth preservation.",
        )
        p_cver.add_argument("--anchor", type=str, default=None)
        p_cver.add_argument("--candidate", type=str, default=None)
        p_cver.add_argument("--max-expansion-ratio", type=float, default=1.15)
        p_cver.add_argument("--strict", action="store_true")
        p_cver.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        p_cver.set_defaults(func=_cmd_convergence_cli)

        return ["orthography", "linguistics", "convergence"]

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose linguistics_check and linguistics_drift over JSON-RPC 2.0 MCP."""
        return [
            {
                "name": "linguistics_check",
                "description": (
                    "Check English orthography, ASCII typography, and CNL/ASD-STE100 "
                    "sentence length and active voice."
                ),
                "inputSchema": {
                    "type": "object",
                    "required": ["text"],
                    "properties": {
                        "text": {"type": "string"},
                        "max_sentence_words": {"type": "integer"},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_linguistics_check,
                "source": PACK_NAME,
            },
            {
                "name": "linguistics_drift",
                "description": (
                    "Detect first-order Markov bigram terminology drift using "
                    "Jensen-Shannon divergence between baseline and target corpora."
                ),
                "inputSchema": {
                    "type": "object",
                    "required": ["baseline_text", "target_text"],
                    "properties": {
                        "baseline_text": {"type": "string"},
                        "target_text": {"type": "string"},
                        "threshold": {"type": "number"},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_linguistics_drift,
                "source": PACK_NAME,
            },
        ]

    @hookimpl
    def register_fastapi_routers(self) -> list[Any]:
        """Mount /api/v1/packs/linguistics/{status,orthography,drift}."""
        router = _build_fastapi_router()
        if router is None:
            return []
        return [(PACK_SLUG, router)]

    @hookimpl
    def register_workbench_views(self) -> list[dict[str, Any]]:
        """Register Linguistics Workbench UI tab descriptor."""
        return [
            {
                "id": "pack-linguistics",
                "label": "Linguistics",
                "route": "#view=pack-linguistics",
                "endpoint": "/api/v1/packs/linguistics/status",
                "pack": PACK_NAME,
                "description": (
                    "CNL/ASD-STE100 sentence checker, English orthography rules, "
                    "and Markov terminology-drift detector."
                ),
            }
        ]

    @hookimpl
    def register_data_vaults(self) -> list[dict[str, Any]]:
        """Declare read-only linguistic FTS5 data vault."""
        return [
            {
                "vault_id": "linguistics_corpus_vault",
                "relative_path": "vaults/linguistics",
                "pack": PACK_NAME,
                "tier": "public",
                "read_only": True,
                "engine": "sqlite_fts5",
                "source_index": "eloquence_library_fts",
                "source_relpath": "var/indexes/eloquence_library_fts.db",
                "env_var": "TQR_LINGUISTICS_CORPUS_FTS",
                "description": (
                    "Read-only FTS5 index covering plain language, terminology, "
                    "orthography, and controlled syntax references."
                ),
            }
        ]

    @hookimpl
    def register_palace_wings(self) -> list[dict[str, Any]]:
        """Register the linguistics wing and canonical 8-field public Palace tunnels."""
        return [
            {
                "id": PACK_NAME,
                "name": "Linguistics Wing",
                "pack": PACK_NAME,
                "tier": "public",
                "halls": [
                    "methodological",
                    "evidentiary",
                    "verification_gate",
                    "formal_isomorphism",
                ],
                "tunnels": [
                    {
                        "id": "tunnel_coding_linguistics_ste100",
                        "domain_a": "coding",
                        "domain_b": "linguistics",
                        "type": "peer_association",
                        "hall": "methodological",
                        "weight": 0.82,
                        "bidirectional": True,
                        "corpus_lending": ["eloquence"],
                        "boundary_object": "ASD-STE100 Controlled Specs & Error Message Clarity",
                        "node_a": "domains/coding/software-engineering/README.md",
                        "node_b": "domains/linguistics/ccm/standards/overview.md",
                        "description": "Applies controlled technical English and EXCEPT/UNLESS AST invariance to specs.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_linguistics_science_philology_corpus",
                        "domain_a": "linguistics",
                        "domain_b": "science",
                        "type": "operational_bridge",
                        "hall": "evidentiary",
                        "weight": 0.95,
                        "bidirectional": True,
                        "corpus_lending": ["science", "eloquence"],
                        "boundary_object": "Ukrainian Philology Corpus, IUPAC/ICZN/HGNC & Historical Lexicography Guard",
                        "node_a": "domains/linguistics/ccm/standards/overview.md",
                        "node_b": "domains/science/ccm/rules_full/science-governance-full.md",
                        "description": "Lends Science FTS5 philology and scientific nomenclature collections to Linguistics.",
                        "schema_version": "palace.tunnels/2.0",
                    },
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
                        "id": "tunnel_linguistics_quality_iso_plain_language",
                        "domain_a": "linguistics",
                        "domain_b": "quality",
                        "type": "governance_gate",
                        "hall": "verification_gate",
                        "weight": 0.85,
                        "bidirectional": True,
                        "corpus_lending": ["quality", "eloquence"],
                        "boundary_object": "ISO 24495 Plain Language & ISO 9001 Documented Information",
                        "node_a": "domains/linguistics/ccm/README.md",
                        "node_b": "domains/quality/ccm/standards/standard_edition_precedence_and_migration.md",
                        "description": "Connects linguistic clarity norms with ISO quality documentation standards.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_okf_linguistics_cnl_standard",
                        "domain_a": "okf",
                        "domain_b": "linguistics",
                        "type": "operational_bridge",
                        "hall": "formal_isomorphism",
                        "weight": 0.90,
                        "bidirectional": True,
                        "corpus_lending": ["eloquence", "science"],
                        "boundary_object": "ASD-STE100 Controlled Natural Language <-> OKF Normative Grammar",
                        "node_a": "okf/standards/asd-ste100.md",
                        "node_b": "domains/linguistics/ccm/README.md",
                        "description": "Aligns Controlled Natural Language specifications with multilingual semantic invariance standards.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_linguistics_decision_formal_logic_ast",
                        "domain_a": "linguistics",
                        "domain_b": "decision_making",
                        "type": "operational_bridge",
                        "hall": "formal_isomorphism",
                        "weight": 0.89,
                        "bidirectional": True,
                        "corpus_lending": ["science", "eloquence"],
                        "boundary_object": "EXCEPT/UNLESS Deontic Logic AST <-> Formal Decision Calculi",
                        "node_a": "domains/linguistics/ccm/standards/overview.md",
                        "node_b": "domains/decision_making/ccm/standards/philosophical_and_formal_logic_decision_systems.md",
                        "description": "Maps linguistic exception clauses into unambiguous formal logic decision trees.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                ],
                "description": (
                    "Controlled Natural Language enforcement, orthography rules, "
                    "and Markov terminology drift."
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
            "skills": ["skills/linguistics/SKILL.md"],
            "rules": ["rules/linguistics-governance.md"],
            "agents": [],
            "workflows": ["workflows/linguistics_flow.yaml"],
            "hooks": [],
        }

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Register Open Factory Spec production line metadata."""
        return [
            {
                "id": "linguistics-line",
                "line_id": "linguistics-line",
                "name": "linguistics-line",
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
        """Register declarative linguistics workflow formula."""
        return [
            {
                "id": "linguistics_flow",
                "pack": PACK_NAME,
                "protocol": PACK_PROTOCOL,
                "spec": "workflows/linguistics_flow.yaml",
            }
        ]


__all__ = [
    "MAX_HOOK_CHARS",
    "PACK_NAME",
    "PACK_PROTOCOL",
    "PACK_SLUG",
    "PACK_VERSION",
    "LinguisticsPackPlugin",
    "check_cnl_ste100",
    "check_orthography_and_typography",
    "check_orthography_with_bridge",
    "detect_markov_terminology_drift",
    "normalize_convergence_text",
    "probe_orthography_bridge",
    "query_linguistics_vault",
    "verify_convergence",
]
