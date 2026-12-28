"""Self-contained harness-pack/v1.1 plugin for Open Factory Spec validation and conveyors."""

from __future__ import annotations

import importlib
import re
from collections.abc import Callable, Iterable, Mapping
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


BATTERY_NAME = "battery-factory-flows"
PACK_NAME = BATTERY_NAME
BATTERY_VERSION = "2.5.0"
PACK_PROTOCOL = "harness-pack/v1.1"
MAX_HOOK_CHARS = 8000
WORKFLOW_ID = "battery_factory_conveyor"
LINE_NAME = "harness-pack-conveyor-line"

CONVEYOR_VERSION = "2.3.0"
CONVEYOR_STAGES: tuple[str, ...] = (
    "intake",
    "spec",
    "qloom-wave",
    "implement",
    "holdout-qa",
    "doc-publish",
    "release",
)
FORGE_CONVEYOR_ACTIONS: tuple[str, ...] = (
    "plan",
    "init",
    "prepare-bump",
    "run-gates",
    "commit-release",
    "verify-rc",
    "os-sync",
    "scrub-history",
    "publish-release",
    "batch-publish",
    "batch-status",
    "batch-run",
)
VIEW_ID = "pack-factory-7stage"
VIEW_ROUTE = "#view=pack-factory-7stage"
VIEW_ENDPOINT = "/api/v1/packs/battery-factory-flows/status"

_VALID_MODES: frozenset[str] = frozenset({"single", "fleet"})


_INT_RE = re.compile(r"^-?[0-9]+$")
_FLOAT_RE = re.compile(r"^-?[0-9]+\.[0-9]+$")


def _strip_inline_comment(value: str) -> str:
    """Strip unquoted inline YAML `#` comments cleanly."""
    in_single = False
    in_double = False
    escaped = False
    for idx, ch in enumerate(value):
        if escaped:
            escaped = False
            continue
        if ch == "\\" and in_double:
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == "#" and not in_single and not in_double and (idx == 0 or value[idx - 1].isspace()):
            return value[:idx].rstrip()
    return value.rstrip()


def _split_top_level(text: str, sep: str) -> list[str]:
    """Split a flow sequence/mapping string on top-level separators outside quotes."""
    parts: list[str] = []
    buf: list[str] = []
    in_single = False
    in_double = False
    depth = 0
    for ch in text:
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif not in_single and not in_double:
            if ch in "[{":
                depth += 1
            elif ch in "]}":
                depth = max(0, depth - 1)
            elif ch == sep and depth == 0:
                parts.append("".join(buf).strip())
                buf = []
                continue
        buf.append(ch)
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def _split_key_value(text: str) -> tuple[str, str] | None:
    """Split a YAML mapping entry `key: value` ignoring colons inside quotes or URLs."""
    in_single = False
    in_double = False
    for idx, ch in enumerate(text):
        if ch == "'" and not in_double:
            in_single = not in_single
        elif ch == '"' and not in_single:
            in_double = not in_double
        elif ch == ":" and not in_single and not in_double:
            next_ch = text[idx + 1] if idx + 1 < len(text) else ""
            if next_ch == "" or next_ch.isspace():
                raw_key = text[:idx].strip()
                if not raw_key:
                    return None
                if (raw_key.startswith('"') and raw_key.endswith('"')) or (
                    raw_key.startswith("'") and raw_key.endswith("'")
                ):
                    raw_key = raw_key[1:-1]
                return raw_key, text[idx + 1 :].strip()
    return None


def _parse_yaml_scalar(raw: str) -> Any:
    """Parse a YAML scalar or inline flow collection using pure stdlib."""
    cleaned = _strip_inline_comment(raw).strip()
    if not cleaned:
        return ""
    if len(cleaned) >= 2 and cleaned[0] == '"' and cleaned[-1] == '"':
        return cleaned[1:-1].replace('\\"', '"').replace("\\\\", "\\")
    if len(cleaned) >= 2 and cleaned[0] == "'" and cleaned[-1] == "'":
        return cleaned[1:-1].replace("''", "'")
    if cleaned.startswith("[") and cleaned.endswith("]"):
        inner = cleaned[1:-1].strip()
        if not inner:
            return []
        return [_parse_yaml_scalar(item) for item in _split_top_level(inner, ",")]
    if cleaned.startswith("{") and cleaned.endswith("}"):
        inner = cleaned[1:-1].strip()
        if not inner:
            return {}
        out: dict[str, Any] = {}
        for pair in _split_top_level(inner, ","):
            kv = _split_key_value(pair)
            if kv is not None:
                out[kv[0]] = _parse_yaml_scalar(kv[1])
        return out

    lower = cleaned.lower()
    if lower in {"null", "~"}:
        return None
    if lower == "true":
        return True
    if lower == "false":
        return False
    if _INT_RE.fullmatch(cleaned):
        return int(cleaned)
    if _FLOAT_RE.fullmatch(cleaned):
        return float(cleaned)
    return cleaned


def _next_meaningful_index(lines: list[str], start_idx: int) -> int:
    """Advance past empty lines and full-line YAML comments."""
    idx = start_idx
    while idx < len(lines):
        stripped = lines[idx].strip()
        if stripped and not stripped.startswith("#"):
            return idx
        idx += 1
    return idx


def _parse_block_scalar(lines: list[str], start_idx: int, parent_indent: int, style: str) -> tuple[str, int]:
    """Parse a YAML folded (`>`, `>-`) or literal (`|`, `|-`) block scalar."""
    idx = start_idx
    collected: list[str] = []
    block_indent: int | None = None
    while idx < len(lines):
        raw_line = lines[idx]
        stripped = raw_line.strip()
        if not stripped:
            collected.append("")
            idx += 1
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        if indent <= parent_indent:
            break
        if block_indent is None:
            block_indent = indent
        collected.append(raw_line[min(indent, block_indent) :])
        idx += 1
    while collected and collected[-1] == "":
        collected.pop()
    if style.startswith(">"):
        text = " ".join(part.strip() for part in collected if part.strip())
    else:
        text = "\n".join(collected)
    return text, idx


def _parse_yaml_block(lines: list[str], start_idx: int, min_indent: int) -> tuple[Any, int]:
    """Recursively parse an indented YAML mapping or sequence block."""
    idx = _next_meaningful_index(lines, start_idx)
    if idx >= len(lines):
        return None, idx
    raw_line = lines[idx]
    indent = len(raw_line) - len(raw_line.lstrip(" "))
    if indent < min_indent:
        return None, idx
    stripped = raw_line.strip()
    if stripped == "-" or stripped.startswith("- "):
        return _parse_yaml_list(lines, idx, indent)
    return _parse_yaml_mapping(lines, idx, indent)


