"""Self-contained domain-agnostic harness-pack/v1 plugin for Software Factory operations.

Implements:
- 7-stage Open Factory Spec (ofs/v1) conveyor evaluator with AndonQuarantine & EvidenceBundle
- Fail-closed 4-surface egress-gate evaluator (allowlist, secrets, clean_room, docs_receipt)
- Local Forge organization/repository staging metadata validator
- Orbit deterministic artifact drift analyzer
- Generic Portfolio health scorer
- Generic Prototype catalog router
- Elastic Pod Bernstein-disjoint team DAG coordinator
- Five CLI subcommands: factory, forge, orbit, portfolio, prototypes
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import logging
import posixpath
import re
import sys
import tomllib
from collections import deque
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Any, TypeVar, cast

PACK_NAME = "software_factory"
PACK_SLUG = "software-factory"
PACK_VERSION = "2.6.0"
PACK_PROTOCOL = "harness-pack/v1.1"
MAX_HOOK_CHARS = 8000
_IMPL_ATTR = "_harness_pack_v1_impl"

OFS_CONVEYOR_STAGES: tuple[str, ...] = (
    "intake",
    "spec",
    "qloom-wave",
    "implement",
    "holdout-qa",
    "doc-publish",
    "release",
)

EGRESS_SURFACES: tuple[str, ...] = (
    "allowlist",
    "secrets",
    "clean_room",
    "docs_receipt",
)

_SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{1,63}$")
_QUERY_TOKEN_RE = re.compile(r"[^a-z0-9]+")
_LOGGER = logging.getLogger(__name__)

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


@dataclass(frozen=True, slots=True)
class AndonQuarantine:
    """Fail-closed stop-the-line quarantine signal emitted on conveyor or egress failure."""

    quarantined: bool
    stage: str
    reason: str
    blocked_surfaces: tuple[str, ...] = ()
    action: str = "HALT_AND_QUARANTINE"

    def to_dict(self) -> dict[str, Any]:
        """Serialize quarantine signal into JSON-safe fields."""
        return {
            "quarantined": self.quarantined,
            "stage": self.stage,
            "reason": self.reason,
            "blocked_surfaces": list(self.blocked_surfaces),
            "action": self.action,
        }


@dataclass(frozen=True, slots=True)
class EvidenceBundle:
    """Deterministic content-addressed verification receipt for conveyor or egress gates."""

    bundle_id: str
    target: str
    passed: bool
    stages_completed: tuple[str, ...]
    gates: dict[str, bool]
    sha256: str

    def to_dict(self) -> dict[str, Any]:
        """Serialize evidence bundle into a JSON-safe dictionary."""
        return {
            "bundle_id": self.bundle_id,
            "target": self.target,
            "passed": self.passed,
            "stages_completed": list(self.stages_completed),
            "gates": dict(self.gates),
            "sha256": self.sha256,
        }


SOFTWARE_FACTORY_PALACE_TUNNELS: tuple[dict[str, Any], ...] = (
    {
        "id": "tunnel_architect_editor_coding",
        "domain_a": "coding",
        "domain_b": "software_factory",
        "type": "peer_association",
        "hall": "methodological",
        "weight": 0.9,
        "bidirectional": True,
        "corpus_lending": ["quality", "experiences"],
        "boundary_object": "Architect-Editor Role Split & AST Refactoring Invariants",
        "description": "Connects Architect-Editor duality to Python refactoring playbooks",
        "node_a": "domains/coding/ccm/standards/architect_editor.md",
        "node_b": "domains/coding/python/README.md",
    },
    {
        "id": "tunnel_concurrency_sop_graph",
        "domain_a": "okf",
        "domain_b": "software_factory",
        "type": "governance_gate",
        "hall": "formal_isomorphism",
        "weight": 0.88,
        "bidirectional": True,
        "corpus_lending": ["quality", "experiences"],
        "boundary_object": "Bernstein Disjointness Matrix & SOP Execution DAG",
        "description": "Connects parallel concurrency safety to MetaGPT SOP role execution",
        "node_a": "okf/standards/parallel_execution.md",
        "node_b": "okf/standards/sop_graph.md",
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
        "description": "Enforces ISO/DORA/SRE quality release gates across the 7-stage software factory pipeline",
        "node_a": "domains/quality/standards/overview.md",
        "node_b": "domains/software_factory/ccm/README.md",
    },
    {
        "id": "tunnel_decision_software_factory_mcda_gate",
        "domain_a": "decision_making",
        "domain_b": "software_factory",
        "type": "operational_bridge",
        "hall": "methodological",
        "weight": 0.89,
        "bidirectional": True,
        "corpus_lending": ["quality"],
        "boundary_object": "Stage-3 Rationale/MCDA/Rostra Conveyor Gate",
        "description": "Embeds BWM/TOPSIS/VIKOR MCDA arbitration into Stage 3 of the Software Factory conveyor",
        "node_a": "domains/decision_making/ccm/standards/mcda_bwm_and_fire_filters_crucible.md",
        "node_b": "domains/software_factory/architecture/production_line_blueprint.md",
    },
    {
        "id": "tunnel_software_factory_commands_curated_cli",
        "domain_a": "software_factory",
        "domain_b": "commands",
        "type": "operational_bridge",
        "hall": "verification_gate",
        "weight": 0.89,
        "bidirectional": True,
        "corpus_lending": ["experiences"],
        "boundary_object": "Curated Deterministic CLI Register & Co-Occurrence Recovery",
        "description": "Ensures Software Factory build/test/release waves invoke only verified non-quarantined CLIs",
        "node_a": "domains/software_factory/cicd/ci_cd.md",
        "node_b": "domains/commands/ccm/catalog/commands_register.md",
    },
    {
        "id": "tunnel_software_factory_artifacts_sdd_specs",
        "domain_a": "software_factory",
        "domain_b": "artifacts",
        "type": "operational_bridge",
        "hall": "methodological",
        "weight": 0.91,
        "bidirectional": True,
        "corpus_lending": ["experiences"],
        "boundary_object": "Spec-Kit EARS Requirements & Epic Verification Ledgers",
        "description": "Links Software Factory production runs to durable SDD specs, plans, and completion ledgers",
        "node_a": "domains/software_factory/standards/overview.md",
        "node_b": "artifacts/README.md",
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
    {
        "id": "tunnel_software_factory_eloquence_spec_and_pr",
        "domain_a": "software_factory",
        "domain_b": "eloquence",
        "type": "operational_bridge",
        "hall": "methodological",
        "weight": 0.89,
        "bidirectional": True,
        "corpus_lending": ["eloquence", "quality"],
        "boundary_object": "EvidenceBundle Human Audit & 3-Part PR-Merge-Danger Prose",
        "description": "Routes EvidenceBundle summaries, SDD specs, and PR descriptions through Eloquence anti-slop and orthography gates",
        "node_a": "domains/software_factory/ccm/README.md",
        "node_b": "domains/eloquence/ccm/README.md",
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
        "description": "Grounds factory HoldoutOracles, mutation killers, post-deploy causal canaries, and ddmin failure isolation in scientific epistemology",
        "node_a": "domains/software_factory/architecture/dou_64134_35_principles_and_cross_industry_matrix.md",
        "node_b": "domains/science/ccm/README.md",
    },
    {
        "id": "tunnel_software_factory_okf_git_cortex_fleet_memory",
        "domain_a": "software_factory",
        "domain_b": "okf",
        "type": "operational_bridge",
        "hall": "methodological",
        "weight": 0.90,
        "bidirectional": True,
        "corpus_lending": ["experiences", "quality"],
        "boundary_object": "Git-Cortex Readiness & Fleet/Formula/Pool/Order Memory",
        "description": "Connects Git-Cortex readiness and Forge conveyor workspaces to local Fleet/Formula/Pool/Order memory vaults",
        "node_a": "domains/software_factory/specs/git-cortex-v1-1-0-git3-readiness-spec.md",
        "node_b": "domains/okf/ccm/README.md",
    },
)


def _pack_root() -> Path:
    return Path(__file__).resolve().parents[2]


def search_factory_vault(
    query: str,
    *,
    index_id: str = "factory_work_orders",
    limit: int = 10,
    legacy_root: Path | None = None,
    config: Any | None = None,
    registry: Any | None = None,
) -> dict[str, Any]:
    """Query mounted read-only factory_work_orders or skill_mesh vaults via VaultMountService."""
    status = "unavailable"
    error_msg: str | None = None
    try:
        vaults_mod = importlib.import_module("tqr.vaults.service")
    except (ImportError, ModuleNotFoundError) as exc:
        vaults_mod = None
        error_msg = f"VaultMountService unavailable: {exc}"

    if vaults_mod is not None:
        service_cls = getattr(vaults_mod, "VaultMountService", None)
        if service_cls is not None:
            try:
                service = service_cls(config=config, registry=registry, legacy_root=legacy_root)
                result = service.search_index(index_id, query, limit=max(1, int(limit)))
                if isinstance(result, Mapping):
                    return dict(result)
                status = "error"
                error_msg = "VaultMountService.search_index returned non-mapping result."
            except Exception as exc:
                _LOGGER.warning("VaultMountService search failed for %s: %s", index_id, exc)
                status = "error"
                error_msg = str(exc)

    fallback: dict[str, Any] = {
        "index_id": index_id,
        "query": query,
        "mounted": False,
        "read_only": True,
        "status": status,
        "hit_count": 0,
        "hits": [],
    }
    if error_msg is not None:
        fallback["error"] = error_msg
    return fallback


def _digest_dict(payload: dict[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, ensure_ascii=True, separators=(",", ":")).encode(
        "utf-8"
    )
    return hashlib.sha256(encoded).hexdigest()


def _normalize_rel_path(raw: str) -> PurePosixPath | None:
    cleaned = raw.strip().replace("\\", "/")
    if not cleaned:
        return None
    norm = posixpath.normpath(cleaned)
    return PurePosixPath(norm)


def _paths_overlap(path_a: str, path_b: str) -> bool:
    """Return True when two paths are equal or one is a parent directory ancestor of the other."""
    pa = _normalize_rel_path(path_a)
    pb = _normalize_rel_path(path_b)
    if pa is None or pb is None:
        return False
    if pa == pb:
        return True
    return pa in pb.parents or pb in pa.parents


def _find_path_overlaps(set_a: frozenset[str], set_b: frozenset[str]) -> list[str]:
    """Return deterministic overlap descriptors for exact or parent-child path collisions."""
    overlaps: set[str] = set()
    for pa in sorted(set_a):
        for pb in sorted(set_b):
            if _paths_overlap(pa, pb):
                overlaps.add(pa if pa == pb else f"{pa}<->{pb}")
    return sorted(overlaps)


def _resolve_target_repo_dir(target: str, repo_path: str | None = None) -> Path | None:
    """Resolve an explicit repo_path or named pack directory cleanly on disk."""
    if repo_path is not None and repo_path.strip():
        cand = Path(repo_path).expanduser().resolve()
        return cand if cand.is_dir() else None

    clean_target = target.strip()
    if not clean_target:
        return None
    direct = Path(clean_target).expanduser()
    if direct.is_dir():
        return direct.resolve()

    own_root = _pack_root()
    if clean_target in {PACK_NAME, PACK_SLUG, "packs-public-fleet"}:
        return own_root

    packs_root = own_root.parents[1]
    for tier_dir in ("public", "batteries", "private"):
        cand = packs_root / tier_dir / clean_target
        if cand.is_dir():
            return cand.resolve()
    return None


def _extract_yaml_workers(workers_raw: Any) -> list[dict[str, Any]]:
    workers: list[dict[str, Any]] = []
    if not isinstance(workers_raw, list):
        return workers
    for item in workers_raw:
        if not isinstance(item, dict):
            continue
        wid = str(item.get("id", "")).strip()
        ws = item.get("write_set", [])
        if wid and isinstance(ws, list):
            workers.append({"task_id": wid, "write_set": [str(x) for x in ws]})
    return workers


def _parse_yaml_with_pyyaml(yaml_text: str) -> dict[str, Any] | None:
    try:
        yaml_mod = importlib.import_module("yaml")
    except (ImportError, ModuleNotFoundError):
        return None
    yaml_error = getattr(yaml_mod, "YAMLError", ValueError)
    yaml_err_types: tuple[type[BaseException], ...] = (
        (yaml_error, ValueError, TypeError) if isinstance(yaml_error, type) else (ValueError, TypeError)
    )
    try:
        loaded = yaml_mod.safe_load(yaml_text)
    except yaml_err_types as exc:
        _LOGGER.debug("PyYAML parse fallback triggered: %s", exc)
        return None
    if not isinstance(loaded, dict):
        return None
    meta = loaded.get("metadata")
    meta_dict = meta if isinstance(meta, dict) else {}
    stages_raw = loaded.get("stages", [])
    scorers_raw = loaded.get("scorers", [])
    return {
        "api_version": str(loaded.get("apiVersion", "")),
        "kind": str(loaded.get("kind", "")),
        "private_quarantined": meta_dict.get("private_quarantined", loaded.get("private_quarantined")),
        "allow_public_release": meta_dict.get("allow_public_release", loaded.get("allow_public_release")),
        "workers": _extract_yaml_workers(loaded.get("workers", [])),
        "stages_count": len(stages_raw) if isinstance(stages_raw, list) else 0,
        "scorers_count": len(scorers_raw) if isinstance(scorers_raw, list) else 0,
    }


def _parse_bool_yaml_field(stripped: str, prefix: str) -> bool | None:
    if not stripped.startswith(prefix):
        return None
    val = stripped.split(":", 1)[1].strip().lower()
    if val in {"true", "false"}:
        return val == "true"
    return None


def _parse_yaml_stdlib(yaml_text: str) -> dict[str, Any]:
    state: dict[str, Any] = {
        "api_version": "",
        "kind": "",
        "private_quarantined": None,
        "allow_public_release": None,
        "workers": [],
        "stages_count": 0,
        "scorers_count": 0,
    }
    section = ""
    current_worker: dict[str, Any] | None = None
    in_write_set = False

    for raw_line in yaml_text.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))
        if indent == 0:
            in_write_set = False
            current_worker = None
            section = _handle_yaml_root_line(stripped, state)
            continue
        if section == "metadata":
            pq = _parse_bool_yaml_field(stripped, "private_quarantined:")
            apr = _parse_bool_yaml_field(stripped, "allow_public_release:")
            if pq is not None:
                state["private_quarantined"] = pq
            elif apr is not None:
                state["allow_public_release"] = apr
        elif section == "workers":
            current_worker, in_write_set = _handle_yaml_worker_line(
                stripped, state["workers"], current_worker, in_write_set
            )
        elif section == "stages" and stripped.startswith("- id:"):
            state["stages_count"] += 1
        elif section == "scorers" and stripped.startswith("- id:"):
            state["scorers_count"] += 1
    return state


def _handle_yaml_root_line(stripped: str, state: dict[str, Any]) -> str:
    if stripped.startswith("apiVersion:"):
        state["api_version"] = stripped.split(":", 1)[1].strip().strip("\"'")
        return ""
    if stripped.startswith("kind:"):
        state["kind"] = stripped.split(":", 1)[1].strip().strip("\"'")
        return ""
    if stripped.endswith(":"):
        return stripped[:-1].strip()
    return ""


def _handle_yaml_worker_line(
    stripped: str,
    workers_list: list[dict[str, Any]],
    current_worker: dict[str, Any] | None,
    in_write_set: bool,
) -> tuple[dict[str, Any] | None, bool]:
    if stripped.startswith("- id:"):
        wid = stripped.split(":", 1)[1].strip().strip("\"'")
        worker = {"task_id": wid, "write_set": []}
        workers_list.append(worker)
        return worker, False
    if stripped.startswith("write_set:"):
        return current_worker, True
    if in_write_set and stripped.startswith("- ") and current_worker is not None:
        current_worker["write_set"].append(stripped[2:].strip().strip("\"'"))
        return current_worker, True
    if ":" in stripped:
        return current_worker, False
    return current_worker, in_write_set


def _parse_factory_yaml_summary(yaml_text: str) -> dict[str, Any]:
    """Extract ofs/v1 metadata, workers, stages, and scorers from factory.yaml (PyYAML or stdlib)."""
    parsed = _parse_yaml_with_pyyaml(yaml_text)
    if parsed is not None:
        return parsed
    return _parse_yaml_stdlib(yaml_text)


def _read_pack_toml_state(pack_toml_path: Path) -> tuple[bool, bool | None, bool | None]:
    if not pack_toml_path.is_file() or pack_toml_path.is_symlink():
        return False, None, None
    try:
        pdoc = tomllib.loads(pack_toml_path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return False, None, None
    tbl = pdoc.get("pack") if isinstance(pdoc.get("pack"), dict) else pdoc
    if not isinstance(tbl, dict):
        return False, None, None
    has_proto = bool(tbl.get("pack_protocol") or tbl.get("protocol"))
    pack_ok = bool(tbl.get("name") and tbl.get("version") and tbl.get("tier") and has_proto)
    tier_val = str(tbl.get("tier", "")).strip().lower()
    pack_pq: bool | None = tbl["private_quarantined"] if isinstance(tbl.get("private_quarantined"), bool) else None
    pack_apr: bool | None = tbl["allow_public_release"] if isinstance(tbl.get("allow_public_release"), bool) else None
    if tier_val == "private":
        pack_pq = True
        pack_apr = False
    return pack_ok, pack_pq, pack_apr


def _read_factory_yaml_state(factory_path: Path) -> tuple[dict[str, Any], bool, bool]:
    if not factory_path.is_file() or factory_path.is_symlink():
        return {}, False, False
    try:
        summary = _parse_factory_yaml_summary(factory_path.read_text(encoding="utf-8"))
    except OSError:
        return {}, False, False
    spec_ok = (
        summary.get("api_version") == "ofs/v1"
        and summary.get("kind") == "SoftwareFactory"
        and int(summary.get("stages_count", 0)) >= 1
        and int(summary.get("scorers_count", 0)) >= 1
    )
    workers = summary.get("workers", [])
    workers_disjoint = bool(coordinate_elastic_pod(workers).get("valid", False)) if isinstance(workers, list) and workers else False
    return summary, spec_ok, workers_disjoint


def _read_allowlist_ok(allowlist_path: Path) -> bool:
    if not allowlist_path.is_file() or allowlist_path.is_symlink():
        return False
    try:
        adoc = tomllib.loads(allowlist_path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError):
        return False
    section = adoc.get("allowlist", adoc)
    paths = section.get("paths", []) if isinstance(section, dict) else []
    return isinstance(paths, list) and len(paths) > 0


def _read_receipt_state(receipt_path: Path) -> tuple[bool, dict[str, Any], bool, bool]:
    if not receipt_path.is_file() or receipt_path.is_symlink():
        return False, {}, False, False
    try:
        rdoc = json.loads(receipt_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, ValueError):
        return False, {}, False, False
    if not isinstance(rdoc, dict):
        return False, {}, False, False
    score = rdoc.get("eloquence_score")
    score_ok = isinstance(score, (int, float)) and not isinstance(score, bool) and float(score) >= 80.0
    verdict_ok = str(rdoc.get("rostra_verdict", "")).strip().upper() == "PASS"
    receipt_ok = rdoc.get("passed") is True and verdict_ok and score_ok
    layers_raw = rdoc.get("layers", {})
    receipt_layers = layers_raw if isinstance(layers_raw, dict) else {}
    return receipt_ok, receipt_layers, rdoc.get("zero_secrets") is True, rdoc.get("zero_cyrillic") is True


def _compute_egress_flags(
    repo_dir: Path,
    pack_pq: bool | None,
    pack_apr: bool | None,
    factory_summary: dict[str, Any],
    allowlist_ok: bool,
    receipt_ok: bool,
    receipt_layers: dict[str, Any],
    zero_secrets: bool,
    zero_cyrillic: bool,
) -> dict[str, bool]:
    private_quarantined = bool(pack_pq is True or factory_summary.get("private_quarantined") is True)
    fac_apr = factory_summary.get("allow_public_release")
    allow_public_release = bool(
        not private_quarantined and pack_apr is True and (fac_apr is True or not factory_summary)
    )
    has_raw_env = any(
        p.is_file() and p.name.endswith(".env") and not p.name.endswith(".env.example")
        for p in repo_dir.iterdir()
    )
    docs_receipt_ok = bool(receipt_ok and receipt_layers.get("rostra_eloquence") is True)
    secrets_ok = bool(
        receipt_ok and receipt_layers.get("secrets_entropy") is True and zero_secrets and not has_raw_env
    )
    clean_room_ok = bool(
        receipt_ok
        and receipt_layers.get("clean_room") is True
        and receipt_layers.get("private_and_cyrillic") is True
        and zero_cyrillic
        and not private_quarantined
    )
    release_ok = bool(
        allowlist_ok
        and secrets_ok
        and clean_room_ok
        and docs_receipt_ok
        and allow_public_release
        and not private_quarantined
        and receipt_layers.get("allowlist") is True
    )
    return {
        "allowlist_ok": allowlist_ok,
        "secrets_ok": secrets_ok,
        "clean_room_ok": clean_room_ok,
        "docs_receipt_ok": docs_receipt_ok,
        "private_quarantined": private_quarantined,
        "allow_public_release": allow_public_release,
        "release_ok": release_ok,
    }


def _read_pack_and_receipt_state(
    repo_dir: Path,
    *,
    manifest_override: Path | None = None,
) -> dict[str, Any]:
    """Read real pack.toml, factory.yaml, PUBLISH_ALLOWLIST.toml, and PUBLISH_RECEIPT.json."""
    factory_path = manifest_override if manifest_override is not None else (repo_dir / "factory.yaml")
    pack_ok, pack_pq, pack_apr = _read_pack_toml_state(repo_dir / "pack.toml")
    factory_summary, spec_ok, workers_disjoint = _read_factory_yaml_state(factory_path)
    allowlist_ok = _read_allowlist_ok(repo_dir / "PUBLISH_ALLOWLIST.toml")
    receipt_ok, receipt_layers, zero_secrets, zero_cyrillic = _read_receipt_state(
        repo_dir / "PUBLISH_RECEIPT.json"
    )
    flags = _compute_egress_flags(
        repo_dir,
        pack_pq,
        pack_apr,
        factory_summary,
        allowlist_ok,
        receipt_ok,
        receipt_layers,
        zero_secrets,
        zero_cyrillic,
    )
    src_dir = repo_dir / "src"
    tests_dir = repo_dir / "tests"
    return {
        "stages": {
            "intake": pack_ok,
            "spec": spec_ok,
            "qloom-wave": workers_disjoint,
            "implement": src_dir.is_dir() and any(src_dir.rglob("*.py")),
            "holdout-qa": tests_dir.is_dir() and any(tests_dir.glob("test_*.py")),
            "doc-publish": flags["docs_receipt_ok"],
            "release": flags["release_ok"],
        },
        "allowlist_ok": flags["allowlist_ok"],
        "secrets_ok": flags["secrets_ok"],
        "clean_room_ok": flags["clean_room_ok"],
        "docs_receipt_ok": flags["docs_receipt_ok"],
        "private_quarantined": flags["private_quarantined"],
        "allow_public_release": flags["allow_public_release"],
    }


def evaluate_conveyor_from_manifest(
    target: str = PACK_NAME,
    *,
    repo_path: str | None = None,
    manifest_path: str | None = None,
) -> dict[str, Any]:
    """Evaluate all 7 ofs/v1 conveyor stages from real manifest and receipt files (fail-closed)."""
    manifest_override: Path | None = None
    repo_dir: Path | None = None

    if manifest_path is not None and manifest_path.strip():
        cand_manifest = Path(manifest_path).expanduser().resolve()
        if cand_manifest.is_file():
            manifest_override = cand_manifest
            repo_dir = cand_manifest.parent
    else:
        repo_dir = _resolve_target_repo_dir(target, repo_path=repo_path)

    if repo_dir is None:
        failed_stages = dict.fromkeys(OFS_CONVEYOR_STAGES, False)
        result = evaluate_conveyor(failed_stages, target=target)
        result["manifest_evaluated"] = True
        result["evaluated_from"] = None
        return result

    state = _read_pack_and_receipt_state(repo_dir, manifest_override=manifest_override)
    result = evaluate_conveyor(state["stages"], target=target)
    result["manifest_evaluated"] = True
    result["evaluated_from"] = str(repo_dir)
    return result


def evaluate_egress_from_repo(
    target: str = PACK_NAME,
    *,
    repo_path: str | None = None,
) -> dict[str, Any]:
    """Evaluate the fail-closed 4-surface egress gate from real repo manifests and receipts."""
    repo_dir = _resolve_target_repo_dir(target, repo_path=repo_path)
    if repo_dir is None:
        result = evaluate_egress_gate(
            allowlist_ok=False,
            secrets_ok=False,
            clean_room_ok=False,
            docs_receipt_ok=False,
            target=target,
            allow_public_release=False,
            private_quarantined=False,
        )
        result["manifest_evaluated"] = True
        result["evaluated_from"] = None
        return result

    state = _read_pack_and_receipt_state(repo_dir)
    result = evaluate_egress_gate(
        allowlist_ok=bool(state["allowlist_ok"]),
        secrets_ok=bool(state["secrets_ok"]),
        clean_room_ok=bool(state["clean_room_ok"]),
        docs_receipt_ok=bool(state["docs_receipt_ok"]),
        target=target,
        allow_public_release=bool(state["allow_public_release"]),
        private_quarantined=bool(state["private_quarantined"]),
    )
    result["manifest_evaluated"] = True
    result["evaluated_from"] = str(repo_dir)
    return result


def evaluate_conveyor(
    stages_status: dict[str, bool] | None = None,
    *,
    target: str = PACK_NAME,
    repo_path: str | None = None,
    manifest_path: str | None = None,
) -> dict[str, Any]:
    """Evaluate all 7 ofs/v1 conveyor stages fail-closed and emit EvidenceBundle."""
    if stages_status is None:
        return evaluate_conveyor_from_manifest(
            target=target,
            repo_path=repo_path,
            manifest_path=manifest_path,
        )

    status_map: dict[str, bool] = {
        stage: bool(stages_status.get(stage, False))
        for stage in OFS_CONVEYOR_STAGES
    }

    completed: list[str] = []
    failed_stage: str | None = None
    for stage in OFS_CONVEYOR_STAGES:
        if status_map[stage]:
            completed.append(stage)
        else:
            failed_stage = stage
            break

    passed = failed_stage is None
    if failed_stage is not None:
        andon = AndonQuarantine(
            quarantined=True,
            stage=failed_stage,
            reason=f"Conveyor halted fail-closed at stage '{failed_stage}'.",
            blocked_surfaces=(failed_stage,),
            action="HALT_AND_QUARANTINE",
        )
    else:
        andon = AndonQuarantine(
            quarantined=False,
            stage="release",
            reason="All 7 ofs/v1 conveyor stages passed.",
            blocked_surfaces=(),
            action="PROCEED",
        )

    bundle_body: dict[str, Any] = {
        "target": target,
        "passed": passed,
        "stages_completed": completed,
        "gates": status_map,
    }
    sha = _digest_dict(bundle_body)
    bundle = EvidenceBundle(
        bundle_id=f"evb-{sha[:12]}",
        target=target,
        passed=passed,
        stages_completed=tuple(completed),
        gates=status_map,
        sha256=sha,
    )

    return {
        "ofs_version": "ofs/v1",
        "target": target,
        "stages_total": len(OFS_CONVEYOR_STAGES),
        "stages_order": list(OFS_CONVEYOR_STAGES),
        "passed": passed,
        "halted_at_stage": failed_stage,
        "andon_quarantine": andon.to_dict(),
        "evidence_bundle": bundle.to_dict(),
    }


def evaluate_egress_gate(
    *,
    allowlist_ok: bool = False,
    secrets_ok: bool = False,
    clean_room_ok: bool = False,
    docs_receipt_ok: bool = False,
    target: str = "public-pack",
    allow_public_release: bool = False,
    private_quarantined: bool = False,
) -> dict[str, Any]:
    """Evaluate the fail-closed 4-surface egress gate with quarantine enforcement."""
    surfaces: dict[str, bool] = {
        "allowlist": bool(allowlist_ok),
        "secrets": bool(secrets_ok),
        "clean_room": bool(clean_room_ok),
        "docs_receipt": bool(docs_receipt_ok),
    }
    failed_surfaces = [name for name in EGRESS_SURFACES if not surfaces[name]]
    policy_blocked = bool(private_quarantined) or (not bool(allow_public_release))
    if policy_blocked:
        failed_surfaces.append("quarantine_policy")

    passed = len(failed_surfaces) == 0
    decision = "ALLOW_EGRESS" if passed else "DENY_EGRESS"

    if passed:
        andon = AndonQuarantine(
            quarantined=False,
            stage="egress-gate",
            reason="All 4 egress surfaces verified and public release permitted.",
            blocked_surfaces=(),
            action="PROCEED",
        )
    else:
        reason = (
            "Private quarantine lock prohibits external release."
            if policy_blocked
            else f"Fail-closed egress denial on surfaces: {', '.join(failed_surfaces)}."
        )
        andon = AndonQuarantine(
            quarantined=True,
            stage="egress-gate",
            reason=reason,
            blocked_surfaces=tuple(failed_surfaces),
            action="HALT_AND_QUARANTINE",
        )

    gates_map = {**surfaces, "policy_cleared": not policy_blocked}
    sha = _digest_dict({"target": target, "decision": decision, "gates": gates_map})
    bundle = EvidenceBundle(
        bundle_id=f"egr-{sha[:12]}",
        target=target,
        passed=passed,
        stages_completed=tuple(s for s in EGRESS_SURFACES if surfaces[s]),
        gates=gates_map,
        sha256=sha,
    )

    return {
        "target": target,
        "passed": passed,
        "decision": decision,
        "surfaces": surfaces,
        "failed_surfaces": failed_surfaces,
        "private_quarantined": bool(private_quarantined),
        "allow_public_release": bool(allow_public_release),
        "andon_quarantine": andon.to_dict(),
        "evidence_bundle": bundle.to_dict(),
    }


def validate_forge_stage(
    org_slug: str,
    repo_name: str,
    *,
    visibility: str = "public",
    default_branch: str = "main",
    has_factory_yaml: bool = True,
    has_pack_toml: bool = True,
    allow_public_release: bool = True,
) -> dict[str, Any]:
    """Validate local Forge organization and repository staging metadata."""
    errors: list[str] = []
    if not _SLUG_RE.fullmatch(org_slug):
        errors.append(f"Invalid org_slug {org_slug!r}: must match {_SLUG_RE.pattern}.")
    if not _SLUG_RE.fullmatch(repo_name):
        errors.append(f"Invalid repo_name {repo_name!r}: must match {_SLUG_RE.pattern}.")
    if visibility not in {"public", "private"}:
        errors.append(f"Invalid visibility {visibility!r}: expected 'public' or 'private'.")
    if not default_branch.strip():
        errors.append("default_branch must be a non-empty branch name.")
    if not has_factory_yaml:
        errors.append("Missing required repo-native factory.yaml manifest.")
    if not has_pack_toml:
        errors.append("Missing required pack.toml manifest.")
    if visibility == "public" and not allow_public_release:
        errors.append("Quarantine violation: public visibility requires allow_public_release=true.")

    return {
        "valid": len(errors) == 0,
        "org_slug": org_slug,
        "repo_name": repo_name,
        "visibility": visibility,
        "default_branch": default_branch,
        "has_factory_yaml": has_factory_yaml,
        "has_pack_toml": has_pack_toml,
        "allow_public_release": allow_public_release,
        "errors": errors,
    }


def analyze_orbit_drift(
    expected_hashes: dict[str, str],
    actual_hashes: dict[str, str],
) -> dict[str, Any]:
    """Compare expected and actual artifact SHA-256 digests to detect Orbit drift."""
    matched: list[str] = []
    drifted: list[str] = []
    missing: list[str] = []
    extra: list[str] = []

    for key in sorted(expected_hashes):
        if key not in actual_hashes:
            missing.append(key)
        elif actual_hashes[key] == expected_hashes[key]:
            matched.append(key)
        else:
            drifted.append(key)

    for key in sorted(actual_hashes):
        if key not in expected_hashes:
            extra.append(key)

    drift_count = len(drifted) + len(missing) + len(extra)
    return {
        "in_sync": drift_count == 0,
        "drift_count": drift_count,
        "matched": matched,
        "drifted": drifted,
        "missing": missing,
        "extra": extra,
    }


def score_portfolio_health(repos: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute generic portfolio health scores across domain-agnostic repository records."""
    if not repos:
        return {
            "total_repos": 0,
            "healthy_count": 0,
            "mean_score": 0.0,
            "grade": "EMPTY",
            "at_risk_repos": [],
            "scores": [],
        }

    scored: list[dict[str, Any]] = []
    at_risk: list[str] = []
    total_score = 0.0

    for item in repos:
        name = str(item.get("name", "unnamed-repo"))
        score = 0.0
        if bool(item.get("tests_passed", False)):
            score += 30.0
        if bool(item.get("lint_clean", False)):
            score += 20.0
        if bool(item.get("types_clean", False)):
            score += 20.0
        if bool(item.get("audit_passed", False)):
            score += 20.0
        docs_score = float(item.get("docs_score", 0.0))
        if docs_score >= 80.0:
            score += 10.0

        healthy = score >= 80.0
        if not healthy:
            at_risk.append(name)
        total_score += score
        scored.append({"name": name, "score": round(score, 2), "healthy": healthy})

    mean_score = total_score / len(repos)
    if mean_score >= 90.0 and not at_risk:
        grade = "A"
    elif mean_score >= 80.0:
        grade = "B"
    elif mean_score >= 60.0:
        grade = "C"
    else:
        grade = "D"

    return {
        "total_repos": len(repos),
        "healthy_count": len(repos) - len(at_risk),
        "mean_score": round(mean_score, 2),
        "grade": grade,
        "at_risk_repos": at_risk,
        "scores": scored,
    }


