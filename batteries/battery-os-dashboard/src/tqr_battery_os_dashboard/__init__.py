"""Starter battery for white-labeled OS dashboard telemetry widgets and FastAPI routes."""

from __future__ import annotations

from tqr_battery_os_dashboard.operations_panel import (
    DEFAULT_STAGE_WIP_LIMITS,
    ProcessEntry,
    ProcessRegistry,
    build_flows_summary,
    build_interactive_controls,
    build_kanban_summary,
    sanitize_control_text,
)
from tqr_battery_os_dashboard.plugin import (
    BATTERY_NAME,
    BATTERY_VERSION,
    PACK_PROTOCOL,
    VIEW_ENDPOINT,
    VIEW_ID,
    VIEW_ROUTE,
    OsDashboardBatteryPlugin,
    build_dashboard_status,
    build_telemetry_widgets,
    collect_live_os_telemetry,
    sanitize_display_name,
)

__all__ = [
    "BATTERY_NAME",
    "BATTERY_VERSION",
    "DEFAULT_STAGE_WIP_LIMITS",
    "PACK_PROTOCOL",
    "VIEW_ENDPOINT",
    "VIEW_ID",
    "VIEW_ROUTE",
    "OsDashboardBatteryPlugin",
    "ProcessEntry",
    "ProcessRegistry",
    "build_dashboard_status",
    "build_flows_summary",
    "build_interactive_controls",
    "build_kanban_summary",
    "build_telemetry_widgets",
    "collect_live_os_telemetry",
    "sanitize_control_text",
    "sanitize_display_name",
]