def _parse_yaml_mapping(lines: list[str], start_idx: int, map_indent: int) -> tuple[dict[str, Any], int]:
    """Parse a YAML mapping at `map_indent`, supporting nested dicts, lists, and block scalars."""
    mapping: dict[str, Any] = {}
    idx = start_idx
    while True:
        idx = _next_meaningful_index(lines, idx)
        if idx >= len(lines):
            break
        raw_line = lines[idx]
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        stripped = raw_line.strip()
        if indent < map_indent:
            break
        if indent > map_indent:
            break
        if stripped == "-" or stripped.startswith("- "):
            break
        kv = _split_key_value(stripped)
        if kv is None:
            raise ValueError(f"Malformed YAML mapping line {idx + 1}: {stripped!r}")
        key, raw_val = kv
        val_clean = _strip_inline_comment(raw_val).strip()
        idx += 1
        if val_clean in {">", ">-", "|", "|-"}:
            mapping[key], idx = _parse_block_scalar(lines, idx, map_indent, val_clean)
        elif val_clean == "":
            peek = _next_meaningful_index(lines, idx)
            if peek < len(lines):
                next_raw = lines[peek]
                next_indent = len(next_raw) - len(next_raw.lstrip(" "))
                next_stripped = next_raw.strip()
                if next_indent > map_indent or (
                    next_indent == map_indent
                    and (next_stripped == "-" or next_stripped.startswith("- "))
                ):
                    mapping[key], idx = _parse_yaml_block(lines, peek, next_indent)
                else:
                    mapping[key] = None
            else:
                mapping[key] = None
        else:
            mapping[key] = _parse_yaml_scalar(val_clean)
    return mapping, idx


def _parse_yaml_list(lines: list[str], start_idx: int, list_indent: int) -> tuple[list[Any], int]:
    """Parse a YAML sequence at `list_indent`, including lists of mappings and nested lists."""
    items: list[Any] = []
    idx = start_idx
    while True:
        idx = _next_meaningful_index(lines, idx)
        if idx >= len(lines):
            break
        raw_line = lines[idx]
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        stripped = raw_line.strip()
        if indent != list_indent or not (stripped == "-" or stripped.startswith("- ")):
            break

        rest = stripped[1:].lstrip(" ")
        item_col = list_indent + (len(stripped) - len(rest))
        idx += 1

        if not rest or rest.startswith("#"):
            peek = _next_meaningful_index(lines, idx)
            if peek < len(lines):
                next_indent = len(lines[peek]) - len(lines[peek].lstrip(" "))
                if next_indent > list_indent:
                    child, idx = _parse_yaml_block(lines, peek, next_indent)
                    items.append(child)
                    continue
            items.append(None)
            continue

        kv = _split_key_value(rest)
        if kv is not None:
            item_map: dict[str, Any] = {}
            key, raw_val = kv
            val_clean = _strip_inline_comment(raw_val).strip()
            if val_clean in {">", ">-", "|", "|-"}:
                item_map[key], idx = _parse_block_scalar(lines, idx, item_col, val_clean)
            elif val_clean == "":
                peek = _next_meaningful_index(lines, idx)
                if peek < len(lines):
                    next_raw = lines[peek]
                    next_indent = len(next_raw) - len(next_raw.lstrip(" "))
                    next_stripped = next_raw.strip()
                    if next_indent > item_col or (
                        next_indent == item_col
                        and (next_stripped == "-" or next_stripped.startswith("- "))
                    ):
                        item_map[key], idx = _parse_yaml_block(lines, peek, next_indent)
                    else:
                        item_map[key] = None
                else:
                    item_map[key] = None
            else:
                item_map[key] = _parse_yaml_scalar(val_clean)

            # Parse sibling keys belonging to this list-item mapping.
            peek_sib = _next_meaningful_index(lines, idx)
            if peek_sib < len(lines):
                sib_raw = lines[peek_sib]
                sib_indent = len(sib_raw) - len(sib_raw.lstrip(" "))
                sib_stripped = sib_raw.strip()
                if sib_indent > list_indent and not (
                    sib_stripped == "-" or sib_stripped.startswith("- ")
                ):
                    extra_map, idx = _parse_yaml_mapping(lines, peek_sib, sib_indent)
                    item_map.update(extra_map)
            items.append(item_map)
        else:
            items.append(_parse_yaml_scalar(rest))
    return items, idx


def _parse_yaml_stdlib(yaml_text: str) -> dict[str, Any]:
    """Parse canonical ofs/v1 YAML manifests using pure Python stdlib (zero PyYAML required)."""
    lines = yaml_text.splitlines()
    parsed, _ = _parse_yaml_block(lines, 0, 0)
    if not isinstance(parsed, dict):
        raise ValueError("OFS YAML root must be a mapping object.")
    return parsed


def _parse_yaml_payload(yaml_text: str) -> dict[str, Any]:
    """Parse YAML safely using PyYAML when present or the full stdlib fallback."""
    try:
        yaml = importlib.import_module("yaml")

        loaded = yaml.safe_load(yaml_text)
        if not isinstance(loaded, dict):
            raise ValueError("OFS YAML root must be a mapping object.")
        return dict(loaded)
    except ImportError:
        return _parse_yaml_stdlib(yaml_text)


def check_worker_write_sets(workers: Iterable[Mapping[str, Any]]) -> list[dict[str, str]]:
    """Verify Bernstein write-set disjointness across OFS worker definitions."""
    owners: dict[str, str] = {}
    conflicts: list[dict[str, str]] = []

    for idx, worker in enumerate(workers):
        worker_id = str(worker.get("id") or f"worker-{idx}")
        raw_writes = worker.get("write_set")
        if not isinstance(raw_writes, list):
            continue
        for raw_path in raw_writes:
            norm = str(raw_path).strip().rstrip("/")
            if not norm:
                continue
            for existing_path, existing_owner in owners.items():
                if existing_owner == worker_id:
                    continue
                if (
                    norm == existing_path
                    or norm.startswith(existing_path + "/")
                    or existing_path.startswith(norm + "/")
                ):
                    conflicts.append(
                        {
                            "worker_a": existing_owner,
                            "worker_b": worker_id,
                            "path_a": existing_path,
                            "path_b": norm,
                        }
                    )
            owners[norm] = worker_id
    return conflicts


