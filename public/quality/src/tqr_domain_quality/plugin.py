"""Self-contained harness-pack/v1 plugin for deterministic quality engineering.

Implements:
- Statistical Process Control (Cp, Cpk, Cpu, Cpl, sigma level)
- AIAG-VDA 2019 FMEA Action Priority (H / M / L)
- AIAG 4th Edition Measurement System Analysis (%GRR, ndc)
- Campanella Cost of Quality PAF (CoQ%, COPQ%)
- Kingman VUT queue utilization (rho) and Little's Law flow metrics
- ISO 9001:2015+Amd 1:2024 StandardEditionGuard flagging repealed editions
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import logging
import math
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TypeVar, cast

PACK_NAME = "quality"
PACK_VERSION = "2.3.0"
PACK_PROTOCOL = "harness-pack/v1.1"
MAX_HOOK_CHARS = 8000
_IMPL_ATTR = "_harness_pack_v1_impl"

_F = TypeVar("_F", bound=Callable[..., Any])

_HOOKIMPL_MARKER: Any = None
try:
    from tqr.sdk import hookimpl as _sdk_hookimpl

    _HOOKIMPL_MARKER = _sdk_hookimpl
except ImportError:
    try:
        import pluggy as _pluggy

        _HOOKIMPL_MARKER = _pluggy.HookimplMarker("harness_pack_v1")
    except ImportError:
        _HOOKIMPL_MARKER = None


def hookimpl(fn: _F) -> _F:
    """Attach harness_pack_v1 pluggy hookimpl metadata with pure-stdlib fallback."""
    if _HOOKIMPL_MARKER is not None:
        return cast(_F, _HOOKIMPL_MARKER(fn))
    setattr(fn, _IMPL_ATTR, {})
    return fn


_FASTAPI_ROUTER_CLS: Any = None
try:
    from fastapi import APIRouter as _FastAPIRouter

    _FASTAPI_ROUTER_CLS = _FastAPIRouter
except ImportError:
    _FASTAPI_ROUTER_CLS = None


def compute_spc(
    usl: float,
    lsl: float,
    mean: float,
    std: float,
) -> dict[str, Any]:
    """Compute process capability indices Cp, Cpu, Cpl, and Cpk deterministically."""
    if usl <= lsl:
        raise ValueError(f"USL ({usl}) must exceed LSL ({lsl}).")
    if std <= 0.0:
        raise ValueError(f"Standard deviation must be positive, got {std}.")

    cp = (usl - lsl) / (6.0 * std)
    cpu = (usl - mean) / (3.0 * std)
    cpl = (mean - lsl) / (3.0 * std)
    cpk = min(cpu, cpl)
    sigma_level = 3.0 * cpk

    if cpk >= 1.67:
        grade = "WORLD_CLASS"
    elif cpk >= 1.33:
        grade = "CAPABLE"
    elif cpk >= 1.0:
        grade = "MARGINAL"
    else:
        grade = "INCAPABLE"

    return {
        "metric": "spc",
        "usl": round(usl, 6),
        "lsl": round(lsl, 6),
        "mean": round(mean, 6),
        "std": round(std, 6),
        "cp": round(cp, 4),
        "cpu": round(cpu, 4),
        "cpl": round(cpl, 4),
        "cpk": round(cpk, 4),
        "sigma_level": round(sigma_level, 4),
        "capable": cpk >= 1.33,
        "grade": grade,
    }


_FMEA_AP_RATIONALES: dict[str, str] = {
    "H": "Mandatory preventive or detection action before release.",
    "M": "Document engineering mitigation or justify current controls.",
    "L": "Standard monitoring applies; no mandatory redesign required.",
}

_FMEA_AP_RULES: tuple[tuple[int, int, int, int, int, int, str], ...] = (
    (9, 10, 4, 10, 1, 10, "H"),
    (9, 10, 2, 3, 5, 10, "H"),
    (7, 8, 6, 10, 1, 10, "H"),
    (7, 8, 4, 5, 5, 10, "H"),
    (5, 6, 8, 10, 1, 10, "H"),
    (5, 6, 6, 7, 7, 10, "H"),
    (9, 10, 2, 3, 1, 4, "M"),
    (7, 8, 4, 5, 1, 4, "M"),
    (7, 8, 2, 3, 5, 10, "M"),
    (5, 6, 6, 7, 1, 6, "M"),
    (5, 6, 4, 5, 5, 10, "M"),
    (2, 4, 8, 10, 5, 10, "M"),
)


def _build_fmea_ap_table() -> dict[tuple[int, int, int], str]:
    table: dict[tuple[int, int, int], str] = {}
    for s_min, s_max, o_min, o_max, d_min, d_max, ap in _FMEA_AP_RULES:
        for sv in range(s_min, s_max + 1):
            for ov in range(o_min, o_max + 1):
                for dv in range(d_min, d_max + 1):
                    table[(sv, ov, dv)] = ap
    return table


_FMEA_AP_TABLE: dict[tuple[int, int, int], str] = _build_fmea_ap_table()


def compute_fmea_ap(
    severity: int,
    occurrence: int,
    detection: int,
) -> dict[str, Any]:
    """Compute AIAG-VDA 2019 FMEA Action Priority (H, M, or L) and legacy RPN."""
    for label, value in (
        ("severity", severity),
        ("occurrence", occurrence),
        ("detection", detection),
    ):
        if not isinstance(value, int) or isinstance(value, bool) or not (1 <= value <= 10):
            raise ValueError(f"{label} must be an integer in 1..10, got {value!r}.")

    s, o, d = severity, occurrence, detection
    ap = _FMEA_AP_TABLE.get((s, o, d), "L")
    rationale = _FMEA_AP_RATIONALES[ap]

    return {
        "metric": "fmea",
        "severity": s,
        "occurrence": o,
        "detection": d,
        "rpn": s * o * d,
        "action_priority": ap,
        "blocks_release": ap == "H",
        "rationale": rationale,
    }


def compute_msa(
    sigma_repeatability: float,
    sigma_reproducibility: float,
    sigma_part: float,
    tolerance: float | None = None,
) -> dict[str, Any]:
    """Compute AIAG Measurement System Analysis %GRR and number of distinct categories (ndc)."""
    if sigma_repeatability < 0.0 or sigma_reproducibility < 0.0 or sigma_part < 0.0:
        raise ValueError("Standard deviation components must be non-negative.")

    sigma_grr = math.hypot(sigma_repeatability, sigma_reproducibility)
    sigma_total = math.hypot(sigma_grr, sigma_part)
    if sigma_total <= 0.0:
        raise ValueError("Total measurement variation must be strictly positive.")

    pct_grr_sv = (sigma_grr / sigma_total) * 100.0
    pct_grr_tol: float | None = None
    if tolerance is not None:
        if tolerance <= 0.0:
            raise ValueError(f"Tolerance must be positive when supplied, got {tolerance}.")
        pct_grr_tol = ((6.0 * sigma_grr) / tolerance) * 100.0

    ndc = 999 if sigma_grr == 0.0 else max(1, math.floor(1.41 * (sigma_part / sigma_grr)))

    if pct_grr_sv < 10.0 and ndc >= 5:
        status = "ACCEPTABLE"
    elif pct_grr_sv <= 30.0 and ndc >= 5:
        status = "MARGINAL"
    else:
        status = "UNACCEPTABLE"

    return {
        "metric": "msa",
        "sigma_repeatability": round(sigma_repeatability, 6),
        "sigma_reproducibility": round(sigma_reproducibility, 6),
        "sigma_part": round(sigma_part, 6),
        "sigma_grr": round(sigma_grr, 6),
        "sigma_total": round(sigma_total, 6),
        "pct_grr": round(pct_grr_sv, 4),
        "pct_grr_tolerance": round(pct_grr_tol, 4) if pct_grr_tol is not None else None,
        "ndc": ndc,
        "passes_aiag_gate": pct_grr_sv < 10.0 and ndc >= 5,
        "status": status,
    }


def compute_coq_paf(
    prevention: float,
    appraisal: float,
    internal_failure: float,
    external_failure: float,
    revenue: float,
) -> dict[str, Any]:
    """Compute Prevention-Appraisal-Failure Cost of Quality (CoQ% and COPQ%)."""
    for label, value in (
        ("prevention", prevention),
        ("appraisal", appraisal),
        ("internal_failure", internal_failure),
        ("external_failure", external_failure),
    ):
        if value < 0.0:
            raise ValueError(f"{label} must be non-negative, got {value}.")
    if revenue <= 0.0:
        raise ValueError(f"revenue must be positive, got {revenue}.")

    conformance = prevention + appraisal
    copq = internal_failure + external_failure
    total_coq = conformance + copq
    coq_pct = (total_coq / revenue) * 100.0
    copq_pct = (copq / revenue) * 100.0
    copq_share_pct = (copq / total_coq) * 100.0 if total_coq > 0.0 else 0.0
    prevention_ratio_pct = (prevention / total_coq) * 100.0 if total_coq > 0.0 else 0.0

    if copq_pct <= 5.0:
        health = "OPTIMAL"
    elif copq_pct <= 15.0:
        health = "ELEVATED"
    else:
        health = "CRITICAL"

    return {
        "metric": "coq",
        "prevention": round(prevention, 4),
        "appraisal": round(appraisal, 4),
        "internal_failure": round(internal_failure, 4),
        "external_failure": round(external_failure, 4),
        "conformance_cost": round(conformance, 4),
        "copq": round(copq, 4),
        "total_coq": round(total_coq, 4),
        "revenue": round(revenue, 4),
        "coq_pct": round(coq_pct, 4),
        "copq_pct": round(copq_pct, 4),
        "copq_share_of_coq_pct": round(copq_share_pct, 4),
        "prevention_ratio_pct": round(prevention_ratio_pct, 4),
        "health_status": health,
    }


def compute_flow_metrics(
    arrival_rate: float,
    service_rate: float,
    wip: float,
    cv_arrival: float = 1.0,
    cv_service: float = 1.0,
) -> dict[str, Any]:
    """Compute Kingman VUT queue delay, utilization rho, and Little's Law lead time."""
    if arrival_rate <= 0.0:
        raise ValueError(f"arrival_rate must be positive, got {arrival_rate}.")
    if service_rate <= 0.0:
        raise ValueError(f"service_rate must be positive, got {service_rate}.")
    if wip < 0.0:
        raise ValueError(f"wip must be non-negative, got {wip}.")
    if cv_arrival < 0.0 or cv_service < 0.0:
        raise ValueError("Coefficients of variation must be non-negative.")

    rho = arrival_rate / service_rate
    little_lead_time = wip / arrival_rate
    mean_service_time = 1.0 / service_rate
    stable = rho < 1.0

    expected_queue_wait: float | None = None
    expected_cycle_time: float | None = None
    if stable:
        v_factor = (cv_arrival**2 + cv_service**2) / 2.0
        u_factor = rho / (1.0 - rho)
        expected_queue_wait = v_factor * u_factor * mean_service_time
        expected_cycle_time = expected_queue_wait + mean_service_time

    return {
        "metric": "flow",
        "arrival_rate": round(arrival_rate, 6),
        "service_rate": round(service_rate, 6),
        "wip": round(wip, 6),
        "rho": round(rho, 4),
        "stable": stable,
        "within_utilization_guard": rho <= 0.85,
        "mean_service_time": round(mean_service_time, 6),
        "little_lead_time": round(little_lead_time, 6),
        "kingman_queue_wait": (
            round(expected_queue_wait, 6) if expected_queue_wait is not None else None
        ),
        "expected_cycle_time": (
            round(expected_cycle_time, 6) if expected_cycle_time is not None else None
        ),
    }


