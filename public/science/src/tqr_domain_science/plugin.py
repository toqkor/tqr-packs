"""Self-contained harness-pack/v1 plugin for scientific epistemology and causality.

Implements:
- Popperian falsifiability and refutation guard (SCI-R001)
- Causal identification checklist and VanderWeele E-value calculator
- ScientificEditionAndFreshnessGuard (ICD-11, DSM-5-TR, PRISMA 2020, CONSORT 2025)
- TOST equivalence test and 4-state epistemic abstention classifier
  (VERIFIED, UNVERIFIED, QUARANTINED, INCONCLUSIVE)
"""

from __future__ import annotations

import argparse
import json
import logging
import math
import re
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TypeVar, cast

from tqr_domain_science.evolution_models import (
    EVOLUTION_MODELS_CATALOG,
    evaluate_ecosystem_evolution_policy,
    run_evolution_model,
)

PACK_NAME = "science"
PACK_VERSION = "2.6.0"
PACK_PROTOCOL = "harness-pack/v1.1"
MAX_HOOK_CHARS = 8000
_IMPL_ATTR = "_harness_pack_v1_impl"

ABSTENTION_STATES: tuple[str, ...] = (
    "VERIFIED",
    "UNVERIFIED",
    "QUARANTINED",
    "INCONCLUSIVE",
)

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


_UNFALSIFIABLE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("TAUTOLOGY_ALWAYS_TRUE", re.compile(r"\balways\s+true\b", re.IGNORECASE)),
    ("TAUTOLOGY_CANNOT_DISPROVE", re.compile(r"\bcannot\s+be\s+(?:disproved|refuted|falsified)\b", re.IGNORECASE)),
    ("TAUTOLOGY_BY_DEFINITION", re.compile(r"\btrue\s+by\s+definition\b", re.IGNORECASE)),
    ("TAUTOLOGY_UNFALSIFIABLE", re.compile(r"\bunfalsifiable\b", re.IGNORECASE)),
    ("TAUTOLOGY_NO_TEST", re.compile(r"\bno\s+possible\s+(?:test|experiment|observation)\b", re.IGNORECASE)),
)

_REFUTATION_CUE_RE = re.compile(
    r"\b(?:if|when|refute|refuted|falsify|falsified|reject|disprove|fails|exceeds|below|greater|less|p\s*<|alpha)\b",
    re.IGNORECASE,
)
_NUMERIC_THRESHOLD_RE = re.compile(r"(?:[<>]=?|=)\s*-?\d+(?:\.\d+)?|\b\d+(?:\.\d+)?%?")


def check_falsifiability(
    hypothesis: str,
    falsifier: str = "",
    observable: str = "",
    threshold: str = "",
) -> dict[str, Any]:
    """Enforce Popperian SCI-R001 refutation criteria for empirical hypotheses."""
    hyp_clean = hypothesis.strip()
    fal_clean = falsifier.strip()
    obs_clean = observable.strip()
    thr_clean = threshold.strip()
    combined = " ".join(part for part in (hyp_clean, fal_clean, obs_clean, thr_clean) if part)

    tautology_flags: list[str] = [
        flag_id for flag_id, pattern in _UNFALSIFIABLE_PATTERNS if pattern.search(combined)
    ]

    has_hypothesis = len(hyp_clean) >= 8
    has_falsifier = len(fal_clean) >= 8 and bool(_REFUTATION_CUE_RE.search(fal_clean))
    has_observable = len(obs_clean) >= 3
    has_threshold = bool(thr_clean) or bool(_NUMERIC_THRESHOLD_RE.search(fal_clean))

    passed = has_hypothesis and has_falsifier and len(tautology_flags) == 0

    if tautology_flags:
        epistemic_status = "QUARANTINED"
    elif not has_hypothesis or not has_falsifier:
        epistemic_status = "UNVERIFIED"
    elif has_observable and has_threshold:
        epistemic_status = "VERIFIED"
    else:
        epistemic_status = "INCONCLUSIVE"

    gaps: list[str] = []
    if not has_hypothesis:
        gaps.append("Provide an explicit empirical hypothesis statement.")
    if not has_falsifier:
        gaps.append("State an explicit modus tollens refutation condition (SCI-R001).")
    if not has_observable:
        gaps.append("Specify the primary measurable observable variable.")
    if not has_threshold:
        gaps.append("Define a quantitative rejection threshold or alpha level.")
    if tautology_flags:
        gaps.append("Remove unfalsifiable or tautological phrasing before study execution.")

    return {
        "rule_id": "SCI-R001",
        "passed": passed,
        "epistemic_status": epistemic_status,
        "has_hypothesis": has_hypothesis,
        "has_falsifier": has_falsifier,
        "has_observable": has_observable,
        "has_threshold": has_threshold,
        "tautology_flags": tautology_flags,
        "gaps": gaps,
    }


def _evalue_core(rr_eff: float) -> float:
    if rr_eff <= 1.0:
        return 1.0
    return rr_eff + math.sqrt(rr_eff * (rr_eff - 1.0))


