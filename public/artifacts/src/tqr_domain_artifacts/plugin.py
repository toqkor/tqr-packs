"""Self-contained harness-pack/v1 plugin for SDD epic trackers and SHA-256 artifact ledgers."""

from __future__ import annotations

import hashlib
import importlib
import json
import logging
import re
import sys
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TypeVar, cast

PACK_NAME = "artifacts"
PACK_VERSION = "2.3.0"
PACK_PROTOCOL = "harness-pack/v1.1"
MAX_HOOK_CHARS = 8000
_IMPL_ATTR = "_harness_pack_v1_impl"
_HEX_CHARS = frozenset("0123456789abcdefABCDEF")

SUPPORTED_ARTIFACT_STAGES: tuple[str, ...] = (
    "spec",
    "plan",
    "tasks",
    "walkthrough",
    "verification",
    "adr",
    "handoff",
    "other",
)
DEFAULT_REQUIRED_STAGES: tuple[str, ...] = ("spec", "plan", "tasks")
VALID_STATUSES: frozenset[str] = frozenset({"draft", "review", "stable", "deprecated"})
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
HEADING_RE = re.compile(r"^\s*#{1,3}\s+\S+", re.MULTILINE)

_STAGE_HINTS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("spec", ("spec.md", "specification.md", "requirements.md")),
    ("plan", ("plan.md", "implementation_plan.md", "design.md")),
    ("tasks", ("tasks.md", "task.md", "checklist.md")),
    ("walkthrough", ("walkthrough.md", "summary.md")),
    ("verification", ("verification.md", "evidence.md", "receipt.json")),
    ("adr", ("adr", "decision")),
    ("handoff", ("handoff.md", "context.md")),
)

