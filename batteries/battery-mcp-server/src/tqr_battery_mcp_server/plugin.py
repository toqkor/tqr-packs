"""Self-contained harness-pack/v1.1 plugin for MCP toolpack diagnostics and schema checks."""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable, Mapping
from typing import TYPE_CHECKING, Any, TypeVar

from .fs_and_extensions import project_mcp_filesystem, validate_mcp_extensions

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


BATTERY_NAME = "battery-mcp-server"
PACK_NAME = BATTERY_NAME
BATTERY_VERSION = "2.5.0"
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

CORE_RESERVED_TOOLS: tuple[str, ...] = (
    "harness_status",
    "harness_doctor",
    "config_inspect",
    "packs_list",
    "batteries_list",
    "gate0_check",
    "quipu_verify",
    "qloom_verify",
    "compute_route",
    "rg_search",
    "rga_search",
    "vault_search",
    "palace_search",
    "gateway_codecs",
    "skill_list",
    "skill_search",
    "skill_show",
    "plugin_manage",
    "obs_monitor",
    "evo_governor",
)

SUPPORTED_JSONRPC_METHODS: frozenset[str] = frozenset(
    {
        "initialize",
        "notifications/initialized",
        "ping",
        "tools/list",
        "tools/call",
        "resources/list",
        "resources/read",
        "resources/templates/list",
        "prompts/list",
        "prompts/get",
        "extensions/resources/write",
        "openai/resources/write",
    }
)

_TOOL_NAME_RE = re.compile(r"^[a-z][a-z0-9_.-]{1,63}$")
_JSON_SCHEMA_TYPES: frozenset[str] = frozenset(
    {"object", "array", "string", "integer", "number", "boolean", "null"}
)


def _validate_array_items(
    node: Any,
    path: str,
    tool_name: Any,
    errors: list[str],
) -> None:
    """Recursively require every JSON Schema array node to declare a non-empty items object."""
    if isinstance(node, Mapping):
        raw_type = node.get("type")
        is_array = raw_type == "array" or (isinstance(raw_type, list) and "array" in raw_type)
        if is_array:
            items = node.get("items")
            if not isinstance(items, Mapping) or not items:
                errors.append(
                    f"Tool {tool_name!r} array schema at {path} must declare a non-empty 'items' mapping."
                )
        for key, val in node.items():
            if key in ("properties",) and isinstance(val, Mapping):
                for prop_k, prop_v in val.items():
                    _validate_array_items(prop_v, f"{path}.{prop_k}", tool_name, errors)
            elif key in ("items", "additionalProperties") and isinstance(val, Mapping):
                _validate_array_items(val, f"{path}.{key}", tool_name, errors)
            elif key in ("anyOf", "oneOf", "allOf") and isinstance(val, list):
                for idx, sub in enumerate(val):
                    _validate_array_items(sub, f"{path}.{key}[{idx}]", tool_name, errors)
    elif isinstance(node, list):
        for idx, sub in enumerate(node):
            _validate_array_items(sub, f"{path}[{idx}]", tool_name, errors)


