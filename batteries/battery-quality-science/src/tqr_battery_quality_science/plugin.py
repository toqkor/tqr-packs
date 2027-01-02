"""Self-contained harness-pack/v1.1 plugin for SPC, FMEA Action Priority, and SCI-R001."""

from __future__ import annotations

import json
import math
import re
from collections.abc import Callable, Mapping, Sequence
from typing import TYPE_CHECKING, Any, TypeVar

from .runtime_control import (
    ExecutionTraceEvaluator,
    ExecutionTraceLog,
    validate_piv_plan_markdown,
)
from .stair_crag import (
    GuardedRAGPipeline,
    STAIRToCIndex,
)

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


PACK_NAME = "battery-quality-science"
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

_UNFALSIFIABLE_RE = re.compile(
    r"\b(?:always works|cannot fail|never fails|proves beyond doubt|"
    r"100%\s+guaranteed|unfalsifiable|impossible to disprove)\b",
    re.IGNORECASE,
)


def compute_spc_capability(
    samples: Sequence[float],
    lsl: float,
    usl: float,
) -> dict[str, Any]:
    """Compute deterministic SPC Cp, Cpu, Cpl, and Cpk capability metrics."""
    values = [float(x) for x in samples]
    if len(values) < 2:
        raise ValueError("SPC capability requires at least 2 numeric observations.")
    if any(not math.isfinite(x) for x in values):
        raise ValueError("All SPC samples must be finite numbers.")
    lsl_f = float(lsl)
    usl_f = float(usl)
    if not (math.isfinite(lsl_f) and math.isfinite(usl_f)) or lsl_f >= usl_f:
        raise ValueError(f"Specification bounds must satisfy lsl < usl, got ({lsl_f}, {usl_f}).")

    count = len(values)
    mean = sum(values) / count
    variance = sum((x - mean) ** 2 for x in values) / (count - 1)
    std_dev = math.sqrt(variance)

    if std_dev == 0.0:
        in_spec = lsl_f <= mean <= usl_f
        return {
            "sample_count": count,
            "mean": round(mean, 6),
            "std_dev": 0.0,
            "lsl": lsl_f,
            "usl": usl_f,
            "zero_variance": True,
            "cp": None,
            "cpu": None,
            "cpl": None,
            "cpk": None,
            "capable": in_spec,
            "tier": "zero_variance_in_spec" if in_spec else "incapable",
        }

    cp = (usl_f - lsl_f) / (6.0 * std_dev)
    cpu = (usl_f - mean) / (3.0 * std_dev)
    cpl = (mean - lsl_f) / (3.0 * std_dev)
    cpk = min(cpu, cpl)

    if cpk >= 1.67:
        tier = "world_class"
    elif cpk >= 1.33:
        tier = "capable"
    elif cpk >= 1.00:
        tier = "marginal"
    else:
        tier = "incapable"

    return {
        "sample_count": count,
        "mean": round(mean, 6),
        "std_dev": round(std_dev, 6),
        "lsl": lsl_f,
        "usl": usl_f,
        "zero_variance": False,
        "cp": round(cp, 4),
        "cpu": round(cpu, 4),
        "cpl": round(cpl, 4),
        "cpk": round(cpk, 4),
        "capable": cpk >= 1.33,
        "tier": tier,
    }


_FMEA_MEDIUM_BANDS: tuple[tuple[int, int, int, int, int, int], ...] = (
    (9, 10, 2, 3, 1, 4),
    (7, 8, 4, 5, 1, 4),
    (7, 8, 2, 3, 5, 10),
    (5, 6, 6, 7, 1, 6),
    (5, 6, 4, 5, 5, 10),
    (2, 4, 8, 10, 5, 10),
)
_FMEA_HIGH_BANDS: tuple[tuple[int, int, int, int, int, int], ...] = (
    (9, 10, 4, 10, 1, 10),
    (9, 10, 2, 3, 5, 10),
    (7, 8, 6, 10, 1, 10),
    (7, 8, 4, 5, 5, 10),
    (5, 6, 8, 10, 1, 10),
    (5, 6, 6, 7, 7, 10),
)


def _build_fmea_ap_table() -> dict[tuple[int, int, int], tuple[str, str]]:
    table: dict[tuple[int, int, int], tuple[str, str]] = {
        (s, o, d): ("LOW", "L")
        for s in range(1, 11)
        for o in range(1, 11)
        for d in range(1, 11)
    }
    for bands, value in ((_FMEA_MEDIUM_BANDS, ("MEDIUM", "M")), (_FMEA_HIGH_BANDS, ("HIGH", "H"))):
        for s_min, s_max, o_min, o_max, d_min, d_max in bands:
            for s in range(s_min, s_max + 1):
                for o in range(o_min, o_max + 1):
                    for d in range(d_min, d_max + 1):
                        table[(s, o, d)] = value
    return table