def route_prototype_catalog(
    catalog: list[dict[str, Any]],
    *,
    query: str = "",
    category: str | None = None,
) -> dict[str, Any]:
    """Filter and rank generic prototype catalog entries deterministically."""
    tokens = [tok for tok in _QUERY_TOKEN_RE.split(query.lower()) if tok]
    cat_filter = category.strip().lower() if category else None

    ranked: list[tuple[int, str, dict[str, Any]]] = []
    for entry in catalog:
        entry_id = str(entry.get("id", ""))
        entry_cat = str(entry.get("category", "")).lower()
        if cat_filter and entry_cat != cat_filter:
            continue

        haystack = " ".join(
            [
                entry_id,
                str(entry.get("title", "")),
                entry_cat,
                " ".join(str(t) for t in entry.get("tags", [])),
                str(entry.get("description", "")),
            ]
        ).lower()

        score = 0
        if tokens:
            score = sum(1 for tok in tokens if tok in haystack)
            if score == 0:
                continue
        else:
            score = 1
        ranked.append((score, entry_id, dict(entry)))

    ranked.sort(key=lambda item: (-item[0], item[1]))
    matches = [
        {"id": eid, "score": sc, "category": str(data.get("category", "")), "title": str(data.get("title", eid))}
        for sc, eid, data in ranked
    ]
    return {
        "query": query,
        "category": category,
        "catalog_size": len(catalog),
        "match_count": len(matches),
        "matches": matches,
    }


