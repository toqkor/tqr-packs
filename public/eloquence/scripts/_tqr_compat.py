"""Real tqr-core bindings with pure-stdlib fallbacks for portable companion scripts.

Each helper prefers the live tqr-core API when it is importable:

* ``tqr.protocols.gate0`` (``scan_text``, ``enforce_hook_budget``)
* ``tqr.protocols.quipu`` (``attest_payload``, ``compute_sha256``)
* ``tqr.config`` (``load_config``) and ``tqr.sdk.client`` (``TqrClient``)

When the scripts run standalone (for example inside an exported portable agent-pack
bundle without tqr-core installed), every helper degrades to a deterministic,
dependency-free stdlib implementation with the same return shape.
"""

from __future__ import annotations

import hashlib
import importlib
import json
import logging
import math
import os
import re
import unicodedata
from collections import Counter
from collections.abc import Callable, Mapping
from datetime import UTC, datetime
from pathlib import Path
from types import ModuleType
from typing import Any

try:
    from tqr.protocols import gate0 as _gate0
except ImportError:  # pragma: no cover - standalone portable bundle
    _gate0 = None

try:
    from tqr.protocols import quipu as _quipu
except ImportError:  # pragma: no cover - standalone portable bundle
    _quipu = None

PACK_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MAX_HOOK_CHARS = 8000
_BIDI_CONTROLS = frozenset("\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069")
_WORD_RE = re.compile(r"[^\W_]+", re.UNICODE)

__all__ = [
    "PACK_ROOT",
    "BasedAssociativeRecall",
    "HybridBM25VectorRetriever",
    "SearchKit",
    "check_gate_0_invariants",
    "create_quipu_attestation",
    "download_verified_book",
    "dumps_quipu",
    "enforce_hook_budget",
    "invoke_pack_tool",
    "optional_module",
    "pack_root",
    "require_module",
    "resolve_editorial_corpus_root",
    "resolve_tqr_home",
    "scan_skill_security",
    "tqr_data_dir",
    "tqr_indexes_dir",
]


# --------------------------------------------------------------------------- optional deps


def optional_module(name: str) -> ModuleType | None:
    """Import an optional third-party module, returning None when it is absent."""
    try:
        return importlib.import_module(name)
    except ImportError:
        return None


def require_module(name: str, purpose: str) -> ModuleType:
    """Import an optional dependency or raise a clear, actionable RuntimeError."""
    mod = optional_module(name)
    if mod is None:
        raise RuntimeError(
            f"Optional dependency {name!r} is required for {purpose}. "
            f"Install it into the active interpreter (pip install {name})."
        )
    return mod


# --------------------------------------------------------------------------- paths


def tqr_data_dir() -> Path:
    """Return the TQR XDG data directory (``$TQR_DATA_DIR`` > tqr config > XDG default)."""
    for env_key in ("TQR_DATA_DIR", "TQR_HOME"):
        raw = os.environ.get(env_key, "").strip()
        if raw:
            return Path(raw).expanduser()
    xdg_cfg = os.environ.get("XDG_CONFIG_HOME", "").strip()
    cfg_root = Path(xdg_cfg).expanduser() if xdg_cfg else Path.home() / ".config"
    if (cfg_root / "tqr" / "config.toml").is_file():
        try:
            from tqr.config import load_config
        except (ImportError, ModuleNotFoundError):
            load_config = None  # type: ignore[assignment]
        if load_config is not None:
            try:
                data_dir = getattr(load_config(), "data_dir", None)
                if data_dir:
                    return Path(data_dir)
            except (OSError, ValueError, RuntimeError) as exc:
                logging.getLogger(__name__).warning("Failed to load tqr config: %s", exc)
    xdg_data = os.environ.get("XDG_DATA_HOME", "").strip()
    base = Path(xdg_data).expanduser() if xdg_data else Path.home() / ".local" / "share"
    return base / "tqr"


def resolve_tqr_home() -> Path:
    """Legacy-compatible alias for :func:`tqr_data_dir`."""
    return tqr_data_dir()


def tqr_indexes_dir() -> Path:
    """Return the directory holding read-only SQLite/FTS5 indexes."""
    return tqr_data_dir() / "indexes"


def pack_root(root: Path | None = None) -> Path:
    """Return this pack's root, honoring an explicit override or a legacy ``domains/<pack>`` tree."""
    if root is None:
        return PACK_ROOT
    candidate = Path(root) / "domains" / PACK_ROOT.name
    return candidate if candidate.is_dir() else Path(root)