def _validate_ofs_header_and_metadata(
    doc: Mapping[str, Any],
    errors: list[str],
) -> tuple[str, str, bool, bool]:
    api_version = doc.get("apiVersion")
    if api_version != "ofs/v1":
        errors.append(f"Expected apiVersion == 'ofs/v1', got {api_version!r}.")

    kind = doc.get("kind")
    if kind != "SoftwareFactory":
        errors.append(f"Expected kind == 'SoftwareFactory', got {kind!r}.")

    metadata = doc.get("metadata")
    if not isinstance(metadata, Mapping):
        errors.append("Missing required mapping: metadata.")
        metadata = {}

    meta_name = metadata.get("name")
    if not isinstance(meta_name, str) or not meta_name.strip():
        errors.append("metadata.name must be a non-empty string.")

    mode = metadata.get("mode", "single")
    if mode not in _VALID_MODES:
        errors.append(f"metadata.mode must be one of {sorted(_VALID_MODES)}, got {mode!r}.")

    private_quarantined = bool(metadata.get("private_quarantined", False))
    allow_public_release = bool(metadata.get("allow_public_release", False))
    if private_quarantined and allow_public_release:
        errors.append(
            "Conflict: metadata.private_quarantined=true forbids allow_public_release=true."
        )

    repos = metadata.get("repos")
    if not isinstance(repos, list) or not repos or not all(isinstance(r, str) and r.strip() for r in repos):
        errors.append("metadata.repos must be a non-empty list of repository names.")

    return str(meta_name or ""), str(mode), private_quarantined, allow_public_release


def _validate_ofs_workers(
    doc: Mapping[str, Any],
    errors: list[str],
    warnings: list[str],
) -> list[dict[str, str]]:
    workers_raw = doc.get("workers")
    if not isinstance(workers_raw, list) or not workers_raw:
        warnings.append("No workers declared; add isolated spec/builder/verifier workers.")
        return []
    worker_maps = [w for w in workers_raw if isinstance(w, Mapping)]
    worker_ids = [str(w.get("id", "")) for w in worker_maps]
    if len(worker_ids) != len(set(worker_ids)):
        errors.append("workers must declare unique id values.")
    bernstein_conflicts = check_worker_write_sets(worker_maps)
    if bernstein_conflicts:
        errors.append(
            f"Detected {len(bernstein_conflicts)} Bernstein write-set conflict(s) across workers."
        )
    return bernstein_conflicts


def _validate_ofs_stages(
    doc: Mapping[str, Any],
    errors: list[str],
    warnings: list[str],
) -> None:
    stages_raw = doc.get("stages")
    if not isinstance(stages_raw, list) or not stages_raw:
        warnings.append("No stages declared; define ordered isolated pipeline stages.")
        return
    last_order = 0
    for idx, stage in enumerate(stages_raw):
        if not isinstance(stage, Mapping):
            errors.append(f"stages[{idx}] must be a mapping.")
            continue
        order_val = stage.get("order")
        if not isinstance(order_val, int) or order_val <= last_order:
            errors.append(
                f"stages[{idx}] order must increase monotonically (got {order_val!r} after {last_order})."
            )
        else:
            last_order = order_val
        if stage.get("isolated_context") is not True:
            warnings.append(f"Stage {stage.get('id', idx)!r} omits isolated_context=true.")


def _validate_ofs_scorers(
    doc: Mapping[str, Any],
    errors: list[str],
    warnings: list[str],
) -> None:
    scorers_raw = doc.get("scorers")
    if not isinstance(scorers_raw, list) or not scorers_raw:
        warnings.append("No scorers declared; add deterministic verification scorers.")
        return
    det_orders: list[int] = []
    llm_judges: list[Mapping[str, Any]] = []
    for scorer in scorers_raw:
        if not isinstance(scorer, Mapping):
            continue
        stype = str(scorer.get("type", ""))
        order_num = scorer.get("order")
        if stype == "deterministic" and isinstance(order_num, int):
            det_orders.append(order_num)
        elif stype == "llm-judge":
            llm_judges.append(scorer)
    if not det_orders:
        errors.append("scorers must include at least one deterministic gate.")
    max_det = max(det_orders) if det_orders else 0
    for judge in llm_judges:
        j_order = judge.get("order")
        if isinstance(j_order, int) and j_order <= max_det:
            errors.append("llm-judge scorer must execute strictly after all deterministic scorers.")
        if judge.get("requires_deterministic_pass") is not True:
            errors.append("llm-judge scorer must set requires_deterministic_pass: true.")


def validate_ofs_manifest(spec_or_yaml: Mapping[str, Any] | str) -> dict[str, Any]:
    """Validate an Open Factory Spec (ofs/v1) mapping or YAML text deterministically."""
    errors: list[str] = []
    warnings: list[str] = []

    if isinstance(spec_or_yaml, str):
        try:
            doc: Mapping[str, Any] = _parse_yaml_payload(spec_or_yaml)
        except Exception as exc:
            return {
                "valid": False,
                "errors": [f"YAML parse error: {exc}"],
                "warnings": [],
                "bernstein_conflicts": [],
            }
    else:
        doc = spec_or_yaml

    name, mode, private_quarantined, allow_public_release = _validate_ofs_header_and_metadata(doc, errors)
    bernstein_conflicts = _validate_ofs_workers(doc, errors, warnings)
    _validate_ofs_stages(doc, errors, warnings)
    _validate_ofs_scorers(doc, errors, warnings)

    return {
        "battery": BATTERY_NAME,
        "valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings,
        "bernstein_conflicts": bernstein_conflicts,
        "name": name,
        "mode": mode,
        "private_quarantined": private_quarantined,
        "allow_public_release": allow_public_release,
    }


def build_factory_line_descriptor(
    name: str,
    *,
    repos: Iterable[str] = (),
    mode: str = "single",
    archetype: str = "harness-pack-public",
    private_quarantined: bool = False,
    allow_public_release: bool = True,
) -> dict[str, Any]:
    """Build a normalized domain-agnostic OFS production line descriptor."""
    cleaned_name = name.strip()
    if not cleaned_name:
        raise ValueError("Factory line name must be non-empty.")
    if mode not in _VALID_MODES:
        raise ValueError(f"Unsupported factory mode {mode!r}.")
    effective_public = False if private_quarantined else bool(allow_public_release)
    return {
        "line_id": cleaned_name,
        "id": cleaned_name,
        "name": cleaned_name,
        "pack": PACK_NAME,
        "tier": "battery",
        "source": PACK_NAME,
        "factory_spec": "factory.yaml",
        "apiVersion": "ofs/v1",
        "ofs_version": "ofs/v1",
        "mode": mode,
        "archetype": archetype,
        "private_quarantined": bool(private_quarantined),
        "allow_public_release": effective_public,
        "wire_protocol": PACK_PROTOCOL,
        "workflow_id": WORKFLOW_ID,
        "stages": list(CONVEYOR_STAGES),
        "repos": [str(r).strip() for r in repos if str(r).strip()],
    }