def validate_tool_schema(tool: Mapping[str, Any]) -> list[str]:
    """Validate one MCP tool descriptor and its JSON Schema input contract."""
    errors: list[str] = []
    name = tool.get("name")
    if not isinstance(name, str) or not _TOOL_NAME_RE.fullmatch(name):
        errors.append(
            f"Invalid tool name {name!r}: expected lowercase pattern ^[a-z][a-z0-9_.-]{{1,63}}$."
        )

    description = tool.get("description")
    if not isinstance(description, str) or not description.strip():
        errors.append(f"Tool {name!r} requires a non-empty string description.")
    elif len(description) > 512:
        errors.append(f"Tool {name!r} description exceeds 512 characters.")

    raw_schema = tool.get("inputSchema")
    if raw_schema is None:
        raw_schema = tool.get("input_schema")
    if not isinstance(raw_schema, Mapping):
        errors.append(f"Tool {name!r} requires a mapping inputSchema.")
        return errors

    schema_type = raw_schema.get("type")
    if schema_type != "object":
        errors.append(f"Tool {name!r} inputSchema.type must equal 'object', got {schema_type!r}.")

    props = raw_schema.get("properties")
    if props is None or not isinstance(props, Mapping):
        errors.append(f"Tool {name!r} inputSchema.properties must be a mapping.")
        props = {}
    else:
        for prop_name, prop_def in props.items():
            if not isinstance(prop_name, str) or not prop_name.strip():
                errors.append(f"Tool {name!r} contains an empty property key.")
                continue
            if not isinstance(prop_def, Mapping):
                errors.append(f"Tool {name!r} property {prop_name!r} must map to a schema object.")
                continue
            prop_type = prop_def.get("type")
            if isinstance(prop_type, str) and prop_type not in _JSON_SCHEMA_TYPES:
                errors.append(
                    f"Tool {name!r} property {prop_name!r} declares unsupported type {prop_type!r}."
                )
            elif isinstance(prop_type, list) and not all(
                isinstance(item, str) and item in _JSON_SCHEMA_TYPES for item in prop_type
            ):
                errors.append(
                    f"Tool {name!r} property {prop_name!r} declares invalid union type list."
                )

    required = raw_schema.get("required")
    if required is not None:
        if not isinstance(required, list) or not all(isinstance(k, str) for k in required):
            errors.append(f"Tool {name!r} inputSchema.required must be a list of strings.")
        else:
            missing_props = [req for req in required if req not in props]
            if missing_props:
                errors.append(
                    f"Tool {name!r} inputSchema.required references undeclared properties: {missing_props}."
                )

    _validate_array_items(raw_schema, "inputSchema", name, errors)

    return errors


def check_namespace_collisions(
    tools: Iterable[Mapping[str, Any]],
    *,
    core_reserved: Iterable[str] = CORE_RESERVED_TOOLS,
) -> list[dict[str, str]]:
    """Detect collisions with reserved core MCP tools and duplicate pack tool names."""
    reserved = set(core_reserved)
    seen_sources: dict[str, str] = {}
    collisions: list[dict[str, str]] = []

    for index, tool in enumerate(tools):
        name = str(tool.get("name", "")).strip()
        source = str(tool.get("source") or tool.get("pack") or f"entry-{index}").strip()
        if not name:
            continue
        if name in reserved and source != "core":
            collisions.append(
                {
                    "tool": name,
                    "kind": "core_reserved_shadow",
                    "source": source,
                    "conflict_with": "core",
                }
            )
            continue
        if name in seen_sources:
            collisions.append(
                {
                    "tool": name,
                    "kind": "duplicate_tool_name",
                    "source": source,
                    "conflict_with": seen_sources[name],
                }
            )
        else:
            seen_sources[name] = source

    return collisions


def diagnose_jsonrpc_envelope(envelope: Mapping[str, Any]) -> list[str]:
    """Validate a JSON-RPC 2.0 MCP request envelope without executing handlers."""
    errors: list[str] = []
    if envelope.get("jsonrpc") != "2.0":
        errors.append("JSON-RPC envelope requires jsonrpc == '2.0'.")
    method = envelope.get("method")
    if not isinstance(method, str) or not method.strip():
        errors.append("JSON-RPC envelope requires a non-empty string method.")
    elif method not in SUPPORTED_JSONRPC_METHODS:
        errors.append(f"Unsupported MCP JSON-RPC method {method!r}.")

    params = envelope.get("params")
    if params is not None and not isinstance(params, Mapping):
        errors.append("JSON-RPC params field must be a JSON object when present.")

    if method == "tools/call":
        if not isinstance(params, Mapping) or not isinstance(params.get("name"), str):
            errors.append("tools/call requires params.name as a non-empty string.")
        elif isinstance(params.get("arguments"), (list, str, int, float, bool)):
            errors.append("tools/call params.arguments must be a JSON object when present.")

    return errors


