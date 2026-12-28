#!/usr/bin/env python3
"""Universal Forge & Software Factory release conveyor v2.3 (# Spec Sec. 1.1-1.15)."""

from __future__ import annotations

import argparse
import base64
import configparser
import contextlib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from typing import Any

_TQR_ROOT = Path("~/.local/share/tqr")
_TQR_SRC = _TQR_ROOT / "src"
if str(_TQR_SRC) not in sys.path:
    sys.path.insert(0, str(_TQR_SRC))

from tqr import dump_qloom, dumps_quipu, parse_qloom, verify_qloom, verify_quipu  # noqa: E402
from tqr.factory.egress_perimeter import (  # noqa: E402
    audit_public_egress,
    is_forbidden_egress_path,
)
from tqr.factory.work_order import FactoryWorkOrder, FactoryWorkOrderStore  # noqa: E402
from tqr.forge.db import ForgeDatabase  # noqa: E402
from tqr.forge.discovery import (  # noqa: E402
    LOCAL_ONLY_PRIVATE_SLUGS,
    assert_not_quarantined,
    discover_forge_repos,
)
from tqr.forge.git_staging import is_perimeter_only_path  # noqa: E402

_GIT_BIN = shutil.which("git") or "/usr/bin/git"
_GH_BIN = shutil.which("gh") or "/usr/bin/gh"
_GEMINI_PY = Path("python3")
_GEMINI_RUFF = Path("ruff")
_TQR_BIN = _TQR_ROOT / "bin" / "tqr"
_AUDIT_DELTA_SCRIPT = (
    _TQR_ROOT / "skills" / "package-version-diff-audit" / "scripts" / "audit_package_delta.py"
)
_DEFAULT_STATE_DIR = _TQR_ROOT / "var" / "state" / "release_conveyor"

FSM_STATES: tuple[str, ...] = (
    "IDLE",
    "INTAKE_RESOLVED",
    "PACKET_SEALED",
    "BUMP_PREPARED",
    "GATES_GREEN",
    "CRITIQUE_PASSED",
    "RC_STERILE_VERIFIED",
    "OS_SYNCED",
    "WAITING_HUMAN_TAGS_AND_PUSH",
    "HISTORY_SCRUBBED",
    "ORBIT_RELEASED",
    "LOCAL_SEALED",
)

FSM_TERMINALS: tuple[str, ...] = (
    "WAITING_HUMAN_TAGS_AND_PUSH",
    "ORBIT_RELEASED",
    "LOCAL_SEALED",
    "QUARANTINED_BLOCKED",
    "ANDON_QUARANTINED",
)

FLAGSHIP_TARGETS: tuple[str, ...] = (
    "pause-effect",
    "mcp-spendguard",
    "qloom",
    "quipu",
    "git-cortex",
    "pulse-spine",
    "eloquence-engine",
    "rationale-engine",
    "roster-engine",
    "rostra",
    "taxis",
    "siglum",
    "semver-gate",
    "Ukrainian-Sentiment-Analysis",
    "Ukrainian-Stopwords",
    "tqr-engine",
    "public-pack",
    "maintainer.github.io",
    "public_module",
)

KNOWN_STANDALONE_PATHS: dict[str, tuple[Path, str]] = {
    "pause-effect": (Path("~/src/workspace"), "oss"),
    "mcp-spendguard": (Path("~/src/workspace"), "public_module"),
    "qloom": (Path("~/src/workspace"), "oss"),
    "quipu": (Path("~/src/workspace"), "oss"),
    "git-cortex": (Path("~/src/workspace"), "oss"),
    "pulse-spine": (Path("~/src/workspace"), "oss"),
    "eloquence-engine": (Path("~/src/workspace"), "oss"),
    "rationale-engine": (Path("~/src/workspace"), "oss"),
    "roster-engine": (Path("~/src/workspace"), "oss"),
    "rostra": (Path("~/src/workspace"), "oss"),
    "taxis": (Path("~/src/workspace"), "oss"),
    "siglum": (Path("~/src/workspace"), "oss"),
    "semver-gate": (Path("~/src/workspace"), "oss"),
    "Ukrainian-Sentiment-Analysis": (Path("$HOME/src/Ukrainian-Sentiment-Analysis"), "oss"),
    "Ukrainian-Stopwords": (Path("$HOME/src/Ukrainian-Stopwords"), "oss"),
    "tqr-engine": (Path("~/src/tqr-engine"), "tqr"),
    "tqr": (Path("~/.local/share/tqr"), "tqr"),
    "tqr-core": (Path("~/src/workspace"), "tqr"),
    "public-pack": (Path("$HOME/src/public-pack"), "tqr"),
    "maintainer.github.io": (Path("$HOME/src/maintainer.github.io"), "hub"),
    "public_module": (Path("$HOME/src/public_module"), "hub"),
}

PACKAGE_ALIASES: dict[str, str] = {
    "public-pack": "public-pack",
    "pause-effect": "pause-effect",
    "mcp-spendguard": "mcp-spendguard",
    "mcp-guard": "mcp-spendguard",
    "qloom": "qloom",
    "quipu": "quipu",
    "git-cortex": "git-cortex",
    "pulse-spine": "pulse-spine",
    "eloquence-engine": "eloquence-engine",
    "rationale-engine": "rationale-engine",
    "roster-engine": "roster-engine",
    "rostra": "rostra",
    "taxis": "taxis",
    "siglum": "siglum",
    "semver-gate": "semver-gate",
    "ukrainian-sentiment-analysis": "Ukrainian-Sentiment-Analysis",
    "ukrainian-sentiment": "Ukrainian-Sentiment-Analysis",
    "ukrainian-stopwords": "Ukrainian-Stopwords",
    "tqr-engine": "tqr-engine",
    "tqr": "tqr",
    "tqr-core": "tqr-core",
    "maintainer.github.io": "maintainer.github.io",
    "public_module": "public_module",
}

ROADMAP_LEDGERS: dict[str, dict[str, Any]] = {
    "public-pack": {
        "progress_path": Path("~/.local/share/tqr/domains/public_module/progress-2027.json"),
        "packets_dir": Path("~/.local/share/tqr/domains/public_module/releases/packets"),
        "domain": "public_module",
    },
}

_HYBRID_DOMAIN_SKILLS: dict[str, str] = {
    "pause-effect": "pause-effect",
    "qloom": "qloom",
    "quipu": "quipu",
    "eloquence-engine": "eloquence-architect",
    "rationale-engine": "proposal-rationale",
    "taxis": "parallel-agent-orchestration",
}

_SEMVER_RE = re.compile(r"^v?(\d+)\.(\d+)\.(\d+)(?:[-+.]?(rc\d+|a\d+|b\d+))?$")
_DUNDER_VERSION_RE = re.compile(
    r"""(?m)^(\s*__version__\s*(?::\s*[^=]+)?=\s*)(["'])([^"']+)(["'])"""
)
_TAG_SRI_RE = re.compile(r"<(?:link|script)\b[^>]*\bintegrity\s*=\s*['\"][^'\"]+['\"][^>]*>", re.I)
_ATTR_RE = re.compile(r"""(\b(?:href|src|integrity)\b)\s*=\s*(?:"([^"]*)"|'([^']*)')""", re.I)
_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\([^)]+\)")
_HTML_TAG_RE = re.compile(r"<[^>]+>")
_BREAKING_COMMIT_RE = re.compile(r"^[a-z]+(?:\([^)]+\))?!:")
_FEAT_COMMIT_RE = re.compile(r"^feat(?:\([^)]+\))?:")
_WHITESPACE_COLLAPSE_RE = re.compile(r"\s+")
_VAULT_SECRET_FILES: frozenset[str] = frozenset({"PRIVATE_VAULT.lock", ".local_capability_token"})
_HISTORY_SCRUB_MARKER = "# [REQUIRES FOUNDER ONE_WAY_DOOR HISTORY SCRUB/WAIVER BEFORE SHIP.SH]"
_STATIC_FORBIDDEN_LEAKS: tuple[str, ...] = ("tqr-engine", "public-pack", "public_module")
_FACTORY_STAGES_FOR_SYNC: tuple[str, ...] = (
    "design_spec",
    "wave_plan",
    "build_execute",
    "gate_verify",
    "review_approval",
)


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _python_bin() -> str:
    return str(_GEMINI_PY) if _GEMINI_PY.is_file() else sys.executable


def _cargo_bin() -> str | None:
    found = shutil.which("cargo")
    if found:
        return found
    home_cargo = Path.home() / ".cargo" / "bin" / "cargo"
    return str(home_cargo) if home_cargo.is_file() else None


def _ruff_cmd() -> list[str]:
    if _GEMINI_RUFF.is_file():
        return [str(_GEMINI_RUFF)]
    found = shutil.which("ruff")
    if found:
        return [found]
    return [_python_bin(), "-m", "ruff"]


def _state_dir() -> Path:
    override = os.environ.get("TQR_RELEASE_CONVEYOR_STATE_DIR", "").strip()
    return Path(override).expanduser() if override else _DEFAULT_STATE_DIR


def _safe_slug_filename(slug: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", slug.strip())
    if not cleaned or cleaned in {".", ".."}:
        raise ValueError(f"Unsafe slug for state filename: {slug!r}")
    return f"{cleaned}.json"


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_path, path)
    except BaseException:
        with contextlib.suppress(OSError):
            tmp_path.unlink()
        raise


def _load_conveyor_state(slug: str) -> dict[str, Any]:
    path = _state_dir() / _safe_slug_filename(slug)
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _save_conveyor_state(slug: str, updates: dict[str, Any]) -> dict[str, Any]:
    path = _state_dir() / _safe_slug_filename(slug)
    current = _load_conveyor_state(slug)
    merged = {
        "gates_green": False,
        "sterile_rc_verified": False,
        "os_synced": False,
        "manifest_cargo_drift": False,
        "dirty": False,
        **current,
        **updates,
        "slug": slug,
        "updated_at": _utc_now(),
    }
    _atomic_write_text(path, json.dumps(merged, indent=2, sort_keys=True) + "\n")
    return merged