def build_conveyor_v23_blueprint() -> dict[str, Any]:
    """Return the deterministic 7-Stage Software Factory and Forge Release Conveyor v2.3 blueprint."""
    stage_details = [
        {"order": 1, "id": "intake", "isolated_context": True, "gate": "triage-and-scope"},
        {"order": 2, "id": "spec", "isolated_context": True, "gate": "sdd-spec-plan-tasks"},
        {"order": 3, "id": "qloom-wave", "isolated_context": True, "gate": "bernstein-disjoint-dag"},
        {"order": 4, "id": "implement", "isolated_context": True, "gate": "tdd-ruff-mypy-pytest"},
        {"order": 5, "id": "holdout-qa", "isolated_context": True, "gate": "author-neq-verifier-holdout"},
        {"order": 6, "id": "doc-publish", "isolated_context": True, "gate": "rostra-eloquence-publish-audit"},
        {"order": 7, "id": "release", "isolated_context": True, "gate": "one-way-door-rc-seal"},
    ]
    return {
        "battery": BATTERY_NAME,
        "pack": PACK_NAME,
        "conveyor_version": CONVEYOR_VERSION,
        "protocol": PACK_PROTOCOL,
        "stage_count": len(stage_details),
        "stages": stage_details,
        "actions": list(FORGE_CONVEYOR_ACTIONS),
        "action_count": len(FORGE_CONVEYOR_ACTIONS),
        "bernstein_disjoint": True,
        "andon_quarantine_on_failure": True,
    }


def build_kanban_work_orders_snapshot() -> dict[str, Any]:
    """Return deterministic 7-stage Kanban columns and sample work-order cards."""
    work_orders = [
        {
            "work_order_id": "WO-220-001",
            "title": "Verify harness-pack/v1.1 strict conformance across public packs",
            "stage": "holdout-qa",
            "door_type": "TWO_WAY_DOOR",
            "author_role": "corp-staff-python",
            "verifier_role": "corp-qa-holdout-auditor",
            "code_confidence_pct": 91.4,
            "status": "in_review",
        },
        {
            "work_order_id": "WO-220-002",
            "title": "Prepare Forge Release Conveyor v2.3 RC verification gate",
            "stage": "doc-publish",
            "door_type": "ONE_WAY_DOOR",
            "author_role": "corp-release-coordinator",
            "verifier_role": "corp-qa-release-gatekeeper",
            "code_confidence_pct": 94.2,
            "status": "awaiting_human_approval",
        },
    ]
    columns = [
        {
            "stage": stage,
            "order": idx + 1,
            "items": [wo for wo in work_orders if wo["stage"] == stage],
            "count": sum(1 for wo in work_orders if wo["stage"] == stage),
        }
        for idx, stage in enumerate(CONVEYOR_STAGES)
    ]
    return {
        "battery": BATTERY_NAME,
        "pack": PACK_NAME,
        "conveyor_version": CONVEYOR_VERSION,
        "columns": columns,
        "column_count": len(columns),
        "work_orders": work_orders,
        "work_order_count": len(work_orders),
        "author_verifier_strict": True,
        "code_confidence_formula": "Intent * Guiderails * Verification * Evidence",
    }