def _index_pod_tasks(tasks: list[dict[str, Any]]) -> tuple[dict[str, dict[str, Any]], list[str]]:
    task_map: dict[str, dict[str, Any]] = {}
    errors: list[str] = []
    for raw in tasks:
        tid = str(raw.get("task_id") or raw.get("id") or "").strip()
        if not tid:
            errors.append("Task missing non-empty task_id.")
            continue
        if tid in task_map:
            errors.append(f"Duplicate task_id {tid!r}.")
            continue
        task_map[tid] = {
            "task_id": tid,
            "depends_on": [str(d) for d in raw.get("depends_on", [])],
            "read_set": frozenset(str(r) for r in raw.get("read_set", [])),
            "write_set": frozenset(str(w) for w in raw.get("write_set", [])),
        }
    return task_map, errors


def _topo_sort_waves(
    task_map: dict[str, dict[str, Any]],
    errors: list[str],
) -> tuple[list[list[str]], bool]:
    in_degree: dict[str, int] = dict.fromkeys(task_map, 0)
    dependents: dict[str, list[str]] = {tid: [] for tid in task_map}
    for tid, data in task_map.items():
        for dep in data["depends_on"]:
            if dep not in task_map:
                errors.append(f"Task {tid!r} depends on unknown task {dep!r}.")
                continue
            dependents[dep].append(tid)
            in_degree[tid] += 1

    queue: deque[str] = deque(sorted(tid for tid, deg in in_degree.items() if deg == 0))
    waves: list[list[str]] = []
    visited = 0
    while queue:
        wave = sorted(queue)
        queue.clear()
        waves.append(wave)
        next_ready: list[str] = []
        for tid in wave:
            visited += 1
            for child in dependents[tid]:
                in_degree[child] -= 1
                if in_degree[child] == 0:
                    next_ready.append(child)
        queue.extend(sorted(next_ready))

    dag_acyclic = visited == len(task_map)
    if not dag_acyclic:
        errors.append("Cycle detected in Elastic Pod task graph.")
    return waves, dag_acyclic


