"""Self-contained harness-pack/v1.1 plugin for QUIPU 2.1, QLOOM 2.0, and ContextCodec Gateway."""

from __future__ import annotations

import hashlib
import heapq
import hmac
import importlib
import json
import logging
import re
import unicodedata
from collections.abc import Callable, Mapping, Sequence
from typing import TYPE_CHECKING, Any, TypeVar

_F = TypeVar("_F", bound=Callable[..., Any])
_HOOKIMPL_ATTR = "_harness_pack_v1_impl"

if TYPE_CHECKING:

    def hookimpl(function: _F) -> _F: ...
else:
    try:
        from tqr.sdk import hookimpl
    except ImportError:

        def hookimpl(function: _F) -> _F:
            setattr(function, _HOOKIMPL_ATTR, {})
            return function


PACK_NAME = "battery-triad-protocols"
PACK_VERSION = "2.6.0"
PACK_PROTOCOL = "harness-pack/v1.1"
MAX_HOOK_CHARS = 8000
FACTORY_STAGES: tuple[str, ...] = (
    "intake",
    "spec",
    "qloom-wave",
    "implement",
    "holdout-qa",
    "doc-publish",
    "release",
)

GENESIS_PREV_HASH = "0" * 64

_CODEC_HEADER_RE = re.compile(
    r"^@codec\s+id=(?P<codec_id>[A-Za-z0-9_.-]+)\s+version=(?P<version>\d+\.\d+(?:\.\d+)?)"
    r"(?P<attrs>(?:\s+[A-Za-z0-9_.-]+=[A-Za-z0-9_.-]+)*)$"
)
_CODEC_ATOM_RE = re.compile(
    r"^(?P<pred>[A-Za-z][A-Za-z0-9_.-]*):(?P<qual>[A-Za-z][A-Za-z0-9_.-]*):"
    r"B\((?P<dom>[A-Za-z0-9_.-]+),(?P<mode>[A-Za-z0-9_.-]+)\)->(?P<eff>[A-Za-z0-9_.:/-]+)$"
)
_BIDI_CHARS = frozenset(
    "\u200e\u200f\u202a\u202b\u202c\u202d\u202e\u2066\u2067\u2068\u2069"
)
_ARROW_SPACE_RE = re.compile(r"\s*->\s*")
_COLON_SPACE_RE = re.compile(r"\s*:\s*")
_COMMA_SPACE_RE = re.compile(r"\s*,\s*")
_LOG = logging.getLogger(__name__)


def _canonical_json_bytes(value: Any) -> bytes:
    if isinstance(value, bytes):
        return value
    if isinstance(value, str):
        return value.encode("utf-8")
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    ).encode("utf-8")


def _sha256_hex(value: Any) -> str:
    return hashlib.sha256(_canonical_json_bytes(value)).hexdigest()