def diagnose_mcp_toolpack(
    tools: Iterable[Mapping[str, Any]],
    *,
    envelopes: Iterable[Mapping[str, Any]] = (),
    core_reserved: Iterable[str] = CORE_RESERVED_TOOLS,
) -> dict[str, Any]:
    """Run deterministic schema, collision, and JSON-RPC 2.0 envelope diagnostics."""
    tool_list = list(tools)
    schema_errors: list[dict[str, Any]] = []
    for idx, tool in enumerate(tool_list):
        errs = validate_tool_schema(tool)
        if errs:
            schema_errors.append(
                {
                    "index": idx,
                    "tool": str(tool.get("name", f"entry-{idx}")),
                    "errors": errs,
                }
            )

    collisions = check_namespace_collisions(tool_list, core_reserved=core_reserved)

    envelope_errors: list[dict[str, Any]] = []
    envelope_list = list(envelopes)
    for idx, env in enumerate(envelope_list):
        env_errs = diagnose_jsonrpc_envelope(env)
        if env_errs:
            envelope_errors.append({"index": idx, "errors": env_errs})

    passed = not schema_errors and not collisions and not envelope_errors
    return {
        "battery": BATTERY_NAME,
        "version": BATTERY_VERSION,
        "protocol_version": "2025-03-26",
        "passed": passed,
        "tool_count": len(tool_list),
        "envelope_count": len(envelope_list),
        "schema_errors": schema_errors,
        "collisions": collisions,
        "envelope_errors": envelope_errors,
        "core_reserved_count": len(tuple(core_reserved)),
    }


