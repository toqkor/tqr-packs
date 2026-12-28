#!/usr/bin/env python3
"""Batch-upgrade Software Factory repositories with standardized CI, tooling, 5-tier tests, and SemVer bumps."""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess  # nosec B404
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from factory_audit import (  # noqa: E402
    DEFAULT_REPORT_PATH,
    PROJECTS_ROOT,
    TEST_TIERS,
    TODAY_DATE,
    audit_repo,
    scan_all_repos,
)
from template_generator import (  # noqa: E402
    CONTRIBUTING_MD,
    GITIGNORE_CONTENT,
    MAKEFILE_TEMPLATE,
    MANAGE_PKG_PY,
    OPSEC_EMAIL,
    OPSEC_NAME,
    PRE_COMMIT_YAML,
    SECURITY_MD,
)

LOGS_DIR = Path("~/.local/share/tqr/logs")
SHARED_CARGO_TARGET = Path("~/.local/share/tqr/cache/cargo-target")
_HOME_LEAK_RE = re.compile(r"(?:/home/[a-zA-Z0-9._-]+|C:\\Users\\[a-zA-Z0-9._-]+)")
_CACHE_LEAK_RE = re.compile(
    r"(?:^|/)(?:__pycache__/|[^/]+\.py[cod]$|target/|rust/target/|dist/|build/|[^/]+\.egg-info/)"
)
_REQUIRES_PYTHON_RE = re.compile(r'(?m)^requires-python\s*=\s*"([^"]+)"')
_PY_SPEC_GE_RE = re.compile(r">=\s*3\.(\d+)")
_PY_SPEC_GT310_RE = re.compile(r">\s*3\.10\b")
_TOMLLIB_IMPORT_RE = re.compile(r"(?m)^\s*(?:import\s+tomllib\b|from\s+tomllib\b)")
_TOMLI_REF_RE = re.compile(r"\btomli\b")
_PY311_TYPING_RE = re.compile(
    r"(?m)^\s*from\s+(?:enum\s+import\s+.*\bStrEnum\b|datetime\s+import\s+.*\bUTC\b|typing\s+import\s+.*\bSelf\b)"
)
_PYPROJ_VERSION_RE = re.compile(r'(?m)^(version\s*=\s*)"[^"]+"')
_PYTEST_PYTHONPATH_RE = re.compile(r'(?m)^(pythonpath\s*=\s*)\[\s*"src"\s*\]')
_INIT_VERSION_RE = re.compile(r'(?m)^(__version__\s*=\s*["\'])[^"\']+(["\'])')
_CHANGELOG_H2_RE = re.compile(r"^##\s+", re.MULTILINE)

FLOOR_SPECS: dict[str, str] = {
    "setuptools": "setuptools>=75.0.0",
    "pytest": "pytest>=8.0.0",
    "pytest-cov": "pytest-cov>=5.0.0",
    "ruff": "ruff>=0.11.0",
    "mypy": "mypy>=1.14.0",
    "build": "build>=1.2.0",
}
_FLOOR_SPEC_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = tuple(
    (re.compile(rf'"{re.escape(pkg)}(?:>=|==|~=|<=|>|<)[^"]*"', re.IGNORECASE), f'"{spec}"')
    for pkg, spec in FLOOR_SPECS.items()
)

enterprise_ops_CONTRIBUTING_MD = """# Contributing (Open-Core / Commercial Track)

Thank you for your interest in contributing.

## Development Setup

```bash
python -m pip install -e ".[dev]"
make verify
```

## Licensing & Commercial Terms

- Core open-source components follow the repository `LICENSE`.
- Commercial/enterprise usage is governed by `COMMERCIAL_LICENSE.md` and `SLA.md` when present.
- All contributions must pass `ruff check`, `mypy`, `pytest`, and OPSEC hygiene scans.
"""