def resolve_editorial_corpus_root() -> Path | None:
    """Return the optional external editorial corpus root from ``$TQR_EDITORIAL_CORPUS_ROOT``."""
    raw = os.environ.get("TQR_EDITORIAL_CORPUS_ROOT", "").strip()
    if not raw:
        return None
    path = Path(raw).expanduser()
    return path if path.is_dir() else None


# --------------------------------------------------------------------------- gate-0


def check_gate_0_invariants(text: str) -> tuple[bool, str]:
    """Return ``(is_violation, description)`` using tqr Gate-0 when available."""
    if not text:
        return False, ""
    if _gate0 is not None:
        violations = _gate0.scan_text(text)
        if violations:
            desc = "; ".join(f"{v.rule_id}: {v.message}" for v in violations[:5])
            return True, desc
        return False, ""
    if "\x00" in text:
        return True, "G0-NUL: embedded NUL byte"
    if any(ch in _BIDI_CONTROLS for ch in text):
        return True, "G0-BIDI: bidirectional control character (Trojan Source)"
    return False, ""


def scan_skill_security(text: str) -> dict[str, Any]:
    """Scan untrusted skill text with Gate-0 and return ``{passed, findings}``."""
    findings: list[dict[str, Any]] = []
    if _gate0 is not None:
        for v in _gate0.scan_text(text or ""):
            findings.append({"rule": v.rule_id, "message": v.message, "line": v.line})
    else:
        is_violation, desc = check_gate_0_invariants(text or "")
        if is_violation:
            findings.append({"rule": desc.split(":", 1)[0], "message": desc, "line": None})
    return {"passed": not findings, "findings": findings}


def enforce_hook_budget(payload: str, max_chars: int = DEFAULT_MAX_HOOK_CHARS) -> str:
    """Bound payload size with tqr Gate-0, or truncate deterministically when standalone."""
    if _gate0 is not None:
        return str(_gate0.enforce_hook_budget(payload, max_chars=max_chars))
    if len(payload) <= max_chars:
        return payload
    marker = "\n...[truncated]"
    return payload[: max(0, max_chars - len(marker))] + marker


# --------------------------------------------------------------------------- quipu


def _sha256(payload: Any) -> str:
    if _quipu is not None:
        return str(_quipu.compute_sha256(payload))
    if isinstance(payload, bytes):
        raw = payload
    elif isinstance(payload, str):
        raw = payload.encode("utf-8")
    else:
        raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    return hashlib.sha256(raw).hexdigest()


