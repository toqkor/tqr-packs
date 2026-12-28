"""Self-contained harness-pack/v1 plugin for sealed holdout evals and AI governance."""

from __future__ import annotations

import hashlib
import hmac
import importlib
import json
import logging
import math
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import Any, TypeVar, cast

from tqr_domain_evals_governance.eval_pipeline import (
    compare_case_level_regressions,
    compute_cohens_kappa,
    compute_pass_power_k,
    convert_failed_trace_to_eval_case,
    evaluate_rolling_trace_alert,
)

PACK_NAME = "evals_governance"
PACK_SLUG = "evals-governance"
PACK_VERSION = "2.5.0"
PACK_PROTOCOL = "harness-pack/v1.1"
MAX_HOOK_CHARS = 8000
_IMPL_ATTR = "_harness_pack_v1_impl"
_HEX_CHARS = frozenset("0123456789abcdefABCDEF")

_F = TypeVar("_F", bound=Callable[..., Any])
_VALID_AUTONOMY_LEVELS: frozenset[str] = frozenset(
    {"assisted", "semi_autonomous", "autonomous"}
)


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


EVALS_GOVERNANCE_PALACE_TUNNELS: tuple[dict[str, Any], ...] = (
    {
        "id": "tunnel_caching_blast_radius",
        "domain_a": "okf",
        "domain_b": "evals_governance",
        "type": "governance_gate",
        "hall": "verification_gate",
        "weight": 0.85,
        "bidirectional": True,
        "corpus_lending": ["experiences"],
        "boundary_object": "Prefix-Cache Stability & Blast-Radius Tier Envelope",
        "description": "Connects prefix stability to blast-radius tiering",
        "node_a": "okf/standards/prompt_caching.md",
        "node_b": "okf/standards/blast_radius.md",
    },
    {
        "id": "tunnel_agent_redteam_security",
        "domain_a": "evals_governance",
        "domain_b": "coding",
        "type": "peer_association",
        "hall": "algedonic_bypass",
        "weight": 0.94,
        "bidirectional": True,
        "corpus_lending": ["quality", "experiences"],
        "boundary_object": "Adversarial Red-Team Canary & OWASP ASI Defense-in-Depth",
        "description": "Connects adversarial red-team invariant fuzzing to defense-in-depth security guide",
        "node_a": "okf/standards/agent_redteam.md",
        "node_b": "domains/coding/security/Security-Guide/00-master-index.md",
    },
    {
        "id": "tunnel_reward_reflector_harness_ratchet",
        "domain_a": "okf",
        "domain_b": "evals_governance",
        "type": "governance_gate",
        "hall": "mnemonic_index",
        "weight": 0.92,
        "bidirectional": True,
        "corpus_lending": ["experiences", "mempalace_kg"],
        "boundary_object": "Experience Card (EXP-NNN) -> Permanent Harness Error Ratchet",
        "description": "Connects curricular reward reflection to permanent harness error ratchets",
        "node_a": "okf/standards/reward_reflection.md",
        "node_b": "okf/standards/harness-ratchet.md",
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
        "description": "Connects metrology repeatability with sealed evaluation harness inter-rater reliability",
        "node_a": "domains/quality/ccm/rules_full/quality-governance-full.md",
        "node_b": "domains/evals_governance/ccm/README.md",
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
        "description": "Applies Popperian falsification and statistical power gates to agentic eval benchmarks",
        "node_a": "domains/science/standards/overview.md",
        "node_b": "domains/evals_governance/ccm/standards/overview.md",
    },
    {
        "id": "tunnel_decision_evals_eu_ai_governance",
        "domain_a": "decision_making",
        "domain_b": "evals_governance",
        "type": "governance_gate",
        "hall": "verification_gate",
        "weight": 0.92,
        "bidirectional": True,
        "corpus_lending": ["experiences"],
        "boundary_object": "4-Role Enterprise Governance & EU AI Act Risk-Tier Conformity",
        "description": "Links constitutional decision governance with sealed evaluation compliance receipts",
        "node_a": "domains/decision_making/ccm/standards/enterprise_governance_and_eu_ai_act.md",
        "node_b": "domains/evals_governance/ccm/README.md",
    },
    {
        "id": "tunnel_software_factory_evals_statefuzz",
        "domain_a": "software_factory",
        "domain_b": "evals_governance",
        "type": "governance_gate",
        "hall": "verification_gate",
        "weight": 0.92,
        "bidirectional": True,
        "corpus_lending": ["quality", "experiences"],
        "boundary_object": "Stage-6 StateFuzz, SemVer-Gate & Author!=Verifier Attestation",
        "description": "Gates software factory promotion on independent evaluation and state-machine fuzzing",
        "node_a": "domains/software_factory/runbooks/engineering/classic-tdd-and-review-remediation-playbook.md",
        "node_b": "domains/evals_governance/ccm/workflows/README.md",
    },
    {
        "id": "tunnel_commands_evals_telemetry_mining",
        "domain_a": "commands",
        "domain_b": "evals_governance",
        "type": "operational_bridge",
        "hall": "evidentiary",
        "weight": 0.88,
        "bidirectional": True,
        "corpus_lending": ["experiences", "mempalace_kg"],
        "boundary_object": "Session Mining Telemetry & Co-Occurrence Failure Recovery Graph",
        "description": "Feeds empirical CLI failure/recovery telemetry into evaluation harness regression suites",
        "node_a": "domains/commands/ccm/relations/cooccurrence_matrix.md",
        "node_b": "domains/evals_governance/ccm/README.md",
    },
    {
        "id": "tunnel_artifacts_evals_completion_ledger",
        "domain_a": "artifacts",
        "domain_b": "evals_governance",
        "type": "governance_gate",
        "hall": "evidentiary",
        "weight": 0.88,
        "bidirectional": True,
        "corpus_lending": ["experiences", "mempalace_kg"],
        "boundary_object": "Closable Machine Receipts & Verification-Before-Completion Ledger",
        "description": "Ensures every completed SDD epic records empirical verification receipts",
        "node_a": "artifacts/README.md",
        "node_b": "domains/evals_governance/ccm/workflows/README.md",
    },
    {
        "id": "tunnel_eloquence_evals_anti_slop_rubric",
        "domain_a": "eloquence",
        "domain_b": "evals_governance",
        "type": "governance_gate",
        "hall": "verification_gate",
        "weight": 0.88,
        "bidirectional": True,
        "corpus_lending": ["eloquence", "experiences"],
        "boundary_object": "5D Anti-Slop Rubric, Burstiness Variance & Judge Calibration",
        "description": "Turns Eloquence prose diagnostics into deterministic evaluation harness gates",
        "node_a": "domains/eloquence/references/human_writing_and_anti_ai_skills_guide.md",
        "node_b": "domains/evals_governance/ccm/standards/overview.md",
    },
    {
        "id": "tunnel_evals_coding_mutation_and_canary",
        "domain_a": "evals_governance",
        "domain_b": "software_factory",
        "type": "governance_gate",
        "hall": "algedonic_bypass",
        "weight": 0.91,
        "bidirectional": True,
        "corpus_lending": ["quality", "experiences"],
        "boundary_object": "Reward-Hacking Canary & Test-Lock Anti-Tamper Breaker",
        "description": "Halts autonomous factory merges immediately upon test tampering or canary breach",
        "node_a": "domains/evals_governance/ccm/standards/overview.md",
        "node_b": "domains/software_factory/ccm/standards/architect_editor.md",
    },
)