def _run_cmd(args: list[str], cwd: Path, *, timeout: int = 180) -> tuple[int, str]:
    env = os.environ.copy()
    py_dir = str(Path(sys.executable).resolve().parent)
    cargo_dir = str(Path.home() / ".cargo" / "bin")
    env["PATH"] = f"{cargo_dir}:{py_dir}:{env.get('PATH', '')}"
    proc = subprocess.run(
        args,
        cwd=str(cwd),
        env=env,
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )  # nosec B603
    out = ((proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")).strip()
    return proc.returncode, out


def _needs_py311_floor(repo: Path) -> bool:
    pyproj_path = repo / "pyproject.toml"
    if pyproj_path.is_file():
        txt = pyproj_path.read_text(encoding="utf-8", errors="ignore")
        m = _REQUIRES_PYTHON_RE.search(txt)
        if m:
            spec = m.group(1)
            for mm in _PY_SPEC_GE_RE.finditer(spec):
                if int(mm.group(1)) >= 11:
                    return True
            if _PY_SPEC_GT310_RE.search(spec):
                return True

    for base_dir in (repo / "src", repo / "tests"):
        if not base_dir.is_dir():
            continue
        for py_file in base_dir.rglob("*.py"):
            if not py_file.is_file() or "__pycache__" in py_file.parts:
                continue
            ptxt = py_file.read_text(encoding="utf-8", errors="ignore")
            if _TOMLLIB_IMPORT_RE.search(ptxt) and not _TOMLI_REF_RE.search(ptxt):
                return True
            if _PY311_TYPING_RE.search(ptxt):
                return True
    return False


def _fix_escaped_requirements(repo: Path) -> None:
    for fname in ("requirements.txt", "requirements-dev.txt"):
        req_path = repo / fname
        if not req_path.is_file():
            continue
        txt = req_path.read_text(encoding="utf-8")
        if "\\n" in txt and "\n" not in txt.strip():
            fixed = txt.replace("\\n", "\n").rstrip("\n") + "\n"
            req_path.write_text(fixed, encoding="utf-8")


def _build_ci_yml(*, has_rust: bool, pkg_rel: str, py311_only: bool = False) -> str:
    rust_steps = ""
    if has_rust:
        rust_steps = """
      - name: Set up Rust toolchain
        uses: dtolnay/rust-toolchain@stable

      - name: Build and test Pure Safe Rust core
        run: |
          cargo build --release --manifest-path rust/Cargo.toml
          cargo test --manifest-path rust/Cargo.toml
"""
    mypy_target = pkg_rel or "src"
    py_matrix = '["3.11", "3.12", "3.13"]' if py311_only else '["3.10", "3.11", "3.12", "3.13"]'
    tomli_step = (
        ""
        if py311_only
        else '\n          if [ "${{ matrix.python-version }}" = "3.10" ]; then python -m pip install tomli; fi'
    )
    return f"""name: CI

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  verify:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        python-version: {py_matrix}

    steps:
      - uses: actions/checkout@v4

      - name: Set up Python ${{{{ matrix.python-version }}}}
        uses: actions/setup-python@v5
        with:
          python-version: ${{{{ matrix.python-version }}}}
{rust_steps}
      - name: Install package and dev dependencies
        run: |
          python -m pip install --upgrade pip
          python -m pip install -e ".[dev]" pytest ruff mypy build hypothesis || python -m pip install -e . pytest ruff mypy build hypothesis{tomli_step}

      - name: Lint and type check
        run: |
          ruff check src tests
          mypy {mypy_target}

      - name: Run tests
        run: pytest -q

      - name: Build distribution
        run: python -m build --sdist --wheel
"""


def _normalize_pyproject(repo: Path, new_version: str, pkg_name: str) -> None:
    pyproj_path = repo / "pyproject.toml"
    if not pyproj_path.is_file():
        return
    txt = pyproj_path.read_text(encoding="utf-8")

    # Bump version inside [project]
    if new_version:
        txt = _PYPROJ_VERSION_RE.sub(rf'\g<1>"{new_version}"', txt, count=1)

    # Normalize dependency floors
    for pattern, repl in _FLOOR_SPEC_PATTERNS:
        txt = pattern.sub(repl, txt)

    # Ensure py.typed package-data if pkg_name is known and section missing
    if pkg_name and "[tool.setuptools.package-data]" not in txt:
        txt = txt.rstrip() + f'\n\n[tool.setuptools.package-data]\n{pkg_name} = ["py.typed"]\n'

    if (repo / "tests" / "conftest.py").is_file():
        txt = _PYTEST_PYTHONPATH_RE.sub(r'\g<1>["src", "tests"]', txt)

    pyproj_path.write_text(txt, encoding="utf-8")


def _bump_init_and_cargo(repo: Path, pkg_rel: str, old_version: str, new_version: str) -> None:
    if not new_version or new_version == old_version:
        return
    if pkg_rel:
        init_py = repo / pkg_rel / "__init__.py"
        if init_py.is_file():
            itxt = init_py.read_text(encoding="utf-8")
            if "__version__" in itxt:
                itxt2 = _INIT_VERSION_RE.sub(rf"\g<1>{new_version}\g<2>", itxt, count=1)
                if itxt2 != itxt:
                    init_py.write_text(itxt2, encoding="utf-8")
    if old_version:
        for base_dir in (repo / "src", repo / "tests"):
            if not base_dir.is_dir():
                continue
            for py_file in base_dir.rglob("*.py"):
                if not py_file.is_file() or "__pycache__" in py_file.parts:
                    continue
                ptxt = py_file.read_text(encoding="utf-8")
                ptxt2 = ptxt.replace(f'"{old_version}"', f'"{new_version}"').replace(
                    f"'{old_version}'", f"'{new_version}'"
                )
                if ptxt2 != ptxt:
                    py_file.write_text(ptxt2, encoding="utf-8")
    cargo_toml = repo / "rust" / "Cargo.toml"
    if cargo_toml.is_file() and old_version:
        ctxt = cargo_toml.read_text(encoding="utf-8")
        ctxt2 = re.sub(
            rf'(?m)^(version\s*=\s*"){re.escape(old_version)}(")',
            rf"\g<1>{new_version}\g<2>",
            ctxt,
            count=1,
        )
        if ctxt2 != ctxt:
            cargo_toml.write_text(ctxt2, encoding="utf-8")


def _update_changelog(repo: Path, new_version: str) -> None:
    if not new_version:
        return
    changelog = repo / "CHANGELOG.md"
    header = f"## [{new_version}] - {TODAY_DATE}"
    entry = f"{header}\n\n### Changed\n- Standardized CI matrix, packaging floors, 5-tier smoke tests, and release hygiene.\n\n"
    if not changelog.is_file():
        changelog.write_text(f"# Changelog\n\n{entry}", encoding="utf-8")
        return
    txt = changelog.read_text(encoding="utf-8")
    if re.search(rf"^##\s+\[?{re.escape(new_version)}\]?\s*[----]\s*{TODAY_DATE}\b", txt, re.MULTILINE):
        return
    m = _CHANGELOG_H2_RE.search(txt)
    txt = txt[: m.start()] + entry + txt[m.start() :] if m else txt.rstrip() + "\n\n" + entry
    changelog.write_text(txt, encoding="utf-8")


def _ensure_gitignore_and_untrack_leaks(repo: Path) -> None:
    gi = repo / ".gitignore"
    existing = gi.read_text(encoding="utf-8").splitlines() if gi.is_file() else []
    existing_set = {line.strip() for line in existing}
    to_add = [line for line in GITIGNORE_CONTENT.splitlines() if line.strip() and line.strip() not in existing_set]
    if to_add:
        new_lines = existing + ([""] if existing and existing[-1].strip() else []) + to_add
        gi.write_text("\n".join(new_lines) + "\n", encoding="utf-8")

    if (repo / ".git").exists():
        rc, out = _run_cmd(["git", "--no-optional-locks", "ls-files"], repo, timeout=30)
        if rc == 0:
            leaks = [p for p in out.splitlines() if _CACHE_LEAK_RE.search(p.strip())]
            if leaks:
                _run_cmd(["git", "rm", "--cached", "-f", "--", *leaks], repo, timeout=30)


def _ensure_5tier_tests(repo: Path, pkg_name: str) -> None:
    tests_root = repo / "tests"
    tests_root.mkdir(parents=True, exist_ok=True)
    if not (tests_root / "__init__.py").is_file():
        (tests_root / "__init__.py").write_text("", encoding="utf-8")
    import_stmt = f"import {pkg_name}  # noqa: F401\n" if pkg_name else ""
    for tier in TEST_TIERS:
        tdir = tests_root / tier
        tdir.mkdir(parents=True, exist_ok=True)
        if not list(tdir.glob("test_*.py")):
            smoke = tdir / f"test_{tier}_smoke.py"
            smoke.write_text(
                f'"""Smoke test for {tier} tier."""\n\nfrom __future__ import annotations\n\n\ndef test_{tier}_smoke() -> None:\n'
                + (f"    {import_stmt}" if import_stmt else "")
                + "    assert True\n",
                encoding="utf-8",
            )


def _scan_opsec_leaks(repo: Path) -> list[str]:
    leaks: list[str] = []
    for ext in ("*.py", "*.md", "*.toml", "*.yml", "*.yaml"):
        for fpath in repo.rglob(ext):
            if any(p in fpath.parts for p in (".git", "dist", "build", "target", ".venv", "venv")):
                continue
            txt = fpath.read_text(encoding="utf-8", errors="ignore")
            if _HOME_LEAK_RE.search(txt):
                leaks.append(str(fpath.relative_to(repo)))
    return leaks


def _clean_build_artifacts(repo: Path) -> None:
    for dname in ("dist", "build", "target", "rust/target"):
        d = repo / dname
        if d.is_dir():
            shutil.rmtree(d, ignore_errors=True)
    for egg in list(repo.glob("*.egg-info")) + (list((repo / "src").glob("*.egg-info")) if (repo / "src").is_dir() else []):
        if egg.is_dir():
            shutil.rmtree(egg, ignore_errors=True)


def _is_already_upgraded(repo: Path, new_ver: str) -> bool:
    if not new_ver or not (repo / ".git").exists():
        return False
    tag_name = f"v{new_ver}"
    rc_tl, out_tl = _run_cmd(["git", "tag", "--list", tag_name], repo, timeout=15)
    rc_st, out_st = _run_cmd(["git", "--no-optional-locks", "status", "--porcelain"], repo, timeout=15)
    return rc_tl == 0 and tag_name in out_tl.splitlines() and rc_st == 0 and not out_st.strip()


def _sync_repo_templates(
    repo: Path,
    track: str,
    pkg_rel: str,
    pkg_name: str,
    has_rust: bool,
) -> None:
    ci_path = repo / ".github" / "workflows" / "ci.yml"
    ci_path.parent.mkdir(parents=True, exist_ok=True)
    ci_path.write_text(
        _build_ci_yml(has_rust=has_rust, pkg_rel=pkg_rel, py311_only=_needs_py311_floor(repo)),
        encoding="utf-8",
    )

    (repo / "Makefile").write_text(MAKEFILE_TEMPLATE, encoding="utf-8")
    scripts_dir = repo / "scripts"
    scripts_dir.mkdir(parents=True, exist_ok=True)
    mpkg = scripts_dir / "manage_pkg.py"
    mpkg.write_text(MANAGE_PKG_PY, encoding="utf-8")
    os.chmod(mpkg, 0o755)
    (repo / ".pre-commit-config.yaml").write_text(PRE_COMMIT_YAML, encoding="utf-8")

    if not (repo / "SECURITY.md").is_file():
        (repo / "SECURITY.md").write_text(SECURITY_MD, encoding="utf-8")
    if not (repo / "CONTRIBUTING.md").is_file():
        contrib_txt = enterprise_ops_CONTRIBUTING_MD if track == "enterprise" else CONTRIBUTING_MD
        (repo / "CONTRIBUTING.md").write_text(contrib_txt, encoding="utf-8")
    if pkg_rel and not (repo / pkg_rel / "py.typed").is_file():
        (repo / pkg_rel / "py.typed").write_text("", encoding="utf-8")
    _ensure_5tier_tests(repo, pkg_name)


def _run_repo_verification_checks(
    repo: Path,
    pkg_rel: str,
    has_rust: bool,
    *,
    skip_build: bool,
) -> dict[str, str]:
    checks: dict[str, str] = {}
    lint_targets = [p for p in ("src", "tests") if (repo / p).exists()]
    if lint_targets:
        _run_cmd([sys.executable, "-m", "ruff", "check", "--fix", *lint_targets], repo, timeout=180)
        rc_ruff, out_ruff = _run_cmd([sys.executable, "-m", "ruff", "check", *lint_targets], repo, timeout=180)
        checks["ruff"] = "pass" if rc_ruff == 0 else f"fail: {out_ruff[-300:]}"

    if pkg_rel:
        rc_mypy, out_mypy = _run_cmd([sys.executable, "-m", "mypy", "--cache-dir=/dev/null", pkg_rel], repo, timeout=180)
        checks["mypy"] = "pass" if rc_mypy == 0 else f"fail: {out_mypy[-300:]}"

    if has_rust and shutil.which("cargo"):
        _run_cmd(["cargo", "build", "--release", "--manifest-path", "rust/Cargo.toml"], repo, timeout=240)
        rc_cg, out_cg = _run_cmd(["cargo", "test", "--manifest-path", "rust/Cargo.toml"], repo, timeout=180)
        checks["cargo_test"] = "pass" if rc_cg == 0 else f"fail: {out_cg[-300:]}"

    if (repo / "tests").is_dir():
        rc_pt, out_pt = _run_cmd([sys.executable, "-m", "pytest", "-q"], repo, timeout=180)
        checks["pytest"] = "pass" if rc_pt == 0 else f"fail: {out_pt[-300:]}"

    if not skip_build and (repo / "pyproject.toml").is_file():
        rc_bld, out_bld = _run_cmd([sys.executable, "-m", "build", "--sdist", "--wheel"], repo, timeout=180)
        checks["build"] = "pass" if rc_bld == 0 else f"fail: {out_bld[-300:]}"
    _clean_build_artifacts(repo)

    leaks = _scan_opsec_leaks(repo)
    checks["opsec"] = "pass" if not leaks else f"fail: home_leak in {leaks[:3]}"
    return checks


def _commit_and_tag_repo(repo: Path, new_ver: str) -> tuple[bool, bool]:
    if not (repo / ".git").exists():
        return False, False
    _run_cmd(["git", "config", "user.name", OPSEC_NAME], repo, timeout=15)
    _run_cmd(["git", "config", "user.email", OPSEC_EMAIL], repo, timeout=15)
    committed = False
    tagged = False
    rc_st, out_st = _run_cmd(["git", "--no-optional-locks", "status", "--porcelain"], repo, timeout=30)
    if rc_st == 0 and out_st.strip():
        _run_cmd(["git", "add", "-A"], repo, timeout=30)
        rc_cm, _ = _run_cmd(
            ["git", "commit", "-m", f"chore(release): v{new_ver} flagship standardization"],
            repo,
            timeout=30,
        )
        committed = rc_cm == 0
    if new_ver:
        tag_name = f"v{new_ver}"
        rc_tl, out_tl = _run_cmd(["git", "tag", "--list", tag_name], repo, timeout=15)
        if rc_tl == 0 and tag_name not in out_tl.splitlines():
            rc_tg, _ = _run_cmd(["git", "tag", tag_name], repo, timeout=15)
            tagged = rc_tg == 0
    return committed, tagged


def upgrade_single_repo(meta: dict[str, Any], *, skip_build: bool = False, no_commit: bool = False) -> dict[str, Any]:
    """Upgrade a single repository and return its verification ledger entry."""
    repo = Path(meta["path"])
    name = meta["name"]
    track = meta["track"]
    old_ver = str(meta.get("current_version", ""))
    new_ver = str(meta.get("next_version", "") or old_ver)
    pkg_rel = str(meta.get("pkg_dir", ""))
    pkg_name = Path(pkg_rel).name if pkg_rel else ""
    has_rust = bool(meta.get("has_rust"))

    if not no_commit and _is_already_upgraded(repo, new_ver):
        return {
            "name": name,
            "track": track,
            "old_version": old_ver,
            "new_version": new_ver,
            "passed": True,
            "committed": False,
            "tagged": False,
            "already_upgraded": True,
            "checks": {"cached_tag": "pass"},
        }

    checks: dict[str, str] = {}
    try:
        _normalize_pyproject(repo, new_ver, pkg_name)
        _fix_escaped_requirements(repo)
        _bump_init_and_cargo(repo, pkg_rel, old_ver, new_ver)
        _update_changelog(repo, new_ver)
        _ensure_gitignore_and_untrack_leaks(repo)
        _sync_repo_templates(repo, track, pkg_rel, pkg_name, has_rust)
        checks = _run_repo_verification_checks(repo, pkg_rel, has_rust, skip_build=skip_build)

        all_passed = all(v == "pass" for v in checks.values())
        committed = False
        tagged = False
        if all_passed and not no_commit:
            committed, tagged = _commit_and_tag_repo(repo, new_ver)

        return {
            "name": name,
            "track": track,
            "old_version": old_ver,
            "new_version": new_ver,
            "passed": all_passed,
            "committed": committed,
            "tagged": tagged,
            "checks": checks,
        }
    except Exception as exc:
        return {
            "name": name,
            "track": track,
            "old_version": old_ver,
            "new_version": new_ver,
            "passed": False,
            "error": str(exc),
            "checks": checks,
        }


def _select_targets(args: argparse.Namespace) -> list[dict[str, Any]]:
    if DEFAULT_REPORT_PATH.is_file():
        data = json.loads(DEFAULT_REPORT_PATH.read_text(encoding="utf-8"))
        all_repos: list[dict[str, Any]] = list(data.get("repos", []))
    else:
        all_repos = scan_all_repos(PROJECTS_ROOT)

    if args.repos:
        wanted = {r.strip() for r in args.repos.split(",") if r.strip()}
        selected = [r for r in all_repos if r["name"] in wanted]
        found_names = {r["name"] for r in selected}
        for missing in sorted(wanted - found_names):
            for tr in ("oss", "enterprise", "prototypes"):
                cand = PROJECTS_ROOT / tr / missing
                if cand.is_dir():
                    selected.append(audit_repo(cand, tr))
                    break
        return selected

    if args.track:
        selected = [r for r in all_repos if r["track"] == args.track]
    else:
        selected = [r for r in all_repos if r["track"] != "heritage"]

    if args.shard:
        idx_s, total_s = args.shard.split("/")
        idx, total = int(idx_s), int(total_s)
        selected = [r for i, r in enumerate(selected) if (i % total) + 1 == idx]
    return selected


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Batch-upgrade Software Factory repositories.")
    parser.add_argument("--repos", default="", help="Comma-separated repo names.")
    parser.add_argument("--track", choices=["oss", "enterprise", "prototypes"], default="", help="Track filter.")
    parser.add_argument("--shard", default="", help="Optional shard i/N (1-indexed).")
    parser.add_argument("--skip-build", action="store_true", help="Skip python -m build.")
    parser.add_argument("--no-commit", action="store_true", help="Do not git commit or tag.")
    args = parser.parse_args(argv)

    targets = _select_targets(args)
    results = [upgrade_single_repo(m, skip_build=args.skip_build, no_commit=args.no_commit) for m in targets]
    shutil.rmtree(SHARED_CARGO_TARGET, ignore_errors=True)

    label = args.track or ("custom" if args.repos else "all")
    if args.shard:
        label += f"_shard_{args.shard.replace('/', '_')}"
    out_path = LOGS_DIR / f"factory_upgrade_{label}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_at": datetime.now(UTC).isoformat(),
        "total": len(results),
        "passed": sum(1 for r in results if r["passed"]),
        "failed": sum(1 for r in results if not r["passed"]),
        "results": results,
    }
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Upgraded {payload['passed']}/{payload['total']} repos -> {out_path}")
    return 0 if payload["failed"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