@dataclass(frozen=True, slots=True)
class EditionRule:
    """Single active or repealed management system standard edition rule."""

    code: str
    replacement: str | None
    pattern: re.Pattern[str]
    repealed: bool
    note: str


class StandardEditionGuard:
    """Fail-closed guard enforcing ISO 9001:2015+Amd 1:2024 and active 2015-2024+ editions."""

    REPEALED_RULES: tuple[EditionRule, ...] = (
        EditionRule(
            code="ISO 9001:2008",
            replacement="ISO 9001:2015+Amd 1:2024",
            pattern=re.compile(r"\bISO\s*9001\s*[:\-]\s*2008\b", re.IGNORECASE),
            repealed=True,
            note="Withdrawn in September 2018; migrate to Annex SL with 2024 Climate Amd 1.",
        ),
        EditionRule(
            code="ISO 9001:2000",
            replacement="ISO 9001:2015+Amd 1:2024",
            pattern=re.compile(r"\bISO\s*9001\s*[:\-]\s*2000\b", re.IGNORECASE),
            repealed=True,
            note="Withdrawn pre-2015 edition; replace with ISO 9001:2015+Amd 1:2024.",
        ),
        EditionRule(
            code="ISO 9001:1994",
            replacement="ISO 9001:2015+Amd 1:2024",
            pattern=re.compile(r"\bISO\s*9001\s*[:\-]\s*1994\b", re.IGNORECASE),
            repealed=True,
            note="Obsolete 1994 quality assurance model; replace with ISO 9001:2015+Amd 1:2024.",
        ),
        EditionRule(
            code="ISO 19011:2003",
            replacement="ISO 19011:2018",
            pattern=re.compile(r"\bISO\s*19011\s*[:\-]\s*2003\b", re.IGNORECASE),
            repealed=True,
            note="Withdrawn auditing guideline; replace with risk-based ISO 19011:2018.",
        ),
        EditionRule(
            code="ISO 19011:2011",
            replacement="ISO 19011:2018",
            pattern=re.compile(r"\bISO\s*19011\s*[:\-]\s*2011\b", re.IGNORECASE),
            repealed=True,
            note="Superseded auditing guideline; replace with ISO 19011:2018.",
        ),
        EditionRule(
            code="OHSAS 18001",
            replacement="ISO 45001:2018+Amd 1:2024",
            pattern=re.compile(r"\bOHSAS\s*18001(?:\s*[:\-]\s*\d{4})?\b", re.IGNORECASE),
            repealed=True,
            note="Withdrawn occupational health standard; replace with ISO 45001:2018+Amd 1:2024.",
        ),
        EditionRule(
            code="ISO 14001:2004",
            replacement="ISO 14001:2015+Amd 1:2024",
            pattern=re.compile(r"\bISO\s*14001\s*[:\-]\s*2004\b", re.IGNORECASE),
            repealed=True,
            note="Withdrawn environmental standard; replace with ISO 14001:2015+Amd 1:2024.",
        ),
        EditionRule(
            code="ISO 22000:2005",
            replacement="ISO 22000:2018+Amd 1:2024",
            pattern=re.compile(r"\bISO\s*22000\s*[:\-]\s*2005\b", re.IGNORECASE),
            repealed=True,
            note="Withdrawn food safety standard; replace with ISO 22000:2018+Amd 1:2024.",
        ),
        EditionRule(
            code="ISO/IEC 17025:2005",
            replacement="ISO/IEC 17025:2017",
            pattern=re.compile(r"\bISO(?:/IEC)?\s*17025\s*[:\-]\s*2005\b", re.IGNORECASE),
            repealed=True,
            note="Withdrawn laboratory standard; replace with ISO/IEC 17025:2017.",
        ),
        EditionRule(
            code="ISO/IEC 9126",
            replacement="ISO/IEC 25010:2023",
            pattern=re.compile(r"\bISO(?:/IEC)?\s*9126(?:\s*[:\-]\s*\d{4})?\b", re.IGNORECASE),
            repealed=True,
            note="Withdrawn software quality model; replace with ISO/IEC 25010:2023.",
        ),
        EditionRule(
            code="ISO/IEC 25010:2011",
            replacement="ISO/IEC 25010:2023",
            pattern=re.compile(r"\bISO(?:/IEC)?\s*25010\s*[:\-]\s*2011\b", re.IGNORECASE),
            repealed=True,
            note="Superseded software quality model; replace with ISO/IEC 25010:2023.",
        ),
        EditionRule(
            code="ISO 31000:2009",
            replacement="ISO 31000:2018",
            pattern=re.compile(r"\bISO\s*31000\s*[:\-]\s*2009\b", re.IGNORECASE),
            repealed=True,
            note="Superseded risk guideline; replace with ISO 31000:2018.",
        ),
    )

    ACTIVE_RULES: tuple[EditionRule, ...] = (
        EditionRule(
            code="ISO 9001:2015+Amd 1:2024",
            replacement=None,
            pattern=re.compile(
                r"\bISO\s*9001\s*[:\-]\s*2015(?:\s*\+\s*Amd\.?\s*1\s*[:\-]\s*2024)?\b",
                re.IGNORECASE,
            ),
            repealed=False,
            note="Active QMS baseline including February 2024 Climate Action Amendment 1.",
        ),
        EditionRule(
            code="ISO 9004:2018",
            replacement=None,
            pattern=re.compile(r"\bISO\s*9004\s*[:\-]\s*2018\b", re.IGNORECASE),
            repealed=False,
            note="Active sustained organizational quality guidance.",
        ),
        EditionRule(
            code="ISO 19011:2018",
            replacement=None,
            pattern=re.compile(r"\bISO\s*19011\s*[:\-]\s*2018\b", re.IGNORECASE),
            repealed=False,
            note="Active management systems auditing guideline.",
        ),
        EditionRule(
            code="ISO 45001:2018+Amd 1:2024",
            replacement=None,
            pattern=re.compile(
                r"\bISO\s*45001\s*[:\-]\s*2018(?:\s*\+\s*Amd\.?\s*1\s*[:\-]\s*2024)?\b",
                re.IGNORECASE,
            ),
            repealed=False,
            note="Active OH&S management standard.",
        ),
        EditionRule(
            code="ISO 14001:2015+Amd 1:2024",
            replacement=None,
            pattern=re.compile(
                r"\bISO\s*14001\s*[:\-]\s*2015(?:\s*\+\s*Amd\.?\s*1\s*[:\-]\s*2024)?\b",
                re.IGNORECASE,
            ),
            repealed=False,
            note="Active environmental management standard.",
        ),
        EditionRule(
            code="ISO 22000:2018+Amd 1:2024",
            replacement=None,
            pattern=re.compile(
                r"\bISO\s*22000\s*[:\-]\s*2018(?:\s*\+\s*Amd\.?\s*1\s*[:\-]\s*2024)?\b",
                re.IGNORECASE,
            ),
            repealed=False,
            note="Active food safety management standard.",
        ),
        EditionRule(
            code="ISO/IEC 17025:2017",
            replacement=None,
            pattern=re.compile(r"\bISO(?:/IEC)?\s*17025\s*[:\-]\s*2017\b", re.IGNORECASE),
            repealed=False,
            note="Active testing and calibration laboratory standard.",
        ),
        EditionRule(
            code="ISO/IEC 25010:2023",
            replacement=None,
            pattern=re.compile(r"\bISO(?:/IEC)?\s*25010\s*[:\-]\s*2023\b", re.IGNORECASE),
            repealed=False,
            note="Active software product quality model.",
        ),
        EditionRule(
            code="ISO 10014:2021",
            replacement=None,
            pattern=re.compile(r"\bISO\s*10014\s*[:\-]\s*2021\b", re.IGNORECASE),
            repealed=False,
            note="Active quality economics and financial benefits guidance.",
        ),
        EditionRule(
            code="ISO 31000:2018",
            replacement=None,
            pattern=re.compile(r"\bISO\s*31000\s*[:\-]\s*2018\b", re.IGNORECASE),
            repealed=False,
            note="Active risk management guidelines.",
        ),
    )

    _AMD1_RE = re.compile(r"Amd\.?\s*1\s*[:\-]\s*2024", re.IGNORECASE)

    def check(self, text: str) -> dict[str, Any]:
        """Inspect text or standard identifier for active vs repealed ISO editions."""
        repealed_findings: list[dict[str, str]] = []
        active_matches: list[str] = []
        recommendations: list[str] = []

        for rule in self.REPEALED_RULES:
            if rule.pattern.search(text):
                repealed_findings.append(
                    {
                        "standard": rule.code,
                        "replacement": rule.replacement or "",
                        "reason": rule.note,
                    }
                )
                if rule.replacement:
                    recommendations.append(f"Replace {rule.code} with {rule.replacement}.")

        for rule in self.ACTIVE_RULES:
            if rule.pattern.search(text):
                active_matches.append(rule.code)

        climate_amd1_reminder = False
        if re.search(r"\bISO\s*9001\s*[:\-]\s*2015\b", text, re.IGNORECASE) and not self._AMD1_RE.search(
            text
        ):
            climate_amd1_reminder = True
            recommendations.append(
                "Cite ISO 9001:2015+Amd 1:2024 explicitly to cover Clauses 4.1 and 4.2 climate action."
            )

        if repealed_findings:
            status = "REPEALED"
        elif active_matches:
            status = "ACTIVE"
        else:
            status = "UNKNOWN"

        return {
            "guard": "StandardEditionGuard",
            "baseline": "ISO 9001:2015+Amd 1:2024",
            "passed": len(repealed_findings) == 0,
            "status": status,
            "active_matches": active_matches,
            "repealed_findings": repealed_findings,
            "climate_amd1_reminder": climate_amd1_reminder,
            "recommendations": recommendations,
        }