_SKIP_DIRS: frozenset[str] = frozenset(
    {".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".venv"}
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


@dataclass(frozen=True, slots=True)
class ArtifactEntry:
    """Single indexed SDD artifact record inside a SHA-256 ledger."""

    rel_path: str
    stage: str
    sha256: str
    bytes_count: int
    lines_count: int
    has_frontmatter: bool
    status: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Serialize an artifact entry into a JSON-compatible dictionary."""
        return {
            "rel_path": self.rel_path,
            "stage": self.stage,
            "sha256": self.sha256,
            "bytes_count": self.bytes_count,
            "lines_count": self.lines_count,
            "has_frontmatter": self.has_frontmatter,
            "status": self.status,
        }


@dataclass(frozen=True, slots=True)
class ArtifactValidationReport:
    """Deterministic validation and SHA-256 ledger report for an SDD artifact bundle."""

    valid: bool
    merkle_root: str
    artifact_count: int
    stages_present: tuple[str, ...]
    missing_stages: tuple[str, ...]
    errors: tuple[str, ...]
    warnings: tuple[str, ...]
    entries: tuple[ArtifactEntry, ...]

    def to_dict(self) -> dict[str, Any]:
        """Serialize the validation report into a JSON-compatible dictionary."""
        return {
            "valid": self.valid,
            "merkle_root": self.merkle_root,
            "artifact_count": self.artifact_count,
            "stages_present": list(self.stages_present),
            "missing_stages": list(self.missing_stages),
            "errors": list(self.errors),
            "warnings": list(self.warnings),
            "entries": [entry.to_dict() for entry in self.entries],
        }


ARTIFACTS_PALACE_TUNNELS: tuple[dict[str, Any], ...] = (
    {
        "id": "tunnel_sdd_agentless",
        "domain_a": "artifacts",
        "domain_b": "okf",
        "type": "governance_gate",
        "hall": "methodological",
        "weight": 0.9,
        "bidirectional": True,
        "corpus_lending": ["experiences"],
        "boundary_object": "SDD Spec-Plan-Tasks -> Agentless 3-Phase Execution",
        "description": "Connects SDD artifact workflow to Agentless 3-phase execution",
        "node_a": "artifacts/README.md",
        "node_b": "okf/standards/agentless.md",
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
        "id": "tunnel_commands_artifacts_runbooks",
        "domain_a": "commands",
        "domain_b": "artifacts",
        "type": "peer_association",
        "hall": "mnemonic_index",
        "weight": 0.82,
        "bidirectional": True,
        "corpus_lending": ["experiences"],
        "boundary_object": "Known-First Command Atlas & SDD Verification Receipts",
        "description": "Links curated command atlas entries to SDD artifact verification logs",
        "node_a": "domains/commands/ccm/README.md",
        "node_b": "artifacts/README.md",
    },
    {
        "id": "tunnel_artifacts_coding_tdd_verification",
        "domain_a": "artifacts",
        "domain_b": "coding",
        "type": "governance_gate",
        "hall": "verification_gate",
        "weight": 0.89,
        "bidirectional": True,
        "corpus_lending": ["quality", "experiences"],
        "boundary_object": "Spec-to-Test Traceability & Characterization Diff Lock",
        "description": "Links SDD epic specs and tasks directly to code verification and refactoring suites",
        "node_a": "artifacts/README.md",
        "node_b": "domains/coding/refactoring/python-refactoring-playbook.md",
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
        "id": "tunnel_artifacts_decision_adr_archive",
        "domain_a": "artifacts",
        "domain_b": "decision_making",
        "type": "peer_association",
        "hall": "mnemonic_index",
        "weight": 0.87,
        "bidirectional": True,
        "corpus_lending": ["experiences"],
        "boundary_object": "5-Layer ADR Archive & Reconsider Trigger Memory",
        "description": "Indexes architectural and strategic ADRs in durable SDD artifact memory",
        "node_a": "artifacts/README.md",
        "node_b": "domains/decision_making/materials/templates/decision_adr_5layer_template.md",
    },
)


def _pack_root() -> Path:
    return Path(__file__).resolve().parents[2]


def search_artifacts_vault(
    query: str,
    *,
    limit: int = 10,
    index_id: str = "experiences",
    legacy_root: Path | None = None,
    config: Any | None = None,
    registry: Any | None = None,
) -> dict[str, Any]:
    """Query the mounted read-only experiences vault for artifact ledgers via VaultMountService."""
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


def _parse_scalar(raw: str) -> Any:
    val = raw.strip()
    if not val:
        return ""
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        return val[1:-1]
    lower = val.lower()
    if lower == "true":
        return True
    if lower == "false":
        return False
    if lower in {"null", "none", "~"}:
        return None
    if val.startswith("[") and val.endswith("]"):
        inner = val[1:-1].strip()
        if not inner:
            return []
        return [_parse_scalar(part) for part in _split_top_level(inner)]
    if val.startswith("{") and val.endswith("}"):
        mapping: dict[str, Any] = {}
        for item in _split_top_level(val[1:-1]):
            if ":" in item:
                k, v = item.split(":", 1)
                mapping[k.strip().strip('"').strip("'")] = _parse_scalar(v)
        return mapping
    if re.fullmatch(r"-?\d+", val):
        return int(val)
    return val


def _split_top_level(text: str, sep: str = ",") -> list[str]:
    parts: list[str] = []
    buf: list[str] = []
    depth = 0
    quote: str | None = None
    for ch in text:
        if quote is not None:
            buf.append(ch)
            if ch == quote:
                quote = None
            continue
        if ch in {'"', "'"}:
            quote = ch
            buf.append(ch)
        elif ch in "{[":
            depth += 1
            buf.append(ch)
        elif ch in "}]":
            depth = max(0, depth - 1)
            buf.append(ch)
        elif ch == sep and depth == 0:
            parts.append("".join(buf).strip())
            buf = []
        else:
            buf.append(ch)
    if buf:
        parts.append("".join(buf).strip())
    return [part for part in parts if part]


def parse_artifact_frontmatter(markdown_text: str) -> tuple[dict[str, Any], str]:
    """Extract optional YAML frontmatter metadata and body from an artifact document."""
    normalized = markdown_text.replace("\r\n", "\n")
    if not normalized.startswith("---\n"):
        return {}, normalized
    match = re.search(r"\n---[ \t]*(?:\n|$)", normalized[4:])
    if match is None:
        return {}, normalized

    block = normalized[4 : 4 + match.start()]
    body = normalized[4 + match.end() :]
    result: dict[str, Any] = {}
    lines = block.splitlines()
    idx = 0
    while idx < len(lines):
        raw_line = lines[idx]
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#") or raw_line.startswith(" ") or ":" not in stripped:
            idx += 1
            continue
        key, rest = stripped.split(":", 1)
        key = key.strip()
        rest = rest.strip()
        if rest:
            result[key] = _parse_scalar(rest)
            idx += 1
            continue
        idx += 1
        nested: list[str] = []
        while idx < len(lines) and (lines[idx].startswith(" ") or not lines[idx].strip()):
            if lines[idx].strip() and not lines[idx].strip().startswith("#"):
                nested.append(lines[idx].strip())
            idx += 1
        if not nested:
            result[key] = None
        elif nested[0].startswith("- "):
            result[key] = [_parse_scalar(line[2:]) for line in nested if line.startswith("- ")]
        else:
            submap: dict[str, Any] = {}
            for line in nested:
                if ":" in line:
                    sk, sv = line.split(":", 1)
                    submap[sk.strip()] = _parse_scalar(sv)
            result[key] = submap
    return result, body


def infer_artifact_stage(rel_path: str) -> str:
    """Classify a relative artifact path into a canonical SDD lifecycle stage."""
    lower = rel_path.replace("\\", "/").lower()
    name = Path(lower).name
    for stage, hints in _STAGE_HINTS:
        if any(name == hint or hint in name for hint in hints):
            return stage
    return "other"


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


def compute_merkle_root(digests: Sequence[str]) -> str:
    """Compute canonical binary SHA-256 Merkle root matching tqr-core bit-for-bit."""
    try:
        sdk_mod = importlib.import_module("tqr.sdk")
        fn = getattr(sdk_mod, "canonical_merkle_root", None)
        if callable(fn):
            return str(fn(digests))
    except ImportError:
        pass
    return _fallback_merkle_root(digests)


def _extract_verifiers(verified_value: Any) -> list[str]:
    verifiers: list[str] = []
    if isinstance(verified_value, str) and verified_value.strip():
        verifiers.append(verified_value.strip())
    elif isinstance(verified_value, dict):
        by_val = verified_value.get("by")
        if isinstance(by_val, str) and by_val.strip():
            verifiers.append(by_val.strip())
    elif isinstance(verified_value, list):
        for entry in verified_value:
            if isinstance(entry, str) and entry.strip():
                verifiers.append(entry.strip())
            elif isinstance(entry, dict):
                by_val = entry.get("by")
                if isinstance(by_val, str) and by_val.strip():
                    verifiers.append(by_val.strip())
    return verifiers


def _load_documents_from_dir(root_dir: Path) -> dict[str, str]:
    docs: dict[str, str] = {}
    resolved = root_dir.resolve()
    if not resolved.is_dir():
        raise FileNotFoundError(f"Artifact directory does not exist: {resolved}")
    for path in sorted(resolved.rglob("*")):
        if not path.is_file() or path.is_symlink():
            continue
        rel = path.relative_to(resolved)
        if any(part in _SKIP_DIRS for part in rel.parts):
            continue
        try:
            docs[rel.as_posix()] = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
    return docs


def build_artifact_ledger(
    documents: Mapping[str, str] | Path,
) -> dict[str, Any]:
    """Index artifact files into a deterministic SHA-256 ledger with a Merkle root."""
    doc_map = _load_documents_from_dir(documents) if isinstance(documents, Path) else dict(documents)
    entries: list[ArtifactEntry] = []
    leaves: list[str] = []

    for rel_path in sorted(doc_map):
        content = doc_map[rel_path]
        encoded = content.encode("utf-8")
        digest = hashlib.sha256(encoded).hexdigest()
        frontmatter, _body = parse_artifact_frontmatter(content)
        status_raw = frontmatter.get("status")
        entry = ArtifactEntry(
            rel_path=rel_path,
            stage=infer_artifact_stage(rel_path),
            sha256=digest,
            bytes_count=len(encoded),
            lines_count=len(content.splitlines()),
            has_frontmatter=bool(frontmatter),
            status=str(status_raw) if status_raw is not None else None,
        )
        entries.append(entry)
        leaves.append(f"{rel_path}:{digest}")

    merkle_root = compute_merkle_root(leaves)
    return {
        "pack": PACK_NAME,
        "merkle_root": merkle_root,
        "artifact_count": len(entries),
        "entries": [entry.to_dict() for entry in entries],
    }


def verify_ledger_integrity(
    recorded_ledger: Mapping[str, Any],
    current_documents: Mapping[str, str] | Path,
) -> dict[str, Any]:
    """Compare current artifact content against a previously sealed SHA-256 ledger."""
    current = build_artifact_ledger(current_documents)
    recorded_entries = {
        str(item["rel_path"]): str(item["sha256"])
        for item in recorded_ledger.get("entries", [])
        if isinstance(item, dict) and "rel_path" in item and "sha256" in item
    }
    current_entries = {
        str(item["rel_path"]): str(item["sha256"]) for item in current["entries"]
    }

    missing = sorted(path for path in recorded_entries if path not in current_entries)
    added = sorted(path for path in current_entries if path not in recorded_entries)
    modified = sorted(
        path
        for path in recorded_entries
        if path in current_entries and recorded_entries[path] != current_entries[path]
    )
    expected_root = str(recorded_ledger.get("merkle_root", ""))
    root_matches = bool(expected_root) and expected_root == current["merkle_root"]
    valid = root_matches and not missing and not added and not modified

    return {
        "valid": valid,
        "root_matches": root_matches,
        "expected_merkle_root": expected_root,
        "actual_merkle_root": current["merkle_root"],
        "missing": missing,
        "added": added,
        "modified": modified,
    }


def validate_artifact_bundle(
    documents: Mapping[str, str] | Path,
    *,
    required_stages: Sequence[str] = DEFAULT_REQUIRED_STAGES,
    expected_merkle_root: str | None = None,
) -> ArtifactValidationReport:
    """Validate SDD epic artifacts, metadata invariants, author separation, and SHA-256 ledger."""
    doc_map = _load_documents_from_dir(documents) if isinstance(documents, Path) else dict(documents)
    errors: list[str] = []
    warnings: list[str] = []
    entries: list[ArtifactEntry] = []
    leaves: list[str] = []
    present_stages: set[str] = set()

    if not doc_map:
        errors.append("Artifact bundle contains zero documents.")

    for rel_path in sorted(doc_map):
        content = doc_map[rel_path]
        encoded = content.encode("utf-8")
        digest = hashlib.sha256(encoded).hexdigest()
        stage = infer_artifact_stage(rel_path)
        present_stages.add(stage)
        frontmatter, body = parse_artifact_frontmatter(content)

        if not content.strip():
            errors.append(f"{rel_path}: artifact document is empty.")
        elif rel_path.lower().endswith(".md") and not HEADING_RE.search(body):
            warnings.append(f"{rel_path}: Markdown body lacks a top-level heading.")

        if frontmatter:
            status = frontmatter.get("status")
            if status is not None and str(status) not in VALID_STATUSES:
                errors.append(
                    f"{rel_path}: invalid status {status!r}; expected one of {sorted(VALID_STATUSES)}."
                )
            stale_after = frontmatter.get("stale_after")
            if stale_after is not None and not ISO_DATE_RE.fullmatch(str(stale_after).strip()):
                errors.append(f"{rel_path}: stale_after must match YYYY-MM-DD.")
            generated = frontmatter.get("generated")
            author_id: str | None = None
            if isinstance(generated, dict):
                gen_by = generated.get("by")
                if isinstance(gen_by, str) and gen_by.strip():
                    author_id = gen_by.strip()
                else:
                    errors.append(f"{rel_path}: generated.by must name a non-empty actor.")
            verifiers = _extract_verifiers(frontmatter.get("verified"))
            if author_id is not None:
                for verifier_id in verifiers:
                    if verifier_id.casefold() == author_id.casefold():
                        errors.append(
                            f"{rel_path}: author != verifier violation ({author_id!r} self-verified)."
                        )
        elif rel_path.lower().endswith(".md"):
            warnings.append(f"{rel_path}: missing YAML metadata frontmatter.")

        entry = ArtifactEntry(
            rel_path=rel_path,
            stage=stage,
            sha256=digest,
            bytes_count=len(encoded),
            lines_count=len(content.splitlines()),
            has_frontmatter=bool(frontmatter),
            status=str(frontmatter["status"]) if "status" in frontmatter else None,
        )
        entries.append(entry)
        leaves.append(f"{rel_path}:{digest}")

    missing_stages = tuple(stage for stage in required_stages if stage not in present_stages)
    for missing_stage in missing_stages:
        errors.append(f"Missing required SDD artifact stage: {missing_stage}.")

    merkle_root = compute_merkle_root(leaves)
    if expected_merkle_root is not None:
        if not SHA256_RE.fullmatch(expected_merkle_root):
            errors.append("expected_merkle_root must be a 64-character lowercase SHA-256 hex digest.")
        elif expected_merkle_root != merkle_root:
            errors.append(
                f"Merkle root mismatch: expected {expected_merkle_root}, computed {merkle_root}."
            )

    return ArtifactValidationReport(
        valid=len(errors) == 0,
        merkle_root=merkle_root,
        artifact_count=len(entries),
        stages_present=tuple(sorted(present_stages)),
        missing_stages=missing_stages,
        errors=tuple(errors),
        warnings=tuple(warnings),
        entries=tuple(entries),
    )


def _scan_host_assets(pack_root: Path) -> dict[str, Any]:
    skills: list[str] = []
    rules: list[str] = []
    agents: list[str] = []
    workflows: list[str] = []
    hooks: list[str] = []

    for subdir, target in (
        ("skills", skills),
        ("rules", rules),
        ("agents", agents),
        ("workflows", workflows),
        ("hooks", hooks),
    ):
        folder = pack_root / subdir
        if not folder.is_dir():
            continue
        for path in sorted(folder.rglob("*")):
            if not path.is_file():
                continue
            if subdir == "skills" and path.name != "SKILL.md":
                continue
            if subdir in ("rules", "agents") and path.suffix.lower() != ".md":
                continue
            target.append(path.relative_to(pack_root).as_posix())

    return {
        "pack": PACK_NAME,
        "protocol": PACK_PROTOCOL,
        "max_hook_chars": MAX_HOOK_CHARS,
        "skills": skills,
        "rules": rules,
        "agents": agents,
        "workflows": workflows,
        "hooks": hooks,
    }


def _build_fastapi_router() -> Any | None:
    try:
        from fastapi import APIRouter
    except ImportError:
        return None

    router = APIRouter()

    @router.get("/status")
    def artifacts_status() -> dict[str, Any]:
        return {
            "status": "ok",
            "pack": PACK_NAME,
            "version": PACK_VERSION,
            "protocol": PACK_PROTOCOL,
            "supported_stages": list(SUPPORTED_ARTIFACT_STAGES),
            "default_required_stages": list(DEFAULT_REQUIRED_STAGES),
            "capabilities": [
                "sdd-bundle-validation",
                "author-verifier-separation",
                "sha256-artifact-ledger",
                "merkle-integrity-check",
            ],
        }

    @router.post("/validate")
    def artifacts_validate(payload: dict[str, Any]) -> dict[str, Any]:
        raw_docs = payload.get("documents", {})
        docs = (
            {str(k): str(v) for k, v in raw_docs.items()}
            if isinstance(raw_docs, dict)
            else {}
        )
        raw_req = payload.get("required_stages")
        req_stages = (
            tuple(str(item) for item in raw_req)
            if isinstance(raw_req, list)
            else DEFAULT_REQUIRED_STAGES
        )
        expected_root = payload.get("expected_merkle_root")
        report = validate_artifact_bundle(
            docs,
            required_stages=req_stages,
            expected_merkle_root=str(expected_root) if expected_root is not None else None,
        )
        return report.to_dict()

    return router


def _emit_artifacts_cli(payload: dict[str, Any], *, as_json: bool) -> int:
    if as_json:
        sys.stdout.write(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    else:
        summary = ", ".join(
            f"{k}={v}" for k, v in payload.items() if not isinstance(v, (list, dict))
        )
        sys.stdout.write(f"[artifacts] {summary}\n")
    return 0


def _cmd_artifacts(args: Any) -> int:
    action = str(getattr(args, "artifacts_action", None) or "status")
    as_json = bool(getattr(args, "as_json", False))

    if action == "validate":
        target_dir = Path(str(getattr(args, "root_dir", "."))).expanduser()
        expected_root = getattr(args, "expected_root", None)
        if not target_dir.is_dir():
            _emit_artifacts_cli(
                {"valid": False, "errors": [f"Directory not found: {target_dir}"]},
                as_json=as_json,
            )
            return 1
        report = validate_artifact_bundle(
            target_dir,
            expected_merkle_root=str(expected_root) if expected_root else None,
        )
        _emit_artifacts_cli(report.to_dict(), as_json=as_json)
        return 0 if report.valid else 1

    if action == "ledger":
        target_dir = Path(str(getattr(args, "root_dir", "."))).expanduser()
        if not target_dir.is_dir():
            _emit_artifacts_cli(
                {"valid": False, "errors": [f"Directory not found: {target_dir}"]},
                as_json=as_json,
            )
            return 1
        ledger = build_artifact_ledger(target_dir)
        return _emit_artifacts_cli(ledger, as_json=as_json)

    if action == "vault-search":
        query = str(getattr(args, "query", ""))
        limit = int(getattr(args, "limit", 10))
        res = search_artifacts_vault(query, limit=limit)
        return _emit_artifacts_cli(res, as_json=as_json)

    status_payload: dict[str, Any] = {
        "status": "ok",
        "pack": PACK_NAME,
        "version": PACK_VERSION,
        "protocol": PACK_PROTOCOL,
        "tunnel_count": len(ARTIFACTS_PALACE_TUNNELS),
        "supported_stages": list(SUPPORTED_ARTIFACT_STAGES),
        "source_index": "experiences",
    }
    return _emit_artifacts_cli(status_payload, as_json=as_json)


class ArtifactsPackPlugin:
    """HarnessPack v1.1 plugin for SDD epic trackers, evidence validation, and SHA-256 ledgers."""

    name = PACK_NAME
    version = PACK_VERSION
    pack_protocol = PACK_PROTOCOL
    tier = "public"
    private_quarantined = False
    allow_public_release = True

    @hookimpl
    def register_cli_commands(self, subparsers: Any) -> list[str]:
        """Attach the artifacts CLI subcommand (status, validate, ledger, vault-search)."""
        p_art = subparsers.add_parser(
            "artifacts",
            help="Validate SDD epic bundles, build SHA-256 Merkle ledgers, and search vaults.",
        )
        p_art.add_argument("--json", action="store_true", dest="as_json")
        p_art.set_defaults(func=_cmd_artifacts)
        art_sub = p_art.add_subparsers(dest="artifacts_action", required=False)

        p_st = art_sub.add_parser("status", help="Display artifacts pack status.")
        p_st.add_argument("--json", action="store_true", dest="as_json")
        p_st.set_defaults(func=_cmd_artifacts)

        p_val = art_sub.add_parser("validate", help="Validate an SDD artifact directory bundle.")
        p_val.add_argument("root_dir", help="Path to SDD epic directory.")
        p_val.add_argument("--expected-root", default=None, help="Optional expected SHA-256 Merkle root.")
        p_val.add_argument("--json", action="store_true", dest="as_json")
        p_val.set_defaults(func=_cmd_artifacts)

        p_led = art_sub.add_parser("ledger", help="Generate deterministic SHA-256 Merkle ledger.")
        p_led.add_argument("root_dir", help="Path to SDD epic directory.")
        p_led.add_argument("--json", action="store_true", dest="as_json")
        p_led.set_defaults(func=_cmd_artifacts)

        p_vs = art_sub.add_parser("vault-search", help="Search the read-only experiences vault.")
        p_vs.add_argument("query", help="Search query text.")
        p_vs.add_argument("--limit", type=int, default=10)
        p_vs.add_argument("--json", action="store_true", dest="as_json")
        p_vs.set_defaults(func=_cmd_artifacts)

        return ["artifacts"]

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose the artifacts_inspect MCP tool for SDD bundle validation and ledger indexing."""

        def _handle_inspect(arguments: dict[str, Any]) -> dict[str, Any]:
            raw_docs = arguments.get("documents")
            root_dir = arguments.get("root_dir")
            raw_req = arguments.get("required_stages")
            req_stages = (
                tuple(str(item) for item in raw_req)
                if isinstance(raw_req, list)
                else DEFAULT_REQUIRED_STAGES
            )
            expected_root = arguments.get("expected_merkle_root")
            expected_str = str(expected_root) if expected_root is not None else None
            if isinstance(raw_docs, dict):
                docs = {str(k): str(v) for k, v in raw_docs.items()}
                return validate_artifact_bundle(
                    docs,
                    required_stages=req_stages,
                    expected_merkle_root=expected_str,
                ).to_dict()
            if isinstance(root_dir, str) and root_dir.strip():
                return validate_artifact_bundle(
                    Path(root_dir).expanduser(),
                    required_stages=req_stages,
                    expected_merkle_root=expected_str,
                ).to_dict()
            return validate_artifact_bundle(
                {},
                required_stages=req_stages,
                expected_merkle_root=expected_str,
            ).to_dict()

        return [
            {
                "name": "artifacts_inspect",
                "description": (
                    "Validate SDD epic artifact bundles, check author != verifier frontmatter, "
                    "and compute a deterministic SHA-256 Merkle ledger."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "documents": {
                            "type": "object",
                            "additionalProperties": {"type": "string"},
                        },
                        "root_dir": {"type": "string"},
                        "required_stages": {
                            "type": "array",
                            "items": {"type": "string"},
                        },
                        "expected_merkle_root": {"type": "string"},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_inspect,
                "source": PACK_NAME,
            }
        ]

    @hookimpl
    def register_fastapi_routers(self) -> list[Any]:
        """Mount the /api/v1/packs/artifacts/{status,validate} HTTP router."""
        router = _build_fastapi_router()
        return [(PACK_NAME, router)] if router is not None else []

    @hookimpl
    def register_workbench_views(self) -> list[dict[str, Any]]:
        """Register the Artifacts Workbench navigation tab."""
        return [
            {
                "id": "pack-artifacts",
                "label": "Artifacts",
                "route": "#view=pack-artifacts",
                "endpoint": "/api/v1/packs/artifacts/status",
                "pack": PACK_NAME,
                "description": (
                    "SDD epic trackers, evidence bundle validation, and SHA-256 artifact ledger."
                ),
            }
        ]

    @hookimpl
    def register_palace_wings(self) -> list[dict[str, Any]]:
        """Declare the dynamic Artifacts knowledge wing and canonical 8-field tunnels."""
        return [
            {
                "id": "artifacts",
                "name": "Artifacts Wing",
                "pack": PACK_NAME,
                "tier": "public",
                "halls": [
                    "methodological",
                    "evidentiary",
                    "verification_gate",
                    "mnemonic_index",
                ],
                "tunnels": [dict(tunnel) for tunnel in ARTIFACTS_PALACE_TUNNELS],
                "description": "Spec, plan, task, and walkthrough evidence bundles and ledgers.",
            }
        ]

    @hookimpl
    def register_data_vaults(self) -> list[dict[str, Any]]:
        """Declare the isolated read-only vault for SDD artifact ledgers and experiences."""
        return [
            {
                "id": "artifacts-ledger-vault",
                "vault_id": "artifacts-ledger-vault",
                "pack": PACK_NAME,
                "tier": "public",
                "kind": "artifact-ledger",
                "engine": "sqlite-fts5",
                "source_index": "experiences",
                "source_relpath": "var/state/experiences.db",
                "read_only": True,
                "storage_scope": "local-xdg-data",
                "relative_path": "vaults/artifacts",
                "description": "Isolated read-only vault indexing SDD artifact ledgers and experience receipts.",
            }
        ]

    @hookimpl
    def register_host_assets(self) -> dict[str, Any]:
        """Return bounded host IDE skill, rule, and workflow asset descriptors."""
        return _scan_host_assets(_pack_root())

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Return the repo-native Open Factory Spec production line descriptor."""
        return [
            {
                "id": "artifacts-line",
                "line_id": "artifacts-line",
                "name": "artifacts-line",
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
                "allow_public_release": True,
                "private_quarantined": False,
            }
        ]

    @hookimpl
    def register_workflows(self) -> list[dict[str, Any]]:
        """Return the declarative artifact verification workflow formula."""
        return [
            {
                "id": "artifacts_flow",
                "pack": PACK_NAME,
                "spec": "workflows/artifacts_flow.yaml",
                "protocol": PACK_PROTOCOL,
                "stages": ["index", "validate", "seal"],
            }
        ]