class FactoryFlowsBatteryPlugin:
    """HarnessPack v1.1 starter battery for OFS validation and MEOW/QLOOM conveyor flows."""

    name = BATTERY_NAME
    version = BATTERY_VERSION
    tier = "battery"
    pack_protocol = PACK_PROTOCOL
    private_quarantined = False
    allow_public_release = True

    def _tool_ofs_check(self, arguments: dict[str, Any]) -> dict[str, Any]:
        spec = arguments.get("spec")
        yaml_text = arguments.get("yaml_text")
        if isinstance(spec, Mapping):
            return validate_ofs_manifest(spec)
        if isinstance(yaml_text, str) and yaml_text.strip():
            return validate_ofs_manifest(yaml_text)
        return {
            "battery": BATTERY_NAME,
            "valid": False,
            "errors": ["Provide either a 'spec' mapping or non-empty 'yaml_text'."],
            "warnings": [],
            "bernstein_conflicts": [],
        }

    def _meow_freeze(self, arguments: dict[str, Any], db_path: Any, workflow_id: str) -> dict[str, Any]:
        from .meow_engine import freeze_protomolecule

        inputs = arguments.get("bound_inputs")
        rec = freeze_protomolecule(
            workflow_id,
            bound_inputs=dict(inputs) if isinstance(inputs, Mapping) else None,
            db_path=db_path,
        )
        return {"status": "ok", "action": "freeze", "protomolecule": rec.to_dict()}

    def _meow_pour(self, arguments: dict[str, Any], db_path: Any, workflow_id: str) -> dict[str, Any]:
        from .meow_engine import pour_molecule

        target_id = str(arguments.get("target_id") or workflow_id)
        ctx = arguments.get("context")
        mol = pour_molecule(
            target_id,
            context=dict(ctx) if isinstance(ctx, Mapping) else None,
            rig_id=str(arguments.get("rig_id") or "default"),
            convoy_id=str(arguments.get("convoy_id") or ""),
            assigned_agent=str(arguments.get("assigned_agent") or ""),
            ephemeral=bool(arguments.get("ephemeral", False)),
            ttl_seconds=int(arguments.get("ttl_seconds", 3600)),
            db_path=db_path,
        )
        return {"status": "ok", "action": "pour", "molecule": mol.to_dict()}

    def _meow_advance(self, arguments: dict[str, Any], db_path: Any, _workflow_id: str) -> dict[str, Any]:
        from .meow_engine import advance_molecule

        instance_id = str(arguments.get("instance_id") or "")
        if not instance_id:
            return {"status": "error", "error": "instance_id is required"}
        mol = advance_molecule(
            instance_id,
            max_steps=int(arguments.get("max_steps", 50)),
            stop_after_steps=arguments.get("stop_after_steps"),
            db_path=db_path,
        )
        return {"status": "ok", "action": "advance", "molecule": mol.to_dict()}

    def _meow_burn_wisp(self, arguments: dict[str, Any], db_path: Any, workflow_id: str) -> dict[str, Any]:
        from .meow_engine import burn_wisp

        ctx = arguments.get("context")
        mol = burn_wisp(
            workflow_id=workflow_id,
            context=dict(ctx) if isinstance(ctx, Mapping) else None,
            rig_id=str(arguments.get("rig_id") or "default"),
            ttl_seconds=int(arguments.get("ttl_seconds", 900)),
            db_path=db_path,
        )
        return {"status": "ok", "action": "burn_wisp", "molecule": mol.to_dict()}

    def _meow_gc_wisps(self, arguments: dict[str, Any], db_path: Any, _workflow_id: str) -> dict[str, Any]:
        from .meow_engine import gc_wisps

        res = gc_wisps(
            now_ts=arguments.get("now_ts"),
            purge_completed=bool(arguments.get("purge_completed", True)),
            db_path=db_path,
        )
        return {"status": "ok", "action": "gc_wisps", **res}

    def _meow_get(self, arguments: dict[str, Any], db_path: Any, _workflow_id: str) -> dict[str, Any]:
        from .meow_engine import get_molecule

        instance_id = str(arguments.get("instance_id") or "")
        found_mol = get_molecule(instance_id, db_path=db_path)
        return {
            "status": "ok" if found_mol is not None else "not_found",
            "action": "get",
            "molecule": found_mol.to_dict() if found_mol is not None else None,
        }

    def _meow_list(self, arguments: dict[str, Any], db_path: Any, _workflow_id: str) -> dict[str, Any]:
        from .meow_engine import list_molecules

        mols = list_molecules(
            matter_state=arguments.get("matter_state"),
            rig_id=arguments.get("rig_id"),
            include_wisps=bool(arguments.get("include_wisps", True)),
            db_path=db_path,
        )
        return {
            "status": "ok",
            "action": "list",
            "total": len(mols),
            "molecules": [m.to_dict() for m in mols],
        }

    def _meow_autonomy(self, arguments: dict[str, Any], _db_path: Any, _workflow_id: str) -> dict[str, Any]:
        from .loop_and_autonomy import evaluate_earned_autonomy

        dec = evaluate_earned_autonomy(
            str(arguments.get("risk_class") or "bounded_feature"),
            clean_runs=int(arguments.get("clean_runs", 0)),
            recent_incidents=int(arguments.get("recent_incidents", 0)),
            loc_changed=int(arguments.get("loc_changed", 0)),
            is_one_way_door=bool(arguments.get("is_one_way_door", False)),
            holdout_passed=arguments.get("holdout_passed", True),
        )
        return {"status": "ok", "action": "autonomy", "decision": dec.to_dict()}

    def _meow_slop(self, arguments: dict[str, Any], _db_path: Any, _workflow_id: str) -> dict[str, Any]:
        from .loop_and_autonomy import SlopEntropyGuard

        verdict = SlopEntropyGuard().evaluate(
            loc_added=int(arguments.get("loc_added", 0)),
            loc_deleted=int(arguments.get("loc_deleted", 0)),
            ears_criteria_count=int(arguments.get("ears_criteria_count", 1)),
            assertion_count=int(arguments.get("assertion_count", 1)),
            duplicate_blocks=int(arguments.get("duplicate_blocks", 0)),
            repair_iteration=int(arguments.get("repair_iteration", 0)),
        )
        return {"status": "ok", "action": "slop", "verdict": verdict.to_dict()}

    def _meow_loop_doctor(self, arguments: dict[str, Any], _db_path: Any, _workflow_id: str) -> dict[str, Any]:
        from .loop_and_autonomy import LoopDoctor

        repo_dir = str(arguments.get("repo_dir") or ".")
        report = LoopDoctor().audit(repo_dir)
        return {"status": "ok", "action": "loop_doctor", "report": report.to_dict()}

    def _meow_protomolecules(self, _arguments: dict[str, Any], db_path: Any, _workflow_id: str) -> dict[str, Any]:
        from .meow_engine import MEOWStore

        protos = MEOWStore(db_path=db_path, read_only=True).list_protomolecules()
        return {"status": "ok", "action": "protomolecules", "protomolecules": [p.to_dict() for p in protos]}

    def _meow_compile_formula(self, arguments: dict[str, Any], _db_path: Any, _workflow_id: str) -> dict[str, Any]:
        from .formula_orders import compile_formula_v2_graph

        formula_id = str(arguments.get("formula_id") or "formula_v2")
        steps = arguments.get("steps") or []
        graph = compile_formula_v2_graph(formula_id, steps)
        return {"status": "ok" if graph.get("valid") else "error", "action": "compile_formula", "graph": graph}

    def _meow_evaluate_order(self, arguments: dict[str, Any], _db_path: Any, _workflow_id: str) -> dict[str, Any]:
        from .formula_orders import evaluate_order_dispatch

        order_raw = arguments.get("order")
        order: Mapping[str, Any] = order_raw if isinstance(order_raw, Mapping) else arguments
        now_ts = float(arguments.get("now_ts", 0.0))
        last_fired_raw = arguments.get("last_fired_at")
        last_fired_at = float(last_fired_raw) if last_fired_raw is not None else None
        event_type = str(arguments.get("event_type") or "")
        ctx = arguments.get("context") if isinstance(arguments.get("context"), Mapping) else None
        decision = evaluate_order_dispatch(
            order,
            now_ts=now_ts,
            last_fired_at=last_fired_at,
            event_type=event_type,
            context=ctx,
        )
        return {"status": "ok", "action": "evaluate_order", "decision": decision}

    def _meow_evaluate_convergence(self, arguments: dict[str, Any], _db_path: Any, _workflow_id: str) -> dict[str, Any]:
        from .formula_orders import ConvergencePolicy, evaluate_convergence_step

        policy_raw = arguments.get("policy")
        policy = policy_raw if isinstance(policy_raw, (ConvergencePolicy, Mapping)) else arguments
        result = evaluate_convergence_step(
            policy,
            iteration=int(arguments.get("iteration", 1)),
            gate_passed=bool(arguments.get("gate_passed", False)),
            progress_delta=float(arguments.get("progress_delta", 0.0)),
            consecutive_failures=int(arguments.get("consecutive_failures", 0)),
            stall_turns=int(arguments.get("stall_turns", 0)),
        )
        return {"status": "ok", "action": "evaluate_convergence", "result": result}

    def _meow_workflow_contract(self, arguments: dict[str, Any], _db_path: Any, _workflow_id: str) -> dict[str, Any]:
        from .board_workflow import parse_and_validate_workflow_md

        res = parse_and_validate_workflow_md(str(arguments.get("workflow_md") or ""))
        return {"status": "ok" if res["valid"] else "error", "action": "workflow_contract", **res}

    def _meow_board_authority(self, arguments: dict[str, Any], _db_path: Any, _workflow_id: str) -> dict[str, Any]:
        from .board_workflow import validate_board_authority_envelope

        raw_env = arguments.get("envelope")
        env: Mapping[str, Any] = raw_env if isinstance(raw_env, Mapping) else arguments
        res = validate_board_authority_envelope(env)
        return {"status": "ok" if res["valid"] else "error", "action": "board_authority", **res}

    def _tool_factory_meow(self, arguments: dict[str, Any]) -> dict[str, Any]:
        action = str(arguments.get("action") or "list").strip().lower()
        db_path = arguments.get("db_path")
        workflow_id = str(arguments.get("workflow_id") or "core_harness_governance")
        dispatch: dict[str, Callable[[dict[str, Any], Any, str], dict[str, Any]]] = {
            "freeze": self._meow_freeze,
            "pour": self._meow_pour,
            "advance": self._meow_advance,
            "burn_wisp": self._meow_burn_wisp,
            "gc_wisps": self._meow_gc_wisps,
            "get": self._meow_get,
            "list": self._meow_list,
            "autonomy": self._meow_autonomy,
            "slop": self._meow_slop,
            "loop_doctor": self._meow_loop_doctor,
            "protomolecules": self._meow_protomolecules,
            "compile_formula": self._meow_compile_formula,
            "evaluate_order": self._meow_evaluate_order,
            "evaluate_convergence": self._meow_evaluate_convergence,
            "workflow_contract": self._meow_workflow_contract,
            "board_authority": self._meow_board_authority,
        }
        handler = dispatch.get(action)
        if handler is None:
            return {"status": "error", "error": f"Unsupported action: {action!r}"}
        return handler(arguments, db_path, workflow_id)

    @hookimpl
    def register_workbench_views(self) -> list[dict[str, Any]]:
        """Register 7-Stage Software Factory, Forge Conveyor v2.3, and Kanban OS views."""
        return [
            {
                "id": VIEW_ID,
                "label": "7-Stage Factory",
                "route": VIEW_ROUTE,
                "endpoint": VIEW_ENDPOINT,
                "pack": PACK_NAME,
                "description": (
                    "7-Stage Software Factory pipeline status, OFS ofs/v1 validation, "
                    "and deterministic wave progression."
                ),
            },
            {
                "id": "pack-factory-forge-v23",
                "label": "Forge Conveyor v2.3",
                "route": "#view=pack-factory-forge-v23",
                "endpoint": "/api/v1/packs/battery-factory-flows/conveyor",
                "pack": PACK_NAME,
                "description": (
                    "Forge Release Conveyor v2.3 12-action release pipeline with RC-first "
                    "and Andon quarantine gates."
                ),
            },
            {
                "id": "pack-factory-kanban",
                "label": "Kanban & Work Orders",
                "route": "#view=pack-factory-kanban",
                "endpoint": "/api/v1/packs/battery-factory-flows/kanban",
                "pack": PACK_NAME,
                "description": (
                    "Kanban work-order flow across all 7 factory stages with CodeConfidence "
                    "scoring and author != verifier separation."
                ),
            },
        ]

    @hookimpl
    def register_fastapi_routers(self) -> list[tuple[str, Any]]:
        """Mount /api/v1/packs/battery-factory-flows/{status,stages,conveyor,kanban,work-orders,ofs-validate}."""
        try:
            from fastapi import APIRouter
        except ImportError:
            return []

        router = APIRouter()

        @router.get("/status", response_model=None)
        def factory_status() -> Any:
            bp = build_conveyor_v23_blueprint()
            kb = build_kanban_work_orders_snapshot()
            return {
                "battery": BATTERY_NAME,
                "pack": PACK_NAME,
                "version": BATTERY_VERSION,
                "status": "ok",
                "view_id": VIEW_ID,
                "route": VIEW_ROUTE,
                "endpoint": VIEW_ENDPOINT,
                "conveyor_version": CONVEYOR_VERSION,
                "stage_count": bp["stage_count"],
                "action_count": bp["action_count"],
                "work_order_count": kb["work_order_count"],
                "bernstein_disjoint": True,
                "kanban_lanes": kb["columns"],
                "actions": [
                    {"id": "pour_molecule", "label": "Pour Molecule", "method": "POST", "path": "/api/v1/packs/battery-factory-flows/molecules"},
                    {"id": "gc_wisps", "label": "GC Wisps", "method": "POST", "path": "/api/v1/packs/battery-factory-flows/molecules/gc"},
                    {"id": "flow_override", "label": "Flow Override", "method": "POST", "path": "/api/v1/packs/battery-factory-flows/flows/override"},
                ],
            }

        @router.get("/stages", response_model=None)
        def factory_stages() -> Any:
            bp = build_conveyor_v23_blueprint()
            return {
                "battery": BATTERY_NAME,
                "stage_count": bp["stage_count"],
                "stages": bp["stages"],
            }

        @router.get("/conveyor", response_model=None)
        def factory_conveyor() -> Any:
            return build_conveyor_v23_blueprint()

        @router.get("/kanban", response_model=None)
        def factory_kanban() -> Any:
            kb = build_kanban_work_orders_snapshot()
            kb["kanban_lanes"] = kb["columns"]
            kb["actions"] = [
                {"id": "pour_molecule", "label": "Pour Molecule", "method": "POST", "path": "/api/v1/packs/battery-factory-flows/molecules"},
                {"id": "flow_override", "label": "Flow Override", "method": "POST", "path": "/api/v1/packs/battery-factory-flows/flows/override"},
            ]
            return kb

        @router.get("/work-orders", response_model=None)
        def factory_work_orders() -> Any:
            kb = build_kanban_work_orders_snapshot()
            return {
                "battery": BATTERY_NAME,
                "total": kb["work_order_count"],
                "work_orders": kb["work_orders"],
                "author_verifier_strict": True,
                "kanban_lanes": kb["columns"],
            }

        @router.post("/ofs-validate", response_model=None)
        def factory_ofs_validate(payload: dict[str, Any]) -> Any:
            return self._tool_ofs_check(payload)

        @router.get("/molecules", response_model=None)
        def list_factory_molecules(
            matter_state: str | None = None,
            rig_id: str | None = None,
            include_wisps: bool = True,
            db_path: str | None = None,
        ) -> Any:
            res = self._tool_factory_meow(
                {
                    "action": "list",
                    "matter_state": matter_state,
                    "rig_id": rig_id,
                    "include_wisps": include_wisps,
                    "db_path": db_path,
                }
            )
            kb = build_kanban_work_orders_snapshot()
            res["kanban_lanes"] = kb["columns"]
            res["actions"] = [
                {"id": "pour_molecule", "label": "Pour Molecule", "method": "POST", "path": "/api/v1/packs/battery-factory-flows/molecules"},
                {"id": "gc_wisps", "label": "GC Wisps", "method": "POST", "path": "/api/v1/packs/battery-factory-flows/molecules/gc"},
            ]
            return res

        @router.post("/molecules", response_model=None)
        def create_factory_molecule(payload: dict[str, Any]) -> Any:
            action = str(payload.get("action") or "pour").strip().lower()
            if action not in {"freeze", "pour", "burn_wisp"}:
                action = "pour"
            res = self._tool_factory_meow({**payload, "action": action})
            kb = build_kanban_work_orders_snapshot()
            res["kanban_lanes"] = kb["columns"]
            res["actions"] = [
                {"id": "advance_molecule", "label": "Advance Molecule", "method": "POST", "path": "/api/v1/packs/battery-factory-flows/molecules/advance"},
            ]
            return res

        @router.post("/molecules/{instance_id}/advance", response_model=None)
        def advance_factory_molecule(instance_id: str, payload: dict[str, Any] | None = None) -> Any:
            body = dict(payload or {})
            body["action"] = "advance"
            body["instance_id"] = instance_id
            res = self._tool_factory_meow(body)
            kb = build_kanban_work_orders_snapshot()
            res["kanban_lanes"] = kb["columns"]
            res["actions"] = []
            return res

        @router.post("/molecules/gc", response_model=None)
        def gc_factory_wisps(payload: dict[str, Any] | None = None) -> Any:
            body = dict(payload or {})
            body["action"] = "gc_wisps"
            res = self._tool_factory_meow(body)
            res["kanban_lanes"] = build_kanban_work_orders_snapshot()["columns"]
            res["actions"] = []
            return res

        @router.post("/flows/override", response_model=None)
        def override_factory_flow(payload: dict[str, Any]) -> Any:
            from .loop_and_autonomy import evaluate_earned_autonomy

            decision = evaluate_earned_autonomy(
                str(payload.get("risk_class") or "bounded_feature"),
                clean_runs=int(payload.get("clean_runs", 0)),
                recent_incidents=int(payload.get("recent_incidents", 0)),
                loc_changed=int(payload.get("loc_changed", 0)),
                is_one_way_door=bool(payload.get("is_one_way_door", False)),
                holdout_passed=payload.get("holdout_passed", True),
            )
            kb = build_kanban_work_orders_snapshot()
            return {
                "battery": BATTERY_NAME,
                "status": "ok",
                "override_stage": str(payload.get("stage") or "implement"),
                "autonomy": decision.to_dict(),
                "kanban_lanes": kb["columns"],
                "actions": [
                    {"id": "pour_molecule", "label": "Pour Molecule", "method": "POST", "path": "/api/v1/packs/battery-factory-flows/molecules"},
                ],
            }

        @router.post("/formulas/compile", response_model=None)
        def compile_formula_route(payload: dict[str, Any]) -> Any:
            return self._tool_factory_meow({**payload, "action": "compile_formula"})

        @router.post("/orders/evaluate", response_model=None)
        def evaluate_order_route(payload: dict[str, Any]) -> Any:
            return self._tool_factory_meow({**payload, "action": "evaluate_order"})

        @router.post("/convergence/evaluate", response_model=None)
        def evaluate_convergence_route(payload: dict[str, Any]) -> Any:
            return self._tool_factory_meow({**payload, "action": "evaluate_convergence"})

        return [(BATTERY_NAME, router)]

    @hookimpl
    def register_cli_commands(self, subparsers: Any) -> list[str]:
        """Register meow and loop-doctor CLI subcommands."""
        import json as _json

        def _print_result(data: Any, as_json: bool) -> int:
            if as_json:
                print(_json.dumps(data, indent=2, default=str))
            else:
                print(data)
            return 0

        p_meow = subparsers.add_parser("meow", help="Manage MEOW protomolecules, molecules, and wisps.")
        meow_sub = p_meow.add_subparsers(dest="meow_action")

        p_freeze = meow_sub.add_parser("freeze", help="Freeze a workflow formula into a protomolecule.")
        p_freeze.add_argument("workflow_id")
        p_freeze.add_argument("--db-path", default=None)
        p_freeze.add_argument("--json", action="store_true")
        p_freeze.set_defaults(
            func=lambda args: _print_result(
                self._tool_factory_meow({"action": "freeze", "workflow_id": args.workflow_id, "db_path": args.db_path}),
                args.json,
            )
        )

        p_pour = meow_sub.add_parser("pour", help="Pour a molecule or ephemeral wisp.")
        p_pour.add_argument("target_id")
        p_pour.add_argument("--ephemeral", action="store_true")
        p_pour.add_argument("--rig-id", default="default")
        p_pour.add_argument("--db-path", default=None)
        p_pour.add_argument("--json", action="store_true")
        p_pour.set_defaults(
            func=lambda args: _print_result(
                self._tool_factory_meow(
                    {
                        "action": "pour",
                        "target_id": args.target_id,
                        "ephemeral": args.ephemeral,
                        "rig_id": args.rig_id,
                        "db_path": args.db_path,
                    }
                ),
                args.json,
            )
        )

        p_adv = meow_sub.add_parser("advance", help="Advance a persisted molecule instance.")
        p_adv.add_argument("instance_id")
        p_adv.add_argument("--max-steps", type=int, default=50)
        p_adv.add_argument("--db-path", default=None)
        p_adv.add_argument("--json", action="store_true")
        p_adv.set_defaults(
            func=lambda args: _print_result(
                self._tool_factory_meow(
                    {
                        "action": "advance",
                        "instance_id": args.instance_id,
                        "max_steps": args.max_steps,
                        "db_path": args.db_path,
                    }
                ),
                args.json,
            )
        )

        p_list = meow_sub.add_parser("list", help="List persisted molecules and wisps.")
        p_list.add_argument("--db-path", default=None)
        p_list.add_argument("--json", action="store_true")
        p_list.set_defaults(
            func=lambda args: _print_result(
                self._tool_factory_meow({"action": "list", "db_path": args.db_path}),
                args.json,
            )
        )

        p_gc = meow_sub.add_parser("gc-wisps", help="Garbage-collect expired or completed wisps.")
        p_gc.add_argument("--db-path", default=None)
        p_gc.add_argument("--json", action="store_true")
        p_gc.set_defaults(
            func=lambda args: _print_result(
                self._tool_factory_meow({"action": "gc_wisps", "db_path": args.db_path}),
                args.json,
            )
        )

        p_cf = meow_sub.add_parser("compile-formula", help="Compile a Formula v2 dependency graph.")
        p_cf.add_argument("--formula-id", default="formula_v2")
        p_cf.add_argument("--steps-json", default="[]")
        p_cf.add_argument("--json", action="store_true")
        p_cf.set_defaults(
            func=lambda args: _print_result(
                self._tool_factory_meow(
                    {
                        "action": "compile_formula",
                        "formula_id": args.formula_id,
                        "steps": _json.loads(args.steps_json),
                    }
                ),
                args.json,
            )
        )

        p_eo = meow_sub.add_parser("evaluate-order", help="Evaluate an Automation Order dispatch gate.")
        p_eo.add_argument("--order-json", default="{}")
        p_eo.add_argument("--now-ts", type=float, default=0.0)
        p_eo.add_argument("--event-type", default="")
        p_eo.add_argument("--json", action="store_true")
        p_eo.set_defaults(
            func=lambda args: _print_result(
                self._tool_factory_meow(
                    {
                        "action": "evaluate_order",
                        "order": _json.loads(args.order_json),
                        "now_ts": args.now_ts,
                        "event_type": args.event_type,
                    }
                ),
                args.json,
            )
        )

        p_doc = subparsers.add_parser("loop-doctor", help="Audit repository loop readiness and hygiene.")
        p_doc.add_argument("repo_dir", nargs="?", default=".")
        p_doc.add_argument("--json", action="store_true")
        p_doc.set_defaults(
            func=lambda args: _print_result(
                self._tool_factory_meow({"action": "loop_doctor", "repo_dir": args.repo_dir}),
                args.json,
            )
        )

        return ["meow", "loop-doctor"]

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Register the domain-agnostic harness-pack conveyor production line."""
        return [
            build_factory_line_descriptor(
                LINE_NAME,
                repos=("battery-factory-flows",),
                mode="single",
                archetype="harness-battery-public",
                private_quarantined=False,
                allow_public_release=True,
            )
        ]

    @hookimpl
    def register_workflows(self) -> list[dict[str, Any]]:
        """Register the declarative MEOW/QLOOM battery_factory_conveyor workflow."""
        return [
            {
                "id": WORKFLOW_ID,
                "name": WORKFLOW_ID,
                "pack": PACK_NAME,
                "protocol": PACK_PROTOCOL,
                "source": PACK_NAME,
                "spec_path": "workflows/harness_pack_conveyor.yaml",
                "spec_file": "workflows/harness_pack_conveyor.yaml",
                "stages": list(CONVEYOR_STAGES),
                "bernstein_disjoint": True,
                "andon_quarantine_on_failure": True,
            }
        ]

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose battery_factory_ofs_check and factory_meow over JSON-RPC 2.0 MCP."""
        return [
            {
                "name": "battery_factory_ofs_check",
                "description": (
                    "Validate an Open Factory Spec (ofs/v1) YAML or mapping document."
                ),
                "source": BATTERY_NAME,
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "spec": {"type": "object"},
                        "yaml_text": {"type": "string"},
                    },
                    "additionalProperties": False,
                },
                "handler": self._tool_ofs_check,
            },
            {
                "name": "factory_meow",
                "description": "Manage MEOW protomolecules, molecules, wisps, autonomy, and loop checks.",
                "source": BATTERY_NAME,
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "action": {"type": "string"},
                        "workflow_id": {"type": "string"},
                        "target_id": {"type": "string"},
                        "instance_id": {"type": "string"},
                        "rig_id": {"type": "string"},
                        "ephemeral": {"type": "boolean"},
                        "db_path": {"type": "string"},
                        "context": {"type": "object"},
                        "bound_inputs": {"type": "object"},
                        "risk_class": {"type": "string"},
                        "clean_runs": {"type": "integer"},
                        "loc_changed": {"type": "integer"},
                        "repo_dir": {"type": "string"},
                    },
                    "additionalProperties": True,
                },
                "handler": self._tool_factory_meow,
            },
        ]

    @hookimpl
    def register_skill_chains(self) -> list[dict[str, Any]]:
        """Expose 2 Software Factory conveyor and release-notes skill chains."""
        return [
            {
                "chain_id": "factory-release-notes-public",
                "pack": PACK_NAME,
                "modality": "usual",
                "skills": [
                    "battery-factory-flows",
                    "agent-harness-sdlc",
                    "semver-gate",
                    "rostra-debate",
                    "eloquence-executive-memo",
                ],
                "terminal_skill": "eloquence-executive-memo",
                "eloquence_gate": True,
                "trigger_keywords": ["release-notes", "factory-ship", "conveyor-brief"],
                "description": (
                    "Publish verified Software Factory release notes backed by SemVer diffs, "
                    "debate critique, and executive memo structure."
                ),
            },
            {
                "chain_id": "factory-conveyor-gate-internal",
                "pack": PACK_NAME,
                "modality": "universal",
                "skills": [
                    "battery-factory-flows",
                    "ai-native-sdlc",
                    "evidence-review",
                ],
                "terminal_skill": "evidence-review",
                "eloquence_gate": False,
                "trigger_keywords": ["factory-yaml", "ofs-gate", "conveyor"],
                "description": (
                    "Internal Open Factory Spec (ofs/v1) stage progression enforcing "
                    "deterministic test locks and rollback checks."
                ),
            },
            {
                "chain_id": "fleet-formula-conveyor-internal",
                "pack": PACK_NAME,
                "modality": "universal",
                "skills": [
                    "battery-factory-flows",
                    "git-cortex",
                    "forge-release-conveyor",
                ],
                "terminal_skill": "forge-release-conveyor",
                "eloquence_gate": False,
                "trigger_keywords": ["formula-v2", "automation-order", "bounded-convergence"],
                "description": (
                    "Compile Formula v2 graphs, evaluate Automation Orders, and enforce "
                    "bounded convergence across Fleet conveyors."
                ),
            },
        ]

    @hookimpl
    def register_host_assets(self) -> dict[str, Any]:
        """Expose host skill, conditional rules, and conveyor workflow paths under 8000 chars."""
        return {
            "pack": PACK_NAME,
            "tier": "battery",
            "protocol": PACK_PROTOCOL,
            "skills": ["skills/battery-factory-flows/SKILL.md"],
            "rules": [
                "rules/battery-factory-flows.md",
                "rules/loopback-first-and-atomic-generations.md",
            ],
            "agents": [],
            "workflows": ["workflows/harness_pack_conveyor.yaml"],
            "hooks": [],
            "max_hook_chars": MAX_HOOK_CHARS,
        }