class McpServerBatteryPlugin:
    """HarnessPack v1.1 starter battery for composable MCP toolpack diagnostics."""

    name = BATTERY_NAME
    version = BATTERY_VERSION
    tier = "battery"
    pack_protocol = PACK_PROTOCOL
    private_quarantined = False
    allow_public_release = True

    def _tool_diagnose(self, arguments: dict[str, Any]) -> dict[str, Any]:
        raw_tools = arguments.get("tools")
        if raw_tools is None:
            tools: list[Mapping[str, Any]] = [
                {
                    "name": "battery_mcp_diagnose",
                    "description": "Validate MCP tool schemas, detect namespace collisions, and check JSON-RPC 2.0 envelopes.",
                    "source": BATTERY_NAME,
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "tools": {"type": "array", "items": {"type": "object"}},
                            "envelopes": {"type": "array", "items": {"type": "object"}},
                        },
                        "additionalProperties": False,
                    },
                }
            ]
        elif isinstance(raw_tools, list):
            tools = [item for item in raw_tools if isinstance(item, Mapping)]
        else:
            return {
                "battery": BATTERY_NAME,
                "passed": False,
                "error": "Argument 'tools' must be a list of tool descriptor objects.",
            }

        raw_envelopes = arguments.get("envelopes", [])
        envelopes: list[Mapping[str, Any]] = (
            [item for item in raw_envelopes if isinstance(item, Mapping)]
            if isinstance(raw_envelopes, list)
            else []
        )
        result = diagnose_mcp_toolpack(tools, envelopes=envelopes)
        raw_fs = arguments.get("project_fs")
        if isinstance(raw_fs, Mapping):
            fs_report = project_mcp_filesystem(
                str(raw_fs.get("server_slug", "tqr-mcp")),
                tools=raw_fs.get("tools", tools) if isinstance(raw_fs.get("tools"), list) else tools,
                resources=raw_fs.get("resources", ()) if isinstance(raw_fs.get("resources"), list) else (),
                skills=raw_fs.get("skills", ()) if isinstance(raw_fs.get("skills"), list) else (),
                call_timeout_s=float(raw_fs.get("call_timeout_s", 5.0)),
            )
            result["fs_projection"] = fs_report
            result["passed"] = bool(result["passed"]) and bool(fs_report["passed"])
        raw_ext = arguments.get("extensions")
        if isinstance(raw_ext, Mapping):
            ext_report = validate_mcp_extensions(
                capabilities=raw_ext.get("capabilities", {}) if isinstance(raw_ext.get("capabilities"), Mapping) else {},
                resource_writes=raw_ext.get("resource_writes", ()) if isinstance(raw_ext.get("resource_writes"), list) else (),
                ui_meta=raw_ext.get("ui_meta", ()) if isinstance(raw_ext.get("ui_meta"), list) else (),
            )
            result["extensions"] = ext_report
            result["passed"] = bool(result["passed"]) and bool(ext_report["passed"])
        return result

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose battery_mcp_diagnose to the composable core MCP server."""
        return [
            {
                "name": "battery_mcp_diagnose",
                "description": (
                    "Validate MCP toolpack inputSchema definitions, detect core or pack "
                    "namespace collisions, and inspect JSON-RPC 2.0 request envelopes."
                ),
                "source": BATTERY_NAME,
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "tools": {
                            "type": "array",
                            "items": {"type": "object"},
                            "description": "List of MCP tool descriptors to validate.",
                        },
                        "envelopes": {
                            "type": "array",
                            "items": {"type": "object"},
                            "description": "Optional JSON-RPC 2.0 envelopes to inspect.",
                        },
                        "project_fs": {
                            "type": "object",
                            "description": "Optional read-only MCP filesystem projection spec (server_slug, tools, resources, skills).",
                        },
                        "extensions": {
                            "type": "object",
                            "description": "Optional MCP extension negotiation, ETag write, and UI _meta validation payload.",
                        },
                    },
                    "additionalProperties": False,
                },
                "handler": self._tool_diagnose,
            }
        ]

    @hookimpl
    def register_gate0_rules(self) -> list[dict[str, str]]:
        """Contribute a Gate-0 guard rejecting unescaped JSON-RPC debug eval directives."""
        return [
            {
                "rule_id": "MCP_NO_UNSAFE_EVAL_DIRECTIVE",
                "pattern": r"\bmcp_unsafe_eval\s*\(",
                "message": "Unsafe dynamic MCP eval directive blocked by battery-mcp-server.",
                "severity": "HIGH",
            }
        ]

    @hookimpl
    def register_skill_chains(self) -> list[dict[str, Any]]:
        """Expose 2 MCP server design and lockfile diagnostic skill chains (1 eloquence-gated, 1 internal)."""
        return [
            {
                "chain_id": "mcp-toolpack-spec-public",
                "pack": PACK_NAME,
                "modality": "usual",
                "skills": [
                    "battery-mcp-server",
                    "context7-mcp",
                    "code-security",
                    "rostra-debate",
                    "eloquence-plain-language-ia",
                ],
                "terminal_skill": "eloquence-plain-language-ia",
                "eloquence_gate": True,
                "trigger_keywords": ["mcp-server", "toolpack", "resources-uri"],
                "description": (
                    "Design and document a secure JSON-RPC 2.0 MCP toolpack and resource catalog "
                    "in plain language."
                ),
            },
            {
                "chain_id": "mcp-lockfile-diagnostics-internal",
                "pack": PACK_NAME,
                "modality": "universal",
                "skills": [
                    "battery-mcp-server",
                    "validating-json-data",
                    "evidence-review",
                ],
                "terminal_skill": "evidence-review",
                "eloquence_gate": False,
                "trigger_keywords": ["skills-lock", "mcp-doctor", "schema-check"],
                "description": (
                    "Internal MCP schema validation, shortlist verification, and skills-lock "
                    "tamper diagnostics."
                ),
            },
        ]

    @hookimpl
    def register_host_assets(self) -> dict[str, Any]:
        """Expose host skill and conditional rule asset locations under the 8000-char ceiling."""
        return {
            "pack": PACK_NAME,
            "tier": "battery",
            "protocol": PACK_PROTOCOL,
            "skills": ["skills/battery-mcp-server/SKILL.md"],
            "rules": [
                "rules/battery-mcp-server.md",
                "rules/mcp-resource-uri-and-profiles.md",
                "rules/machine-receipts-and-aci.md",
            ],
            "agents": [],
            "workflows": [],
            "hooks": [],
            "max_hook_chars": MAX_HOOK_CHARS,
        }

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Register battery-mcp-server Open Factory Spec production line metadata."""
        return [
            {
                "line_id": "battery-mcp-server-line",
                "id": "battery-mcp-server-line",
                "name": "battery-mcp-server-line",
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