def create_quipu_receipt(
    subject: str,
    payload: Any,
    *,
    prev_hash: str = GENESIS_PREV_HASH,
    metadata: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Create a deterministic SHA-256 hash-chained QUIPU 2.1 receipt record."""
    clean_subject = subject.strip()
    if not clean_subject:
        raise ValueError("QUIPU receipt subject must be non-empty.")
    payload_sha = _sha256_hex(payload)
    columns: dict[str, Any] = {
        "subject": clean_subject,
        "payload_sha256": payload_sha,
    }
    if metadata:
        columns["metadata"] = dict(metadata)
    canonical_cols = _canonical_json_bytes(columns).decode("ascii")
    record_hash = _sha256_hex(f"{prev_hash}|{canonical_cols}")
    return {
        "receipt_id": f"quipu-{record_hash[:12]}",
        "protocol": "QUIPU/2.1",
        "prev_hash": prev_hash,
        "columns": columns,
        "record_hash": record_hash,
    }


def verify_quipu_chain(
    records: Sequence[Mapping[str, Any]],
    *,
    expected_genesis: str = GENESIS_PREV_HASH,
) -> dict[str, Any]:
    """Verify hash-chain integrity across QUIPU 2.1 receipt records in constant time."""
    errors: list[str] = []
    expected_prev = expected_genesis

    if not records:
        return {
            "valid": False,
            "protocol": "QUIPU/2.1",
            "records_checked": 0,
            "errors": ["QUIPU chain is empty."],
        }

    for idx, record in enumerate(records):
        prev_hash = record.get("prev_hash")
        columns = record.get("columns")
        record_hash = record.get("record_hash")

        if not isinstance(prev_hash, str) or not hmac.compare_digest(prev_hash, expected_prev):
            errors.append(
                f"Record {idx}: prev_hash mismatch (expected {expected_prev!r}, got {prev_hash!r})."
            )
        if not isinstance(columns, Mapping):
            errors.append(f"Record {idx}: columns must be a mapping.")
            continue
        if not isinstance(record_hash, str):
            errors.append(f"Record {idx}: record_hash must be a string.")
            continue

        canonical_cols = _canonical_json_bytes(dict(columns)).decode("ascii")
        recomputed = _sha256_hex(f"{prev_hash}|{canonical_cols}")
        if not hmac.compare_digest(record_hash, recomputed):
            errors.append(f"Record {idx}: record_hash digest mismatch.")
        expected_prev = record_hash

    return {
        "valid": len(errors) == 0,
        "protocol": "QUIPU/2.1",
        "records_checked": len(records),
        "tail_hash": expected_prev,
        "errors": errors,
    }


def verify_quipu_schema_laws(
    document: Mapping[str, Any],
    *,
    required_fields: Sequence[str] = ("schema_version", "tables"),
) -> dict[str, Any]:
    """Verify QUIPU 2.1 QLAW_11_SCHEMA_CONFORMANCE and QLAW_12_REF_INTEGRITY invariants."""
    errors: list[str] = []
    for req in required_fields:
        if req not in document:
            errors.append(f"QLAW_11_SCHEMA_CONFORMANCE: missing required top-level field {req!r}.")

    tables = document.get("tables")
    if isinstance(tables, Mapping):
        known_pks: dict[str, set[str]] = {}
        for tname, tdef in tables.items():
            if not isinstance(tdef, Mapping):
                errors.append(f"QLAW_11_SCHEMA_CONFORMANCE: table {tname!r} must be a mapping.")
                continue
            pk_col = str(tdef.get("primary_key") or "id")
            rows = tdef.get("rows", [])
            if not isinstance(rows, list):
                errors.append(f"QLAW_11_SCHEMA_CONFORMANCE: table {tname!r} rows must be a list.")
                continue
            pks: set[str] = set()
            for r_idx, row in enumerate(rows):
                if not isinstance(row, Mapping):
                    errors.append(f"QLAW_11_SCHEMA_CONFORMANCE: {tname}[{r_idx}] must be a mapping.")
                    continue
                if pk_col in row:
                    val = str(row[pk_col])
                    if val in pks:
                        errors.append(
                            f"QLAW_12_REF_INTEGRITY: duplicate primary key {val!r} in table {tname!r}."
                        )
                    pks.add(val)
            known_pks[str(tname)] = pks

        for tname, tdef in tables.items():
            if not isinstance(tdef, Mapping):
                continue
            fks = tdef.get("foreign_keys", {})
            rows = tdef.get("rows", [])
            if not isinstance(fks, Mapping) or not isinstance(rows, list):
                continue
            for fk_col, target_table in fks.items():
                t_target = str(target_table)
                target_keys = known_pks.get(t_target, set())
                for r_idx, row in enumerate(rows):
                    if isinstance(row, Mapping) and fk_col in row and row[fk_col] is not None:
                        ref_val = str(row[fk_col])
                        if ref_val not in target_keys:
                            errors.append(
                                f"QLAW_12_REF_INTEGRITY: {tname}[{r_idx}].{fk_col}={ref_val!r} "
                                f"not found in target table {t_target!r}."
                            )

    return {
        "valid": len(errors) == 0,
        "protocol": "QUIPU/2.1",
        "laws_checked": ["QLAW_11_SCHEMA_CONFORMANCE", "QLAW_12_REF_INTEGRITY"],
        "errors": errors,
    }


def _brackets_balanced(text: str) -> bool:
    pairs = {")": "(", "]": "[", "}": "{"}
    stack: list[str] = []
    for ch in text:
        if ch in "([{":
            stack.append(ch)
        elif ch in pairs:
            if not stack or stack[-1] != pairs[ch]:
                return False
            stack.pop()
    return len(stack) == 0


def discover_context_codecs(registry: Any | None = None) -> list[dict[str, Any]]:
    """Query tqr-core's opaque PackGateway / SDK for dynamically mounted ContextCodecs."""
    if registry is None:
        return []
    try:
        bridges_mod = importlib.import_module("tqr.sdk.bridges")
    except (ImportError, ModuleNotFoundError):
        return []
    collector = getattr(bridges_mod, "collect_context_codecs", None)
    if not callable(collector):
        return []
    try:
        raw = collector(registry)
    except (AttributeError, OSError, RuntimeError, TypeError, ValueError) as exc:
        _LOG.warning("Failed to collect context codecs from gateway: %s", exc)
        return []
    if isinstance(raw, list):
        return [dict(item) for item in raw if isinstance(item, Mapping)]
    return []


def validate_context_codec_envelope(
    text: str,
    *,
    codec_id: str | None = None,
    registry: Any | None = None,
) -> dict[str, Any]:
    """Validate a pluggable ContextCodec envelope (BiDi, delimiter balance, optional gateway delegate)."""
    errors: list[str] = []
    atoms: list[dict[str, str]] = []
    resolved_codec: str | None = codec_id
    version: str | None = None
    attributes: dict[str, str] = {}

    if any(ch in _BIDI_CHARS for ch in text):
        errors.append("prohibited_bidi_control_char")

    if len(text) > MAX_HOOK_CHARS:
        errors.append("exceeds_hook_char_ceiling")

    normalized = unicodedata.normalize("NFC", text).replace("\r\n", "\n").replace("\r", "\n")
    lines = [line.strip() for line in normalized.splitlines() if line.strip()]
    if not lines:
        return {
            "valid": False,
            "codec_id": resolved_codec,
            "version": None,
            "attributes": {},
            "atom_count": 0,
            "atoms": [],
            "delegated": False,
            "errors": ["empty_codec_envelope"],
        }

    # Optional dynamic delegation to an installed ContextCodec via PackGateway
    if resolved_codec and registry is not None:
        for codec in discover_context_codecs(registry):
            cid = str(codec.get("codec_id") or codec.get("id") or codec.get("name") or "")
            if cid == resolved_codec:
                verify_fn = codec.get("verify") or (
                    codec.get("handlers", {}).get("verify")
                    if isinstance(codec.get("handlers"), Mapping)
                    else None
                )
                if callable(verify_fn):
                    res = verify_fn(normalized)
                    return {
                        "valid": bool(res.get("valid", False)) and len(errors) == 0,
                        "codec_id": cid,
                        "version": str(codec.get("version") or ""),
                        "delegated": True,
                        "gateway_result": res,
                        "errors": errors,
                    }

    header_match = _CODEC_HEADER_RE.fullmatch(lines[0])
    if header_match is None:
        errors.append("missing_or_invalid_codec_header")
    else:
        resolved_codec = header_match.group("codec_id")
        version = header_match.group("version")
        raw_attrs = header_match.group("attrs").strip()
        if raw_attrs:
            for token in raw_attrs.split():
                key, val = token.split("=", 1)
                attributes[key] = val

    if not _brackets_balanced(normalized):
        errors.append("unbalanced_delimiters")

    for line_idx, line in enumerate(lines[1:], start=2):
        if line.startswith("#"):
            continue
        compact = _ARROW_SPACE_RE.sub("->", line.replace("=>", "->"))
        compact = _COLON_SPACE_RE.sub(":", compact)
        compact = _COMMA_SPACE_RE.sub(",", compact)
        atom_match = _CODEC_ATOM_RE.fullmatch(compact)
        if atom_match is None:
            errors.append(f"invalid_statement_line_{line_idx}")
        else:
            atoms.append(
                {
                    "predicate": atom_match.group("pred"),
                    "qualifier": atom_match.group("qual"),
                    "domain": atom_match.group("dom"),
                    "mode": atom_match.group("mode"),
                    "effect": atom_match.group("eff"),
                }
            )

    return {
        "valid": len(errors) == 0,
        "codec_id": resolved_codec,
        "version": version,
        "attributes": attributes,
        "atom_count": len(atoms),
        "atoms": atoms,
        "delegated": False,
        "errors": errors,
    }


def _normalize_scope_path(path_text: str) -> str:
    cleaned = path_text.strip().replace("\\", "/")
    while "//" in cleaned:
        cleaned = cleaned.replace("//", "/")
    return cleaned.rstrip("/") if cleaned != "/" else "/"


def _paths_overlap(left: str, right: str) -> bool:
    na = _normalize_scope_path(left)
    nb = _normalize_scope_path(right)
    if not na or not nb:
        return False
    if na == nb or na == "/" or nb == "/":
        return True
    return na.startswith(f"{nb}/") or nb.startswith(f"{na}/")


def _overlapping_paths(left: frozenset[str], right: frozenset[str]) -> list[str]:
    overlaps: set[str] = set()
    for a in left:
        for b in right:
            if _paths_overlap(a, b):
                overlaps.add(a if len(a) <= len(b) else b)
    return sorted(overlaps)


def _qloom_error_result(errors: list[str]) -> dict[str, Any]:
    return {
        "valid": False,
        "protocol": "QLOOM/2.0",
        "dag_valid": False,
        "topological_order": [],
        "waves": [],
        "bernstein_disjoint": False,
        "conflicts": [],
        "errors": errors,
    }


def _parse_qloom_tasks(
    tasks: Sequence[Mapping[str, Any]],
) -> tuple[dict[str, dict[str, Any]], list[str]]:
    errors: list[str] = []
    task_map: dict[str, dict[str, Any]] = {}
    for raw in tasks:
        tid = str(raw.get("task_id") or raw.get("id") or "").strip()
        if not tid:
            errors.append("Task missing non-empty task_id.")
            continue
        if tid in task_map:
            errors.append(f"Duplicate task_id: {tid!r}.")
            continue
        task_map[tid] = {
            "task_id": tid,
            "depends_on": tuple(str(d).strip() for d in raw.get("depends_on", []) if str(d).strip()),
            "read_set": frozenset(str(r).strip() for r in raw.get("read_set", []) if str(r).strip()),
            "write_set": frozenset(str(w).strip() for w in raw.get("write_set", []) if str(w).strip()),
        }
    return task_map, errors


def _build_qloom_dag(
    task_map: Mapping[str, Mapping[str, Any]],
    errors: list[str],
) -> tuple[dict[str, int], dict[str, list[str]]]:
    in_degree: dict[str, int] = dict.fromkeys(task_map, 0)
    dependents: dict[str, list[str]] = {tid: [] for tid in task_map}
    for tid, info in task_map.items():
        for dep in info["depends_on"]:
            if dep not in task_map:
                errors.append(f"Task {tid!r} depends on unknown task {dep!r}.")
            else:
                dependents[dep].append(tid)
                in_degree[tid] += 1
    return in_degree, dependents


def _kahn_topological_sort(
    in_degree: dict[str, int],
    dependents: Mapping[str, list[str]],
) -> list[str]:
    ready: list[str] = [tid for tid, deg in in_degree.items() if deg == 0]
    heapq.heapify(ready)
    topo_order: list[str] = []
    while ready:
        current = heapq.heappop(ready)
        topo_order.append(current)
        for nxt in sorted(dependents[current]):
            in_degree[nxt] -= 1
            if in_degree[nxt] == 0:
                heapq.heappush(ready, nxt)
    return topo_order


def _collect_wave_conflicts(
    w_idx: int,
    wave_ids: list[str],
    task_map: Mapping[str, Mapping[str, Any]],
) -> list[dict[str, Any]]:
    conflicts: list[dict[str, Any]] = []
    for i, id_a in enumerate(wave_ids):
        ta = task_map[id_a]
        for id_b in wave_ids[i + 1 :]:
            tb = task_map[id_b]
            for c_type, left_s, right_s in (
                ("write_write", ta["write_set"], tb["write_set"]),
                ("write_read", ta["write_set"], tb["read_set"]),
                ("read_write", ta["read_set"], tb["write_set"]),
            ):
                overlap = _overlapping_paths(left_s, right_s)
                if overlap:
                    conflicts.append(
                        {
                            "wave": w_idx,
                            "task_a": id_a,
                            "task_b": id_b,
                            "conflict_type": c_type,
                            "overlapping_paths": overlap,
                        }
                    )
    return conflicts


def verify_qloom_weave(tasks: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Run deterministic QLOOM 2.0 Kahn DAG sorting and wave-level Bernstein write-set checks."""
    task_map, errors = _parse_qloom_tasks(tasks)
    in_degree, dependents = _build_qloom_dag(task_map, errors)
    if errors:
        return _qloom_error_result(errors)

    topo_order = _kahn_topological_sort(in_degree, dependents)
    if len(topo_order) != len(task_map):
        return _qloom_error_result(["Cycle detected in QLOOM task DAG."])

    wave_level: dict[str, int] = {}
    for tid in topo_order:
        deps = task_map[tid]["depends_on"]
        wave_level[tid] = 0 if not deps else max(wave_level[d] for d in deps) + 1

    max_wave = max(wave_level.values(), default=-1)
    waves: list[list[str]] = []
    conflicts: list[dict[str, Any]] = []
    for w_idx in range(max_wave + 1):
        wave_ids = sorted(tid for tid, lvl in wave_level.items() if lvl == w_idx)
        waves.append(wave_ids)
        conflicts.extend(_collect_wave_conflicts(w_idx, wave_ids, task_map))

    return {
        "valid": len(conflicts) == 0,
        "protocol": "QLOOM/2.0",
        "dag_valid": True,
        "topological_order": topo_order,
        "waves": waves,
        "bernstein_disjoint": len(conflicts) == 0,
        "conflicts": conflicts,
        "errors": [],
    }


def _handle_mcp_triad_check(arguments: dict[str, Any]) -> dict[str, Any]:
    """Handle JSON-RPC calls to battery_triad_check."""
    out: dict[str, Any] = {"pack": PACK_NAME, "protocol": PACK_PROTOCOL}
    verdicts: list[bool] = []

    if "quipu_records" in arguments and isinstance(arguments["quipu_records"], list):
        q_res = verify_quipu_chain(arguments["quipu_records"])
        out["quipu"] = q_res
        verdicts.append(bool(q_res["valid"]))

    if "quipu_document" in arguments and isinstance(arguments["quipu_document"], Mapping):
        qs_res = verify_quipu_schema_laws(arguments["quipu_document"])
        out["quipu_schema"] = qs_res
        verdicts.append(bool(qs_res["valid"]))

    if "codec_envelope" in arguments and isinstance(arguments["codec_envelope"], str):
        cid = str(arguments["codec_id"]) if isinstance(arguments.get("codec_id"), str) else None
        c_res = validate_context_codec_envelope(arguments["codec_envelope"], codec_id=cid)
        out["context_codec"] = c_res
        verdicts.append(bool(c_res["valid"]))

    if "qloom_tasks" in arguments and isinstance(arguments["qloom_tasks"], list):
        w_res = verify_qloom_weave(arguments["qloom_tasks"])
        out["qloom"] = w_res
        verdicts.append(bool(w_res["valid"]))

    if not verdicts:
        out["valid"] = False
        out["error"] = (
            "Provide 'quipu_records', 'quipu_document', 'codec_envelope', or 'qloom_tasks'."
        )
    else:
        out["valid"] = all(verdicts)
    return out


class BatteryTriadProtocolsPlugin:
    """HarnessPack v1.1 plugin for QUIPU 2.1, QLOOM 2.0, and Pluggable ContextCodec Gateway."""

    name = PACK_NAME
    version = PACK_VERSION
    tier = "battery"
    pack_protocol = PACK_PROTOCOL
    private_quarantined = False
    allow_public_release = True

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose battery_triad_check to composable MCP servers."""
        return [
            {
                "name": "battery_triad_check",
                "description": (
                    "Verify QUIPU 2.1 SHA-256 hash-chained receipts and schema laws, "
                    "QLOOM 2.0 Kahn DAG waves with Bernstein write-set checks, and "
                    "pluggable ContextCodec envelopes."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "quipu_records": {"type": "array", "items": {"type": "object"}},
                        "quipu_document": {"type": "object"},
                        "codec_envelope": {"type": "string"},
                        "codec_id": {"type": "string"},
                        "qloom_tasks": {"type": "array", "items": {"type": "object"}},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_mcp_triad_check,
                "source": PACK_NAME,
            }
        ]

    @hookimpl
    def register_skill_chains(self) -> list[dict[str, Any]]:
        """Expose 3 Triad protocol and decision-attestation skill chains (2 eloquence-gated, 1 internal)."""
        return [
            {
                "chain_id": "triad-attestation-report-public",
                "pack": PACK_NAME,
                "modality": "usual",
                "skills": [
                    "battery-triad-protocols",
                    "open-knowledge-format",
                    "rostra-debate",
                    "eloquence-scientific-manuscript",
                ],
                "terminal_skill": "eloquence-scientific-manuscript",
                "eloquence_gate": True,
                "trigger_keywords": ["quipu", "attestation", "provenance-report"],
                "description": (
                    "Publish a cryptographically attested Triad provenance report with strict "
                    "epistemic hedging and review."
                ),
            },
            {
                "chain_id": "triad-decision-crucible-public",
                "pack": PACK_NAME,
                "modality": "desired",
                "skills": [
                    "battery-triad-protocols",
                    "agentic-decision-crucible",
                    "decision-making-architect",
                    "rostra-debate",
                    "eloquence-forensic-debate",
                ],
                "terminal_skill": "eloquence-forensic-debate",
                "eloquence_gate": True,
                "trigger_keywords": ["crucible", "mcda", "decision-dossier"],
                "description": (
                    "Seal an MCDA decision crucible outcome with QUIPU 2.1 attestation and "
                    "forensic rhetorical scrutiny."
                ),
            },
            {
                "chain_id": "triad-merkle-weave-verify-internal",
                "pack": PACK_NAME,
                "modality": "universal",
                "skills": [
                    "battery-triad-protocols",
                    "validating-json-data",
                    "evidence-review",
                ],
                "terminal_skill": "evidence-review",
                "eloquence_gate": False,
                "trigger_keywords": ["merkle", "qloom", "hash-chain"],
                "description": (
                    "Internal deterministic verification of QUIPU 2.1 Merkle roots and QLOOM 2.0 "
                    "Bernstein DAG waves."
                ),
            },
        ]

    @hookimpl
    def register_host_assets(self) -> dict[str, Any]:
        """Register bounded host skill and conditional rule assets (<= 8000 chars each)."""
        return {
            "pack": PACK_NAME,
            "tier": "battery",
            "protocol": PACK_PROTOCOL,
            "skills": ["skills/battery-triad-protocols/SKILL.md"],
            "rules": [
                "rules/battery-triad-protocols.md",
                "rules/attested-computation-merkle.md",
                "rules/qloom-bernstein-dag-invariants.md",
            ],
            "agents": [],
            "workflows": [],
            "hooks": [],
            "max_hook_chars": MAX_HOOK_CHARS,
        }

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Register battery-triad-protocols Open Factory Spec production line metadata."""
        return [
            {
                "line_id": "battery-triad-protocols-line",
                "id": "battery-triad-protocols-line",
                "name": "battery-triad-protocols-line",
                "pack": PACK_NAME,
                "tier": "battery",
                "factory_spec": "factory.yaml",
                "ofs_version": "ofs/v1",
                "wire_protocol": PACK_PROTOCOL,
                "stages": list(FACTORY_STAGES),
                "archetype": "harness-battery-public",
                "private_quarantined": False,
                "allow_public_release": True,
            }
        ]