_FMEA_AP_TABLE: dict[tuple[int, int, int], tuple[str, str]] = _build_fmea_ap_table()


def evaluate_fmea_action_priority(
    severity: int,
    occurrence: int,
    detection: int,
) -> dict[str, Any]:
    """Compute AIAG-VDA 2019 FMEA Action Priority (HIGH/MEDIUM/LOW) and classical RPN.

    Aligned identically with public/quality (no legacy RPN threshold override).
    """
    for label, rating in (
        ("severity", severity),
        ("occurrence", occurrence),
        ("detection", detection),
    ):
        if isinstance(rating, bool) or not isinstance(rating, int) or not (1 <= rating <= 10):
            raise ValueError(f"FMEA {label} must be an integer in 1..10, got {rating!r}.")

    rpn = severity * occurrence * detection
    priority, ap_code = _FMEA_AP_TABLE[(severity, occurrence, detection)]

    return {
        "severity": severity,
        "occurrence": occurrence,
        "detection": detection,
        "rpn": rpn,
        "action_priority": priority,
        "action_priority_code": ap_code,
        "standard": "AIAG-VDA 2019",
        "requires_mitigation": priority == "HIGH",
    }


def check_popperian_falsifiability(claim: Mapping[str, Any]) -> dict[str, Any]:
    """Evaluate an empirical claim against Popperian falsifiability rule SCI-R001."""
    violations: list[dict[str, str]] = []

    hypothesis = str(claim.get("hypothesis", "")).strip()
    metric = str(claim.get("metric") or claim.get("prediction") or "").strip()
    criterion = str(claim.get("falsification_criterion", "")).strip()
    procedure = str(claim.get("test_procedure") or claim.get("null_condition") or "").strip()

    if len(hypothesis) < 8:
        violations.append(
            {
                "rule_id": "SCI-R001_MISSING_HYPOTHESIS",
                "message": "Provide a clear, testable hypothesis statement (>= 8 chars).",
            }
        )
    if len(metric) < 3:
        violations.append(
            {
                "rule_id": "SCI-R001_MISSING_OBSERVABLE_METRIC",
                "message": "Specify an observable metric or measurable prediction.",
            }
        )
    if len(criterion) < 8:
        violations.append(
            {
                "rule_id": "SCI-R001_MISSING_FALSIFICATION_CRITERION",
                "message": "Declare an explicit observable outcome that refutes the hypothesis.",
            }
        )
    if len(procedure) < 8:
        violations.append(
            {
                "rule_id": "SCI-R001_MISSING_TEST_PROCEDURE",
                "message": "Declare a repeatable test_procedure or null_condition.",
            }
        )

    combined = " ".join(part for part in (hypothesis, metric, criterion, procedure) if part)
    phrase_match = _UNFALSIFIABLE_RE.search(combined)
    if phrase_match is not None:
        violations.append(
            {
                "rule_id": "SCI-R001_UNFALSIFIABLE_PHRASE",
                "message": f"Claim contains unfalsifiable certainty wording: {phrase_match.group(0)!r}.",
            }
        )

    return {
        "rule_id": "SCI-R001",
        "falsifiable": len(violations) == 0,
        "violation_count": len(violations),
        "violations": violations,
    }


def _handle_mcp_quality_science_check(arguments: dict[str, Any]) -> dict[str, Any]:
    """Handle JSON-RPC calls to battery_quality_science_check."""
    out: dict[str, Any] = {"pack": PACK_NAME, "protocol": PACK_PROTOCOL}
    verdicts: list[bool] = []

    if "spc" in arguments and isinstance(arguments["spc"], Mapping):
        spc_cfg = arguments["spc"]
        raw_samples = spc_cfg.get("samples", [])
        samples = [float(x) for x in raw_samples] if isinstance(raw_samples, list) else []
        spc_res = compute_spc_capability(
            samples,
            float(spc_cfg["lsl"]),
            float(spc_cfg["usl"]),
        )
        out["spc"] = spc_res
        verdicts.append(bool(spc_res["capable"]))

    if "fmea" in arguments and isinstance(arguments["fmea"], Mapping):
        fmea_cfg = arguments["fmea"]
        fmea_res = evaluate_fmea_action_priority(
            int(fmea_cfg["severity"]),
            int(fmea_cfg["occurrence"]),
            int(fmea_cfg["detection"]),
        )
        out["fmea"] = fmea_res
        verdicts.append(not bool(fmea_res["requires_mitigation"]))

    if "claim" in arguments and isinstance(arguments["claim"], Mapping):
        sci_res = check_popperian_falsifiability(arguments["claim"])
        out["falsifiability"] = sci_res
        verdicts.append(bool(sci_res["falsifiable"]))

    if not verdicts:
        out["passed"] = False
        out["error"] = "Provide 'spc', 'fmea', or 'claim'."
    else:
        out["passed"] = all(verdicts)
    return out


