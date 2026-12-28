#!/usr/bin/env python3
"""Generate and maintain the flagship `project-template` repository and sync `oss-template`."""

from __future__ import annotations

import argparse
import os
import subprocess  # nosec B404
import sys
from pathlib import Path

OPSEC_NAME = "maintainer contributor"
OPSEC_EMAIL = "61395455+contributor@users.noreply.github.com"
DEFAULT_TARGET = Path("${HOME}/src/projects/project-template")
OSS_TEMPLATE_DIR = Path("${HOME}/src/projects/oss/oss-template")

GITIGNORE_CONTENT = """__pycache__/
*.py[cod]
*$py.class
.pytest_cache/
.mypy_cache/
.ruff_cache/
.mutmut-cache
mutants/
rust/target/
target/
dist/
build/
*.egg-info/
.coverage
htmlcov/
.venv/
venv/
"""

MIT_LICENSE = """MIT License

Copyright (c) 2026 maintainer contributor

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

NOTICE_CONTENT = """project-template
Copyright 2026 maintainer contributor

This product includes software developed under the Software Factory architecture
using zero-dependency Python and Pure Safe Rust (#![forbid(unsafe_code)]).
"""

SECURITY_MD = """# Security Policy

## Reporting a Vulnerability

Please do not open public issues for security vulnerabilities.
Report privately via GitHub Security Advisories for this repository.

## Security Guarantees

- Zero third-party Python runtime dependencies (`dependencies = []`).
- Pure Safe Rust (`#![forbid(unsafe_code)]`) with explicit argv subprocess boundaries.
- Strict input validation and bounded execution timeouts.
"""

CONTRIBUTING_MD = """# Contributing

Thank you for contributing!

## Development Setup

```bash
python -m pip install -e ".[dev]"
make verify
```

## Standards

- Zero third-party runtime dependencies in `[project].dependencies`.
- Pure Safe Rust (`#![forbid(unsafe_code)]`) when a Rust core is present.
- All 5 test tiers (`unit`, `integration`, `property`, `fuzz`, `mutation`) must pass under `pytest -W error`.
- `ruff check src tests` and `mypy --strict src/<pkg>` must pass with zero warnings.
- Never commit build artifacts, caches, or local filesystem paths.
"""

CHANGELOG_MD = """# Changelog

All notable changes to this project will be documented in this file.

## [0.1.0] - 2026-12-12

### Added
- Initial flagship `project-template` release with 5-tier testing, Pure Safe Rust core, Stdio MCP server, and strict CI.
"""

README_MD = """# project-template

Flagship reference template for deterministic **Zero-Dependency Python + Pure Safe Rust + Stdio MCP** repositories.

## Track Archetypes & Exceptions

| Archetype | Track | Runtime Deps | Rust Core | License |
| :--- | :--- | :--- | :--- | :--- |
| `oss-rust-hybrid` | `oss` | `dependencies = []` | `rust/` (`#![forbid(unsafe_code)]`) + Python fallback | MIT / Apache-2.0 |
| `oss-pure-python` | `oss` | `dependencies = []` | Optional / none | MIT / Apache-2.0 |
| `enterprise-commercial` | `enterprise` | Minimal / explicit | Optional | `COMMERCIAL_LICENSE.md` + `SLA.md` |
| `prototype` | `prototypes` | `dependencies = []` | Optional (`#![forbid(unsafe_code)]`) | MIT / Apache-2.0 |
| `heritage` *(archival exception)* | `heritage` | Frozen historical | Frozen | Original license |

## Quickstart

```bash
pip install -e ".[dev]"
make verify
project-template --help
```

## When NOT to Use

- Do not use this template for heavyweight web applications requiring third-party ORM or framework runtime dependencies.
- Do not use `oss-rust-hybrid` when a pure Python implementation already meets latency budgets without Rust worker offload.
"""

PYPROJECT_TOML = """[build-system]
requires = ["setuptools>=75.0.0", "wheel>=0.44.0"]
build-backend = "setuptools.build_meta"

[project]
name = "project-template"
version = "0.1.0"
description = "Flagship template for zero-dependency Python + Pure Safe Rust + Stdio MCP packages."
readme = "README.md"
authors = [
    { name = "maintainer contributor", email = "61395455+contributor@users.noreply.github.com" }
]
license = "MIT"
license-files = ["LICENSE"]
classifiers = [
    "Development Status :: 4 - Beta",
    "Intended Audience :: Developers",
    "Programming Language :: Python :: 3",
    "Programming Language :: Python :: 3.10",
    "Programming Language :: Python :: 3.11",
    "Programming Language :: Python :: 3.12",
    "Programming Language :: Python :: 3.13",
    "Typing :: Typed",
]
requires-python = ">=3.10"
dependencies = []

[project.optional-dependencies]
dev = [
    "pytest>=8.0.0",
    "pytest-cov>=5.0.0",
    "hypothesis>=6.100.0",
    "ruff>=0.11.0",
    "mypy>=1.14.0",
    "build>=1.2.0",
    "twine>=5.0.0",
]

[project.urls]
Homepage = "https://github.com/contributor/project-template"
Repository = "https://github.com/contributor/project-template"
Issues = "https://github.com/contributor/project-template/issues"

[project.scripts]
project-template = "project_template.cli:main"

[tool.setuptools.packages.find]
where = ["src"]

[tool.setuptools.package-data]
project_template = ["py.typed"]

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
addopts = "-W error"
pythonpath = ["src"]
markers = ["fuzz_long: long-running fuzzing"]

[tool.ruff]
line-length = 100
target-version = "py310"

[tool.mypy]
python_version = "3.10"
strict = true
warn_return_any = true
warn_unused_configs = true
ignore_missing_imports = true

[tool.mutmut]
paths_to_mutate = ["src/project_template/core.py"]
tests_dir = ["tests/"]
"""

CARGO_TOML = """[package]
name = "project_template_core"
version = "0.1.0"
edition = "2021"
license = "MIT"
description = "Pure Safe Rust core for project-template."

[lib]
name = "project_template_core"
path = "src/lib.rs"
"""

RUST_LIB_RS = """#![forbid(unsafe_code)]

/// Compute a deterministic FNV-1a 64-bit digest for input bytes.
pub fn fnv1a_64(data: &[u8]) -> u64 {
    let mut hash: u64 = 0xcbf29ce484222325;
    for &byte in data {
        hash ^= u64::from(byte);
        hash = hash.wrapping_mul(0x100000001b3);
    }
    hash
}

#[cfg(test)]
mod tests {
    use super::fnv1a_64;

    #[test]
    fn test_fnv1a_deterministic() {
        assert_eq!(fnv1a_64(b"tqr"), fnv1a_64(b"tqr"));
        assert_ne!(fnv1a_64(b"tqr"), fnv1a_64(b"quipu"));
    }
}
"""

INIT_PY = '''"""Flagship zero-dependency Python + Pure Safe Rust package template."""

from __future__ import annotations

from project_template.core import compute_digest, summarize_payload

__version__ = "0.1.0"
__all__ = ["__version__", "compute_digest", "summarize_payload"]
'''

CORE_PY = '''"""Core deterministic domain logic with zero third-party dependencies."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class DigestResult:
    """Deterministic digest summary for an input payload."""

    length: int
    sha256: str
    fnv1a_64: int


def fnv1a_64(data: bytes) -> int:
    """Compute a 64-bit FNV-1a hash matching the Pure Safe Rust core."""
    h = 0xCBF29CE484222325
    for b in data:
        h ^= b
        h = (h * 0x100000001B3) & 0xFFFFFFFFFFFFFFFF
    return h


def compute_digest(text: str) -> DigestResult:
    """Compute deterministic SHA-256 and FNV-1a digests for UTF-8 text."""
    raw = text.encode("utf-8")
    return DigestResult(
        length=len(raw),
        sha256=hashlib.sha256(raw).hexdigest(),
        fnv1a_64=fnv1a_64(raw),
    )


def summarize_payload(text: str) -> dict[str, object]:
    """Return a JSON-serializable summary of the input payload."""
    res = compute_digest(text)
    return {
        "length": res.length,
        "sha256": res.sha256,
        "fnv1a_64": f"0x{res.fnv1a_64:016x}",
    }
'''

CLI_PY = '''"""Command-line interface for project-template."""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence

from project_template import __version__
from project_template.core import summarize_payload


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="project-template",
        description="Deterministic zero-dependency CLI.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    parser.add_argument("--text", default="hello", help="Input text to summarize.")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(list(argv) if argv is not None else None)
    print(json.dumps(summarize_payload(args.text), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''

MCP_SERVER_PY = '''"""Minimal Stdio JSON-RPC 2.0 MCP server."""

from __future__ import annotations

import json
import sys
from typing import Any

from project_template import __version__
from project_template.core import summarize_payload


def handle_request(req: dict[str, Any]) -> dict[str, Any]:
    """Dispatch a single MCP JSON-RPC 2.0 request."""
    req_id = req.get("id")
    method = str(req.get("method", ""))
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "serverInfo": {"name": "project-template", "version": __version__},
                "capabilities": {"tools": {}},
            },
        }
    if method == "tools/list":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "tools": [
                    {
                        "name": "summarize_payload",
                        "description": "Compute deterministic payload digest.",
                        "inputSchema": {
                            "type": "object",
                            "properties": {"text": {"type": "string"}},
                            "required": ["text"],
                        },
                    }
                ]
            },
        }
    if method == "tools/call":
        params = req.get("params") or {}
        args = params.get("arguments") or {}
        text = str(args.get("text", ""))
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {"content": [{"type": "text", "text": json.dumps(summarize_payload(text))}]},
        }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def serve_stdio() -> int:
    """Read newline-delimited JSON-RPC requests from stdin and write responses."""
    for line in sys.stdin:
        stripped = line.strip()
        if not stripped:
            continue
        req = json.loads(stripped)
        resp = handle_request(req)
        sys.stdout.write(json.dumps(resp) + "\\n")
        sys.stdout.flush()
    return 0
'''

WORKER_PY = '''"""Subprocess worker boundary for Pure Safe Rust binary offload."""

from __future__ import annotations

import shutil
import subprocess  # nosec B404
from pathlib import Path


def run_rust_tests(repo_root: Path, *, timeout: int = 120) -> tuple[int, str]:
    """Execute `cargo test` using explicit argv without shell=True."""
    cargo = shutil.which("cargo")
    if cargo is None:
        return 127, "cargo not found on PATH"
    manifest = repo_root / "rust" / "Cargo.toml"
    proc = subprocess.run(
        [cargo, "test", "--manifest-path", str(manifest)],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )  # nosec B603
    output = (proc.stdout or "") + (proc.stderr or "")
    return proc.returncode, output.strip()
'''

CI_YML_TEMPLATE = """name: CI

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
        python-version: ["3.10", "3.11", "3.12", "3.13"]

    steps:
      - uses: actions/checkout@v4

      - name: Set up Python ${{ matrix.python-version }}
        uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}

      - name: Set up Rust toolchain
        uses: dtolnay/rust-toolchain@stable

      - name: Build and test Pure Safe Rust core
        run: |
          cargo build --release --manifest-path rust/Cargo.toml
          cargo test --manifest-path rust/Cargo.toml

      - name: Install package and dev dependencies
        run: |
          python -m pip install --upgrade pip
          python -m pip install -e ".[dev]" pytest ruff mypy build hypothesis || python -m pip install -e . pytest ruff mypy build hypothesis
          if [ "${{ matrix.python-version }}" = "3.10" ]; then python -m pip install tomli; fi

      - name: Lint and type check
        run: |
          ruff check src tests
          mypy --strict src/project_template

      - name: Run 5-tier tests
        run: pytest -W error -m "not fuzz_long"

      - name: Build and check distribution
        run: |
          python -m build --sdist --wheel
          twine check dist/*
"""

MAKEFILE_TEMPLATE = """PYTHON ?= python3

.PHONY: lint typecheck test build clean verify

lint:
\t$(PYTHON) scripts/manage_pkg.py lint

typecheck:
\t$(PYTHON) scripts/manage_pkg.py typecheck

test:
\t$(PYTHON) scripts/manage_pkg.py test

build:
\t$(PYTHON) scripts/manage_pkg.py build

clean:
\t$(PYTHON) scripts/manage_pkg.py clean

verify:
\t$(PYTHON) scripts/manage_pkg.py verify
"""

MANAGE_PKG_PY = '''#!/usr/bin/env python3
"""Unified package lifecycle runner: lint, typecheck, test, build, clean, verify."""

from __future__ import annotations

import argparse
import shutil
import subprocess  # nosec B404
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _discover_pkg_dir() -> str:
    src = ROOT / "src"
    if src.is_dir():
        for child in sorted(src.iterdir()):
            if child.is_dir() and not child.name.endswith(".egg-info") and (child / "__init__.py").is_file():
                return f"src/{child.name}"
    return "src"


def _run(cmd: list[str]) -> int:
    print(f"+ {' '.join(cmd)}")
    proc = subprocess.run(cmd, cwd=str(ROOT), check=False)  # nosec B603
    return proc.returncode


def do_lint() -> int:
    targets = [p for p in ("src", "tests") if (ROOT / p).exists()]
    return _run([sys.executable, "-m", "ruff", "check", *targets]) if targets else 0


def do_typecheck() -> int:
    pkg = _discover_pkg_dir()
    return _run([sys.executable, "-m", "mypy", "--strict", pkg])


def do_test() -> int:
    rc = 0
    if (ROOT / "rust" / "Cargo.toml").is_file() and shutil.which("cargo"):
        rc = _run(["cargo", "build", "--release", "--manifest-path", "rust/Cargo.toml"])
        if rc != 0:
            return rc
        rc = _run(["cargo", "test", "--manifest-path", "rust/Cargo.toml"])
        if rc != 0:
            return rc
    return _run([sys.executable, "-m", "pytest", "-W", "error", "-m", "not fuzz_long"])


def do_build() -> int:
    rc = _run([sys.executable, "-m", "build", "--sdist", "--wheel"])
    if rc != 0:
        return rc
    dists = [str(p) for p in sorted((ROOT / "dist").glob("*"))]
    if dists and shutil.which("twine"):
        return _run(["twine", "check", *dists])
    return 0


def do_clean() -> int:
    for pattern in ("dist", "build", ".pytest_cache", ".mypy_cache", ".ruff_cache", "mutants"):
        target = ROOT / pattern
        if target.is_dir():
            shutil.rmtree(target, ignore_errors=True)
    for egg in ROOT.glob("*.egg-info"):
        shutil.rmtree(egg, ignore_errors=True)
    for egg in (ROOT / "src").glob("*.egg-info") if (ROOT / "src").is_dir() else []:
        shutil.rmtree(egg, ignore_errors=True)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Package lifecycle manager.")
    parser.add_argument("action", choices=["lint", "typecheck", "test", "build", "clean", "verify"])
    args = parser.parse_args()
    if args.action == "lint":
        return do_lint()
    if args.action == "typecheck":
        return do_typecheck()
    if args.action == "test":
        return do_test()
    if args.action == "build":
        return do_build()
    if args.action == "clean":
        return do_clean()
    for step in (do_lint, do_typecheck, do_test, do_build, do_clean):
        rc = step()
        if rc != 0:
            return rc
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''

PRE_COMMIT_YAML = """repos:
  - repo: https://github.com/astral-sh/ruff-pre-commit
    rev: v0.11.0
    hooks:
      - id: ruff
        args: [--fix]
      - id: ruff-format
  - repo: https://github.com/pre-commit/mirrors-mypy
    rev: v1.14.0
    hooks:
      - id: mypy
        additional_dependencies: []
"""

ARCHITECTURE_MD = """# Architecture

## Overview

`project-template` follows the Software Factory dual-plane pattern:

1. **Python Control Plane (`src/project_template/`)**: Zero-dependency CLI, Stdio MCP server, and deterministic fallback logic.
2. **Pure Safe Rust Data Plane (`rust/`)**: `#![forbid(unsafe_code)]` library crate with zero `unsafe` blocks or C FFI.
3. **5-Tier Verification (`tests/`)**: `unit`, `integration`, `property`, `fuzz`, and `mutation` suites.
"""

TEST_UNIT = '''"""Unit tests for core digest functions."""

from __future__ import annotations

from project_template.core import compute_digest, summarize_payload


def test_compute_digest_deterministic() -> None:
    first = compute_digest("tqr")
    second = compute_digest("tqr")
    assert first == second
    assert first.length == 6
    assert len(first.sha256) == 64


def test_summarize_payload_format() -> None:
    summary = summarize_payload("abc")
    assert summary["length"] == 3
    assert str(summary["fnv1a_64"]).startswith("0x")
'''

TEST_INTEGRATION = '''"""Integration tests for CLI and Stdio MCP dispatch."""

from __future__ import annotations

import json

from project_template.cli import main
from project_template.mcp_server import handle_request


def test_cli_exit_zero(capsys: object) -> None:
    rc = main(["--text", "factory"])
    assert rc == 0


def test_mcp_roundtrip() -> None:
    init_resp = handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert init_resp["result"]["serverInfo"]["name"] == "project-template"
    call_resp = handle_request(
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {"name": "summarize_payload", "arguments": {"text": "hello"}},
        }
    )
    payload = json.loads(call_resp["result"]["content"][0]["text"])
    assert payload["length"] == 5
'''

TEST_PROPERTY = '''"""Property-based tests using Hypothesis when installed."""

from __future__ import annotations

import pytest
from project_template.core import compute_digest

hypothesis = pytest.importorskip("hypothesis")
given = hypothesis.given
st = hypothesis.strategies


@given(st.text(max_size=200))
def test_digest_length_matches_utf8_bytes(text: str) -> None:
    res = compute_digest(text)
    assert res.length == len(text.encode("utf-8"))
'''

TEST_FUZZ = '''"""Smoke fuzz tests for boundary inputs."""

from __future__ import annotations

from project_template.core import summarize_payload


def test_fuzz_smoke_boundaries() -> None:
    for sample in ("", "\\x00", "a" * 4096, "Pryvit "):
        out = summarize_payload(sample)
        assert isinstance(out["sha256"], str)
'''

TEST_MUTATION = '''"""Mutation-killer assertions ensuring arithmetic invariants hold."""

from __future__ import annotations

from project_template.core import fnv1a_64


def test_fnv1a_non_trivial_avalanche() -> None:
    assert fnv1a_64(b"a") != fnv1a_64(b"b")
    assert fnv1a_64(b"") == 0xCBF29CE484222325
'''

EXAMPLE_QUICKSTART = '''"""Quickstart example for project-template."""

from __future__ import annotations

from project_template.core import summarize_payload

if __name__ == "__main__":
    print(summarize_payload("software-factory"))
'''

EXAMPLE_MCP = '''"""MCP request handling example for project-template."""

from __future__ import annotations

from project_template.mcp_server import handle_request

if __name__ == "__main__":
    print(handle_request({"jsonrpc": "2.0", "id": 1, "method": "tools/list"}))
'''

EXAMPLE_CLI = '''"""CLI invocation example for project-template."""

from __future__ import annotations

from project_template.cli import main

if __name__ == "__main__":
    raise SystemExit(main(["--text", "example"]))
'''


def _write_text(path: Path, content: str, *, executable: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    if executable:
        os.chmod(path, 0o755)


def _run_git(args: list[str], cwd: Path) -> None:
    subprocess.run(
        ["git", *args],
        cwd=str(cwd),
        stdin=subprocess.DEVNULL,
        timeout=30,
        check=False,
        capture_output=True,
        text=True,
    )  # nosec B603


def generate_project_template(target: Path) -> None:
    """Create or refresh the flagship project-template repository at `target`."""
    target.mkdir(parents=True, exist_ok=True)
    if not (target / ".git").exists():
        _run_git(["init", "-b", "main"], target)
    _run_git(["config", "user.name", OPSEC_NAME], target)
    _run_git(["config", "user.email", OPSEC_EMAIL], target)

    files: dict[str, tuple[str, bool]] = {
        ".gitignore": (GITIGNORE_CONTENT, False),
        "LICENSE": (MIT_LICENSE, False),
        "NOTICE": (NOTICE_CONTENT, False),
        "SECURITY.md": (SECURITY_MD, False),
        "CONTRIBUTING.md": (CONTRIBUTING_MD, False),
        "CHANGELOG.md": (CHANGELOG_MD, False),
        "README.md": (README_MD, False),
        "pyproject.toml": (PYPROJECT_TOML, False),
        "Makefile": (MAKEFILE_TEMPLATE, False),
        ".pre-commit-config.yaml": (PRE_COMMIT_YAML, False),
        "scripts/manage_pkg.py": (MANAGE_PKG_PY, True),
        ".github/workflows/ci.yml": (CI_YML_TEMPLATE, False),
        "docs/ARCHITECTURE.md": (ARCHITECTURE_MD, False),
        "rust/Cargo.toml": (CARGO_TOML, False),
        "rust/src/lib.rs": (RUST_LIB_RS, False),
        "src/project_template/__init__.py": (INIT_PY, False),
        "src/project_template/core.py": (CORE_PY, False),
        "src/project_template/cli.py": (CLI_PY, False),
        "src/project_template/mcp_server.py": (MCP_SERVER_PY, False),
        "src/project_template/worker.py": (WORKER_PY, False),
        "src/project_template/py.typed": ("", False),
        "tests/__init__.py": ("", False),
        "tests/unit/test_core.py": (TEST_UNIT, False),
        "tests/integration/test_cli_mcp.py": (TEST_INTEGRATION, False),
        "tests/property/test_properties.py": (TEST_PROPERTY, False),
        "tests/fuzz/test_fuzz_smoke.py": (TEST_FUZZ, False),
        "tests/mutation/test_mutation_killers.py": (TEST_MUTATION, False),
        "examples/quickstart.py": (EXAMPLE_QUICKSTART, False),
        "examples/mcp_demo.py": (EXAMPLE_MCP, False),
        "examples/cli_demo.py": (EXAMPLE_CLI, False),
    }
    for rel, (content, exe) in files.items():
        _write_text(target / rel, content, executable=exe)


def sync_oss_template(oss_template: Path) -> None:
    """Refresh oss-template with standardized CI, Makefile, scripts, and governance docs."""
    if not oss_template.is_dir():
        return
    oss_ci = CI_YML_TEMPLATE.replace("src/project_template", "src/oss_template")
    updates: dict[str, tuple[str, bool]] = {
        "Makefile": (MAKEFILE_TEMPLATE, False),
        "scripts/manage_pkg.py": (MANAGE_PKG_PY, True),
        ".github/workflows/ci.yml": (oss_ci, False),
        "SECURITY.md": (SECURITY_MD, False),
        "CONTRIBUTING.md": (CONTRIBUTING_MD, False),
        ".pre-commit-config.yaml": (PRE_COMMIT_YAML, False),
    }
    for rel, (content, exe) in updates.items():
        _write_text(oss_template / rel, content, executable=exe)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate flagship project-template and sync oss-template.")
    parser.add_argument("--target", type=Path, default=DEFAULT_TARGET, help="Target directory for project-template.")
    parser.add_argument("--sync-oss-template", action="store_true", help="Also refresh oss/oss-template.")
    args = parser.parse_args(argv)

    generate_project_template(args.target)
    if args.sync_oss_template:
        sync_oss_template(OSS_TEMPLATE_DIR)
    print(f"Generated project-template at {args.target}" + (" and synced oss-template" if args.sync_oss_template else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