def compute_evalue(
    rr: float,
    ci_low: float | None = None,
) -> dict[str, Any]:
    """Compute VanderWeele E-value for unmeasured confounding sensitivity."""
    if rr <= 0.0:
        raise ValueError(f"Risk ratio rr must be strictly positive, got {rr}.")

    protective = rr < 1.0
    rr_eff = (1.0 / rr) if protective else rr
    evalue_point = _evalue_core(rr_eff)

    evalue_ci: float | None = None
    if ci_low is not None:
        if ci_low <= 0.0:
            raise ValueError(f"Confidence bound ci_low must be strictly positive, got {ci_low}.")
        if protective:
            evalue_ci = 1.0 if ci_low >= 1.0 else _evalue_core(1.0 / ci_low)
        else:
            evalue_ci = 1.0 if ci_low <= 1.0 else _evalue_core(ci_low)

    if evalue_point >= 2.5:
        sensitivity_tier = "HIGH_CONFIDENCE_AGAINST_CONFOUNDING"
    elif evalue_point >= 1.5:
        sensitivity_tier = "MODERATE_CONFOUNDING_BUFFER"
    else:
        sensitivity_tier = "HIGH_CONFOUNDING_SENSITIVITY"

    return {
        "rule_id": "SCI-R013",
        "rr": round(rr, 6),
        "protective_inverted": protective,
        "rr_effective": round(rr_eff, 6),
        "e_value": round(evalue_point, 4),
        "ci_bound": round(ci_low, 6) if ci_low is not None else None,
        "e_value_ci": round(evalue_ci, 4) if evalue_ci is not None else None,
        "sensitivity_tier": sensitivity_tier,
        "causal_identification_gates": [
            "SCI-R003: Separate P(Y|X) association from P(Y|do(X)) intervention.",
            "SCI-R004: Declare an explicit causal DAG before selecting covariates.",
            "SCI-R005: Close all backdoor paths without conditioning on descendants.",
            "SCI-R006: Never condition on colliders or post-treatment mediators.",
        ],
    }


@dataclass(frozen=True, slots=True)
class ScientificEditionRule:
    """Single active or superseded scientific taxonomy or reporting standard."""

    code: str
    replacement: str | None
    pattern: re.Pattern[str]
    superseded: bool
    note: str