def _handle_mcp_qual_stair_runtime(arguments: dict[str, Any]) -> dict[str, Any]:
    """Unified handler for STAIR ToC/CRAG retrieval and runtime PIV/trace control."""
    action = str(arguments.get("action", "stair")).strip().lower()
    if action == "piv":
        plan_md = str(arguments.get("plan_markdown", ""))
        return validate_piv_plan_markdown(plan_md)
    if action == "trace":
        base = [
            ExecutionTraceLog(
                task_id=str(r.get("task_id", "b")),
                completed=bool(r.get("completed", False)),
                repeated_failures=int(r.get("repeated_failures", 0)),
                tokens=int(r.get("tokens", 0)),
            )
            for r in (arguments.get("baseline_runs") or [])
            if isinstance(r, Mapping)
        ]
        cand = [
            ExecutionTraceLog(
                task_id=str(r.get("task_id", "c")),
                completed=bool(r.get("completed", False)),
                repeated_failures=int(r.get("repeated_failures", 0)),
                tokens=int(r.get("tokens", 0)),
            )
            for r in (arguments.get("candidate_runs") or [])
            if isinstance(r, Mapping)
        ]
        return ExecutionTraceEvaluator.compare_harness_runs(base, cand)

    query = str(arguments.get("query", ""))
    markdown = str(arguments.get("markdown", ""))
    if markdown:
        idx = STAIRToCIndex.from_markdown(markdown)
        return idx.retrieve_sections(query, top_k=int(arguments.get("top_k", 3)))
    docs = arguments.get("documents")
    if isinstance(docs, Mapping):
        doc_map = {str(k): str(v) for k, v in docs.items()}
        return GuardedRAGPipeline().answer_query(
            query,
            doc_map,
            draft_answer=str(arguments.get("draft_answer", "")),
        )
    return {"error": "Provide 'markdown', 'documents', 'plan_markdown', or trace runs."}


def _cmd_qual_stair_runtime(
    args: Any,
    _config: Any,
    _registry: Any,
    out_stream: Any,
) -> int:
    """CLI handler for `qual-stair-runtime`."""
    payload: dict[str, Any] = {
        "action": getattr(args, "action", "stair"),
        "query": getattr(args, "query", ""),
        "markdown": getattr(args, "markdown", ""),
        "plan_markdown": getattr(args, "plan_markdown", ""),
    }
    res = _handle_mcp_qual_stair_runtime(payload)
    out_stream.write(json.dumps(res, ensure_ascii=True, indent=2) + "\n")
    return 0