def check_standard_edition(text: str) -> dict[str, Any]:
    """Run StandardEditionGuard on a standard name or document excerpt."""
    return StandardEditionGuard().check(text)


def query_quality_vault(
    query: str,
    *,
    limit: int = 10,
    legacy_root: Path | None = None,
    indexes_dir: Path | None = None,
    config: Any | None = None,
) -> dict[str, Any]:
    """Query the read-only quality_library_fts index via VaultMountService with safe fallback."""
    cleaned = query.strip()
    fallback: dict[str, Any] = {
        "pack": PACK_NAME,
        "index_id": "quality_library_fts",
        "query": cleaned,
        "mounted": False,
        "hits": [],
        "fallback": True,
    }
    if not cleaned:
        return fallback
    try:
        from tqr.vaults.service import VaultMountService
    except (ImportError, ModuleNotFoundError):
        return fallback
    try:
        svc = VaultMountService(config=config, legacy_root=legacy_root, indexes_dir=indexes_dir)
        result = svc.search_index("quality_library_fts", cleaned, limit=limit)
        payload = dict(result)
        payload.setdefault("pack", PACK_NAME)
        payload.setdefault("index_id", "quality_library_fts")
        return payload
    except Exception as exc:
        logging.getLogger(__name__).warning("VaultMountService search failed: %s", exc)
        return {**fallback, "status": "error", "error": f"{type(exc).__name__}: {exc}"}


