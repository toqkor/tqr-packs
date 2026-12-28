"""Unified OS Operations Panel: Process Registry, Kanban Lane Summary, and XSS-Safe Controls."""

from __future__ import annotations

import html
import threading
import time
from dataclasses import asdict, dataclass, field
from typing import Any

FACTORY_STAGES: tuple[str, ...] = (
    "intake",
    "spec",
    "qloom-wave",
    "implement",
    "holdout-qa",
    "doc-publish",
    "release",
)

DEFAULT_STAGE_WIP_LIMITS: dict[str, int] = {
    "intake": 12,
    "spec": 8,
    "qloom-wave": 6,
    "implement": 4,
    "holdout-qa": 4,
    "doc-publish": 4,
    "release": 1,
}


def sanitize_control_text(raw: str | None, *, max_len: int = 128) -> str:
    """Escape untrusted strings for XSS-safe HTML/UI rendering."""
    cleaned = str(raw or "").strip()[:max_len]
    return html.escape(cleaned, quote=True)


@dataclass
class ProcessEntry:
    """Registered OS background or conveyor process."""

    process_id: str
    name: str
    kind: str = "conveyor"
    stage: str = "intake"
    status: str = "running"
    owner: str = "system"
    updated_at: float = field(default_factory=time.time)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_safe_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["process_id"] = sanitize_control_text(self.process_id, max_len=64)
        d["name"] = sanitize_control_text(self.name, max_len=128)
        d["kind"] = sanitize_control_text(self.kind, max_len=48)
        d["stage"] = sanitize_control_text(self.stage, max_len=48)
        d["status"] = sanitize_control_text(self.status, max_len=32)
        d["owner"] = sanitize_control_text(self.owner, max_len=64)
        return d


