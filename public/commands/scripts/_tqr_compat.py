"""Shared tqr-core bridges and pure-stdlib fallbacks for commands pack companion scripts.

Every helper prefers the real ``tqr`` kernel API when importable and degrades to a
minimal stdlib implementation otherwise, so the scripts also run from an exported
portable bundle. Importing this module has no side effects.

Real tqr APIs bridged here:
- ``tqr.protocols.quipu``: ``compute_sha256``, ``attest_payload``
- ``tqr.protocols.qloom``: ``WeaveTask``, ``verify_weave``
- ``tqr.protocols.gate0``: ``scan_text``, ``enforce_hook_budget``
- ``tqr.kernel.fast_search``: ``bounded_fast_search``
- ``tqr.hooks.runner``: ``evaluate_hook_event`` (lazy, opt-in)

It also ships a minimal reader for the ``~= QUIPU/2.0 ... =~`` and
``~= QLOOM/2.0 ... =~`` text DSLs used by pack data files. tqr-core models QLOOM
packets as JSON and has no text DSL parser, so the reader lives here.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
from collections.abc import Iterator, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

try:
    from tqr.protocols.quipu import attest_payload as _tqr_attest_payload
    from tqr.protocols.quipu import compute_sha256 as _tqr_compute_sha256
    from tqr.protocols.quipu import format_quipu_record as _tqr_format_quipu_record
    from tqr.protocols.quipu import verify_quipu_v21_document as _tqr_verify_quipu_v21
except ImportError:
    _tqr_attest_payload = None
    _tqr_compute_sha256 = None
    _tqr_format_quipu_record = None
    _tqr_verify_quipu_v21 = None

try:
    from tqr.protocols.qloom import WeaveTask as _TqrWeaveTask
    from tqr.protocols.qloom import check_bernstein_disjoint as _tqr_check_bernstein
    from tqr.protocols.qloom import compute_qloom_seal as _tqr_compute_qloom_seal
    from tqr.protocols.qloom import seal_qloom_packet as _tqr_seal_qloom_packet
    from tqr.protocols.qloom import topological_sort as _tqr_topological_sort
    from tqr.protocols.qloom import verify_qloom_packet as _tqr_verify_qloom_packet
    from tqr.protocols.qloom import verify_weave as _tqr_verify_weave
except ImportError:
    _TqrWeaveTask = None
    _tqr_check_bernstein = None
    _tqr_compute_qloom_seal = None
    _tqr_seal_qloom_packet = None
    _tqr_topological_sort = None
    _tqr_verify_qloom_packet = None
    _tqr_verify_weave = None

try:
    from tqr.protocols.gate0 import enforce_hook_budget as _tqr_enforce_hook_budget
    from tqr.protocols.gate0 import scan_text as _tqr_scan_text
except ImportError:
    _tqr_enforce_hook_budget = None
    _tqr_scan_text = None

try:
    from tqr.kernel.fast_search import bounded_fast_search as _tqr_bounded_fast_search
except ImportError:
    _tqr_bounded_fast_search = None

PACK_NAME = "commands"
PACK_ROOT = Path(__file__).resolve().parents[1]
MAX_HOOK_CHARS = 8000

__all__ = [
    "MAX_HOOK_CHARS",
    "PACK_NAME",
    "PACK_ROOT",
    "CordAlias",
    "CordMeta",
    "QloomCharter",
    "QloomClause",
    "QloomContracts",
    "QloomDocument",
    "QloomLattice",
    "QloomMandate",
    "QloomNode",
    "QloomPulse",
    "QloomRelation",
    "QloomWeave",
    "QuipuDocument",
    "QuipuNode",
    "QuipuTable",
    "attest",
    "bernstein_conflicts",
    "core_status",
    "default_stats_path",
    "dump_qloom",
    "dump_quipu",
    "evaluate_hook",
    "fast_search",
    "format_ledger_record",
    "gate0_scan",
    "hook_budget",
    "parse_qloom",
    "parse_quipu",
    "plan_weave_waves",
    "qloom_doc_to_packet",
    "seal_qloom_json",
    "sha256_hex",
    "topo_sort",
    "verify_qloom_json",
    "verify_quipu_v21",
    "verify_seal",
    "verify_weave_doc",
    "xdg_data_dir",
]


# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------


def xdg_data_dir() -> Path:
    """Return ``$XDG_DATA_HOME/tqr/commands`` (default ``~/.local/share/tqr/commands``)."""
    base = os.environ.get("XDG_DATA_HOME")
    root = Path(base).expanduser() if base else Path.home() / ".local" / "share"
    return root / "tqr" / PACK_NAME


def default_stats_path() -> Path:
    """Locate ``session_mining_stats.json``: XDG output first, then the pack ``data/`` copy."""
    xdg = xdg_data_dir() / "session_mining_stats.json"
    if xdg.is_file():
        return xdg
    return PACK_ROOT / "data" / "session_mining_stats.json"


def core_status() -> dict[str, bool]:
    """Report which real tqr-core APIs are importable in this interpreter."""
    return {
        "tqr.protocols.quipu": _tqr_compute_sha256 is not None,
        "tqr.protocols.qloom": _tqr_verify_weave is not None,
        "tqr.protocols.gate0": _tqr_scan_text is not None,
        "tqr.kernel.fast_search": _tqr_bounded_fast_search is not None,
    }


# ---------------------------------------------------------------------------
# Hashing, attestation, seals
# ---------------------------------------------------------------------------


def _canonical_bytes(payload: bytes | str | Mapping[str, Any] | list[Any]) -> bytes:
    if isinstance(payload, bytes):
        return payload
    if isinstance(payload, str):
        return payload.encode("utf-8")
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode(
        "utf-8"
    )


def sha256_hex(payload: bytes | str | dict[str, Any] | list[Any]) -> str:
    """SHA-256 hex digest via ``tqr.protocols.quipu.compute_sha256`` or hashlib."""
    if _tqr_compute_sha256 is not None:
        return str(_tqr_compute_sha256(payload))
    return hashlib.sha256(_canonical_bytes(payload)).hexdigest()


def attest(
    subject: str,
    payload: bytes | str | dict[str, Any] | list[Any],
    *,
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Create a QUIPU attestation dict via ``attest_payload`` or a hashlib receipt."""
    if _tqr_attest_payload is not None:
        out = dict(_tqr_attest_payload(subject, payload, metadata=metadata).to_dict())
        out["engine"] = "tqr.protocols.quipu.attest_payload"
        return out
    digest = sha256_hex(payload)
    return {
        "attestation_id": f"quipu-{digest[:12]}",
        "subject": subject,
        "sha256": digest,
        "merkle_root": None,
        "created_at": datetime.now(tz=UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "metadata": dict(metadata or {}),
        "engine": "stdlib-hashlib",
    }


_SEAL_LINE_RE = re.compile(r"^=~[ \t]+(?P<attrs>.*)$", re.MULTILINE)
_ATTR_RE = re.compile(r'([A-Za-z_][A-Za-z0-9_]*)=("(?:[^"\\]|\\.)*"|\S+)')


def _parse_attrs(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for key, raw in _ATTR_RE.findall(text):
        out[key] = json.loads(raw) if raw.startswith('"') else raw
    return out


def verify_seal(text: str) -> dict[str, Any]:
    """Verify a QUIPU/QLOOM tail seal: ``sha256 == SHA-256(body.rstrip())``, knot = prefix."""
    matches = list(_SEAL_LINE_RE.finditer(text))
    if not matches:
        return {"valid": False, "sealed": False, "knot": None, "error": "missing =~ seal line"}
    last = matches[-1]
    attrs = _parse_attrs(last.group("attrs"))
    body = text[: last.start()].rstrip()
    actual = sha256_hex(body)
    declared = attrs.get("sha256", "")
    knot = attrs.get("knot", "")
    prefix = knot.split("-", 1)[-1] if knot else ""
    valid = bool(declared) and declared == actual and (not prefix or actual.startswith(prefix))
    return {
        "valid": valid,
        "sealed": True,
        "knot": knot or None,
        "declared_sha256": declared,
        "actual_sha256": actual,
        "engine": "tqr.protocols.quipu.compute_sha256"
        if _tqr_compute_sha256 is not None
        else "stdlib-hashlib",
    }


# ---------------------------------------------------------------------------
# Gate-0, hook budget, fast search, hook evaluation
# ---------------------------------------------------------------------------


def gate0_scan(
    text: str,
    *,
    extra_rules: list[Any] | None = None,
    allow_loopback: bool = True,
) -> list[dict[str, Any]]:
    """Scan text via ``tqr.protocols.gate0.scan_text``; fallback applies regex ``extra_rules``."""
    if _tqr_scan_text is not None:
        hits = _tqr_scan_text(text, allow_loopback=allow_loopback, extra_rules=extra_rules)
        return [v.to_dict() for v in hits]
    out: list[dict[str, Any]] = []
    for rule in extra_rules or []:
        if not isinstance(rule, Mapping) or not isinstance(rule.get("pattern"), str):
            continue
        compiled = re.compile(rule["pattern"])
        for line_no, line_text in enumerate(text.splitlines(), start=1):
            if compiled.search(line_text):
                out.append(
                    {
                        "rule_id": str(rule.get("rule_id", "PACK_CUSTOM_RULE")),
                        "message": str(rule.get("message", "")),
                        "line": line_no,
                        "severity": str(rule.get("severity", "HIGH")),
                    }
                )
    return out


def hook_budget(payload: str, max_chars: int = MAX_HOOK_CHARS) -> str:
    """Clamp hook output via ``enforce_hook_budget``; fallback truncates with a marker."""
    if _tqr_enforce_hook_budget is not None:
        return str(_tqr_enforce_hook_budget(payload, max_chars=max_chars))
    if len(payload) <= max_chars:
        return payload
    marker = "...[truncated]"
    return payload[: max(0, max_chars - len(marker))] + marker


def fast_search(query: str, root: Path, *, limit: int = 25) -> dict[str, Any]:
    """Run ``bounded_fast_search``; fallback is a bounded case-insensitive text scan."""
    if _tqr_bounded_fast_search is not None:
        return dict(_tqr_bounded_fast_search(query, root, limit=limit))
    needle = query.strip().lower()
    hits: list[dict[str, Any]] = []
    if needle and root.is_dir():
        for path in sorted(root.rglob("*")):
            if len(hits) >= limit:
                break
            if not path.is_file() or any(p.startswith(".") for p in path.parts[len(root.parts) :]):
                continue
            try:
                lines = path.read_text(encoding="utf-8").splitlines()
            except (OSError, UnicodeDecodeError):
                continue
            for line_no, line in enumerate(lines, start=1):
                if needle in line.lower():
                    hits.append({"path": str(path), "line": line_no, "text": line[:200]})
                    break
    return {"query": query, "root": str(root), "engine": "stdlib", "count": len(hits), "hits": hits}


def evaluate_hook(event_name: str, payload: dict[str, Any]) -> dict[str, Any]:
    """Evaluate a lifecycle hook via ``tqr.hooks.runner.evaluate_hook_event`` (lazy import)."""
    try:
        from tqr.hooks.runner import evaluate_hook_event
    except ImportError as exc:
        return {"available": False, "error": f"tqr.hooks.runner unavailable: {exc}"}
    result = evaluate_hook_event(event_name, payload)
    return {"available": True, "result": result}


# ---------------------------------------------------------------------------
# Minimal QUIPU/2.0 text reader
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class CordMeta:
    """Cord decorators attached to a QUIPU node (``&anchor ~S ~V @T3 @D``)."""

    anchor: str | None = None
    spin: str | None = None
    attachment: str | None = None
    tier: str | None = None
    polarity: str | None = None
    extra: tuple[str, ...] = ()


@dataclass(slots=True)
class CordAlias:
    """Reference to another anchored cord (``*anchor`` or ``->anchor``)."""

    target: str


@dataclass(slots=True)
class QuipuTable:
    """Typed columnar ``@table(...)`` block with ``^`` annotations."""

    columns: list[tuple[str, str]]
    rows: list[list[Any]]
    annotations: dict[str, str] = field(default_factory=dict)

    def records(self) -> list[dict[str, Any]]:
        """Return rows as dictionaries keyed by column name."""
        names = [c[0] for c in self.columns]
        return [dict(zip(names, row, strict=False)) for row in self.rows]

    @classmethod
    def from_records(
        cls, records: Sequence[Mapping[str, Any]], *, max_sum_cols: int = 3
    ) -> QuipuTable:
        """Build a typed ``@table`` with ``^count`` and integer ``^sum(...)`` annotations."""
        if not records:
            return cls(columns=[], rows=[], annotations={"count": "0"})
        keys = list(records[0].keys())
        cols: list[tuple[str, str]] = []
        for k in keys:
            sample = next((r[k] for r in records if r.get(k) is not None), "")
            if isinstance(sample, bool):
                typ = "bool"
            elif isinstance(sample, int):
                typ = "int"
            elif isinstance(sample, float):
                typ = "float"
            else:
                typ = "str"
            cols.append((k, typ))
        rows = [[r.get(k) for k in keys] for r in records]
        anns: dict[str, str] = {"count": str(len(rows))}
        summed = 0
        for idx, (col, typ) in enumerate(cols):
            if typ == "int" and summed < max_sum_cols:
                anns[f"sum({col})"] = str(sum(int(row[idx] or 0) for row in rows))
                summed += 1
        return cls(columns=cols, rows=rows, annotations=anns)


@dataclass(slots=True)
class QuipuNode:
    """Value node with cord metadata."""

    value: Any
    meta: CordMeta = field(default_factory=CordMeta)


@dataclass(slots=True)
class QuipuDocument:
    """Parsed QUIPU document: header attributes, root mapping node, and tail seal."""

    version: str
    header: dict[str, str]
    root: QuipuNode
    seal: dict[str, str]


_TOKEN_SPEC = re.compile(
    r"""
    (?P<ws>[ \t\r]+)
  | (?P<nl>\n)
  | (?P<comment>\#[^\n]*)
  | (?P<string>"(?:[^"\\\n]|\\.)*")
  | (?P<punct>[{}\[\]:,|])
  | (?P<bare>(?:[^\s{}\[\]:,|"(]|\([^)\n]*\))+)
    """,
    re.VERBOSE,
)


def _tokenize(text: str) -> list[tuple[str, str]]:
    tokens: list[tuple[str, str]] = []
    pos = 0
    while pos < len(text):
        m = _TOKEN_SPEC.match(text, pos)
        if m is None:
            raise ValueError(f"QUIPU syntax error near offset {pos}: {text[pos : pos + 40]!r}")
        pos = m.end()
        kind = m.lastgroup or ""
        if kind in ("ws", "comment"):
            continue
        tokens.append((kind, m.group(0)))
    return tokens


_INT_RE = re.compile(r"[-+]?\d+")
_TIER_DEC_RE = re.compile(r"@T\d")
_BLOCK_HEADER_RE = re.compile(r"^@([A-Za-z_]+)\b(.*)\{$")
_RELATION_RE = re.compile(r"^relation\s+(\w+)\((.*?)\)")
_CLAUSE_RE = re.compile(r"^clause\s+(\S+)")
_BARE_KEY_RE = re.compile(r"[A-Za-z_][A-Za-z0-9_.-]*")
_BARE_ATTR_VAL_RE = re.compile(r"[A-Za-z0-9_.-]+")


def _scalar(raw: str, kind: str) -> Any:
    if kind == "string":
        return json.loads(raw)
    if raw.startswith("*") and len(raw) > 1:
        return CordAlias(target=raw[1:])
    if raw.startswith("->") and len(raw) > 2:
        return CordAlias(target=raw[2:])
    low = raw.lower()
    if low == "true":
        return True
    if low == "false":
        return False
    if low in ("null", "_", "none"):
        return None
    if _INT_RE.fullmatch(raw):
        return int(raw)
    try:
        return float(raw)
    except ValueError:
        return raw


def _meta_from_decorators(decorators: Sequence[str]) -> CordMeta:
    meta = CordMeta()
    extra: list[str] = []
    for dec in decorators:
        if dec.startswith("&"):
            meta.anchor = dec[1:]
        elif dec in ("~S", "~Z"):
            meta.spin = dec[1:]
        elif dec in ("~R", "~V"):
            meta.attachment = dec[1:]
        elif _TIER_DEC_RE.fullmatch(dec):
            meta.tier = dec[1:]
        elif dec in ("@W", "@D"):
            meta.polarity = dec[1:]
        else:
            extra.append(dec)
    meta.extra = tuple(extra)
    return meta


class _QuipuParser:
    def __init__(self, tokens: list[tuple[str, str]]) -> None:
        self.tokens = tokens
        self.pos = 0

    def peek(self) -> tuple[str, str]:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else ("eof", "")

    def take(self) -> tuple[str, str]:
        tok = self.peek()
        self.pos += 1
        return tok

    def skip_separators(self) -> None:
        while self.peek()[0] == "nl" or self.peek()[1] == ",":
            self.pos += 1

    def expect(self, value: str) -> None:
        kind, got = self.take()
        if got != value:
            raise ValueError(f"QUIPU syntax error: expected {value!r}, got {kind}:{got!r}")

    def parse_mapping(self, *, closing: str | None) -> dict[str, QuipuNode]:
        out: dict[str, QuipuNode] = {}
        while True:
            self.skip_separators()
            kind, val = self.peek()
            if kind == "eof":
                if closing is not None:
                    raise ValueError("QUIPU syntax error: unterminated mapping")
                return out
            if closing is not None and val == closing:
                self.pos += 1
                return out
            self.pos += 1
            key = json.loads(val) if kind == "string" else val
            decorators: list[str] = []
            while self.peek()[1] != ":":
                dkind, dval = self.take()
                if dkind != "bare":
                    raise ValueError(f"QUIPU syntax error after key {key!r}: {dval!r}")
                decorators.append(dval)
            self.expect(":")
            meta = _meta_from_decorators(decorators)
            out[str(key)] = QuipuNode(value=self.parse_value(), meta=meta)

    def parse_list(self) -> list[Any]:
        items: list[Any] = []
        while True:
            self.skip_separators()
            if self.peek()[1] == "]":
                self.pos += 1
                return items
            if self.peek()[0] == "eof":
                raise ValueError("QUIPU syntax error: unterminated list")
            items.append(QuipuNode(value=self.parse_value()))

    def parse_table(self, spec: str) -> QuipuTable:
        inner = spec[len("@table(") : -1]
        columns: list[tuple[str, str]] = []
        for part in inner.split(","):
            name, _, typ = part.strip().partition(":")
            if name:
                columns.append((name.strip(), typ.strip() or "str"))
        annotations: dict[str, str] = {}
        while self.peek()[1] != "{":
            kind, val = self.take()
            if kind == "eof":
                raise ValueError("QUIPU syntax error: @table without body")
            if kind == "bare" and val.startswith("^"):
                ann_key, _, ann_val = val[1:].partition("=")
                annotations[ann_key] = ann_val
        self.expect("{")
        rows: list[list[Any]] = []
        current: list[Any] = []
        while True:
            kind, val = self.take()
            if kind == "eof":
                raise ValueError("QUIPU syntax error: unterminated @table")
            if val == "}":
                if current:
                    rows.append(current)
                return QuipuTable(columns=columns, rows=rows, annotations=annotations)
            if kind == "nl":
                if current:
                    rows.append(current)
                current = []
            elif val != "|":
                current.append(_scalar(val, kind))

    def parse_value(self) -> Any:
        kind, val = self.take()
        if val == "{":
            return self.parse_mapping(closing="}")
        if val == "[":
            return self.parse_list()
        if kind == "bare" and val.startswith("@table("):
            return self.parse_table(val)
        if kind in ("string", "bare"):
            return _scalar(val, kind)
        raise ValueError(f"QUIPU syntax error: unexpected value token {kind}:{val!r}")


def _split_header_and_seal(
    text: str, magic: str
) -> tuple[str, dict[str, str], str, dict[str, str]]:
    lines = text.splitlines()
    if not lines or not lines[0].startswith(f"~= {magic}/"):
        raise ValueError(f"Missing '~= {magic}/<version>' header line")
    head = lines[0][3:].strip()
    version, _, attrs = head.partition(" ")
    seals = list(_SEAL_LINE_RE.finditer(text))
    seal: dict[str, str] = {}
    end = len(text)
    if seals:
        seal = _parse_attrs(seals[-1].group("attrs"))
        end = seals[-1].start()
    body = text[len(lines[0]) : end]
    return version, _parse_attrs(attrs), body, seal


def parse_quipu(text: str) -> QuipuDocument:
    """Parse a ``~= QUIPU/2.0 ... =~`` document into node/alias/table objects."""
    version, header, body, seal = _split_header_and_seal(text, "QUIPU")
    parser = _QuipuParser(_tokenize(body))
    root = parser.parse_mapping(closing=None)
    return QuipuDocument(version=version, header=header, root=QuipuNode(value=root), seal=seal)


# ---------------------------------------------------------------------------
# Minimal QLOOM/2.0 text reader
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class QloomRelation:
    """Typed ``relation name(col:type, ...) { rows }`` block inside ``@lattice``."""

    name: str
    columns: list[tuple[str, str]]
    rows: list[list[Any]]

    def column_index(self, name: str) -> int | None:
        """Return the index of column ``name`` or None."""
        for idx, (col, _typ) in enumerate(self.columns):
            if col == name:
                return idx
        return None


@dataclass(slots=True)
class QloomLattice:
    relations: list[QloomRelation]


@dataclass(slots=True)
class QloomMandate:
    mandate_id: str
    statement: str


@dataclass(slots=True)
class QloomCharter:
    goal: str = ""
    locks: list[dict[str, str]] = field(default_factory=list)
    mandates: list[QloomMandate] = field(default_factory=list)


@dataclass(slots=True)
class QloomNode:
    node_id: str
    deps: list[str]
    reads: list[str]
    writes: list[str]
    lifecycle: str
    attrs: dict[str, str]


@dataclass(slots=True)
class QloomWeave:
    mode: str
    nodes: list[QloomNode]


@dataclass(slots=True)
class QloomClause:
    clause_id: str
    fields: dict[str, Any]

    @property
    def witness_argv(self) -> list[str]:
        raw = self.fields.get("witness_argv") or []
        return [str(x) for x in raw] if isinstance(raw, list) else []


@dataclass(slots=True)
class QloomContracts:
    clauses: list[QloomClause]


@dataclass(slots=True)
class QloomPulse:
    focus: str = ""
    filament: str = ""
    next_actions: list[str] = field(default_factory=list)
    blockers: list[str] = field(default_factory=list)


@dataclass(slots=True)
class QloomDocument:
    """Parsed QLOOM document planes."""

    version: str
    header: dict[str, str]
    doc_id: str
    charter: QloomCharter | None = None
    lattice: QloomLattice | None = None
    weave: QloomWeave | None = None
    contracts: QloomContracts | None = None
    vault: list[dict[str, str]] = field(default_factory=list)
    pulse: QloomPulse | None = None
    seal: dict[str, str] = field(default_factory=dict)


def _split_outside_quotes(text: str, sep: str) -> list[str]:
    parts: list[str] = []
    buf: list[str] = []
    in_str = False
    escape = False
    depth = 0
    for ch in text:
        if in_str:
            buf.append(ch)
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch in "[{(":
            depth += 1
        elif ch in "]})":
            depth -= 1
        if ch == sep and depth == 0:
            parts.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    tail = "".join(buf).strip()
    if tail or parts:
        parts.append(tail)
    return parts


def _inline_value(raw: str) -> Any:
    raw = raw.strip()
    if raw.startswith("[") and raw.endswith("]"):
        inner = raw[1:-1].strip()
        return [_inline_value(p) for p in _split_outside_quotes(inner, ",") if p] if inner else []
    if raw.startswith("{") and raw.endswith("}"):
        inner = raw[1:-1].strip()
        return [_inline_value(p) for p in _split_outside_quotes(inner, ",") if p] if inner else []
    if raw.startswith('"') and raw.endswith('"') and len(raw) >= 2:
        return json.loads(raw)
    value = _scalar(raw, "bare")
    return f"->{value.target}" if isinstance(value, CordAlias) else value


def _columns(spec: str) -> list[tuple[str, str]]:
    cols: list[tuple[str, str]] = []
    for part in spec.split(","):
        name, _, typ = part.strip().partition(":")
        if name:
            cols.append((name.strip(), typ.strip() or "str"))
    return cols


def _iter_blocks(body: str) -> Iterator[tuple[str, str, list[str]]]:
    lines = body.splitlines()
    idx = 0
    while idx < len(lines):
        line = lines[idx].strip()
        idx += 1
        m = _BLOCK_HEADER_RE.match(line)
        if not m:
            continue
        depth = 1
        inner: list[str] = []
        while idx < len(lines) and depth > 0:
            cur = lines[idx].strip()
            idx += 1
            if cur == "}":
                depth -= 1
                if depth == 0:
                    break
            elif cur.endswith("{"):
                depth += 1
            inner.append(cur)
        yield m.group(1), m.group(2).strip(), inner


_NODE_RE = re.compile(r"^node\s+(?P<id>\S+)\s+(?P<rest>.*?)(?:\s*->\s*(?P<life>\w+))?$")


def _parse_node(line: str) -> QloomNode | None:
    m = _NODE_RE.match(line)
    if not m:
        return None
    attrs: dict[str, str] = {}
    for part in _split_outside_quotes(m.group("rest"), " "):
        key, sep, val = part.partition("=")
        if sep:
            attrs[key] = val
    deps = _inline_value(attrs.pop("deps", "[]"))
    reads = _inline_value(attrs.pop("R", "{}"))
    writes = _inline_value(attrs.pop("W", "{}"))
    return QloomNode(
        node_id=m.group("id"),
        deps=[str(d) for d in deps] if isinstance(deps, list) else [],
        reads=[str(r) for r in reads] if isinstance(reads, list) else [],
        writes=[str(w) for w in writes] if isinstance(writes, list) else [],
        lifecycle=m.group("life") or "",
        attrs=attrs,
    )


def _parse_qloom_charter(doc: QloomDocument, _attrs: str, lines: list[str]) -> None:
    charter = QloomCharter()
    for line in lines:
        if line.startswith("goal:"):
            charter.goal = str(_inline_value(line[5:]))
        elif line.startswith("lock "):
            lock_id, _, rest = line[5:].partition(":")
            charter.locks.append({"lock_id": lock_id.strip(), "spec": rest.strip()})
        elif line.startswith("mandate "):
            mid, _, rest = line[8:].partition(":")
            stmt = rest.strip()
            stmt = stmt[4:].strip() if stmt.startswith("must ") else stmt
            charter.mandates.append(QloomMandate(mid.strip(), str(_inline_value(stmt))))
    doc.charter = charter


def _parse_qloom_lattice(doc: QloomDocument, _attrs: str, lines: list[str]) -> None:
    relations: list[QloomRelation] = []
    current: QloomRelation | None = None
    for line in lines:
        if line == "}":
            current = None
            continue
        m = _RELATION_RE.match(line)
        if m:
            current = QloomRelation(m.group(1), _columns(m.group(2)), [])
            relations.append(current)
        elif current is not None and line:
            cells = _split_outside_quotes(line, "|")
            current.rows.append([_inline_value(c) for c in cells])
    doc.lattice = QloomLattice(relations)


def _parse_qloom_weave(doc: QloomDocument, attrs: str, lines: list[str]) -> None:
    mode = _parse_attrs(attrs).get("mode", "")
    nodes = [n for n in (_parse_node(line) for line in lines) if n is not None]
    doc.weave = QloomWeave(mode=mode, nodes=nodes)


def _parse_qloom_contracts(doc: QloomDocument, _attrs: str, lines: list[str]) -> None:
    clauses: list[QloomClause] = []
    for line in lines:
        m = _CLAUSE_RE.match(line)
        if m:
            clauses.append(QloomClause(m.group(1), {}))
        elif clauses and ":" in line:
            key, _, val = line.partition(":")
            clauses[-1].fields[key.strip()] = _inline_value(val)
    doc.contracts = QloomContracts(clauses)


def _parse_qloom_vault(doc: QloomDocument, _attrs: str, lines: list[str]) -> None:
    for line in lines:
        if line.startswith("blob "):
            blob_id, _, rest = line[5:].partition(" ")
            doc.vault.append({"blob_id": blob_id, **_parse_attrs(rest)})


def _parse_qloom_pulse(doc: QloomDocument, _attrs: str, lines: list[str]) -> None:
    pulse = QloomPulse()
    for line in lines:
        key, _, val = line.partition(":")
        parsed = _inline_value(val)
        if key == "focus":
            pulse.focus = str(parsed)
        elif key == "filament":
            pulse.filament = str(parsed)
        elif key == "next" and isinstance(parsed, list):
            pulse.next_actions = [str(x) for x in parsed]
        elif key == "blockers" and isinstance(parsed, list):
            pulse.blockers = [str(x) for x in parsed]
    doc.pulse = pulse


_QLOOM_BLOCK_PARSERS = {
    "charter": _parse_qloom_charter,
    "lattice": _parse_qloom_lattice,
    "weave": _parse_qloom_weave,
    "contracts": _parse_qloom_contracts,
    "vault": _parse_qloom_vault,
    "pulse": _parse_qloom_pulse,
}


def parse_qloom(text: str) -> QloomDocument:
    """Parse a ``~= QLOOM/2.0 ... =~`` document into charter/lattice/weave/contract planes."""
    version, header, body, seal = _split_header_and_seal(text, "QLOOM")
    doc = QloomDocument(version=version, header=header, doc_id=header.get("id", ""), seal=seal)
    for name, attrs, lines in _iter_blocks(body):
        handler = _QLOOM_BLOCK_PARSERS.get(name)
        if handler is not None:
            handler(doc, attrs, lines)
    return doc


def _kahn_waves(nodes: Sequence[QloomNode]) -> tuple[list[list[str]], list[str]]:
    ids = [n.node_id for n in nodes]
    known = set(ids)
    indeg = {n.node_id: sum(1 for d in n.deps if d in known) for n in nodes}
    children: dict[str, list[str]] = {i: [] for i in ids}
    for n in nodes:
        for d in n.deps:
            if d in known:
                children[d].append(n.node_id)
    waves: list[list[str]] = []
    ready = sorted(i for i, deg in indeg.items() if deg == 0)
    seen = 0
    while ready:
        waves.append(ready)
        seen += len(ready)
        nxt: list[str] = []
        for i in ready:
            for c in children[i]:
                indeg[c] -= 1
                if indeg[c] == 0:
                    nxt.append(c)
        ready = sorted(nxt)
    errors = [] if seen == len(ids) else ["Cycle detected in @weave DAG"]
    errors.extend(
        f"{n.node_id}: unknown dep {d!r}" for n in nodes for d in n.deps if d not in known
    )
    return waves, errors


def verify_weave_doc(doc: QloomDocument) -> dict[str, Any]:
    """Verify @weave acyclicity and Bernstein disjointness via ``tqr.protocols.qloom``."""
    nodes = doc.weave.nodes if doc.weave else []
    if _tqr_verify_weave is not None and _TqrWeaveTask is not None:
        tasks = [
            _TqrWeaveTask(
                task_id=n.node_id,
                depends_on=tuple(n.deps),
                read_set=frozenset(n.reads),
                write_set=frozenset(n.writes),
            )
            for n in nodes
        ]
        res = _tqr_verify_weave(tasks)
        return {
            "valid": bool(res.valid),
            "waves": [list(w) for w in res.waves],
            "conflicts": [
                {
                    "wave_index": c.wave_index,
                    "task_a": c.task_a,
                    "task_b": c.task_b,
                    "conflict_type": c.conflict_type,
                    "overlapping_paths": list(c.overlapping_paths),
                }
                for c in res.conflicts
            ],
            "errors": list(res.errors),
            "engine": "tqr.protocols.qloom.verify_weave",
        }
    waves, errors = _kahn_waves(nodes)
    return {
        "valid": not errors,
        "waves": waves,
        "conflicts": [],
        "errors": errors,
        "engine": "stdlib-kahn",
    }


def plan_weave_waves(doc: QloomDocument) -> list[list[str]]:
    """Return the parallel execution waves of a QLOOM @weave DAG."""
    return list(verify_weave_doc(doc)["waves"])


# ---------------------------------------------------------------------------
# Ledger, QLOOM/2.0 JSON packet bridges, and QUIPU/2.0 + QLOOM/2.0 DSL writers
# ---------------------------------------------------------------------------


_GENESIS_PREV = "0" * 64


def format_ledger_record(
    columns: dict[str, Any], *, prev_hash: str = _GENESIS_PREV
) -> dict[str, Any]:
    """Create one hash-chained QUIPU ledger record via ``format_quipu_record`` or hashlib."""
    if _tqr_format_quipu_record is not None:
        return dict(_tqr_format_quipu_record(columns, prev_hash=prev_hash))
    canonical = _canonical_bytes(columns).decode("ascii")
    return {
        "prev_hash": prev_hash,
        "columns": dict(columns),
        "record_hash": sha256_hex(f"{prev_hash}|{canonical}"),
    }


def verify_quipu_v21(document: Mapping[str, Any]) -> dict[str, Any]:
    """Verify a QUIPU v2.1 JSON schema document via ``verify_quipu_v21_document``."""
    if _tqr_verify_quipu_v21 is not None:
        return dict(_tqr_verify_quipu_v21(document))
    valid = isinstance(document.get("schemas"), Mapping)
    return {"valid": valid, "engine": "stdlib-minimal"}


def topo_sort(nodes: Sequence[str], edges: Sequence[tuple[str, str]]) -> list[str]:
    """Deterministic Kahn topological sort via ``tqr.protocols.qloom.topological_sort``."""
    if _tqr_topological_sort is not None:
        return list(_tqr_topological_sort(nodes, edges))
    qnodes = [QloomNode(n, [], [], [], "", {}) for n in nodes]
    by_id = {n.node_id: n for n in qnodes}
    for src, dst in edges:
        if dst in by_id:
            by_id[dst].deps.append(src)
    waves, errors = _kahn_waves(qnodes)
    if errors:
        raise ValueError("; ".join(errors))
    return [item for wave in waves for item in wave]


def bernstein_conflicts(nodes: Sequence[QloomNode]) -> list[dict[str, Any]]:
    """Check concurrent Bernstein disjointness via ``check_bernstein_disjoint``."""
    if _tqr_check_bernstein is not None and _TqrWeaveTask is not None:
        tasks = [
            _TqrWeaveTask(n.node_id, tuple(n.deps), frozenset(n.reads), frozenset(n.writes))
            for n in nodes
        ]
        return [
            {
                "task_a": c.task_a,
                "task_b": c.task_b,
                "conflict_type": c.conflict_type,
                "overlapping_paths": list(c.overlapping_paths),
            }
            for c in _tqr_check_bernstein(tasks)
        ]
    return []


def seal_qloom_json(packet: Mapping[str, Any]) -> dict[str, Any]:
    """Seal a QLOOM/2.0 JSON packet via ``tqr.protocols.qloom.seal_qloom_packet``."""
    if _tqr_seal_qloom_packet is not None and _tqr_compute_qloom_seal is not None:
        return dict(_tqr_seal_qloom_packet(packet))
    out = dict(packet)
    out.setdefault("version", "QLOOM/2.0")
    body = {k: v for k, v in out.items() if k != "@seal"}
    digest = sha256_hex(body)
    out["@seal"] = {"algorithm": "sha256", "sha256": digest, "knot": digest[:16]}
    return out


def verify_qloom_json(
    packet: Mapping[str, Any], *, max_wire_chars: int = MAX_HOOK_CHARS
) -> dict[str, Any]:
    """Verify a QLOOM/2.0 JSON packet via ``tqr.protocols.qloom.verify_qloom_packet``."""
    if _tqr_verify_qloom_packet is not None:
        return dict(_tqr_verify_qloom_packet(packet, max_wire_chars=max_wire_chars))
    raw = json.dumps(packet, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    seal = packet.get("@seal") if isinstance(packet.get("@seal"), Mapping) else {}
    expected = sha256_hex({k: v for k, v in packet.items() if k != "@seal"})
    ok = seal.get("sha256") == expected and len(raw) <= max_wire_chars
    return {"valid": ok, "wire_chars": len(raw), "max_wire_chars": max_wire_chars, "errors": []}


def qloom_doc_to_packet(doc: QloomDocument) -> dict[str, Any]:
    """Project a ``QloomDocument`` into a sealed ``QLOOM/2.0`` JSON packet."""
    nodes = doc.weave.nodes if doc.weave else []
    packet: dict[str, Any] = {
        "version": "QLOOM/2.0",
        "id": doc.doc_id,
        "@loom": {
            "goal": doc.charter.goal if doc.charter else "",
            "relations": [r.name for r in (doc.lattice.relations if doc.lattice else [])],
        },
        "@weave": {
            "mode": doc.weave.mode if doc.weave else "share",
            "tasks": [
                {
                    "task_id": n.node_id,
                    "depends_on": list(n.deps),
                    "read_set": list(n.reads),
                    "write_set": list(n.writes),
                }
                for n in nodes
            ],
        },
        "@contracts": {
            "clauses": [
                {"id": c.clause_id, "witness_argv": c.witness_argv}
                for c in (doc.contracts.clauses if doc.contracts else [])
            ]
        },
        "@vault": list(doc.vault),
        "@pulse": {
            "focus": doc.pulse.focus if doc.pulse else "",
            "next": list(doc.pulse.next_actions) if doc.pulse else [],
        },
    }
    return seal_qloom_json(packet)


def _fmt_scalar(val: Any) -> str:
    if isinstance(val, CordAlias):
        return f"*{val.target}"
    if val is None:
        return "null"
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, (int, float)):
        return str(val)
    return json.dumps(str(val), ensure_ascii=True)


def _fmt_decorators(meta: CordMeta) -> str:
    parts: list[str] = []
    if meta.anchor:
        parts.append(f"&{meta.anchor}")
    if meta.spin:
        parts.append(f"~{meta.spin}")
    if meta.attachment:
        parts.append(f"~{meta.attachment}")
    if meta.tier:
        parts.append(f"@{meta.tier}")
    if meta.polarity:
        parts.append(f"@{meta.polarity}")
    parts.extend(meta.extra)
    return (" " + " ".join(parts)) if parts else ""


def _fmt_quipu_value(val: Any, indent: int) -> str:
    pad = "  " * indent
    inner = "  " * (indent + 1)
    if isinstance(val, QuipuNode):
        return _fmt_quipu_value(val.value, indent)
    if isinstance(val, QuipuTable):
        spec = ", ".join(f"{name}:{typ}" for name, typ in val.columns)
        anns = " ".join(f"^{k}={v}" for k, v in val.annotations.items())
        head = f"@table({spec})" + (f" {anns}" if anns else "") + " {"
        rows = [f"{inner}" + " | ".join(_fmt_scalar(c) for c in row) for row in val.rows]
        return "\n".join([head, *rows, f"{pad}}}"])
    if isinstance(val, list):
        if not val:
            return "[]"
        items = [f"{inner}{_fmt_quipu_value(item, indent + 1)}" for item in val]
        return "[\n" + ",\n".join(items) + f"\n{pad}]"
    if isinstance(val, Mapping):
        if not val:
            return "{}"
        lines = ["{"]
        for k, v in val.items():
            key_s = k if _BARE_KEY_RE.fullmatch(str(k)) else json.dumps(str(k))
            dec = _fmt_decorators(v.meta) if isinstance(v, QuipuNode) else ""
            raw_v = v.value if isinstance(v, QuipuNode) else v
            lines.append(f"{inner}{key_s}{dec}: {_fmt_quipu_value(raw_v, indent + 1)}")
        lines.append(f"{pad}}}")
        return "\n".join(lines)
    return _fmt_scalar(val)


def _fmt_header_attrs(attrs: Mapping[str, Any]) -> str:
    bare_keys = {"mode", "tier", "epoch", "admin", "state", "bytes"}
    parts: list[str] = []
    for k, v in attrs.items():
        rendered = str(v) if k in bare_keys and _BARE_ATTR_VAL_RE.fullmatch(str(v)) else (
            json.dumps(str(v), ensure_ascii=True)
        )
        parts.append(f"{k}={rendered}")
    return " ".join(parts)


def dump_quipu(doc: QuipuDocument) -> str:
    """Serialize a ``QuipuDocument`` to sealed ``~= QUIPU/2.0 ... =~`` text."""
    head = f"~= {doc.version} {_fmt_header_attrs(doc.header)}".rstrip()
    root_map = doc.root.value if isinstance(doc.root.value, Mapping) else {}
    lines = [head, ""]
    for k, v in root_map.items():
        dec = _fmt_decorators(v.meta) if isinstance(v, QuipuNode) else ""
        raw_v = v.value if isinstance(v, QuipuNode) else v
        lines.append(f"{k}{dec}: {_fmt_quipu_value(raw_v, 0)}")
    body = "\n".join(lines)
    digest = sha256_hex(body.rstrip())
    knot = f"quipu-{digest[:12]}"
    doc.seal = {"knot": knot, "sha256": digest, "reconciled": "true"}
    return f"{body}\n\n=~ knot={json.dumps(knot)} sha256={json.dumps(digest)} reconciled=true\n"


def _fmt_qloom_cell(val: Any, typ: str) -> str:
    if val is None:
        return "_"
    if typ in ("id", "tier", "mod"):
        return str(val)
    if typ.startswith("ref"):
        s = str(val)
        return s if s in ("_", "") or s.startswith("->") else f"->{s}"
    return _fmt_scalar(val)


def _dump_qloom_charter(charter: QloomCharter) -> list[str]:
    lines = ["", "@charter {", f"  goal: {_fmt_scalar(charter.goal)}"]
    for lk in charter.locks:
        lines.append(f"  lock {lk['lock_id']}: {lk['spec']}")
    for md in charter.mandates:
        lines.append(f"  mandate {md.mandate_id}: must {_fmt_scalar(md.statement)}")
    lines.append("}")
    return lines


def _dump_qloom_lattice(lattice: QloomLattice) -> list[str]:
    lines = ["", "@lattice {"]
    for rel in lattice.relations:
        spec = ", ".join(f"{c}:{t}" for c, t in rel.columns)
        lines.append(f"  relation {rel.name}({spec}) ^count={len(rel.rows)} {{")
        types = [t for _c, t in rel.columns]
        for row in rel.rows:
            cells = [
                _fmt_qloom_cell(cell, types[i] if i < len(types) else "str")
                for i, cell in enumerate(row)
            ]
            lines.append("    " + " | ".join(cells))
        lines.append("  }")
    lines.append("}")
    return lines


def _dump_qloom_weave(weave: QloomWeave) -> list[str]:
    mode = weave.mode or "share"
    lines = ["", f"@weave mode={mode} {{"]
    for n in weave.nodes:
        kv = " ".join(f"{k}={v}" for k, v in n.attrs.items())
        deps = "[" + ", ".join(n.deps) + "]"
        reads = "{" + ", ".join(_fmt_scalar(r) for r in n.reads) + "}"
        writes = "{" + ", ".join(_fmt_scalar(w) for w in n.writes) + "}"
        life = f" -> {n.lifecycle}" if n.lifecycle else ""
        mid = f" {kv}" if kv else ""
        lines.append(f"  node {n.node_id}{mid} deps={deps} R={reads} W={writes}{life}")
    lines.append("}")
    return lines


def _dump_qloom_clause_field(key: str, val: Any) -> str:
    if key == "requires" and isinstance(val, list):
        reqs = ", ".join(s if str(s).startswith("->") else f"->{s}" for s in val)
        return f"    requires: [{reqs}]"
    if isinstance(val, list):
        arr = ", ".join(_fmt_scalar(x) for x in val)
        return f"    {key}: [{arr}]"
    return f"    {key}: {_fmt_scalar(val)}"


def _dump_qloom_contracts(contracts: QloomContracts) -> list[str]:
    lines = ["", "@contracts {"]
    for cl in contracts.clauses:
        lines.append(f"  clause {cl.clause_id} {{")
        lines.extend(_dump_qloom_clause_field(k, v) for k, v in cl.fields.items())
        lines.append("  }")
    lines.append("}")
    return lines


def _dump_qloom_vault(vault: Sequence[Mapping[str, str]]) -> list[str]:
    lines = ["", "@vault {"]
    for blob in vault:
        bid = blob["blob_id"]
        rest = _fmt_header_attrs({k: v for k, v in blob.items() if k != "blob_id"})
        lines.append(f"  blob {bid} {rest}".rstrip())
    lines.append("}")
    return lines


def _dump_qloom_pulse(pulse: QloomPulse) -> list[str]:
    focus = pulse.focus
    f_ref = focus if focus.startswith("->") or not focus else f"->{focus}"
    nxt = ", ".join(_fmt_scalar(x) for x in pulse.next_actions)
    blk = ", ".join(_fmt_scalar(x) for x in pulse.blockers)
    return [
        "",
        "@pulse {",
        f"  focus: {f_ref}",
        f"  filament: {_fmt_scalar(pulse.filament)}",
        f"  next: [{nxt}]",
        f"  blockers: [{blk}]",
        "}",
    ]


def dump_qloom(doc: QloomDocument) -> str:
    """Serialize a ``QloomDocument`` to sealed ``~= QLOOM/2.0 ... =~`` text."""
    attrs = {"id": doc.doc_id, **doc.header}
    lines = [f"~= {doc.version} {_fmt_header_attrs(attrs)}".rstrip()]
    if doc.charter:
        lines.extend(_dump_qloom_charter(doc.charter))
    if doc.lattice and doc.lattice.relations:
        lines.extend(_dump_qloom_lattice(doc.lattice))
    if doc.weave:
        lines.extend(_dump_qloom_weave(doc.weave))
    if doc.contracts and doc.contracts.clauses:
        lines.extend(_dump_qloom_contracts(doc.contracts))
    if doc.vault:
        lines.extend(_dump_qloom_vault(doc.vault))
    if doc.pulse:
        lines.extend(_dump_qloom_pulse(doc.pulse))
    body = "\n".join(lines)
    digest = sha256_hex(body.rstrip())
    knot = f"qloom-{digest[:12]}"
    doc.seal = {"knot": knot, "sha256": digest, "reconciled": "true"}
    return f"{body}\n\n=~ knot={json.dumps(knot)} sha256={json.dumps(digest)} reconciled=true\n"