class ScientificEditionAndFreshnessGuard:
    """Guard enforcing active ICD-11, DSM-5-TR, PRISMA 2020, and CONSORT 2025 baselines."""

    SUPERSEDED_RULES: tuple[ScientificEditionRule, ...] = (
        ScientificEditionRule(
            code="ICD-10",
            replacement="ICD-11",
            pattern=re.compile(r"\bICD[\s\-]*10(?:[\-\s]*CM|[\-\s]*PCS)?\b", re.IGNORECASE),
            superseded=True,
            note="Superseded by WHO ICD-11 (effective January 2022).",
        ),
        ScientificEditionRule(
            code="ICD-9",
            replacement="ICD-11",
            pattern=re.compile(r"\bICD[\s\-]*9(?:[\-\s]*CM)?\b", re.IGNORECASE),
            superseded=True,
            note="Obsolete diagnostic classification; migrate to WHO ICD-11.",
        ),
        ScientificEditionRule(
            code="DSM-IV",
            replacement="DSM-5-TR",
            pattern=re.compile(r"\bDSM[\s\-]*(?:IV|4)(?:[\-\s]*TR)?\b", re.IGNORECASE),
            superseded=True,
            note="Superseded diagnostic manual; use DSM-5-TR (2022).",
        ),
        ScientificEditionRule(
            code="DSM-5",
            replacement="DSM-5-TR",
            pattern=re.compile(r"\bDSM[\s\-]*5(?!\s*[\-\u2010]?\s*TR)\b", re.IGNORECASE),
            superseded=True,
            note="Superseded 2013 text; cite DSM-5-TR (2022 text revision).",
        ),
        ScientificEditionRule(
            code="PRISMA 2009",
            replacement="PRISMA 2020",
            pattern=re.compile(r"\bPRISMA[\s\-]*2009\b", re.IGNORECASE),
            superseded=True,
            note="Superseded systematic review checklist; use PRISMA 2020.",
        ),
        ScientificEditionRule(
            code="CONSORT 2010",
            replacement="CONSORT 2025",
            pattern=re.compile(r"\bCONSORT[\s\-]*2010\b", re.IGNORECASE),
            superseded=True,
            note="Superseded trial reporting standard; migrate to CONSORT 2025.",
        ),
        ScientificEditionRule(
            code="CONSORT 2001",
            replacement="CONSORT 2025",
            pattern=re.compile(r"\bCONSORT[\s\-]*2001\b", re.IGNORECASE),
            superseded=True,
            note="Obsolete trial reporting standard; migrate to CONSORT 2025.",
        ),
        ScientificEditionRule(
            code="ARRIVE 2010",
            replacement="ARRIVE 2.0",
            pattern=re.compile(r"\bARRIVE[\s\-]*2010\b", re.IGNORECASE),
            superseded=True,
            note="Superseded animal study guideline; cite ARRIVE 2.0.",
        ),
    )

    ACTIVE_RULES: tuple[ScientificEditionRule, ...] = (
        ScientificEditionRule(
            code="ICD-11",
            replacement=None,
            pattern=re.compile(r"\bICD[\s\-]*11\b", re.IGNORECASE),
            superseded=False,
            note="Active WHO International Classification of Diseases 11th Revision.",
        ),
        ScientificEditionRule(
            code="DSM-5-TR",
            replacement=None,
            pattern=re.compile(r"\bDSM[\s\-]*5[\s\-]*TR\b", re.IGNORECASE),
            superseded=False,
            note="Active APA Diagnostic and Statistical Manual 5th Edition Text Revision.",
        ),
        ScientificEditionRule(
            code="PRISMA 2020",
            replacement=None,
            pattern=re.compile(r"\bPRISMA[\s\-]*2020\b", re.IGNORECASE),
            superseded=False,
            note="Active systematic review and meta-analysis reporting guideline.",
        ),
        ScientificEditionRule(
            code="CONSORT 2025",
            replacement=None,
            pattern=re.compile(r"\bCONSORT[\s\-]*2025\b", re.IGNORECASE),
            superseded=False,
            note="Active randomized trial reporting guideline.",
        ),
        ScientificEditionRule(
            code="RO-Crate 1.2",
            replacement=None,
            pattern=re.compile(r"\bRO[\s\-]*Crate\s*1\.2\b", re.IGNORECASE),
            superseded=False,
            note="Active research object packaging specification.",
        ),
        ScientificEditionRule(
            code="FAIR4RS",
            replacement=None,
            pattern=re.compile(r"\bFAIR4RS\b", re.IGNORECASE),
            superseded=False,
            note="Active FAIR Principles for Research Software.",
        ),
        ScientificEditionRule(
            code="ARRIVE 2.0",
            replacement=None,
            pattern=re.compile(r"\bARRIVE\s*2\.0\b", re.IGNORECASE),
            superseded=False,
            note="Active preclinical reporting guideline.",
        ),
    )

    def check(self, text: str) -> dict[str, Any]:
        """Scan text or standard name for active vs superseded scientific editions."""
        superseded_findings: list[dict[str, str]] = []
        active_matches: list[str] = []
        recommendations: list[str] = []

        for rule in self.SUPERSEDED_RULES:
            if rule.pattern.search(text):
                superseded_findings.append(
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

        if superseded_findings:
            status = "SUPERSEDED"
            epistemic_status = "QUARANTINED"
        elif active_matches:
            status = "ACTIVE"
            epistemic_status = "VERIFIED"
        else:
            status = "UNKNOWN"
            epistemic_status = "UNVERIFIED"

        return {
            "guard": "ScientificEditionAndFreshnessGuard",
            "passed": len(superseded_findings) == 0,
            "status": status,
            "epistemic_status": epistemic_status,
            "active_matches": active_matches,
            "superseded_findings": superseded_findings,
            "recommendations": recommendations,
        }


def check_scientific_edition(text: str) -> dict[str, Any]:
    """Run ScientificEditionAndFreshnessGuard against text or citation labels."""
    return ScientificEditionAndFreshnessGuard().check(text)


def _normal_upper_tail(z_val: float) -> float:
    return 0.5 * math.erfc(z_val / math.sqrt(2.0))


def evaluate_tost_and_abstention(
    diff: float,
    se: float,
    lower_bound: float,
    upper_bound: float,
    alpha: float = 0.05,
    primary_sources: int = 1,
    contradictory_sources: int = 0,
    edition_valid: bool = True,
    falsifiable: bool = True,
) -> dict[str, Any]:
    """Run Two One-Sided Tests (TOST) equivalence and 4-state epistemic classification."""
    if se <= 0.0:
        raise ValueError(f"Standard error se must be positive, got {se}.")
    if lower_bound >= upper_bound:
        raise ValueError(
            f"lower_bound ({lower_bound}) must be strictly less than upper_bound ({upper_bound})."
        )
    if not (0.0 < alpha < 0.5):
        raise ValueError(f"alpha must lie in (0, 0.5), got {alpha}.")
    if primary_sources < 0 or contradictory_sources < 0:
        raise ValueError("Source counts must be non-negative.")

    z_lower = (diff - lower_bound) / se
    z_upper = (upper_bound - diff) / se
    p_lower = _normal_upper_tail(z_lower)
    p_upper = _normal_upper_tail(z_upper)
    p_tost = max(p_lower, p_upper)
    equivalent = p_lower < alpha and p_upper < alpha

    z_null = abs(diff) / se
    p_null = 2.0 * _normal_upper_tail(z_null)
    statistically_different = p_null < alpha

    if not edition_valid or not falsifiable or contradictory_sources > primary_sources:
        verdict = "QUARANTINED"
    elif primary_sources == 0:
        verdict = "UNVERIFIED"
    elif contradictory_sources > 0:
        verdict = "INCONCLUSIVE"
    elif equivalent or statistically_different:
        verdict = "VERIFIED"
    else:
        verdict = "INCONCLUSIVE"

    return {
        "method": "TOST",
        "diff": round(diff, 6),
        "se": round(se, 6),
        "lower_bound": round(lower_bound, 6),
        "upper_bound": round(upper_bound, 6),
        "alpha": alpha,
        "z_lower": round(z_lower, 4),
        "z_upper": round(z_upper, 4),
        "p_lower": round(p_lower, 6),
        "p_upper": round(p_upper, 6),
        "p_tost": round(p_tost, 6),
        "p_null": round(p_null, 6),
        "equivalent": equivalent,
        "statistically_different": statistically_different,
        "primary_sources": primary_sources,
        "contradictory_sources": contradictory_sources,
        "verdict": verdict,
    }


def _emit_cli(payload: dict[str, Any], *, as_json: bool) -> int:
    if as_json:
        sys.stdout.write(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    else:
        summary = ", ".join(f"{k}={v}" for k, v in payload.items() if not isinstance(v, (list, dict)))
        sys.stdout.write(f"[science] {summary}\n")
    return 0


def query_science_vault(
    query: str,
    *,
    limit: int = 10,
    legacy_root: Path | None = None,
    indexes_dir: Path | None = None,
    config: Any | None = None,
) -> dict[str, Any]:
    """Query the read-only science_library_fts index via VaultMountService with safe fallback."""
    cleaned = query.strip()
    fallback: dict[str, Any] = {
        "pack": PACK_NAME,
        "index_id": "science_library_fts",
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
        result = svc.search_index("science_library_fts", cleaned, limit=limit)
        payload = dict(result)
        payload.setdefault("pack", PACK_NAME)
        payload.setdefault("index_id", "science_library_fts")
        return payload
    except Exception as exc:
        logging.getLogger(__name__).warning("VaultMountService search failed: %s", exc)
        return {**fallback, "status": "error", "error": f"{type(exc).__name__}: {exc}"}


def _handle_science_root(args: argparse.Namespace) -> int:
    payload: dict[str, Any] = {
        "pack": PACK_NAME,
        "version": PACK_VERSION,
        "protocol": PACK_PROTOCOL,
        "commands": ["falsifiability", "causal", "edition-check", "tost", "search"],
        "abstention_states": list(ABSTENTION_STATES),
        "status": "ready",
    }
    return _emit_cli(payload, as_json=bool(getattr(args, "json", False)))


def _handle_science_search(args: argparse.Namespace) -> int:
    res = query_science_vault(query=str(args.query), limit=int(args.limit))
    return _emit_cli(res, as_json=bool(args.json))


def _handle_falsifiability(args: argparse.Namespace) -> int:
    res = check_falsifiability(
        hypothesis=args.hypothesis,
        falsifier=args.falsifier,
        observable=args.observable,
        threshold=args.threshold,
    )
    _emit_cli(res, as_json=bool(args.json))
    return 0 if res["passed"] else 1


def _handle_causal(args: argparse.Namespace) -> int:
    res = compute_evalue(rr=args.rr, ci_low=args.ci_low)
    return _emit_cli(res, as_json=bool(args.json))


def _handle_edition_check(args: argparse.Namespace) -> int:
    target_text = str(args.text or args.standard or "PRISMA 2020 and CONSORT 2025")
    res = check_scientific_edition(target_text)
    _emit_cli(res, as_json=bool(args.json))
    return 0 if res["passed"] else 1


def _handle_tost(args: argparse.Namespace) -> int:
    res = evaluate_tost_and_abstention(
        diff=args.diff,
        se=args.se,
        lower_bound=args.lower,
        upper_bound=args.upper,
        alpha=args.alpha,
        primary_sources=args.primary_sources,
        contradictory_sources=args.contradictory_sources,
    )
    return _emit_cli(res, as_json=bool(args.json))


def _handle_science_evolve(args: argparse.Namespace) -> int:
    params: dict[str, Any] = {
        "mutation_radius": args.radius,
        "pleiotropy_dims": args.pleiotropy,
        "distance_to_optimum": args.distance,
        "w_00": args.w00,
        "w_10": args.w10,
        "w_01": args.w01,
        "w_11": args.w11,
        "benefit_v": args.benefit,
        "conflict_cost_c": args.cost,
        "num_species": args.species,
        "connectance": args.connectance,
        "interaction_sd": args.interaction_sd,
        "self_damping": args.damping,
        "regulator_states": args.regulator_states,
        "disturbance_states": args.disturbance_states,
        "topic": args.topic,
        "indexes_dir": args.indexes_dir,
        "limit": args.limit,
    }
    res = run_evolution_model(str(args.model), params)
    return _emit_cli(res, as_json=bool(args.json))


def _tool_science_verify(arguments: dict[str, Any]) -> dict[str, Any]:
    hypothesis = str(arguments.get("hypothesis") or arguments.get("claim") or "")
    falsifier = str(arguments.get("falsifier") or "")
    observable = str(arguments.get("observable") or "")
    threshold = str(arguments.get("threshold") or "")
    edition_text = str(arguments.get("standard") or arguments.get("text") or hypothesis)

    fal_res = check_falsifiability(
        hypothesis=hypothesis or "Intervention alters primary outcome metric.",
        falsifier=falsifier,
        observable=observable,
        threshold=threshold,
    )
    ed_res = check_scientific_edition(edition_text)

    if not ed_res["passed"] or fal_res["epistemic_status"] == "QUARANTINED":
        overall = "QUARANTINED"
    elif not fal_res["passed"]:
        overall = "UNVERIFIED"
    elif fal_res["epistemic_status"] == "VERIFIED" and ed_res["passed"]:
        overall = "VERIFIED"
    else:
        overall = "INCONCLUSIVE"

    return {
        "pack": PACK_NAME,
        "verdict": overall,
        "passed": overall == "VERIFIED",
        "falsifiability": fal_res,
        "edition_freshness": ed_res,
    }


def _tool_science_evalue(arguments: dict[str, Any]) -> dict[str, Any]:
    rr = float(arguments.get("rr", 2.0))
    ci_raw = arguments.get("ci_low")
    return compute_evalue(rr=rr, ci_low=float(ci_raw) if ci_raw is not None else None)


def _tool_science_evolution_model(arguments: dict[str, Any]) -> dict[str, Any]:
    model = str(arguments.get("model") or "fisher").strip().lower()
    nested = arguments.get("params")
    merged: dict[str, Any] = dict(nested) if isinstance(nested, dict) else {}
    for key, value in arguments.items():
        if key not in {"model", "params"} and value is not None:
            merged[key] = value
    result = run_evolution_model(model, merged)
    return {"pack": PACK_NAME, **result}


class SciencePackPlugin:
    """HarnessPack v1 plugin exposing scientific CLI, MCP tools, HTTP routes, and assets."""

    name = PACK_NAME
    version = PACK_VERSION
    pack_protocol = PACK_PROTOCOL
    tier = "public"
    private_quarantined = False
    allow_public_release = True

    @hookimpl
    def register_cli_commands(self, subparsers: Any) -> list[str]:
        """Attach the `science` CLI subcommand tree onto the root microkernel parser."""
        p_sci = subparsers.add_parser(
            "science",
            help="Run Popperian falsifiability, VanderWeele E-value, edition, and TOST checks.",
        )
        p_sci.add_argument("--json", action="store_true", help="Emit JSON output.")
        p_sci.set_defaults(func=_handle_science_root)

        s_sub = p_sci.add_subparsers(dest="science_action")

        p_fal = s_sub.add_parser("falsifiability", help="Audit a hypothesis against SCI-R001.")
        p_fal.add_argument(
            "--hypothesis",
            default="Structured dosing lowers relapse rate relative to control.",
        )
        p_fal.add_argument(
            "--falsifier",
            default="Refuted if difference fails p < 0.05 or effect stays below 5%.",
        )
        p_fal.add_argument("--observable", default="12-month relapse rate")
        p_fal.add_argument("--threshold", default="p < 0.05")
        p_fal.add_argument("--json", action="store_true")
        p_fal.set_defaults(func=_handle_falsifiability)

        p_causal = s_sub.add_parser("causal", help="Compute VanderWeele E-value sensitivity.")
        p_causal.add_argument("--rr", type=float, default=2.5)
        p_causal.add_argument("--ci-low", type=float, default=None)
        p_causal.add_argument("--json", action="store_true")
        p_causal.set_defaults(func=_handle_causal)

        p_ed = s_sub.add_parser("edition-check", help="Check active scientific taxonomy editions.")
        p_ed.add_argument("standard", nargs="?", default=None)
        p_ed.add_argument("--text", default=None)
        p_ed.add_argument("--json", action="store_true")
        p_ed.set_defaults(func=_handle_edition_check)

        p_tost = s_sub.add_parser("tost", help="Run TOST equivalence and abstention classification.")
        p_tost.add_argument("--diff", type=float, default=0.02)
        p_tost.add_argument("--se", type=float, default=0.05)
        p_tost.add_argument("--lower", type=float, default=-0.2)
        p_tost.add_argument("--upper", type=float, default=0.2)
        p_tost.add_argument("--alpha", type=float, default=0.05)
        p_tost.add_argument("--primary-sources", type=int, default=2)
        p_tost.add_argument("--contradictory-sources", type=int, default=0)
        p_tost.add_argument("--json", action="store_true")
        p_tost.set_defaults(func=_handle_tost)

        p_search = s_sub.add_parser("search", help="Query read-only science_library_fts vault.")
        p_search.add_argument("--query", default="causality")
        p_search.add_argument("--limit", type=int, default=10)
        p_search.add_argument("--json", action="store_true")
        p_search.set_defaults(func=_handle_science_search)

        p_evo = subparsers.add_parser(
            "science-evolve",
            help="Run quantitative evolutionary genetics, ethology, and cybernetics models.",
        )
        p_evo.add_argument(
            "--model",
            choices=("fisher", "epistasis", "ess", "may", "ashby", "corpus"),
            default="fisher",
            help="Evolutionary model to evaluate.",
        )
        p_evo.add_argument("--radius", type=float, default=0.15)
        p_evo.add_argument("--pleiotropy", type=int, default=4)
        p_evo.add_argument("--distance", type=float, default=1.0)
        p_evo.add_argument("--w00", type=float, default=1.0)
        p_evo.add_argument("--w10", type=float, default=1.1)
        p_evo.add_argument("--w01", type=float, default=1.05)
        p_evo.add_argument("--w11", type=float, default=1.2)
        p_evo.add_argument("--benefit", type=float, default=2.0)
        p_evo.add_argument("--cost", type=float, default=5.0)
        p_evo.add_argument("--species", type=int, default=10)
        p_evo.add_argument("--connectance", type=float, default=0.2)
        p_evo.add_argument("--interaction-sd", type=float, default=0.25)
        p_evo.add_argument("--damping", type=float, default=1.0)
        p_evo.add_argument("--regulator-states", type=int, default=16)
        p_evo.add_argument("--disturbance-states", type=int, default=8)
        p_evo.add_argument("--topic", default="homeostasis")
        p_evo.add_argument("--indexes-dir", default=None)
        p_evo.add_argument("--limit", type=int, default=5)
        p_evo.add_argument("--json", action="store_true")
        p_evo.set_defaults(func=_handle_science_evolve)

        return ["science", "science-evolve"]

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose science_verify and science_evalue MCP tools."""
        return [
            {
                "name": "science_verify",
                "description": "Verify Popperian SCI-R001 falsifiability and active scientific editions.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "hypothesis": {"type": "string"},
                        "claim": {"type": "string"},
                        "falsifier": {"type": "string"},
                        "observable": {"type": "string"},
                        "threshold": {"type": "string"},
                        "standard": {"type": "string"},
                        "text": {"type": "string"},
                    },
                    "additionalProperties": False,
                },
                "handler": _tool_science_verify,
                "source": PACK_NAME,
            },
            {
                "name": "science_evalue",
                "description": "Compute VanderWeele E-value for unmeasured confounding sensitivity.",
                "inputSchema": {
                    "type": "object",
                    "required": ["rr"],
                    "properties": {
                        "rr": {"type": "number"},
                        "ci_low": {"type": "number"},
                    },
                    "additionalProperties": False,
                },
                "handler": _tool_science_evalue,
                "source": PACK_NAME,
            },
            {
                "name": "science_evolution_model",
                "description": "Run Fisher, epistasis, ESS, May, Ashby, or evolutionary corpus models.",
                "inputSchema": {
                    "type": "object",
                    "required": ["model"],
                    "properties": {
                        "model": {
                            "type": "string",
                            "enum": ["fisher", "epistasis", "ess", "may", "ashby", "corpus", "policy"],
                        },
                        "params": {"type": "object"},
                        "mutation_radius": {"type": "number"},
                        "pleiotropy_dims": {"type": "integer"},
                        "distance_to_optimum": {"type": "number"},
                        "w_00": {"type": "number"},
                        "w_10": {"type": "number"},
                        "w_01": {"type": "number"},
                        "w_11": {"type": "number"},
                        "benefit_v": {"type": "number"},
                        "conflict_cost_c": {"type": "number"},
                        "num_species": {"type": "integer"},
                        "connectance": {"type": "number"},
                        "interaction_sd": {"type": "number"},
                        "self_damping": {"type": "number"},
                        "regulator_states": {"type": "integer"},
                        "disturbance_states": {"type": "integer"},
                        "topic": {"type": "string"},
                        "indexes_dir": {"type": "string"},
                        "limit": {"type": "integer"},
                    },
                    "additionalProperties": False,
                },
                "handler": _tool_science_evolution_model,
                "source": PACK_NAME,
            },
        ]

    @hookimpl
    def register_fastapi_routers(self) -> list[tuple[str, Any]]:
        """Return FastAPI router mounted under /api/v1/packs/science/*."""
        if _FASTAPI_ROUTER_CLS is None:
            return []

        router: Any = _FASTAPI_ROUTER_CLS()

        def science_status() -> dict[str, Any]:
            return {
                "pack": PACK_NAME,
                "version": PACK_VERSION,
                "protocol": PACK_PROTOCOL,
                "status": "ok",
                "active_editions": [r.code for r in ScientificEditionAndFreshnessGuard.ACTIVE_RULES],
                "abstention_states": list(ABSTENTION_STATES),
            }

        def science_verify_get(
            hypothesis: str = "Intervention changes recovery duration.",
            falsifier: str = "Refuted if p >= 0.05 across primary cohort.",
            observable: str = "recovery days",
            threshold: str = "p < 0.05",
            standard: str = "CONSORT 2025",
        ) -> dict[str, Any]:
            return _tool_science_verify(
                {
                    "hypothesis": hypothesis,
                    "falsifier": falsifier,
                    "observable": observable,
                    "threshold": threshold,
                    "standard": standard,
                }
            )

        def science_verify_post(payload: dict[str, Any]) -> dict[str, Any]:
            return _tool_science_verify(payload)

        def science_evalue_get(rr: float = 2.5, ci_low: float | None = None) -> dict[str, Any]:
            return compute_evalue(rr=rr, ci_low=ci_low)

        def science_evalue_post(payload: dict[str, Any]) -> dict[str, Any]:
            return _tool_science_evalue(payload)

        def science_evolution_models_get() -> dict[str, Any]:
            return {
                "pack": PACK_NAME,
                "version": PACK_VERSION,
                "status": "ok",
                "models": list(EVOLUTION_MODELS_CATALOG),
                "policies": [
                    {
                        "policy_id": "science:fisher-may-ashby",
                        "label": "Fisher-May-Ashby Evolutionary Stability Policy",
                        "discipline": "genetics-biology-ethology-cybernetics",
                        "source": PACK_NAME,
                    }
                ],
            }

        def science_evolution_model_post(payload: dict[str, Any]) -> dict[str, Any]:
            return _tool_science_evolution_model(payload)

        router.add_api_route("/status", science_status, methods=["GET"])
        router.add_api_route("/verify", science_verify_get, methods=["GET"])
        router.add_api_route("/verify", science_verify_post, methods=["POST"])
        router.add_api_route("/evalue", science_evalue_get, methods=["GET"])
        router.add_api_route("/evalue", science_evalue_post, methods=["POST"])
        router.add_api_route("/evolution-models", science_evolution_models_get, methods=["GET"])
        router.add_api_route("/evolution-model", science_evolution_model_post, methods=["POST"])

        return [("science", router)]

    @hookimpl
    def register_workbench_views(self) -> list[dict[str, Any]]:
        """Register the Scientific Epistemology Workbench tab."""
        return [
            {
                "id": "pack-science",
                "label": "Science",
                "route": "#view=pack-science",
                "endpoint": "/api/v1/packs/science/status",
                "pack": PACK_NAME,
                "description": "SCI-R001 refutation guard, VanderWeele E-values, active editions, and TOST classification.",
            }
        ]

    @hookimpl
    def register_data_vaults(self) -> list[dict[str, Any]]:
        """Declare read-only FTS5 data vault for science_library_fts."""
        return [
            {
                "vault_id": "science_library_fts",
                "relative_path": "vaults/science",
                "pack": PACK_NAME,
                "tier": "public",
                "read_only": True,
                "engine": "sqlite_fts5",
                "source_index": "science_library_fts",
                "source_relpath": "var/indexes/science_library_fts.db",
                "env_var": "TQR_SCIENCE_LIBRARY_FTS",
                "description": (
                    "Read-only FTS5 index covering scientific epistemology, "
                    "causality, psychometrics, and FAIR4RS reference texts."
                ),
            }
        ]

    @hookimpl
    def register_palace_wings(self) -> list[dict[str, Any]]:
        """Register the dynamic Science wing and canonical 8-field public Palace tunnels."""
        return [
            {
                "id": "science",
                "name": "Scientific Epistemology Wing",
                "pack": PACK_NAME,
                "tier": "public",
                "halls": [
                    "formal_isomorphism",
                    "evidentiary",
                    "verification_gate",
                    "mnemonic_index",
                ],
                "tunnels": [
                    {
                        "id": "tunnel_coding_science_formal_methods",
                        "domain_a": "coding",
                        "domain_b": "science",
                        "type": "operational_bridge",
                        "hall": "formal_isomorphism",
                        "weight": 0.84,
                        "bidirectional": True,
                        "corpus_lending": ["science", "quality"],
                        "boundary_object": "CS Algorithms, Causal DAGs & Popperian Falsification Tests",
                        "node_a": "domains/coding/cs-fundamentals/README.md",
                        "node_b": "domains/science/ccm/README.md",
                        "description": "Bridges computer science fundamentals with causal inference and experimental falsification.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_linguistics_science_philology_corpus",
                        "domain_a": "linguistics",
                        "domain_b": "science",
                        "type": "operational_bridge",
                        "hall": "evidentiary",
                        "weight": 0.95,
                        "bidirectional": True,
                        "corpus_lending": ["science", "eloquence"],
                        "boundary_object": "Ukrainian Philology Corpus, IUPAC/ICZN/HGNC & Historical Lexicography Guard",
                        "node_a": "domains/linguistics/ccm/standards/overview.md",
                        "node_b": "domains/science/ccm/rules_full/science-governance-full.md",
                        "description": "Lends Science FTS5 philology and scientific nomenclature collections to Linguistics.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_eloquence_science_sainani_mnemonics",
                        "domain_a": "eloquence",
                        "domain_b": "science",
                        "type": "operational_bridge",
                        "hall": "mnemonic_index",
                        "weight": 0.94,
                        "bidirectional": True,
                        "corpus_lending": ["science", "eloquence"],
                        "boundary_object": "Ars Memoriae Method of Loci <-> Cognitive Neuroscience & FSRS v5",
                        "node_a": "domains/eloquence/memory/README.md",
                        "node_b": "domains/science/ccm/README.md",
                        "description": "Bridges Eloquence memory/keynote rhetoric and scientific writing with cognitive memory science.",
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
                        "description": "Unifies industrial metrology/SPC/MSA with scientific statistical inference and reproducibility.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_science_decision_pearl_do_calculus",
                        "domain_a": "science",
                        "domain_b": "decision_making",
                        "type": "operational_bridge",
                        "hall": "formal_isomorphism",
                        "weight": 0.96,
                        "bidirectional": True,
                        "corpus_lending": ["science"],
                        "boundary_object": "Pearl SCM do(X), Bayes Updating & Dung Hypothesis Adjudication",
                        "node_a": "domains/science/ccm/README.md",
                        "node_b": "domains/decision_making/ccm/standards/causal_and_game_theoretic_arbitration.md",
                        "description": "Couples scientific causal identification with constitutional decision arbitration.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_science_evals_statistical_rigor",
                        "domain_a": "science",
                        "domain_b": "evals_governance",
                        "type": "governance_gate",
                        "hall": "verification_gate",
                        "weight": 0.93,
                        "bidirectional": True,
                        "corpus_lending": ["science", "experiences"],
                        "boundary_object": "PRISMA/GRADE Evidence Grading & Sealed Holdout pass@k/pass^k",
                        "node_a": "domains/science/standards/overview.md",
                        "node_b": "domains/evals_governance/ccm/standards/overview.md",
                        "description": "Applies Popperian falsification and statistical power gates to agentic eval benchmarks.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_science_okf_attested_provenance",
                        "domain_a": "science",
                        "domain_b": "okf",
                        "type": "governance_gate",
                        "hall": "mnemonic_index",
                        "weight": 0.91,
                        "bidirectional": True,
                        "corpus_lending": ["science", "experiences", "mempalace_kg"],
                        "boundary_object": "FAIR4RS Digital Objects <-> QUIPU/2.0 Merkle Attestation",
                        "node_a": "domains/science/ccm/rules_full/science-governance-full.md",
                        "node_b": "okf/standards/quipu_data_format.md",
                        "description": "Binds FAIR scientific provenance and FSRS retention decay to OKF v0.3 attested storage.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_okf_mempalace_tiered_memory",
                        "domain_a": "okf",
                        "domain_b": "science",
                        "type": "operational_bridge",
                        "hall": "mnemonic_index",
                        "weight": 0.93,
                        "bidirectional": True,
                        "corpus_lending": ["experiences", "mempalace_kg", "science"],
                        "boundary_object": "Tiered Episodic/Semantic Memory, Bi-Temporal KG & FSRS v5 Decay",
                        "node_a": "okf/standards/tiered_memory.md",
                        "node_b": "okf/standards/agentic_rag.md",
                        "description": "Connects OKF tiered memory and agentic RAG to Knowledge Palace bi-temporal retrieval.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                    {
                        "id": "tunnel_software_factory_science_falsification_canary",
                        "domain_a": "software_factory",
                        "domain_b": "science",
                        "type": "governance_gate",
                        "hall": "evidentiary",
                        "weight": 0.91,
                        "bidirectional": True,
                        "corpus_lending": ["science", "quality", "experiences"],
                        "boundary_object": "Popperian Falsification, Pearl do(X) Canaries & Zeller ddmin",
                        "node_a": "domains/software_factory/architecture/dou_64134_35_principles_and_cross_industry_matrix.md",
                        "node_b": "domains/science/ccm/README.md",
                        "description": "Grounds holdout oracles, mutation killers, causal canaries, and ddmin isolation in science.",
                        "schema_version": "palace.tunnels/2.0",
                    },
                ],
                "description": "Falsifiability criteria, causal identification, active taxonomy editions, and equivalence testing.",
            }
        ]

    @hookimpl
    def register_host_assets(self) -> dict[str, Any]:
        """Declare pack host skills, rules, and workflows within the 8000-char ceiling."""
        return {
            "pack": PACK_NAME,
            "protocol": PACK_PROTOCOL,
            "max_hook_chars": MAX_HOOK_CHARS,
            "skills": ["skills/science/SKILL.md"],
            "rules": ["rules/science-governance.md"],
            "agents": [],
            "workflows": ["workflows/science_flow.yaml"],
            "hooks": [],
        }

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Declare Open Factory Spec line metadata for the science pack."""
        return [
            {
                "id": "science-pack-line",
                "line_id": "science-pack-line",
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
        """Declare the science_flow verification pipeline."""
        return [
            {
                "id": "science_flow",
                "pack": PACK_NAME,
                "protocol": PACK_PROTOCOL,
                "spec": "workflows/science_flow.yaml",
                "stages": [
                    "hypothesis_intake",
                    "falsifiability_gate",
                    "causal_evalue",
                    "edition_freshness",
                    "abstention_verdict",
                ],
            }
        ]

    @hookimpl
    def register_evolution_policies(self) -> list[dict[str, Any]]:
        """Register the Fisher-May-Ashby evolutionary stability policy hook."""
        return [
            {
                "policy_id": "science:fisher-may-ashby",
                "label": "Fisher-May-Ashby Evolutionary Stability Policy",
                "discipline": "genetics-biology-ethology-cybernetics",
                "source": PACK_NAME,
                "evaluate_fn": evaluate_ecosystem_evolution_policy,
            }
        ]


def create_plugin() -> SciencePackPlugin:
    """Return a fresh SciencePackPlugin instance."""
    return SciencePackPlugin()