def probe_quality_bridge(*, force_fallback: bool = False) -> dict[str, Any]:
    """Probe optional qualitas sibling package via tqr.bridges.siblings or importlib."""
    if force_fallback:
        return {
            "pack": PACK_NAME,
            "bridge": "qualitas",
            "available": False,
            "backend": "stdlib_fallback",
        }
    bridge_error: str | None = None
    try:
        from tqr.bridges.siblings import probe_sibling_bridges
    except (ImportError, ModuleNotFoundError):
        probe_sibling_bridges = None  # type: ignore[assignment]
    if probe_sibling_bridges is not None:
        try:
            probed = probe_sibling_bridges(force_fallback=False)
            entry = probed.get("qualitas")
            if isinstance(entry, dict):
                avail = bool(entry.get("available", False))
                return {
                    "pack": PACK_NAME,
                    "bridge": "qualitas",
                    "available": avail,
                    "backend": "qualitas" if avail else "stdlib_fallback",
                    "details": entry,
                }
        except Exception as exc:
            logging.getLogger(__name__).warning("probe_sibling_bridges failed: %s", exc)
            bridge_error = f"{type(exc).__name__}: {exc}"
    avail = importlib.util.find_spec("qualitas") is not None
    res: dict[str, Any] = {
        "pack": PACK_NAME,
        "bridge": "qualitas",
        "available": avail,
        "backend": "qualitas" if avail else "stdlib_fallback",
    }
    if bridge_error is not None:
        res["status"] = "error"
        res["error"] = bridge_error
    return res


