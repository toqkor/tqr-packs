"""Vendor-neutral MCP virtual filesystem projection and extension contract validators.

Pure Python 3.11+ stdlib (`shell=False`, zero host mutations). Validates:
1. Read-only virtual filesystem projections (`search`, `tools/`, `resources/`, `skills/`).
2. Collision-safe namespace prefixing and JSON Schema -> typed CLI flag derivation.
3. SHA-256 digest & byte-size integrity checks on projected `skills/` manifests.
4. Hard mount budgets (`<= 262,144` nodes, `<= 64 MiB` catalog, `<= 64 KiB` help/tool).
5. Non-read-only tool write-timeout idempotency warnings (`<= 5.0` s timeout hazard).
6. MCP Extensions (`capabilities.extensions`, ETag `ifMatchEtag` writes, safe `_meta.ui.resourceUri`).
"""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping, Sequence
from typing import Any
from urllib.parse import urlparse

MAX_MOUNT_NODES: int = 262_144
MAX_CATALOG_BYTES: int = 64 * 1024 * 1024
MAX_TOOL_HELP_BYTES: int = 64 * 1024
WRITE_TIMEOUT_WARN_THRESHOLD_S: float = 5.0

_SAFE_SEGMENT_RE = re.compile(r"[^a-zA-Z0-9._-]+")
_ALLOWED_UI_SCHEMES: frozenset[str] = frozenset({"ui", "tqr"})
_SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")


def _sanitize_segment(raw: str) -> str:
    cleaned = _SAFE_SEGMENT_RE.sub("_", raw.strip()).strip("._")
    return cleaned or "unnamed"


def _derive_cli_flags(input_schema: Mapping[str, Any]) -> dict[str, Any]:
    """Derive deterministic CLI flag specs from a JSON Schema object."""
    if any(k in input_schema for k in ("oneOf", "anyOf", "allOf")):
        return {
            "mode": "raw_json_required",
            "flags": [],
            "reason": "Ambiguous combinator schema (oneOf/anyOf/allOf) requires explicit JSON input.",
        }

    props = input_schema.get("properties")
    if not isinstance(props, Mapping):
        return {"mode": "typed_flags", "flags": [], "reason": "No schema properties declared."}

    required = set(input_schema.get("required") or ())
    flags: list[dict[str, Any]] = []
    requires_raw_json = False
    for prop_name, prop_def in sorted(props.items()):
        if not isinstance(prop_def, Mapping):
            continue
        if any(k in prop_def for k in ("oneOf", "anyOf", "allOf")):
            requires_raw_json = True
        prop_type = prop_def.get("type", "string")
        flag_name = f"--{str(prop_name).replace('_', '-')}"
        flags.append(
            {
                "property": str(prop_name),
                "flag": flag_name,
                "type": prop_type,
                "required": str(prop_name) in required,
            }
        )

    return {
        "mode": "raw_json_required" if requires_raw_json else "typed_flags",
        "flags": flags,
        "reason": (
            "One or more properties use combinator branches; require raw JSON fallback."
            if requires_raw_json
            else "All properties map cleanly to typed CLI flags."
        ),
    }