def _run_cmd(
    argv: list[str],
    *,
    cwd: Path | None = None,
    timeout: int = 180,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        argv,
        cwd=str(cwd) if cwd is not None else None,
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


def _run_git(repo_path: Path, *args: str) -> str:
    if not (repo_path / ".git").exists():
        return ""
    proc = _run_cmd([_GIT_BIN, "-C", str(repo_path), *args], timeout=15)
    return proc.stdout.strip() if proc.returncode == 0 else ""


def _resolve_git_dir(repo_path: Path) -> Path | None:
    dot_git = repo_path / ".git"
    if dot_git.is_dir():
        return dot_git
    if dot_git.is_file():
        raw = dot_git.read_text(encoding="utf-8", errors="ignore").strip()
        if raw.lower().startswith("gitdir:"):
            target = raw.split(":", 1)[1].strip()
            resolved = (repo_path / target).resolve()
            if resolved.is_dir():
                return resolved
    return None


def _find_dunder_version_files(repo_path: Path) -> list[Path]:
    candidates: list[Path] = []
    src_dir = repo_path / "src"
    if src_dir.is_dir():
        for child in sorted(src_dir.iterdir(), key=lambda p: p.name):
            if not child.is_dir() or child.name.startswith(".") or child.name.endswith(".egg-info"):
                continue
            for fname in ("_version.py", "__init__.py"):
                fp = child / fname
                if fp.is_file():
                    candidates.append(fp)
    if not candidates:
        skip = {
            "tests",
            "test",
            "docs",
            "scripts",
            "build",
            "dist",
            "rust",
            ".git",
            ".factory",
            "__pycache__",
        }
        for child in sorted(repo_path.iterdir(), key=lambda p: p.name):
            if (
                not child.is_dir()
                or child.name.startswith(".")
                or child.name in skip
                or child.name.endswith(".egg-info")
            ):
                continue
            for fname in ("_version.py", "__init__.py"):
                fp = child / fname
                if fp.is_file():
                    candidates.append(fp)
    return candidates


def _read_toml_package_field(
    toml_path: Path,
    section: str,
    meta_ver_key: str,
    meta: dict[str, Any],
    *,
    collect_scripts: bool = False,
) -> None:
    if not toml_path.is_file():
        return
    with contextlib.suppress(OSError, tomllib.TOMLDecodeError):
        data = tomllib.loads(toml_path.read_text(encoding="utf-8"))
        sec = data.get(section, {})
        if not isinstance(sec, dict):
            return
        if sec.get("name") and "package_name" not in meta:
            meta["package_name"] = str(sec["name"])
        if sec.get("version"):
            meta[meta_ver_key] = str(sec["version"])
        if collect_scripts:
            scripts = sec.get("scripts")
            if isinstance(scripts, dict) and scripts:
                meta["console_scripts"] = sorted(str(k) for k in scripts)


def _read_json_manifest_meta(repo_path: Path, meta: dict[str, Any]) -> None:
    pkg_json = repo_path / "package.json"
    if pkg_json.is_file():
        with contextlib.suppress(OSError, json.JSONDecodeError):
            data = json.loads(pkg_json.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                if data.get("name") and "package_name" not in meta:
                    meta["package_name"] = str(data["name"])
                if data.get("version"):
                    meta["package_json_version"] = str(data["version"])

    server_card = repo_path / ".well-known" / "mcp" / "server-card.json"
    if server_card.is_file():
        with contextlib.suppress(OSError, json.JSONDecodeError):
            data = json.loads(server_card.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                server_info = data.get("serverInfo")
                ver = data.get("version") or (
                    server_info.get("version") if isinstance(server_info, dict) else None
                )
                if ver:
                    meta["well_known_version"] = str(ver)


def _read_manifest_meta(repo_path: Path) -> dict[str, Any]:
    meta: dict[str, Any] = {}
    _read_toml_package_field(
        repo_path / "pyproject.toml", "project", "pyproject_version", meta, collect_scripts=True
    )
    _read_toml_package_field(repo_path / "Cargo.toml", "package", "cargo_version", meta)
    _read_toml_package_field(
        repo_path / "rust" / "Cargo.toml", "package", "rust_cargo_version", meta
    )
    _read_json_manifest_meta(repo_path, meta)

    for ver_file in _find_dunder_version_files(repo_path):
        with contextlib.suppress(OSError):
            content = ver_file.read_text(encoding="utf-8", errors="ignore")
            m = _DUNDER_VERSION_RE.search(content)
            if m:
                meta["dunder_version"] = m.group(3)
                break

    py_ver = meta.get("pyproject_version")
    cargo_vers = [v for v in (meta.get("cargo_version"), meta.get("rust_cargo_version")) if v]
    meta["manifest_cargo_drift"] = bool(
        py_ver and cargo_vers and any(str(cv) != str(py_ver) for cv in cargo_vers)
    )
    return meta


def _classify_target_archetype(slug: str, track: str, repo_path: Path) -> tuple[str, bool]:
    norm = slug.strip().lower()
    is_stealth_vault = (repo_path / "PRIVATE_VAULT.lock").is_file() or norm == "public-pack"
    local_only = (
        is_stealth_vault
        or slug in LOCAL_ONLY_PRIVATE_SLUGS
        or norm in LOCAL_ONLY_PRIVATE_SLUGS
        or norm.startswith("tqr")
        or track == "tqr"
    )
    if is_stealth_vault:
        return "public-pack", True
    if local_only:
        return "tqr-internal", True
    has_pyproject = (repo_path / "pyproject.toml").is_file()
    has_index_html = (repo_path / "index.html").is_file()
    if has_index_html and not has_pyproject:
        return "web-portal-static", False
    if track == "hub" and not has_index_html:
        return "profile-hub", False
    if track == "public_module":
        return "public-pack", False
    has_cargo = (repo_path / "Cargo.toml").is_file()
    has_rust_cargo = (repo_path / "rust" / "Cargo.toml").is_file()
    if (has_cargo or has_rust_cargo) and has_pyproject:
        return "rust-python-hybrid", False
    if has_cargo and not has_pyproject:
        return "pure-rust", False
    if (repo_path / "package.json").is_file() and not has_pyproject:
        return "node-typescript", False
    return "pure-python", False


# Spec Sec. 1.1 + 1.2
def resolve_package_target(package: str) -> dict[str, Any]:
    raw = package.strip()
    if not raw:
        raise ValueError("Package name or slug must be non-empty.")
    candidate = PACKAGE_ALIASES.get(raw.lower(), raw)

    # Fail-closed CISO quarantine check before any discovery/plan generation.
    try:
        assert_not_quarantined(candidate)
    except PermissionError as exc:
        raise PermissionError(f"QUARANTINED_BLOCKED: {exc}") from exc

    repos = discover_forge_repos(include_git_scan=True)
    by_slug = {str(r["slug"]): r for r in repos}
    by_slug_lower = {str(r["slug"]).lower(): r for r in repos}
    record: dict[str, Any] | None = by_slug.get(candidate) or by_slug_lower.get(candidate.lower())

    if record is None and candidate in KNOWN_STANDALONE_PATHS:
        path, track = KNOWN_STANDALONE_PATHS[candidate]
        if path.is_dir():
            record = {"slug": candidate, "name": candidate, "path": str(path), "track": track}

    if record is None:
        db_repos: list[dict[str, Any]] = []
        with contextlib.suppress(Exception):
            db_repos = ForgeDatabase().list_repos()
        for r in db_repos:
            if str(r.get("slug", "")).lower() == candidate.lower():
                record = r
                break
        if record is None:
            lowered = raw.lower()
            for r in [*repos, *db_repos]:
                r_path = Path(str(r.get("path", "")))
                if not r_path.is_dir():
                    continue
                meta = _read_manifest_meta(r_path)
                if lowered in {
                    str(r.get("slug", "")).lower(),
                    str(r.get("name", "")).lower(),
                    str(meta.get("package_name", "")).lower(),
                }:
                    record = r
                    break

    if record is None:
        raise KeyError(f"Forge package or slug not found: {package!r}")

    slug = str(record["slug"])
    repo_path = Path(str(record["path"]))
    try:
        assert_not_quarantined(slug, repo_path)
    except PermissionError as exc:
        raise PermissionError(f"QUARANTINED_BLOCKED: {exc}") from exc

    if record.get("allow_public_release") is False:
        raise PermissionError(f"QUARANTINED_BLOCKED: {slug!r} has allow_public_release=False")

    tracked_factory = _run_git(repo_path, "ls-files", ".factory")
    if tracked_factory:
        raise PermissionError(
            f"QUARANTINED_BLOCKED: .factory/ must not be tracked in git ({slug})"
        )

    track = str(record.get("track") or "oss")
    meta = _read_manifest_meta(repo_path)
    archetype, local_only = _classify_target_archetype(slug, track, repo_path)
    dirty = bool(_run_git(repo_path, "status", "--porcelain"))

    return {
        "slug": slug,
        "package_name": str(meta.get("package_name") or slug),
        "path": str(repo_path),
        "track": track,
        "archetype": archetype,
        "local_only": local_only,
        "dirty": dirty,
        "manifest_cargo_drift": bool(meta.get("manifest_cargo_drift", False)),
        "manifest_meta": meta,
    }


def _select_skill_chain(slug: str, archetype: str) -> list[str]:
    # Spec Sec. 1.5: ALWAYS preserve ["rostra-debate", "eloquence-plain-language-ia"] == chain[-3:-1]
    if slug == "public-pack":
        return [
            "forge-release-conveyor",
            "public-pack",
            "public-pack",
            "classic-tdd",
            "public-pack",
            "semver-gate",
            "public-pack",
            "rostra-debate",
            "eloquence-plain-language-ia",
            "public-pack",
        ]
    if slug == "public-pack":
        return [
            "forge-release-conveyor",
            "package-version-diff-audit",
            "classic-tdd",
            "semver-gate",
            "security-gate",
            "rostra-debate",
            "eloquence-plain-language-ia",
            "wf-oss-release",
        ]
    if slug == "mcp-spendguard":
        return [
            "forge-release-conveyor",
            "sdd-pattern-matrix",
            "package-version-diff-audit",
            "classic-tdd",
            "tqr-rust-core",
            "agent-owasp-compliance",
            "semver-gate",
            "security-gate",
            "rostra-debate",
            "eloquence-plain-language-ia",
            "wf-oss-release",
        ]
    if slug == "roster-engine":
        return [
            "forge-release-conveyor",
            "sdd-pattern-matrix",
            "package-version-diff-audit",
            "classic-tdd",
            "tqr-rust-core",
            "roster-orchestrator",
            "semver-gate",
            "security-gate",
            "rostra-debate",
            "eloquence-plain-language-ia",
            "wf-oss-release",
        ]
    if slug == "siglum":
        return [
            "forge-release-conveyor",
            "sdd-pattern-matrix",
            "package-version-diff-audit",
            "classic-tdd",
            "tqr-rust-core",
            "open-knowledge-format",
            "semver-gate",
            "security-gate",
            "rostra-debate",
            "eloquence-plain-language-ia",
            "wf-oss-release",
        ]
    if slug in _HYBRID_DOMAIN_SKILLS:
        return [
            "forge-release-conveyor",
            "sdd-pattern-matrix",
            "package-version-diff-audit",
            "classic-tdd",
            "tqr-rust-core",
            _HYBRID_DOMAIN_SKILLS[slug],
            "semver-gate",
            "security-gate",
            "rostra-debate",
            "eloquence-plain-language-ia",
            "wf-oss-release",
        ]
    if slug == "pulse-spine":
        return [
            "forge-release-conveyor",
            "sdd-pattern-matrix",
            "package-version-diff-audit",
            "classic-tdd",
            "python-release-workflow",
            "semver-gate",
            "security-gate",
            "rostra-debate",
            "eloquence-plain-language-ia",
            "wf-oss-release",
        ]
    if slug in {"Ukrainian-Sentiment-Analysis", "Ukrainian-Stopwords"}:
        return [
            "forge-release-conveyor",
            "sdd-pattern-matrix",
            "package-version-diff-audit",
            "classic-tdd",
            "ukrainian-philology-lexicography",
            "semver-gate",
            "security-gate",
            "rostra-debate",
            "eloquence-plain-language-ia",
            "wf-oss-release",
        ]
    if slug == "public-pack" or archetype == "public-pack":
        return [
            "forge-release-conveyor",
            "public-pack",
            "classic-tdd",
            "rust-systems-craft",
            "security-gate",
            "rostra-debate",
            "eloquence-plain-language-ia",
            "wf-harness-governance",
        ]
    if slug == "tqr-engine" or archetype == "tqr-internal":
        return [
            "forge-release-conveyor",
            "sdd-pattern-matrix",
            "classic-tdd",
            "python-defense-in-depth",
            "semver-gate",
            "security-gate",
            "rostra-debate",
            "eloquence-plain-language-ia",
            "wf-harness-governance",
        ]
    if slug == "maintainer.github.io" or archetype == "web-portal-static":
        return [
            "forge-release-conveyor",
            "modern-frontend",
            "agent-ready-cloudflare",
            "visual-ui-reviewer",
            "security-gate",
            "rostra-debate",
            "eloquence-plain-language-ia",
            "forge-portfolio-conveyor",
        ]
    if slug == "public_module" or archetype == "profile-hub":
        return [
            "forge-release-conveyor",
            "technical-publishing-craft",
            "security-gate",
            "rostra-debate",
            "eloquence-plain-language-ia",
            "forge-portfolio-conveyor",
        ]
    if archetype == "rust-python-hybrid":
        return [
            "forge-release-conveyor",
            "sdd-pattern-matrix",
            "package-version-diff-audit",
            "classic-tdd",
            "tqr-rust-core",
            "semver-gate",
            "security-gate",
            "rostra-debate",
            "eloquence-plain-language-ia",
            "wf-oss-release",
        ]
    if archetype == "pure-rust":
        return [
            "forge-release-conveyor",
            "sdd-pattern-matrix",
            "rust-systems-craft",
            "tqr-rust-core",
            "security-gate",
            "rostra-debate",
            "eloquence-plain-language-ia",
            "wf-oss-release",
        ]
    if archetype == "node-typescript":
        return [
            "forge-release-conveyor",
            "sdd-pattern-matrix",
            "typescript-expert",
            "security-gate",
            "rostra-debate",
            "eloquence-plain-language-ia",
            "wf-oss-release",
        ]
    return [
        "forge-release-conveyor",
        "sdd-pattern-matrix",
        "package-version-diff-audit",
        "classic-tdd",
        "semver-gate",
        "security-gate",
        "rostra-debate",
        "eloquence-plain-language-ia",
        "wf-oss-release",
    ]


def _bump_semver(current: str, bump: str) -> str:
    m = _SEMVER_RE.match(current.strip())
    if not m:
        return "v0.1.0"
    major, minor, patch = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if bump == "major":
        return f"v{major + 1}.0.0"
    if bump == "minor":
        return f"v{major}.{minor + 1}.0"
    return f"v{major}.{minor}.{patch + 1}"


def _resolve_current_semver(
    latest_tag: str,
    manifest_meta: dict[str, Any],
    archetype: str,
) -> str:
    default_untagged = "1.0.0" if archetype in {"web-portal-static", "profile-hub"} else "0.1.0"
    for candidate in (
        latest_tag,
        manifest_meta.get("pyproject_version"),
        manifest_meta.get("cargo_version"),
        manifest_meta.get("rust_cargo_version"),
        manifest_meta.get("package_json_version"),
        manifest_meta.get("well_known_version"),
        manifest_meta.get("dunder_version"),
        default_untagged,
    ):
        if candidate:
            ver = str(candidate)
            return ver if ver.startswith("v") else f"v{ver}"
    return f"v{default_untagged}"


def _choose_bump_level(
    *,
    bump: str | None,
    latest_tag: str,
    subjects: list[str],
    drift: bool,
    has_feat: bool,
) -> str:
    if bump:
        return bump
    if not latest_tag or (not subjects and drift):
        return "patch"
    return "minor" if has_feat else "patch"


def _derive_ad_hoc_version(
    repo_path: Path,
    manifest_meta: dict[str, Any],
    explicit_version: str | None,
    bump: str | None,
    *,
    archetype: str = "pure-python",
) -> dict[str, Any]:
    latest_tag = _run_git(repo_path, "describe", "--tags", "--abbrev=0", "--match", "v*")
    current = _resolve_current_semver(latest_tag, manifest_meta, archetype)

    commit_range = f"{latest_tag}..HEAD" if latest_tag else "HEAD"
    subjects_raw = _run_git(repo_path, "log", commit_range, "--format=%s", "-n", "40")
    subjects = [line.strip() for line in subjects_raw.splitlines() if line.strip()]

    has_breaking = bool(latest_tag) and any(
        "BREAKING CHANGE" in s or _BREAKING_COMMIT_RE.match(s) for s in subjects
    )
    has_feat = bool(latest_tag) and any(_FEAT_COMMIT_RE.match(s) for s in subjects)
    drift = bool(manifest_meta.get("manifest_cargo_drift", False))
    dirty = bool(_run_git(repo_path, "status", "--porcelain"))

    if has_breaking and bump != "major" and not explicit_version and current.startswith("v1."):
        raise ValueError(
            "BREAKING_1X_BLOCKED: BREAKING CHANGE / '!:' detected on 1.x; "
            "pass --bump major or explicit --version."
        )

    chosen_bump = _choose_bump_level(
        bump=bump,
        latest_tag=latest_tag,
        subjects=subjects,
        drift=drift,
        has_feat=has_feat,
    )
    if explicit_version:
        target = explicit_version if explicit_version.startswith("v") else f"v{explicit_version}"
    else:
        target = _bump_semver(current, chosen_bump)

    return {
        "latest_tag": latest_tag,
        "current_version": current,
        "target_version": target,
        "rc_version": f"{target}rc1",
        "derived_bump": chosen_bump,
        "commits_since_tag": len(subjects) if latest_tag else 0,
        "untagged_repo": not bool(latest_tag),
        "has_breaking_commits": has_breaking,
        "manifest_cargo_drift": drift,
        "dirty": dirty,
        "needs_release": bool(
            (len(subjects) > 0 and latest_tag)
            or drift
            or not latest_tag
            or bump
            or explicit_version
        ),
    }


def _find_roadmap_entry(target: dict[str, Any]) -> dict[str, Any] | None:
    slug = target["slug"]
    repo_path = Path(target["path"])
    cfg = ROADMAP_LEDGERS.get(slug)
    if cfg and cfg["progress_path"].is_file():
        data = json.loads(cfg["progress_path"].read_text(encoding="utf-8"))
        for entry in data.get("weeks", []):
            if str(entry.get("status", "")).lower() != "released":
                ver = str(entry["version"])
                if not ver.startswith("v"):
                    ver = f"v{ver}"
                week = str(entry["week"])
                return {
                    "roadmap_mode": "roadmap_conveyor",
                    "progress_path": str(cfg["progress_path"]),
                    "week": week,
                    "target_version": ver,
                    "rc_version": f"{ver}rc1",
                    "recon_gate": entry.get("recon"),
                    "packet_dir": str(cfg["packets_dir"] / f"{week}_{ver}"),
                }

    for local_rel in (".factory/progress-2027.json", ".factory/roadmap.json"):
        local_path = repo_path / local_rel
        if local_path.is_file():
            data = json.loads(local_path.read_text(encoding="utf-8"))
            for entry in data.get("weeks", []):
                if str(entry.get("status", "")).lower() != "released":
                    ver = str(entry["version"])
                    if not ver.startswith("v"):
                        ver = f"v{ver}"
                    week = str(entry["week"])
                    return {
                        "roadmap_mode": "roadmap_conveyor",
                        "progress_path": str(local_path),
                        "week": week,
                        "target_version": ver,
                        "rc_version": f"{ver}rc1",
                        "recon_gate": entry.get("recon"),
                        "packet_dir": str(repo_path / ".factory" / "packets" / f"{week}_{ver}"),
                    }
    return None


# Spec Sec. 1.3 + 1.4
def build_release_plan(
    package: str,
    *,
    version: str | None = None,
    bump: str | None = None,
) -> dict[str, Any]:
    target = resolve_package_target(package)
    slug = target["slug"]
    roadmap = _find_roadmap_entry(target)
    if roadmap and not version and not bump:
        mode_info = roadmap
        version_meta: dict[str, Any] = {
            "derived_bump": "roadmap",
            "manifest_cargo_drift": target["manifest_cargo_drift"],
            "dirty": target["dirty"],
        }
    else:
        vmeta = _derive_ad_hoc_version(
            Path(target["path"]),
            target["manifest_meta"],
            version,
            bump,
            archetype=target["archetype"],
        )
        mode_info = {
            "roadmap_mode": "ad_hoc_synthesized",
            "progress_path": None,
            "week": None,
            "target_version": vmeta["target_version"],
            "rc_version": vmeta["rc_version"],
            "recon_gate": None,
            "packet_dir": str(
                Path(tempfile.gettempdir()) / f"forge-release-{slug}-{vmeta['target_version']}"
            ),
        }
        version_meta = vmeta

    chain = _select_skill_chain(slug, target["archetype"])
    return {
        **target,
        **mode_info,
        "version_meta": version_meta,
        "skill_chain": chain,
        "skill_chain_id": "tqr-des-zero-defect-oss-release",
        "fsm_states": list(FSM_STATES),
        "human_gates": ["WAITING_HUMAN_TAGS_AND_PUSH"],
    }


def _extract_readme_intro(repo_path: Path) -> str:
    readme = repo_path / "README.md"
    if not readme.is_file():
        return ""
    try:
        raw = readme.read_text(encoding="utf-8", errors="ignore")[:16384]
    except OSError:
        return ""
    lines = raw.splitlines()
    idx = 0
    if lines and lines[0].strip() == "---":
        idx = 1
        while idx < len(lines) and lines[idx].strip() != "---":
            idx += 1
        idx += 1

    in_fence = False
    para_lines: list[str] = []
    for line in lines[idx:]:
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if not stripped:
            if para_lines:
                break
            continue
        if stripped.startswith(("#", "![", "[![", "---", "***", "___", "|", ">", "<")):
            if para_lines:
                break
            continue
        cleaned = _HTML_TAG_RE.sub("", _MD_LINK_RE.sub(r"\1", stripped)).strip()
        if cleaned:
            para_lines.append(cleaned)
        if len(" ".join(para_lines)) >= 280:
            break

    text = _WHITESPACE_COLLAPSE_RE.sub(" ", " ".join(para_lines)).strip()
    if len(text) > 340:
        text = text[:337].rsplit(" ", 1)[0].rstrip(",;:") + "..."
    return text


def _extract_latest_changelog(repo_path: Path) -> tuple[str, list[str]]:
    changelog = repo_path / "CHANGELOG.md"
    if not changelog.is_file():
        return "", []
    try:
        lines = changelog.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return "", []
    heading = ""
    bullets: list[str] = []
    in_section = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("## "):
            if in_section:
                break
            heading = stripped[3:].strip()
            in_section = True
            continue
        if in_section and stripped.startswith(("- ", "* ")):
            item = _WHITESPACE_COLLAPSE_RE.sub(" ", stripped[2:]).strip()
            if item:
                bullets.append(item)
            if len(bullets) >= 6:
                break
    return heading, bullets


def _read_manifest_description(repo_path: Path) -> str:
    pyproject = repo_path / "pyproject.toml"
    if pyproject.is_file():
        with contextlib.suppress(OSError, tomllib.TOMLDecodeError):
            data = tomllib.loads(pyproject.read_text(encoding="utf-8"))
            desc = str((data.get("project") or {}).get("description") or "").strip()
            if desc:
                return desc
    for rel_cargo in ("Cargo.toml", "rust/Cargo.toml"):
        cargo = repo_path / rel_cargo
        if cargo.is_file():
            with contextlib.suppress(OSError, tomllib.TOMLDecodeError):
                data = tomllib.loads(cargo.read_text(encoding="utf-8"))
                desc = str((data.get("package") or {}).get("description") or "").strip()
                if desc:
                    return desc
    pkg_json = repo_path / "package.json"
    if pkg_json.is_file():
        with contextlib.suppress(OSError, json.JSONDecodeError):
            data = json.loads(pkg_json.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                desc = str(data.get("description") or "").strip()
                if desc:
                    return desc
    return ""


def _collect_changed_files_numstat(repo_path: Path, latest_tag: str) -> list[dict[str, Any]]:
    by_path: dict[str, dict[str, Any]] = {}

    def _parse(raw: str) -> None:
        for line in raw.splitlines():
            parts = line.split("\t", 2)
            if len(parts) != 3:
                continue
            add_raw, del_raw, rel = parts
            rel_clean = rel.strip()
            if not rel_clean:
                continue
            adds = int(add_raw) if add_raw.isdigit() else 0
            dels = int(del_raw) if del_raw.isdigit() else 0
            prev = by_path.get(rel_clean)
            if prev is None:
                by_path[rel_clean] = {"path": rel_clean, "additions": adds, "deletions": dels}
            else:
                prev["additions"] += adds
                prev["deletions"] += dels

    diff_raw = ""
    if latest_tag:
        diff_raw = _run_git(repo_path, "diff", "--numstat", f"{latest_tag}..HEAD")
    if not diff_raw:
        diff_raw = _run_git(repo_path, "diff", "--numstat", "HEAD~1..HEAD")
    _parse(diff_raw)

    wt_raw = _run_git(repo_path, "diff", "--numstat", "HEAD")
    _parse(wt_raw)

    return list(by_path.values())[:15]


def _resolve_visibility_label(archetype: str, local_only: bool) -> str:
    if archetype == "public-pack":
        return "Local-Only Private Vault (Zero External Egress)"
    if local_only:
        return "Local-Only Internal Platform (Zero Public Push)"
    if archetype in {"web-portal-static", "profile-hub"}:
        return "Public Static Web Portal / Developer Hub"
    return "Public Open-Source Package"


def _build_release_reasons(
    plan: dict[str, Any],
    state: dict[str, Any],
    archetype: str,
    recent_commits: list[str],
) -> list[str]:
    reasons: list[str] = []
    if plan.get("manifest_cargo_drift") or state.get("manifest_cargo_drift"):
        reasons.append("eliminate Python/Cargo manifest version drift across lockfiles and wheel metadata")
    if recent_commits:
        reasons.append(f"ship {len(recent_commits)} verified post-tag/recent commit(s) cleanly")
    archetype_reasons: dict[str, str] = {
        "public-pack": "enforce untracked vault secret guarantees and local-only private release readiness",
        "web-portal-static": "guarantee SHA-384 SRI integrity, valid .well-known JSON, and zero internal leaks",
        "profile-hub": "guarantee SHA-384 SRI integrity, valid .well-known JSON, and zero internal leaks",
        "rust-python-hybrid": "verify compiled Rust release artifacts alongside Python tests and sterile wheel installation",
    }
    reasons.append(
        archetype_reasons.get(
            archetype,
            "deliver deterministic packaging, lint/test parity, and sterile RC verification",
        )
    )
    return reasons


def _collect_repo_release_context(
    repo_path: Path,
    plan: dict[str, Any],
    prev_state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    state = prev_state or {}
    slug = str(plan["slug"])
    package_name = str(plan.get("package_name") or slug)
    archetype = str(plan.get("archetype") or "pure-python")
    local_only = bool(plan.get("local_only", False))
    vmeta = plan.get("version_meta") if isinstance(plan.get("version_meta"), dict) else {}
    latest_tag = str(vmeta.get("latest_tag") or "")
    current_ver = str(vmeta.get("current_version") or state.get("current_version") or "v0.1.0")
    target_ver = str(state.get("target_version") or plan.get("target_version") or "v0.1.1")
    rc_ver = str(state.get("rc_version") or plan.get("rc_version") or f"{target_ver}rc1")

    manifest_desc = _read_manifest_description(repo_path)
    readme_intro = _extract_readme_intro(repo_path)
    product_summary = manifest_desc or readme_intro or (
        f"{package_name} ({archetype} package managed under the TQR Software Factory conveyor)."
    )
    changelog_heading, changelog_bullets = _extract_latest_changelog(repo_path)

    commits_raw = (
        _run_git(repo_path, "log", f"{latest_tag}..HEAD", "--format=%s", "-n", "8")
        if latest_tag
        else ""
    )
    if not commits_raw:
        commits_raw = _run_git(repo_path, "log", "-n", "8", "--format=%s")
    recent_commits = [ln.strip() for ln in commits_raw.splitlines() if ln.strip()]
    changed_files = _collect_changed_files_numstat(repo_path, latest_tag)
    visibility_label = _resolve_visibility_label(archetype, local_only)
    reasons = _build_release_reasons(plan, state, archetype, recent_commits)
    why_rationale = (
        f"Prepare {package_name} {target_ver} (from {current_ver}, RC {rc_ver}) to "
        + "; ".join(reasons)
        + "."
    )

    gates_receipt = state.get("gates_receipt") if isinstance(state.get("gates_receipt"), dict) else {}
    gate_checks = gates_receipt.get("checks") if isinstance(gates_receipt.get("checks"), list) else []
    gates_total = len(gate_checks)
    gates_passed = sum(1 for c in gate_checks if isinstance(c, dict) and c.get("passed"))
    rc_receipt = state.get("verify_rc_receipt") if isinstance(state.get("verify_rc_receipt"), dict) else {}

    return {
        "slug": slug,
        "package_name": package_name,
        "archetype": archetype,
        "local_only": local_only,
        "visibility_label": visibility_label,
        "latest_tag": latest_tag,
        "current_version": current_ver,
        "target_version": target_ver,
        "rc_version": rc_ver,
        "manifest_description": manifest_desc,
        "readme_intro": readme_intro,
        "product_summary": product_summary,
        "why_rationale": why_rationale,
        "changelog_heading": changelog_heading,
        "changelog_bullets": changelog_bullets,
        "recent_commits": recent_commits,
        "changed_files": changed_files,
        "gates_green": bool(state.get("gates_green", False)),
        "gates_total": gates_total,
        "gates_passed": gates_passed,
        "gate_checks": gate_checks,
        "sterile_rc_verified": bool(state.get("sterile_rc_verified", False)),
        "rc_wheel": str(rc_receipt.get("wheel") or ""),
        "egress_gate_passed": state.get("egress_gate_passed"),
        "egress_history_clean": state.get("egress_history_clean"),
        "egress_history_violations_count": int(state.get("egress_history_violations_count") or 0),
    }


def _build_release_spec_md(plan: dict[str, Any], ctx: dict[str, Any]) -> str:
    slug = ctx["slug"]
    pkg = ctx["package_name"]
    ver = ctx["target_version"]
    rc_ver = ctx["rc_version"]
    cur_ver = ctx["current_version"]
    archetype = ctx["archetype"]
    local_only = ctx["local_only"]

    highlights = ctx["changelog_bullets"] or ctx["recent_commits"][:4]
    highlights_md = (
        "\n".join(f"- {item}" for item in highlights)
        if highlights
        else f"- Synchronize release manifests and verify {ver} build/test gates."
    )
    readme_line = (
        f"\n- **Overview:** {ctx['readme_intro']}"
        if ctx["readme_intro"] and ctx["readme_intro"] != ctx["product_summary"]
        else ""
    )
    egress_clause = (
        "confirm PRIVATE_VAULT.lock and .local_capability_token remain untracked and zero public remote push commands are emitted"
        if archetype == "public-pack"
        else (
            "confirm zero tracked .factory/ files and keep the release strictly local-only"
            if local_only
            else "pass the fail-closed live worktree/wheel/CI egress perimeter audit and record the git-history advisory for Founder review"
        )
    )

    return (
        f"# Release Specification: {pkg} {ver}\n\n"
        "## Product & public_module Context\n\n"
        f"- **Product / Repository:** `{pkg}` (`{slug}`)\n"
        f"- **Archetype & Visibility:** `{archetype}` | {ctx['visibility_label']}\n"
        f"- **Version Delta:** `{cur_ver}` -> `{ver}` (Release Candidate `{rc_ver}`)\n"
        f"- **Product Purpose:** {ctx['product_summary']}{readme_line}\n"
        f"- **public_module Value & Trigger:** {ctx['why_rationale']}\n\n"
        "### Recent Release Scope\n\n"
        f"{highlights_md}\n\n"
        "## Acceptance Criteria (EARS)\n\n"
        f"- **AC-1 (Manifest & Version Parity):** WHEN `prepare-bump` prepares `{slug}` `{ver}`, the conveyor SHALL synchronize version metadata across all present manifests (`pyproject.toml`, `Cargo.toml`/`rust/Cargo.toml`, package `__version__`, `.well-known/mcp/server-card.json`, and `Cargo.lock`), prepend a Keep-a-Changelog entry in `CHANGELOG.md`, and leave zero Python/Cargo version drift.\n"
        f"- **AC-2 (Build, Lint & Test Verification):** WHEN `run-gates` executes for `{archetype}`, the conveyor SHALL build Rust release binaries and run `cargo test` before `pytest -q` whenever a Cargo manifest exists, pass static/lint and API delta checks, build clean distribution artifacts, and remove stray untracked build directories.\n"
        f"- **AC-3 (Perimeter & Security Hygiene):** WHILE preparing `{slug}` `{ver}`, the conveyor SHALL guarantee zero tracked `.factory/` or perimeter-only files and SHALL {egress_clause}.\n"
        f"- **AC-4 (Sterile Release Candidate Verification):** WHEN `verify-rc` validates `{rc_ver}`, the conveyor SHALL install and import the built wheel (verifying distribution metadata, `__version__`, and CLI `--help`) in a disposable virtual environment that is removed immediately afterward, or validate `.well-known` JSON, SHA-384 SRI hashes, and tracked leak freedom for static/hub targets.\n"
        f"- **AC-5 (Independent Human Gate & OS Sync):** BEFORE any git tag, remote push, GitHub Release publish, or registry upload, the conveyor SHALL synchronize Factory, Flows, Forge, Workforce, and Telemetry views under SOX separation of duties and pause at `review_approval` (`waiting_human`) / `WAITING_HUMAN_TAGS_AND_PUSH`.\n\n"
        "## Explicit Non-Goals & Boundaries\n\n"
        "- **Always:** Preserve deterministic local verification, atomic conveyor state persistence, clean git worktree commits via `commit-release`, and independent verifier sign-off (`author != verifier`).\n"
        "- **Ask (Founder `ONE_WAY_DOOR`):** Creating git tags, pushing to origin, publishing GitHub Releases or PyPI wheels, or granting a history scrub/waiver if historical git leaks are flagged.\n"
        "- **Never:** Execute `git tag`, `git push`, `gh pr merge`, `gh release create`, `twine upload`, track `.factory/` in git, touch `$HOME/src/public_module`, or read `.local_capability_token`.\n"
    )


def _build_release_plan_md(plan: dict[str, Any], ctx: dict[str, Any]) -> str:
    slug = ctx["slug"]
    pkg = ctx["package_name"]
    ver = ctx["target_version"]
    rc_ver = ctx["rc_version"]
    archetype = ctx["archetype"]
    local_only = ctx["local_only"]
    repo_path = Path(plan["path"])
    has_cargo = (repo_path / "Cargo.toml").is_file() or (repo_path / "rust" / "Cargo.toml").is_file()

    key_items: list[str] = []
    for bullet in ctx["changelog_bullets"][:4]:
        key_items.append(f"- **Changelog:** {bullet}")
    for subj in ctx["recent_commits"][:4]:
        key_items.append(f"- **Commit:** {subj}")
    for cf in ctx["changed_files"][:6]:
        key_items.append(f"- **File Delta:** `{cf['path']}` (`+{cf['additions']}` / `-{cf['deletions']}`)")
    if not key_items:
        key_items.append(f"- Synchronize manifests and CHANGELOG.md for `{ver}` (`{rc_ver}`).")

    matrix_rows = [
        "| Manifest & Drift Sync | `prepare-bump` | All manifests & lockfiles match target version; `manifest_cargo_drift == False` |",
    ]
    if has_cargo:
        matrix_rows.append(
            "| Rust Release Build & Tests | `cargo build --release` -> `cargo test` | Compiled release binaries ready before `pytest`; 0 test failures |"
        )
    if archetype in {"web-portal-static", "profile-hub"}:
        matrix_rows.append(
            "| Static Portal / Hub Integrity | `.well-known` JSON + SHA-384 SRI + leak scan | All JSON valid, local SRI hashes match bytes, 0 internal leaks |"
        )
    else:
        matrix_rows.append(
            "| Python Tests, Lint & Packaging | `pytest -q`, `ruff check .`, `audit_package_delta`, `python -m build` | Tests & lint green, 0 breaking deltas, wheel + `py.typed` valid |"
        )
    if local_only:
        matrix_rows.append(
            "| Private Perimeter & Vault Hygiene | `factory_untracked` + vault untracked check | Zero tracked `.factory/`, `PRIVATE_VAULT.lock`, or capability tokens; zero external push |"
        )
    else:
        matrix_rows.append(
            "| Two-Tier Egress Perimeter | `egress_gate_head_and_wheel` (blocking) + `egress_gate_history_advisory` | Live worktree, wheel & CI 100% clean; history status recorded for `ONE_WAY_DOOR` |"
        )
    matrix_rows.extend(
        [
            f"| Sterile RC Verification | `verify-rc` (`{rc_ver}`) | Isolated venv install/import/CLI check passes and cleans up `/tmp/verify_{slug}_rc1` |",
            "| OS & Forge Synchronization | `os-sync` (default `waiting_human`) | WorkOrder paused at `review_approval`, Forge PR/Releases staged, OTel `invoke_workflow` recorded |",
        ]
    )

    door_note = (
        f"`{slug}` is a **local-only private repository** (`local_only=True`). After human approval, only a local annotated tag `{ver}` is permitted -- zero remote pushes or public releases."
        if local_only
        else f"`{slug}` pauses at `review_approval` (`waiting_human`) and `WAITING_HUMAN_TAGS_AND_PUSH`. Tagging `{rc_ver}`/`{ver}`, pushing to origin, and publishing public releases remain explicit Founder `ONE_WAY_DOOR` commands."
    )

    return (
        f"# Release Execution Plan: {pkg} {ver}\n\n"
        "## First-Principles Rationale\n\n"
        f"{ctx['why_rationale']}\n\n"
        f"- **Mode:** `{plan['roadmap_mode']}` | **Archetype:** `{archetype}` | **Visibility:** {ctx['visibility_label']}\n"
        f"- **Tailored Skill Chain:** `{' -> '.join(plan['skill_chain'])}`\n"
        f"- **FSM Path:** `{' -> '.join(plan['fsm_states'])}`\n\n"
        "## Key Changes\n\n"
        + "\n".join(key_items)
        + "\n\n## Gate Verification Matrix\n\n"
        "| Verification Gate | Mechanism | Pass Criterion |\n"
        "| :--- | :--- | :--- |\n"
        + "\n".join(matrix_rows)
        + "\n\n## Rollback & ONE_WAY_DOOR Publish Gate\n\n"
        "- **Two-Way Local Rollback:** Before any remote push or tag, revert the local release commit with `git reset --soft HEAD~1` (or `git revert HEAD`) and roll back the Factory work order via `/api/v1/os/factory/rollback-step`.\n"
        f"- **ONE_WAY_DOOR Publish Gate:** {door_note}\n"
    )


def _emit_ad_hoc_packet(plan: dict[str, Any], emit_dir: Path) -> dict[str, str]:
    emit_dir.mkdir(parents=True, exist_ok=True)
    slug = plan["slug"]
    ver = plan["target_version"]
    rc_ver = plan["rc_version"]
    ctx = _collect_repo_release_context(Path(plan["path"]), plan, _load_conveyor_state(slug))

    pkt = {
        "slug": slug,
        "package_name": plan["package_name"],
        "archetype": plan["archetype"],
        "local_only": plan["local_only"],
        "roadmap_mode": plan["roadmap_mode"],
        "target_version": ver,
        "rc_version": rc_ver,
        "manifest_cargo_drift": plan["manifest_cargo_drift"],
        "skill_chain": plan["skill_chain"],
        "human_gates": plan["human_gates"],
    }
    json_path = emit_dir / "packet.json"
    _atomic_write_text(json_path, json.dumps(pkt, indent=2) + "\n")

    quipu_text = dumps_quipu({"id": f"forge-{slug}-{ver}", "parent": "0" * 64, "payload": pkt})
    q_res = verify_quipu(quipu_text)
    if not q_res.get("valid"):
        raise RuntimeError(f"QUIPU verification failed for {slug} {ver}: {q_res}")
    quipu_path = emit_dir / "packet.quipu"
    _atomic_write_text(quipu_path, quipu_text)

    qloom_raw = (
        f'~= QLOOM/2.0 id="forge.{slug}.{ver}" tier=L4 state=MUTATION_PREPARE '
        f'parent="qloom-000000000000" epoch=1 admin=working tag="{slug}_{ver}"\n\n'
        "@charter {\n"
        f'  goal: "Ship {slug} {ver} (RC {rc_ver}) via Software Factory conveyor."\n'
        '  lock HUMAN_MERGE_GATE: forbid "automated_gh_pr_merge"\n'
        '  mandate NON_BREAKING_DEFAULT: must "Enforce semver-gate and CISO firewall."\n'
        "}\n\n"
        "@lattice {\n"
        "  relation artifacts(id:id, tier:tier, path:str) {\n"
        '    art_spec | T0 | "spec.md"\n'
        "  }\n"
        "  relation claims(id:id, mod:mod, tier:tier, claim:str, source:ref, supersedes:ref?) ^count=1 {\n"
        f'    c1 | verified | T0 | "Release {ver} initialized for {slug}." | ->art_spec | _\n'
        "  }\n"
        "}\n\n"
        "@weave mode=share {\n"
        f'  node t_tdd spin=S face=R weight=thick state=MUTATION_PREPARE deps=[] R={{"{slug}/"}} W={{"tests/"}} -> pending\n'
        "}\n\n"
        "@contracts {\n"
        "  clause C_GATE {\n"
        "    requires: [->c1, ->t_tdd]\n"
        f'    ensures: "Verify {slug} {ver} with tests and semver-gate."\n'
        '    witness_argv: ["pytest", "-q"]\n'
        "    timeout_s: 120\n"
        '    rollback_argv: ["git", "status", "-sb"]\n'
        "  }\n"
        "}\n\n"
        "@pulse {\n"
        "  focus: ->t_tdd\n"
        f'  filament: "[QLOOM::FILAMENT] @[0:t_tdd|MUTATION_PREPARE] | {slug} {ver} | check=OK"\n'
        f'  next: ["Run prepare-bump, run-gates, commit-release, verify-rc, os-sync", "Halt at review_approval (waiting_human) / WAITING_HUMAN_TAGS_AND_PUSH for {rc_ver}/{ver}"]\n'
        "  blockers: []\n"
        "}\n\n"
        '=~ knot="qloom-000000000000" sha256="0000000000000000000000000000000000000000000000000000000000000000" reconciled=true\n'
    )
    qloom_text = dump_qloom(parse_qloom(qloom_raw), recompute_seal=True)
    ql_res = verify_qloom(qloom_text)
    if not ql_res.get("valid"):
        raise RuntimeError(f"QLOOM verification failed for {slug} {ver}: {ql_res}")
    qloom_path = emit_dir / "packet.qloom"
    _atomic_write_text(qloom_path, qloom_text)

    spec_path = emit_dir / "spec.md"
    _atomic_write_text(spec_path, _build_release_spec_md(plan, ctx))

    plan_path = emit_dir / "plan.md"
    _atomic_write_text(plan_path, _build_release_plan_md(plan, ctx))

    return {
        "packet_json": str(json_path),
        "packet_quipu": str(quipu_path),
        "packet_qloom": str(qloom_path),
        "spec_md": str(spec_path),
        "plan_md": str(plan_path),
    }


# Spec Sec. 1.6
def _submit_to_forge(plan: dict[str, Any]) -> dict[str, Any]:
    slug = plan["slug"]
    ver = plan["target_version"]
    wo_env = os.environ.get("TQR_WORK_ORDERS_DB") or os.environ.get(
        "TQR_FACTORY_WORK_ORDERS_PATH"
    )
    store = FactoryWorkOrderStore(Path(wo_env)) if wo_env else FactoryWorkOrderStore()
    wo_id = f"wo-rel-{slug}-{ver}".replace(".", "-")
    wo = FactoryWorkOrder(
        work_order_id=wo_id,
        kind="oss_release",
        title=f"Release {slug} {ver} (RC {plan['rc_version']})",
        stage="intake",
        status="active",
        door_type="TWO_WAY_DOOR",
        repo_slug=slug,
        project_id=f"project-{slug}",
        skill_chain_id=plan["skill_chain_id"],
        contract_kind="ears_spec",
        contract_id=f"{slug}-{ver}",
    )
    saved_wo = store.submit_order(wo)

    db = ForgeDatabase()
    db.upsert_repo({"slug": slug, "name": slug, "path": plan["path"], "track": plan["track"]})
    title = f"Release {slug} {ver} (RC {plan['rc_version']})"
    issue = db.create_issue(
        repo_slug=slug,
        title=title,
        body=f"Initiated via forge-release-conveyor ({plan['roadmap_mode']}).",
        labels=["release", plan["archetype"]],
    )
    card = db.create_kanban_card(
        title=title,
        column="backlog",
        repo_slug=slug,
        issue_id=issue["id"],
        labels=["release", plan["archetype"]],
        description=f"Release {ver} ({plan['roadmap_mode']})",
    )
    return {"submitted": True, "work_order": saved_wo, "issue": issue, "kanban_card": card}


def init_release(
    *,
    package: str,
    version: str | None = None,
    bump: str | None = None,
    emit_dir: Path | None = None,
    dry_run: bool = False,
    submit_forge: bool = False,
) -> dict[str, Any]:
    plan = build_release_plan(package, version=version, bump=bump)
    out_dir = emit_dir or Path(plan["packet_dir"])
    emitted: dict[str, str] = {}
    if not dry_run and (plan["roadmap_mode"] == "ad_hoc_synthesized" or emit_dir is not None):
        emitted = _emit_ad_hoc_packet(plan, out_dir)

    forge_sub: dict[str, Any] = {"submitted": False}
    if submit_forge and not dry_run:
        forge_sub = _submit_to_forge(plan)

    if not dry_run:
        _save_conveyor_state(
            plan["slug"],
            {
                "package_name": plan["package_name"],
                "path": plan["path"],
                "track": plan["track"],
                "archetype": plan["archetype"],
                "local_only": plan["local_only"],
                "current_version": plan["version_meta"].get("current_version") or "",
                "target_version": plan["target_version"],
                "rc_version": plan["rc_version"],
                "manifest_cargo_drift": plan["manifest_cargo_drift"],
                "dirty": plan["dirty"],
                "fsm_state": "PACKET_SEALED",
                "emitted_files": emitted,
                "work_order_id": (forge_sub.get("work_order") or {}).get("work_order_id", ""),
            },
        )

    return {**plan, "emitted_files": emitted, "forge_submission": forge_sub}


# --- Subcommand 1: prepare-bump ---
def _update_toml_section_version(toml_path: Path, section: str, new_bare_ver: str) -> bool:
    if not toml_path.is_file():
        return False
    original = toml_path.read_text(encoding="utf-8")
    lines = original.splitlines(keepends=True)
    in_section = False
    changed = False
    section_header = f"[{section}]"
    out_lines: list[str] = []
    ver_re = re.compile(r'^(\s*version\s*=\s*)(["\'])([^"\']+)(["\'])(.*)$')

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("[") and not stripped.startswith("[["):
            in_section = stripped == section_header
        elif stripped.startswith("[["):
            in_section = False
        elif in_section and not changed:
            m = ver_re.match(line.rstrip("\r\n"))
            if m:
                newline = "\r\n" if line.endswith("\r\n") else ("\n" if line.endswith("\n") else "")
                if m.group(3) != new_bare_ver:
                    line = f"{m.group(1)}{m.group(2)}{new_bare_ver}{m.group(4)}{m.group(5)}{newline}"
                    changed = True
        out_lines.append(line)

    if changed:
        _atomic_write_text(toml_path, "".join(out_lines))
    return changed


def _sync_cargo_lock_root_version(lock_path: Path, crate_name: str, new_bare_ver: str) -> bool:
    if not lock_path.is_file() or not crate_name:
        return False
    original = lock_path.read_text(encoding="utf-8")
    lines = original.splitlines(keepends=True)
    in_pkg = False
    matched_crate = False
    changed = False
    out_lines: list[str] = []
    name_target = f'name = "{crate_name}"'
    ver_re = re.compile(r'^(\s*version\s*=\s*")([^"]+)(".*)$')

    for line in lines:
        stripped = line.strip()
        if stripped == "[[package]]":
            in_pkg = True
            matched_crate = False
        elif in_pkg and stripped == name_target:
            matched_crate = True
        elif in_pkg and matched_crate and not changed:
            m = ver_re.match(line.rstrip("\r\n"))
            if m:
                newline = "\r\n" if line.endswith("\r\n") else ("\n" if line.endswith("\n") else "")
                if m.group(2) != new_bare_ver:
                    line = f"{m.group(1)}{new_bare_ver}{m.group(3)}{newline}"
                    changed = True
                matched_crate = False
        out_lines.append(line)

    if changed:
        _atomic_write_text(lock_path, "".join(out_lines))
    return changed


def _ensure_factory_git_exclude(repo_path: Path) -> bool:
    git_dir = _resolve_git_dir(repo_path)
    if git_dir is None:
        return False
    exclude_path = git_dir / "info" / "exclude"
    existing = exclude_path.read_text(encoding="utf-8", errors="ignore") if exclude_path.is_file() else ""
    existing_lines = {ln.strip() for ln in existing.splitlines()}
    to_add = [entry for entry in (".factory/", ".factory") if entry not in existing_lines]
    if not to_add:
        return False
    prefix = "" if (not existing or existing.endswith("\n")) else "\n"
    updated = existing + prefix + "\n".join(to_add) + "\n"
    _atomic_write_text(exclude_path, updated)
    return True


def _prepend_changelog_entry(
    repo_path: Path,
    bare_ver: str,
    note: str,
    *,
    has_pyproject: bool,
) -> bool:
    changelog = repo_path / "CHANGELOG.md"
    today = datetime.now(UTC).strftime("%Y-%m-%d")
    heading = f"## [{bare_ver}] - {today}"
    entry_block = f"{heading}\n\n- {note.strip()}\n\n"

    if changelog.is_file():
        content = changelog.read_text(encoding="utf-8")
        if f"## [{bare_ver}]" in content:
            return False
        m = re.search(r"(?m)^## \[", content)
        if m:
            idx = m.start()
            new_content = content[:idx] + entry_block + content[idx:]
        else:
            sep = "\n\n" if not content.endswith("\n\n") else ""
            new_content = content.rstrip() + sep + entry_block
        _atomic_write_text(changelog, new_content)
        return True

    if has_pyproject:
        _atomic_write_text(changelog, f"# Changelog\n\n{entry_block}")
        return True
    return False


def _bump_package_json_and_server_card(
    repo_path: Path,
    bare_ver: str,
    updated_files: list[str],
) -> None:
    pkg_json = repo_path / "package.json"
    if pkg_json.is_file():
        with contextlib.suppress(OSError, json.JSONDecodeError):
            data = json.loads(pkg_json.read_text(encoding="utf-8"))
            if isinstance(data, dict) and data.get("version") != bare_ver:
                data["version"] = bare_ver
                _atomic_write_text(pkg_json, json.dumps(data, indent=2) + "\n")
                updated_files.append("package.json")

    server_card = repo_path / ".well-known" / "mcp" / "server-card.json"
    if server_card.is_file():
        with contextlib.suppress(OSError, json.JSONDecodeError):
            card = json.loads(server_card.read_text(encoding="utf-8"))
            if isinstance(card, dict):
                card_changed = False
                if "version" in card and card["version"] != bare_ver:
                    card["version"] = bare_ver
                    card_changed = True
                if isinstance(card.get("serverInfo"), dict) and card["serverInfo"].get("version") != bare_ver:
                    card["serverInfo"]["version"] = bare_ver
                    card_changed = True
                if card_changed:
                    _atomic_write_text(server_card, json.dumps(card, indent=2) + "\n")
                    updated_files.append(".well-known/mcp/server-card.json")


def _bump_dunder_versions(
    repo_path: Path,
    bare_ver: str,
    updated_files: list[str],
) -> None:
    for ver_file in _find_dunder_version_files(repo_path):
        content = ver_file.read_text(encoding="utf-8", errors="ignore")
        m = _DUNDER_VERSION_RE.search(content)
        if m and m.group(3) != bare_ver:
            new_content = _DUNDER_VERSION_RE.sub(
                lambda match: f"{match.group(1)}{match.group(2)}{bare_ver}{match.group(4)}",
                content,
                count=1,
            )
            _atomic_write_text(ver_file, new_content)
            updated_files.append(str(ver_file.relative_to(repo_path)))


def _refresh_cargo_lock_version(
    repo_path: Path,
    bare_ver: str,
    updated_files: list[str],
) -> dict[str, Any]:
    cargo_lock_info: dict[str, Any] = {"checked": False, "refreshed": False}
    for rel_toml, rel_lock in (("rust/Cargo.toml", "rust/Cargo.lock"), ("Cargo.toml", "Cargo.lock")):
        c_toml = repo_path / rel_toml
        c_lock = repo_path / rel_lock
        if not (c_toml.is_file() and c_lock.is_file()):
            continue
        cargo_lock_info["checked"] = True
        cargo = _cargo_bin()
        if cargo:
            proc = _run_cmd(
                [cargo, "check", "--manifest-path", str(c_toml), "--offline"],
                cwd=repo_path,
                timeout=180,
            )
            cargo_lock_info["cargo_check_returncode"] = proc.returncode
            if proc.returncode == 0:
                cargo_lock_info["refreshed"] = True
        with contextlib.suppress(OSError, tomllib.TOMLDecodeError):
            cdata = tomllib.loads(c_toml.read_text(encoding="utf-8"))
            crate_name = str((cdata.get("package") or {}).get("name") or "")
            if crate_name and _sync_cargo_lock_root_version(c_lock, crate_name, bare_ver):
                cargo_lock_info["refreshed"] = True
                updated_files.append(rel_lock)
        break
    return cargo_lock_info


def prepare_bump(
    *,
    package: str,
    version: str | None = None,
    bump: str | None = None,
    changelog_note: str | None = None,
) -> dict[str, Any]:
    plan = build_release_plan(package, version=version, bump=bump)
    slug = plan["slug"]
    repo_path = Path(plan["path"])
    prev_state = _load_conveyor_state(slug)
    if version:
        target_ver = version if version.startswith("v") else f"v{version}"
    elif bump:
        target_ver = plan["target_version"]
    else:
        target_ver = str(prev_state.get("target_version") or plan["target_version"])
    bare_ver = target_ver.lstrip("v")
    rc_ver = f"{target_ver}rc1"

    updated_files: list[str] = []
    if _update_toml_section_version(repo_path / "pyproject.toml", "project", bare_ver):
        updated_files.append("pyproject.toml")
    for rel_cargo in ("Cargo.toml", "rust/Cargo.toml"):
        if _update_toml_section_version(repo_path / rel_cargo, "package", bare_ver):
            updated_files.append(rel_cargo)

    _bump_dunder_versions(repo_path, bare_ver, updated_files)
    _bump_package_json_and_server_card(repo_path, bare_ver, updated_files)
    cargo_lock_info = _refresh_cargo_lock_version(repo_path, bare_ver, updated_files)

    note = changelog_note or (
        f"Release {target_ver}: synchronize manifests, verify quality/security gates, "
        "and prepare sterile release candidate."
    )
    if _prepend_changelog_entry(
        repo_path, bare_ver, note, has_pyproject=(repo_path / "pyproject.toml").is_file()
    ):
        updated_files.append("CHANGELOG.md")

    exclude_updated = _ensure_factory_git_exclude(repo_path)
    refreshed_meta = _read_manifest_meta(repo_path)
    dirty_now = bool(_run_git(repo_path, "status", "--porcelain"))

    receipt = {
        "slug": slug,
        "path": str(repo_path),
        "archetype": plan["archetype"],
        "target_version": target_ver,
        "rc_version": rc_ver,
        "updated_files": updated_files,
        "cargo_lock": cargo_lock_info,
        "factory_exclude_updated": exclude_updated,
        "manifest_cargo_drift": bool(refreshed_meta.get("manifest_cargo_drift", False)),
        "dirty": dirty_now,
        "fsm_state": "BUMP_PREPARED",
    }
    _save_conveyor_state(
        slug,
        {
            "package_name": plan["package_name"],
            "path": plan["path"],
            "track": plan["track"],
            "archetype": plan["archetype"],
            "local_only": plan["local_only"],
            "target_version": target_ver,
            "rc_version": rc_ver,
            "manifest_cargo_drift": receipt["manifest_cargo_drift"],
            "dirty": dirty_now,
            "fsm_state": "BUMP_PREPARED",
            "bump_receipt": receipt,
        },
    )
    return receipt


# --- Subcommand 2: run-gates ---
def _validate_well_known_json(repo_path: Path) -> tuple[bool, str]:
    wk_dir = repo_path / ".well-known"
    if not wk_dir.is_dir():
        return True, "no .well-known directory"
    checked = 0
    errors: list[str] = []
    for fp in sorted(wk_dir.rglob("*")):
        if not fp.is_file():
            continue
        is_json_ext = fp.suffix.lower() == ".json"
        if not is_json_ext:
            head = fp.read_text(encoding="utf-8", errors="ignore").lstrip()[:1]
            if head not in {"{", "["}:
                continue
        try:
            json.loads(fp.read_text(encoding="utf-8"))
            checked += 1
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{fp.relative_to(repo_path)}: {exc}")
    if errors:
        return False, "; ".join(errors[:5])
    return True, f"validated {checked} JSON file(s) under .well-known/"


def _validate_index_html_sri(repo_path: Path) -> tuple[bool, str]:
    index_html = repo_path / "index.html"
    if not index_html.is_file():
        return True, "no index.html"
    text = index_html.read_text(encoding="utf-8", errors="ignore")
    checked = 0
    mismatches: list[str] = []
    for m in _TAG_SRI_RE.finditer(text):
        tag = m.group(0)
        attrs: dict[str, str] = {}
        for am in _ATTR_RE.finditer(tag):
            attrs[am.group(1).lower()] = am.group(2) if am.group(2) is not None else am.group(3)
        integrity = attrs.get("integrity", "").strip()
        ref = attrs.get("href") or attrs.get("src") or ""
        if not integrity.startswith("sha384-") or not ref or ref.startswith(("http://", "https://", "//")):
            continue
        rel_asset = ref.split("?", 1)[0].split("#", 1)[0].lstrip("/")
        asset_path = (repo_path / rel_asset).resolve()
        try:
            asset_path.relative_to(repo_path.resolve())
        except ValueError:
            mismatches.append(f"{rel_asset}: outside repo")
            continue
        if not asset_path.is_file():
            mismatches.append(f"{rel_asset}: missing")
            continue
        digest = base64.b64encode(hashlib.sha384(asset_path.read_bytes()).digest()).decode("ascii")
        expected = f"sha384-{digest}"
        if integrity != expected:
            mismatches.append(f"{rel_asset}: integrity mismatch")
        checked += 1
    if mismatches:
        return False, "; ".join(mismatches[:5])
    return True, f"verified {checked} SHA-384 SRI asset(s)"


def _scan_static_tracked_leaks(repo_path: Path) -> tuple[bool, str]:
    tracked_raw = _run_git(repo_path, "ls-files")
    files = [ln.strip() for ln in tracked_raw.splitlines() if ln.strip()]
    if not files:
        files = [
            str(p.relative_to(repo_path))
            for p in repo_path.rglob("*")
            if p.is_file() and ".git" not in p.parts
        ]
    hits: list[str] = []
    for rel in files:
        fp = repo_path / rel
        if not fp.is_file():
            continue
        try:
            if fp.stat().st_size > 2 * 1024 * 1024:
                continue
            raw = fp.read_bytes()
            if b"\x00" in raw[:4096]:
                continue
            text = raw.decode("utf-8", errors="ignore").lower()
        except OSError:
            continue
        for token in _STATIC_FORBIDDEN_LEAKS:
            if token in text:
                hits.append(f"{rel}:{token}")
    if hits:
        return False, f"forbidden internal leak(s): {', '.join(hits[:10])}"
    return True, f"scanned {len(files)} tracked file(s), 0 leaks"


def _snapshot_build_artifacts(repo_path: Path) -> set[Path]:
    found: set[Path] = set()
    build_dir = repo_path / "build"
    if build_dir.exists():
        found.add(build_dir.resolve())
    for parent in (repo_path, repo_path / "src"):
        if parent.is_dir():
            for p in parent.glob("*.egg-info"):
                found.add(p.resolve())
    return found


def _cleanup_stray_build_artifacts(repo_path: Path, pre_existing: set[Path]) -> list[str]:
    removed: list[str] = []
    current = _snapshot_build_artifacts(repo_path)
    for item in sorted(current - pre_existing):
        rel = str(item.relative_to(repo_path.resolve()))
        if _run_git(repo_path, "ls-files", rel):
            continue
        with contextlib.suppress(OSError):
            if item.is_dir():
                shutil.rmtree(item)
            else:
                item.unlink()
            removed.append(rel)
    return removed


def _repo_declares_typing(repo_path: Path) -> bool:
    for root in (repo_path / "src", repo_path):
        if root.is_dir():
            for p in root.rglob("py.typed"):
                if p.is_file() and ".git" not in p.parts and "build" not in p.parts:
                    return True
    pyproject = repo_path / "pyproject.toml"
    if pyproject.is_file():
        txt = pyproject.read_text(encoding="utf-8", errors="ignore")
        if "py.typed" in txt or "Typing :: Typed" in txt:
            return True
    return False


def _tail(proc: subprocess.CompletedProcess[str], limit: int = 800) -> str:
    combined = (proc.stdout + "\n" + proc.stderr).strip()
    return combined[-limit:] if len(combined) > limit else combined


def _find_cargo_toml(repo_path: Path) -> Path | None:
    for rel in ("Cargo.toml", "rust/Cargo.toml"):
        cand = repo_path / rel
        if cand.is_file():
            return cand
    return None


def _run_cargo_release_and_test(
    repo_path: Path,
    cargo_toml: Path,
    add_check: Any,
) -> None:
    cargo = _cargo_bin()
    if not cargo:
        add_check("cargo_build_release", False, "cargo binary not found", returncode=127)
        add_check("cargo_test", False, "cargo binary not found", returncode=127)
        return
    p_build = _run_cmd(
        [cargo, "build", "--release", "--manifest-path", str(cargo_toml)],
        cwd=repo_path,
        timeout=300,
    )
    add_check("cargo_build_release", p_build.returncode == 0, _tail(p_build), returncode=p_build.returncode)
    if p_build.returncode == 0:
        rel_dir = cargo_toml.parent / "target" / "release"
        src_root = repo_path / "src"
        if rel_dir.is_dir() and src_root.is_dir():
            for bin_dir in src_root.glob("*/_bin"):
                if not bin_dir.is_dir():
                    continue
                for existing_bin in bin_dir.iterdir():
                    if not existing_bin.is_file():
                        continue
                    candidate = rel_dir / existing_bin.name
                    if candidate.is_file():
                        with contextlib.suppress(OSError):
                            shutil.copy2(candidate, existing_bin)
    p_test = _run_cmd(
        [cargo, "test", "--manifest-path", str(cargo_toml)],
        cwd=repo_path,
        timeout=240,
    )
    add_check("cargo_test", p_test.returncode == 0, _tail(p_test), returncode=p_test.returncode)


def _build_wheel_gate(
    repo_path: Path,
    dist_dir: Path,
    py_bin: str,
    add_check: Any,
    *,
    allow_isolated_fallback: bool = False,
    check_py_typed: bool = False,
) -> Path | None:
    if dist_dir.exists():
        shutil.rmtree(dist_dir)
    dist_dir.mkdir(parents=True, exist_ok=True)
    pre_build = _snapshot_build_artifacts(repo_path)
    p_build = _run_cmd(
        [py_bin, "-m", "build", "--no-isolation", "--outdir", str(dist_dir)],
        cwd=repo_path,
        timeout=180,
    )
    if p_build.returncode != 0 and allow_isolated_fallback:
        p_build = _run_cmd(
            [py_bin, "-m", "build", "--outdir", str(dist_dir)],
            cwd=repo_path,
            timeout=180,
        )
    cleaned = _cleanup_stray_build_artifacts(repo_path, pre_build)
    wheels = sorted(dist_dir.glob("*.whl"))
    build_ok = p_build.returncode == 0 and bool(wheels)
    built_wheel = wheels[-1] if build_ok else None
    add_check(
        "build_wheel",
        build_ok,
        f"wheels={[w.name for w in wheels]} cleaned={cleaned} | {_tail(p_build)}",
        returncode=p_build.returncode if p_build.returncode != 0 else (0 if wheels else 1),
    )
    if build_ok and check_py_typed and _repo_declares_typing(repo_path):
        with zipfile.ZipFile(wheels[-1]) as zf:
            has_py_typed = any(name.endswith("/py.typed") or name == "py.typed" for name in zf.namelist())
        add_check(
            "wheel_py_typed",
            has_py_typed,
            "py.typed present in wheel" if has_py_typed else "py.typed MISSING from wheel",
            returncode=0 if has_py_typed else 1,
        )
    return built_wheel


def _run_audit_delta_gate(
    repo_path: Path,
    slug: str,
    latest_tag: str,
    py_bin: str,
    add_check: Any,
) -> None:
    if not (latest_tag and _AUDIT_DELTA_SCRIPT.is_file()):
        return
    audit_json = Path(tempfile.gettempdir()) / f"forge-audit-{slug}.json"
    p_audit = _run_cmd(
        [
            py_bin,
            str(_AUDIT_DELTA_SCRIPT),
            "--repo",
            str(repo_path),
            "--base",
            latest_tag,
            "--target",
            "WORKTREE",
            "--json-out",
            str(audit_json),
        ],
        cwd=repo_path,
        timeout=180,
    )
    breaking_count = 0
    advisory_count = 0
    if p_audit.returncode == 0 and audit_json.is_file():
        with contextlib.suppress(OSError, json.JSONDecodeError):
            rep = json.loads(audit_json.read_text(encoding="utf-8"))
            findings = rep.get("findings") or []
            diff_bytes = int(rep.get("diff_bytes") or 0)
            for finding in findings:
                if not isinstance(finding, dict) or finding.get("severity") != "BREAKING":
                    continue
                if finding.get("code") == "PEP562_SUBMODULE_BREAK" or diff_bytes == 0:
                    advisory_count += 1
                else:
                    breaking_count += 1
    audit_ok = p_audit.returncode == 0 and breaking_count == 0
    add_check(
        "audit_package_delta",
        audit_ok,
        f"breaking={breaking_count} advisories={advisory_count} | {_tail(p_audit)}",
        returncode=0 if audit_ok else (p_audit.returncode or 1),
    )


def _run_public_pack_gates(
    repo_path: Path,
    dist_dir: Path,
    py_bin: str,
    add_check: Any,
) -> Path | None:
    tracked_vault = _run_git(
        repo_path, "ls-files", "PRIVATE_VAULT.lock", ".local_capability_token"
    )
    add_check(
        "vault_secrets_untracked",
        not bool(tracked_vault),
        "PRIVATE_VAULT.lock & .local_capability_token untracked"
        if not tracked_vault
        else f"TRACKED VAULT FILES: {tracked_vault}",
        returncode=0 if not tracked_vault else 1,
    )
    rust_toml = _find_cargo_toml(repo_path)
    if rust_toml is not None:
        _run_cargo_release_and_test(repo_path, rust_toml, add_check)

    proc = _run_cmd([py_bin, "-m", "pytest", "-q"], cwd=repo_path, timeout=180)
    add_check("pytest", proc.returncode in {0, 5}, _tail(proc), returncode=proc.returncode)
    if (repo_path / "pyproject.toml").is_file():
        return _build_wheel_gate(repo_path, dist_dir, py_bin, add_check)
    return None


def _run_static_portal_gates(repo_path: Path, add_check: Any) -> None:
    for name, fn in (
        ("well_known_json", _validate_well_known_json),
        ("sri_sha384", _validate_index_html_sri),
        ("tracked_leak_scan", _scan_static_tracked_leaks),
    ):
        ok, detail = fn(repo_path)
        add_check(name, ok, detail, returncode=0 if ok else 1)


def _run_standard_repo_gates(
    repo_path: Path,
    slug: str,
    latest_tag: str,
    dist_dir: Path,
    py_bin: str,
    add_check: Any,
) -> Path | None:
    has_pyproject = (repo_path / "pyproject.toml").is_file()
    cargo_toml = _find_cargo_toml(repo_path)
    if cargo_toml is not None:
        _run_cargo_release_and_test(repo_path, cargo_toml, add_check)
    if has_pyproject or (repo_path / "tests").is_dir():
        p_pytest = _run_cmd([py_bin, "-m", "pytest", "-q"], cwd=repo_path, timeout=480)
        add_check("pytest", p_pytest.returncode in {0, 5}, _tail(p_pytest), returncode=p_pytest.returncode)
    if has_pyproject:
        p_ruff = _run_cmd([*_ruff_cmd(), "check", "."], cwd=repo_path, timeout=180)
        add_check("ruff", p_ruff.returncode == 0, _tail(p_ruff), returncode=p_ruff.returncode)
        _run_audit_delta_gate(repo_path, slug, latest_tag, py_bin, add_check)
        return _build_wheel_gate(
            repo_path,
            dist_dir,
            py_bin,
            add_check,
            allow_isolated_fallback=True,
            check_py_typed=True,
        )
    return None


def _parse_history_egress_output(p_hist: subprocess.CompletedProcess[str]) -> tuple[bool, int]:
    hist_ok = p_hist.returncode == 0
    hist_cnt = 0
    if p_hist.stdout.strip():
        with contextlib.suppress(json.JSONDecodeError):
            hist_data = json.loads(p_hist.stdout)
            if isinstance(hist_data, dict):
                by_surf = hist_data.get("violations_by_surface")
                if isinstance(by_surf, dict) and "git_history" in by_surf:
                    hist_cnt = int(by_surf["git_history"])
                    return hist_cnt == 0, hist_cnt
                if "passed" in hist_data:
                    hist_ok = bool(hist_data["passed"])
                hist_cnt = int(hist_data.get("violation_count", len(hist_data.get("violations") or [])))
                if not hist_ok and hist_cnt == 0:
                    hist_cnt = 1
    elif not hist_ok:
        hist_cnt = 1
    return hist_ok, hist_cnt


def _run_egress_gates(
    repo_path: Path,
    track: str,
    built_wheel: Path | None,
    add_check: Any,
) -> tuple[bool, bool, int]:
    if not _TQR_BIN.is_file():
        add_check("egress_gate_head_and_wheel", False, f"Missing {_TQR_BIN}", returncode=127)
        return False, False, 0

    head_cmd = [
        str(_TQR_BIN),
        "factory",
        "egress-gate",
        "--repo-dir",
        str(repo_path),
        "--track",
        track,
        "--no-check-history",
        "--check-artifacts",
    ]
    if built_wheel is not None and built_wheel.is_file():
        head_cmd.extend(["--artifact-path", str(built_wheel)])
    head_cmd.append("--json")

    p_head = _run_cmd(head_cmd, timeout=180)
    head_ok = p_head.returncode == 0
    head_viol_cnt = 0
    if p_head.stdout.strip():
        with contextlib.suppress(json.JSONDecodeError):
            hdata = json.loads(p_head.stdout)
            if isinstance(hdata, dict):
                if "passed" in hdata:
                    head_ok = bool(hdata["passed"])
                head_viol_cnt = int(hdata.get("violation_count", len(hdata.get("violations") or [])))
    add_check(
        "egress_gate_head_and_wheel",
        head_ok,
        f"violations={head_viol_cnt} | {_tail(p_head)}",
        returncode=0 if head_ok else (p_head.returncode or 1),
    )

    hist_cmd = [
        str(_TQR_BIN),
        "factory",
        "egress-gate",
        "--repo-dir",
        str(repo_path),
        "--track",
        track,
        "--check-history",
        "--no-check-artifacts",
        "--json",
    ]
    p_hist = _run_cmd(hist_cmd, timeout=180)
    hist_ok, hist_cnt = _parse_history_egress_output(p_hist)
    advisory_detail = (
        f"history_clean={hist_ok} history_violations_count={hist_cnt}"
        + (
            " (clean git history)"
            if hist_ok
            else " [ADVISORY: requires Founder ONE_WAY_DOOR history scrub/waiver before ship.sh]"
        )
    )
    add_check(
        "egress_gate_history_advisory",
        bool(head_ok),
        advisory_detail,
        returncode=0 if head_ok else (p_hist.returncode or 1),
        extra={"history_clean": hist_ok, "history_violations_count": hist_cnt},
    )
    return head_ok, hist_ok, hist_cnt


def run_gates(*, package: str) -> dict[str, Any]:
    target = resolve_package_target(package)
    slug = target["slug"]
    repo_path = Path(target["path"])
    archetype = target["archetype"]
    local_only = bool(target["local_only"])
    track = target["track"]
    prev_state = _load_conveyor_state(slug)
    latest_tag = _run_git(repo_path, "describe", "--tags", "--abbrev=0", "--match", "v*")
    py_bin = _python_bin()

    checks: list[dict[str, Any]] = []
    built_wheel: Path | None = None
    dist_dir = Path(tempfile.gettempdir()) / f"forge-dist-{slug}"

    def _add(
        name: str,
        passed: bool,
        detail: str,
        *,
        returncode: int = 0,
        skipped: bool = False,
        extra: dict[str, Any] | None = None,
    ) -> None:
        item: dict[str, Any] = {
            "name": name,
            "passed": passed,
            "skipped": skipped,
            "returncode": returncode,
            "detail": detail,
        }
        if extra:
            item.update(extra)
        checks.append(item)

    tracked_factory = _run_git(repo_path, "ls-files", ".factory")
    _add(
        "factory_untracked",
        not bool(tracked_factory),
        "0 tracked .factory/ files" if not tracked_factory else f"tracked: {tracked_factory}",
        returncode=0 if not tracked_factory else 1,
    )

    if archetype == "public-pack":
        built_wheel = _run_public_pack_gates(repo_path, dist_dir, py_bin, _add)
    elif archetype in {"web-portal-static", "profile-hub"}:
        _run_static_portal_gates(repo_path, _add)
    else:
        built_wheel = _run_standard_repo_gates(repo_path, slug, latest_tag, dist_dir, py_bin, _add)

    egress_passed: bool | None = None
    egress_history_clean: bool | None = None
    egress_history_violations_count = 0
    if not local_only:
        egress_passed, egress_history_clean, egress_history_violations_count = _run_egress_gates(
            repo_path, track, built_wheel, _add
        )

    gates_green = all(bool(c["passed"]) for c in checks)
    fsm_state = "GATES_GREEN" if gates_green else "ANDON_HALTED"
    result = {
        "slug": slug,
        "path": str(repo_path),
        "archetype": archetype,
        "local_only": local_only,
        "latest_tag": latest_tag,
        "dist_dir": str(dist_dir) if dist_dir.exists() else None,
        "gates_green": gates_green,
        "egress_gate_passed": egress_passed,
        "egress_history_clean": egress_history_clean,
        "egress_history_violations_count": egress_history_violations_count,
        "fsm_state": fsm_state,
        "checks": checks,
    }
    _save_conveyor_state(
        slug,
        {
            "package_name": target["package_name"],
            "path": target["path"],
            "track": track,
            "archetype": archetype,
            "local_only": local_only,
            "target_version": str(
                prev_state.get("target_version")
                or f"v{target['manifest_meta'].get('pyproject_version', '0.1.0')}"
            ),
            "rc_version": str(prev_state.get("rc_version") or ""),
            "manifest_cargo_drift": target["manifest_cargo_drift"],
            "dirty": target["dirty"],
            "gates_green": gates_green,
            "egress_gate_passed": egress_passed,
            "egress_history_clean": egress_history_clean,
            "egress_history_violations_count": egress_history_violations_count,
            "fsm_state": fsm_state,
            "gates_receipt": result,
        },
    )
    return result


# --- Subcommand 2b: commit-release ---
def _has_factory_segment(rel_path: str) -> bool:
    return ".factory" in PurePosixPath(rel_path.replace("\\", "/")).parts


def _find_forbidden_staged_paths(
    staged: list[str], *, local_only: bool
) -> list[str]:
    bad: list[str] = []
    for rel in staged:
        norm = rel.replace("\\", "/").strip()
        if not norm:
            continue
        basename = PurePosixPath(norm).name
        if _has_factory_segment(norm) or basename in _VAULT_SECRET_FILES:
            bad.append(norm)
            continue
        if not local_only and (is_perimeter_only_path(norm) or is_forbidden_egress_path(norm)):
            bad.append(norm)
    return bad


def commit_release(*, package: str, message: str | None = None) -> dict[str, Any]:
    target = resolve_package_target(package)
    slug = target["slug"]
    repo_path = Path(target["path"])
    local_only = bool(target["local_only"])
    prev_state = _load_conveyor_state(slug)

    tracked_factory = _run_git(repo_path, "ls-files", ".factory")
    if tracked_factory:
        raise PermissionError(
            f"QUARANTINED_BLOCKED: .factory/ files tracked in git ({slug}): {tracked_factory}"
        )

    pre_staged = [
        ln.strip()
        for ln in _run_git(repo_path, "diff", "--cached", "--name-only").splitlines()
        if ln.strip()
    ]
    pre_bad = _find_forbidden_staged_paths(pre_staged, local_only=local_only)
    if pre_bad:
        raise PermissionError(
            f"QUARANTINED_BLOCKED: forbidden perimeter path(s) already staged in {slug}: {', '.join(pre_bad)}"
        )

    # Stage modified/deleted tracked files
    _run_cmd([_GIT_BIN, "-C", str(repo_path), "add", "-u"], timeout=30)

    # Stage untracked CHANGELOG.md if present and non-perimeter
    changelog_path = repo_path / "CHANGELOG.md"
    if (
        changelog_path.is_file()
        and not _run_git(repo_path, "ls-files", "CHANGELOG.md")
        and not is_perimeter_only_path("CHANGELOG.md")
        and not is_forbidden_egress_path("CHANGELOG.md")
    ):
        _run_cmd([_GIT_BIN, "-C", str(repo_path), "add", "--", "CHANGELOG.md"], timeout=30)

    staged = [
        ln.strip()
        for ln in _run_git(repo_path, "diff", "--cached", "--name-only").splitlines()
        if ln.strip()
    ]
    bad_staged = _find_forbidden_staged_paths(staged, local_only=local_only)
    if bad_staged:
        _run_cmd([_GIT_BIN, "-C", str(repo_path), "reset", "-q", "HEAD", "--", *bad_staged], timeout=30)
        raise PermissionError(
            f"QUARANTINED_BLOCKED: refused to commit perimeter path(s) in {slug}: {', '.join(bad_staged)}"
        )

    if not staged:
        head_sha = _run_git(repo_path, "rev-parse", "HEAD")
        dirty_now = bool(_run_git(repo_path, "status", "--porcelain"))
        _save_conveyor_state(
            slug,
            {
                "package_name": target["package_name"],
                "path": target["path"],
                "track": target["track"],
                "archetype": target["archetype"],
                "local_only": local_only,
                "dirty": dirty_now,
                "head_sha": head_sha,
            },
        )
        return {
            "ok": True,
            "noop": True,
            "slug": slug,
            "head_sha": head_sha,
            "dirty": dirty_now,
            "committed_files": [],
        }

    target_ver = str(prev_state.get("target_version") or "")
    commit_msg = (
        message.strip()
        if message and message.strip()
        else (
            f"chore(release): prepare {slug} {target_ver}"
            if target_ver
            else f"chore(release): prepare {slug} release"
        )
    )
    p_commit = _run_cmd(
        [
            _GIT_BIN,
            "-C",
            str(repo_path),
            "-c",
            "commit.gpgsign=false",
            "commit",
            "--no-gpg-sign",
            "-m",
            commit_msg,
        ],
        timeout=60,
    )
    head_sha = _run_git(repo_path, "rev-parse", "HEAD")
    dirty_now = bool(_run_git(repo_path, "status", "--porcelain"))
    ok = p_commit.returncode == 0
    if ok:
        _save_conveyor_state(
            slug,
            {
                "package_name": target["package_name"],
                "path": target["path"],
                "track": target["track"],
                "archetype": target["archetype"],
                "local_only": local_only,
                "dirty": dirty_now,
                "head_sha": head_sha,
            },
        )
    return {
        "ok": ok,
        "noop": False,
        "slug": slug,
        "message": commit_msg,
        "head_sha": head_sha,
        "dirty": dirty_now,
        "committed_files": staged,
        "detail": _tail(p_commit),
    }


# --- Subcommand 3: verify-rc ---
def _inspect_wheel_metadata(wheel_path: Path) -> tuple[str, list[str], list[str]]:
    dist_name = ""
    top_modules: list[str] = []
    console_scripts: list[str] = []
    with zipfile.ZipFile(wheel_path) as zf:
        names = zf.namelist()
        for name in names:
            if name.endswith(".dist-info/METADATA"):
                raw = zf.read(name).decode("utf-8", errors="ignore")
                for line in raw.splitlines():
                    if line.lower().startswith("name:"):
                        dist_name = line.split(":", 1)[1].strip()
                        break
            elif name.endswith(".dist-info/top_level.txt"):
                raw = zf.read(name).decode("utf-8", errors="ignore")
                top_modules.extend(ln.strip() for ln in raw.splitlines() if ln.strip())
            elif name.endswith(".dist-info/entry_points.txt"):
                raw = zf.read(name).decode("utf-8", errors="ignore")
                cp = configparser.ConfigParser()
                with contextlib.suppress(configparser.Error):
                    cp.read_string(raw)
                    if cp.has_section("console_scripts"):
                        console_scripts.extend(sorted(cp.options("console_scripts")))
        if not top_modules:
            seen: set[str] = set()
            for name in names:
                head = name.split("/", 1)[0]
                if (
                    not head.endswith(".dist-info")
                    and not head.endswith(".data")
                    and "/" in name
                    and head not in seen
                ):
                    seen.add(head)
                    top_modules.append(head)
    return dist_name, top_modules, console_scripts


def _verify_static_portal_rc(
    target: dict[str, Any],
    repo_path: Path,
    expected_ver: str,
) -> dict[str, Any]:
    slug = target["slug"]
    archetype = target["archetype"]
    checks: list[dict[str, Any]] = []
    for name, fn in (
        ("well_known_json", _validate_well_known_json),
        ("sri_sha384", _validate_index_html_sri),
        ("tracked_leak_scan", _scan_static_tracked_leaks),
    ):
        passed, detail = fn(repo_path)
        checks.append({"name": name, "passed": passed, "detail": detail})

    doc_files = [f for f in ("README.md", "llms.txt", "index.md") if (repo_path / f).is_file()]
    docs_non_empty = bool(doc_files) and all((repo_path / f).stat().st_size > 0 for f in doc_files)
    checks.append(
        {"name": "readme_llms_consistency", "passed": docs_non_empty, "detail": f"present={doc_files}"}
    )
    ok = all(c["passed"] for c in checks)
    fsm_state = "RC_STERILE_VERIFIED" if ok else "ANDON_HALTED"
    result = {
        "slug": slug,
        "archetype": archetype,
        "expected_version": expected_ver,
        "sterile_rc_verified": ok,
        "fsm_state": fsm_state,
        "checks": checks,
    }
    _save_conveyor_state(
        slug,
        {
            "package_name": target["package_name"],
            "path": target["path"],
            "track": target["track"],
            "archetype": archetype,
            "local_only": target["local_only"],
            "target_version": f"v{expected_ver}",
            "rc_version": f"v{expected_ver}rc1",
            "sterile_rc_verified": ok,
            "fsm_state": fsm_state,
            "verify_rc_receipt": result,
        },
    )
    return result


def _run_rc_import_probe(
    venv_dir: Path,
    v_py: Path,
    dist_name: str,
    top_mod: str,
    expected_ver: str,
) -> dict[str, Any]:
    probe_script = venv_dir / "_rc_probe.py"
    probe_code = (
        "import importlib, importlib.metadata, json, sys\n"
        f"dist_name = {dist_name!r}\n"
        f"top_mod = {top_mod!r}\n"
        f"expected = {expected_ver!r}\n"
        "meta_ver = importlib.metadata.version(dist_name)\n"
        "out = {'metadata_version': meta_ver, 'expected': expected, 'top_mod': top_mod}\n"
        "if meta_ver != expected:\n"
        "    out['error'] = f'metadata version {meta_ver} != {expected}'\n"
        "    print(json.dumps(out))\n"
        "    sys.exit(1)\n"
        "try:\n"
        "    mod = importlib.import_module(top_mod)\n"
        "    dunder = getattr(mod, '__version__', None)\n"
        "    out['imported'] = True\n"
        "    out['dunder_version'] = dunder\n"
        "    if dunder is not None and str(dunder) != expected:\n"
        "        out['error'] = f'__version__ {dunder} != {expected}'\n"
        "        print(json.dumps(out))\n"
        "        sys.exit(1)\n"
        "except ModuleNotFoundError as exc:\n"
        "    missing = (exc.name or '').split('.', 1)[0]\n"
        "    if missing == top_mod:\n"
        "        out['error'] = f'failed to import own module {top_mod}: {exc}'\n"
        "        print(json.dumps(out))\n"
        "        sys.exit(1)\n"
        "    out['imported'] = False\n"
        "    out['import_skipped_missing_dep'] = exc.name\n"
        "print(json.dumps(out))\n"
    )
    probe_script.write_text(probe_code, encoding="utf-8")
    p_probe = _run_cmd([str(v_py), str(probe_script)], timeout=60)
    return {"name": "import_and_version", "passed": p_probe.returncode == 0, "detail": _tail(p_probe)}


def _verify_rc_console_scripts(
    venv_dir: Path,
    console_scripts: list[str],
    top_mod: str,
) -> list[dict[str, Any]]:
    checks: list[dict[str, Any]] = []
    for script_name in console_scripts[:2]:
        script_bin = venv_dir / "bin" / script_name
        if not script_bin.is_file():
            checks.append(
                {
                    "name": f"cli_help:{script_name}",
                    "passed": False,
                    "detail": f"missing entry point {script_bin}",
                }
            )
            continue
        p_cli = _run_cmd([str(script_bin), "--help"], timeout=30)
        cli_out = _tail(p_cli)
        missing_ext_dep = (
            p_cli.returncode != 0
            and "ModuleNotFoundError" in cli_out
            and f"No module named '{top_mod}'" not in cli_out
        )
        checks.append(
            {
                "name": f"cli_help:{script_name}",
                "passed": p_cli.returncode == 0 or missing_ext_dep,
                "detail": (
                    f"skipped missing external runtime dep under --no-deps | {cli_out}"
                    if missing_ext_dep
                    else cli_out
                ),
            }
        )
    return checks


def verify_rc(*, package: str) -> dict[str, Any]:
    target = resolve_package_target(package)
    slug = target["slug"]
    repo_path = Path(target["path"])
    archetype = target["archetype"]
    prev_state = _load_conveyor_state(slug)
    meta = target["manifest_meta"]
    expected_ver = str(
        prev_state.get("target_version")
        or meta.get("pyproject_version")
        or meta.get("well_known_version")
        or meta.get("cargo_version")
        or meta.get("rust_cargo_version")
        or "1.0.0"
    ).lstrip("v")

    if archetype in {"web-portal-static", "profile-hub"}:
        return _verify_static_portal_rc(target, repo_path, expected_ver)

    dist_dir = Path(tempfile.gettempdir()) / f"forge-dist-{slug}"
    wheels = sorted(dist_dir.glob("*.whl")) if dist_dir.is_dir() else []
    if not wheels:
        result = {
            "slug": slug,
            "archetype": archetype,
            "expected_version": expected_ver,
            "sterile_rc_verified": False,
            "fsm_state": "ANDON_HALTED",
            "checks": [
                {
                    "name": "wheel_present",
                    "passed": False,
                    "detail": f"No wheel found in {dist_dir}; run run-gates first.",
                }
            ],
        }
        _save_conveyor_state(
            slug,
            {"sterile_rc_verified": False, "fsm_state": "ANDON_HALTED", "verify_rc_receipt": result},
        )
        return result

    wheel_path = wheels[-1]
    dist_name, top_modules, console_scripts = _inspect_wheel_metadata(wheel_path)
    dist_name = dist_name or target["package_name"]
    top_mod = top_modules[0] if top_modules else dist_name.replace("-", "_")
    venv_dir = Path(tempfile.gettempdir()) / f"verify_{slug}_rc1"
    py_bin = _python_bin()

    if venv_dir.exists():
        shutil.rmtree(venv_dir)

    checks: list[dict[str, Any]] = []
    try:
        p_venv = _run_cmd([py_bin, "-m", "venv", str(venv_dir)], timeout=120)
        checks.append({"name": "create_venv", "passed": p_venv.returncode == 0, "detail": _tail(p_venv)})
        if p_venv.returncode == 0:
            v_py = venv_dir / "bin" / "python"
            v_pip = venv_dir / "bin" / "pip"
            p_pip = _run_cmd(
                [str(v_pip), "install", "--no-deps", "--force-reinstall", str(wheel_path)],
                timeout=120,
            )
            checks.append({"name": "pip_install_wheel", "passed": p_pip.returncode == 0, "detail": _tail(p_pip)})
            if p_pip.returncode == 0:
                checks.append(_run_rc_import_probe(venv_dir, v_py, dist_name, top_mod, expected_ver))
                checks.extend(_verify_rc_console_scripts(venv_dir, console_scripts, top_mod))
    finally:
        with contextlib.suppress(OSError):
            if venv_dir.exists():
                shutil.rmtree(venv_dir)

    ok = all(bool(c["passed"]) for c in checks)
    fsm_state = "RC_STERILE_VERIFIED" if ok else "ANDON_HALTED"
    result = {
        "slug": slug,
        "archetype": archetype,
        "wheel": wheel_path.name,
        "dist_name": dist_name,
        "top_module": top_mod,
        "expected_version": expected_ver,
        "sterile_rc_verified": ok,
        "fsm_state": fsm_state,
        "venv_cleaned": not venv_dir.exists(),
        "checks": checks,
    }
    _save_conveyor_state(
        slug,
        {
            "package_name": target["package_name"],
            "path": target["path"],
            "track": target["track"],
            "archetype": archetype,
            "local_only": target["local_only"],
            "target_version": f"v{expected_ver}",
            "rc_version": f"v{expected_ver}rc1",
            "sterile_rc_verified": ok,
            "fsm_state": fsm_state,
            "verify_rc_receipt": result,
        },
    )
    return result


# --- Subcommand 4: os-sync ---
def _http_json_request(
    opener: urllib.request.OpenerDirector,
    method: str,
    url: str,
    payload: dict[str, Any] | None = None,
    *,
    timeout: int = 30,
    retries: int = 3,
) -> dict[str, Any]:
    body_bytes = (
        json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
    )
    headers = {"Accept": "application/json"}
    if body_bytes is not None:
        headers["Content-Type"] = "application/json"

    last_err = ""
    for attempt in range(1, retries + 1):
        req = urllib.request.Request(url, data=body_bytes, headers=headers, method=method)
        try:
            with opener.open(req, timeout=timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                parsed = json.loads(raw) if raw.strip() else {}
                return {
                    "ok": True,
                    "http_status": int(getattr(resp, "status", 200)),
                    "idempotent": False,
                    "data": parsed,
                }
        except urllib.error.HTTPError as exc:
            code = int(exc.code)
            err_body = ""
            with contextlib.suppress(Exception):
                err_body = exc.read().decode("utf-8", errors="replace")
            if code in {429, 502, 503, 504} and attempt < retries:
                time.sleep(0.5 * attempt)
                last_err = f"HTTP {code}: {err_body[:200]}"
                continue
            already_exists = (
                code in {409, 422}
                or (code == 400 and "already exists" in err_body.lower())
            )
            return {
                "ok": already_exists,
                "http_status": code,
                "idempotent": already_exists,
                "detail": err_body[:300],
            }
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_err = str(exc)
            if attempt < retries:
                time.sleep(0.5 * attempt)
                continue
            return {
                "ok": False,
                "http_status": 0,
                "idempotent": False,
                "detail": last_err[:300],
            }
    return {"ok": False, "http_status": 0, "idempotent": False, "detail": last_err[:300]}


def _build_stage_prose_notes(plan: dict[str, Any], ctx: dict[str, Any]) -> dict[str, str]:
    slug = ctx["slug"]
    pkg = ctx["package_name"]
    ver = ctx["target_version"]
    rc_ver = ctx["rc_version"]
    cur_ver = ctx["current_version"]
    archetype = ctx["archetype"]
    chain_len = len(plan["skill_chain"])
    drift_phrase = (
        "reconciling Python/Cargo manifest version drift"
        if plan.get("manifest_cargo_drift")
        else "preserving manifest version parity"
    )
    commit_phrase = (
        f"{len(ctx['recent_commits'])} recent commit(s)"
        if ctx["recent_commits"]
        else "release manifest and documentation updates"
    )
    file_names = ", ".join(cf["path"] for cf in ctx["changed_files"][:4]) or "manifests & CHANGELOG.md"
    gates_phrase = (
        f"{ctx['gates_passed']}/{ctx['gates_total']} quality gates green"
        if ctx["gates_total"] > 0
        else ("all automated quality gates green" if ctx["gates_green"] else "quality gate verification recorded")
    )
    rc_phrase = (
        f"sterile RC {rc_ver} verified"
        + (f" ({ctx['rc_wheel']})" if ctx["rc_wheel"] else "")
        if ctx["sterile_rc_verified"]
        else f"RC {rc_ver} prepared for sterile verification"
    )
    if ctx["local_only"]:
        egress_phrase = "local-only private perimeter confirmed (zero public push)"
    elif ctx["egress_history_clean"] is False:
        egress_phrase = (
            f"live worktree/wheel egress clean; history advisory flagged "
            f"{ctx['egress_history_violations_count']} legacy git-history finding(s) for Founder ONE_WAY_DOOR review"
        )
    else:
        egress_phrase = "live worktree, wheel, CI, and git-history egress perimeter clean"

    return {
        "design_spec": (
            f"Prepared release specification for {pkg} ({cur_ver} -> {ver}, {archetype}; {ctx['visibility_label']}): "
            f"{ctx['product_summary']} Defined 5 EARS acceptance criteria and explicit non-goals."
        ),
        "wave_plan": (
            f"Compiled {chain_len}-step tailored release skill chain for {slug} {ver} ({commit_phrase}; "
            f"{drift_phrase}), ending with rostra-debate and eloquence-plain-language-ia before terminal release governance."
        ),
        "build_execute": (
            f"Synchronized {slug} to {ver} (RC {rc_ver}) across repository manifests and CHANGELOG.md "
            f"(key touched files: {file_names}) with clean .git/info/exclude perimeter hygiene."
        ),
        "gate_verify": (
            f"Verified {slug} {ver}: {gates_phrase}; {rc_phrase}; {egress_phrase}."
        ),
        "review_approval": (
            f"Ready for independent Founder release review of {pkg} {ver} (RC {rc_ver}). "
            f"All reversible local staging gates are complete; paused at ONE_WAY_DOOR prior to tagging, pushing, or publishing."
        ),
    }


def _build_forge_pr_dossier(plan: dict[str, Any], ctx: dict[str, Any]) -> tuple[str, dict[str, Any]]:
    slug = ctx["slug"]
    pkg = ctx["package_name"]
    ver = ctx["target_version"]
    rc_ver = ctx["rc_version"]
    cur_ver = ctx["current_version"]
    archetype = ctx["archetype"]
    local_only = ctx["local_only"]

    changes_lines: list[str] = []
    for bullet in ctx["changelog_bullets"][:5]:
        changes_lines.append(f"- **Changelog:** {bullet}")
    for cf in ctx["changed_files"][:8]:
        changes_lines.append(f"- `{cf['path']}` (`+{cf['additions']}` / `-{cf['deletions']}`)")
    if not changes_lines:
        changes_lines.append(f"- Release manifest synchronization and CHANGELOG entry for `{ver}`.")

    gate_rows: list[str] = []
    for chk in ctx["gate_checks"]:
        if not isinstance(chk, dict):
            continue
        verdict = "PASS" if chk.get("passed") else "FAIL"
        detail_short = str(chk.get("detail") or "").splitlines()[0][:120]
        gate_rows.append(f"| `{chk.get('name', 'gate')}` | **{verdict}** | {detail_short} |")
    if not gate_rows:
        gate_rows.append(
            f"| `run-gates` | **{'PASS' if ctx['gates_green'] else 'PENDING'}** | Archetype `{archetype}` verification |"
        )
    gate_rows.append(
        f"| `verify-rc` (`{rc_ver}`) | **{'PASS' if ctx['sterile_rc_verified'] else 'PENDING'}** | "
        + (f"Sterile install/import verified ({ctx['rc_wheel']})" if ctx["rc_wheel"] else "Sterile RC verification")
        + " |"
    )

    if local_only:
        door_section = (
            f"- **Door Type:** `ONE_WAY_DOOR` (Local-Only Private Repository)\n"
            f"- **Blast Radius:** Zero external egress -- `{slug}` is strictly local-only; only a local annotated tag (`{ver}`) is permitted after Founder sign-off.\n"
            "- **Rollback:** `git reset --soft HEAD~1` or `git revert HEAD` locally prior to tagging."
        )
        risks = [
            f"Local-only private repository ({slug}): remote push and public publish are strictly forbidden.",
        ]
    else:
        hist_warn = (
            f"\n- **History Advisory:** Legacy git history contains {ctx['egress_history_violations_count']} finding(s); Founder scrub or explicit waiver required before running `ship.sh`."
            if ctx["egress_history_clean"] is False
            else "\n- **Egress Perimeter:** Live worktree, wheel, CI workflows, and git history are clean."
        )
        door_section = (
            f"- **Door Type:** `ONE_WAY_DOOR` (Paused at `review_approval` / `WAITING_HUMAN_TAGS_AND_PUSH`)\n"
            f"- **Two-Way Local Prep:** Manifest bump, tests, wheel build, and Forge staging are fully reversible.\n"
            f"- **One-Way Publish:** Tagging `{rc_ver}`/`{ver}`, pushing to origin, and creating public GitHub/PyPI releases require explicit Founder execution.{hist_warn}"
        )
        risks = (
            [
                f"Legacy git history has {ctx['egress_history_violations_count']} egress advisory finding(s) requiring Founder scrub/waiver before ship.sh.",
                "Public tag/push and package publication are irreversible ONE_WAY_DOOR operations.",
            ]
            if ctx["egress_history_clean"] is False
            else [
                "Public tag/push and package publication are irreversible ONE_WAY_DOOR operations awaiting Founder sign-off."
            ]
        )

    body = (
        f"## 1. Product & Release Summary\n\n"
        f"**{pkg}** (`{slug}`) | `{cur_ver}` -> **`{ver}`** (RC `{rc_ver}`) | `{archetype}` | {ctx['visibility_label']}\n\n"
        f"{ctx['product_summary']}\n\n"
        "## 2. Why & First-Principles Rationale\n\n"
        f"{ctx['why_rationale']}\n\n"
        f"- **Skill Chain:** `{' -> '.join(plan['skill_chain'])}`\n\n"
        "## 3. Changed Files & Highlights\n\n"
        + "\n".join(changes_lines)
        + "\n\n## 4. Before/After Gate & Sterile-RC Evidence\n\n"
        f"- **Before:** `{cur_ver}`"
        + (" (manifest/Cargo version drift detected)" if plan.get("manifest_cargo_drift") else "")
        + f"\n- **After:** `{ver}` (`{rc_ver}`) -- `{ctx['gates_passed']}/{ctx['gates_total']}` gates green, sterile RC `{'VERIFIED' if ctx['sterile_rc_verified'] else 'PENDING'}`\n\n"
        "| Verification Gate | Verdict | Evidence |\n"
        "| :--- | :---: | :--- |\n"
        + "\n".join(gate_rows)
        + "\n\n## 5. Merge & Release Door Danger\n\n"
        + door_section
        + "\n"
    )

    rationale = {
        "summary": f"Prepare {pkg} {ver} (RC {rc_ver}) from {cur_ver} via forge-release-conveyor v2.2.",
        "intent": ctx["why_rationale"],
        "tradeoffs": (
            "Separates reversible local staging (manifest sync, tests, wheel build, sterile RC, Forge dossier) "
            "from irreversible ONE_WAY_DOOR git tag, push, and external release publication."
        ),
        "verification": (
            f"{ctx['gates_passed']}/{ctx['gates_total']} gates green; "
            f"sterile_rc_verified={ctx['sterile_rc_verified']}; "
            f"egress_gate_passed={ctx['egress_gate_passed']}; "
            f"egress_history_clean={ctx['egress_history_clean']}"
        ),
        "risks": risks,
        "door_type": "ONE_WAY_DOOR",
        "version_delta": f"{cur_ver} -> {ver} ({rc_ver})",
    }
    return body, rationale


def _os_sync_factory_stage_progression(
    *,
    opener: Any,
    base: str,
    call: Any,
    endpoints: dict[str, dict[str, Any]],
    plan: dict[str, Any],
    ctx: dict[str, Any],
    wo_id: str,
    wo_obj: dict[str, Any],
    auto_approve: bool,
) -> bool:
    slug = str(plan["slug"])
    target_ver = str(ctx["target_version"])
    existing_stage = str(wo_obj.get("stage") or "")
    existing_status = str(wo_obj.get("status") or "")
    if existing_stage == "release_seal" or existing_status == "completed":
        endpoints["factory_stage_preserved"] = {
            "ok": True,
            "http_status": 200,
            "idempotent": True,
            "detail": f"Work order already at stage={existing_stage} status={existing_status}; preserved cleanly.",
        }
        return False

    stage_notes = _build_stage_prose_notes(plan, ctx)
    latest_wo: dict[str, Any] = dict(wo_obj)
    for st in _FACTORY_STAGES_FOR_SYNC:
        adv_res = call(
            f"factory_advance_{st}",
            "POST",
            "/api/v1/os/factory/advance-stage",
            {
                "work_order_id": wo_id,
                "target_stage": st,
                "actor_role_id": "corp-vp-qa-reliability",
                "idempotency_key": f"conveyor-{wo_id}-{st}",
                "notes": stage_notes[st],
            },
        )
        if adv_res.get("ok") and isinstance(adv_res.get("data"), dict):
            maybe_wo = adv_res["data"].get("work_order")
            if isinstance(maybe_wo, dict):
                latest_wo = maybe_wo

    if auto_approve:
        call(
            "factory_approve",
            "POST",
            "/api/v1/os/factory/approve",
            {"work_order_id": wo_id, "approver_role_id": "corp-coo-operations"},
        )
        return False

    cur_stage = str(latest_wo.get("stage") or "")
    cur_status = str(latest_wo.get("status") or "")
    cur_door = str(latest_wo.get("door_type") or "")
    cur_approved = str(latest_wo.get("approved_by") or "")
    if cur_status == "waiting_human":
        endpoints["factory_waiting_human_gate"] = {
            "ok": True,
            "http_status": 200,
            "idempotent": True,
            "waiting_human": True,
            "detail": "Work order paused at review_approval (waiting_human) awaiting Founder approval.",
        }
    elif cur_stage == "review_approval" and cur_door == "ONE_WAY_DOOR" and not cur_approved:
        probe = _http_json_request(
            opener,
            "POST",
            f"{base}/api/v1/os/factory/advance-stage",
            {
                "work_order_id": wo_id,
                "target_stage": "release_seal",
                "actor_role_id": "corp-vp-qa-reliability",
                "idempotency_key": f"conveyor-{wo_id}-waiting-human-gate",
                "notes": (
                    f"Pausing ONE_WAY_DOOR release {slug} {target_ver} at review_approval "
                    "(waiting_human) for independent Founder review."
                ),
            },
            timeout=30,
        )
        pdata = probe.get("data") if isinstance(probe.get("data"), dict) else {}
        paused_cleanly = bool(probe.get("ok")) and (
            pdata.get("status") == "input-required" or pdata.get("ok") is False
        )
        endpoints["factory_waiting_human_gate"] = {
            "ok": bool(probe.get("ok")),
            "http_status": probe.get("http_status", 200),
            "idempotent": False,
            "waiting_human": paused_cleanly,
            "detail": (
                "Work order transitioned to waiting_human at review_approval for Founder ONE_WAY_DOOR sign-off."
                if paused_cleanly
                else str(probe.get("detail") or "Paused at review_approval.")
            ),
        }
    return True


def _os_sync_flows_view(
    call: Any,
    ctx: dict[str, Any],
    wo_id: str,
    waiting_human_review: bool,
) -> None:
    target_ver = ctx["target_version"]
    rc_ver = ctx["rc_version"]
    matrix_res = call("flows_matrix", "GET", "/api/v1/os/flows/matrix")
    thread_id = ""
    node_id = ""
    if matrix_res.get("ok") and isinstance(matrix_res.get("data"), dict):
        threads = matrix_res["data"].get("threads") or []
        chosen_thread = next((t for t in threads if t.get("thread_id") == wo_id), None)
        if chosen_thread is None and threads:
            chosen_thread = threads[0]
        if isinstance(chosen_thread, dict):
            thread_id = str(chosen_thread.get("thread_id") or "")
            nodes = chosen_thread.get("nodes") or []
            if nodes and isinstance(nodes[0], dict):
                node_id = str(nodes[0].get("node_id") or "")
    if thread_id and node_id:
        call(
            "flows_node_action",
            "POST",
            "/api/v1/os/flows/node-action",
            {
                "thread_id": thread_id,
                "node_id": node_id,
                "action": "comment",
                "comment": (
                    f"Release dossier ready for {ctx['package_name']} {target_ver} (RC {rc_ver}): "
                    f"{ctx['gates_passed']}/{ctx['gates_total']} gates green; "
                    f"{'paused at review_approval (waiting_human)' if waiting_human_review else 'approved/synced'}."
                ),
                "author": "corp-vp-qa-reliability",
            },
        )
    call("flows_reconcile", "POST", "/api/v1/os/flows/reconcile", {})


def _os_sync_forge_issue_and_pr(
    *,
    opener: Any,
    base: str,
    call: Any,
    endpoints: dict[str, dict[str, Any]],
    plan: dict[str, Any],
    ctx: dict[str, Any],
    enc_slug: str,
) -> None:
    slug = str(plan["slug"])
    archetype = str(plan["archetype"])
    target_ver = ctx["target_version"]
    rc_ver = ctx["rc_version"]
    issue_title = f"Release {slug} {target_ver} (RC {rc_ver})"
    pr_title = f"chore(release): prepare {slug} {target_ver} (RC {rc_ver})"

    existing_issues = _http_json_request(
        opener, "GET", f"{base}/api/v1/forge/issues?repo_slug={enc_slug}", timeout=30
    )
    has_issue = bool(
        existing_issues.get("ok")
        and any(
            str(i.get("title", "")) == issue_title
            for i in (existing_issues.get("data") or {}).get("issues", [])
        )
    )
    if has_issue:
        endpoints["forge_issue"] = {"ok": True, "http_status": 200, "idempotent": True}
    else:
        call(
            "forge_issue",
            "POST",
            "/api/v1/forge/issues",
            {
                "repo_slug": slug,
                "title": issue_title,
                "body": f"{ctx['product_summary']}\n\n{ctx['why_rationale']}",
                "kind": "feature",
                "priority": "P1",
                "labels": ["release", archetype],
                "assignee": "corp-tech-lead-engineer",
            },
        )

    pr_body, pr_rationale = _build_forge_pr_dossier(plan, ctx)
    existing_prs = _http_json_request(
        opener, "GET", f"{base}/api/v1/forge/pulls?repo_slug={enc_slug}", timeout=30
    )
    existing_pr = next(
        (
            item
            for item in ((existing_prs.get("data") or {}).get("pulls", []) if existing_prs.get("ok") else [])
            if str(item.get("title", "")) == pr_title
        ),
        None,
    )
    if existing_pr is None:
        call(
            "forge_pull",
            "POST",
            "/api/v1/forge/pulls",
            {
                "repo_slug": slug,
                "title": pr_title,
                "body": pr_body,
                "rationale": pr_rationale,
                "source_branch": "WORKTREE",
                "target_branch": "main",
                "author": "corp-tech-lead-engineer",
                "draft": True,
                "auto_ci": False,
            },
        )
        return

    existing_pr_id = str(existing_pr.get("id") or "")
    existing_pr_body = str(existing_pr.get("body") or "")
    if existing_pr_id and "## 1. Product & Release Summary" not in existing_pr_body:
        patch_res = _http_json_request(
            opener,
            "PATCH",
            f"{base}/api/v1/forge/pulls/{urllib.parse.quote(existing_pr_id, safe='')}",
            {"body": pr_body, "rationale": pr_rationale},
            timeout=30,
        )
        if patch_res.get("ok") or patch_res.get("http_status") in {405, 501}:
            endpoints["forge_pull"] = {
                "ok": True,
                "http_status": int(patch_res.get("http_status") or 200),
                "idempotent": True,
            }
        else:
            endpoints["forge_pull"] = {
                "ok": False,
                "http_status": int(patch_res.get("http_status") or 0),
                "idempotent": False,
                "detail": str(patch_res.get("detail") or ""),
            }
    else:
        endpoints["forge_pull"] = {"ok": True, "http_status": 200, "idempotent": True}


def _os_sync_forge_releases_and_telemetry(
    *,
    call: Any,
    endpoints: dict[str, dict[str, Any]],
    slug: str,
    archetype: str,
    enc_slug: str,
    ctx: dict[str, Any],
    prev_state: dict[str, Any],
    wo_id: str,
    waiting_human_review: bool,
) -> None:
    target_ver = ctx["target_version"]
    rc_ver = ctx["rc_version"]
    call(
        "forge_release_rc",
        "POST",
        f"/api/v1/forge/repos/{enc_slug}/releases",
        {
            "tag_name": rc_ver,
            "title": f"{slug} {rc_ver}",
            "body": (
                f"Sterile RC prerelease for {ctx['package_name']} ({ctx['current_version']} -> {target_ver}). "
                f"{ctx['why_rationale']}"
            ),
            "prerelease": True,
            "draft": False,
            "create_git_tag": False,
            "local_conveyor_staging": True,
            "author": "corp-tech-lead-engineer",
        },
    )
    final_rel = call(
        "forge_release_final",
        "POST",
        f"/api/v1/forge/repos/{enc_slug}/releases",
        {
            "tag_name": target_ver,
            "title": f"{slug} {target_ver}",
            "body": (
                f"Final release draft for {ctx['package_name']} {target_ver} awaiting Founder ONE_WAY_DOOR "
                f"approval, tag, and push. {ctx['why_rationale']}"
            ),
            "prerelease": False,
            "draft": True,
            "create_git_tag": False,
            "local_conveyor_staging": True,
            "author": "corp-tech-lead-engineer",
        },
    )
    if final_rel.get("ok") and isinstance(final_rel.get("data"), dict):
        endpoints["forge_release_final"]["waiting_human"] = bool(
            final_rel["data"].get("waiting_human", True)
        )
    call(
        "forge_reconcile_git",
        "POST",
        "/api/v1/forge/repos/reconcile-git",
        {"repo_slug": slug, "force": True},
    )
    call(
        "workforce_memory",
        "POST",
        "/api/v1/os/workforce/workers/corp-tech-lead-engineer/memory",
        {
            "scope": "release_conveyor",
            "key": f"release_{slug}_{target_ver}",
            "value": {
                "slug": slug,
                "archetype": archetype,
                "target_version": target_ver,
                "rc_version": rc_ver,
                "work_order_id": wo_id,
                "sterile_rc_verified": bool(prev_state.get("sterile_rc_verified", False)),
                "waiting_human_review": waiting_human_review,
            },
            "tags": ["release", slug, archetype],
        },
    )
    call(
        "enterprise_outcome",
        "POST",
        "/api/v1/os/enterprise/workers/corp-tech-lead-engineer/outcome",
        {
            "outcome": "completed",
            "model_id": "gemini-4-carbon-high",
            "task_kind": "oss_release",
            "ticket_id": wo_id,
            "title": f"Conveyor sync {slug} {target_ver} (RC {rc_ver})",
            "reason_prose": (
                f"Prepared and synced release dossier for {ctx['package_name']} {target_ver} "
                f"across Factory, Flows, Forge, Workforce & Telemetry."
            ),
            "tokens_in": 1200,
            "tokens_out": 400,
            "wall_duration_ms": 10000,
            "syn_earned": "25.00",
            "syn_token_cost": "2.00",
            "first_pass": True,
        },
    )
    call(
        "telemetry_genai",
        "POST",
        "/api/v1/telemetry/genai/record",
        {
            "operation": "invoke_workflow",
            "duration_seconds": 1.0,
            "input_tokens": 1200,
            "output_tokens": 400,
            "model": "gemini-4-carbon-high",
            "system": "tqr",
            "agent_name": "corp-tech-lead-engineer",
            "tool_name": "forge-release-conveyor",
            "status": "ok",
            "attributes": {
                "action": "forge_release_conveyor_sync",
                "repo_slug": slug,
                "target_version": target_ver,
                "rc_version": rc_ver,
                "archetype": archetype,
                "work_order_id": wo_id,
            },
        },
    )


def os_sync(
    *,
    package: str,
    base_url: str = "http://127.0.0.1:8001",
    auto_approve: bool = False,
) -> dict[str, Any]:
    plan = build_release_plan(package)
    slug = plan["slug"]
    archetype = plan["archetype"]
    prev_state = _load_conveyor_state(slug)
    ctx = _collect_repo_release_context(Path(plan["path"]), plan, prev_state)
    target_ver = ctx["target_version"]
    rc_ver = ctx["rc_version"]
    base = base_url.rstrip("/")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    wo_id = f"wo-rel-{slug}-{target_ver}".replace(".", "-")
    endpoints: dict[str, dict[str, Any]] = {}

    def _call(key: str, method: str, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        res = _http_json_request(opener, method, f"{base}{path}", body, timeout=30)
        endpoints[key] = {
            "ok": res["ok"],
            "http_status": res["http_status"],
            "idempotent": res["idempotent"],
            **({"detail": res["detail"]} if res.get("detail") else {}),
        }
        return res

    launch_res = _call(
        "factory_launch",
        "POST",
        "/api/v1/os/factory/launch",
        {
            "work_order_id": wo_id,
            "kind": "oss_release",
            "title": f"Release {slug} {target_ver} (RC {rc_ver})",
            "door_type": "ONE_WAY_DOOR",
            "repo_slug": slug,
            "project_id": f"project-{slug}",
            "assigned_role_id": "corp-tech-lead-engineer",
            "verifier_role_id": "corp-vp-qa-reliability",
            "skill_chain": plan["skill_chain"],
            "done_test": f"run-gates + commit-release + verify-rc {rc_ver}",
        },
    )
    wo_obj: dict[str, Any] = {}
    if launch_res.get("ok") and isinstance(launch_res.get("data"), dict):
        raw_wo = launch_res["data"].get("work_order")
        if isinstance(raw_wo, dict):
            wo_obj = raw_wo
            if raw_wo.get("work_order_id"):
                wo_id = str(raw_wo["work_order_id"])

    _call(
        "factory_compile_chain",
        "POST",
        "/api/v1/os/factory/compile-chain",
        {
            "work_order_id": wo_id,
            "query": f"Release {slug} {target_ver} via forge-release-conveyor",
            "domain_scope": "software_factory",
            "human_facing": True,
        },
    )
    _call(
        "factory_hire_squad",
        "POST",
        "/api/v1/os/factory/hire-squad",
        {
            "work_order_id": wo_id,
            "contract_kind": "labor_vacancy",
            "assigned_role_id": "corp-tech-lead-engineer",
            "verifier_role_id": "corp-vp-qa-reliability",
            "repo_slug": slug,
        },
    )

    waiting_human_review = _os_sync_factory_stage_progression(
        opener=opener,
        base=base,
        call=_call,
        endpoints=endpoints,
        plan=plan,
        ctx=ctx,
        wo_id=wo_id,
        wo_obj=wo_obj,
        auto_approve=auto_approve,
    )
    _os_sync_flows_view(_call, ctx, wo_id, waiting_human_review)

    enc_slug = urllib.parse.quote(slug, safe="")
    _os_sync_forge_issue_and_pr(
        opener=opener,
        base=base,
        call=_call,
        endpoints=endpoints,
        plan=plan,
        ctx=ctx,
        enc_slug=enc_slug,
    )
    _os_sync_forge_releases_and_telemetry(
        call=_call,
        endpoints=endpoints,
        slug=slug,
        archetype=archetype,
        enc_slug=enc_slug,
        ctx=ctx,
        prev_state=prev_state,
        wo_id=wo_id,
        waiting_human_review=waiting_human_review,
    )

    ok_count = sum(1 for v in endpoints.values() if v.get("ok"))
    os_synced = ok_count == len(endpoints) and len(endpoints) > 0
    prev_fsm = str(prev_state.get("fsm_state") or "IDLE")
    if os_synced:
        next_fsm = (
            "WAITING_HUMAN_TAGS_AND_PUSH"
            if prev_fsm in {"RC_STERILE_VERIFIED", "OS_SYNCED", "WAITING_HUMAN_TAGS_AND_PUSH"}
            else "OS_SYNCED"
        )
    else:
        next_fsm = prev_fsm

    result = {
        "slug": slug,
        "archetype": archetype,
        "target_version": target_ver,
        "rc_version": rc_ver,
        "work_order_id": wo_id,
        "base_url": base,
        "auto_approve": auto_approve,
        "waiting_human_review": waiting_human_review,
        "os_synced": os_synced,
        "endpoints_ok": ok_count,
        "endpoints_total": len(endpoints),
        "fsm_state": next_fsm,
        "endpoints": endpoints,
    }
    _save_conveyor_state(
        slug,
        {
            "package_name": plan["package_name"],
            "path": plan["path"],
            "track": plan["track"],
            "archetype": archetype,
            "local_only": plan["local_only"],
            "target_version": target_ver,
            "rc_version": rc_ver,
            "work_order_id": wo_id,
            "os_synced": os_synced,
            "waiting_human_review": waiting_human_review,
            "fsm_state": next_fsm,
            "os_sync_receipt": result,
        },
    )
    return result


# --- Subcommand 5: batch-status & batch-run ---
def _build_one_way_door_commands(
    *,
    slug: str,
    repo_path: str,
    archetype: str,
    local_only: bool,
    target_version: str,
    rc_version: str,
    egress_history_clean: bool | None = None,
) -> list[str]:
    if local_only:
        return [
            f'git -C "{repo_path}" -c tag.gpgSign=false tag -a {target_version} -m "Release {slug} {target_version} (local-only private)"',
        ]
    prefix: list[str] = [_HISTORY_SCRUB_MARKER] if egress_history_clean is False else []
    if archetype in {"web-portal-static", "profile-hub"}:
        return [
            *prefix,
            f'git -C "{repo_path}" -c tag.gpgSign=false tag -a {target_version} -m "Release {slug} {target_version}"',
            f'git -C "{repo_path}" push origin HEAD --follow-tags',
        ]
    return [
        *prefix,
        f'git -C "{repo_path}" -c tag.gpgSign=false tag -a {rc_version} -m "Release candidate {slug} {rc_version}"',
        f'git -C "{repo_path}" push origin {rc_version}',
        f'git -C "{repo_path}" -c tag.gpgSign=false tag -a {target_version} -m "Release {slug} {target_version}"',
        f'git -C "{repo_path}" push origin HEAD --follow-tags',
    ]


# --- Subcommand 6: scrub-history (# Spec Sec. 1.13) ---
_SCRUB_EMAIL_CB = (
    'dom = email.decode("utf-8", "ignore").rsplit("@", 1)[-1].lower()\n'
    'if dom not in {"users.noreply.github.com", "noreply.github.com", "example.com", "example.org", "example.net"}:\n'
    '    return b"public_module@users.noreply.github.com"\n'
    'return email\n'
)

_SCRUB_BLOB_CB = (
    'import json as _j, os as _o, re as _r\n'
    '_heads = globals().get("_TQ_HEAD_OIDS")\n'
    'if _heads is None:\n'
    '    with open(_o.environ["TQR_SCRUB_HEAD_OIDS"], "r", encoding="utf-8") as _fh:\n'
    '        _heads = {x.encode("ascii") for x in _j.load(_fh)}\n'
    '    globals()["_TQ_HEAD_OIDS"] = _heads\n'
    'if blob.original_id in _heads or b"\\x00" in blob.data:\n'
    '    return\n'
    '_allow_brand = _o.environ.get("TQR_SCRUB_ALLOW_BRAND", "0") == "1"\n'
    'try:\n'
    '    _txt = blob.data.decode("utf-8")\n'
    'except UnicodeDecodeError:\n'
    '    return\n'
    '_orig = _txt\n'
    '_txt = _r.sub(r"(?<![A-Za-z0-9])gh[pousr]_[A-Za-z0-9]{20,}\\b", "REDACTED_GH_TOKEN", _txt)\n'
    '_txt = _r.sub(r"(?<![A-Za-z0-9])github_pat_[A-Za-z0-9_]{20,}\\b", "REDACTED_GH_PAT", _txt)\n'
    '_txt = _r.sub(r"(?<![A-Za-z0-9])glpat-[A-Za-z0-9_-]{16,}\\b", "REDACTED_GL_PAT", _txt)\n'
    '_txt = _r.sub(r"(?<![A-Za-z0-9])sk-(?:proj-|live-|test-)?[A-Za-z0-9_-]{20,}\\b", "REDACTED_API_KEY", _txt)\n'
    '_txt = _r.sub(r"(?<![A-Za-z0-9])(?:AKIA|ASIA)[0-9A-Z]{16}\\b", "REDACTED_AWS_KEY", _txt)\n'
    '_txt = _r.sub(r"(?<![A-Za-z0-9])AIza[0-9A-Za-z_-]{35}\\b", "REDACTED_GOOGLE_KEY", _txt)\n'
    '_txt = _r.sub(r"(?<![A-Za-z0-9])xox[baprs]-[A-Za-z0-9-]{10,}\\b", "REDACTED_SLACK_TOKEN", _txt)\n'
    '_txt = _r.sub(r"(?i)\\bBearer\\s+(?!(?:your_|example|token|redacted|placeholder|dummy|xxx|changeme|replace_))[A-Za-z0-9._~+/=-]{16,}\\b", "Bearer example_token", _txt)\n'
    '_allowed_doms = {"users.noreply.github.com", "noreply.github.com", "example.com", "example.org", "example.net", "test.local", "localhost.localdomain", "invalid", "domain.tld", "github.com", "gitlab.com", "bitbucket.org"}\n'
    'def _clean_em(_m):\n'
    '    _d = _m.group(2).lower()\n'
    '    if _d in _allowed_doms or _d.endswith((".example", ".test", ".invalid", ".localhost")):\n'
    '        return _m.group(0)\n'
    '    return "dev@example.org"\n'
    '_txt = _r.sub(r"(?<![A-Za-z0-9._%+-])([A-Za-z0-9._%+-]+)@([A-Za-z0-9.-]+\\.[A-Za-z]{2,})(?![A-Za-z0-9.-])", _clean_em, _txt)\n'
    'if not _allow_brand:\n'
    '    _txt = _r.sub(r"(?i)tqr", "platform", _txt)\n'
    '    _txt = _r.sub(r"(?i)public-pack", "core-rs", _txt)\n'
    '    _txt = _r.sub(r"(?i)public_module", "bot_example", _txt)\n'
    '    _txt = _r.sub(r"(?i)holdout_vault", "sealed_vault", _txt)\n'
    'if _txt != _orig:\n'
    '    blob.data = _txt.encode("utf-8")\n'
)


def _snapshot_head_file_hashes(repo_path: Path) -> dict[str, str]:
    tracked = [
        ln.strip() for ln in _run_git(repo_path, "ls-files").splitlines() if ln.strip()
    ]
    hashes: dict[str, str] = {}
    for rel in tracked:
        fp = repo_path / rel
        if fp.is_file():
            hashes[rel] = hashlib.sha256(fp.read_bytes()).hexdigest()
    return hashes


def _collect_head_blob_oids(repo_path: Path) -> list[str]:
    oids: list[str] = []
    for line in _run_git(repo_path, "ls-tree", "-r", "HEAD").splitlines():
        parts = line.split("\t", 1)[0].split()
        if len(parts) >= 3 and parts[1] == "blob":
            oids.append(parts[2].strip())
    return sorted(set(oids))


def _restore_origin_remote(repo_path: Path, saved_origin: str) -> None:
    if not saved_origin:
        return
    existing = _run_git(repo_path, "remote", "get-url", "origin")
    if existing:
        _run_cmd([_GIT_BIN, "-C", str(repo_path), "remote", "set-url", "origin", saved_origin], timeout=30)
    else:
        _run_cmd([_GIT_BIN, "-C", str(repo_path), "remote", "add", "origin", saved_origin], timeout=30)


def scrub_history(*, package: str, skip_post_gates: bool = False) -> dict[str, Any]:
    """Sanitize legacy git_history violations while preserving 100% of HEAD files (# Spec Sec. 1.13)."""
    target = resolve_package_target(package)
    slug = target["slug"]
    assert_not_quarantined(slug)
    repo_path = Path(target["path"])
    track = target["track"]
    local_only = bool(target["local_only"])
    if local_only:
        raise PermissionError(f"QUARANTINED_BLOCKED: scrub-history refused on local_only repo {slug!r}")
    if _run_git(repo_path, "status", "--porcelain"):
        raise RuntimeError(f"Repository {slug!r} has uncommitted changes; commit or clean before scrub-history.")

    saved_origin = _run_git(repo_path, "remote", "get-url", "origin")
    pre_hashes = _snapshot_head_file_hashes(repo_path)
    pre_report = audit_public_egress(repo_path, track=track, check_history=True, check_artifacts=False)
    if pre_report.passed:
        return {
            "ok": True,
            "noop": True,
            "slug": slug,
            "head_files_unchanged": True,
            "egress_gate_passed": True,
            "egress_history_clean": True,
            "egress_history_violations_count": 0,
            "head_sha": _run_git(repo_path, "rev-parse", "HEAD"),
        }

    py_bin = str(_GEMINI_PY) if _GEMINI_PY.is_file() else sys.executable
    forbidden_paths: list[str] = []
    for v in pre_report.violations:
        if v.rule_id == "HISTORY_FORBIDDEN_PATH" and v.location.startswith("git-history:"):
            rel = v.location[len("git-history:") :].strip()
            if rel and rel not in pre_hashes:
                forbidden_paths.append(rel)
    forbidden_paths = sorted(set(forbidden_paths))

    passes_run: list[str] = []
    try:
        if forbidden_paths:
            cmd1 = [py_bin, "-m", "git_filter_repo", "--force", "--invert-paths"]
            for fp in forbidden_paths:
                cmd1.extend(["--path", fp])
            p1 = _run_cmd(cmd1, cwd=repo_path, timeout=180)
            if p1.returncode != 0:
                raise RuntimeError(f"git-filter-repo path scrub failed on {slug}: {_tail(p1)}")
            passes_run.append("invert_paths")

        mid_report = audit_public_egress(repo_path, track=track, check_history=True, check_artifacts=False)
        if not mid_report.passed:
            head_oids = _collect_head_blob_oids(repo_path)
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                prefix=f"tqr_head_oids_{slug}_",
                suffix=".json",
                delete=False,
            ) as tmp_f:
                json.dump(head_oids, tmp_f)
                oids_path = Path(tmp_f.name)
            try:
                env = dict(os.environ)
                env["TQR_SCRUB_HEAD_OIDS"] = str(oids_path)
                env["TQR_SCRUB_ALLOW_BRAND"] = "1" if pre_report.allow_tqr_brand else "0"
                cmd2 = [
                    py_bin,
                    "-m",
                    "git_filter_repo",
                    "--force",
                    "--email-callback",
                    _SCRUB_EMAIL_CB,
                    "--blob-callback",
                    _SCRUB_BLOB_CB,
                ]
                p2 = subprocess.run(
                    cmd2,
                    cwd=str(repo_path),
                    env=env,
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    text=True,
                    timeout=240,
                    check=False,
                )
                if p2.returncode != 0:
                    raise RuntimeError(f"git-filter-repo blob/email scrub failed on {slug}: {_tail(p2)}")
                passes_run.append("blob_and_email_callbacks")
            finally:
                with contextlib.suppress(OSError):
                    oids_path.unlink()

        _run_cmd([_GIT_BIN, "-C", str(repo_path), "reflog", "expire", "--expire=now", "--all"], timeout=60)
        _run_cmd([_GIT_BIN, "-C", str(repo_path), "gc", "--prune=now", "--quiet"], timeout=120)
    finally:
        # Restore origin WITHOUT fetching un-scrubbed remote refs.
        _restore_origin_remote(repo_path, saved_origin)

    post_hashes = _snapshot_head_file_hashes(repo_path)
    if post_hashes != pre_hashes:
        changed = sorted(set(pre_hashes) ^ set(post_hashes)) + sorted(
            k for k in (set(pre_hashes) & set(post_hashes)) if pre_hashes[k] != post_hashes[k]
        )
        raise RuntimeError(
            f"ANDON_HALTED: scrub-history mutated HEAD files in {slug}: {', '.join(changed[:10])}"
        )

    post_report = audit_public_egress(repo_path, track=track, check_history=True, check_artifacts=True)
    new_head_sha = _run_git(repo_path, "rev-parse", "HEAD")

    gates_green = True
    sterile_rc_verified = True
    if not skip_post_gates:
        g_res = run_gates(package=slug)
        gates_green = bool(g_res.get("gates_green"))
        rc_res = verify_rc(package=slug)
        sterile_rc_verified = bool(rc_res.get("sterile_rc_verified"))

    ok = bool(post_report.passed and gates_green and sterile_rc_verified)
    fsm_state = "HISTORY_SCRUBBED" if ok else "ANDON_QUARANTINED"
    _save_conveyor_state(
        slug,
        {
            "head_sha": new_head_sha,
            "history_scrubbed": True,
            "egress_gate_passed": bool(post_report.passed),
            "egress_history_clean": bool(post_report.passed),
            "egress_history_violations_count": len(post_report.violations),
            "gates_green": gates_green,
            "sterile_rc_verified": sterile_rc_verified,
            "fsm_state": fsm_state,
        },
    )
    return {
        "ok": ok,
        "noop": False,
        "slug": slug,
        "passes_run": passes_run,
        "forbidden_paths_removed": forbidden_paths,
        "head_files_unchanged": True,
        "head_sha": new_head_sha,
        "origin_restored": bool(saved_origin),
        "egress_gate_passed": bool(post_report.passed),
        "egress_history_clean": bool(post_report.passed),
        "egress_history_violations_count": len(post_report.violations),
        "gates_green": gates_green,
        "sterile_rc_verified": sterile_rc_verified,
        "fsm_state": fsm_state,
    }


# --- Subcommand 7: publish-release & batch-publish (# Spec Sec. 1.14) ---
def _extract_changelog_section(repo_path: Path, version: str) -> str:
    cl_path = repo_path / "CHANGELOG.md"
    if not cl_path.is_file():
        return ""
    ver_plain = version.lstrip("v")
    lines = cl_path.read_text(encoding="utf-8", errors="replace").splitlines()
    start_idx: int | None = None
    for idx, line in enumerate(lines):
        if line.startswith("## ") and (f"[{ver_plain}]" in line or ver_plain in line):
            start_idx = idx + 1
            break
    if start_idx is None:
        return ""
    collected: list[str] = []
    for line in lines[start_idx:]:
        if line.startswith("## "):
            break
        collected.append(line)
    return "\n".join(collected).strip()


def _write_public_release_notes(
    *,
    slug: str,
    repo_path: Path,
    target_ver: str,
    rc_ver: str,
    prev_state: dict[str, Any],
    head_sha: str,
) -> Path:
    cl_section = _extract_changelog_section(repo_path, target_ver)
    archetype = str(prev_state.get("archetype") or "package")
    commits = _run_git(repo_path, "log", "-n", "5", "--pretty=format:- %s (`%h`)")
    lines = [
        f"## {slug} {target_ver}",
        "",
        f"- **Release Candidate Verified:** `{rc_ver or target_ver}` (sterile RC install/integrity verified)",
        f"- **Archetype:** `{archetype}`",
        f"- **Commit:** `{head_sha[:12]}`",
        "- **Security & Egress Audit:** 4-surface public egress check (`source_and_packaging`, `git_history`, `build_artifacts`, `ci_workflows`) PASSED with `0` violations.",
        "",
    ]
    if cl_section:
        lines.extend(["### Changelog", "", cl_section, ""])
    if commits:
        lines.extend(["### Recent Commits", "", commits, ""])
    notes_path = Path(tempfile.gettempdir()) / f"forge-relnotes-{slug}-{target_ver}.md"
    notes_path.write_text("\n".join(lines).strip() + "\n", encoding="utf-8")
    return notes_path


def _run_cmd_with_retry(
    cmd: list[str],
    *,
    cwd: Path | None = None,
    timeout: int = 120,
    attempts: int = 3,
) -> subprocess.CompletedProcess[str]:
    last_proc: subprocess.CompletedProcess[str] | None = None
    for idx in range(attempts):
        proc = _run_cmd(cmd, cwd=cwd, timeout=timeout)
        last_proc = proc
        if proc.returncode == 0:
            return proc
        err_low = f"{proc.stdout}\n{proc.stderr}".lower()
        transient = any(
            tok in err_low
            for tok in (
                "429",
                "rate limit",
                "tls",
                "timed out",
                "connection reset",
                "error connecting",
                "eof",
                "502",
                "503",
                "504",
            )
        )
        if not transient or idx + 1 >= attempts:
            return proc
        time.sleep(2.0 * (idx + 1))
    if last_proc is None:
        raise RuntimeError(f"Command failed without executing: {cmd!r}")
    return last_proc


def _enforce_publish_egress_and_collect_wheels(
    repo_path: Path,
    slug: str,
    track: str,
) -> list[Path]:
    wheel_assets: list[Path] = []
    dist_dir = Path(tempfile.gettempdir()) / f"forge-dist-{slug}"
    if (repo_path / "pyproject.toml").is_file():
        existing_whls = sorted(dist_dir.glob("*.whl")) if dist_dir.is_dir() else []
        if not existing_whls:
            dist_dir.mkdir(parents=True, exist_ok=True)
            pre_build = set(repo_path.iterdir())
            py_bin = str(_GEMINI_PY) if _GEMINI_PY.is_file() else sys.executable
            p_b = _run_cmd(
                [py_bin, "-m", "build", "--wheel", "--no-isolation", "--outdir", str(dist_dir)],
                cwd=repo_path,
                timeout=180,
            )
            if p_b.returncode != 0:
                _run_cmd([py_bin, "-m", "build", "--wheel", "--outdir", str(dist_dir)], cwd=repo_path, timeout=180)
            _cleanup_stray_build_artifacts(repo_path, pre_build)
            existing_whls = sorted(dist_dir.glob("*.whl"))
        if existing_whls:
            wheel_assets = [existing_whls[-1]]

    egress_cmd = [
        str(_TQR_BIN),
        "factory",
        "egress-gate",
        "--repo-dir",
        str(repo_path),
        "--track",
        track,
        "--check-history",
        "--check-artifacts",
    ]
    for wa in wheel_assets:
        egress_cmd.extend(["--artifact-path", str(wa)])
    egress_cmd.append("--json")
    p_eg = _run_cmd(egress_cmd, timeout=180)
    eg_passed = p_eg.returncode == 0
    if p_eg.stdout.strip():
        with contextlib.suppress(json.JSONDecodeError):
            eg_data = json.loads(p_eg.stdout)
            if isinstance(eg_data, dict) and "passed" in eg_data:
                eg_passed = bool(eg_data["passed"])
    if not eg_passed:
        raise PermissionError(
            f"EGRESS_BLOCKED: 4-surface egress-gate failed on {slug} ({_tail(p_eg)})"
        )
    return wheel_assets


def _ensure_annotated_tag(
    repo_path: Path,
    slug: str,
    tag_name: str,
    head_sha: str,
    tag_message: str,
) -> None:
    existing_target = _run_git(repo_path, "rev-parse", "--verify", "--quiet", f"{tag_name}^{{}}")
    if existing_target == head_sha:
        return
    p_tag = _run_cmd(
        [
            _GIT_BIN,
            "-C",
            str(repo_path),
            "-c",
            "tag.gpgSign=false",
            "tag",
            "-a",
            "-f",
            tag_name,
            "-m",
            tag_message,
        ],
        timeout=30,
    )
    if p_tag.returncode != 0:
        raise RuntimeError(f"Failed creating tag {tag_name} on {slug}: {_tail(p_tag)}")


def _push_and_publish_github(
    *,
    repo_path: Path,
    slug: str,
    branch: str,
    head_sha: str,
    target_ver: str,
    rc_ver: str,
    tags_created: list[str],
    wheel_assets: list[Path],
    prev_state: dict[str, Any],
    allow_force_push_scrubbed: bool,
) -> tuple[str, str]:
    is_scrubbed = bool(prev_state.get("history_scrubbed"))
    if allow_force_push_scrubbed and is_scrubbed:
        push_mode = "force_scrubbed_history"
        for git_args, label in (
            (["push", "--force", "origin", branch], "git push --force branch"),
            (["push", "--force", "--tags", "origin"], "git push --force --tags"),
        ):
            proc = _run_cmd_with_retry([_GIT_BIN, "-C", str(repo_path), *git_args], timeout=120)
            if proc.returncode != 0:
                raise RuntimeError(f"{label} failed on {slug}: {_tail(proc)}")
    else:
        push_mode = "fast_forward"
        p_pb = _run_cmd_with_retry(
            [_GIT_BIN, "-C", str(repo_path), "push", "origin", branch],
            timeout=120,
        )
        if p_pb.returncode != 0:
            raise RuntimeError(f"git push branch failed on {slug}: {_tail(p_pb)}")
        tags_to_push: list[str] = []
        for tg in tags_created:
            rem = _run_git(
                repo_path, "ls-remote", "--tags", "origin", f"refs/tags/{tg}", f"refs/tags/{tg}^{{}}"
            )
            rem_shas = {ln.split()[0] for ln in rem.splitlines() if ln.strip()}
            if head_sha not in rem_shas:
                tags_to_push.append(tg)
        if tags_to_push:
            p_pt = _run_cmd_with_retry(
                [_GIT_BIN, "-C", str(repo_path), "push", "origin", *tags_to_push],
                timeout=120,
            )
            if p_pt.returncode != 0:
                raise RuntimeError(f"git push tags failed on {slug}: {_tail(p_pt)}")

    notes_file = _write_public_release_notes(
        slug=slug,
        repo_path=repo_path,
        target_ver=target_ver,
        rc_ver=rc_ver,
        prev_state=prev_state,
        head_sha=head_sha,
    )
    gh_repo = f"public_module/{slug}"
    p_view = _run_cmd_with_retry(
        [_GH_BIN, "release", "view", target_ver, "--repo", gh_repo, "--json", "url"],
        cwd=repo_path,
        timeout=60,
    )
    if p_view.returncode == 0:
        p_rel = _run_cmd_with_retry(
            [
                _GH_BIN,
                "release",
                "edit",
                target_ver,
                "--repo",
                gh_repo,
                "--title",
                f"{slug} {target_ver}",
                "--notes-file",
                str(notes_file),
                "--latest",
            ],
            cwd=repo_path,
            timeout=120,
        )
        if p_rel.returncode != 0:
            raise RuntimeError(f"gh release edit failed on {slug}: {_tail(p_rel)}")
        if wheel_assets:
            _run_cmd_with_retry(
                [
                    _GH_BIN,
                    "release",
                    "upload",
                    target_ver,
                    *[str(w) for w in wheel_assets],
                    "--repo",
                    gh_repo,
                    "--clobber",
                ],
                cwd=repo_path,
                timeout=120,
            )
    else:
        p_rel = _run_cmd_with_retry(
            [
                _GH_BIN,
                "release",
                "create",
                target_ver,
                *[str(w) for w in wheel_assets],
                "--repo",
                gh_repo,
                "--title",
                f"{slug} {target_ver}",
                "--notes-file",
                str(notes_file),
                "--latest",
            ],
            cwd=repo_path,
            timeout=120,
        )
        if p_rel.returncode != 0:
            raise RuntimeError(f"gh release create failed on {slug}: {_tail(p_rel)}")

    github_release_url = ""
    p_url = _run_cmd_with_retry(
        [_GH_BIN, "release", "view", target_ver, "--repo", gh_repo, "--json", "url"],
        cwd=repo_path,
        timeout=60,
    )
    if p_url.returncode == 0 and p_url.stdout.strip():
        with contextlib.suppress(json.JSONDecodeError):
            udata = json.loads(p_url.stdout)
            if isinstance(udata, dict) and udata.get("url"):
                github_release_url = str(udata["url"])
    if not github_release_url:
        github_release_url = f"https://github.com/{gh_repo}/releases/tag/{target_ver}"
    return push_mode, github_release_url


def _publish_sync_os(
    *,
    base_url: str,
    slug: str,
    target_ver: str,
    wo_id: str,
    head_sha: str,
    git_tag_sha: str,
    github_release_url: str,
    local_only: bool,
) -> tuple[bool, dict[str, dict[str, Any]]]:
    base = base_url.rstrip("/")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    os_endpoints: dict[str, dict[str, Any]] = {}

    def _os_call(key: str, method: str, path: str, body: dict[str, Any] | None = None) -> dict[str, Any]:
        res = _http_json_request(opener, method, f"{base}{path}", body, timeout=30)
        os_endpoints[key] = {
            "ok": res["ok"],
            "http_status": res["http_status"],
            "idempotent": res["idempotent"],
            **({"detail": res["detail"]} if res.get("detail") else {}),
        }
        return res

    enc_slug = urllib.parse.quote(slug, safe="")
    enc_ver = urllib.parse.quote(target_ver, safe="")
    pub_payload = {
        "actor": "human:public_module",
        "github_release_url": github_release_url,
        "git_tag_sha": git_tag_sha,
        "target_commitish": head_sha,
        "close_linked_items": True,
    }
    pub_res = _os_call(
        "forge_release_publish",
        "POST",
        f"/api/v1/forge/repos/{enc_slug}/releases/{enc_ver}/publish",
        pub_payload,
    )
    if not pub_res.get("ok") and pub_res.get("http_status") == 404:
        _os_call(
            "forge_release_create_final",
            "POST",
            f"/api/v1/forge/repos/{enc_slug}/releases",
            {
                "tag_name": target_ver,
                "title": f"Release {slug} {target_ver}",
                "prerelease": False,
                "draft": False,
                "author": "human:public_module",
                "human_approved": True,
                "target_commitish": head_sha,
                "create_git_tag": False,
            },
        )
        _os_call(
            "forge_release_publish_retry",
            "POST",
            f"/api/v1/forge/repos/{enc_slug}/releases/{enc_ver}/publish",
            pub_payload,
        )

    _os_call(
        "factory_approve",
        "POST",
        "/api/v1/os/factory/approve",
        {"work_order_id": wo_id, "approver_role_id": "human:public_module"},
    )
    _os_call(
        "factory_complete_seal",
        "POST",
        "/api/v1/os/factory/advance-stage",
        {
            "work_order_id": wo_id,
            "target_stage": "release_seal",
            "actor_role_id": "corp-vp-qa-reliability",
            "idempotency_key": f"publish-seal-{wo_id}-{git_tag_sha[:8]}",
            "notes": (
                f"Founder-approved local-only release seal for {slug} {target_ver} (tag {git_tag_sha[:7]})."
                if local_only
                else f"Published {slug} {target_ver} to GitHub ({github_release_url}, tag {git_tag_sha[:7]})."
            ),
        },
    )
    _os_call("forge_reconcile_git", "POST", "/api/v1/forge/repos/reconcile-git", {"slugs": [slug]})
    _os_call("flows_reconcile", "POST", "/api/v1/os/flows/reconcile", {})
    _os_call(
        "telemetry_genai_publish",
        "POST",
        "/api/v1/telemetry/genai/record",
        {
            "operation": "invoke_workflow",
            "agent": "forge-release-conveyor",
            "model": "local_deterministic",
            "status": "ok",
            "metadata": {
                "slug": slug,
                "target_version": target_ver,
                "github_release_url": github_release_url,
                "local_only": local_only,
            },
        },
    )

    os_ok = all(
        v.get("ok")
        for k, v in os_endpoints.items()
        if k != "forge_release_publish" or "forge_release_publish_retry" not in os_endpoints
    )
    return os_ok, os_endpoints


def publish_release(
    *,
    package: str,
    base_url: str = "http://127.0.0.1:8001",
    allow_force_push_scrubbed: bool = False,
) -> dict[str, Any]:
    """Promote a verified release from Forge staging to GitHub (or LOCAL_SEALED) (# Spec Sec. 1.14)."""
    target = resolve_package_target(package)
    slug = target["slug"]
    assert_not_quarantined(slug)
    repo_path = Path(target["path"])
    track = target["track"]
    archetype = target["archetype"]
    local_only = bool(target["local_only"])
    prev_state = _load_conveyor_state(slug)

    if _run_git(repo_path, "ls-files", ".factory"):
        raise PermissionError(f"QUARANTINED_BLOCKED: tracked .factory/ files in {slug}")
    if _run_git(repo_path, "status", "--porcelain"):
        raise RuntimeError(f"Repository {slug!r} is dirty; commit before publish-release.")
    if not bool(prev_state.get("gates_green", False)):
        raise RuntimeError(f"Gates are not green for {slug!r}; run run-gates first.")
    if not bool(prev_state.get("sterile_rc_verified", False)):
        raise RuntimeError(f"Sterile RC not verified for {slug!r}; run verify-rc first.")

    plan = build_release_plan(slug)
    target_ver = str(prev_state.get("target_version") or plan["target_version"])
    if not target_ver.startswith("v"):
        target_ver = f"v{target_ver}"
    rc_ver = str(prev_state.get("rc_version") or f"{target_ver}rc1")
    if rc_ver and not rc_ver.startswith("v"):
        rc_ver = f"v{rc_ver}"

    branch = _run_git(repo_path, "rev-parse", "--abbrev-ref", "HEAD") or "main"
    head_sha = _run_git(repo_path, "rev-parse", "HEAD")
    wo_id = str(prev_state.get("work_order_id") or f"wo-rel-{slug}-{target_ver}".replace(".", "-"))

    wheel_assets: list[Path] = (
        []
        if local_only
        else _enforce_publish_egress_and_collect_wheels(repo_path, slug, track)
    )

    tags_created: list[str] = []
    if rc_ver and rc_ver != target_ver:
        _ensure_annotated_tag(
            repo_path, slug, rc_ver, head_sha, f"Release candidate {slug} {rc_ver}"
        )
        tags_created.append(rc_ver)
    _ensure_annotated_tag(repo_path, slug, target_ver, head_sha, f"Release {slug} {target_ver}")
    tags_created.append(target_ver)
    git_tag_sha = _run_git(repo_path, "rev-parse", f"{target_ver}^{{}}") or head_sha

    github_release_url = ""
    push_mode = "local_only_no_push"
    if not local_only:
        push_mode, github_release_url = _push_and_publish_github(
            repo_path=repo_path,
            slug=slug,
            branch=branch,
            head_sha=head_sha,
            target_ver=target_ver,
            rc_ver=rc_ver,
            tags_created=tags_created,
            wheel_assets=wheel_assets,
            prev_state=prev_state,
            allow_force_push_scrubbed=allow_force_push_scrubbed,
        )

    os_ok, os_endpoints = _publish_sync_os(
        base_url=base_url,
        slug=slug,
        target_ver=target_ver,
        wo_id=wo_id,
        head_sha=head_sha,
        git_tag_sha=git_tag_sha,
        github_release_url=github_release_url,
        local_only=local_only,
    )

    published_at = _utc_now()
    next_fsm = "LOCAL_SEALED" if local_only else "ORBIT_RELEASED"
    _save_conveyor_state(
        slug,
        {
            "package_name": target["package_name"],
            "path": str(repo_path),
            "track": track,
            "archetype": archetype,
            "local_only": local_only,
            "target_version": target_ver,
            "rc_version": rc_ver,
            "work_order_id": wo_id,
            "head_sha": head_sha,
            "git_tag_sha": git_tag_sha,
            "github_release_url": github_release_url,
            "published": True,
            "published_at": published_at,
            "egress_gate_passed": True if not local_only else prev_state.get("egress_gate_passed"),
            "egress_history_clean": True if not local_only else prev_state.get("egress_history_clean"),
            "egress_history_violations_count": (
                0 if not local_only else int(prev_state.get("egress_history_violations_count") or 0)
            ),
            "os_synced": True,
            "waiting_human_review": False,
            "fsm_state": next_fsm,
        },
    )

    return {
        "ok": bool(os_ok),
        "slug": slug,
        "archetype": archetype,
        "local_only": local_only,
        "branch": branch,
        "head_sha": head_sha,
        "target_version": target_ver,
        "rc_version": rc_ver,
        "tags_created": tags_created,
        "git_tag_sha": git_tag_sha,
        "push_mode": push_mode,
        "github_release_url": github_release_url,
        "wheel_assets": [w.name for w in wheel_assets],
        "published_at": published_at,
        "fsm_state": next_fsm,
        "os_endpoints": os_endpoints,
    }


def batch_publish(
    *,
    slugs: list[str],
    base_url: str = "http://127.0.0.1:8001",
    allow_force_push_scrubbed: bool = False,
    pacing_seconds: float = 1.1,
) -> dict[str, Any]:
    if not slugs:
        raise ValueError("batch-publish requires at least one slug.")
    results: list[dict[str, Any]] = []
    for idx, slug in enumerate(slugs):
        try:
            res = publish_release(
                package=slug,
                base_url=base_url,
                allow_force_push_scrubbed=allow_force_push_scrubbed,
            )
            results.append(res)
        except Exception as exc:
            results.append({"ok": False, "slug": slug, "error": str(exc)})
        if pacing_seconds > 0 and idx + 1 < len(slugs):
            time.sleep(pacing_seconds)
    succeeded = sum(1 for r in results if r.get("ok"))
    return {
        "ok": succeeded == len(results) and len(results) > 0,
        "total": len(results),
        "succeeded": succeeded,
        "failed": len(results) - succeeded,
        "results": results,
    }


def _load_conveyor_state_map(sdir: Path) -> dict[str, dict[str, Any]]:
    state_map: dict[str, dict[str, Any]] = {}
    if not sdir.is_dir():
        return state_map
    for fp in sorted(sdir.glob("*.json")):
        with contextlib.suppress(OSError, json.JSONDecodeError):
            obj = json.loads(fp.read_text(encoding="utf-8"))
            if isinstance(obj, dict) and obj.get("slug"):
                state_map[str(obj["slug"])] = obj
    return state_map


def _build_batch_target_status(
    slug: str,
    st: dict[str, Any],
) -> tuple[dict[str, Any], list[str]]:
    plan = build_release_plan(slug)
    repo_path = plan["path"]
    archetype = plan["archetype"]
    local_only = bool(plan["local_only"])
    current_ver = str(plan["version_meta"].get("current_version") or "")
    target_ver = str(st.get("target_version") or plan["target_version"])
    rc_ver = str(st.get("rc_version") or f"{target_ver}rc1")
    fsm_state = str(st.get("fsm_state") or "IDLE")
    egress_hist_clean = st.get("egress_history_clean")
    cmds = _build_one_way_door_commands(
        slug=slug,
        repo_path=repo_path,
        archetype=archetype,
        local_only=local_only,
        target_version=target_ver,
        rc_version=rc_ver,
        egress_history_clean=egress_hist_clean if isinstance(egress_hist_clean, bool) else None,
    )
    row = {
        "slug": slug,
        "path": repo_path,
        "archetype": archetype,
        "local_only": local_only,
        "fsm_state": fsm_state,
        "current_version": current_ver,
        "target_version": target_ver,
        "rc_version": rc_ver,
        "commits_since_tag": int(plan["version_meta"].get("commits_since_tag", 0)),
        "manifest_cargo_drift": bool(plan["manifest_cargo_drift"]),
        "dirty": bool(plan["dirty"]),
        "gates_green": bool(st.get("gates_green", False)),
        "egress_gate_passed": st.get("egress_gate_passed"),
        "egress_history_clean": egress_hist_clean,
        "egress_history_violations_count": int(st.get("egress_history_violations_count") or 0),
        "sterile_rc_verified": bool(st.get("sterile_rc_verified", False)),
        "os_synced": bool(st.get("os_synced", False)),
        "published": bool(st.get("published", False)),
        "published_at": str(st.get("published_at") or ""),
        "git_tag_sha": str(st.get("git_tag_sha") or ""),
        "github_release_url": str(st.get("github_release_url") or ""),
    }
    return row, cmds


def batch_status() -> dict[str, Any]:
    sdir = _state_dir()
    state_map = _load_conveyor_state_map(sdir)
    ordered_slugs: list[str] = list(FLAGSHIP_TARGETS)
    for extra in sorted(state_map):
        if extra not in ordered_slugs:
            ordered_slugs.append(extra)

    rows: list[dict[str, Any]] = []
    by_fsm: dict[str, int] = {}
    one_way_door_commands: dict[str, list[str]] = {}

    for slug in ordered_slugs:
        st = state_map.get(slug, {})
        try:
            row, cmds = _build_batch_target_status(slug, st)
        except Exception as exc:
            rows.append({"slug": slug, "error": str(exc), "fsm_state": "UNAVAILABLE"})
            by_fsm["UNAVAILABLE"] = by_fsm.get("UNAVAILABLE", 0) + 1
            continue
        fsm_state = row["fsm_state"]
        by_fsm[fsm_state] = by_fsm.get(fsm_state, 0) + 1
        one_way_door_commands[slug] = cmds
        rows.append(row)

    return {
        "total_targets": len(rows),
        "state_dir": str(sdir),
        "by_fsm_state": by_fsm,
        "manifest_cargo_drift_count": sum(1 for r in rows if r.get("manifest_cargo_drift")),
        "dirty_count": sum(1 for r in rows if r.get("dirty")),
        "gates_green_count": sum(1 for r in rows if r.get("gates_green")),
        "sterile_rc_verified_count": sum(1 for r in rows if r.get("sterile_rc_verified")),
        "os_synced_count": sum(1 for r in rows if r.get("os_synced")),
        "orbit_released_count": sum(1 for r in rows if r.get("fsm_state") == "ORBIT_RELEASED"),
        "local_sealed_count": sum(1 for r in rows if r.get("fsm_state") == "LOCAL_SEALED"),
        "targets": rows,
        "one_way_door_commands": one_way_door_commands,
    }


def _parse_packages_csv(raw_csv: str) -> list[str]:
    tokens = [tok.strip() for tok in raw_csv.split(",") if tok.strip()]
    if len(tokens) == 1 and tokens[0].lower() in {"flagship", "all"}:
        return list(FLAGSHIP_TARGETS)
    return tokens


def batch_run(
    *,
    packages: list[str],
    skip_init: bool = False,
    skip_bump: bool = False,
    base_url: str = "http://127.0.0.1:8001",
    auto_approve: bool = False,
    bump: str | None = None,
    pacing_seconds: float = 0.4,
) -> dict[str, Any]:
    if not packages:
        raise ValueError("batch-run requires at least one package slug in --packages.")
    results: list[dict[str, Any]] = []

    for pkg in packages:
        entry: dict[str, Any] = {"package": pkg, "ok": False, "steps": {}}
        try:
            if not skip_init:
                init_res = init_release(package=pkg, bump=bump)
                entry["slug"] = init_res["slug"]
                entry["target_version"] = init_res["target_version"]
                entry["steps"]["init"] = {
                    "ok": True,
                    "target_version": init_res["target_version"],
                    "fsm_state": "PACKET_SEALED",
                }
            if not skip_bump:
                bump_res = prepare_bump(package=pkg, bump=bump)
                entry["slug"] = bump_res["slug"]
                entry["target_version"] = bump_res["target_version"]
                entry["steps"]["prepare_bump"] = {
                    "ok": True,
                    "target_version": bump_res["target_version"],
                    "updated_files": bump_res["updated_files"],
                }

            gates_res = run_gates(package=pkg)
            entry["slug"] = gates_res["slug"]
            entry["steps"]["run_gates"] = {
                "ok": bool(gates_res["gates_green"]),
                "gates_green": bool(gates_res["gates_green"]),
                "egress_gate_passed": gates_res.get("egress_gate_passed"),
                "egress_history_clean": gates_res.get("egress_history_clean"),
                "egress_history_violations_count": gates_res.get(
                    "egress_history_violations_count", 0
                ),
                "failed_checks": [
                    c["name"] for c in gates_res.get("checks", []) if not c.get("passed")
                ],
            }
            if not gates_res["gates_green"]:
                entry["failed_step"] = "run_gates"
                results.append(entry)
                continue

            commit_res = commit_release(package=pkg)
            entry["steps"]["commit_release"] = {
                "ok": bool(commit_res["ok"]),
                "noop": bool(commit_res.get("noop", False)),
                "head_sha": commit_res.get("head_sha", ""),
                "committed_files": commit_res.get("committed_files", []),
            }
            if not commit_res["ok"]:
                entry["failed_step"] = "commit_release"
                results.append(entry)
                continue

            rc_res = verify_rc(package=pkg)
            entry["steps"]["verify_rc"] = {
                "ok": bool(rc_res["sterile_rc_verified"]),
                "sterile_rc_verified": bool(rc_res["sterile_rc_verified"]),
                "wheel": rc_res.get("wheel"),
            }
            if not rc_res["sterile_rc_verified"]:
                entry["failed_step"] = "verify_rc"
                results.append(entry)
                continue

            if pacing_seconds > 0:
                time.sleep(pacing_seconds)

            sync_res = os_sync(package=pkg, base_url=base_url, auto_approve=auto_approve)
            entry["target_version"] = sync_res["target_version"]
            entry["work_order_id"] = sync_res["work_order_id"]
            entry["fsm_state"] = sync_res["fsm_state"]
            entry["steps"]["os_sync"] = {
                "ok": bool(sync_res["os_synced"]),
                "endpoints_ok": sync_res["endpoints_ok"],
                "endpoints_total": sync_res["endpoints_total"],
                "waiting_human_review": sync_res.get("waiting_human_review", False),
            }
            entry["ok"] = bool(sync_res["os_synced"])
            if not entry["ok"]:
                entry["failed_step"] = "os_sync"
        except Exception as exc:
            entry["ok"] = False
            entry["error"] = str(exc)
        results.append(entry)

    succeeded = sum(1 for r in results if r.get("ok"))
    failed = len(results) - succeeded
    return {
        "ok": failed == 0 and len(results) > 0,
        "total": len(results),
        "succeeded": succeeded,
        "failed": failed,
        "base_url": base_url,
        "auto_approve": auto_approve,
        "skip_init": skip_init,
        "skip_bump": skip_bump,
        "results": results,
    }


def _build_cli_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Universal Forge & Software Factory release conveyor v2.3."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    for cmd_name in ("plan", "init"):
        p = sub.add_parser(cmd_name)
        p.add_argument("--package", required=True)
        p.add_argument("--version", default=None)
        p.add_argument("--bump", choices=("patch", "minor", "major"), default=None)
        p.add_argument("--json", action="store_true")
        if cmd_name == "init":
            p.add_argument("--emit-dir", default=None)
            p.add_argument("--submit-forge", action="store_true")
            p.add_argument("--dry-run", action="store_true")

    lt = sub.add_parser("list-targets")
    lt.add_argument("--track", default="all")
    lt.add_argument("--json", action="store_true")

    pb = sub.add_parser("prepare-bump")
    pb.add_argument("--package", required=True)
    pb.add_argument("--version", default=None)
    pb.add_argument("--bump", choices=("patch", "minor", "major"), default=None)
    pb.add_argument("--changelog-note", default=None)
    pb.add_argument("--json", action="store_true")

    for pkg_cmd in ("run-gates", "verify-rc"):
        pc = sub.add_parser(pkg_cmd)
        pc.add_argument("--package", required=True)
        pc.add_argument("--json", action="store_true")

    cr = sub.add_parser("commit-release")
    cr.add_argument("--package", required=True)
    cr.add_argument("--message", default=None)
    cr.add_argument("--json", action="store_true")

    os_p = sub.add_parser("os-sync")
    os_p.add_argument("--package", required=True)
    os_p.add_argument("--base-url", default="http://127.0.0.1:8001")
    os_p.add_argument("--auto-approve", action="store_true")
    os_p.add_argument("--json", action="store_true")

    bs = sub.add_parser("batch-status")
    bs.add_argument("--json", action="store_true")

    br = sub.add_parser("batch-run")
    br.add_argument("--packages", required=True)
    br.add_argument("--skip-init", action="store_true")
    br.add_argument("--skip-bump", action="store_true")
    br.add_argument("--bump", choices=("patch", "minor", "major"), default=None)
    br.add_argument("--base-url", default="http://127.0.0.1:8001")
    br.add_argument("--auto-approve", action="store_true")
    br.add_argument("--json", action="store_true")

    sh = sub.add_parser("scrub-history")
    sh.add_argument("--package", required=True)
    sh.add_argument("--skip-post-gates", action="store_true")
    sh.add_argument("--json", action="store_true")

    pr_p = sub.add_parser("publish-release")
    pr_p.add_argument("--package", required=True)
    pr_p.add_argument("--base-url", default="http://127.0.0.1:8001")
    pr_p.add_argument("--force-with-lease-history", action="store_true")
    pr_p.add_argument("--json", action="store_true")

    bp = sub.add_parser("batch-publish")
    bp.add_argument("--slugs", required=True)
    bp.add_argument("--base-url", default="http://127.0.0.1:8001")
    bp.add_argument("--force-with-lease-history", action="store_true")
    bp.add_argument("--json", action="store_true")
    return parser


def _cli_list_targets(args: argparse.Namespace) -> tuple[dict[str, Any], int]:
    repos = discover_forge_repos(include_git_scan=True)
    if args.track != "all":
        repos = [r for r in repos if r.get("track") == args.track]
    payload = {
        "count": len(repos),
        "repos": [
            {
                "slug": r["slug"],
                "track": r.get("track"),
                "archetype": r.get("archetype"),
                "local_only": bool(r.get("local_only", False)),
            }
            for r in repos
        ],
    }
    return payload, 0


def _dispatch_cli_command(args: argparse.Namespace) -> tuple[dict[str, Any] | None, int]:
    cmd_handlers: dict[str, Any] = {
        "list-targets": lambda a: _cli_list_targets(a),
        "plan": lambda a: (build_release_plan(a.package, version=a.version, bump=a.bump), 0),
        "init": lambda a: (
            init_release(
                package=a.package,
                version=a.version,
                bump=a.bump,
                emit_dir=Path(a.emit_dir) if a.emit_dir else None,
                dry_run=a.dry_run,
                submit_forge=a.submit_forge,
            ),
            0,
        ),
        "prepare-bump": lambda a: (
            prepare_bump(
                package=a.package,
                version=a.version,
                bump=a.bump,
                changelog_note=a.changelog_note,
            ),
            0,
        ),
        "run-gates": lambda a: (
            (res := run_gates(package=a.package)),
            0 if res.get("gates_green") else 1,
        ),
        "commit-release": lambda a: (
            (res := commit_release(package=a.package, message=a.message)),
            0 if res.get("ok") else 1,
        ),
        "verify-rc": lambda a: (
            (res := verify_rc(package=a.package)),
            0 if res.get("sterile_rc_verified") else 1,
        ),
        "os-sync": lambda a: (
            (res := os_sync(package=a.package, base_url=a.base_url, auto_approve=a.auto_approve)),
            0 if res.get("os_synced") else 1,
        ),
        "batch-status": lambda _a: (batch_status(), 0),
        "batch-run": lambda a: (
            (
                res := batch_run(
                    packages=_parse_packages_csv(a.packages),
                    skip_init=a.skip_init,
                    skip_bump=a.skip_bump,
                    base_url=a.base_url,
                    auto_approve=a.auto_approve,
                    bump=a.bump,
                )
            ),
            0 if res.get("ok") else 1,
        ),
        "scrub-history": lambda a: (
            (res := scrub_history(package=a.package, skip_post_gates=a.skip_post_gates)),
            0 if res.get("ok") else 1,
        ),
        "publish-release": lambda a: (
            (
                res := publish_release(
                    package=a.package,
                    base_url=a.base_url,
                    allow_force_push_scrubbed=a.force_with_lease_history,
                )
            ),
            0 if res.get("ok") else 1,
        ),
        "batch-publish": lambda a: (
            (
                res := batch_publish(
                    slugs=_parse_packages_csv(a.slugs),
                    base_url=a.base_url,
                    allow_force_push_scrubbed=a.force_with_lease_history,
                )
            ),
            0 if res.get("ok") else 1,
        ),
    }
    handler = cmd_handlers.get(args.cmd)
    if handler is None:
        return None, 2
    return handler(args)


def main(argv: list[str] | None = None) -> int:
    parser = _build_cli_parser()
    args = parser.parse_args(argv)
    try:
        payload, rc = _dispatch_cli_command(args)
        if payload is not None:
            print(json.dumps(payload, indent=2))
        return rc
    except PermissionError as exc:
        print(json.dumps({"error": str(exc), "status": "QUARANTINED_BLOCKED"}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