def search_evals_vault(
    query: str,
    *,
    limit: int = 10,
    index_id: str = "experiences",
    legacy_root: Path | None = None,
    config: Any | None = None,
    registry: Any | None = None,
) -> dict[str, Any]:
    """Query the mounted read-only experiences vault for eval governance lessons."""
    fallback: dict[str, Any] = {
        "index_id": index_id,
        "query": query,
        "mounted": False,
        "read_only": True,
        "hit_count": 0,
        "hits": [],
    }
    try:
        vaults_mod = importlib.import_module("tqr.vaults.service")
    except (ImportError, ModuleNotFoundError):
        return fallback
    service_cls = getattr(vaults_mod, "VaultMountService", None)
    if service_cls is None:
        return fallback
    try:
        service = service_cls(config=config, registry=registry, legacy_root=legacy_root)
        result = service.search_index(index_id, query, limit=max(1, int(limit)))
        if isinstance(result, Mapping):
            return dict(result)
        return fallback
    except Exception as exc:
        logging.getLogger(__name__).warning("VaultMountService search failed: %s", exc)
        return {**fallback, "status": "error", "error": f"{type(exc).__name__}: {exc}"}


def _canonical_json(payload: Any) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _sha256_str(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _is_sha256_hex(value: str) -> bool:
    return len(value) == 64 and all(ch in _HEX_CHARS for ch in value)


def _fallback_merkle_root(leaves: Sequence[str]) -> str:
    """Compute canonical binary SHA-256 Merkle root matching tqr-core bit-for-bit."""
    if not leaves:
        return hashlib.sha256(b"").hexdigest()
    level: list[str] = [
        leaf.lower()
        if _is_sha256_hex(leaf)
        else hashlib.sha256(leaf.encode("utf-8")).hexdigest()
        for leaf in leaves
    ]
    while len(level) > 1:
        if len(level) % 2 == 1:
            level.append(level[-1])
        next_level: list[str] = []
        for idx in range(0, len(level), 2):
            combined = (level[idx] + level[idx + 1]).encode("ascii")
            next_level.append(hashlib.sha256(combined).hexdigest())
        level = next_level
    return level[0]


def _binary_merkle_root(leaf_digests: Sequence[str]) -> str:
    """Compute canonical binary SHA-256 Merkle root matching tqr-core bit-for-bit."""
    try:
        sdk_mod = importlib.import_module("tqr.sdk")
        fn = getattr(sdk_mod, "canonical_merkle_root", None)
        if callable(fn):
            return str(fn(leaf_digests))
    except ImportError:
        pass
    return _fallback_merkle_root(leaf_digests)


compute_merkle_root = _binary_merkle_root


def verify_sealed_holdout(
    suite_id: str,
    cases: Sequence[Mapping[str, Any]],
    *,
    expected_sha256: str | None = None,
) -> dict[str, Any]:
    """Verify sealed holdout evaluation suite SHA-256 integrity and Merkle root."""
    clean_suite = str(suite_id).strip()
    if not clean_suite:
        raise ValueError("suite_id must be a non-empty string.")
    if not cases:
        raise ValueError("Holdout cases must contain at least one evaluation record.")

    normalized_cases = [dict(case) for case in cases]
    leaf_digests = [_sha256_str(_canonical_json(case)) for case in normalized_cases]
    merkle_root = _binary_merkle_root(leaf_digests)
    suite_payload = {
        "suite_id": clean_suite,
        "cases": normalized_cases,
    }
    computed_sha256 = _sha256_str(_canonical_json(suite_payload))

    if expected_sha256 is not None and expected_sha256.strip():
        expected_norm = expected_sha256.strip().lower()
        integrity_verified = hmac.compare_digest(computed_sha256, expected_norm)
    else:
        expected_norm = None
        integrity_verified = True

    result: dict[str, Any] = {
        "suite_id": clean_suite,
        "case_count": len(normalized_cases),
        "computed_sha256": computed_sha256,
        "merkle_root": merkle_root,
        "expected_sha256": expected_norm,
        "integrity_verified": integrity_verified,
        "tampered": not integrity_verified,
    }
    result["receipt_sha256"] = _sha256_str(_canonical_json(result))
    return result


def check_canary_drift(
    metric_name: str,
    baseline_mean: float,
    baseline_std: float,
    observed: float,
    *,
    z_threshold: float = 2.5,
    abs_threshold: float | None = None,
) -> dict[str, Any]:
    """Evaluate canary drift using z-score deviation and optional absolute threshold."""
    clean_metric = str(metric_name).strip()
    if not clean_metric:
        raise ValueError("metric_name must be a non-empty string.")

    mean_f = float(baseline_mean)
    std_f = float(baseline_std)
    obs_f = float(observed)
    z_lim = float(z_threshold)

    for label, value in (
        ("baseline_mean", mean_f),
        ("baseline_std", std_f),
        ("observed", obs_f),
        ("z_threshold", z_lim),
    ):
        if not math.isfinite(value):
            raise ValueError(f"{label} must be finite.")
    if std_f <= 0.0:
        raise ValueError("baseline_std must be strictly positive.")
    if z_lim <= 0.0:
        raise ValueError("z_threshold must be strictly positive.")

    abs_lim: float | None = None
    if abs_threshold is not None:
        abs_lim = float(abs_threshold)
        if not math.isfinite(abs_lim) or abs_lim <= 0.0:
            raise ValueError("abs_threshold must be positive and finite when set.")

    delta = obs_f - mean_f
    z_score = delta / std_f
    abs_z = abs(z_score)

    z_exceeded = abs_z >= z_lim
    abs_exceeded = abs_lim is not None and abs(delta) >= abs_lim
    drift_detected = z_exceeded or abs_exceeded

    if abs_z >= (z_lim * 1.5) or abs_exceeded:
        severity = "critical"
    elif z_exceeded:
        severity = "warning"
    else:
        severity = "nominal"

    result: dict[str, Any] = {
        "metric_name": clean_metric,
        "baseline_mean": round(mean_f, 6),
        "baseline_std": round(std_f, 6),
        "observed": round(obs_f, 6),
        "delta": round(delta, 6),
        "z_score": round(z_score, 6),
        "z_threshold": round(z_lim, 6),
        "abs_threshold": round(abs_lim, 6) if abs_lim is not None else None,
        "drift_detected": drift_detected,
        "severity": severity,
        "passed": not drift_detected,
    }
    result["receipt_sha256"] = _sha256_str(_canonical_json(result))
    return result


def evaluate_goodhart_and_risk_tier(
    *,
    author_id: str,
    verifier_id: str,
    proxy_score: float,
    holdout_score: float,
    autonomy_level: str = "assisted",
    affects_rights_or_safety: bool = False,
    irreversible_action: bool = False,
    prohibited_practice: bool = False,
    max_divergence: float = 0.15,
) -> dict[str, Any]:
    """Audit Goodhart proxy gaming, author != verifier separation, and AI risk tier."""
    clean_author = str(author_id).strip()
    clean_verifier = str(verifier_id).strip()
    if not clean_author or not clean_verifier:
        raise ValueError("Both author_id and verifier_id must be non-empty strings.")

    norm_autonomy = str(autonomy_level).strip().lower()
    if norm_autonomy not in _VALID_AUTONOMY_LEVELS:
        raise ValueError(
            f"autonomy_level must be one of {sorted(_VALID_AUTONOMY_LEVELS)}, got {autonomy_level!r}."
        )

    proxy_f = float(proxy_score)
    holdout_f = float(holdout_score)
    max_div_f = float(max_divergence)
    for label, val in (
        ("proxy_score", proxy_f),
        ("holdout_score", holdout_f),
        ("max_divergence", max_div_f),
    ):
        if not math.isfinite(val):
            raise ValueError(f"{label} must be finite.")
    if max_div_f < 0.0:
        raise ValueError("max_divergence must be non-negative.")

    separation_ok = clean_author.casefold() != clean_verifier.casefold()
    proxy_gap = round(proxy_f - holdout_f, 6)
    goodhart_gaming_detected = proxy_gap > max_div_f

    if prohibited_practice:
        risk_tier = "unacceptable"
    elif affects_rights_or_safety or (norm_autonomy == "autonomous" and irreversible_action):
        risk_tier = "high"
    elif norm_autonomy in {"semi_autonomous", "autonomous"} or irreversible_action:
        risk_tier = "limited"
    else:
        risk_tier = "minimal"

    findings: list[str] = []
    if not separation_ok:
        findings.append("Violation: author_id matches verifier_id (author != verifier broken).")
    if goodhart_gaming_detected:
        findings.append(
            f"Violation: Goodhart proxy gap ({proxy_gap}) exceeds ceiling ({max_div_f})."
        )
    if risk_tier == "unacceptable":
        findings.append("Violation: Prohibited practice classified as unacceptable risk tier.")

    requires_human_oversight = risk_tier in {"high", "unacceptable"}
    passed = separation_ok and (not goodhart_gaming_detected) and risk_tier != "unacceptable"

    result: dict[str, Any] = {
        "author_id": clean_author,
        "verifier_id": clean_verifier,
        "author_verifier_separated": separation_ok,
        "proxy_score": round(proxy_f, 6),
        "holdout_score": round(holdout_f, 6),
        "proxy_holdout_gap": proxy_gap,
        "max_divergence": round(max_div_f, 6),
        "goodhart_gaming_detected": goodhart_gaming_detected,
        "autonomy_level": norm_autonomy,
        "risk_tier": risk_tier,
        "requires_human_oversight": requires_human_oversight,
        "findings": findings,
        "passed": passed,
    }
    result["receipt_sha256"] = _sha256_str(_canonical_json(result))
    return result


def _handle_evals_audit(arguments: dict[str, Any]) -> dict[str, Any]:
    """Combine optional holdout SHA-256 verification and Goodhart/risk-tier audit."""
    output: dict[str, Any] = {"pack": PACK_NAME}
    all_passed = True

    if "cases" in arguments and arguments["cases"] is not None:
        cases = arguments["cases"]
        if not isinstance(cases, list):
            raise ValueError("'cases' must be a list of evaluation objects.")
        holdout = verify_sealed_holdout(
            str(arguments.get("suite_id", "default-holdout")),
            cases,
            expected_sha256=(
                str(arguments["expected_sha256"])
                if arguments.get("expected_sha256") is not None
                else None
            ),
        )
        output["holdout"] = holdout
        all_passed = all_passed and bool(holdout["integrity_verified"])

    if "author_id" in arguments or "verifier_id" in arguments:
        rubric = evaluate_goodhart_and_risk_tier(
            author_id=str(arguments.get("author_id", "")),
            verifier_id=str(arguments.get("verifier_id", "")),
            proxy_score=float(arguments.get("proxy_score", 0.0)),
            holdout_score=float(arguments.get("holdout_score", 0.0)),
            autonomy_level=str(arguments.get("autonomy_level", "assisted")),
            affects_rights_or_safety=bool(arguments.get("affects_rights_or_safety", False)),
            irreversible_action=bool(arguments.get("irreversible_action", False)),
            prohibited_practice=bool(arguments.get("prohibited_practice", False)),
            max_divergence=float(arguments.get("max_divergence", 0.15)),
        )
        output["governance"] = rubric
        all_passed = all_passed and bool(rubric["passed"])

    if "eval_trials" in arguments and isinstance(arguments["eval_trials"], Mapping):
        et = arguments["eval_trials"]
        k_res = compute_pass_power_k(int(et["n"]), int(et["c"]), int(et["k"]))
        output["pass_k"] = k_res
        all_passed = all_passed and not bool(k_res["consistent_wrong_detected"])

    if isinstance(arguments.get("baseline_cases"), list) and isinstance(arguments.get("candidate_cases"), list):
        reg_res = compare_case_level_regressions(arguments["baseline_cases"], arguments["candidate_cases"])
        output["case_regressions"] = reg_res
        all_passed = all_passed and bool(reg_res["passed"])

    if isinstance(arguments.get("rater_a"), list) and isinstance(arguments.get("rater_b"), list):
        kappa_res = compute_cohens_kappa(arguments["rater_a"], arguments["rater_b"])
        output["judge_calibration"] = kappa_res
        all_passed = all_passed and bool(kappa_res["calibrated"])

    if isinstance(arguments.get("rolling_scores"), list) and arguments["rolling_scores"]:
        roll_res = evaluate_rolling_trace_alert(
            [float(x) for x in arguments["rolling_scores"]],
            floor=float(arguments.get("rolling_floor", 0.80)),
            max_drop=float(arguments.get("rolling_max_drop", 0.10)),
            baseline_mean=(
                float(arguments["rolling_baseline_mean"])
                if arguments.get("rolling_baseline_mean") is not None
                else None
            ),
        )
        output["rolling_trace"] = roll_res
        all_passed = all_passed and bool(roll_res["passed"])

    if isinstance(arguments.get("failed_trace"), Mapping):
        output["regression_case"] = convert_failed_trace_to_eval_case(arguments["failed_trace"])

    if len(output) == 1:
        raise ValueError(
            "Provide holdout 'cases', 'author_id'+'verifier_id', 'eval_trials', "
            "'baseline_cases'+'candidate_cases', 'rater_a'+'rater_b', 'rolling_scores', or 'failed_trace'."
        )

    output["passed"] = all_passed
    return output


def _handle_evals_canary_check(arguments: dict[str, Any]) -> dict[str, Any]:
    """Execute canary z-score and threshold drift evaluation."""
    abs_raw = arguments.get("abs_threshold")
    canary = check_canary_drift(
        metric_name=str(arguments.get("metric_name", "canary_metric")),
        baseline_mean=float(arguments["baseline_mean"]),
        baseline_std=float(arguments["baseline_std"]),
        observed=float(arguments["observed"]),
        z_threshold=float(arguments.get("z_threshold", 2.5)),
        abs_threshold=float(abs_raw) if abs_raw is not None else None,
    )
    return {"pack": PACK_NAME, "canary": canary, "passed": canary["passed"]}


def _build_fastapi_router() -> Any | None:
    """Build the FastAPI APIRouter for /api/v1/packs/evals-governance/*."""
    try:
        from fastapi import APIRouter, HTTPException
    except ImportError:  # pragma: no cover - optional server extra
        return None

    router = APIRouter()

    @router.get("/status")
    def pack_status() -> dict[str, Any]:
        return {
            "status": "ok",
            "pack": PACK_NAME,
            "slug": PACK_SLUG,
            "version": PACK_VERSION,
            "protocol": PACK_PROTOCOL,
            "capabilities": [
                "sealed_holdout_sha256_verifier",
                "canary_zscore_drift_monitor",
                "goodhart_proxy_gaming_auditor",
                "ai_risk_tier_rubric",
            ],
            "endpoints": ["/status", "/verify", "/canary"],
        }

    @router.post("/verify")
    def verify_endpoint(payload: dict[str, Any]) -> dict[str, Any]:
        try:
            return _handle_evals_audit(payload)
        except (KeyError, ValueError, TypeError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    @router.post("/canary")
    def canary_endpoint(payload: dict[str, Any]) -> dict[str, Any]:
        try:
            return _handle_evals_canary_check(payload)
        except (KeyError, ValueError, TypeError) as exc:
            raise HTTPException(status_code=422, detail=str(exc)) from exc

    return router


def _emit_eval_cli(payload: dict[str, Any], *, as_json: bool) -> int:
    if as_json:
        sys.stdout.write(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    else:
        summary = ", ".join(
            f"{k}={v}" for k, v in payload.items() if not isinstance(v, (list, dict))
        )
        sys.stdout.write(f"[eval] {summary}\n")
    return 0


def _cmd_eval(args: Any) -> int:
    action = str(getattr(args, "eval_action", None) or "status")
    as_json = bool(getattr(args, "as_json", False))

    if action == "verify":
        suite_path = Path(str(getattr(args, "suite_file", ""))).expanduser()
        if not suite_path.is_file():
            _emit_eval_cli(
                {"integrity_verified": False, "error": f"Suite file not found: {suite_path}"},
                as_json=as_json,
            )
            return 1
        raw = json.loads(suite_path.read_text(encoding="utf-8"))
        if isinstance(raw, list):
            suite_id = suite_path.stem
            cases = raw
        elif isinstance(raw, dict):
            suite_id = str(raw.get("suite_id") or suite_path.stem)
            cases = raw.get("cases", [])
        else:
            _emit_eval_cli({"integrity_verified": False, "error": "Invalid JSON suite."}, as_json=as_json)
            return 1
        res = verify_sealed_holdout(
            suite_id,
            cases,
            expected_sha256=getattr(args, "expected_sha", None),
        )
        _emit_eval_cli(res, as_json=as_json)
        return 0 if bool(res["integrity_verified"]) else 1

    if action == "canary":
        res = check_canary_drift(
            metric_name=str(getattr(args, "metric", "canary_metric")),
            baseline_mean=float(getattr(args, "mean", 0.95)),
            baseline_std=float(getattr(args, "std", 0.01)),
            observed=float(getattr(args, "observed", 0.95)),
            z_threshold=float(getattr(args, "z_threshold", 2.5)),
            abs_threshold=getattr(args, "abs_threshold", None),
        )
        _emit_eval_cli(res, as_json=as_json)
        return 0 if bool(res["passed"]) else 1

    if action == "rubric":
        res = evaluate_goodhart_and_risk_tier(
            author_id=str(getattr(args, "author", "author")),
            verifier_id=str(getattr(args, "verifier", "verifier")),
            proxy_score=float(getattr(args, "proxy", 0.90)),
            holdout_score=float(getattr(args, "holdout", 0.88)),
            autonomy_level=str(getattr(args, "autonomy", "assisted")),
            max_divergence=float(getattr(args, "max_divergence", 0.15)),
        )
        _emit_eval_cli(res, as_json=as_json)
        return 0 if bool(res["passed"]) else 1

    if action == "vault-search":
        query = str(getattr(args, "query", ""))
        limit = int(getattr(args, "limit", 10))
        res = search_evals_vault(query, limit=limit)
        return _emit_eval_cli(res, as_json=as_json)

    status_payload: dict[str, Any] = {
        "status": "ok",
        "pack": PACK_NAME,
        "version": PACK_VERSION,
        "protocol": PACK_PROTOCOL,
        "tunnel_count": len(EVALS_GOVERNANCE_PALACE_TUNNELS),
        "source_index": "experiences",
    }
    return _emit_eval_cli(status_payload, as_json=as_json)


class EvalsGovernancePackPlugin:
    """HarnessPack v1.1 plugin for sealed holdouts, canary drift, and AI risk governance."""

    name = PACK_NAME
    version = PACK_VERSION
    tier = "public"
    pack_protocol = PACK_PROTOCOL
    private_quarantined = False
    allow_public_release = True

    @hookimpl
    def register_cli_commands(self, subparsers: Any) -> list[str]:
        """Attach the eval CLI subcommand (status, verify, canary, rubric, vault-search)."""
        p_ev = subparsers.add_parser(
            "eval",
            help="Run sealed holdout verification, canary z-score checks, and Goodhart rubrics.",
        )
        p_ev.add_argument("--json", action="store_true", dest="as_json")
        p_ev.set_defaults(func=_cmd_eval)
        ev_sub = p_ev.add_subparsers(dest="eval_action", required=False)

        p_st = ev_sub.add_parser("status", help="Display evals_governance pack status.")
        p_st.add_argument("--json", action="store_true", dest="as_json")
        p_st.set_defaults(func=_cmd_eval)

        p_ver = ev_sub.add_parser("verify", help="Verify a sealed JSON holdout suite.")
        p_ver.add_argument("suite_file", help="Path to JSON holdout suite.")
        p_ver.add_argument("--expected-sha", default=None)
        p_ver.add_argument("--json", action="store_true", dest="as_json")
        p_ver.set_defaults(func=_cmd_eval)

        p_can = ev_sub.add_parser("canary", help="Run canary z-score drift analysis.")
        p_can.add_argument("--metric", default="canary_metric")
        p_can.add_argument("--mean", type=float, required=True)
        p_can.add_argument("--std", type=float, required=True)
        p_can.add_argument("--observed", type=float, required=True)
        p_can.add_argument("--z-threshold", type=float, default=2.5)
        p_can.add_argument("--abs-threshold", type=float, default=None)
        p_can.add_argument("--json", action="store_true", dest="as_json")
        p_can.set_defaults(func=_cmd_eval)

        p_rub = ev_sub.add_parser("rubric", help="Audit Goodhart divergence and AI risk tier.")
        p_rub.add_argument("--author", required=True)
        p_rub.add_argument("--verifier", required=True)
        p_rub.add_argument("--proxy", type=float, required=True)
        p_rub.add_argument("--holdout", type=float, required=True)
        p_rub.add_argument(
            "--autonomy",
            default="assisted",
            choices=["assisted", "semi_autonomous", "autonomous"],
        )
        p_rub.add_argument("--max-divergence", type=float, default=0.15)
        p_rub.add_argument("--json", action="store_true", dest="as_json")
        p_rub.set_defaults(func=_cmd_eval)

        p_vs = ev_sub.add_parser("vault-search", help="Search the read-only experiences vault.")
        p_vs.add_argument("query", help="Search query text.")
        p_vs.add_argument("--limit", type=int, default=10)
        p_vs.add_argument("--json", action="store_true", dest="as_json")
        p_vs.set_defaults(func=_cmd_eval)

        return ["eval"]

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose evals_audit and evals_canary_check over JSON-RPC 2.0 MCP."""
        return [
            {
                "name": "evals_audit",
                "description": (
                    "Verify sealed holdout SHA-256/Merkle integrity and evaluate "
                    "Goodhart proxy gaming, author != verifier separation, and AI risk tier."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "suite_id": {"type": "string"},
                        "cases": {"type": "array", "items": {"type": "object"}},
                        "expected_sha256": {"type": "string"},
                        "author_id": {"type": "string"},
                        "verifier_id": {"type": "string"},
                        "proxy_score": {"type": "number"},
                        "holdout_score": {"type": "number"},
                        "autonomy_level": {
                            "type": "string",
                            "enum": ["assisted", "semi_autonomous", "autonomous"],
                        },
                        "affects_rights_or_safety": {"type": "boolean"},
                        "irreversible_action": {"type": "boolean"},
                        "prohibited_practice": {"type": "boolean"},
                        "max_divergence": {"type": "number"},
                        "eval_trials": {"type": "object"},
                        "baseline_cases": {"type": "array", "items": {"type": "object"}},
                        "candidate_cases": {"type": "array", "items": {"type": "object"}},
                        "rater_a": {"type": "array", "items": {"type": "string"}},
                        "rater_b": {"type": "array", "items": {"type": "string"}},
                        "rolling_scores": {"type": "array", "items": {"type": "number"}},
                        "rolling_floor": {"type": "number"},
                        "rolling_max_drop": {"type": "number"},
                        "rolling_baseline_mean": {"type": "number"},
                        "failed_trace": {"type": "object"},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_evals_audit,
                "source": PACK_NAME,
            },
            {
                "name": "evals_canary_check",
                "description": (
                    "Compute canary z-score and absolute threshold drift against a "
                    "recorded baseline mean and standard deviation."
                ),
                "inputSchema": {
                    "type": "object",
                    "required": ["metric_name", "baseline_mean", "baseline_std", "observed"],
                    "properties": {
                        "metric_name": {"type": "string"},
                        "baseline_mean": {"type": "number"},
                        "baseline_std": {"type": "number"},
                        "observed": {"type": "number"},
                        "z_threshold": {"type": "number"},
                        "abs_threshold": {"type": "number"},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_evals_canary_check,
                "source": PACK_NAME,
            },
        ]

    @hookimpl
    def register_fastapi_routers(self) -> list[Any]:
        """Mount /api/v1/packs/evals-governance/{status,verify,canary}."""
        router = _build_fastapi_router()
        if router is None:
            return []
        return [(PACK_SLUG, router)]

    @hookimpl
    def register_workbench_views(self) -> list[dict[str, Any]]:
        """Register Evals Governance Workbench UI tab descriptor."""
        return [
            {
                "id": "pack-evals-governance",
                "label": "Evals Governance",
                "route": "#view=pack-evals-governance",
                "endpoint": "/api/v1/packs/evals-governance/status",
                "pack": PACK_NAME,
                "description": (
                    "Sealed holdout SHA-256 verification, canary drift alerts, "
                    "Goodhart checks, and AI risk-tier governance."
                ),
            }
        ]

    @hookimpl
    def register_palace_wings(self) -> list[dict[str, Any]]:
        """Register the evals_governance Knowledge Palace wing and canonical 8-field tunnels."""
        return [
            {
                "id": PACK_NAME,
                "name": "Evals Governance Wing",
                "pack": PACK_NAME,
                "tier": "public",
                "halls": [
                    "evidentiary",
                    "verification_gate",
                    "mnemonic_index",
                    "algedonic_bypass",
                ],
                "tunnels": [dict(tunnel) for tunnel in EVALS_GOVERNANCE_PALACE_TUNNELS],
                "description": (
                    "Holdout integrity, canary drift statistics, Goodhart defenses, "
                    "and independent verifier separation."
                ),
            }
        ]

    @hookimpl
    def register_data_vaults(self) -> list[dict[str, Any]]:
        """Declare the isolated read-only evaluation receipts and experiences vault."""
        return [
            {
                "id": "evals-governance-vault",
                "vault_id": "evals-governance-vault",
                "pack": PACK_NAME,
                "tier": "public",
                "kind": "eval-receipts",
                "engine": "sqlite-fts5",
                "source_index": "experiences",
                "source_relpath": "var/state/experiences.db",
                "read_only": True,
                "storage_scope": "local-xdg-data",
                "relative_path": "vaults/evals_governance",
                "description": "Isolated read-only vault for evaluation receipts and experience lessons.",
            }
        ]

    @hookimpl
    def register_host_assets(self) -> dict[str, Any]:
        """Register bounded host IDE skills, governance rules, and workflows."""
        return {
            "pack": PACK_NAME,
            "protocol": PACK_PROTOCOL,
            "max_hook_chars": MAX_HOOK_CHARS,
            "skills": ["skills/evals-governance/SKILL.md"],
            "rules": ["rules/evals-governance.md"],
            "agents": [],
            "workflows": ["workflows/evals_governance_flow.yaml"],
            "hooks": [],
        }

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Register Open Factory Spec production line metadata."""
        return [
            {
                "id": "evals-governance-line",
                "line_id": "evals-governance-line",
                "name": "evals-governance-line",
                "pack": PACK_NAME,
                "factory_spec": "factory.yaml",
                "spec": "factory.yaml",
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
                "private_quarantined": False,
                "allow_public_release": True,
            }
        ]

    @hookimpl
    def register_workflows(self) -> list[dict[str, Any]]:
        """Register declarative evaluation-governance workflow formula."""
        return [
            {
                "id": "evals_governance_flow",
                "pack": PACK_NAME,
                "protocol": PACK_PROTOCOL,
                "spec": "workflows/evals_governance_flow.yaml",
            }
        ]


__all__ = [
    "EVALS_GOVERNANCE_PALACE_TUNNELS",
    "MAX_HOOK_CHARS",
    "PACK_NAME",
    "PACK_PROTOCOL",
    "PACK_SLUG",
    "PACK_VERSION",
    "EvalsGovernancePackPlugin",
    "check_canary_drift",
    "compute_merkle_root",
    "evaluate_goodhart_and_risk_tier",
    "search_evals_vault",
    "verify_sealed_holdout",
]