class BatteryQualitySciencePlugin:
    """HarnessPack v1 plugin providing SPC, FMEA Action Priority, and SCI-R001 checks."""

    name = PACK_NAME
    version = PACK_VERSION
    tier = "battery"
    pack_protocol = PACK_PROTOCOL
    private_quarantined = False
    allow_public_release = True

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose battery_quality_science_check and qual_stair_runtime to MCP servers."""
        return [
            {
                "name": "battery_quality_science_check",
                "description": (
                    "Compute deterministic SPC Cp/Cpk capability, AIAG-VDA FMEA Action Priority, "
                    "and Popperian falsifiability (SCI-R001) checks."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "spc": {
                            "type": "object",
                            "required": ["samples", "lsl", "usl"],
                            "properties": {
                                "samples": {"type": "array", "items": {"type": "number"}},
                                "lsl": {"type": "number"},
                                "usl": {"type": "number"},
                            },
                        },
                        "fmea": {
                            "type": "object",
                            "required": ["severity", "occurrence", "detection"],
                            "properties": {
                                "severity": {"type": "integer", "minimum": 1, "maximum": 10},
                                "occurrence": {"type": "integer", "minimum": 1, "maximum": 10},
                                "detection": {"type": "integer", "minimum": 1, "maximum": 10},
                            },
                        },
                        "claim": {"type": "object"},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_mcp_quality_science_check,
                "source": PACK_NAME,
            },
            {
                "name": "qual_stair_runtime",
                "description": "Run STAIR ToC/CRAG retrieval, PIV plan validation, or trace comparison.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "action": {"type": "string", "enum": ["stair", "piv", "trace"]},
                        "query": {"type": "string"},
                        "markdown": {"type": "string"},
                        "documents": {"type": "object"},
                        "draft_answer": {"type": "string"},
                        "top_k": {"type": "integer", "minimum": 1, "maximum": 20},
                        "plan_markdown": {"type": "string"},
                        "baseline_runs": {"type": "array", "items": {"type": "object"}},
                        "candidate_runs": {"type": "array", "items": {"type": "object"}},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_mcp_qual_stair_runtime,
                "source": PACK_NAME,
            },
        ]

    @hookimpl
    def register_cli_commands(self, subparsers: Any) -> list[str]:
        """Register `qual-stair-runtime` CLI subcommand."""
        p = subparsers.add_parser(
            "qual-stair-runtime",
            help="Run STAIR ToC/CRAG retrieval, PIV plan validation, or trace comparison.",
        )
        p.add_argument("--action", choices=["stair", "piv", "trace"], default="stair")
        p.add_argument("--query", default="", help="Search query for STAIR.")
        p.add_argument("--markdown", default="", help="Markdown ToC document.")
        p.add_argument("--plan-markdown", default="", help="PIV plan Markdown.")
        p.set_defaults(_handler=_cmd_qual_stair_runtime)
        return ["qual-stair-runtime"]

    @hookimpl
    def register_fastapi_routers(self) -> list[tuple[str, Any]]:
        """Expose optional FastAPI router under `/api/v1/packs/battery-quality-science`."""
        try:
            from fastapi import APIRouter
        except ImportError:
            return []

        router = APIRouter()

        @router.get("/status")
        def _status() -> dict[str, Any]:
            return {"pack": PACK_NAME, "version": PACK_VERSION}

        @router.post("/stair")
        def _stair(payload: dict[str, Any]) -> dict[str, Any]:
            return _handle_mcp_qual_stair_runtime({"action": "stair", **payload})

        @router.post("/piv")
        def _piv(payload: dict[str, Any]) -> dict[str, Any]:
            return _handle_mcp_qual_stair_runtime({"action": "piv", **payload})

        @router.post("/trace")
        def _trace(payload: dict[str, Any]) -> dict[str, Any]:
            return _handle_mcp_qual_stair_runtime({"action": "trace", **payload})

        return [(PACK_NAME, router)]

    @hookimpl
    def register_skill_chains(self) -> list[dict[str, Any]]:
        """Expose 3 quality management and scientific evidence skill chains (2 eloquence-gated, 1 internal)."""
        return [
            {
                "chain_id": "quality-iso-audit-report-public",
                "pack": PACK_NAME,
                "modality": "usual",
                "skills": [
                    "battery-quality-science",
                    "iso-certification-auditor",
                    "lean-quality-coach",
                    "rostra-debate",
                    "eloquence-scientific-manuscript",
                ],
                "terminal_skill": "eloquence-scientific-manuscript",
                "eloquence_gate": True,
                "trigger_keywords": ["iso-9001", "qms-audit", "capa"],
                "description": (
                    "Compile an ISO 9001/19011 audit report with SPC capability evidence, "
                    "adversarial challenge, and scientific prose polish."
                ),
            },
            {
                "chain_id": "quality-flow-kaizen-brief-public",
                "pack": PACK_NAME,
                "modality": "usual",
                "skills": [
                    "battery-quality-science",
                    "flow-delivery-coach",
                    "quality-management-architect",
                    "rostra-debate",
                    "eloquence-executive-memo",
                ],
                "terminal_skill": "eloquence-executive-memo",
                "eloquence_gate": True,
                "trigger_keywords": ["kaizen", "dora-flow", "cost-of-quality"],
                "description": (
                    "Summarize IT delivery flow bottlenecks and Cost-of-Quality findings in "
                    "an executive decision brief."
                ),
            },
            {
                "chain_id": "quality-spc-telemetry-internal",
                "pack": PACK_NAME,
                "modality": "possible",
                "skills": [
                    "battery-quality-science",
                    "lean-quality-coach",
                    "measure-task",
                    "validating-json-data",
                ],
                "terminal_skill": "validating-json-data",
                "eloquence_gate": False,
                "trigger_keywords": ["spc", "fmea", "telemetry-ledger"],
                "description": (
                    "Internal SPC/FMEA metrics calculation writing validated JSONL telemetry "
                    "entries."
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
            "skills": ["skills/battery-quality-science/SKILL.md"],
            "rules": [
                "rules/battery-quality-science.md",
                "rules/skeptic-protocol-and-evidence.md",
                "rules/bounded-search-and-windowing.md",
            ],
            "agents": [],
            "workflows": [],
            "hooks": [],
            "max_hook_chars": MAX_HOOK_CHARS,
        }

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Register battery-quality-science Open Factory Spec production line metadata."""
        return [
            {
                "line_id": "battery-quality-science-line",
                "id": "battery-quality-science-line",
                "name": "battery-quality-science-line",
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