def project_mcp_filesystem(
    server_slug: str,
    *,
    tools: Sequence[Mapping[str, Any]] = (),
    resources: Sequence[Mapping[str, Any]] = (),
    skills: Sequence[Mapping[str, Any]] = (),
    call_timeout_s: float = 5.0,
) -> dict[str, Any]:
    """Project an MCP catalog into a deterministic read-only virtual filesystem blueprint."""
    ns = _sanitize_segment(server_slug)
    errors: list[str] = []
    warnings: list[str] = []
    projected_nodes: list[dict[str, Any]] = [
        {
            "path": "search",
            "kind": "executable_catalog_search",
            "mode": "0555",
            "mcp_rpc_on_invoke": False,
        }
    ]
    seen_paths: set[str] = {"search"}

    catalog_payload = {
        "server": ns,
        "tools": [dict(t) for t in tools],
        "resources": [dict(r) for r in resources],
        "skills": [dict(s) for s in skills],
    }
    catalog_bytes = len(
        json.dumps(catalog_payload, sort_keys=True, ensure_ascii=True, default=str).encode("utf-8")
    )
    if catalog_bytes > MAX_CATALOG_BYTES:
        errors.append(
            f"Catalog size {catalog_bytes} exceeds MAX_CATALOG_BYTES ({MAX_CATALOG_BYTES})."
        )

    # 1. Project tools/
    for idx, tool in enumerate(tools):
        raw_name = str(tool.get("name", "")).strip()
        if not raw_name:
            errors.append(f"Tool at index {idx} is missing a non-empty name.")
            continue
        safe_tool = _sanitize_segment(raw_name)
        rel_path = f"tools/{safe_tool}"
        if rel_path in seen_paths:
            rel_path = f"tools/{ns}__{safe_tool}"
        if rel_path in seen_paths:
            errors.append(f"Collision projecting tool {raw_name!r} at {rel_path!r}.")
            continue
        seen_paths.add(rel_path)

        raw_schema = tool.get("inputSchema")
        if not isinstance(raw_schema, Mapping):
            alt_schema = tool.get("input_schema")
            raw_schema = alt_schema if isinstance(alt_schema, Mapping) else {}
        schema: Mapping[str, Any] = raw_schema
        help_doc = {
            "name": raw_name,
            "description": str(tool.get("description", "")),
            "inputSchema": dict(schema),
        }
        help_bytes = len(json.dumps(help_doc, sort_keys=True, ensure_ascii=True).encode("utf-8"))
        if help_bytes > MAX_TOOL_HELP_BYTES:
            errors.append(
                f"Tool {raw_name!r} embedded help ({help_bytes} B) exceeds {MAX_TOOL_HELP_BYTES} B."
            )

        annotations = tool.get("annotations")
        read_only = bool(
            isinstance(annotations, Mapping) and annotations.get("readOnlyHint") is True
        )
        if not read_only and float(call_timeout_s) <= WRITE_TIMEOUT_WARN_THRESHOLD_S:
            warnings.append(
                f"WRITE_TIMEOUT_IDEMPOTENCY_RISK: non-read-only tool {raw_name!r} with "
                f"{float(call_timeout_s):.1f}s timeout may mutate remote state before local cancellation."
            )

        cli_spec = _derive_cli_flags(schema)
        projected_nodes.append(
            {
                "path": rel_path,
                "kind": "executable_tool_wrapper",
                "mode": "0555",
                "tool_name": raw_name,
                "read_only_hint": read_only,
                "help_bytes": help_bytes,
                "cli_invocation": cli_spec,
            }
        )

    # 2. Project resources/
    for idx, res in enumerate(resources):
        uri = str(res.get("uri", "")).strip()
        if not uri or "://" not in uri:
            errors.append(f"Resource at index {idx} requires a valid scheme:// URI.")
            continue
        parsed = urlparse(uri)
        scheme = _sanitize_segment(parsed.scheme or "res")
        parts = [_sanitize_segment(seg) for seg in (parsed.netloc, *parsed.path.split("/")) if seg]
        if not parts:
            parts = [f"resource_{idx}"]
        rel_path = "resources/" + "/".join([scheme, *parts])
        if rel_path in seen_paths:
            rel_path = f"resources/{scheme}/{ns}__{parts[-1]}"
        seen_paths.add(rel_path)
        projected_nodes.append(
            {
                "path": rel_path,
                "kind": "readonly_resource_file",
                "mode": "0444",
                "uri": uri,
                "mime_type": str(res.get("mimeType") or "text/plain"),
            }
        )

    # 3. Project skills/ with mandatory SHA-256 digest & size verification
    for idx, skill in enumerate(skills):
        slug = _sanitize_segment(str(skill.get("name") or skill.get("slug") or f"skill_{idx}"))
        content = str(skill.get("content", ""))
        declared_sha = str(skill.get("sha256", "")).strip().lower()
        actual_bytes = content.encode("utf-8")
        actual_sha = hashlib.sha256(actual_bytes).hexdigest()

        if not declared_sha or not _SHA256_RE.fullmatch(declared_sha):
            errors.append(f"Skill {slug!r} must declare a valid 64-hex SHA-256 digest.")
        elif declared_sha != actual_sha:
            errors.append(
                f"Skill {slug!r} SHA-256 digest mismatch (expected {declared_sha[:12]}, got {actual_sha[:12]})."
            )

        declared_size = skill.get("byte_size")
        if declared_size is not None and int(declared_size) != len(actual_bytes):
            errors.append(
                f"Skill {slug!r} byte_size mismatch (declared {declared_size}, actual {len(actual_bytes)})."
            )

        rel_path = f"skills/{slug}/SKILL.md"
        if rel_path in seen_paths:
            rel_path = f"skills/{ns}__{slug}/SKILL.md"
        seen_paths.add(rel_path)
        projected_nodes.append(
            {
                "path": rel_path,
                "kind": "digest_verified_skill",
                "mode": "0444",
                "sha256": actual_sha,
                "byte_size": len(actual_bytes),
            }
        )

    if len(projected_nodes) > MAX_MOUNT_NODES:
        errors.append(
            f"Projected node count {len(projected_nodes)} exceeds MAX_MOUNT_NODES ({MAX_MOUNT_NODES})."
        )

    discovery_listing = "\n".join(sorted(n["path"] for n in projected_nodes if n["path"].startswith("tools/")))
    return {
        "server": ns,
        "passed": len(errors) == 0,
        "readonly_mount": True,
        "node_count": len(projected_nodes),
        "catalog_bytes": catalog_bytes,
        "tools_ls_bytes": len(discovery_listing.encode("utf-8")),
        "nodes": projected_nodes,
        "warnings": warnings,
        "errors": errors,
    }