def _detect_wave_conflicts(
    waves: list[list[str]],
    task_map: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    conflicts: list[dict[str, Any]] = []
    for wave_idx, wave in enumerate(waves, start=1):
        for i in range(len(wave)):
            for j in range(i + 1, len(wave)):
                a = task_map[wave[i]]
                b = task_map[wave[j]]
                ww = _find_path_overlaps(a["write_set"], b["write_set"])
                rw = _find_path_overlaps(a["read_set"], b["write_set"])
                wr = _find_path_overlaps(a["write_set"], b["read_set"])
                if ww or rw or wr:
                    conflicts.append(
                        {
                            "wave": wave_idx,
                            "task_a": a["task_id"],
                            "task_b": b["task_id"],
                            "write_write": ww,
                            "read_write": rw,
                            "write_read": wr,
                        }
                    )
    return conflicts


def coordinate_elastic_pod(tasks: list[dict[str, Any]]) -> dict[str, Any]:
    """Schedule Elastic Pod tasks into Kahn topological waves with Bernstein write-set checks."""
    if not tasks:
        return {
            "valid": True,
            "dag_acyclic": True,
            "bernstein_disjoint": True,
            "waves": [],
            "conflicts": [],
            "errors": [],
        }

    task_map, errors = _index_pod_tasks(tasks)
    waves, dag_acyclic = _topo_sort_waves(task_map, errors)
    conflicts = _detect_wave_conflicts(waves, task_map)
    bernstein_disjoint = len(conflicts) == 0
    return {
        "valid": dag_acyclic and bernstein_disjoint and len(errors) == 0,
        "dag_acyclic": dag_acyclic,
        "bernstein_disjoint": bernstein_disjoint,
        "waves": waves,
        "conflicts": conflicts,
        "errors": errors,
    }


def _emit_cli(payload: dict[str, Any], *, as_json: bool) -> int:
    if as_json:
        sys.stdout.write(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    else:
        summary = ", ".join(f"{k}={v}" for k, v in payload.items() if not isinstance(v, (list, dict)))
        sys.stdout.write(f"[software_factory] {summary}\n")
    return 0


def _handle_factory_status(args: argparse.Namespace) -> int:
    payload = evaluate_conveyor(target=getattr(args, "target", "packs-public-fleet"))
    return _emit_cli(payload, as_json=bool(getattr(args, "json", False)))


def _handle_factory_check(args: argparse.Namespace) -> int:
    res = evaluate_egress_gate(
        allowlist_ok=not bool(getattr(args, "fail_allowlist", False)),
        secrets_ok=not bool(getattr(args, "fail_secrets", False)),
        clean_room_ok=not bool(getattr(args, "fail_clean_room", False)),
        docs_receipt_ok=not bool(getattr(args, "fail_docs", False)),
        target=str(getattr(args, "target", "packs-public-fleet")),
        allow_public_release=not bool(getattr(args, "private_quarantined", False)),
        private_quarantined=bool(getattr(args, "private_quarantined", False)),
    )
    _emit_cli(res, as_json=bool(getattr(args, "json", False)))
    return 0 if res["passed"] else 1


def _handle_forge_status(args: argparse.Namespace) -> int:
    payload: dict[str, Any] = {
        "command": "forge",
        "mode": "domain-agnostic-staging",
        "orgs": ["tqr-core", "tqr-packs-public", "tqr-packs-private"],
        "default_branch": "main",
        "status": "ready",
    }
    return _emit_cli(payload, as_json=bool(getattr(args, "json", False)))


def _handle_forge_check(args: argparse.Namespace) -> int:
    res = validate_forge_stage(
        org_slug=str(getattr(args, "org", "tqr-packs-public")),
        repo_name=str(getattr(args, "repo", "software_factory")),
        visibility=str(getattr(args, "visibility", "public")),
        default_branch=str(getattr(args, "branch", "main")),
        has_factory_yaml=not bool(getattr(args, "missing_factory", False)),
        has_pack_toml=not bool(getattr(args, "missing_pack_toml", False)),
        allow_public_release=not bool(getattr(args, "private_quarantined", False)),
    )
    _emit_cli(res, as_json=bool(getattr(args, "json", False)))
    return 0 if res["valid"] else 1


def _handle_orbit_status(args: argparse.Namespace) -> int:
    payload: dict[str, Any] = {
        "command": "orbit",
        "drift_policy": "zero-drift-required",
        "status": "in_sync",
    }
    return _emit_cli(payload, as_json=bool(getattr(args, "json", False)))


def _handle_orbit_check(args: argparse.Namespace) -> int:
    expected = str(getattr(args, "expected_sha", "a" * 64))
    actual = str(getattr(args, "actual_sha", expected))
    res = analyze_orbit_drift({"artifact": expected}, {"artifact": actual})
    _emit_cli(res, as_json=bool(getattr(args, "json", False)))
    return 0 if res["in_sync"] else 1


def _handle_portfolio_status(args: argparse.Namespace) -> int:
    sample = [
        {
            "name": "generic-pack-a",
            "tests_passed": True,
            "lint_clean": True,
            "types_clean": True,
            "audit_passed": True,
            "docs_score": 88.0,
        }
    ]
    res = score_portfolio_health(sample)
    return _emit_cli(res, as_json=bool(getattr(args, "json", False)))


def _handle_portfolio_check(args: argparse.Namespace) -> int:
    record = {
        "name": str(getattr(args, "repo", "generic-pack")),
        "tests_passed": not bool(getattr(args, "fail_tests", False)),
        "lint_clean": True,
        "types_clean": True,
        "audit_passed": True,
        "docs_score": float(getattr(args, "docs_score", 85.0)),
    }
    res = score_portfolio_health([record])
    _emit_cli(res, as_json=bool(getattr(args, "json", False)))
    return 0 if len(res["at_risk_repos"]) == 0 else 1


def _handle_factory_vault_search(args: argparse.Namespace) -> int:
    query = str(getattr(args, "query", ""))
    index_id = str(getattr(args, "index", "factory_work_orders"))
    limit = int(getattr(args, "limit", 10))
    res = search_factory_vault(query, index_id=index_id, limit=limit)
    return _emit_cli(res, as_json=bool(getattr(args, "json", False)))


def _tool_factory_conveyor_status(arguments: dict[str, Any]) -> dict[str, Any]:
    raw_stages = arguments.get("stages_status")
    target = str(arguments.get("target", PACK_NAME))
    repo_path_raw = arguments.get("repo_path")
    manifest_path_raw = arguments.get("manifest_path")
    repo_path = str(repo_path_raw) if isinstance(repo_path_raw, str) else None
    manifest_path = str(manifest_path_raw) if isinstance(manifest_path_raw, str) else None
    if isinstance(raw_stages, dict):
        return evaluate_conveyor(dict(raw_stages), target=target)
    return evaluate_conveyor_from_manifest(
        target=target,
        repo_path=repo_path,
        manifest_path=manifest_path,
    )


def _tool_forge_stage_check(arguments: dict[str, Any]) -> dict[str, Any]:
    return validate_forge_stage(
        org_slug=str(arguments.get("org_slug", "tqr-packs-public")),
        repo_name=str(arguments.get("repo_name", "software_factory")),
        visibility=str(arguments.get("visibility", "public")),
        default_branch=str(arguments.get("default_branch", "main")),
        has_factory_yaml=bool(arguments.get("has_factory_yaml", True)),
        has_pack_toml=bool(arguments.get("has_pack_toml", True)),
        allow_public_release=bool(arguments.get("allow_public_release", True)),
    )


def _tool_factory_egress_gate(arguments: dict[str, Any]) -> dict[str, Any]:
    explicit_surface_keys = ("allowlist_ok", "secrets_ok", "clean_room_ok", "docs_receipt_ok")
    target = str(arguments.get("target", PACK_NAME))
    repo_path_raw = arguments.get("repo_path")
    repo_path = str(repo_path_raw) if isinstance(repo_path_raw, str) else None
    if repo_path is not None or not any(k in arguments for k in explicit_surface_keys):
        return evaluate_egress_from_repo(target=target, repo_path=repo_path)
    return evaluate_egress_gate(
        allowlist_ok=bool(arguments.get("allowlist_ok", False)),
        secrets_ok=bool(arguments.get("secrets_ok", False)),
        clean_room_ok=bool(arguments.get("clean_room_ok", False)),
        docs_receipt_ok=bool(arguments.get("docs_receipt_ok", False)),
        target=target,
        allow_public_release=bool(arguments.get("allow_public_release", False)),
        private_quarantined=bool(arguments.get("private_quarantined", False)),
    )


def _tool_factory_pod_check(arguments: dict[str, Any]) -> dict[str, Any]:
    raw_tasks = arguments.get("tasks", [])
    tasks = [dict(t) for t in raw_tasks if isinstance(t, dict)] if isinstance(raw_tasks, list) else []
    return coordinate_elastic_pod(tasks)


def _kanban_create_card(db: Any, arguments: dict[str, Any]) -> dict[str, Any]:
    card = db.create_kanban_card(
        str(arguments.get("title") or "Untitled card"),
        column=str(arguments.get("column") or "backlog"),
        repo_slug=str(arguments.get("repo_slug") or ""),
        priority=str(arguments.get("priority") or "P2"),
        owner=str(arguments.get("owner") or ""),
        wip_exempt=bool(arguments.get("wip_exempt", False)),
    )
    return {"status": "ok", "action": "create_card", "card": card.to_dict(), "metrics": db.compute_littles_law_metrics()}


def _kanban_move_card(db: Any, arguments: dict[str, Any]) -> dict[str, Any]:
    card = db.move_kanban_card(
        str(arguments.get("card_id") or ""),
        str(arguments.get("target_column") or "in_progress"),
        enforce_wip=bool(arguments.get("enforce_wip", True)),
    )
    return {"status": "ok", "action": "move_card", "card": card.to_dict(), "metrics": db.compute_littles_law_metrics()}


def _kanban_delete_card(db: Any, arguments: dict[str, Any]) -> dict[str, Any]:
    deleted = db.delete_kanban_card(str(arguments.get("card_id") or ""))
    return {"status": "ok", "action": "delete_card", "deleted": deleted}


def _kanban_list_cards(db: Any, arguments: dict[str, Any]) -> dict[str, Any]:
    cards = db.list_kanban_cards(column=arguments.get("column"), repo_slug=arguments.get("repo_slug"))
    return {
        "status": "ok",
        "action": "list_cards",
        "total": len(cards),
        "cards": [c.to_dict() for c in cards],
        "metrics": db.compute_littles_law_metrics(),
    }


def _kanban_create_issue(db: Any, arguments: dict[str, Any]) -> dict[str, Any]:
    iss = db.create_issue(
        str(arguments.get("repo_slug") or "software_factory"),
        str(arguments.get("title") or "Untitled issue"),
        body=str(arguments.get("body") or ""),
        kind=str(arguments.get("kind") or "feature"),
        priority=str(arguments.get("priority") or "P2"),
    )
    return {"status": "ok", "action": "create_issue", "issue": iss.to_dict()}


def _kanban_list_issues(db: Any, arguments: dict[str, Any]) -> dict[str, Any]:
    issues = db.list_issues(repo_slug=arguments.get("repo_slug"), status=arguments.get("status"))
    return {"status": "ok", "action": "list_issues", "total": len(issues), "issues": [i.to_dict() for i in issues]}


def _kanban_ast_delta(arguments: dict[str, Any]) -> dict[str, Any]:
    from .ast_and_formal import extract_diff_ast_deltas

    res = extract_diff_ast_deltas(
        str(arguments.get("rel_path") or "src/mod.py"),
        arguments.get("old_source"),
        arguments.get("new_source"),
        str(arguments.get("patch_text") or ""),
    )
    return {"status": "ok", "action": "ast_delta", **res}


def _kanban_classify_intent(arguments: dict[str, Any]) -> dict[str, Any]:
    from .ast_and_formal import classify_file_intent

    return {"status": "ok", "action": "classify_intent", "semantic_group": classify_file_intent(str(arguments.get("rel_path") or ""))}


def _kanban_race_check(_arguments: dict[str, Any]) -> dict[str, Any]:
    from .ast_and_formal import run_demo_race_check

    return {"status": "ok", "action": "race_check", **run_demo_race_check()}


def _kanban_register_workspace(arguments: dict[str, Any]) -> dict[str, Any]:
    from .forge_crm import validate_workspace_target

    raw_target = arguments.get("target")
    payload: Mapping[str, Any] = raw_target if isinstance(raw_target, Mapping) else arguments
    res = validate_workspace_target(payload)
    return {
        "status": "ok" if res["valid"] else "error",
        "action": "register_workspace",
        **res,
    }


def _kanban_verify_conveyor_fsm(arguments: dict[str, Any]) -> dict[str, Any]:
    from .forge_crm import verify_conveyor_fsm_statefuzz

    res = verify_conveyor_fsm_statefuzz(force_fallback=bool(arguments.get("force_fallback", False)))
    return {
        "status": "ok" if res["valid"] else "error",
        "action": "verify_conveyor_fsm",
        **res,
    }


def _kanban_event_storming_validate(arguments: dict[str, Any]) -> dict[str, Any]:
    from .event_storming import validate_event_storming_board

    raw_board = arguments.get("board")
    board: Mapping[str, Any] = raw_board if isinstance(raw_board, Mapping) else arguments
    res = validate_event_storming_board(board)
    return {
        "status": "ok" if res["valid"] else "error",
        "action": "event_storming_validate",
        **res,
    }


def _kanban_event_storming_facilitator(arguments: dict[str, Any]) -> dict[str, Any]:
    from .event_storming import evaluate_facilitator_autonomy_trigger

    raw_sess = arguments.get("session")
    sess: Mapping[str, Any] = raw_sess if isinstance(raw_sess, Mapping) else arguments
    res = evaluate_facilitator_autonomy_trigger(sess)
    return {"status": "ok", "action": "event_storming_facilitator", **res}


_KANBAN_PURE_HANDLERS: dict[str, Callable[[dict[str, Any]], dict[str, Any]]] = {
    "ast_delta": _kanban_ast_delta,
    "classify_intent": _kanban_classify_intent,
    "race_check": _kanban_race_check,
    "register_workspace": _kanban_register_workspace,
    "verify_conveyor_fsm": _kanban_verify_conveyor_fsm,
    "event_storming_validate": _kanban_event_storming_validate,
    "event_storming_facilitator": _kanban_event_storming_facilitator,
}

_KANBAN_DB_HANDLERS: dict[str, Callable[[Any, dict[str, Any]], dict[str, Any]]] = {
    "create_card": _kanban_create_card,
    "move_card": _kanban_move_card,
    "delete_card": _kanban_delete_card,
    "list_cards": _kanban_list_cards,
    "create_issue": _kanban_create_issue,
    "list_issues": _kanban_list_issues,
}


def _tool_sf_forge_kanban(arguments: dict[str, Any]) -> dict[str, Any]:
    from .forge_crm import ForgeDatabase

    action = str(arguments.get("action") or "metrics").strip().lower()
    pure_handler = _KANBAN_PURE_HANDLERS.get(action)
    if pure_handler is not None:
        return pure_handler(arguments)
    db = ForgeDatabase(db_path=arguments.get("db_path"))
    db_handler = _KANBAN_DB_HANDLERS.get(action)
    if db_handler is not None:
        return db_handler(db, arguments)
    return {"status": "ok", "action": "metrics", "metrics": db.compute_littles_law_metrics()}


class SoftwareFactoryPackPlugin:
    """HarnessPack v1 plugin exposing domain-agnostic factory, forge, orbit, portfolio, and prototypes."""

    name = PACK_NAME
    version = PACK_VERSION
    pack_protocol = PACK_PROTOCOL
    tier = "public"
    private_quarantined = False
    allow_public_release = True

    @hookimpl
    def register_cli_commands(self, subparsers: Any) -> list[str]:
        """Attach the four domain-agnostic factory CLI subcommands (factory, forge, orbit, portfolio)."""
        # 1. factory
        p_fac = subparsers.add_parser("factory", help="Evaluate ofs/v1 conveyor and egress gates.")
        p_fac.add_argument("--json", action="store_true")
        p_fac.set_defaults(func=_handle_factory_status)
        fac_sub = p_fac.add_subparsers(dest="factory_action")
        p_fac_st = fac_sub.add_parser("status", help="Inspect 7-stage ofs/v1 conveyor status.")
        p_fac_st.add_argument("--target", default="packs-public-fleet")
        p_fac_st.add_argument("--json", action="store_true")
        p_fac_st.set_defaults(func=_handle_factory_status)
        p_fac_chk = fac_sub.add_parser("check", help="Evaluate fail-closed 4-surface egress gate.")
        p_fac_chk.add_argument("--target", default="packs-public-fleet")
        p_fac_chk.add_argument("--private-quarantined", action="store_true")
        p_fac_chk.add_argument("--fail-allowlist", action="store_true")
        p_fac_chk.add_argument("--fail-secrets", action="store_true")
        p_fac_chk.add_argument("--fail-clean-room", action="store_true")
        p_fac_chk.add_argument("--fail-docs", action="store_true")
        p_fac_chk.add_argument("--json", action="store_true")
        p_fac_chk.set_defaults(func=_handle_factory_check)
        p_fac_vs = fac_sub.add_parser("vault-search", help="Query read-only factory vaults.")
        p_fac_vs.add_argument("query", help="Search query text.")
        p_fac_vs.add_argument(
            "--index",
            default="factory_work_orders",
            choices=["factory_work_orders", "skill_mesh", "factory_quarantine"],
        )
        p_fac_vs.add_argument("--limit", type=int, default=10)
        p_fac_vs.add_argument("--json", action="store_true")
        p_fac_vs.set_defaults(func=_handle_factory_vault_search)
        p_fac_race = fac_sub.add_parser("race-check", help="Run formal interleaving race check demo.")
        p_fac_race.add_argument("--json", action="store_true")
        p_fac_race.set_defaults(func=lambda a: _emit_cli(_tool_sf_forge_kanban({"action": "race_check"}), as_json=bool(getattr(a, "json", False))))
        p_fac_fsm = fac_sub.add_parser("fsm-check", help="Verify ofs/v1 and Forge Release Conveyor FSMs.")
        p_fac_fsm.add_argument("--json", action="store_true")
        p_fac_fsm.set_defaults(
            func=lambda a: _emit_cli(
                _tool_sf_forge_kanban({"action": "verify_conveyor_fsm"}),
                as_json=bool(getattr(a, "json", False)),
            )
        )

        # 2. forge
        p_forge = subparsers.add_parser("forge", help="Validate local Forge staging metadata.")
        p_forge.add_argument("--json", action="store_true")
        p_forge.set_defaults(func=_handle_forge_status)
        forge_sub = p_forge.add_subparsers(dest="forge_action")
        p_forge_st = forge_sub.add_parser("status", help="Inspect Forge staging topology.")
        p_forge_st.add_argument("--json", action="store_true")
        p_forge_st.set_defaults(func=_handle_forge_status)
        p_forge_chk = forge_sub.add_parser("check", help="Validate Forge org and repo metadata.")
        p_forge_chk.add_argument("--org", default="tqr-packs-public")
        p_forge_chk.add_argument("--repo", default="software_factory")
        p_forge_chk.add_argument("--visibility", default="public")
        p_forge_chk.add_argument("--branch", default="main")
        p_forge_chk.add_argument("--missing-factory", action="store_true")
        p_forge_chk.add_argument("--missing-pack-toml", action="store_true")
        p_forge_chk.add_argument("--private-quarantined", action="store_true")
        p_forge_chk.add_argument("--json", action="store_true")
        p_forge_chk.set_defaults(func=_handle_forge_check)
        p_forge_kb = forge_sub.add_parser("kanban", help="Inspect Forge Kanban metrics and cards.")
        p_forge_kb.add_argument("--db-path", default=None)
        p_forge_kb.add_argument("--json", action="store_true")
        p_forge_kb.set_defaults(func=lambda a: _emit_cli(_tool_sf_forge_kanban({"action": "list_cards", "db_path": getattr(a, "db_path", None)}), as_json=bool(getattr(a, "json", False))))

        # 3. orbit
        p_orbit = subparsers.add_parser("orbit", help="Analyze deterministic artifact drift.")
        p_orbit.add_argument("--json", action="store_true")
        p_orbit.set_defaults(func=_handle_orbit_status)
        orbit_sub = p_orbit.add_subparsers(dest="orbit_action")
        p_orbit_st = orbit_sub.add_parser("status", help="Inspect Orbit drift policy status.")
        p_orbit_st.add_argument("--json", action="store_true")
        p_orbit_st.set_defaults(func=_handle_orbit_status)
        p_orbit_chk = orbit_sub.add_parser("check", help="Compare expected vs actual digests.")
        p_orbit_chk.add_argument("--expected-sha", default="a" * 64)
        p_orbit_chk.add_argument("--actual-sha", default=None)
        p_orbit_chk.add_argument("--json", action="store_true")
        p_orbit_chk.set_defaults(func=_handle_orbit_check)

        # 4. portfolio
        p_port = subparsers.add_parser("portfolio", help="Score generic repository portfolio health.")
        p_port.add_argument("--json", action="store_true")
        p_port.set_defaults(func=_handle_portfolio_status)
        port_sub = p_port.add_subparsers(dest="portfolio_action")
        p_port_st = port_sub.add_parser("status", help="Inspect generic portfolio health status.")
        p_port_st.add_argument("--json", action="store_true")
        p_port_st.set_defaults(func=_handle_portfolio_status)
        p_port_chk = port_sub.add_parser("check", help="Score a repository health record.")
        p_port_chk.add_argument("--repo", default="generic-pack")
        p_port_chk.add_argument("--docs-score", type=float, default=85.0)
        p_port_chk.add_argument("--fail-tests", action="store_true")
        p_port_chk.add_argument("--json", action="store_true")
        p_port_chk.set_defaults(func=_handle_portfolio_check)

        return ["factory", "forge", "orbit", "portfolio"]

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose factory_conveyor_status, forge_stage_check, factory_egress_gate, and factory_pod_check MCP tools."""
        return [
            {
                "name": "factory_conveyor_status",
                "description": "Evaluate 7-stage ofs/v1 conveyor status from manifests or stages_status.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "target": {"type": "string"},
                        "repo_path": {"type": "string"},
                        "manifest_path": {"type": "string"},
                        "stages_status": {"type": "object"},
                    },
                    "additionalProperties": False,
                },
                "handler": _tool_factory_conveyor_status,
                "source": PACK_NAME,
            },
            {
                "name": "forge_stage_check",
                "description": "Validate local Forge organization and repository staging metadata.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "org_slug": {"type": "string"},
                        "repo_name": {"type": "string"},
                        "visibility": {"type": "string", "enum": ["public", "private"]},
                        "default_branch": {"type": "string"},
                        "has_factory_yaml": {"type": "boolean"},
                        "has_pack_toml": {"type": "boolean"},
                        "allow_public_release": {"type": "boolean"},
                    },
                    "additionalProperties": False,
                },
                "handler": _tool_forge_stage_check,
                "source": PACK_NAME,
            },
            {
                "name": "factory_egress_gate",
                "description": "Run the fail-closed 4-surface egress gate on repo manifests or booleans.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "target": {"type": "string"},
                        "repo_path": {"type": "string"},
                        "allowlist_ok": {"type": "boolean"},
                        "secrets_ok": {"type": "boolean"},
                        "clean_room_ok": {"type": "boolean"},
                        "docs_receipt_ok": {"type": "boolean"},
                        "allow_public_release": {"type": "boolean"},
                        "private_quarantined": {"type": "boolean"},
                    },
                    "additionalProperties": False,
                },
                "handler": _tool_factory_egress_gate,
                "source": PACK_NAME,
            },
            {
                "name": "factory_pod_check",
                "description": "Schedule Elastic Pod tasks into Kahn waves and verify Bernstein disjointness.",
                "inputSchema": {
                    "type": "object",
                    "required": ["tasks"],
                    "properties": {
                        "tasks": {
                            "type": "array",
                            "items": {"type": "object"},
                        },
                    },
                    "additionalProperties": False,
                },
                "handler": _tool_factory_pod_check,
                "source": PACK_NAME,
            },
            {
                "name": "sf_forge_kanban",
                "description": "Manage Forge Kanban, workspaces, AST deltas, race checks, and conveyor FSM.",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "action": {"type": "string"},
                        "db_path": {"type": "string"},
                        "card_id": {"type": "string"},
                        "title": {"type": "string"},
                        "column": {"type": "string"},
                        "target_column": {"type": "string"},
                        "repo_slug": {"type": "string"},
                        "priority": {"type": "string"},
                    },
                    "additionalProperties": True,
                },
                "handler": _tool_sf_forge_kanban,
                "source": PACK_NAME,
            },
        ]

    @hookimpl
    def register_fastapi_routers(self) -> list[tuple[str, Any]]:
        """Return FastAPI router mounted under /api/v1/packs/software-factory/*."""
        if _FASTAPI_ROUTER_CLS is None:
            return []

        router: Any = _FASTAPI_ROUTER_CLS()

        def factory_status() -> dict[str, Any]:
            return {
                "pack": PACK_NAME,
                "slug": PACK_SLUG,
                "version": PACK_VERSION,
                "protocol": PACK_PROTOCOL,
                "status": "ok",
                "ofs_version": "ofs/v1",
                "stages": list(OFS_CONVEYOR_STAGES),
                "egress_surfaces": list(EGRESS_SURFACES),
                "cli_commands": ["factory", "forge", "orbit", "portfolio"],
                "hardcoded_private_lines": 0,
            }

        def factory_conveyor_get(
            target: str = PACK_NAME,
            repo_path: str | None = None,
            manifest_path: str | None = None,
        ) -> dict[str, Any]:
            return evaluate_conveyor_from_manifest(
                target=target,
                repo_path=repo_path,
                manifest_path=manifest_path,
            )

        def factory_conveyor_post(payload: dict[str, Any]) -> dict[str, Any]:
            return _tool_factory_conveyor_status(payload)

        def factory_egress_get(
            target: str = PACK_NAME,
            repo_path: str | None = None,
        ) -> dict[str, Any]:
            return evaluate_egress_from_repo(target=target, repo_path=repo_path)

        def factory_egress_post(payload: dict[str, Any]) -> dict[str, Any]:
            return _tool_factory_egress_gate(payload)

        def factory_pod_check_post(payload: dict[str, Any]) -> Any:
            return _tool_factory_pod_check(payload)

        def forge_kanban_get(column: str | None = None, repo_slug: str | None = None, db_path: str | None = None) -> Any:
            return _tool_sf_forge_kanban({"action": "list_cards", "column": column, "repo_slug": repo_slug, "db_path": db_path})

        def forge_kanban_create(payload: dict[str, Any]) -> Any:
            return _tool_sf_forge_kanban({**payload, "action": "create_card"})

        def forge_kanban_move(card_id: str, payload: dict[str, Any]) -> Any:
            return _tool_sf_forge_kanban({**payload, "action": "move_card", "card_id": card_id})

        def forge_kanban_delete(card_id: str, db_path: str | None = None) -> Any:
            return _tool_sf_forge_kanban({"action": "delete_card", "card_id": card_id, "db_path": db_path})

        def forge_issues_get(repo_slug: str | None = None, status: str | None = None, db_path: str | None = None) -> Any:
            return _tool_sf_forge_kanban({"action": "list_issues", "repo_slug": repo_slug, "status": status, "db_path": db_path})

        def forge_issues_create(payload: dict[str, Any]) -> Any:
            return _tool_sf_forge_kanban({**payload, "action": "create_issue"})

        def forge_formal_race_check() -> Any:
            return _tool_sf_forge_kanban({"action": "race_check"})

        def forge_workspaces_validate(payload: dict[str, Any]) -> Any:
            return _tool_sf_forge_kanban({**payload, "action": "register_workspace"})

        def forge_conveyor_fsm_get() -> Any:
            return _tool_sf_forge_kanban({"action": "verify_conveyor_fsm"})

        def event_storming_validate_post(payload: dict[str, Any]) -> Any:
            return _tool_sf_forge_kanban({**payload, "action": "event_storming_validate"})

        router.add_api_route("/status", factory_status, methods=["GET"], response_model=None)
        router.add_api_route("/event-storming/validate", event_storming_validate_post, methods=["POST"], response_model=None)
        router.add_api_route("/conveyor", factory_conveyor_get, methods=["GET"], response_model=None)
        router.add_api_route("/conveyor", factory_conveyor_post, methods=["POST"], response_model=None)
        router.add_api_route("/conveyor/fsm", forge_conveyor_fsm_get, methods=["GET"], response_model=None)
        router.add_api_route("/egress", factory_egress_get, methods=["GET"], response_model=None)
        router.add_api_route("/egress", factory_egress_post, methods=["POST"], response_model=None)
        router.add_api_route("/pod-check", factory_pod_check_post, methods=["POST"], response_model=None)
        router.add_api_route("/workspaces/validate", forge_workspaces_validate, methods=["POST"], response_model=None)
        router.add_api_route("/kanban", forge_kanban_get, methods=["GET"], response_model=None)
        router.add_api_route("/kanban/cards", forge_kanban_create, methods=["POST"], response_model=None)
        router.add_api_route("/kanban/cards/{card_id}/move", forge_kanban_move, methods=["POST"], response_model=None)
        router.add_api_route("/kanban/cards/{card_id}", forge_kanban_delete, methods=["DELETE"], response_model=None)
        router.add_api_route("/issues", forge_issues_get, methods=["GET"], response_model=None)
        router.add_api_route("/issues", forge_issues_create, methods=["POST"], response_model=None)
        router.add_api_route("/formal/race-check", forge_formal_race_check, methods=["GET"], response_model=None)

        return [("software-factory", router)]

    @hookimpl
    def register_workbench_views(self) -> list[dict[str, Any]]:
        """Register the Software Factory Workbench tab."""
        return [
            {
                "id": "pack-software-factory",
                "label": "Software Factory",
                "route": "#view=pack-software-factory",
                "endpoint": "/api/v1/packs/software-factory/status",
                "pack": PACK_NAME,
                "description": "Domain-agnostic 7-stage ofs/v1 conveyor, 4-surface egress gate, Forge, Orbit, and Elastic Pod DAG.",
            }
        ]

    @hookimpl
    def register_palace_wings(self) -> list[dict[str, Any]]:
        """Register the dynamic Software Factory wing and canonical 8-field tunnels."""
        return [
            {
                "id": "software_factory",
                "name": "Software Factory Wing",
                "pack": PACK_NAME,
                "tier": "public",
                "halls": [
                    "methodological",
                    "evidentiary",
                    "formal_isomorphism",
                    "verification_gate",
                    "algedonic_bypass",
                ],
                "tunnels": [dict(tunnel) for tunnel in SOFTWARE_FACTORY_PALACE_TUNNELS],
                "description": "Open Factory Spec conveyors, fail-closed egress gates, Orbit drift, and Bernstein pod scheduling.",
            }
        ]

    @hookimpl
    def register_host_assets(self) -> dict[str, Any]:
        """Declare pack host skills, rules, and workflows within the 8000-char ceiling."""
        return {
            "pack": PACK_NAME,
            "protocol": PACK_PROTOCOL,
            "max_hook_chars": MAX_HOOK_CHARS,
            "skills": ["skills/software-factory/SKILL.md"],
            "rules": ["rules/software-factory-governance.md"],
            "agents": [],
            "workflows": [
                "workflows/software_factory_flow.yaml",
                "workflows/software_factory_pipeline.qloom",
            ],
            "hooks": [],
        }

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Declare the generic packs-public-fleet Open Factory Spec line."""
        return [
            {
                "id": "packs-public-fleet",
                "line_id": "packs-public-fleet",
                "name": "packs-public-fleet",
                "pack": PACK_NAME,
                "ofs_version": "ofs/v1",
                "archetype": "harness-pack-public",
                "mode": "fleet",
                "stages": list(OFS_CONVEYOR_STAGES),
                "allow_public_release": True,
                "private_quarantined": False,
                "factory_spec": "factory.yaml",
                "spec": "factory.yaml",
                "workflow_formulas": ["software_factory_pack_conveyor"],
            }
        ]

    @hookimpl
    def register_workflows(self) -> list[dict[str, Any]]:
        """Declare the disambiguated software_factory_pack_conveyor workflow formula."""
        return [
            {
                "id": "software_factory_pack_conveyor",
                "pack": PACK_NAME,
                "protocol": PACK_PROTOCOL,
                "spec": "workflows/software_factory_flow.yaml",
                "stages": list(OFS_CONVEYOR_STAGES),
            }
        ]

    @hookimpl
    def register_skill_chains(self) -> list[dict[str, Any]]:
        """Declare internal statefuzz and public release dossier skill chains."""
        return [
            {
                "chain_id": "forge-conveyor-statefuzz-internal",
                "pack": PACK_NAME,
                "modality": "usual",
                "skills": [
                    "software-factory",
                    "apex-architect",
                    "bssn-sdd-architect",
                ],
                "terminal_skill": "bssn-sdd-architect",
                "trigger_keywords": ["statefuzz", "conveyor", "fsm", "workspace"],
                "eloquence_gate": False,
                "description": "Internal Forge conveyor and StateFuzz FSM verification chain.",
            },
            {
                "chain_id": "forge-release-dossier-public",
                "pack": PACK_NAME,
                "modality": "usual",
                "skills": [
                    "software-factory",
                    "rostra-debate",
                    "eloquence-plain-language-ia",
                ],
                "terminal_skill": "eloquence-plain-language-ia",
                "trigger_keywords": ["release", "dossier", "public", "eloquence"],
                "eloquence_gate": True,
                "description": "Public Forge release dossier chain gated by Rostra debate and Eloquence.",
            },
        ]

    @hookimpl
    def register_data_vaults(self) -> list[dict[str, Any]]:
        """Declare isolated read-only vaults for evidence, work orders, and skill mesh indexes."""
        return [
            {
                "id": "software-factory-evidence-vault",
                "vault_id": "software-factory-evidence-vault",
                "pack": PACK_NAME,
                "tier": "public",
                "kind": "evidence_bundles",
                "engine": "sqlite-fts5",
                "source_index": "factory_quarantine",
                "source_relpath": "var/state/factory_quarantine.sqlite",
                "read_only": True,
                "read_only_cold_archive": True,
                "storage_scope": "local-xdg-data",
                "relative_path": "vaults/software_factory",
                "description": "Isolated vault storing conveyor EvidenceBundle and AndonQuarantine receipts.",
            },
            {
                "id": "software-factory-work-orders-vault",
                "vault_id": "software-factory-work-orders-vault",
                "pack": PACK_NAME,
                "tier": "public",
                "kind": "work_orders",
                "engine": "sqlite-fts5",
                "source_index": "factory_work_orders",
                "source_relpath": "var/state/factory_work_orders.sqlite3",
                "read_only": True,
                "storage_scope": "local-xdg-data",
                "relative_path": "vaults/software_factory/work_orders",
                "description": "Read-only SQLite vault exposing historical factory work-order records.",
            },
            {
                "id": "software-factory-skill-mesh-vault",
                "vault_id": "software-factory-skill-mesh-vault",
                "pack": PACK_NAME,
                "tier": "public",
                "kind": "skill_mesh",
                "engine": "sqlite-fts5",
                "source_index": "skill_mesh",
                "read_only": True,
                "storage_scope": "local-xdg-data",
                "relative_path": "vaults/software_factory/skill_mesh",
                "description": "Read-only SQLite FTS5 vault exposing skill mesh routing records.",
            },
        ]


def create_plugin() -> SoftwareFactoryPackPlugin:
    """Return a fresh SoftwareFactoryPackPlugin instance."""
    return SoftwareFactoryPackPlugin()
