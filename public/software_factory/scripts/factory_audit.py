#!/usr/bin/env python3
"""Audit all Software Factory tracks (oss, enterprise, prototypes, heritage) and 4 target line profiles."""

from __future__ import annotations

import argparse
import json
import re
import subprocess  # nosec B404
import sys
import tomllib
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

PROJECTS_ROOT = Path("${HOME}/src/projects")
TRACK_DIRS: tuple[str, ...] = ("oss", "enterprise", "prototypes", "heritage")
ARCHETYPES: tuple[str, ...] = (
    "pure-python",
    "rust-python-hybrid",
    "open-core-enterprise",
    "ideation_core-prototype",
    "heritage",
    "tqr-internal",
)
TARGET_LINE_PROFILES: tuple[str, ...] = ("email_delivery_sdk", "smtp_service", "editorial_corpus", "projects-fleet")
_TQR_INTERNAL_NAMES: frozenset[str] = frozenset({"tqr", "tqr-engine", "tqr-core", ".ai"})
SKIP_DIRS: frozenset[str] = frozenset(
    {"oss-template", "project-template", "scripts", "__pycache__", "tests", "node_modules", ".git"}
)
PRIVATE_REPOS: frozenset[str] = frozenset(
    {"editorial_corpus", "editorial_corpus-citeguard", "editorial_corpus-zeigarnik-citation-verifier", "tqr", "tqr-engine", "tqr-core", "ideation_os"}
)
_PRIVATE_PREFIX_RE = re.compile(r"^editorial_corpus(?:[-_]|$)", re.IGNORECASE)
_contributor_REMOTE_RE = re.compile(r"github\.com[:/]contributor/([^/\s]+?)(?:\.git)?$", re.IGNORECASE)
_SEMVER_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)(.*)$")
TEST_TIERS: tuple[str, ...] = ("unit", "integration", "property", "fuzz", "mutation")
TODAY_DATE = "2026-12-12"
DEFAULT_REPORT_PATH = Path("~/.local/share/tqr/logs/factory_audit_report.json")


def is_private_slug(slug: str) -> bool:
    """Return True if slug is on the private blocklist."""
    norm = slug.strip()
    return not norm or norm in PRIVATE_REPOS or bool(_PRIVATE_PREFIX_RE.match(norm))


def _git_remote_info(repo: Path) -> tuple[str, str]:
    """Return (remote_url, remote_kind) where remote_kind is public_contributor or local_only."""
    if not (repo / ".git").exists():
        return "", "local_only"
    proc = subprocess.run(
        ["git", "--no-optional-locks", "remote", "get-url", "origin"],
        cwd=str(repo),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=15,
        check=False,
    )  # nosec B603
    if proc.returncode != 0:
        return "", "local_only"
    url = proc.stdout.strip()
    m = _contributor_REMOTE_RE.search(url)
    if m and not is_private_slug(m.group(1)) and not is_private_slug(repo.name):
        return url, "public_contributor"
    return url, "local_only"


def detect_archetype(repo: Path, track: str) -> str:
    """Classify repository into one of the 6 canonical Software Factory ARCHETYPES."""
    if track == "heritage":
        return "heritage"
    if track == "enterprise":
        return "open-core-enterprise"
    if track == "prototypes":
        return "ideation_core-prototype"
    if repo.name in _TQR_INTERNAL_NAMES or (repo / "domains" / "software_factory").is_dir():
        return "tqr-internal"
    if (repo / "rust" / "Cargo.toml").is_file() or (repo / "Cargo.toml").is_file():
        return "rust-python-hybrid"
    return "pure-python"


def detect_target_line_profile(repo: Path) -> str:
    """Map repository to one of the 4 Target Production Line Profiles."""
    name = repo.name.lower()
    if "email_service" in name:
        return "email_delivery_sdk"
    if "smtp_service" in name:
        return "smtp_service"
    if _PRIVATE_PREFIX_RE.match(name):
        return "editorial_corpus"
    return "projects-fleet"


def compute_next_semver(current: str, changelog_path: Path, *, today: str = TODAY_DATE) -> str:
    """Return current version if already bumped today in CHANGELOG.md, else patch + 1."""
    if not current:
        return "0.1.0"
    if changelog_path.is_file():
        txt = changelog_path.read_text(encoding="utf-8", errors="ignore")
        if re.search(rf"^##\s+\[?{re.escape(current)}\]?\s*[----]\s*{re.escape(today)}\b", txt, re.MULTILINE):
            return current
    m = _SEMVER_RE.match(current.strip())
    if not m:
        return current
    major, minor, patch, suffix = int(m.group(1)), int(m.group(2)), int(m.group(3)), m.group(4)
    if suffix:
        return f"{major}.{minor}.{patch + 1}"
    return f"{major}.{minor}.{patch + 1}"