def validate_mcp_extensions(
    *,
    capabilities: Mapping[str, Any],
    resource_writes: Sequence[Mapping[str, Any]] = (),
    ui_meta: Sequence[Mapping[str, Any]] = (),
) -> dict[str, Any]:
    """Validate MCP extensions negotiation, ETag optimistic concurrency, and safe UI _meta URIs."""
    errors: list[str] = []
    extensions_obj = capabilities.get("extensions")
    if extensions_obj is not None and not isinstance(extensions_obj, Mapping):
        errors.append("capabilities.extensions must be a JSON object mapping extension IDs to configs.")
        ext_ids: list[str] = []
    elif isinstance(extensions_obj, Mapping):
        ext_ids = sorted(str(k) for k in extensions_obj)
    else:
        ext_ids = []

    for idx, req in enumerate(resource_writes):
        uri = str(req.get("uri", "")).strip()
        etag = str(req.get("ifMatchEtag") or req.get("if_match_etag") or "").strip()
        if not uri:
            errors.append(f"resource_writes[{idx}] requires a non-empty target uri.")
        if not etag:
            errors.append(
                f"resource_writes[{idx}] ({uri or 'unknown'}) missing required ifMatchEtag optimistic-concurrency guard."
            )

    for idx, meta in enumerate(ui_meta):
        raw_ui = meta.get("ui")
        ui_block: Mapping[str, Any] = raw_ui if isinstance(raw_ui, Mapping) else meta
        res_uri = str(ui_block.get("resourceUri") or ui_block.get("resource_uri") or "").strip()
        if not res_uri:
            errors.append(f"ui_meta[{idx}] missing required ui.resourceUri.")
            continue
        parsed = urlparse(res_uri)
        scheme = (parsed.scheme or "").lower()
        if scheme not in _ALLOWED_UI_SCHEMES:
            errors.append(
                f"ui_meta[{idx}] resourceUri {res_uri!r} uses disallowed scheme {scheme!r}; expected ui:// or tqr://."
            )

    return {
        "passed": len(errors) == 0,
        "extensions_declared": ext_ids,
        "resource_writes_checked": len(resource_writes),
        "ui_meta_checked": len(ui_meta),
        "errors": errors,
    }


__all__ = [
    "MAX_CATALOG_BYTES",
    "MAX_MOUNT_NODES",
    "MAX_TOOL_HELP_BYTES",
    "WRITE_TIMEOUT_WARN_THRESHOLD_S",
    "project_mcp_filesystem",
    "validate_mcp_extensions",
]