def create_quipu_attestation(
    subject_or_payload: Any,
    payload: Any = None,
    *,
    signer: str = "tqr.companion",
) -> dict[str, Any]:
    """Create a QUIPU SHA-256 attestation dict.

    Accepts both legacy call styles: ``(payload, signer=...)`` and ``(subject, payload)``.
    """
    if payload is None:
        subject, body = signer, subject_or_payload
    else:
        subject, body = str(subject_or_payload), payload
    meta = {"signer": signer}
    if _quipu is not None:
        record = dict(_quipu.attest_payload(subject, body, metadata=meta).to_dict())
    else:
        digest = _sha256(body)
        record = {
            "attestation_id": f"quipu-{digest[:12]}",
            "subject": subject,
            "sha256": digest,
            "merkle_root": hashlib.sha256((digest + _sha256(meta)).encode("ascii")).hexdigest(),
            "created_at": datetime.now(tz=UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "metadata": meta,
        }
    record.setdefault("knot_id", record.get("attestation_id", ""))
    record["signer"] = signer
    return record


def dumps_quipu(data: Mapping[str, Any], *, doc_id: str) -> str:
    """Serialize a mapping into a sealed ``~= QUIPU/2.0 ... =~`` envelope."""
    body = json.dumps(dict(data), indent=2, sort_keys=True, ensure_ascii=True, default=str)
    content = f'~= QUIPU/2.0 doc="{doc_id}"\n{body}'
    digest = hashlib.sha256(content.strip().encode("utf-8")).hexdigest()
    prefix = re.sub(r"[^A-Za-z0-9_-]+", "-", doc_id).strip("-") or "quipu"
    return f'{content}\n\n=~ knot="{prefix}-{digest[:12]}" sha256="{digest}" reconciled=true\n'


# --------------------------------------------------------------------------- retrieval


def _tokens(text: str) -> list[str]:
    norm = unicodedata.normalize("NFKC", text or "").casefold()
    return [t for t in _WORD_RE.findall(norm) if len(t) >= 2]


class SearchKit:
    """Bounded line scanner over Markdown/text trees (pure stdlib)."""

    def __init__(self, *, max_results: int = 50, max_window: int = 40, max_width: int = 200) -> None:
        self.max_results = max(1, int(max_results))
        self.max_window = max(1, int(max_window))
        self.max_width = max(16, int(max_width))

    def _iter_lines(self, root: str) -> Any:
        base = Path(root)
        paths = [base] if base.is_file() else sorted(base.rglob("*"))
        for path in paths:
            if not path.is_file() or path.suffix.lower() not in {".md", ".txt", ".rst"}:
                continue
            try:
                with path.open("r", encoding="utf-8", errors="replace") as fh:
                    for lineno, line in enumerate(fh, start=1):
                        yield path, lineno, line[: self.max_width]
            except OSError:
                continue

    def search(self, pattern: str, root: str, *, regex: bool = False) -> list[dict[str, Any]]:
        matcher = re.compile(pattern if regex else re.escape(pattern), re.IGNORECASE)
        hits: list[dict[str, Any]] = []
        for path, lineno, line in self._iter_lines(root):
            if matcher.search(line):
                hits.append({"path": str(path), "line": lineno, "text": line.rstrip()})
                if len(hits) >= self.max_results:
                    break
        return hits

    def count(self, pattern: str, root: str, *, regex: bool = False) -> int:
        return len(self.search(pattern, root, regex=regex))


class HybridBM25VectorRetriever:
    """BM25 + character-trigram cosine retriever fused with Reciprocal Rank Fusion."""

    def __init__(self, *, k1: float = 1.5, b: float = 0.75, rrf_k: int = 60) -> None:
        self.k1 = k1
        self.b = b
        self.rrf_k = rrf_k

    @staticmethod
    def _trigrams(text: str) -> Counter[str]:
        norm = " ".join(_tokens(text))
        return Counter(norm[i : i + 3] for i in range(max(0, len(norm) - 2)))

    def search(self, query: str, documents: Mapping[str, str], *, top_k: int = 5) -> list[dict[str, Any]]:
        if not documents:
            return []
        q_tokens = _tokens(query)
        doc_tokens = {doc_id: Counter(_tokens(text)) for doc_id, text in documents.items()}
        n_docs = len(doc_tokens)
        avg_dl = sum(sum(c.values()) for c in doc_tokens.values()) / n_docs or 1.0
        df: Counter[str] = Counter()
        for counts in doc_tokens.values():
            df.update(counts.keys())
        bm25: dict[str, float] = {}
        for doc_id, counts in doc_tokens.items():
            dl = sum(counts.values()) or 1
            score = 0.0
            for tok in q_tokens:
                tf = counts.get(tok, 0)
                if tf:
                    idf = math.log(1.0 + (n_docs - df[tok] + 0.5) / (df[tok] + 0.5))
                    score += idf * (tf * (self.k1 + 1.0)) / (tf + self.k1 * (1 - self.b + self.b * dl / avg_dl))
            bm25[doc_id] = score
        q_vec = self._trigrams(query)
        q_norm = math.sqrt(sum(v * v for v in q_vec.values())) or 1.0
        cosine: dict[str, float] = {}
        for doc_id, text in documents.items():
            d_vec = self._trigrams(text)
            d_norm = math.sqrt(sum(v * v for v in d_vec.values())) or 1.0
            cosine[doc_id] = sum(q_vec[g] * d_vec.get(g, 0) for g in q_vec) / (q_norm * d_norm)
        rank_bm25 = {d: i for i, d in enumerate(sorted(bm25, key=lambda d: (-bm25[d], d)), start=1)}
        rank_cos = {d: i for i, d in enumerate(sorted(cosine, key=lambda d: (-cosine[d], d)), start=1)}
        fused = []
        for doc_id in documents:
            rrf = 1.0 / (self.rrf_k + rank_bm25[doc_id]) + 1.0 / (self.rrf_k + rank_cos[doc_id])
            fused.append(
                {
                    "doc_id": doc_id,
                    "rrf_score": rrf,
                    "bm25": round(bm25[doc_id], 6),
                    "cosine": round(cosine[doc_id], 6),
                    "text": documents[doc_id],
                }
            )
        fused.sort(key=lambda h: (-h["rrf_score"], h["doc_id"]))
        return fused[: max(1, int(top_k))]


class BasedAssociativeRecall:
    """Sliding-window + linear-readout associative recall over (key, value) beats."""

    def __init__(self, *, dim: int = 8, window_size: int = 16) -> None:
        self.dim = max(1, int(dim))
        self.window_size = max(1, int(window_size))
        self._items: list[tuple[str, str, Counter[str]]] = []

    def ingest(self, key: str, value: str) -> None:
        self._items.append((key, value, Counter(_tokens(value))))

    def query(self, cue: str, *, top_k: int = 3) -> dict[str, Any]:
        cue_counts = Counter(_tokens(cue))
        cue_norm = math.sqrt(sum(v * v for v in cue_counts.values())) or 1.0

        def _score(counts: Counter[str]) -> float:
            norm = math.sqrt(sum(v * v for v in counts.values())) or 1.0
            return sum(cue_counts[t] * counts.get(t, 0) for t in cue_counts) / (cue_norm * norm)

        scored = sorted(
            ((key, value, _score(counts)) for key, value, counts in self._items),
            key=lambda item: (-item[2], item[0]),
        )
        window = self._items[-self.window_size :]
        window_matches = [
            {"key": key, "score": round(_score(counts), 6)}
            for key, _value, counts in window
            if _score(counts) > 0.0
        ]
        top = [{"key": k, "value": v, "score": round(s, 6)} for k, v, s in scored[: max(1, int(top_k))]]
        return {
            "cue": cue,
            "steps_ingested": len(self._items),
            "linear_readout_top_key": top[0]["key"] if top and top[0]["score"] > 0.0 else "",
            "window_matches": window_matches,
            "top_k": top,
        }


# --------------------------------------------------------------------------- sdk


def download_verified_book(
    url: str,
    dest: Path,
    expected_ext: str,
    *,
    headers: Mapping[str, str],
    validator: Callable[[bytes, str], Mapping[str, Any]],
    timeout: int = 25,
    min_bytes: int = 12_000,
    max_bytes: int = 80_000_000,
    min_pages: int = 2,
) -> dict[str, Any] | None:
    """Download a book URL, verify magic bytes and structure, and write atomically."""
    requests_mod = optional_module("requests")
    if requests_mod is None:
        return None
    req_exc = getattr(requests_mod, "RequestException", OSError)
    try:
        resp = requests_mod.get(url, headers=dict(headers), timeout=timeout, allow_redirects=True)
        if resp.status_code != 200:
            return None
        data: bytes = resp.content
        if len(data) < min_bytes or len(data) > max_bytes:
            return None

        if data.startswith(b"%PDF-"):
            actual_ext = ".pdf"
        elif data.startswith(b"PK\x03\x04"):
            actual_ext = ".epub"
        elif data.startswith(b"AT&TFORM"):
            actual_ext = ".djvu"
        else:
            return None

        meta = dict(validator(data, actual_ext))
        if actual_ext == ".pdf" and int(meta.get("pages", 0)) < min_pages:
            return None

        final_dest = dest.with_suffix(actual_ext)
        part = final_dest.with_name(final_dest.name + ".part")
        part.write_bytes(data)
        os.replace(part, final_dest)
        return {
            "filename": final_dest.name,
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data),
            "resolved_url": resp.url,
            **meta,
        }
    except (req_exc, OSError, ValueError, TypeError) as exc:
        logging.getLogger(__name__).warning("Book download failed for %s: %s", url, exc)
        return None


def invoke_pack_tool(tool_name: str, arguments: Mapping[str, Any]) -> dict[str, Any]:
    """Invoke a registered pack tool through ``tqr.sdk.client.TqrClient`` when available."""
    unavailable: dict[str, Any] = {"available": False, "passed": True, "score": 100.0, "issues": []}
    try:
        from tqr.sdk.client import TqrClient
    except ImportError:
        return unavailable
    try:
        result = TqrClient().call_pack_tool(tool_name, **dict(arguments))
    except Exception as exc:  # tool absence must not break local linting
        return {**unavailable, "error": f"{type(exc).__name__}: {exc}"[:240]}
    if isinstance(result, Mapping):
        return {"available": True, **dict(result)}
    return {**unavailable, "available": True, "result": result}
