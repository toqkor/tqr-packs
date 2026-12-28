"""Bidirectional control phrasebook, typed @@TOKEN wire codec, and CAS spill helpers.

Implements the collision-proof `control-directives-v1` wire protocol (`@@TOKEN key=val`),
strict 11-type scalar validation, Markov-idempotent document normalization, FSM dialogue
verification, content-addressed output spill/slice framing, and an 80-entry phrasebook
across 10 operational Agent <-> Harness <-> Script scenarios.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from tqr_domain_directives.lexicon import (
    DIRECTIVE_LEXICON,
    DIRECTIVE_REGISTRY,
    DirectiveCategory,
    DirectiveSpec,
    ParamSpec,
    ScalarType,
)

CODEC_ID = "control-directives-v1"
CODEC_VERSION = "1.0"
CODEC_HEADER = f"@codec id={CODEC_ID} version={CODEC_VERSION}"
SENTINEL = "@@"

_FRAME_LINE_RE = re.compile(r"^@@([A-Z][A-Z0-9]*(?:_[A-Z0-9]+){0,2})(?:\s+(.*))?$")
_HEADER_LINE_RE = re.compile(
    r"^@codec\s+id=([A-Za-z0-9_.-]+)\s+version=(\d+\.\d+(?:\.\d+)?)\s*$"
)
_HEX_HASH_RE = re.compile(r"^[0-9a-f]{8,64}$")
_SAFE_UNQUOTED_RE = re.compile(r"^[A-Za-z0-9_./:@+-]+$")
_CONTROL_CHAR_RE = re.compile(r"[\x00-\x1f\x7f]")
_PARAM_KEY_RE = re.compile(r"^[a-z][a-z0-9_]{0,31}$")
_TOKEN_ESTIMATE_RE = re.compile(r"[A-Za-z0-9_]+|[^\sA-Za-z0-9_]")


@dataclass(frozen=True, slots=True)
class PhrasebookEntry:
    """One idiomatic mapping from verbose natural language to typed directive frames."""

    id: str
    scenario: str
    direction: str
    verbose_prose: str
    compact_frame: str
    reply_frames: tuple[str, ...]
    token_savings_pct: float
    notes: str

    def to_dict(self) -> dict[str, Any]:
        """Serialize PhrasebookEntry into a deterministic JSON-compatible dictionary."""
        return {
            "id": self.id,
            "scenario": self.scenario,
            "direction": self.direction,
            "verbose_prose": self.verbose_prose,
            "compact_frame": self.compact_frame,
            "reply_frames": list(self.reply_frames),
            "token_savings_pct": self.token_savings_pct,
            "notes": self.notes,
        }


def _canonical_sha256(payload: Any) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def estimate_bpe_tokens(text: str) -> int:
    """Deterministic lightweight token count estimator for compression metrics."""
    if not text.strip():
        return 0
    return max(1, len(_TOKEN_ESTIMATE_RE.findall(text)))


def _format_scalar(value: Any, scalar_type: ScalarType | None = None) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("Float slot value must be finite.")
        return f"{value:g}"
    raw = str(value)
    if _CONTROL_CHAR_RE.search(raw):
        raise ValueError("Control characters are prohibited in directive frame values.")
    if scalar_type == ScalarType.HEX_HASH:
        raw = raw.lower()
    if raw and _SAFE_UNQUOTED_RE.fullmatch(raw) and raw.lower() not in {"true", "false", "null"}:
        return raw
    return json.dumps(raw, ensure_ascii=True)


def validate_typed_value(
    raw_value: Any,
    scalar_type: ScalarType,
    *,
    enum_values: Sequence[str] = (),
) -> tuple[bool, Any, str | None]:
    """Validate and coerce a wire parameter value against one of 11 ScalarTypes."""
    if isinstance(raw_value, str) and _CONTROL_CHAR_RE.search(raw_value):
        return False, raw_value, "Control characters are forbidden in typed values."

    if scalar_type == ScalarType.BOOL:
        if isinstance(raw_value, bool):
            return True, raw_value, None
        text = str(raw_value).strip().lower()
        if text in {"true", "1"}:
            return True, True, None
        if text in {"false", "0"}:
            return True, False, None
        return False, raw_value, f"Expected bool (true/false), got {raw_value!r}."

    if scalar_type == ScalarType.INT:
        if isinstance(raw_value, bool):
            return False, raw_value, "Boolean is not a valid int."
        try:
            return True, int(str(raw_value).strip(), 10), None
        except ValueError:
            return False, raw_value, f"Expected int, got {raw_value!r}."

    if scalar_type == ScalarType.EXIT_CODE:
        if isinstance(raw_value, bool):
            return False, raw_value, "Boolean is not a valid exit_code."
        try:
            code = int(str(raw_value).strip(), 10)
        except ValueError:
            return False, raw_value, f"Expected exit_code integer, got {raw_value!r}."
        if not (-128 <= code <= 255):
            return False, code, f"exit_code {code} outside [-128, 255]."
        return True, code, None

    if scalar_type == ScalarType.DURATION_MS:
        if isinstance(raw_value, bool):
            return False, raw_value, "Boolean is not a valid duration_ms."
        try:
            ms_val = int(str(raw_value).strip(), 10)
        except ValueError:
            return False, raw_value, f"Expected non-negative integer duration_ms, got {raw_value!r}."
        if ms_val < 0:
            return False, ms_val, f"duration_ms must be >= 0, got {ms_val}."
        return True, ms_val, None

    if scalar_type == ScalarType.FLOAT:
        if isinstance(raw_value, bool):
            return False, raw_value, "Boolean is not a valid float."
        try:
            fval = float(str(raw_value).strip())
        except ValueError:
            return False, raw_value, f"Expected float, got {raw_value!r}."
        if not math.isfinite(fval):
            return False, fval, "Float value must be finite."
        return True, fval, None

    if scalar_type == ScalarType.RATIO:
        if isinstance(raw_value, bool):
            return False, raw_value, "Boolean is not a valid ratio."
        try:
            rval = float(str(raw_value).strip())
        except ValueError:
            return False, raw_value, f"Expected ratio float in [0.0, 1.0], got {raw_value!r}."
        if not math.isfinite(rval) or not (0.0 <= rval <= 1.0):
            return False, rval, f"Ratio {rval} outside [0.0, 1.0]."
        return True, rval, None

    if scalar_type == ScalarType.HEX_HASH:
        hval = str(raw_value).strip().lower()
        if not _HEX_HASH_RE.fullmatch(hval):
            return False, raw_value, f"Expected 8..64 lowercase hex digest, got {raw_value!r}."
        return True, hval, None

    if scalar_type == ScalarType.PATH:
        pval = str(raw_value).strip()
        if not pval or "\x00" in pval or "\n" in pval or "\r" in pval:
            return False, raw_value, "Path must be non-empty without control bytes."
        if ".." in [part for part in pval.replace("\\", "/").split("/") if part]:
            return False, raw_value, f"Parent traversal '..' rejected in path {pval!r}."
        return True, pval, None

    if scalar_type == ScalarType.DIRECTIVE_REF:
        ref = str(raw_value).strip().lstrip("@").upper()
        if ref not in DIRECTIVE_REGISTRY:
            return False, raw_value, f"Unknown directive reference {raw_value!r}."
        return True, ref, None

    if scalar_type == ScalarType.ENUM:
        eval_str = str(raw_value).strip()
        allowed = tuple(enum_values)
        if allowed and eval_str not in allowed:
            return False, eval_str, f"Value {eval_str!r} not in enum {list(allowed)}."
        return True, eval_str, None

    sval = str(raw_value)
    if not sval.isascii():
        return False, sval, "String value must be ASCII."
    return True, sval, None


def _parse_kv_tail(tail: str) -> tuple[dict[str, str], list[str]]:
    """Parse space-separated key=value pairs supporting JSON-quoted string values."""
    parsed: dict[str, str] = {}
    errors: list[str] = []
    idx = 0
    length = len(tail)

    while idx < length:
        while idx < length and tail[idx].isspace():
            idx += 1
        if idx >= length:
            break
        eq_pos = tail.find("=", idx)
        if eq_pos == -1:
            errors.append(f"Expected key=value near {tail[idx:idx + 24]!r}.")
            break
        key = tail[idx:eq_pos].strip()
        if not _PARAM_KEY_RE.fullmatch(key):
            errors.append(f"Invalid parameter key {key!r}.")
            break
        idx = eq_pos + 1
        if idx >= length:
            errors.append(f"Missing value for parameter {key!r}.")
            break
        if tail[idx] == '"':
            end_q = idx + 1
            escaped = False
            while end_q < length:
                ch = tail[end_q]
                if escaped:
                    escaped = False
                elif ch == "\\":
                    escaped = True
                elif ch == '"':
                    break
                end_q += 1
            if end_q >= length or tail[end_q] != '"':
                errors.append(f"Unterminated quoted string for parameter {key!r}.")
                break
            raw_json = tail[idx : end_q + 1]
            try:
                val = str(json.loads(raw_json))
            except json.JSONDecodeError as exc:
                errors.append(f"Invalid quoted string for {key!r}: {exc.msg}")
                break
            idx = end_q + 1
        else:
            start_v = idx
            while idx < length and not tail[idx].isspace():
                idx += 1
            val = tail[start_v:idx]
        if key in parsed:
            errors.append(f"Duplicate parameter key {key!r}.")
        parsed[key] = val
    return parsed, errors


def _param_map(spec: DirectiveSpec) -> dict[str, ParamSpec]:
    return {p.name: p for p in spec.typed_params}


def encode_frame(
    token: str,
    params: Mapping[str, Any] | None = None,
    *,
    validate: bool = True,
) -> str:
    """Encode a directive token and typed slots into a canonical @@TOKEN line."""
    clean_tok = token.strip().lstrip("@").upper()
    spec = DIRECTIVE_REGISTRY.get(clean_tok)
    if validate and spec is None:
        raise ValueError(f"Unknown control directive token: {clean_tok!r}")

    if not params:
        return f"{SENTINEL}{clean_tok}"

    declared = _param_map(spec) if spec is not None else {}
    parts: list[str] = [f"{SENTINEL}{clean_tok}"]
    for key in sorted(params.keys()):
        if not _PARAM_KEY_RE.fullmatch(str(key)):
            raise ValueError(f"Invalid parameter key: {key!r}")
        raw_val = params[key]
        if raw_val is None:
            continue
        p_spec = declared.get(key)
        if validate and p_spec is not None:
            ok, coerced, err = validate_typed_value(
                raw_val, p_spec.scalar_type, enum_values=p_spec.enum_values
            )
            if not ok:
                raise ValueError(f"Parameter {key!r} failed validation: {err}")
            formatted = _format_scalar(coerced, p_spec.scalar_type)
        else:
            formatted = _format_scalar(raw_val)
        parts.append(f"{key}={formatted}")
    return " ".join(parts)


def decode_frame(line: str, *, validate: bool = True) -> dict[str, Any]:
    """Decode and type-validate a single @@TOKEN wire frame line."""
    stripped = line.strip()
    match = _FRAME_LINE_RE.fullmatch(stripped)
    if match is None:
        return {
            "valid": False,
            "token": None,
            "params": {},
            "errors": ["Line does not match canonical '@@TOKEN [key=val ...]' wire grammar."],
        }

    token = match.group(1)
    tail = (match.group(2) or "").strip()
    spec = DIRECTIVE_REGISTRY.get(token)
    errors: list[str] = []

    if spec is None:
        errors.append(f"Unknown directive token: {token!r}")

    raw_params, parse_errors = _parse_kv_tail(tail) if tail else ({}, [])
    errors.extend(parse_errors)

    typed_params: dict[str, Any] = {}
    if spec is not None:
        declared = _param_map(spec)
        for key, raw_val in raw_params.items():
            p_spec = declared.get(key)
            if p_spec is not None and validate:
                ok, coerced, err = validate_typed_value(
                    raw_val, p_spec.scalar_type, enum_values=p_spec.enum_values
                )
                if not ok:
                    errors.append(f"{key}: {err}")
                typed_params[key] = coerced
            else:
                typed_params[key] = raw_val
        if validate:
            for p_spec in spec.typed_params:
                if p_spec.required and p_spec.name not in typed_params:
                    errors.append(f"Missing required parameter: {p_spec.name}")
    else:
        typed_params = dict(raw_params)

    gloss = ""
    if spec is not None:
        kv_desc = ", ".join(f"{k}={v}" for k, v in sorted(typed_params.items()))
        gloss = f"{spec.summary}" + (f" ({kv_desc})" if kv_desc else "")

    return {
        "valid": len(errors) == 0,
        "token": token,
        "params": typed_params,
        "kind": str(spec.kind) if spec else None,
        "category": str(spec.category) if spec else None,
        "direction": str(spec.direction) if spec else None,
        "actors": list(spec.actors) if spec else [],
        "replies": list(spec.replies) if spec else [],
        "human_gloss": gloss,
        "errors": errors,
    }


def extract_stream_frames(stream_text: str, *, validate: bool = True) -> dict[str, Any]:
    """Extract only start-of-line @@TOKEN frames from mixed stdout/stderr streams."""
    frames: list[dict[str, Any]] = []
    skipped_noise_lines = 0
    invalid_count = 0

    for lineno, raw_line in enumerate(stream_text.splitlines(), start=1):
        if raw_line.startswith(SENTINEL):
            decoded = decode_frame(raw_line, validate=validate)
            decoded["line"] = lineno
            if not decoded["valid"]:
                invalid_count += 1
            frames.append(decoded)
        elif raw_line.strip():
            skipped_noise_lines += 1

    return {
        "valid": invalid_count == 0,
        "frame_count": len(frames),
        "invalid_count": invalid_count,
        "skipped_noise_lines": skipped_noise_lines,
        "frames": frames,
    }


def spill_output_to_frame(
    raw_output: str,
    *,
    verdict_token: str = "OK",
    target: str = "output",
    exit_code: int = 0,
    duration_ms: int | None = None,
) -> dict[str, Any]:
    """Compress verbose CLI output into a 1-line typed frame with SHA-256 CAS pointer."""
    digest = hashlib.sha256(raw_output.encode("utf-8")).hexdigest()
    short_sha = digest[:12]
    lines = raw_output.splitlines()
    verdict_upper = verdict_token.strip().lstrip("@").upper()
    if verdict_upper not in DIRECTIVE_REGISTRY:
        verdict_upper = "FAIL" if exit_code != 0 else "OK"

    verdict_params: dict[str, Any] = {"target": target}
    spec = DIRECTIVE_REGISTRY[verdict_upper]
    allowed_keys = {p.name for p in spec.typed_params}
    if "rc" in allowed_keys:
        verdict_params["rc"] = exit_code
    if "sha256" in allowed_keys:
        verdict_params["sha256"] = short_sha
    if duration_ms is not None and "ms" in allowed_keys:
        verdict_params["ms"] = duration_ms

    verdict_frame = encode_frame(verdict_upper, verdict_params, validate=True)
    spill_frame = encode_frame(
        "SPILL",
        {
            "target": target,
            "sha256": short_sha,
            "lines": len(lines),
            "chars": len(raw_output),
        },
        validate=True,
    )
    combined = f"{verdict_frame}\n{spill_frame}"
    tok_before = estimate_bpe_tokens(raw_output)
    tok_after = estimate_bpe_tokens(combined)
    savings = round((1.0 - (tok_after / tok_before)) * 100.0, 2) if tok_before else 0.0
    return {
        "sha256": digest,
        "short_sha256": short_sha,
        "lines": len(lines),
        "chars": len(raw_output),
        "verdict_frame": verdict_frame,
        "spill_frame": spill_frame,
        "slice_hint": encode_frame("SLICE", {"sha256": short_sha, "start": 1, "end": min(25, max(1, len(lines)))}, validate=True),
        "estimated_tokens_before": tok_before,
        "estimated_tokens_after": tok_after,
        "token_savings_pct": savings,
    }


def slice_spilled_output(
    raw_output: str,
    *,
    start_line: int = 1,
    end_line: int = 25,
) -> dict[str, Any]:
    """Return an exact bounded 1-indexed line window from a spilled output payload."""
    lines = raw_output.splitlines()
    total = len(lines)
    start = max(1, int(start_line))
    end = max(start, min(total, int(end_line))) if total else 0
    selected = lines[start - 1 : end] if total else []
    digest = hashlib.sha256(raw_output.encode("utf-8")).hexdigest()[:12]
    slice_text = "\n".join(selected)
    return {
        "sha256": digest,
        "start": start,
        "end": end,
        "total_lines": total,
        "has_more": end < total,
        "frame": encode_frame(
            "CHUNK",
            {"start": start, "end": end, "chars": len(slice_text)},
            validate=True,
        ),
        "content": slice_text,
    }


def normalize_directive_text(text: str) -> str:
    """Canonicalize a .dirc directive document idempotently (P(P(x)) == P(x))."""
    normalized_lines: list[str] = []
    has_header = False

    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if not stripped:
            continue
        if _HEADER_LINE_RE.fullmatch(stripped):
            if not has_header:
                normalized_lines.append(CODEC_HEADER)
                has_header = True
            continue
        if stripped.startswith(SENTINEL):
            decoded = decode_frame(stripped, validate=True)
            if decoded["valid"] and decoded["token"]:
                normalized_lines.append(
                    encode_frame(str(decoded["token"]), decoded["params"], validate=True)
                )
            else:
                normalized_lines.append(" ".join(stripped.split()))
        else:
            normalized_lines.append(" ".join(stripped.split()))

    if not has_header:
        normalized_lines.insert(0, CODEC_HEADER)
    return "\n".join(normalized_lines) + "\n"


def verify_dialogue(lines_or_text: str | Sequence[str]) -> dict[str, Any]:
    """Verify frame syntax, typed slots, and FSM reply transitions across a dialogue."""
    if isinstance(lines_or_text, str):
        raw_lines = [
            ln.strip()
            for ln in lines_or_text.splitlines()
            if ln.strip() and not _HEADER_LINE_RE.fullmatch(ln.strip())
        ]
    else:
        raw_lines = [
            str(ln).strip()
            for ln in lines_or_text
            if str(ln).strip() and not _HEADER_LINE_RE.fullmatch(str(ln).strip())
        ]

    if not raw_lines:
        empty_res: dict[str, Any] = {
            "valid": False,
            "frame_count": 0,
            "frames": [],
            "transition_warnings": [],
            "errors": ["Dialogue contains zero directive frames."],
        }
        empty_res["receipt_sha256"] = _canonical_sha256(empty_res)
        return empty_res

    errors: list[str] = []
    transition_warnings: list[str] = []
    decoded_frames: list[dict[str, Any]] = []
    prev_spec: DirectiveSpec | None = None

    for idx, line in enumerate(raw_lines, start=1):
        dec = decode_frame(line, validate=True)
        dec["index"] = idx
        decoded_frames.append(dec)
        if not dec["valid"]:
            for err in dec["errors"]:
                errors.append(f"Frame {idx}: {err}")
            prev_spec = None
            continue

        cur_token = str(dec["token"])
        cur_spec = DIRECTIVE_REGISTRY[cur_token]
        if (
            prev_spec is not None
            and prev_spec.replies
            and cur_spec.direction != prev_spec.direction
            and cur_token not in prev_spec.replies
            and cur_spec.category != DirectiveCategory.WIRE_MODIFIERS
        ):
            transition_warnings.append(
                f"Frame {idx}: {cur_token} is outside declared replies {list(prev_spec.replies)} for {prev_spec.token}."
            )
        prev_spec = cur_spec

    result: dict[str, Any] = {
        "valid": len(errors) == 0,
        "frame_count": len(decoded_frames),
        "frames": decoded_frames,
        "transition_warnings": transition_warnings,
        "errors": errors,
    }
    result["receipt_sha256"] = _canonical_sha256(result)
    return result


_PROSE_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\b(?:all\s+(?:\d+\s+)?tests?\b[^.\n]*\bpass(?:ed)?|passed\s+gate|0\s+findings|all\s+checks\s+passed|\[pass\])", re.I), "PASS"),
    (re.compile(r"\b(?:test[s]?\s+fail|assertion\s+fail|\[fail\]|exit\s+code\s+[1-9])", re.I), "FAIL"),
    (re.compile(r"\b(?:wait(?:ing)?\s+(?:for\s+)?human|requires\s+human\s+approval|one[-_\s]way[-_\s]door)", re.I), "WAIT_HUMAN"),
    (re.compile(r"\b(?:blocked\s+by|forbidden_blocked|quarantine|violation|denied)", re.I), "BLOCK"),
    (re.compile(r"\b(?:drift\s+detected|sha-?256\s+drift|out\s+of\s+sync)", re.I), "DRIFT"),
    (re.compile(r"\b(?:rollback|revert\s+generation|restored\s+previous)", re.I), "ROLLBACK"),
    (re.compile(r"\b(?:self-?heal|heal\s+drift|healed)", re.I), "HEAL"),
    (re.compile(r"\b(?:redact|secret\s+leak|pii\s+detected|masked)", re.I), "REDACT"),
    (re.compile(r"\b(?:timeout|timed\s+out|deadline\s+exceeded)", re.I), "TIMEOUT"),
    (re.compile(r"\b(?:run\s+pytest|run\s+tests|execute\s+test\s+suite|unittest)", re.I), "TEST"),
    (re.compile(r"\b(?:publish-?audit|security\s+audit|run\s+audit)", re.I), "AUDIT"),
    (re.compile(r"\b(?:schema\s+validat|validate\s+manifest|ofs-validate)", re.I), "VALIDATE"),
    (re.compile(r"\b(?:spawn\s+worker|launch\s+subagent|invoke_subagent)", re.I), "SPAWN"),
    (re.compile(r"\b(?:dry[-_\s]run|preview\s+without\s+mutation)", re.I), "DRY_RUN"),
    (re.compile(r"\b(?:verify\s+receipt|verify\s+chain|merkle|quipu)", re.I), "VERIFY"),
    (re.compile(r"\b(?:seal\s+receipt|seal\s+lock|sealed)", re.I), "SEAL"),
    (re.compile(r"\b(?:exceeds\s+8000|budget\s+cap|truncate\s+output)", re.I), "BUDGET_CAP"),
    (re.compile(r"\b(?:rate\s+limit|http\s+429|too\s+many\s+requests)", re.I), "RATE_LIMIT"),
    (re.compile(r"\b(?:syntax\s+error|jsondecodeerror|malformed\s+json)", re.I), "SYNTAX_ERR"),
    (re.compile(r"\b(?:completed\s+cleanly|finished\s+cleanly|status.*done|\[done\])", re.I), "DONE"),
    (re.compile(r"\b(?:healthy|all\s+services\s+up|status.*ok|\[ok\])", re.I), "OK"),
)

_COUNT_EXTRACT_RE = re.compile(r"\b(\d+)\s+(?:tests?|files?|findings?|errors?|items?|checks?|packs?|repos?)\b", re.I)
_MS_EXTRACT_RE = re.compile(r"\b(\d+)\s*(?:ms|milliseconds?)\b", re.I)
_RC_EXTRACT_RE = re.compile(r"\b(?:rc|exit\s+code)\s*[=:]?\s*(-?\d+)\b", re.I)
_SHA_EXTRACT_RE = re.compile(r"\b([0-9a-f]{12,64})\b")
_PATH_EXTRACT_RE = re.compile(r"\b([A-Za-z0-9_.-]+/[A-Za-z0-9_./-]+|[A-Za-z0-9_.-]+\.(?:py|toml|json|yaml|yml|md|dirc))\b")


def transduce_prose(text: str, *, direction: str | None = None) -> dict[str, Any]:
    """Transduce verbose natural-language command/status prose into typed @@TOKEN frames."""
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("Input text must be non-empty.")

    # Handle JSON status envelopes deterministically when supplied directly.
    frames: list[str] = []
    if cleaned.startswith("{") and cleaned.endswith("}"):
        try:
            obj = json.loads(cleaned)
        except json.JSONDecodeError:
            obj = None
        if isinstance(obj, dict):
            raw_tok = str(
                obj.get("verdict")
                or obj.get("decision")
                or obj.get("status")
                or obj.get("action")
                or obj.get("state")
                or ("PASS" if obj.get("passed") is True else ("FAIL" if obj.get("passed") is False else "OK"))
            ).upper()
            mapped = raw_tok if raw_tok in DIRECTIVE_REGISTRY else ("OK" if obj.get("ok") else "INFO")
            params: dict[str, Any] = {}
            spec = DIRECTIVE_REGISTRY[mapped]
            allowed = {p.name for p in spec.typed_params}
            for src_key, dst_key in (
                ("target", "target"),
                ("path", "path"),
                ("count", "count"),
                ("finding_count", "count"),
                ("returncode", "rc"),
                ("rc", "rc"),
                ("elapsed_ms", "ms"),
                ("ms", "ms"),
                ("receipt_sha256", "sha256"),
                ("sha256", "sha256"),
                ("door_type", "door"),
                ("rule_id", "rule"),
            ):
                if src_key in obj and dst_key in allowed and obj[src_key] is not None:
                    val = obj[src_key]
                    if dst_key == "sha256" and isinstance(val, str):
                        val = val[:12].lower()
                    elif dst_key == "ms" and isinstance(val, float):
                        val = round(val)
                    params[dst_key] = val
            frames.append(encode_frame(mapped, params, validate=True))

    if not frames:
        matched_tokens: list[str] = []
        for pattern, token in _PROSE_RULES:
            if pattern.search(cleaned) and token not in matched_tokens:
                if direction and str(DIRECTIVE_REGISTRY[token].direction) not in {
                    direction,
                    "bidirectional",
                }:
                    continue
                matched_tokens.append(token)
        if not matched_tokens:
            matched_tokens.append("INFO")

        path_m = _PATH_EXTRACT_RE.search(cleaned)
        count_m = _COUNT_EXTRACT_RE.search(cleaned)
        ms_m = _MS_EXTRACT_RE.search(cleaned)
        rc_m = _RC_EXTRACT_RE.search(cleaned)
        sha_m = _SHA_EXTRACT_RE.search(cleaned)

        for token in matched_tokens[:3]:
            spec = DIRECTIVE_REGISTRY[token]
            allowed = {p.name for p in spec.typed_params}
            params_out: dict[str, Any] = {}
            if path_m:
                if "path" in allowed:
                    params_out["path"] = path_m.group(1)
                elif "target" in allowed:
                    params_out["target"] = path_m.group(1)
            if count_m and "count" in allowed:
                params_out["count"] = int(count_m.group(1))
            if ms_m and "ms" in allowed:
                params_out["ms"] = int(ms_m.group(1))
            if rc_m and "rc" in allowed:
                params_out["rc"] = int(rc_m.group(1))
            if sha_m and "sha256" in allowed:
                params_out["sha256"] = sha_m.group(1)[:12]
            frames.append(encode_frame(token, params_out, validate=True))

    wire_text = "\n".join(frames)
    chars_before = len(cleaned)
    chars_after = len(wire_text)
    tok_before = estimate_bpe_tokens(cleaned)
    tok_after = estimate_bpe_tokens(wire_text)
    ratio = round(chars_before / max(1, chars_after), 2)
    savings_pct = round((1.0 - (tok_after / max(1, tok_before))) * 100.0, 2)

    return {
        "frames": frames,
        "wire_text": wire_text,
        "chars_before": chars_before,
        "chars_after": chars_after,
        "estimated_tokens_before": tok_before,
        "estimated_tokens_after": tok_after,
        "compression_ratio": ratio,
        "token_savings_pct": savings_pct,
    }


def render_prompt_reference(
    *,
    categories: Sequence[str] | None = None,
    max_chars: int = 3600,
) -> str:
    """Render an ultra-compact LLM system-prompt directive table within max_chars."""
    budget = max(256, min(8000, int(max_chars)))
    selected_cats = (
        {c.strip().lower() for c in categories if c.strip()}
        if categories
        else {str(c) for c in DirectiveCategory}
    )

    lines: list[str] = [
        "## Control Directives Reference (control-directives-v1)",
        "Wire format: `@@TOKEN key=val` at line start. Uppercase tokens replace prose.",
        "Types: str, int, float, bool, path, hex_hash, exit_code, duration_ms, ratio, enum.",
    ]
    by_cat: dict[str, list[str]] = {}
    for spec in DIRECTIVE_LEXICON:
        cat_name = str(spec.category)
        if cat_name not in selected_cats:
            continue
        by_cat.setdefault(cat_name, []).append(spec.token)

    for cat_name in sorted(by_cat):
        row = f"- {cat_name}: " + " ".join(by_cat[cat_name])
        candidate = "\n".join([*lines, row])
        if len(candidate) + 1 > budget:
            break
        lines.append(row)

    result = "\n".join(lines)
    if len(result) > budget:
        result = result[: budget - 3].rstrip() + "..."
    return result


# ---------------------------------------------------------------------------
# 80-Entry Bidirectional Agent <-> Harness <-> Script Phrasebook (10 Scenarios)
# ---------------------------------------------------------------------------

_RAW_PHRASEBOOK: tuple[
    tuple[str, str, str, str, str, tuple[str, ...], str],
    ...,
] = (
    # Scenario 1: preflight_gate (8)
    ("PB-01", "preflight_gate", "ai_to_code", "Please screen this shell command against all Gate-0 safety rules in strict mode before execution.", "@@SCREEN target=cmd mode=STRICT", ("@@ALLOW target=cmd ms=2", "@@BLOCK target=cmd rule=CMD_Q07 severity=HIGH"), "Pre-flight command screening"),
    ("PB-02", "preflight_gate", "code_to_ai", "The pre-flight security hook inspected the shell command in 2 milliseconds and allowed it.", "@@ALLOW target=cmd ms=2", ("@@EXEC target=cmd mode=SANDBOXED",), "Clean hook allow"),
    ("PB-03", "preflight_gate", "code_to_ai", "Execution was blocked because the command matched high-severity destructive Git rule CMD_Q07.", "@@BLOCK target=cmd rule=CMD_Q07 severity=HIGH", ("@@ADVISE query=safe_git limit=2",), "Hard Gate-0 block"),
    ("PB-04", "preflight_gate", "code_to_ai", "The egress firewall detected non-ASCII Cyrillic text in README.md and halted publication.", "@@LEAK_ERR path=README.md rule=LANG-001", ("@@REDACT target=README.md", "@@HALT reason=LEAK_ERR severity=CRITICAL"), "Public egress leak fault"),
    ("PB-05", "preflight_gate", "ai_to_code", "Run the full five-layer strict publish audit against the public directives pack repository.", "@@AUDIT target=public/directives mode=STRICT", ("@@PASS target=public/directives count=0", "@@BLOCK target=public/directives rule=ALLOWLIST"), "Five-layer publish audit"),
    ("PB-06", "preflight_gate", "ai_to_code", "Mask all secret keys, tokens, and private emails inside the exported log before writing.", "@@REDACT target=session.log", ("@@REDACTED target=session.log count=3",), "Pre-egress PII redaction"),
    ("PB-07", "preflight_gate", "code_to_ai", "Parallel guardrail tripwire fired on suspected secret leakage with critical severity.", "@@TRIPWIRE rule=SEC-001 severity=CRITICAL", ("@@HALT reason=SEC-001 severity=CRITICAL",), "Mid-flight tripwire"),
    ("PB-08", "preflight_gate", "ai_to_code", "Engage strict firewall shielding on the external export boundary prior to packaging.", "@@SHIELD target=export mode=STRICT", ("@@LOCKED target=export sha256=e3b0c44298fc",), "Firewall shield engagement"),
    # Scenario 2: test_and_lint (8)
    ("PB-09", "test_and_lint", "ai_to_code", "Run the complete unit and integration test suite under tests/ inside the isolated sandbox.", "@@TEST target=tests/ mode=SANDBOXED", ("@@PASS target=tests/ count=48 ms=190", "@@FAIL target=tests/ count=1 rc=1"), "Sandboxed test run"),
    ("PB-10", "test_and_lint", "code_to_ai", "All 48 unit and integration tests under tests/ passed in 190 milliseconds with zero errors.", "@@PASS target=tests/ count=48 ms=190", ("@@DONE target=tests/",), "Compact green test receipt"),
    ("PB-11", "test_and_lint", "code_to_ai", "Two tests failed under tests/ with exit code 1; raw traceback was spilled to digest 9f86d081884c.", "@@FAIL target=tests/ count=2 rc=1 sha256=9f86d081884c", ("@@SLICE sha256=9f86d081884c start=1 end=30",), "Failure with CAS spill pointer"),
    ("PB-12", "test_and_lint", "ai_to_code", "Run strict static linting across src/ without writing any cache files.", "@@LINT target=src/ mode=STRICT", ("@@PASS target=src/ count=0", "@@WARN target=src/ rule=F401"), "Static lint check"),
    ("PB-13", "test_and_lint", "ai_to_code", "Run strict mypy static type verification across the source package.", "@@TYPECHECK target=src/ mode=STRICT", ("@@PASS target=src/ count=0", "@@FAIL target=src/ count=2 rc=1"), "Strict static typecheck"),
    ("PB-14", "test_and_lint", "ai_to_code", "Execute 200 seeded property-based fuzz iterations against the wire parser.", "@@FUZZ target=parser count=200", ("@@PASS target=parser count=200 ms=620",), "Seeded fuzz verification"),
    ("PB-15", "test_and_lint", "code_to_ai", "The optional FastAPI ASGI test was skipped because fastapi is not installed in bare stdlib.", "@@SKIPPED target=test_fastapi reason=OPTIONAL_EXTRA", ("@@OK target=suite",), "Clean optional skip"),
    ("PB-16", "test_and_lint", "ai_to_code", "Format all Python source files in dry-run check mode without mutating disk.", "@@FORMAT target=src/ mode=DRY_RUN", ("@@CLEAN target=src/ count=0", "@@DIRTY target=src/ count=2"), "Dry-run formatting check"),
    # Scenario 3: filesystem_mutation (8)
    ("PB-17", "filesystem_mutation", "ai_to_code", "Read lines 1 through 60 of pack.toml without modifying any file on disk.", "@@READ path=pack.toml start=1 end=60", ("@@OK target=pack.toml ms=1",), "Bounded line-window read"),
    ("PB-18", "filesystem_mutation", "ai_to_code", "Write the complete updated plugin module atomically using temp staging and replace.", "@@WRITE path=src/plugin.py mode=ATOMIC", ("@@WRITTEN path=src/plugin.py chars=6400",), "Atomic file write"),
    ("PB-19", "filesystem_mutation", "code_to_ai", "File src/plugin.py was written atomically with 6400 characters and SHA-256 prefix 4a8b9c1d2e3f.", "@@WRITTEN path=src/plugin.py chars=6400 sha256=4a8b9c1d2e3f", ("@@VERIFY target=src/plugin.py sha256=4a8b9c1d2e3f",), "Atomic write receipt"),
    ("PB-20", "filesystem_mutation", "ai_to_code", "Apply a 12-line targeted patch to src/lexicon.py preserving all surrounding behavior.", "@@PATCH path=src/lexicon.py lines=12", ("@@UPDATED path=src/lexicon.py lines=12",), "Minimal targeted patch"),
    ("PB-21", "filesystem_mutation", "ai_to_code", "Restrict credentials.env file permissions to owner read-write mode 0600 immediately.", "@@CHMOD path=secrets/credentials.env perm=0600", ("@@OK target=secrets/credentials.env",), "Secret permission hardening"),
    ("PB-22", "filesystem_mutation", "ai_to_code", "Flip the current generation symlink atomically to point at verified gen-0006.", "@@LINK path=generations/gen-0006 dst=current", ("@@UPDATED path=current",), "Atomic symlink flip"),
    ("PB-23", "filesystem_mutation", "code_to_ai", "The requested manifest file pack.toml does not exist at the expected path.", "@@MISSING path=pack.toml", ("@@CREATE path=pack.toml",), "Missing file fault"),
    ("PB-24", "filesystem_mutation", "ai_to_code", "Append one hash-chained audit record line to the write-ahead ledger wal.jsonl.", "@@APPEND path=wal.jsonl lines=1", ("@@WRITTEN path=wal.jsonl",), "Append-only WAL update"),
    # Scenario 4: drift_and_heal (8)
    ("PB-25", "drift_and_heal", "ai_to_code", "Run the full ecosystem doctor check in strict mode across config, kernel, and locks.", "@@DOCTOR mode=STRICT", ("@@HEALTHY target=ecosystem score=1.0", "@@DRIFT target=locks count=1"), "Ecosystem doctor"),
    ("PB-26", "drift_and_heal", "code_to_ai", "Detected 1 SHA-256 manifest digest mismatch inside packs.lock.", "@@DRIFT target=packs.lock count=1", ("@@HEAL target=packs.lock mode=DRY_RUN",), "Lockfile drift alert"),
    ("PB-27", "drift_and_heal", "ai_to_code", "Preview transactional self-healing for drifted lockfiles without mutating live state.", "@@HEAL target=locks mode=DRY_RUN", ("@@READY target=heal_plan",), "Dry-run heal preview"),
    ("PB-28", "drift_and_heal", "ai_to_code", "Apply atomic self-healing plan with automatic rollback safety net.", "@@HEAL target=locks mode=ATOMIC", ("@@HEALED target=locks gen=gen-0007", "@@ROLLBACK gen=gen-0006 reason=DRIFT"), "Atomic live heal"),
    ("PB-29", "drift_and_heal", "code_to_ai", "Self-healing completed cleanly and committed atomic generation gen-0007.", "@@HEALED target=locks gen=gen-0007", ("@@CHECK target=drift mode=STRICT",), "Successful heal receipt"),
    ("PB-30", "drift_and_heal", "code_to_ai", "Post-heal verification regressed; automatically rolled back to Merkle-verified gen-0006.", "@@ROLLBACK gen=gen-0006 reason=POST_HEAL_FAIL", ("@@DIAGNOSE target=locks",), "Automatic rollback signal"),
    ("PB-31", "drift_and_heal", "ai_to_code", "Synchronize centralized VERSIONS.toml catalog across all 37 repositories in dry-run mode.", "@@SYNC target=VERSIONS.toml mode=DRY_RUN", ("@@SYNCED target=VERSIONS.toml count=37", "@@DRIFT target=VERSIONS.toml count=2"), "Version catalog sync"),
    ("PB-32", "drift_and_heal", "ai_to_code", "Recompile federated pack genome bundle after updating pack.toml and tests.", "@@COMPILE target=public/directives", ("@@SEALED target=pack_genome.json sha256=abcdef123456",), "Pack genome compilation"),
    # Scenario 5: door_and_human_gate (8)
    ("PB-33", "door_and_human_gate", "ai_to_code", "Classify whether publishing the new package to a public registry is reversible.", "@@CLASSIFY target=publish", ("@@ONE_WAY_DOOR target=publish score=85.0", "@@TWO_WAY_DOOR target=publish score=10.0"), "Door reversibility gate"),
    ("PB-34", "door_and_human_gate", "code_to_ai", "Action classified as ONE_WAY_DOOR with risk score 85.0; halting for human approval.", "@@WAIT_HUMAN target=publish door=ONE_WAY_DOOR", ("@@APPROVE actor=maintainer target=publish", "@@REJECT actor=maintainer reason=DEFER"), "Irreversible halt"),
    ("PB-35", "door_and_human_gate", "code_to_ai", "Action classified as TWO_WAY_DOOR with local blast radius; safe to proceed autonomously.", "@@TWO_WAY_DOOR target=refactor score=10.0", ("@@APPLY target=refactor mode=ATOMIC",), "Reversible fast-path"),
    ("PB-36", "door_and_human_gate", "ai_to_code", "Ask the maintainer to confirm the release tag before creating an irreversible public release.", "@@ASK query=confirm_release_v250 door=ONE_WAY_DOOR", ("@@APPROVE actor=maintainer target=release", "@@REJECT actor=maintainer reason=HOLD"), "Explicit human prompt"),
    ("PB-37", "door_and_human_gate", "bidirectional", "Maintainer granted explicit approval for the held release action.", "@@APPROVE actor=maintainer target=release", ("@@RELEASE target=directives version=2.5.0 door=ONE_WAY_DOOR",), "Human sign-off"),
    ("PB-38", "door_and_human_gate", "bidirectional", "Independent read-only security verifier vetoed release due to rule CWE-78.", "@@VETO actor=sec-verifier rule=CWE-78", ("@@HOLD target=release door=ONE_WAY_DOOR", "@@PATCH path=src/runner.py lines=4"), "Read-only quality veto"),
    ("PB-39", "door_and_human_gate", "ai_to_code", "Solve Dung grounded argumentation over the competing architectural proposals.", "@@ADJUDICATE target=proposals.json", ("@@APPROVE actor=council target=option_a", "@@ABSTAIN target=proposals.json score=0.5"), "Dialectical adjudication"),
    ("PB-40", "door_and_human_gate", "ai_to_code", "Rank the four candidate architectures using paired TOPSIS and VIKOR scoring.", "@@RANK target=mcda.json count=4", ("@@OK target=mcda.json",), "Paired MCDA ranking"),
    # Scenario 6: subagent_orchestration (8)
    ("PB-41", "subagent_orchestration", "ai_to_code", "Spawn an independent read-only verifier subagent to audit the completed diff cold.", "@@SPAWN role=verifier mode=READ_ONLY", ("@@ACK ref=SPAWN actor=harness", "@@READY target=verifier actor=verifier"), "Author != verifier spawn"),
    ("PB-42", "subagent_orchestration", "ai_to_code", "Assign strictly disjoint write ownership of tests/ to the test-author worker.", "@@ASSIGN role=test-author path=tests/", ("@@ACK ref=ASSIGN actor=test-author", "@@CONFLICT path=tests/ reason=OVERLAP"), "Bernstein write-set lock"),
    ("PB-43", "subagent_orchestration", "ai_to_code", "Dispatch the verified implementation wave across all ready workers.", "@@DISPATCH role=wave-1 target=src/", ("@@RUNNING actor=wave-1 ms=0",), "Parallel wave dispatch"),
    ("PB-44", "subagent_orchestration", "ai_to_code", "Yield the turn and wait reactively for the verifier subagent notification.", "@@AWAIT actor=verifier ms=30000", ("@@NOTIFY actor=verifier ref=VERIFIED", "@@TIMEOUT target=verifier ms=30000"), "Reactive no-poll wait"),
    ("PB-45", "subagent_orchestration", "code_to_ai", "Worker builder-2 showed zero progress for 120000 milliseconds and appears stalled.", "@@STALLED actor=builder-2 ms=120000", ("@@POLL actor=builder-2", "@@KILL actor=builder-2"), "Stall watchdog alert"),
    ("PB-46", "subagent_orchestration", "ai_to_code", "Hand control back to the planning model because verification failed twice.", "@@ENTER_PLAN reason=VERIFICATION_FAILED_TWICE", ("@@ACK ref=ENTER_PLAN actor=harness",), "Plan review handback"),
    ("PB-47", "subagent_orchestration", "ai_to_code", "Transfer compact SHA-256 verified handoff summary to the release verifier.", "@@HANDOFF role=release-verifier sha256=1a2b3c4d5e6f", ("@@ACK ref=HANDOFF actor=release-verifier",), "Compact role handoff"),
    ("PB-48", "subagent_orchestration", "ai_to_code", "Terminate finished worker builder-1 now that its branch has landed cleanly.", "@@KILL actor=builder-1", ("@@KILLED actor=builder-1 rc=0",), "Clean worker teardown"),
    # Scenario 7: search_and_vault (8)
    ("PB-49", "search_and_vault", "ai_to_code", "Search the read-only Knowledge Palace graph for codec tunnels capped at 10 results.", "@@SEARCH target=palace query=codecs limit=10", ("@@OK target=palace count=6 ms=4",), "Bounded palace search"),
    ("PB-50", "search_and_vault", "ai_to_code", "Look up the exact directive specification for token ROLLBACK in the registry.", "@@LOOKUP key=ROLLBACK target=lexicon", ("@@OK target=lexicon count=1 ms=1",), "Exact lexicon lookup"),
    ("PB-51", "search_and_vault", "ai_to_code", "Mount the local SQLite FTS5 vault in strictly read-only immutable mode.", "@@MOUNT target=vaults/directives mode=READ_ONLY", ("@@OK target=vaults/directives",), "Immutable vault mount"),
    ("PB-52", "search_and_vault", "ai_to_code", "Grep for register_context_codecs across tqr-core/src capped at 20 hits.", "@@GREP target=tqr-core/src query=register_context_codecs limit=20", ("@@OK target=tqr-core/src count=4 ms=8",), "Bounded regex search"),
    ("PB-53", "search_and_vault", "code_to_ai", "Served the requested lookup directly from deterministic cache in 1 millisecond.", "@@CACHE_HIT key=lexicon_v1 ms=1", ("@@OK target=lexicon",), "Fast cache hit"),
    ("PB-54", "search_and_vault", "ai_to_code", "Retrieve lines 38 through 52 from spilled test output digest 9f86d081884c.", "@@SLICE sha256=9f86d081884c start=38 end=52", ("@@CHUNK start=38 end=52 chars=640",), "On-demand CAS slice"),
    ("PB-55", "search_and_vault", "code_to_ai", "80 matching records exist; returning the first 20 within the result ceiling.", "@@MORE count=80 limit=20", ("@@SLICE sha256=9f86d081884c start=21 end=40", "@@EOF count=20"), "Pagination signal"),
    ("PB-56", "search_and_vault", "ai_to_code", "Sample 5 representative rows from the dataset without scanning the full archive.", "@@SAMPLE target=events.jsonl count=5", ("@@OK target=events.jsonl count=5",), "Bounded sample"),
    # Scenario 8: sealing_and_receipts (8)
    ("PB-57", "sealing_and_receipts", "ai_to_code", "Compute deterministic SHA-256 digest of pack.toml for lockfile verification.", "@@HASH target=pack.toml", ("@@RECEIPT target=pack.toml sha256=9f86d081884c ok=true",), "Manifest hashing"),
    ("PB-58", "sealing_and_receipts", "ai_to_code", "Verify the full SHA-256 hash chain across wal.jsonl in constant time.", "@@VERIFY target=wal.jsonl mode=STRICT", ("@@VERIFIED target=wal.jsonl sha256=e3b0c44298fc", "@@FAIL target=wal.jsonl count=1 rc=1"), "Hash-chain verification"),
    ("PB-59", "sealing_and_receipts", "ai_to_code", "Seal PUBLISH_RECEIPT.json after confirming zero firewall findings.", "@@SEAL target=PUBLISH_RECEIPT.json", ("@@SEALED target=PUBLISH_RECEIPT.json sha256=4a8b9c1d2e3f",), "Release receipt seal"),
    ("PB-60", "sealing_and_receipts", "code_to_ai", "Emitted cryptographic witness receipt confirming publish-audit passed cleanly.", "@@RECEIPT target=publish-audit sha256=e3b0c44298fc ok=true", ("@@DONE target=publish-audit",), "Audit witness receipt"),
    ("PB-61", "sealing_and_receipts", "ai_to_code", "Prove that the task execution DAG is acyclic and Bernstein-disjoint across all waves.", "@@PROVE target=wave.json mode=STRICT", ("@@VERIFIED target=wave.json", "@@CYCLE_ERR target=wave.json"), "DAG acyclicity proof"),
    ("PB-62", "sealing_and_receipts", "ai_to_code", "Normalize the directive specification and confirm Markov fixed-point idempotence.", "@@CONVERGE target=spec.dirc count=2", ("@@PASS target=spec.dirc count=2",), "Idempotence proof"),
    ("PB-63", "sealing_and_receipts", "ai_to_code", "Record a resumable checkpoint after completing Step 3 with its receipt hash.", "@@CHECKPOINT gen=step-3 sha256=1234567890ab", ("@@RECEIPT target=step-3 sha256=1234567890ab ok=true",), "Milestone checkpoint"),
    ("PB-64", "sealing_and_receipts", "ai_to_code", "Verify pack.toml and factory.yaml strictly against Draft 2020-12 schemas.", "@@VALIDATE target=pack.toml mode=STRICT", ("@@PASS target=pack.toml count=0", "@@SCHEMA_ERR key=tier reason=INVALID_ENUM"), "Schema validation"),
    # Scenario 9: budget_and_backpressure (8)
    ("PB-65", "budget_and_backpressure", "code_to_ai", "Lifecycle hook payload reached 8412 characters, exceeding the strict 8000-character ceiling.", "@@BUDGET_CAP target=hook limit=8000 actual=8412", ("@@TRUNCATE target=hook limit=8000",), "Hook ceiling alert"),
    ("PB-66", "budget_and_backpressure", "ai_to_code", "Truncate the hook payload cleanly at 8000 characters while preserving valid JSON.", "@@TRUNCATE target=hook limit=8000", ("@@OK target=hook count=7980",), "Bounded hook truncation"),
    ("PB-67", "budget_and_backpressure", "ai_to_code", "Compress the long diagnostic prompt to fit under 3600 characters without losing tokens.", "@@COMPRESS target=prompt.md limit=3600", ("@@OK target=prompt.md count=3200",), "Context compression"),
    ("PB-68", "budget_and_backpressure", "code_to_ai", "Upstream API returned HTTP 429 rate limit; wait 5000 milliseconds before retrying.", "@@RATE_LIMIT target=api ms=5000", ("@@WAIT target=api ms=5000", "@@RETRY target=api attempt=2 ms=5000"), "Backpressure signal"),
    ("PB-69", "budget_and_backpressure", "code_to_ai", "Remaining session token quota fell to 12 percent; switch to compact directive mode.", "@@QUOTA_LOW target=tokens ratio=0.12", ("@@TRANSDUCE target=session",), "Quota conservation trigger"),
    ("PB-70", "budget_and_backpressure", "code_to_ai", "Verbose pytest output of 420 lines was spilled off-context under SHA-256 prefix 9f86d081884c.", "@@SPILL target=pytest sha256=9f86d081884c lines=420 chars=18400", ("@@SLICE sha256=9f86d081884c start=400 end=420",), "Zero-bloat log spill"),
    ("PB-71", "budget_and_backpressure", "ai_to_code", "Render a compact 3200-character system prompt reference block for core directives.", "@@RENDER target=prompt limit=3200", ("@@OK target=prompt count=2980",), "Bounded prompt rendering"),
    ("PB-72", "budget_and_backpressure", "code_to_ai", "No action was required because the target already satisfies all invariants cleanly.", "@@NOOP reason=ALREADY_CLEAN", ("@@DONE target=check",), "Zero-noise clean noop"),
    # Scenario 10: fault_and_recovery (8)
    ("PB-73", "fault_and_recovery", "code_to_ai", "Command execution timed out after 30000 milliseconds before producing exit code.", "@@TIMEOUT target=suite ms=30000", ("@@RETRY target=suite attempt=2 ms=60000", "@@ABORT target=suite reason=TIMEOUT"), "Bounded timeout fault"),
    ("PB-74", "fault_and_recovery", "ai_to_code", "Retry the flaky readiness probe on attempt 2 with a 2000-millisecond timeout.", "@@RETRY target=probe attempt=2 ms=2000", ("@@HEALTHY target=probe score=1.0", "@@ABORT target=probe reason=BROKEN"), "Bounded jitter retry"),
    ("PB-75", "fault_and_recovery", "code_to_ai", "Detected CLI subcommand collision on reserved core command name 'commands'.", "@@COLLISION key=commands target=cli", ("@@PATCH path=src/plugin.py lines=4",), "Namespace collision fault"),
    ("PB-76", "fault_and_recovery", "code_to_ai", "Detected write-write conflict between two concurrent workers on plugin.py.", "@@CONFLICT path=plugin.py reason=WRITE_WRITE", ("@@SPLIT target=wave count=2", "@@ESCALATE role=planner reason=CONFLICT severity=HIGH"), "Parallel write conflict"),
    ("PB-77", "fault_and_recovery", "code_to_ai", "Wire frame on line 3 failed syntax parsing due to an unterminated quoted string.", "@@SYNTAX_ERR path=stream.dirc start=3", ("@@NORMALIZE target=stream.dirc",), "Wire syntax fault"),
    ("PB-78", "fault_and_recovery", "code_to_ai", "Parameter count failed schema validation because an integer was expected.", "@@SCHEMA_ERR key=count reason=EXPECTED_INT", ("@@NACK ref=TEST reason=SCHEMA_ERR",), "Typed slot fault"),
    ("PB-79", "fault_and_recovery", "code_to_ai", "Sandbox blocked access to host configuration path; escalate or run isolated unsandboxed.", "@@PERM_ERR path=config.toml", ("@@UNSANDBOXED target=config.toml door=TWO_WAY_DOOR",), "Sandbox boundary fault"),
    ("PB-80", "fault_and_recovery", "code_to_ai", "Unrecoverable write-ahead ledger corruption detected; halt immediately and roll back.", "@@FATAL target=wal.jsonl reason=CORRUPT_WAL", ("@@HALT reason=CORRUPT_WAL severity=CRITICAL", "@@ROLLBACK gen=gen-0005 reason=CORRUPT_WAL"), "Fatal fault recovery"),
)


def _build_phrasebook() -> tuple[PhrasebookEntry, ...]:
    entries: list[PhrasebookEntry] = []
    for pid, scenario, direction, prose, frame, replies, notes in _RAW_PHRASEBOOK:
        t_before = estimate_bpe_tokens(prose)
        t_after = estimate_bpe_tokens(frame)
        savings = round((1.0 - (t_after / max(1, t_before))) * 100.0, 2)
        entries.append(
            PhrasebookEntry(
                id=pid,
                scenario=scenario,
                direction=direction,
                verbose_prose=prose,
                compact_frame=frame,
                reply_frames=replies,
                token_savings_pct=savings,
                notes=notes,
            )
        )
    return tuple(entries)


DIRECTIVE_PHRASEBOOK: tuple[PhrasebookEntry, ...] = _build_phrasebook()
PHRASEBOOK_SCENARIOS: tuple[str, ...] = tuple(
    sorted({entry.scenario for entry in DIRECTIVE_PHRASEBOOK})
)


def search_phrasebook(
    query: str = "",
    *,
    scenario: str | None = None,
    direction: str | None = None,
    limit: int = 15,
) -> dict[str, Any]:
    """Search the 80-entry bidirectional control phrasebook by scenario, direction, or intent."""
    bounded = max(1, min(100, int(limit)))
    scen_norm = scenario.strip().lower() if scenario else None
    dir_norm = direction.strip().lower() if direction else None
    q_low = query.strip().lower()
    q_terms = [tok for tok in re.findall(r"[a-z0-9_]+", q_low) if len(tok) >= 2]

    filtered = [
        entry
        for entry in DIRECTIVE_PHRASEBOOK
        if (not scen_norm or entry.scenario == scen_norm)
        and (not dir_norm or entry.direction == dir_norm)
    ]

    if not q_low:
        sliced = [entry.to_dict() for entry in filtered[:bounded]]
        avg_savings = (
            round(sum(e.token_savings_pct for e in filtered) / len(filtered), 2)
            if filtered
            else 0.0
        )
        return {
            "query": query.strip(),
            "scenario": scen_norm,
            "direction": dir_norm,
            "count": len(sliced),
            "total_matching": len(filtered),
            "scenarios": list(PHRASEBOOK_SCENARIOS),
            "avg_token_savings_pct": avg_savings,
            "entries": sliced,
        }

    scored: list[tuple[int, str, PhrasebookEntry]] = []
    for entry in filtered:
        hay_frame = entry.compact_frame.lower()
        hay_prose = entry.verbose_prose.lower()
        hay_notes = entry.notes.lower()
        score = 0
        if q_low in hay_frame:
            score += 40
        if q_low in hay_prose:
            score += 25
        if q_low in hay_notes or q_low == entry.scenario:
            score += 20
        for term in q_terms:
            if term in hay_frame:
                score += 15
            if term in hay_prose:
                score += 8
            if term in hay_notes:
                score += 6
        if score > 0:
            scored.append((score, entry.id, entry))

    scored.sort(key=lambda item: (-item[0], item[1]))
    top = [item[2] for item in scored[:bounded]]
    avg_savings = (
        round(sum(e.token_savings_pct for e in top) / len(top), 2) if top else 0.0
    )
    return {
        "query": query.strip(),
        "scenario": scen_norm,
        "direction": dir_norm,
        "count": len(top),
        "total_matching": len(scored),
        "scenarios": list(PHRASEBOOK_SCENARIOS),
        "avg_token_savings_pct": avg_savings,
        "entries": [e.to_dict() for e in top],
    }


__all__ = [
    "CODEC_HEADER",
    "CODEC_ID",
    "CODEC_VERSION",
    "DIRECTIVE_PHRASEBOOK",
    "PHRASEBOOK_SCENARIOS",
    "SENTINEL",
    "PhrasebookEntry",
    "decode_frame",
    "encode_frame",
    "estimate_bpe_tokens",
    "extract_stream_frames",
    "normalize_directive_text",
    "render_prompt_reference",
    "search_phrasebook",
    "slice_spilled_output",
    "spill_output_to_frame",
    "transduce_prose",
    "validate_typed_value",
    "verify_dialogue",
]
