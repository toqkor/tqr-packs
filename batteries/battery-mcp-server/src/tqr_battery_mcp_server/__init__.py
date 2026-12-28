"""Starter battery for composable JSON-RPC 2.0 MCP toolpack diagnostics."""

from __future__ import annotations

from tqr_battery_mcp_server.fs_and_extensions import (
    MAX_CATALOG_BYTES,
    MAX_MOUNT_NODES,
    MAX_TOOL_HELP_BYTES,
    WRITE_TIMEOUT_WARN_THRESHOLD_S,
    project_mcp_filesystem,
    validate_mcp_extensions,
)
from tqr_battery_mcp_server.plugin import (
    BATTERY_NAME,
    BATTERY_VERSION,
    CORE_RESERVED_TOOLS,
    SUPPORTED_JSONRPC_METHODS,
    McpServerBatteryPlugin,
    check_namespace_collisions,
    diagnose_jsonrpc_envelope,
    diagnose_mcp_toolpack,
    validate_tool_schema,
)

__all__ = [
    "BATTERY_NAME",
    "BATTERY_VERSION",
    "CORE_RESERVED_TOOLS",
    "MAX_CATALOG_BYTES",
    "MAX_MOUNT_NODES",
    "MAX_TOOL_HELP_BYTES",
    "SUPPORTED_JSONRPC_METHODS",
    "WRITE_TIMEOUT_WARN_THRESHOLD_S",
    "McpServerBatteryPlugin",
    "check_namespace_collisions",
    "diagnose_jsonrpc_envelope",
    "diagnose_mcp_toolpack",
    "project_mcp_filesystem",
    "validate_mcp_extensions",
    "validate_tool_schema",
]