def _discover_pkg_dir(repo: Path) -> Path | None:
    src = repo / "src"
    if src.is_dir():
        for child in sorted(src.iterdir()):
            if child.is_dir() and not child.name.endswith(".egg-info") and (child / "__init__.py").is_file():
                return child
    for child in sorted(repo.iterdir()):
        if child.is_dir() and child.name not in SKIP_DIRS and (child / "__init__.py").is_file():
            return child
    return None


def audit_repo(repo: Path, track: str) -> dict[str, Any]:
    """Inspect a single repository and return structured audit metadata."""
    pyproj_path = repo / "pyproject.toml"
    current_version = ""
    has_pyproject = pyproj_path.is_file()
    if has_pyproject:
        try:
            data = tomllib.loads(pyproj_path.read_text(encoding="utf-8"))
            current_version = str(data.get("project", {}).get("version", "")).strip()
        except (OSError, tomllib.TOMLDecodeError):
            current_version = ""

    remote_url, remote_kind = _git_remote_info(repo)
    archetype = detect_archetype(repo, track)
    line_profile = detect_target_line_profile(repo)
    changelog_path = repo / "CHANGELOG.md"
    next_version = compute_next_semver(current_version, changelog_path) if has_pyproject else ""
    pkg_dir = _discover_pkg_dir(repo)

    missing_items: list[str] = []
    if not (repo / ".github" / "workflows" / "ci.yml").is_file():
        missing_items.append(".github/workflows/ci.yml")
    if not (repo / "Makefile").is_file():
        missing_items.append("Makefile")
    if not (repo / "scripts" / "manage_pkg.py").is_file():
        missing_items.append("scripts/manage_pkg.py")
    if not (repo / ".pre-commit-config.yaml").is_file():
        missing_items.append(".pre-commit-config.yaml")
    if not (repo / "SECURITY.md").is_file():
        missing_items.append("SECURITY.md")
    if not (repo / "CONTRIBUTING.md").is_file():
        missing_items.append("CONTRIBUTING.md")
    if not (repo / "docs").is_dir() or not list((repo / "docs").glob("*.md")):
        missing_items.append("docs/*.md")
    if pkg_dir is not None and not (pkg_dir / "py.typed").is_file():
        missing_items.append(f"{pkg_dir.relative_to(repo)}/py.typed")

    missing_tiers = [
        tier
        for tier in TEST_TIERS
        if not (repo / "tests" / tier).is_dir() or not list((repo / "tests" / tier).glob("test_*.py"))
    ]

    return {
        "name": repo.name,
        "track": track,
        "archetype": archetype,
        "line_profile": line_profile,
        "path": str(repo),
        "private": is_private_slug(repo.name),
        "remote_url": remote_url,
        "remote_kind": remote_kind,
        "has_pyproject": has_pyproject,
        "has_rust": (repo / "rust" / "Cargo.toml").is_file(),
        "pkg_dir": str(pkg_dir.relative_to(repo)) if pkg_dir is not None else "",
        "current_version": current_version,
        "next_version": next_version,
        "needs_bump": bool(next_version and next_version != current_version),
        "missing_items": missing_items,
        "missing_test_tiers": missing_tiers,
    }


def scan_all_repos(projects_root: Path = PROJECTS_ROOT) -> list[dict[str, Any]]:
    """Scan all configured tracks under `projects_root`."""
    entries: list[dict[str, Any]] = []
    for track in TRACK_DIRS:
        track_dir = projects_root / track
        if not track_dir.is_dir():
            continue
        for child in sorted(track_dir.iterdir()):
            if not child.is_dir() or child.name.startswith(".") or child.name in SKIP_DIRS:
                continue
            if not (child / "pyproject.toml").is_file() and not (child / ".git").exists():
                continue
            entries.append(audit_repo(child, track))
    return entries


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit Software Factory repositories.")
    parser.add_argument("--projects-root", type=Path, default=PROJECTS_ROOT)
    parser.add_argument("--output", type=Path, default=DEFAULT_REPORT_PATH)
    args = parser.parse_args(argv)

    repos = scan_all_repos(args.projects_root)
    summary = {
        "generated_at": datetime.now(UTC).isoformat(),
        "projects_root": str(args.projects_root),
        "total_repos": len(repos),
        "by_track": {t: sum(1 for r in repos if r["track"] == t) for t in TRACK_DIRS},
        "by_archetype": {a: sum(1 for r in repos if r["archetype"] == a) for a in ARCHETYPES},
        "by_line_profile": {p: sum(1 for r in repos if r["line_profile"] == p) for p in TARGET_LINE_PROFILES},
        "public_contributor": sum(1 for r in repos if r["remote_kind"] == "public_contributor"),
        "local_only": sum(1 for r in repos if r["remote_kind"] == "local_only"),
        "needs_bump": sum(1 for r in repos if r["needs_bump"]),
        "repos": repos,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote audit report ({len(repos)} repos) to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