def compute_spc_with_bridge(
    usl: float,
    lsl: float,
    mean: float,
    std: float,
    *,
    force_fallback: bool = False,
) -> dict[str, Any]:
    """Compute SPC metrics, delegating optionally to qualitas bridge with stdlib fallback."""
    baseline = compute_spc(usl=usl, lsl=lsl, mean=mean, std=std)
    bridge_meta = probe_quality_bridge(force_fallback=force_fallback)
    if not force_fallback:
        try:
            from tqr.bridges.siblings import bridge_qualitas_spc
        except (ImportError, ModuleNotFoundError):
            bridge_qualitas_spc = None  # type: ignore[assignment]
        if bridge_qualitas_spc is not None:
            try:
                bridged = bridge_qualitas_spc(usl=usl, lsl=lsl, mean=mean, std=std)
                if isinstance(bridged, dict) and "cpk" in bridged:
                    baseline["bridge_backend"] = str(bridged.get("backend", bridge_meta["backend"]))
                    baseline["bridge_available"] = bool(bridge_meta["available"])
                    return baseline
            except Exception as exc:
                logging.getLogger(__name__).warning("bridge_qualitas_spc failed: %s", exc)
                baseline["bridge_status"] = "error"
                baseline["bridge_error"] = f"{type(exc).__name__}: {exc}"
    baseline["bridge_backend"] = str(bridge_meta["backend"])
    baseline["bridge_available"] = bool(bridge_meta["available"])
    return baseline