class ProcessRegistry:
    """Thread-safe in-memory process registry for the OS operations panel."""

    def __init__(self) -> None:
        self._lock = threading.RLock()
        self._processes: dict[str, ProcessEntry] = {
            "proc-factory-conveyor": ProcessEntry(
                process_id="proc-factory-conveyor",
                name="7-Stage Factory Conveyor",
                kind="conveyor",
                stage="implement",
                status="running",
                owner="battery-factory-flows",
            ),
            "proc-enterprise-fsm": ProcessEntry(
                process_id="proc-enterprise-fsm",
                name="Enterprise 7-Law Governance FSM",
                kind="governance",
                stage="holdout-qa",
                status="ready",
                owner="battery-enterprise-hub",
            ),
            "proc-fleet-patrol": ProcessEntry(
                process_id="proc-fleet-patrol",
                name="Fleet Lease & Convergence Patrol",
                kind="orchestration",
                stage="spec",
                status="idle",
                owner="battery-multi-agent",
            ),
        }

    def register_process(
        self,
        process_id: str,
        name: str,
        *,
        kind: str = "conveyor",
        stage: str = "intake",
        status: str = "running",
        owner: str = "operator",
        metadata: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        with self._lock:
            entry = ProcessEntry(
                process_id=process_id.strip(),
                name=name.strip(),
                kind=kind.strip(),
                stage=stage.strip(),
                status=status.strip(),
                owner=owner.strip(),
                updated_at=time.time(),
                metadata=dict(metadata or {}),
            )
            self._processes[entry.process_id] = entry
            return entry.to_safe_dict()

    def update_process_state(
        self,
        process_id: str,
        *,
        status: str | None = None,
        stage: str | None = None,
    ) -> dict[str, Any]:
        with self._lock:
            entry = self._processes.get(process_id)
            if entry is None:
                raise KeyError(f"Unknown process_id: {process_id!r}")
            if status is not None:
                entry.status = status.strip()
            if stage is not None:
                entry.stage = stage.strip()
            entry.updated_at = time.time()
            return entry.to_safe_dict()

    def get_process(self, process_id: str) -> dict[str, Any] | None:
        with self._lock:
            entry = self._processes.get(process_id)
            return entry.to_safe_dict() if entry is not None else None

    def list_processes(self, *, status: str | None = None) -> list[dict[str, Any]]:
        with self._lock:
            items = [
                p.to_safe_dict()
                for p in self._processes.values()
                if status is None or p.status == status
            ]
            return sorted(items, key=lambda item: item["process_id"])


def build_interactive_controls(base_prefix: str = "/api/v1/packs/battery-os-dashboard") -> list[dict[str, Any]]:
    """Return XSS-safe interactive control descriptors for the :8010/os dashboard."""
    safe_prefix = sanitize_control_text(base_prefix, max_len=128)
    raw_controls = [
        {
            "id": "refresh_telemetry",
            "label": "Refresh OS Telemetry",
            "method": "GET",
            "endpoint": f"{safe_prefix}/status",
            "xss_escaped": True,
        },
        {
            "id": "register_process",
            "label": "Register Process",
            "method": "POST",
            "endpoint": f"{safe_prefix}/processes",
            "xss_escaped": True,
        },
        {
            "id": "override_flow",
            "label": "Trigger Flow Action",
            "method": "POST",
            "endpoint": f"{safe_prefix}/flows",
            "xss_escaped": True,
        },
    ]
    return [
        {
            "id": sanitize_control_text(str(c["id"]), max_len=48),
            "label": sanitize_control_text(str(c["label"]), max_len=64),
            "method": sanitize_control_text(str(c["method"]), max_len=16),
            "endpoint": str(c["endpoint"]),
            "xss_escaped": True,
        }
        for c in raw_controls
    ]


def build_kanban_summary(registry: ProcessRegistry | None = None) -> dict[str, Any]:
    """Build unified 7-stage Kanban lane summary across active OS processes."""
    procs = registry.list_processes() if registry is not None else []
    lanes: list[dict[str, Any]] = []
    for idx, stage in enumerate(FACTORY_STAGES):
        stage_procs = [p for p in procs if p["stage"] == stage]
        wip_limit = DEFAULT_STAGE_WIP_LIMITS.get(stage, 4)
        lanes.append(
            {
                "stage": stage,
                "order": idx + 1,
                "wip_limit": wip_limit,
                "count": len(stage_procs),
                "over_wip": len(stage_procs) > wip_limit,
                "items": stage_procs,
            }
        )
    return {
        "columns": lanes,
        "kanban_lanes": lanes,
        "column_count": len(lanes),
        "total_active": len(procs),
        "code_confidence_formula": "Intent * Guiderails * Verification * Evidence",
        "author_verifier_strict": True,
        "actions": build_interactive_controls(),
    }


def build_flows_summary(registry: ProcessRegistry | None = None) -> dict[str, Any]:
    """Build unified OS flows summary with interactive controls."""
    procs = registry.list_processes() if registry is not None else []
    return {
        "flows": [
            {
                "flow_id": "factory-conveyor",
                "label": sanitize_control_text("7-Stage Factory Conveyor"),
                "stages": list(FACTORY_STAGES),
                "active_processes": sum(1 for p in procs if p["kind"] == "conveyor"),
            },
            {
                "flow_id": "enterprise-governance",
                "label": sanitize_control_text("Enterprise 7-Law Governance"),
                "stages": ["intake", "holdout-qa", "release"],
                "active_processes": sum(1 for p in procs if p["kind"] == "governance"),
            },
            {
                "flow_id": "fleet-orchestration",
                "label": sanitize_control_text("Fleet Orchestration & Patrol"),
                "stages": ["spec", "implement", "holdout-qa"],
                "active_processes": sum(1 for p in procs if p["kind"] == "orchestration"),
            },
        ],
        "actions": build_interactive_controls(),
    }


__all__ = [
    "DEFAULT_STAGE_WIP_LIMITS",
    "FACTORY_STAGES",
    "ProcessEntry",
    "ProcessRegistry",
    "build_flows_summary",
    "build_interactive_controls",
    "build_kanban_summary",
    "sanitize_control_text",
]