def _emit_cli(payload: dict[str, Any], *, as_json: bool) -> int:
    if as_json:
        sys.stdout.write(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    else:
        summary = ", ".join(f"{k}={v}" for k, v in payload.items() if not isinstance(v, (list, dict)))
        sys.stdout.write(f"[quality] {summary}\n")
    return 0


def _handle_quality_root(args: argparse.Namespace) -> int:
    payload: dict[str, Any] = {
        "pack": PACK_NAME,
        "version": PACK_VERSION,
        "protocol": PACK_PROTOCOL,
        "baseline": "ISO 9001:2015+Amd 1:2024",
        "commands": ["spc", "fmea", "msa", "coq", "flow", "iso", "search", "bridge"],
        "status": "ready",
    }
    return _emit_cli(payload, as_json=bool(getattr(args, "json", False)))


def _handle_quality_search(args: argparse.Namespace) -> int:
    res = query_quality_vault(query=str(args.query), limit=int(args.limit))
    return _emit_cli(res, as_json=bool(args.json))


def _handle_quality_bridge(args: argparse.Namespace) -> int:
    res = probe_quality_bridge(force_fallback=bool(args.fallback))
    return _emit_cli(res, as_json=bool(args.json))


def _handle_spc(args: argparse.Namespace) -> int:
    res = compute_spc(usl=args.usl, lsl=args.lsl, mean=args.mean, std=args.std)
    return _emit_cli(res, as_json=bool(args.json))


def _handle_fmea(args: argparse.Namespace) -> int:
    res = compute_fmea_ap(
        severity=args.severity,
        occurrence=args.occurrence,
        detection=args.detection,
    )
    return _emit_cli(res, as_json=bool(args.json))


def _handle_msa(args: argparse.Namespace) -> int:
    res = compute_msa(
        sigma_repeatability=args.repeatability,
        sigma_reproducibility=args.reproducibility,
        sigma_part=args.part_variation,
        tolerance=args.tolerance,
    )
    return _emit_cli(res, as_json=bool(args.json))


def _handle_coq(args: argparse.Namespace) -> int:
    res = compute_coq_paf(
        prevention=args.prevention,
        appraisal=args.appraisal,
        internal_failure=args.internal_failure,
        external_failure=args.external_failure,
        revenue=args.revenue,
    )
    return _emit_cli(res, as_json=bool(args.json))


def _handle_flow(args: argparse.Namespace) -> int:
    res = compute_flow_metrics(
        arrival_rate=args.arrival_rate,
        service_rate=args.service_rate,
        wip=args.wip,
        cv_arrival=args.cv_arrival,
        cv_service=args.cv_service,
    )
    return _emit_cli(res, as_json=bool(args.json))


def _handle_iso(args: argparse.Namespace) -> int:
    target_text = str(args.text or args.standard or "ISO 9001:2015+Amd 1:2024")
    res = check_standard_edition(target_text)
    _emit_cli(res, as_json=bool(args.json))
    return 0 if res["passed"] else 1


def _tool_quality_compute(arguments: dict[str, Any]) -> dict[str, Any]:
    metric = str(arguments.get("metric", "spc")).strip().lower()
    if metric == "spc":
        return compute_spc(
            usl=float(arguments.get("usl", 10.5)),
            lsl=float(arguments.get("lsl", 9.5)),
            mean=float(arguments.get("mean", 10.0)),
            std=float(arguments.get("std", 0.1)),
        )
    if metric == "fmea":
        return compute_fmea_ap(
            severity=int(arguments.get("severity", 7)),
            occurrence=int(arguments.get("occurrence", 4)),
            detection=int(arguments.get("detection", 4)),
        )
    if metric == "msa":
        tol_raw = arguments.get("tolerance")
        return compute_msa(
            sigma_repeatability=float(arguments.get("sigma_repeatability", 0.04)),
            sigma_reproducibility=float(arguments.get("sigma_reproducibility", 0.03)),
            sigma_part=float(arguments.get("sigma_part", 0.8)),
            tolerance=float(tol_raw) if tol_raw is not None else None,
        )
    if metric == "coq":
        return compute_coq_paf(
            prevention=float(arguments.get("prevention", 20.0)),
            appraisal=float(arguments.get("appraisal", 30.0)),
            internal_failure=float(arguments.get("internal_failure", 25.0)),
            external_failure=float(arguments.get("external_failure", 15.0)),
            revenue=float(arguments.get("revenue", 1000.0)),
        )
    if metric == "flow":
        return compute_flow_metrics(
            arrival_rate=float(arguments.get("arrival_rate", 4.0)),
            service_rate=float(arguments.get("service_rate", 5.0)),
            wip=float(arguments.get("wip", 10.0)),
            cv_arrival=float(arguments.get("cv_arrival", 1.0)),
            cv_service=float(arguments.get("cv_service", 1.0)),
        )
    raise ValueError(f"Unsupported quality metric {metric!r}; use spc, fmea, msa, coq, or flow.")


def _tool_quality_edition_check(arguments: dict[str, Any]) -> dict[str, Any]:
    text = str(arguments.get("text") or arguments.get("standard") or "ISO 9001:2015+Amd 1:2024")
    return check_standard_edition(text)


class QualityPackPlugin:
    """HarnessPack v1 plugin exposing quality CLI, MCP tools, HTTP routes, and assets."""

    name = PACK_NAME
    version = PACK_VERSION
    pack_protocol = PACK_PROTOCOL
    tier = "public"
    private_quarantined = False
    allow_public_release = True

    @hookimpl
    def register_cli_commands(self, subparsers: Any) -> list[str]:
        """Attach the `quality` CLI subcommand tree onto the root microkernel parser."""
        p_quality = subparsers.add_parser(
            "quality",
            help="Run deterministic SPC, FMEA, MSA, CoQ, flow, and ISO edition checks.",
        )
        p_quality.add_argument("--json", action="store_true", help="Emit JSON output.")
        p_quality.set_defaults(func=_handle_quality_root)

        q_sub = p_quality.add_subparsers(dest="quality_action")

        p_spc = q_sub.add_parser("spc", help="Compute Cp, Cpu, Cpl, and Cpk capability indices.")
        p_spc.add_argument("--usl", type=float, default=10.5)
        p_spc.add_argument("--lsl", type=float, default=9.5)
        p_spc.add_argument("--mean", type=float, default=10.0)
        p_spc.add_argument("--std", type=float, default=0.1)
        p_spc.add_argument("--json", action="store_true")
        p_spc.set_defaults(func=_handle_spc)

        p_fmea = q_sub.add_parser("fmea", help="Compute AIAG-VDA 2019 FMEA Action Priority.")
        p_fmea.add_argument("--severity", type=int, default=7)
        p_fmea.add_argument("--occurrence", type=int, default=4)
        p_fmea.add_argument("--detection", type=int, default=4)
        p_fmea.add_argument("--json", action="store_true")
        p_fmea.set_defaults(func=_handle_fmea)

        p_msa = q_sub.add_parser("msa", help="Compute AIAG MSA GRR percentage and ndc.")
        p_msa.add_argument("--repeatability", type=float, default=0.04)
        p_msa.add_argument("--reproducibility", type=float, default=0.03)
        p_msa.add_argument("--part-variation", type=float, default=0.8)
        p_msa.add_argument("--tolerance", type=float, default=None)
        p_msa.add_argument("--json", action="store_true")
        p_msa.set_defaults(func=_handle_msa)

        p_coq = q_sub.add_parser("coq", help="Compute Cost of Quality PAF (CoQ and COPQ percentages).")
        p_coq.add_argument("--prevention", type=float, default=20.0)
        p_coq.add_argument("--appraisal", type=float, default=30.0)
        p_coq.add_argument("--internal-failure", type=float, default=25.0)
        p_coq.add_argument("--external-failure", type=float, default=15.0)
        p_coq.add_argument("--revenue", type=float, default=1000.0)
        p_coq.add_argument("--json", action="store_true")
        p_coq.set_defaults(func=_handle_coq)

        p_flow = q_sub.add_parser("flow", help="Compute Kingman rho and Little's Law flow metrics.")
        p_flow.add_argument("--arrival-rate", type=float, default=4.0)
        p_flow.add_argument("--service-rate", type=float, default=5.0)
        p_flow.add_argument("--wip", type=float, default=10.0)
        p_flow.add_argument("--cv-arrival", type=float, default=1.0)
        p_flow.add_argument("--cv-service", type=float, default=1.0)
        p_flow.add_argument("--json", action="store_true")
        p_flow.set_defaults(func=_handle_flow)

        p_iso = q_sub.add_parser("iso", help="Check ISO standard editions via StandardEditionGuard.")
        p_iso.add_argument("standard", nargs="?", default=None)
        p_iso.add_argument("--text", default=None)
        p_iso.add_argument("--json", action="store_true")
        p_iso.set_defaults(func=_handle_iso)

        p_search = q_sub.add_parser("search", help="Query read-only quality_library_fts vault.")
        p_search.add_argument("--query", default="ISO 9001")
        p_search.add_argument("--limit", type=int, default=10)
        p_search.add_argument("--json", action="store_true")
        p_search.set_defaults(func=_handle_quality_search)

        p_bridge = q_sub.add_parser("bridge", help="Inspect optional qualitas sibling bridge.")
        p_bridge.add_argument("--fallback", action="store_true")
        p_bridge.add_argument("--json", action="store_true")
        p_bridge.set_defaults(func=_handle_quality_bridge)

        return ["quality"]

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose deterministic quality_compute and quality_edition_check MCP tools."""
        return [
            {
                "name": "quality_compute",
                "description": "Compute deterministic SPC, FMEA AP, AIAG MSA, CoQ PAF, or Kingman flow metrics.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "metric": {
                            "type": "string",
                            "enum": ["spc", "fmea", "msa", "coq", "flow"],
                            "default": "spc",
                        },
                        "usl": {"type": "number"},
                        "lsl": {"type": "number"},
                        "mean": {"type": "number"},
                        "std": {"type": "number"},
                        "severity": {"type": "integer"},
                        "occurrence": {"type": "integer"},
                        "detection": {"type": "integer"},
                        "sigma_repeatability": {"type": "number"},
                        "sigma_reproducibility": {"type": "number"},
                        "sigma_part": {"type": "number"},
                        "tolerance": {"type": "number"},
                        "prevention": {"type": "number"},
                        "appraisal": {"type": "number"},
                        "internal_failure": {"type": "number"},
                        "external_failure": {"type": "number"},
                        "revenue": {"type": "number"},
                        "arrival_rate": {"type": "number"},
                        "service_rate": {"type": "number"},
                        "wip": {"type": "number"},
                        "cv_arrival": {"type": "number"},
                        "cv_service": {"type": "number"},
                    },
                    "additionalProperties": False,
                },
                "handler": _tool_quality_compute,
                "source": PACK_NAME,
            },
            {
                "name": "quality_edition_check",
                "description": "Validate ISO/QMS citations against StandardEditionGuard (ISO 9001:2015+Amd 1:2024).",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "standard": {"type": "string"},
                        "text": {"type": "string"},
                    },
                    "additionalProperties": False,
                },
                "handler": _tool_quality_edition_check,
                "source": PACK_NAME,
            },
        ]

    @hookimpl
    def register_fastapi_routers(self) -> list[tuple[str, Any]]:
        """Return FastAPI router mounted under /api/v1/packs/quality/*."""
        if _FASTAPI_ROUTER_CLS is None:
            return []

        router: Any = _FASTAPI_ROUTER_CLS()

        def quality_status() -> dict[str, Any]:
            return {
                "pack": PACK_NAME,
                "version": PACK_VERSION,
                "protocol": PACK_PROTOCOL,
                "status": "ok",
                "baseline": "ISO 9001:2015+Amd 1:2024",
                "metrics": ["spc", "fmea", "msa", "coq", "flow"],
                "repealed_rules_count": len(StandardEditionGuard.REPEALED_RULES),
                "active_rules_count": len(StandardEditionGuard.ACTIVE_RULES),
            }

        def quality_spc_get(
            usl: float = 10.5,
            lsl: float = 9.5,
            mean: float = 10.0,
            std: float = 0.1,
        ) -> dict[str, Any]:
            return compute_spc(usl=usl, lsl=lsl, mean=mean, std=std)

        def quality_spc_post(payload: dict[str, Any]) -> dict[str, Any]:
            return compute_spc(
                usl=float(payload.get("usl", 10.5)),
                lsl=float(payload.get("lsl", 9.5)),
                mean=float(payload.get("mean", 10.0)),
                std=float(payload.get("std", 0.1)),
            )

        def quality_iso_get(text: str = "ISO 9001:2015+Amd 1:2024") -> dict[str, Any]:
            return check_standard_edition(text)

        def quality_iso_post(payload: dict[str, Any]) -> dict[str, Any]:
            text = str(payload.get("text") or payload.get("standard") or "ISO 9001:2015+Amd 1:2024")
            return check_standard_edition(text)

        router.add_api_route("/status", quality_status, methods=["GET"])
        router.add_api_route("/spc", quality_spc_get, methods=["GET"])
        router.add_api_route("/spc", quality_spc_post, methods=["POST"])
        router.add_api_route("/iso", quality_iso_get, methods=["GET"])
        router.add_api_route("/iso", quality_iso_post, methods=["POST"])

        return [("quality", router)]

    @hookimpl
    def register_workbench_views(self) -> list[dict[str, Any]]:
        """Register the Quality Engineering Workbench tab."""
        return [
            {
                "id": "pack-quality",
                "label": "Quality",
                "route": "#view=pack-quality",
                "endpoint": "/api/v1/packs/quality/status",
                "pack": PACK_NAME,
                "description": "SPC Cp/Cpk, FMEA Action Priority, AIAG MSA, CoQ PAF, flow, and ISO 9001:2015+Amd 1:2024 guard.",
            }
        ]

    @hookimpl
    def register_data_vaults(self) -> list[dict[str, Any]]:
        """Declare read-only FTS5 data vault for quality_library_fts."""
        return [
            {
                "vault_id": "quality_library_fts",
                "relative_path": "vaults/quality",
                "pack": PACK_NAME,
                "tier": "public",
                "read_only": True,
                "engine": "sqlite_fts5",
                "source_index": "quality_library_fts",
                "source_relpath": "var/indexes/quality_library_fts.db",
                "env_var": "TQR_QUALITY_LIBRARY_FTS",
                "description": (
                    "Read-only FTS5 index covering ISO QMS, SPC, FMEA, MSA, "
                    "VIM/GUM metrology, and CoQ references."
                ),
            }
        ]

    @hookimpl
    def register_palace_wings(self) -> list[dict[str, Any]]:
        """Register the dynamic Quality wing and canonical 8-field public Palace tunnels."""
        return [
            {
                "id": "quality",
                "name": "Quality Engineering Wing",
                "pack": PACK_NAME,
                "tier": "public",
                "halls": [
                    "verification_gate",
                    "formal_isomorphism",
                    "algedonic_bypass",
                ],
                "tunnels": [
                    {
                        "id": "tunnel_coding_quality_iso_delivery",
                        "domain_a": "coding",
                        "domain_b": "quality",
                        "type": "governance_gate",
                        "hall": "verification_gate",
                        "weight": 0.95,
                        "bidirectional": True,
                        "corpus_lending": ["quality", "experiences"],
                        "boundary_object": "ISO/IEC 25010, DORA Metrics & Classic TDD Gate",
                        "node_a": "domains/coding/ccm/README.md",
                        "node_b": "domains/quality/standards/quality-metrics-and-gates.md",
                        "description": "Lends Quality FTS5 corpus and ISO/DORA delivery gates to software engineering.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_linguistics_quality_iso_plain_language",
                        "domain_a": "linguistics",
                        "domain_b": "quality",
                        "type": "governance_gate",
                        "hall": "verification_gate",
                        "weight": 0.85,
                        "bidirectional": True,
                        "corpus_lending": ["quality", "eloquence"],
                        "boundary_object": "ISO 24495 Plain Language & ISO 9001 Documented Information",
                        "node_a": "domains/linguistics/ccm/README.md",
                        "node_b": "domains/quality/ccm/standards/standard_edition_precedence_and_migration.md",
                        "description": "Connects linguistic clarity norms with ISO quality documentation standards.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_quality_science_metrology_statistics",
                        "domain_a": "quality",
                        "domain_b": "science",
                        "type": "operational_bridge",
                        "hall": "formal_isomorphism",
                        "weight": 0.94,
                        "bidirectional": True,
                        "corpus_lending": ["science", "quality"],
                        "boundary_object": "VIM/GUM Measurement Uncertainty, SPC & Experimental Statistical Power",
                        "node_a": "domains/quality/ccm/standards/metrology_gum_haccp_and_gxp_compliance.md",
                        "node_b": "domains/science/standards/overview.md",
                        "description": "Unifies industrial metrology/SPC/MSA with scientific statistical inference.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_quality_decision_deming_funnel",
                        "domain_a": "quality",
                        "domain_b": "decision_making",
                        "type": "governance_gate",
                        "hall": "algedonic_bypass",
                        "weight": 0.93,
                        "bidirectional": True,
                        "corpus_lending": ["quality", "science"],
                        "boundary_object": "Deming Funnel Rule 1 Anti-Tampering & MSA %GRR Gate",
                        "node_a": "domains/quality/ccm/README.md",
                        "node_b": "domains/decision_making/ccm/standards/deming_variation_tampering_and_msa_gates.md",
                        "description": "Prevents reactive tampering on common-cause noise during MCDA arbitration.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_quality_software_factory_dora_gates",
                        "domain_a": "quality",
                        "domain_b": "software_factory",
                        "type": "governance_gate",
                        "hall": "verification_gate",
                        "weight": 0.94,
                        "bidirectional": True,
                        "corpus_lending": ["quality", "experiences"],
                        "boundary_object": "DORA CFR/DRR/DFR, Error Budgets & StateFuzz Release Gates",
                        "node_a": "domains/quality/standards/overview.md",
                        "node_b": "domains/software_factory/ccm/README.md",
                        "description": "Enforces ISO/DORA/SRE quality release gates across production pipelines.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_quality_evals_rubric_kappa",
                        "domain_a": "quality",
                        "domain_b": "evals_governance",
                        "type": "governance_gate",
                        "hall": "verification_gate",
                        "weight": 0.91,
                        "bidirectional": True,
                        "corpus_lending": ["quality", "science", "experiences"],
                        "boundary_object": "Measurement System Analysis (Gage R&R) <-> Inter-Rater Cohen Kappa",
                        "node_a": "domains/quality/ccm/rules_full/quality-governance-full.md",
                        "node_b": "domains/evals_governance/ccm/README.md",
                        "description": "Connects metrology repeatability with sealed evaluation inter-rater reliability.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_okf_quality_schema_edition_guard",
                        "domain_a": "okf",
                        "domain_b": "quality",
                        "type": "governance_gate",
                        "hall": "verification_gate",
                        "weight": 0.88,
                        "bidirectional": True,
                        "corpus_lending": ["quality", "experiences"],
                        "boundary_object": "OKF Current-Only Trust Tiers <-> ISO StandardEditionGuard",
                        "node_a": "okf/standards/rule_optimizer.md",
                        "node_b": "domains/quality/ccm/standards/standard_edition_precedence_and_migration.md",
                        "description": "Unifies OKF freshness metadata with Quality superseded-edition guards.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                ],
                "description": "Statistical capability, failure modes, metrology, flow dynamics, and ISO conformity.",
            }
        ]

    @hookimpl
    def register_host_assets(self) -> dict[str, Any]:
        """Declare pack host skills, rules, and workflows within the 8000-char ceiling."""
        return {
            "pack": PACK_NAME,
            "protocol": PACK_PROTOCOL,
            "max_hook_chars": MAX_HOOK_CHARS,
            "skills": ["skills/quality/SKILL.md"],
            "rules": ["rules/quality-governance.md"],
            "agents": [],
            "workflows": ["workflows/quality_flow.yaml"],
            "hooks": [],
        }

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Declare Open Factory Spec line metadata for the quality pack."""
        return [
            {
                "id": "quality-pack-line",
                "line_id": "quality-pack-line",
                "name": PACK_NAME,
                "pack": PACK_NAME,
                "ofs_version": "ofs/v1",
                "archetype": "harness-pack-public",
                "stages": [
                    "intake",
                    "spec",
                    "qloom-wave",
                    "implement",
                    "holdout-qa",
                    "doc-publish",
                    "release",
                ],
                "allow_public_release": True,
                "private_quarantined": False,
                "factory_spec": "factory.yaml",
                "spec": "factory.yaml",
            }
        ]

    @hookimpl
    def register_workflows(self) -> list[dict[str, Any]]:
        """Declare the quality_flow verification pipeline."""
        return [
            {
                "id": "quality_flow",
                "pack": PACK_NAME,
                "protocol": PACK_PROTOCOL,
                "spec": "workflows/quality_flow.yaml",
                "stages": [
                    "intake",
                    "edition_guard",
                    "compute_metrics",
                    "gate_evaluation",
                    "evidence_seal",
                ],
            }
        ]


def create_plugin() -> QualityPackPlugin:
    """Return a fresh QualityPackPlugin instance."""
    return QualityPackPlugin()
