#!/usr/bin/env python3
"""Mine Antigravity brain transcripts, scratch scripts, Gemini tmp chat logs, and static CLI entrypoints.

Produces `$XDG_DATA_HOME/tqr/commands/session_mining_stats.json` by default (override with
`--output`) with Gate-0 secret/PII scrubbing and regex self-audit. Source roots default to
locations under the current user's home directory and are only read when `main()` runs.
"""

from __future__ import annotations

import argparse
import ast
import contextlib
import json
import math
import os
import re
import tomllib
from collections import Counter, defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

try:
    from ._tqr_compat import PACK_ROOT, xdg_data_dir
except ImportError:
    from _tqr_compat import PACK_ROOT, xdg_data_dir  # type: ignore[no-redef]

_HOME = Path.home()
_PACKS_ROOT = Path(os.environ.get("TQR_PACKS_ROOT") or PACK_ROOT.parent)

BRAIN_DIR = _HOME / ".gemini" / "antigravity-cli" / "brain"
TMP_DIR = _HOME / ".gemini" / "tmp"
DEFAULT_OUTPUT = xdg_data_dir() / "session_mining_stats.json"

STATIC_SOURCES: dict[str, Path] = {
    "editorial_corpus_scripts": _HOME / "src" / "editorial_corpus" / "scripts",
    "editorial_corpus_pkg": _HOME / "src" / "editorial_corpus" / "editorial_corpus",
    "editorial_corpus_makefile": _HOME / "src" / "editorial_corpus" / "Makefile",
    "editorial_corpus_pyproject": _HOME / "src" / "editorial_corpus" / "pyproject.toml",
    "ai_bin": _HOME / ".local" / "bin",
    "ai_scripts": _HOME / "src" / "tqr" / "scripts",
    "ai_harness": _HOME / "src" / "tqr" / "harness",
    "oss_root": _HOME / "src" / "projects" / "oss",
    "projects_scripts": _HOME / "src" / "projects" / "scripts",
    "mempalace_root": _HOME / "src" / "mempalace",
    "work_root": _HOME / "src" / "work",
    "editorial_corpus_commands_md": (
        _PACKS_ROOT / "editorial_corpus" / "ccm" / "commands" / "commands.md"
    ),
}

CANONICAL_CATEGORIES: list[tuple[str, str]] = [
    ("C01_ENV_RUNTIME", "Conda/gemini-env activation, Python runtime, pip/uv installs, env & process checks"),
    ("C02_REPO_SEARCH_INSPECTION", "Read-only filesystem search, rg/grep/find/ls/cat/head/tail/wc/stat"),
    ("C03_GIT_VCS_OPERATIONS", "Git status, diff, log, commit, branch, reset, and GitHub CLI operations"),
    ("C04_TEST_LINT_QUALITY", "pytest, unittest, ruff, mypy, pre-commit, hook_guard, pip-audit, security checks"),
    ("C05_TQR_HARNESS_AGENTS", "TQR CLI, agy, qloom, quipu, .ai/harness, .ai/scripts, orchestration MCP tools"),
    ("C06_editorial_corpus_PORTAL_EDITORIAL", "python -m editorial_corpus subcommands, src/editorial_corpus/scripts, MediaWiki api.php, orthography, eloquence"),
    ("C07_DOCX_MEDIA_CONVERSION", "LibreOffice, Pandoc, python-docx, PDF/PyMuPDF, Pillow/WebP/EPS/TIF/ffmpeg media"),
    ("C08_DATABASE_NETWORK_API", "MySQL, SQLite, curl/wget/HTTP APIs, Docker, SSH, Airtable, GitHub/Context7 MCP"),
    ("C09_MEMPALACE_KNOWLEDGE_SYNC", "MemPalace CLI/MCP, context-mode MCP, OKF validation, GitHub about sync"),
    ("C10_SCRATCH_AUTOMATION_PATTERNS", "Execution of scratch/*.py|sh scripts, bash/sh runners, inline python -c, heredocs"),
]

# Secret & PII scrubbing patterns (constructed without literal token prefixes)
_BOT_SUFFIX = chr(64) + "editorial_corpus" + "_bot"
_PAT_GOOGLE = "AI" + "za[0-9A-Za-z_-]{20,}"
_PAT_SK = r"\b" + "sk" + "-[0-9A-Za-z_-]{16,}"
_PAT_GH = r"\b" + "gh" + "[pousr]_[0-9A-Za-z]{20,}"
_PAT_BEARER = "Bea" + r"rer\s+[0-9A-Za-z._-]+"

_RE_editorial_corpus_BOT = re.compile(r"[A-Za-z0-9._%+-]+" + re.escape(_BOT_SUFFIX) + r"\b")
_RE_GOOGLE_API = re.compile(_PAT_GOOGLE)
_RE_SK_KEY = re.compile(_PAT_SK)
_RE_GH_TOKEN = re.compile(_PAT_GH)
_RE_BEARER = re.compile(_PAT_BEARER)
_RE_ENV_SECRET_UPPER = re.compile(
    r"\b(PASSWORD|PASS|TOKEN|SECRET|API_KEY|AUTH)[=:\s]+(?!\[REDACTED_SECRET\])[^\s\"']+"
)
_RE_ENV_SECRET_LOWER = re.compile(
    r"(?i)\b(password|pass|token|secret|api_key|auth)[=:](?!\[REDACTED_SECRET\])[^\s\"']+"
)
_RE_DASH_P_PASS = re.compile(r"(?<![-\w])-p(?![-\s]|\[REDACTED_PASSWORD\])[^\s\"'\\,;]+")
_RE_AUTH_CONTEXT_TOKEN = re.compile(
    r"(?i)(\b(?:auth(?:orization)?|token|secret|api[_-]?key|apikey|credential|password|"
    r"bearer|cookie|session|jwt|hmac|x-api-key|access_token|refresh_token)\b"
    r"[=:\s\"']{1,6})(?!\[REDACTED_)(?:[0-9a-fA-F]{32,}|[A-Za-z0-9+/=_-]{32,})"
)
_RE_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+" + chr(64) + r"[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_RE_WHITESPACE = re.compile(r"\s+")
_RE_EXIT_CODE = re.compile(r"(?:Command exited with code|failed with exit code:)\s*(\d+)")
_RE_HTTP_403 = re.compile(r"\b403\b|403 forbidden")
_RE_HTTP_404 = re.compile(r"\b404\b|404 not found")
_RE_PY_DASH_C = re.compile(r"\bpython3?\s+-c\b")
_RE_BARE_USR_BIN_PY = re.compile(r"(?:^|\s)/usr/bin/python3?(?:\s|$)")
_RE_SSH_SUDO = re.compile(r"(?:^|\s|&&|;)(?:sudo|ssh)\s+")
_RE_GIT_DESTRUCTIVE = re.compile(
    r"\bgit\s+(?:reset\s+--hard|clean\s+-[a-z]*f|push\s+(?:-f|--force))\b"
)
_RE_FALLBACK_IMPORT = re.compile(r"^\s*(?:from|import)\s+([A-Za-z0-9_]+)", re.MULTILINE)
_RE_SUBCMD_DECORATOR = re.compile(
    r"""(?:add_parser|@cli\.command|@app\.command)\(\s*["']([a-zA-Z0-9_-]+)["']"""
)
_RE_MAKEFILE_TARGET = re.compile(r"^([a-zA-Z0-9_-]+):")
_RE_EDITORIAL_CMD_DOC = re.compile(
    r"python\s+-m\s+editorial_corpus\s+([a-zA-Z0-9_-]+(?:\s+[a-zA-Z0-9_-]+)?)"
)

# Self-audit patterns to verify 0 leaked secrets in saved JSON
SELF_AUDIT_PATTERNS: dict[str, re.Pattern[str]] = {
    "dash_p_password": re.compile(r"(?<![-\w])-p(?![-\s]|\[REDACTED_PASSWORD\])[^\s\"'\\,;]+"),
    "env_secret_upper": re.compile(
        r"\b(?:PASSWORD|PASS|TOKEN|SECRET|API_KEY|AUTH)[=:\s]+(?!\[REDACTED_SECRET\])[^\s\"'\\,;]+"
    ),
    "google_api_key": _RE_GOOGLE_API,
    "sk_api_key": _RE_SK_KEY,
    "github_token": _RE_GH_TOKEN,
    "bearer_token": re.compile("Bea" + r"rer\s+(?!\[REDACTED_TOKEN\])[0-9A-Za-z._-]+"),
    "editorial_corpus_bot_account": _RE_editorial_corpus_BOT,
    "raw_email": _RE_EMAIL,
}


def scrub_secrets_and_pii(text: str) -> str:
    """Mask passwords, API keys, tokens, bot handles, and email addresses before disk output."""
    if not text:
        return text
    s = _RE_editorial_corpus_BOT.sub("[REDACTED_BOT]", text)
    s = _RE_GOOGLE_API.sub("[REDACTED_API_KEY]", s)
    s = _RE_SK_KEY.sub("[REDACTED_API_KEY]", s)
    s = _RE_GH_TOKEN.sub("[REDACTED_GITHUB_TOKEN]", s)
    s = _RE_BEARER.sub("Bearer [REDACTED_TOKEN]", s)
    s = _RE_ENV_SECRET_UPPER.sub(r"\1=[REDACTED_SECRET]", s)
    s = _RE_ENV_SECRET_LOWER.sub(r"\1=[REDACTED_SECRET]", s)
    s = _RE_DASH_P_PASS.sub("-p[REDACTED_PASSWORD]", s)
    s = _RE_AUTH_CONTEXT_TOKEN.sub(r"\1[REDACTED_TOKEN]", s)
    s = _RE_EMAIL.sub("[REDACTED_EMAIL]", s)
    return s


def scrub_recursive(obj: Any) -> Any:
    """Recursively apply scrub_secrets_and_pii to all string keys and values."""
    if isinstance(obj, str):
        return scrub_secrets_and_pii(obj)
    if isinstance(obj, list):
        return [scrub_recursive(x) for x in obj]
    if isinstance(obj, dict):
        return {scrub_secrets_and_pii(str(k)): scrub_recursive(v) for k, v in obj.items()}
    return obj


def unquote_arg(val: Any) -> str:
    """Safely unwrap double-JSON-encoded argument strings found in Antigravity transcripts."""
    if val is None:
        return ""
    if isinstance(val, bool):
        return str(val)
    if not isinstance(val, str):
        return str(val)
    s = val.strip()
    if len(s) >= 2 and s[0] == '"' and s[-1] == '"':
        with contextlib.suppress(json.JSONDecodeError):
            decoded = json.loads(s)
            if isinstance(decoded, str):
                return decoded
    return val


def parse_bool_arg(val: Any) -> bool | None:
    if isinstance(val, bool):
        return val
    s = unquote_arg(val).strip().lower()
    if s == "true":
        return True
    if s == "false":
        return False
    return None


@dataclass
class _ChainScanState:
    in_single: bool = False
    in_double: bool = False
    paren_depth: int = 0
    escaped: bool = False
    buf: list[str] = field(default_factory=list)
    parts: list[str] = field(default_factory=list)

    def flush(self) -> None:
        piece = "".join(self.buf).strip()
        if piece and not piece.startswith("#"):
            self.parts.append(piece)
        self.buf = []

    def is_unquoted(self) -> bool:
        return not self.in_single and not self.in_double

    def step(self, cmd: str, idx: int) -> int:
        ch = cmd[idx]
        if self.escaped:
            self.buf.append(ch)
            self.escaped = False
            return idx + 1
        if ch == "\\" and not self.in_single:
            self.buf.append(ch)
            self.escaped = True
            return idx + 1
        if ch == "'" and not self.in_double:
            self.in_single = not self.in_single
            self.buf.append(ch)
            return idx + 1
        if ch == '"' and not self.in_single:
            self.in_double = not self.in_double
            self.buf.append(ch)
            return idx + 1
        if self.is_unquoted():
            return self._step_unquoted(cmd, idx, ch)
        self.buf.append(ch)
        return idx + 1

    def _step_unquoted(self, cmd: str, idx: int, ch: str) -> int:
        if self.paren_depth == 0 and (ch == ";" or cmd[idx : idx + 2] == "&&"):
            self.flush()
            return idx + (2 if ch == "&" else 1)
        if ch == "(":
            self.paren_depth += 1
        elif ch == ")" and self.paren_depth > 0:
            self.paren_depth -= 1
        self.buf.append(ch)
        return idx + 1


def split_shell_chain(cmd: str) -> list[str]:
    """Split a shell command line on top-level `&&` and `;` outside quotes and subshells."""
    lines = [ln for ln in cmd.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    if not lines:
        return []
    # For heredocs or multiline scripts without explicit &&/; chaining, keep first command line if heredoc
    flattened = lines[0] if "<<" in cmd else " ".join(lines)
    state = _ChainScanState()
    idx = 0
    n = len(flattened)
    while idx < n:
        idx = state.step(flattened, idx)
    state.flush()
    return state.parts


_RE_UUID = re.compile(
    r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b"
)
_RE_BRAIN_SCRATCH = re.compile(
    r"(?:[^\s\"';&|>]*/\.gemini/antigravity-cli/brain/[0-9a-fA-F-]+/)?scratch/[^\s\"';&|>]+\.(?:py|sh)"
)
_RE_DOCX = re.compile(r"[^\s\"']*?\.(?:docx|rtf|doc)\b", re.IGNORECASE)
_RE_PDF = re.compile(r"[^\s\"']*?\.pdf\b", re.IGNORECASE)
_RE_URL = re.compile(r"https?://[^\s\"']+")
_RE_MAINT_SCRIPT = re.compile(
    r"(?:[^\s\"']*/(?:src/editorial_corpus|src/projects|\.ai)/)?"
    r"((?:\.ai/(?:scripts|harness|bin)|scripts)/[A-Za-z0-9_.-]+\.(?:py|sh))"
)

KEY_FLAGS_PRESERVED = {
    "--profile",
    "-p",
    "--person",
    "--only-binary=:all:",
    "--cloud",
    "--dry-run",
    "--json",
    "--force",
    "-y",
    "--yes",
    "--batch-dir",
    "--diff",
    "--fix",
    "--tb=short",
    "-v",
    "-q",
    "-n",
    "-m",
    "-u",
    "--all-files",
}


def _tokenize_simple(cmd: str) -> list[str]:
    tokens: list[str] = []
    cur: list[str] = []
    in_s = False
    in_d = False
    esc = False
    for ch in cmd:
        if esc:
            cur.append(ch)
            esc = False
            continue
        if ch == "\\" and not in_s:
            esc = True
            continue
        if ch == "'" and not in_d:
            in_s = not in_s
            continue
        if ch == '"' and not in_s:
            in_d = not in_d
            continue
        if not in_s and not in_d and ch.isspace():
            if cur:
                tok = "".join(cur).strip()
                if tok:
                    tokens.append(tok)
                cur = []
        else:
            cur.append(ch)
    if cur:
        tok = "".join(cur).strip()
        if tok:
            tokens.append(tok)
    return tokens


def _normalize_binary(tok: str) -> str:
    if tok.startswith("~/"):
        tok = "${HOME}/" + tok[2:]
    if tok == "python3":
        return "gemini-env-python"
    if tok == "pytest":
        return "gemini-env-pytest"
    if tok == "pip":
        return "gemini-env-pip"
    if tok == "ruff":
        return "gemini-env-ruff"
    if tok == "mypy":
        return "gemini-env-mypy"
    if tok == "tqr":
        return "tqr"
    if tok == "gemini":
        return "gemini"
    if "/envs/gemini-env/bin/" in tok:
        return f"gemini-env-{Path(tok).name}"
    if tok == "tqr":
        return ".ai/bin/tqr"
    if tok in ("/usr/bin/python", "/usr/bin/python3"):
        return tok
    if tok.startswith("/"):
        m = _RE_MAINT_SCRIPT.search(tok)
        if m:
            return m.group(1)
        if _RE_BRAIN_SCRATCH.search(tok):
            return "<SCRATCH_SCRIPT>"
        return Path(tok).name if tok.startswith("${VIRTUAL_ENV}/") else tok
    return tok


def _append_unique_placeholder(out: list[str], placeholder: str) -> None:
    if not out or out[-1] != placeholder:
        out.append(placeholder)


_PYTHON_BINARIES: frozenset[str] = frozenset(
    {"python", "python3", "gemini-env-python", "/usr/bin/python", "/usr/bin/python3"}
)
_STRUCTURED_CLIS: frozenset[str] = frozenset(
    {
        "git",
        "tqr",
        "agy",
        "qloom",
        "quipu",
        "mempalace",
        "docker",
        "gh",
        "ruff",
        "make",
        "systemctl",
        "uv",
    }
)
_CONDA_SUBCOMMANDS: frozenset[str] = frozenset(
    {"run", "info", "env", "list", "create", "install", "activate", "-n", "--name", "gemini-env"}
)
_PIPE_REDIRECT_TOKENS: frozenset[str] = frozenset({"|", "||", ">", ">>", "2>&1"})
_STRUCTURED_EXTRA_FLAGS: frozenset[str] = frozenset(
    {"--hard", "--soft", "--mixed", "--cached", "--stat", "--oneline"}
)
_GENERIC_EXTRA_FLAGS: frozenset[str] = frozenset(
    {
        "--headless",
        "--convert-to",
        "-l",
        "-n",
        "-la",
        "-lh",
        "-maxdepth",
        "-name",
        "-type",
        "-I",
        "-s",
        "-sS",
    }
)
_STRUCTURED_FILE_EXTS: tuple[str, ...] = (".py", ".md", ".json", ".yaml", ".docx", ".pdf")
_GENERIC_FORMAT_TOKENS: frozenset[str] = frozenset({"docx", "pdf", "html", "rtf", "md"})
_PYTHON_MOD_STOP_BREAK: frozenset[str] = frozenset(
    {"editorial_corpus", "pip", "tqr", "qloom", "quipu", "mempalace"}
)


def _strip_env_assignments(tokens: list[str]) -> int:
    idx = 0
    while idx < len(tokens) and "=" in tokens[idx] and not tokens[idx].startswith("-"):
        key = tokens[idx].split("=", 1)[0]
        if not key.isidentifier():
            break
        idx += 1
    return idx


def _consume_conda_prefix(tokens: list[str], idx: int) -> tuple[list[str], int, str, bool]:
    out = ["conda"]
    j = idx + 1
    while j < len(tokens) and j < idx + 6:
        tok = tokens[j]
        if tok in _PIPE_REDIRECT_TOKENS:
            return out, j, "conda", True
        if tok in _CONDA_SUBCOMMANDS:
            out.append(tok)
            j += 1
        else:
            break
    if j < len(tokens) and tokens[j] not in _PIPE_REDIRECT_TOKENS:
        sub_bin = _normalize_binary(tokens[j])
        out.append(sub_bin)
        return out, j, sub_bin, False
    return out, j, "conda", True


def _map_python_module_subarg(sub: str) -> str:
    if _RE_DOCX.search(sub):
        return "<DOCX>"
    if _RE_PDF.search(sub):
        return "<PDF>"
    if _RE_BRAIN_SCRATCH.search(sub):
        return "<SCRATCH_SCRIPT>"
    if "/" in sub or "." in sub:
        return "<TARGET>"
    return sub


def _normalize_python_module_cmd(rest: list[str], out: list[str]) -> str:
    m_pos = rest.index("-m")
    mod = rest[m_pos + 1]
    out.extend(["-m", mod])
    for sub in rest[m_pos + 2 :]:
        if sub.startswith("-"):
            break
        out.append(_map_python_module_subarg(sub))
        if mod in _PYTHON_MOD_STOP_BREAK:
            break
    for j, fl in enumerate(rest):
        if fl in KEY_FLAGS_PRESERVED and fl != "-m":
            out.append(fl)
            if fl == "--profile" and j + 1 < len(rest):
                out.append(rest[j + 1])
        elif fl.startswith("--only-binary="):
            out.append(fl)
    return " ".join(out)


def _normalize_python_script_arg(arg: str) -> str:
    if _RE_BRAIN_SCRATCH.search(arg):
        return "<SCRATCH_SCRIPT>"
    m = _RE_MAINT_SCRIPT.search(arg)
    if m:
        return m.group(1)
    if arg.endswith(".py"):
        return Path(arg).name if "/brain/" not in arg else "<SCRATCH_SCRIPT>"
    return "<TARGET>"


def _normalize_python_command(binary: str, rest: list[str], out: list[str]) -> str:
    if "-c" in rest:
        return f"{binary} -c <INLINE_PY>"
    if "-m" in rest:
        m_pos = rest.index("-m")
        if m_pos + 1 < len(rest):
            return _normalize_python_module_cmd(rest, out)
    for arg in rest:
        if arg.startswith("-"):
            if arg in KEY_FLAGS_PRESERVED:
                out.append(arg)
            continue
        out.append(_normalize_python_script_arg(arg))
        break
    return " ".join(out)


def _append_absent_placeholder(out: list[str], placeholder: str) -> None:
    if placeholder not in out:
        out.append(placeholder)


def _is_structured_subcommand(tok: str, sub_added: int) -> bool:
    return (
        sub_added < 2
        and "/" not in tok
        and not _RE_UUID.search(tok)
        and not tok.endswith(_STRUCTURED_FILE_EXTS)
    )


def _normalize_structured_positional(tok: str, out: list[str], sub_added: int) -> int:
    if _is_structured_subcommand(tok, sub_added):
        out.append(tok)
        return sub_added + 1
    if _RE_DOCX.search(tok):
        _append_absent_placeholder(out, "<DOCX>")
    elif _RE_PDF.search(tok):
        _append_absent_placeholder(out, "<PDF>")
    elif _RE_BRAIN_SCRATCH.search(tok):
        _append_unique_placeholder(out, "<SCRATCH_SCRIPT>")
    elif "/" in tok:
        _append_absent_placeholder(out, "<TARGET>")
    return sub_added


def _normalize_structured_cli(rest: list[str], out: list[str]) -> str:
    sub_added = 0
    j = 0
    while j < len(rest):
        tok = rest[j]
        if tok in _PIPE_REDIRECT_TOKENS:
            break
        if tok.startswith("-"):
            if tok in KEY_FLAGS_PRESERVED:
                out.append(tok)
                if tok == "--profile" and j + 1 < len(rest):
                    out.append(rest[j + 1])
                    j += 1
            elif tok in _STRUCTURED_EXTRA_FLAGS:
                out.append(tok)
        else:
            sub_added = _normalize_structured_positional(tok, out, sub_added)
        j += 1
    return " ".join(out)


def _normalize_shell_script_cmd(binary: str, rest: list[str], out: list[str]) -> str:
    if "-c" in rest:
        return f"{binary} -c <INLINE_SH>"
    for tok in rest:
        if tok.startswith("-"):
            continue
        if _RE_BRAIN_SCRATCH.search(tok):
            out.append("<SCRATCH_SCRIPT>")
        elif (m := _RE_MAINT_SCRIPT.search(tok)):
            out.append(m.group(1))
        elif tok.endswith(".sh"):
            out.append(Path(tok).name)
        else:
            out.append("<TARGET>")
        break
    return " ".join(out)


def _normalize_generic_positional(tok: str, out: list[str]) -> None:
    if _RE_BRAIN_SCRATCH.search(tok):
        _append_unique_placeholder(out, "<SCRATCH_SCRIPT>")
    elif (m := _RE_MAINT_SCRIPT.search(tok)):
        _append_unique_placeholder(out, m.group(1))
    elif _RE_DOCX.search(tok):
        _append_unique_placeholder(out, "<DOCX>")
    elif _RE_PDF.search(tok):
        _append_unique_placeholder(out, "<PDF>")
    elif _RE_URL.search(tok):
        _append_unique_placeholder(out, "<URL>")
    elif _RE_UUID.search(tok):
        _append_unique_placeholder(out, "<UUID>")
    elif "/" in tok:
        _append_unique_placeholder(out, "<TARGET>")
    elif tok in _GENERIC_FORMAT_TOKENS:
        out.append(tok)


def _normalize_generic_command(rest: list[str], out: list[str]) -> str:
    stop_tokens = _PIPE_REDIRECT_TOKENS | {"2>/dev/null"}
    j = 0
    while j < len(rest):
        tok = rest[j]
        if tok in stop_tokens:
            break
        if tok.startswith("-"):
            if tok in KEY_FLAGS_PRESERVED or tok in _GENERIC_EXTRA_FLAGS:
                out.append(tok)
                if tok == "--profile" and j + 1 < len(rest):
                    out.append(rest[j + 1])
                    j += 1
        else:
            _normalize_generic_positional(tok, out)
        j += 1
    return " ".join(out[:8])


def _dispatch_normalizer(binary: str, rest: list[str], out: list[str]) -> str:
    if binary in _PYTHON_BINARIES:
        return _normalize_python_command(binary, rest, out)
    if binary in _STRUCTURED_CLIS:
        return _normalize_structured_cli(rest, out)
    if binary in ("bash", "sh"):
        return _normalize_shell_script_cmd(binary, rest, out)
    return _normalize_generic_command(rest, out)


def normalize_atomic_command(raw_atomic: str) -> tuple[str, list[str]]:
    """Normalize an atomic shell command into a canonical signature + extracted scratch scripts."""
    cleaned = scrub_secrets_and_pii(raw_atomic.strip())
    if not cleaned:
        return "", []

    scratch_refs = [Path(m.group(0)).name for m in _RE_BRAIN_SCRATCH.finditer(cleaned)]
    tokens = _tokenize_simple(cleaned)
    if not tokens:
        return "", scratch_refs

    idx = _strip_env_assignments(tokens)
    if idx >= len(tokens):
        return "env-assign", scratch_refs

    binary = _normalize_binary(tokens[idx])
    if binary == "conda" and idx + 1 < len(tokens):
        out, idx, binary, done = _consume_conda_prefix(tokens, idx)
        if done:
            return " ".join(out), scratch_refs
    else:
        out = [binary]

    return _dispatch_normalizer(binary, tokens[idx + 1 :], out), scratch_refs


_MCP_CATEGORY_KEYWORDS: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("C05_TQR_HARNESS_AGENTS", ("tqr", "qloom", "quipu", "roster", "rationale", "adk")),
    ("C06_editorial_corpus_PORTAL_EDITORIAL", ("orthography", "eloquence")),
    ("C09_MEMPALACE_KNOWLEDGE_SYNC", ("mempalace", "context-mode")),
)

_KEYWORD_CATEGORIES: tuple[tuple[str, tuple[str, ...]], ...] = (
    ("C09_MEMPALACE_KNOWLEDGE_SYNC", ("mempalace", "make mine", "sync_github_about", "okf_graph")),
    (
        "C06_editorial_corpus_PORTAL_EDITORIAL",
        (
            "-m editorial_corpus",
            "scripts/",
            "orthography",
            "eloquence",
            "deploy_author_template",
            "wikiservice",
            "mediawiki",
        ),
    ),
    (
        "C05_TQR_HARNESS_AGENTS",
        ("tqr", "agy", "qloom", "quipu", ".ai/harness", ".ai/scripts", ".ai/bin", "hook_guard"),
    ),
    (
        "C04_TEST_LINT_QUALITY",
        (
            "pytest",
            "unittest",
            "ruff",
            "mypy",
            "flake8",
            "black",
            "bandit",
            "pip-audit",
            "pre-commit",
            "make test",
            "make lint",
        ),
    ),
)

_POST_GIT_KEYWORD_CATEGORIES: tuple[tuple[str, tuple[str, ...]], ...] = (
    (
        "C07_DOCX_MEDIA_CONVERSION",
        (
            "libreoffice",
            "soffice",
            "pandoc",
            "<docx>",
            "<pdf>",
            "ffmpeg",
            "convert",
            "magick",
            "webp",
            "pdftoppm",
            "tesseract",
        ),
    ),
    (
        "C08_DATABASE_NETWORK_API",
        ("mysql", "sqlite", "psql", "curl", "wget", "docker", "ssh", "scp", "rsync", "nc ", "ss ", "lsof", "http"),
    ),
)

_SEARCH_CMD_PREFIXES: tuple[str, ...] = (
    "rg",
    "grep",
    "find",
    "ls",
    "cat",
    "head",
    "tail",
    "wc",
    "stat",
    "file",
    "du",
    "tree",
    "readlink",
    "realpath",
    "which",
    "pwd",
    "cd",
)

_ENV_RUNTIME_KEYWORDS: tuple[str, ...] = (
    "conda",
    "pip",
    "uv ",
    "gemini-env",
    "/usr/bin/python",
    "python",
    "df ",
    "free ",
    "uname",
    "env",
    "export",
    "mkdir",
    "rm ",
    "cp ",
    "mv ",
    "chmod",
    "chown",
    "ps ",
    "kill",
    "pkill",
    "sleep",
    "echo",
)


def _categorize_mcp(low: str) -> str:
    for cat_id, keywords in _MCP_CATEGORY_KEYWORDS:
        if any(kw in low for kw in keywords):
            return cat_id
    return "C08_DATABASE_NETWORK_API"


def _is_scratch_cmd(low: str) -> bool:
    return (
        "<scratch_script>" in low
        or "-c <inline_py>" in low
        or "-c <inline_sh>" in low
        or low.startswith(("bash ", "sh "))
    )


def _is_git_cmd(low: str) -> bool:
    return low in ("git", "gh") or low.startswith(("git ", "gh "))


def _match_category_keywords(
    low: str, table: tuple[tuple[str, tuple[str, ...]], ...]
) -> str | None:
    for cat_id, keywords in table:
        if any(kw in low for kw in keywords):
            return cat_id
    return None


def _categorize_non_mcp(low: str) -> str:
    if _is_scratch_cmd(low):
        return "C10_SCRATCH_AUTOMATION_PATTERNS"
    matched = _match_category_keywords(low, _KEYWORD_CATEGORIES)
    if matched is not None:
        return matched
    if _is_git_cmd(low):
        return "C03_GIT_VCS_OPERATIONS"
    matched = _match_category_keywords(low, _POST_GIT_KEYWORD_CATEGORIES)
    if matched is not None:
        return matched
    if low.startswith(_SEARCH_CMD_PREFIXES):
        return "C02_REPO_SEARCH_INSPECTION"
    if any(kw in low for kw in _ENV_RUNTIME_KEYWORDS):
        return "C01_ENV_RUNTIME"
    return "C02_REPO_SEARCH_INSPECTION"


def categorize_command(sig: str) -> str:
    """Assign a canonical command signature to one of the 10 canonical categories C01..C10."""
    low = sig.lower()
    if sig.startswith("mcp:"):
        return _categorize_mcp(low)
    return _categorize_non_mcp(low)


QUARANTINE_SPECS: list[dict[str, str]] = [
    {
        "id": "SANDBOX_READONLY_OR_MISSING_CONDA",
        "cause": "Running conda/gemini-env or writing outside workspace with BypassSandbox=False or sandbox filesystem restriction",
        "rule": "Gate 0 Rule 2 (environment.md: BypassSandbox=true for gemini-env)",
        "replacement": "gemini-env-python <SCRATCH_SCRIPT> [BypassSandbox=True]",
    },
    {
        "id": "INLINE_PYTHON_MULTILINE_GATE0",
        "cause": "Using `python -c` with multiline scripts, regexes, or quotes causing syntax/escaping errors and Gate-0 violation",
        "rule": "Gate 0 Rule 10 (Zero Inline Python)",
        "replacement": "Write scratch/<script>.py via write_file and execute with gemini-env-python",
    },
    {
        "id": "CONDA_CP314_ABI_CONFLICT",
        "cause": "Installing packages without `--only-binary=:all:` or incompatible C-extension wheels on Python 3.14 (cp314)",
        "rule": "Gate 0 Rule 2 / Python 3.14 ABI guard",
        "replacement": "gemini-env-pip install --only-binary=:all: <TARGET>",
    },
    {
        "id": "BARE_USR_BIN_PYTHON",
        "cause": "Invoking bare `/usr/bin/python` or `/usr/bin/python3` missing gemini-env dependencies",
        "rule": "Gate 0 Rule 2 (gemini-env mandate)",
        "replacement": "python3",
    },
    {
        "id": "HTTP_403_MISSING_UA_HEADERS",
        "cause": "HTTP requests blocked with 403 Forbidden due to default Python/curl User-Agent or missing Accept-Language: uk-UA",
        "rule": "Gate 0 Rule 11 & Rule 16 (Anti-403 headers + explicit timeout=15..30s)",
        "replacement": "HTTP client with browser User-Agent, Accept-Language: uk-UA, timeout=20",
    },
    {
        "id": "PORTAL_WIKI_PREFIX_404",
        "cause": "Requesting `/wiki/<Title>` on encyclopedia.example.org instead of canonical root path `/<Title>` yielding HTTP 404",
        "rule": "Gate 0 Rule 14 (Canonical Root Path)",
        "replacement": "https://encyclopedia.example.org/<TITLE> (or WikiService api.php)",
    },
    {
        "id": "MNT_C_DISK_EXHAUSTION",
        "cause": "Writing large artifacts or temp files to `/mnt/c` or hitting ENOSPC (No space left on device)",
        "rule": "Infrastructure storage hygiene",
        "replacement": "Stage heavy outputs under workspace/brain scratch and verify `df -h` first",
    },
    {
        "id": "RAW_DOCX_XML_CORRUPTION",
        "cause": "Mutating raw `word/document.xml` via regex/zip instead of high-level `python-docx` API",
        "rule": "Gate 0 Rule 6 (DOCX High-Level)",
        "replacement": "python-docx Document() high-level manipulation",
    },
    {
        "id": "SHELL_TRUE_OR_HEREDOC_INJECTION",
        "cause": "Enabling subprocess shell mode, piping inside subprocess, or brittle heredocs",
        "rule": "Gate 0 Rule 15 / CWE-78 (Zero subprocess shell mode)",
        "replacement": "subprocess.run(list_of_args, shell=False, input=...)",
    },
    {
        "id": "PROD_SSH_SUDO_MUTATION",
        "cause": "Attempting `ssh`, `sudo`, or remote daemon mutations instead of MediaWiki API",
        "rule": "Gate 0 Rule 12 (Zero Remote Mutation)",
        "replacement": "WikiService (api.php) or deploy_author_template.py",
    },
    {
        "id": "QLOOM_OVER_8000B_CEILING",
        "cause": "Hook or payload output exceeding 8000-char DOU-62577 ceiling",
        "rule": "Gate 0 Rule 21 (Hook Ceiling <= 8000 chars)",
        "replacement": "tqr.security.hook_guard / scripts/hook_guard.py verification",
    },
    {
        "id": "MYSQL_RAW_NEWLINE_CORRUPTION",
        "cause": "Passing unescaped `\\n` literals from `mysql -N` directly into MediaWiki API saves",
        "rule": "Gate 0 Rule 29 (MySQL Newline Unescape)",
        "replacement": "text.replace(r'\\n', '\\n') before WikiService save",
    },
    {
        "id": "DESTRUCTIVE_GIT_RESET",
        "cause": "Running `git reset --hard`, `git clean -fd`, or `git push --force` risking uncommitted work loss",
        "rule": "VCS safety / Bernstein disjointness",
        "replacement": "git status && git diff / git stash push",
    },
    {
        "id": "MISSING_MODULE_OR_PYTHONPATH",
        "cause": "ModuleNotFoundError / ImportError due to missing PYTHONPATH or wrong working directory",
        "rule": "Environment PYTHONPATH / working-dir discipline",
        "replacement": "PYTHONPATH=${HOME}/src/editorial_corpus gemini-env-python <TARGET>",
    },
    {
        "id": "COMMAND_TIMEOUT_EXCEEDED",
        "cause": "Subprocess or network command timed out due to missing timeout bounds or unbounded search",
        "rule": "Gate 0 Rule 16 (Explicit timeouts) & bounded search",
        "replacement": "Scoped command with timeout=15..30s or background task notification",
    },
    {
        "id": "MISSING_FILE_OR_BAD_PATH",
        "cause": "Command failed with ENOENT (No such file or directory) from unverified path assumptions",
        "rule": "Gate 0 Rule 35 (Stage-0 upfront path/binary verification)",
        "replacement": "Verify path existence via find/ls/Path.exists() before invocation",
    },
    {
        "id": "PERMISSION_DENIED_ACCESS",
        "cause": "EACCES / Permission denied accessing protected directory or unexecutable script",
        "rule": "Gate 0 Rule 8 / Rule 18",
        "replacement": "Respect read-only/chmod-600 boundaries or check permissions",
    },
]


def detect_failure_info(result_text: str, status: str) -> tuple[bool, int | None, list[str]]:
    """Determine if a tool result represents a failure and extract failure tags."""
    low = result_text.lower()
    norm_ws = _RE_WHITESPACE.sub(" ", low)
    tags: list[str] = []

    exit_code: int | None = None
    m_code = _RE_EXIT_CODE.search(result_text)
    if m_code:
        exit_code = int(m_code.group(1))
        if exit_code != 0:
            tags.append(f"exit_code_{exit_code}")

    if status in ("ERROR", "INVALID", "CANCELED", "error"):
        tags.append(f"status_{status.lower()}")
    if "there were sandbox errors" in norm_ws or ("sandbox" in norm_ws and "read-only" in norm_ws):
        tags.append("sandbox_error")
    if "read-only file system" in norm_ws:
        tags.append("read_only_fs")
    if "no such file or directory" in norm_ws:
        tags.append("enoent")
    if "traceback (most recent call last):" in norm_ws:
        tags.append("traceback")
    if _RE_HTTP_403.search(norm_ws):
        tags.append("http_403")
    if _RE_HTTP_404.search(norm_ws):
        tags.append("http_404")
    if "timed out" in norm_ws or "timeouterror" in norm_ws or "readtimeout" in norm_ws:
        tags.append("timeout")
    if "modulenotfounderror" in norm_ws or "importerror" in norm_ws:
        tags.append("import_error")
    if "permission denied" in norm_ws:
        tags.append("permission_denied")
    if "no space left on device" in norm_ws or "enospc" in norm_ws:
        tags.append("enospc")
    if "syntaxerror" in norm_ws or "jsondecodeerror" in norm_ws:
        tags.append("parse_syntax_error")

    is_fail = bool(tags) or (exit_code is not None and exit_code != 0)
    return is_fail, exit_code, tags


@dataclass(frozen=True, slots=True)
class _QuarantineCtx:
    raw_cmd: str
    cmd_low: str
    res_norm: str
    is_fail: bool
    bypass_sandbox: bool | None


def _q_sandbox(ctx: _QuarantineCtx) -> bool:
    return (
        "there were sandbox errors" in ctx.res_norm
        or "read-only file system" in ctx.res_norm
        or (
            "/envs/gemini-env" in ctx.cmd_low
            and "no such file or directory" in ctx.res_norm
            and ctx.bypass_sandbox is not True
        )
    )


def _q_inline_python(ctx: _QuarantineCtx) -> bool:
    return bool(_RE_PY_DASH_C.search(ctx.cmd_low)) and (
        "\\n" in ctx.raw_cmd
        or "\n" in ctx.raw_cmd
        or len(ctx.raw_cmd) > 120
        or "re." in ctx.raw_cmd
    )


def _q_cp314_abi(ctx: _QuarantineCtx) -> bool:
    pip_build_fail = (
        "pip install" in ctx.cmd_low
        and ctx.is_fail
        and any(k in ctx.res_norm for k in ("wheel", "gcc", "error: subprocess-exited-with-error"))
    )
    return (
        "cp314" in ctx.res_norm or "only-binary" in ctx.cmd_low or pip_build_fail
    ) and (ctx.is_fail or "cp314" in ctx.res_norm)


def _q_bare_usr_bin_python(ctx: _QuarantineCtx) -> bool:
    return bool(_RE_BARE_USR_BIN_PY.search(ctx.cmd_low))


def _q_http_403(ctx: _QuarantineCtx) -> bool:
    return bool(_RE_HTTP_403.search(ctx.res_norm)) and any(
        k in ctx.cmd_low for k in ("curl", "wget", "python", "http", "requests")
    )


def _q_portal_wiki_404(ctx: _QuarantineCtx) -> bool:
    return ("/wiki/" in ctx.raw_cmd and "encyclopedia.example.org" in ctx.cmd_low) or (
        bool(_RE_HTTP_404.search(ctx.res_norm))
        and "encyclopedia.example.org" in (ctx.cmd_low + ctx.res_norm)
    )


def _q_mnt_c_disk(ctx: _QuarantineCtx) -> bool:
    has_marker = (
        "/mnt/c" in ctx.cmd_low
        or "no space left on device" in ctx.res_norm
        or "enospc" in ctx.res_norm
    )
    return has_marker and (ctx.is_fail or "df" not in ctx.cmd_low)


def _q_raw_docx_xml(ctx: _QuarantineCtx) -> bool:
    return ("word/document.xml" in ctx.cmd_low or "w:document" in ctx.cmd_low) and any(
        k in ctx.cmd_low for k in ("sed", "awk", "zip", "unzip", "xml")
    )


def _q_shell_heredoc(ctx: _QuarantineCtx) -> bool:
    return "shell=true" in ctx.cmd_low or "<<" in ctx.raw_cmd


def _q_prod_ssh_sudo(ctx: _QuarantineCtx) -> bool:
    return bool(_RE_SSH_SUDO.search(ctx.cmd_low))


def _q_qloom_8k(ctx: _QuarantineCtx) -> bool:
    ceiling_hit = "8000" in ctx.res_norm and any(
        k in ctx.res_norm for k in ("hook", "qloom", "ceiling")
    )
    return ceiling_hit or ("hook_guard" in ctx.cmd_low and ctx.is_fail)


def _q_mysql_newline(ctx: _QuarantineCtx) -> bool:
    return (
        "mysql" in ctx.cmd_low
        and "-n" in ctx.cmd_low
        and ("\\n" in ctx.res_norm or "replace" in ctx.cmd_low)
    )


def _q_destructive_git(ctx: _QuarantineCtx) -> bool:
    return bool(_RE_GIT_DESTRUCTIVE.search(ctx.cmd_low))


_QUARANTINE_MATCHERS: tuple[tuple[str, Callable[[_QuarantineCtx], bool]], ...] = (
    ("SANDBOX_READONLY_OR_MISSING_CONDA", _q_sandbox),
    ("INLINE_PYTHON_MULTILINE_GATE0", _q_inline_python),
    ("CONDA_CP314_ABI_CONFLICT", _q_cp314_abi),
    ("BARE_USR_BIN_PYTHON", _q_bare_usr_bin_python),
    ("HTTP_403_MISSING_UA_HEADERS", _q_http_403),
    ("PORTAL_WIKI_PREFIX_404", _q_portal_wiki_404),
    ("MNT_C_DISK_EXHAUSTION", _q_mnt_c_disk),
    ("RAW_DOCX_XML_CORRUPTION", _q_raw_docx_xml),
    ("SHELL_TRUE_OR_HEREDOC_INJECTION", _q_shell_heredoc),
    ("PROD_SSH_SUDO_MUTATION", _q_prod_ssh_sudo),
    ("QLOOM_OVER_8000B_CEILING", _q_qloom_8k),
    ("MYSQL_RAW_NEWLINE_CORRUPTION", _q_mysql_newline),
    ("DESTRUCTIVE_GIT_RESET", _q_destructive_git),
)


def _match_failure_quarantines(ctx: _QuarantineCtx) -> list[str]:
    if not ctx.is_fail:
        return []
    matched: list[str] = []
    if "modulenotfounderror" in ctx.res_norm or "importerror" in ctx.res_norm:
        matched.append("MISSING_MODULE_OR_PYTHONPATH")
    if "timed out" in ctx.res_norm or "timeouterror" in ctx.res_norm:
        matched.append("COMMAND_TIMEOUT_EXCEEDED")
    if "no such file or directory" in ctx.res_norm and "/envs/gemini-env" not in ctx.cmd_low:
        matched.append("MISSING_FILE_OR_BAD_PATH")
    if "permission denied" in ctx.res_norm:
        matched.append("PERMISSION_DENIED_ACCESS")
    return matched


def match_quarantine_patterns(
    raw_cmd: str,
    result_text: str,
    is_fail: bool,
    bypass_sandbox: bool | None,
) -> list[str]:
    """Match command + result against known dangerous/failed quarantine patterns."""
    ctx = _QuarantineCtx(
        raw_cmd=raw_cmd,
        cmd_low=raw_cmd.lower(),
        res_norm=_RE_WHITESPACE.sub(" ", result_text.lower()),
        is_fail=is_fail,
        bypass_sandbox=bypass_sandbox,
    )
    matched = [qid for qid, predicate in _QUARANTINE_MATCHERS if predicate(ctx)]
    matched.extend(_match_failure_quarantines(ctx))
    return matched


@dataclass
class AtomicEvent:
    session_id: str
    step_idx: int
    canonical_cmd: str
    category: str
    is_success: bool
    is_failure: bool
    failure_tags: list[str]
    source: str


@dataclass
class QuarantineTracker:
    occurrences: int = 0
    failure_count: int = 0
    sessions: set[str] = field(default_factory=set)
    samples: list[str] = field(default_factory=list)


def _record_quarantine_hits(
    quarantine: dict[str, QuarantineTracker],
    session_id: str,
    raw_cmd: str,
    res_text: str,
    is_fail: bool,
    bypass: bool | None,
    *,
    capture_sample: bool = True,
) -> None:
    for qid in match_quarantine_patterns(raw_cmd, res_text, is_fail, bypass):
        qt = quarantine[qid]
        qt.occurrences += 1
        if is_fail:
            qt.failure_count += 1
        qt.sessions.add(session_id)
        if capture_sample and len(qt.samples) < 3:
            snippet = scrub_secrets_and_pii(raw_cmd[:180].replace("\n", "\\n"))
            if snippet and snippet not in qt.samples:
                qt.samples.append(snippet)


def _read_transcript_steps(tp: Path) -> tuple[list[dict[str, Any]], set[int]] | None:
    try:
        raw_lines = tp.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return None
    parsed_steps: list[dict[str, Any]] = []
    needed_full_steps: set[int] = set()
    for line in raw_lines:
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        parsed_steps.append(obj)
        if "tool_calls" in (obj.get("truncated_fields") or []):
            si = obj.get("step_index")
            if isinstance(si, int):
                needed_full_steps.add(si)
    return parsed_steps, needed_full_steps


def _hydrate_full_tool_calls(
    tp: Path, needed_full_steps: set[int]
) -> tuple[dict[int, list[dict[str, Any]]], int]:
    full_tool_calls: dict[int, list[dict[str, Any]]] = {}
    hydrated = 0
    if not needed_full_steps:
        return full_tool_calls, hydrated
    full_path = tp.parent / "transcript_full.jsonl"
    if not full_path.exists():
        return full_tool_calls, hydrated
    with (
        contextlib.suppress(OSError),
        full_path.open("r", encoding="utf-8", errors="replace") as ff,
    ):
        for fline in ff:
            fline = fline.strip()
            if not fline:
                continue
            try:
                fobj = json.loads(fline)
            except json.JSONDecodeError:
                continue
            si = fobj.get("step_index")
            if si in needed_full_steps:
                full_tool_calls[si] = fobj.get("tool_calls") or []
                hydrated += 1
                if len(full_tool_calls) == len(needed_full_steps):
                    break
    return full_tool_calls, hydrated


def _collect_following_generics(
    parsed_steps: list[dict[str, Any]], start_idx: int
) -> list[dict[str, Any]]:
    generics: list[dict[str, Any]] = []
    j = start_idx + 1
    n_steps = len(parsed_steps)
    while j < n_steps and parsed_steps[j].get("type") == "GENERIC":
        generics.append(parsed_steps[j])
        j += 1
    return generics


def _record_bypass_count(bypass: bool | None, bypass_counts: Counter[str]) -> None:
    if bypass is True:
        bypass_counts["true"] += 1
    elif bypass is False:
        bypass_counts["false"] += 1
    else:
        bypass_counts["unset"] += 1


def _append_mcp_event(
    args: dict[str, Any],
    session_id: str,
    seq_counter: int,
    is_success: bool,
    is_fail: bool,
    fail_tags: list[str],
    all_events: list[AtomicEvent],
) -> int:
    srv = unquote_arg(args.get("ServerName") or args.get("server_name") or "unknown")
    mtool = unquote_arg(args.get("ToolName") or args.get("tool_name") or "unknown")
    canon = f"mcp:{srv}:{mtool}"
    seq_counter += 1
    all_events.append(
        AtomicEvent(
            session_id=session_id,
            step_idx=seq_counter,
            canonical_cmd=canon,
            category=categorize_command(canon),
            is_success=is_success,
            is_failure=is_fail,
            failure_tags=fail_tags,
            source="transcript_mcp",
        )
    )
    return seq_counter


def _append_run_command_events(
    raw_cmd: str,
    session_id: str,
    seq_counter: int,
    is_success: bool,
    is_fail: bool,
    fail_tags: list[str],
    all_events: list[AtomicEvent],
    scratch_invocations: Counter[str],
) -> int:
    for atom in split_shell_chain(raw_cmd):
        canon, srefs = normalize_atomic_command(atom)
        if not canon:
            continue
        for sr in srefs:
            scratch_invocations[sr] += 1
        seq_counter += 1
        all_events.append(
            AtomicEvent(
                session_id=session_id,
                step_idx=seq_counter,
                canonical_cmd=canon,
                category=categorize_command(canon),
                is_success=is_success,
                is_failure=is_fail,
                failure_tags=fail_tags,
                source="transcript_run_command",
            )
        )
    return seq_counter


def _process_planner_tool_call(
    tc: dict[str, Any],
    gen: dict[str, Any] | Any,
    session_id: str,
    seq_counter: int,
    all_events: list[AtomicEvent],
    tool_name_counts: Counter[str],
    bypass_counts: Counter[str],
    scratch_invocations: Counter[str],
    quarantine: dict[str, QuarantineTracker],
) -> int:
    tname = tc.get("name", "unknown")
    tool_name_counts[tname] += 1
    if tname not in ("run_command", "call_mcp_tool"):
        return seq_counter

    res_text = gen.get("content", "") if isinstance(gen, dict) else ""
    res_status = gen.get("status", "") if isinstance(gen, dict) else ""
    is_fail, _exit_code, fail_tags = detect_failure_info(res_text, res_status)
    is_success = not is_fail and res_status != "RUNNING"
    args = tc.get("args") or {}

    if tname == "call_mcp_tool":
        return _append_mcp_event(
            args, session_id, seq_counter, is_success, is_fail, fail_tags, all_events
        )

    raw_cmd = unquote_arg(args.get("CommandLine") or args.get("command") or "")
    bypass = parse_bool_arg(args.get("BypassSandbox"))
    _record_bypass_count(bypass, bypass_counts)
    _record_quarantine_hits(quarantine, session_id, raw_cmd, res_text, is_fail, bypass)
    return _append_run_command_events(
        raw_cmd,
        session_id,
        seq_counter,
        is_success,
        is_fail,
        fail_tags,
        all_events,
        scratch_invocations,
    )


def _process_transcript_steps(
    parsed_steps: list[dict[str, Any]],
    full_tool_calls: dict[int, list[dict[str, Any]]],
    session_id: str,
    all_events: list[AtomicEvent],
    tool_name_counts: Counter[str],
    bypass_counts: Counter[str],
    scratch_invocations: Counter[str],
    quarantine: dict[str, QuarantineTracker],
) -> int:
    seq_counter = 0
    tool_calls_seen = 0
    for idx, step in enumerate(parsed_steps):
        stype = step.get("type")
        if stype == "PLANNER_RESPONSE":
            si = step.get("step_index")
            tool_calls = (
                full_tool_calls.get(si)
                if si in full_tool_calls
                else (step.get("tool_calls") or [])
            )
            if not tool_calls:
                continue
            generics = _collect_following_generics(parsed_steps, idx)
            for tc_idx, tc in enumerate(tool_calls):
                gen = generics[tc_idx] if tc_idx < len(generics) else (generics[-1] if generics else {})
                tool_calls_seen += 1
                seq_counter = _process_planner_tool_call(
                    tc,
                    gen,
                    session_id,
                    seq_counter,
                    all_events,
                    tool_name_counts,
                    bypass_counts,
                    scratch_invocations,
                    quarantine,
                )
        elif stype == "RUN_COMMAND":
            tool_name_counts["RUN_COMMAND_LEGACY"] += 1
            tool_calls_seen += 1
            content = step.get("content", "")
            res_status = step.get("status", "")
            is_fail, _exit_code, _fail_tags = detect_failure_info(content, res_status)
            _record_quarantine_hits(
                quarantine, session_id, "", content, is_fail, None, capture_sample=False
            )
    return tool_calls_seen


def scan_brain_transcripts(
    brain_dir: Path,
) -> tuple[
    list[AtomicEvent],
    dict[str, Any],
    Counter[str],
    Counter[str],
    dict[str, QuarantineTracker],
]:
    """Scan all transcript.jsonl files, hydrating truncated tool_calls from transcript_full.jsonl."""
    transcripts = sorted(brain_dir.glob("*/.system_generated/logs/transcript.jsonl"))
    all_events: list[AtomicEvent] = []
    tool_name_counts: Counter[str] = Counter()
    bypass_counts: Counter[str] = Counter()
    scratch_invocations: Counter[str] = Counter()
    quarantine: dict[str, QuarantineTracker] = defaultdict(QuarantineTracker)

    sessions_scanned = 0
    total_steps = 0
    total_tool_calls = 0
    truncated_hydrated = 0

    for tp in transcripts:
        session_id = tp.parent.parent.parent.name
        sessions_scanned += 1
        loaded = _read_transcript_steps(tp)
        if loaded is None:
            continue
        parsed_steps, needed_full_steps = loaded
        total_steps += len(parsed_steps)
        full_tool_calls, hydrated = _hydrate_full_tool_calls(tp, needed_full_steps)
        truncated_hydrated += hydrated
        total_tool_calls += _process_transcript_steps(
            parsed_steps,
            full_tool_calls,
            session_id,
            all_events,
            tool_name_counts,
            bypass_counts,
            scratch_invocations,
            quarantine,
        )

    summary = {
        "transcript_sessions_scanned": sessions_scanned,
        "transcript_steps_scanned": total_steps,
        "transcript_total_tool_calls": total_tool_calls,
        "truncated_steps_hydrated": truncated_hydrated,
        "bypass_sandbox_counts": dict(bypass_counts),
    }
    return all_events, summary, tool_name_counts, scratch_invocations, quarantine


def scan_tmp_chat_logs(
    tmp_dir: Path,
    quarantine: dict[str, QuarantineTracker],
) -> tuple[list[AtomicEvent], dict[str, Any], Counter[str]]:
    """Scan all ${HOME}/.gemini/tmp/**/*.jsonl chat logs."""
    files = sorted(tmp_dir.rglob("*.jsonl"))
    events: list[AtomicEvent] = []
    tool_counts: Counter[str] = Counter()
    sessions_scanned = 0
    total_tool_calls = 0

    for fp in files:
        session_id = f"tmp:{fp.stem}"
        sessions_scanned += 1
        seq_counter = 0
        try:
            with fp.open("r", encoding="utf-8", errors="replace") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        obj = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    tcs = obj.get("toolCalls")
                    if not isinstance(tcs, list):
                        continue
                    for tc in tcs:
                        tname = tc.get("name", "unknown")
                        tool_counts[tname] += 1
                        total_tool_calls += 1
                        status = str(tc.get("status", ""))
                        res_str = json.dumps(tc.get("result", ""), ensure_ascii=False)
                        is_fail, _ec, fail_tags = detect_failure_info(res_str, status)
                        is_success = not is_fail and status.lower() == "success"

                        if tname == "run_shell_command":
                            raw_cmd = str((tc.get("args") or {}).get("command") or "")
                            for qid in match_quarantine_patterns(raw_cmd, res_str, is_fail, None):
                                qt = quarantine[qid]
                                qt.occurrences += 1
                                if is_fail:
                                    qt.failure_count += 1
                                qt.sessions.add(session_id)
                                if len(qt.samples) < 3:
                                    snippet = scrub_secrets_and_pii(raw_cmd[:180].replace("\n", "\\n"))
                                    if snippet and snippet not in qt.samples:
                                        qt.samples.append(snippet)
                            for atom in split_shell_chain(raw_cmd):
                                canon, _ = normalize_atomic_command(atom)
                                if not canon:
                                    continue
                                cat = categorize_command(canon)
                                seq_counter += 1
                                events.append(
                                    AtomicEvent(
                                        session_id=session_id,
                                        step_idx=seq_counter,
                                        canonical_cmd=canon,
                                        category=cat,
                                        is_success=is_success,
                                        is_failure=is_fail,
                                        failure_tags=fail_tags,
                                        source="tmp_run_shell_command",
                                    )
                                )
                        elif tname.startswith("mcp_"):
                            parts = tname.split("_", 2)
                            canon = f"mcp:{parts[1]}:{parts[2]}" if len(parts) == 3 else f"mcp:{tname}"
                            cat = categorize_command(canon)
                            seq_counter += 1
                            events.append(
                                AtomicEvent(
                                    session_id=session_id,
                                    step_idx=seq_counter,
                                    canonical_cmd=canon,
                                    category=cat,
                                    is_success=is_success,
                                    is_failure=is_fail,
                                    failure_tags=fail_tags,
                                    source="tmp_mcp",
                                )
                            )
        except OSError:
            continue

    summary = {
        "tmp_files_scanned": sessions_scanned,
        "tmp_total_tool_calls": total_tool_calls,
    }
    return events, summary, tool_counts


SCRATCH_ARCHETYPES: list[tuple[str, tuple[str, ...]]] = [
    ("mediawiki_api_editorial", ("wikiservice", "api.php", "mwclient", "wikitext", "avtor_editorial_corpus", "mediawiki")),
    ("docx_rtf_processing", ("docx", "python-docx", "libreoffice", "soffice", "pandoc", ".rtf")),
    ("pdf_ocr_media", ("fitz", "pypdf", "pdfplumber", "pillow", "pil", "webp", "ffmpeg", "cv2")),
    ("airtable_db_sync", ("pyairtable", "airtable", "pymysql", "mysql", "sqlite3", "psycopg")),
    ("web_http_scraping", ("requests", "httpx", "bs4", "beautifulsoup", "playwright", "aiohttp")),
    ("tqr_harness_audit", ("tqr", "hook_guard", "qloom", "quipu", "mempalace", "transcript")),
    ("test_ast_verification", ("pytest", "unittest", "ast.", "ruff", "mypy", "assert ")),
    ("data_etl_csv_json", ("csv", "pandas", "openpyxl", "yaml", "json.")),
]


def scan_scratch_scripts(
    brain_dir: Path,
    scratch_invocations: Counter[str],
) -> dict[str, Any]:
    """Scan all brain/*/scratch/*.{py,sh} for archetypes, imports, and invocation matches."""
    py_files = sorted(brain_dir.glob("*/scratch/**/*.py"))
    sh_files = sorted(brain_dir.glob("*/scratch/**/*.sh"))

    import_counts: Counter[str] = Counter()
    archetype_counts: Counter[str] = Counter()
    matched_invocations: list[dict[str, Any]] = []
    syntax_errors = 0
    gate0_violations_in_scratch: Counter[str] = Counter()

    for pf in py_files:
        try:
            text = pf.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue

        low = text.lower()
        matched_arch = False
        for arch, kws in SCRATCH_ARCHETYPES:
            if any(kw in low for kw in kws):
                archetype_counts[arch] += 1
                matched_arch = True
        if not matched_arch:
            archetype_counts["general_utility"] += 1

        if "shell=true" in low:
            gate0_violations_in_scratch["shell_true"] += 1
        if "/wiki/" in text and "encyclopedia.example.org" in low:
            gate0_violations_in_scratch["portal_wiki_prefix"] += 1

        try:
            tree = ast.parse(text)
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        import_counts[alias.name.split(".")[0]] += 1
                elif isinstance(node, ast.ImportFrom) and node.module:
                    import_counts[node.module.split(".")[0]] += 1
        except SyntaxError:
            syntax_errors += 1
            for m in _RE_FALLBACK_IMPORT.finditer(text):
                import_counts[m.group(1)] += 1

        if pf.name in scratch_invocations:
            matched_invocations.append(
                {
                    "script": pf.name,
                    "session_id": pf.parts[-3] if len(pf.parts) >= 3 else "unknown",
                    "invocations": scratch_invocations[pf.name],
                }
            )

    for sf in sh_files:
        archetype_counts["shell_automation"] += 1
        if sf.name in scratch_invocations:
            matched_invocations.append(
                {
                    "script": sf.name,
                    "session_id": sf.parts[-3] if len(sf.parts) >= 3 else "unknown",
                    "invocations": scratch_invocations[sf.name],
                }
            )

    matched_invocations.sort(key=lambda x: x["invocations"], reverse=True)
    return {
        "total_scratch_py": len(py_files),
        "total_scratch_sh": len(sh_files),
        "total_scratch_scripts": len(py_files) + len(sh_files),
        "ast_syntax_errors": syntax_errors,
        "archetype_counts": dict(archetype_counts.most_common()),
        "top_imports": dict(import_counts.most_common(40)),
        "matched_run_command_count": sum(scratch_invocations.values()),
        "unique_matched_scripts": len(matched_invocations),
        "top_invoked_scratch_scripts": matched_invocations[:25],
        "scratch_static_flags": dict(gate0_violations_in_scratch),
    }


def scan_static_entrypoints() -> dict[str, Any]:
    """Scan static CLI scripts, pyproject.toml [project.scripts], Makefile, and commands.md."""
    entrypoints: dict[str, Any] = defaultdict(list)

    dir_map = {
        "editorial_corpus_scripts": (STATIC_SOURCES["editorial_corpus_scripts"], ("*.py", "*.sh")),
        "ai_bin": (STATIC_SOURCES["ai_bin"], ("*",)),
        "ai_scripts": (STATIC_SOURCES["ai_scripts"], ("*.py", "*.sh")),
        "ai_harness": (STATIC_SOURCES["ai_harness"], ("*.py",)),
        "projects_scripts": (STATIC_SOURCES["projects_scripts"], ("*.py", "*.sh")),
        "mempalace": (STATIC_SOURCES["mempalace_root"], ("*.py", "*.sh")),
        "work": (STATIC_SOURCES["work_root"], ("*.py", "*.sh")),
    }
    for key, (base, globs) in dir_map.items():
        if not base.exists():
            continue
        found: set[str] = set()
        for pat in globs:
            for p in base.glob(pat):
                if p.is_file() and not p.name.startswith("__"):
                    found.add(p.name)
        entrypoints[key] = sorted(found)

    editorial_corpus_pkg = STATIC_SOURCES["editorial_corpus_pkg"]
    editorial_corpus_subcmds: set[str] = set()
    if editorial_corpus_pkg.exists():
        for py in editorial_corpus_pkg.rglob("*.py"):
            try:
                txt = py.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            for m in _RE_SUBCMD_DECORATOR.finditer(txt):
                editorial_corpus_subcmds.add(m.group(1))
    entrypoints["editorial_corpus_module_subcommands"] = sorted(editorial_corpus_subcmds)

    mk = STATIC_SOURCES["editorial_corpus_makefile"]
    if mk.exists():
        mk_targets: list[str] = []
        for line in mk.read_text(encoding="utf-8", errors="replace").splitlines():
            m = _RE_MAKEFILE_TARGET.match(line)
            if m and m.group(1) not in mk_targets:
                mk_targets.append(m.group(1))
        entrypoints["editorial_corpus_makefile_targets"] = mk_targets

    pyprojects: list[Path] = []
    if STATIC_SOURCES["oss_root"].exists():
        pyprojects.extend(sorted(STATIC_SOURCES["oss_root"].glob("*/pyproject.toml")))
    for extra in (STATIC_SOURCES["editorial_corpus_pyproject"], STATIC_SOURCES["mempalace_root"] / "pyproject.toml"):
        if extra.exists():
            pyprojects.append(extra)

    console_scripts: dict[str, dict[str, str]] = {}
    for pp in pyprojects:
        try:
            data = tomllib.loads(pp.read_text(encoding="utf-8", errors="replace"))
        except (OSError, tomllib.TOMLDecodeError):
            continue
        proj = data.get("project") or {}
        scripts = proj.get("scripts") or {}
        if scripts:
            console_scripts[pp.parent.name] = {str(k): str(v) for k, v in scripts.items()}
    entrypoints["pyproject_console_scripts"] = console_scripts

    cmd_md = STATIC_SOURCES["editorial_corpus_commands_md"]
    if cmd_md.exists():
        md_txt = cmd_md.read_text(encoding="utf-8", errors="replace")
        documented_editorial_corpus = sorted(set(_RE_EDITORIAL_CMD_DOC.findall(md_txt)))
        entrypoints["commands_md_editorial_corpus_cmds"] = documented_editorial_corpus

    return dict(entrypoints)


MAX_RECURRING_COMMANDS = 2000


def _build_command_entry(
    cmd: str,
    cnt: int,
    cmd_cats: dict[str, str],
    cmd_success: Counter[str],
    cmd_fail: Counter[str],
    backward_prereqs: dict[str, Counter[str]],
    forward_next: dict[str, Counter[str]],
) -> dict[str, Any]:
    succ = cmd_success[cmd]
    fail = cmd_fail[cmd]
    denom = succ + fail
    return {
        "command": cmd,
        "category": cmd_cats[cmd],
        "count": cnt,
        "success_count": succ,
        "failure_count": fail,
        "success_rate": round(succ / denom, 3) if denom else None,
        "backward_prereqs": [
            {"cmd": p, "count": c} for p, c in backward_prereqs[cmd].most_common(5)
        ],
        "forward_next": [
            {"cmd": nx, "count": c} for nx, c in forward_next[cmd].most_common(5)
        ],
    }


def _record_forward_neighbor(
    ev: AtomicEvent,
    other: AtomicEvent,
    seen_forward: set[str],
    forward_next: dict[str, Counter[str]],
    window_pairs: Counter[tuple[str, str]],
    window_both_ok: Counter[tuple[str, str]],
    recovery_edges: Counter[tuple[str, str, str]],
) -> int:
    if other.canonical_cmd not in seen_forward:
        forward_next[ev.canonical_cmd][other.canonical_cmd] += 1
        seen_forward.add(other.canonical_cmd)
    pair = tuple(sorted((ev.canonical_cmd, other.canonical_cmd)))
    window_pairs[pair] += 1  # type: ignore[arg-type]
    if ev.is_success and other.is_success:
        window_both_ok[pair] += 1  # type: ignore[arg-type]
    if ev.is_failure and other.is_success:
        ftag = ev.failure_tags[0] if ev.failure_tags else "error"
        recovery_edges[(ev.canonical_cmd, other.canonical_cmd, ftag)] += 1
    return 1


def _accumulate_window_neighbors(
    evs: list[AtomicEvent],
    i: int,
    ev: AtomicEvent,
    backward_prereqs: dict[str, Counter[str]],
    forward_next: dict[str, Counter[str]],
    window_pairs: Counter[tuple[str, str]],
    window_both_ok: Counter[tuple[str, str]],
    recovery_edges: Counter[tuple[str, str, str]],
) -> int:
    n = len(evs)
    seen_forward: set[str] = set()
    seen_backward: set[str] = set()
    pair_increments = 0
    for offset in (-3, -2, -1, 1, 2, 3):
        j = i + offset
        if j < 0 or j >= n:
            continue
        other = evs[j]
        if other.canonical_cmd == ev.canonical_cmd:
            continue
        if offset < 0:
            if other.canonical_cmd not in seen_backward:
                backward_prereqs[ev.canonical_cmd][other.canonical_cmd] += 1
                seen_backward.add(other.canonical_cmd)
        else:
            pair_increments += _record_forward_neighbor(
                ev,
                other,
                seen_forward,
                forward_next,
                window_pairs,
                window_both_ok,
                recovery_edges,
            )
    return pair_increments


def _accumulate_session_events(
    evs: list[AtomicEvent],
    cmd_counts: Counter[str],
    cmd_success: Counter[str],
    cmd_fail: Counter[str],
    cmd_cats: dict[str, str],
    seq_edges: Counter[tuple[str, str]],
    backward_prereqs: dict[str, Counter[str]],
    forward_next: dict[str, Counter[str]],
    window_pairs: Counter[tuple[str, str]],
    window_both_ok: Counter[tuple[str, str]],
    recovery_edges: Counter[tuple[str, str, str]],
) -> int:
    n = len(evs)
    pair_increments = 0
    for i, ev in enumerate(evs):
        cmd_counts[ev.canonical_cmd] += 1
        cmd_cats[ev.canonical_cmd] = ev.category
        if ev.is_success:
            cmd_success[ev.canonical_cmd] += 1
        if ev.is_failure:
            cmd_fail[ev.canonical_cmd] += 1
        if i + 1 < n and ev.canonical_cmd != evs[i + 1].canonical_cmd:
            seq_edges[(ev.canonical_cmd, evs[i + 1].canonical_cmd)] += 1
        pair_increments += _accumulate_window_neighbors(
            evs,
            i,
            ev,
            backward_prereqs,
            forward_next,
            window_pairs,
            window_both_ok,
            recovery_edges,
        )
    return pair_increments


def _build_pmi_entry(
    a: str,
    b: str,
    co_cnt: int,
    both_ok_cnt: int,
    cmd_counts: Counter[str],
    total_events: int,
    total_window_pairs: int,
) -> dict[str, Any] | None:
    if co_cnt < 5:
        return None
    pa = cmd_counts[a] / total_events
    pb = cmd_counts[b] / total_events
    pab = co_cnt / total_window_pairs
    if pa <= 0 or pb <= 0 or pab <= 0:
        return None
    pmi = math.log2(pab / (pa * pb))
    co_succ = both_ok_cnt / co_cnt
    return {
        "cmd_a": a,
        "cmd_b": b,
        "co_occurrences": co_cnt,
        "pmi": round(pmi, 3),
        "co_success_rate": round(co_succ, 3),
    }


def _classify_pmi_pairs(
    window_pairs: Counter[tuple[str, str]],
    window_both_ok: Counter[tuple[str, str]],
    cmd_counts: Counter[str],
    total_events: int,
    total_window_pairs: int,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    friends: list[dict[str, Any]] = []
    neutrals: list[dict[str, Any]] = []
    if total_events <= 0 or total_window_pairs <= 0:
        return friends, neutrals
    for (a, b), co_cnt in window_pairs.items():
        entry = _build_pmi_entry(
            a, b, co_cnt, window_both_ok[(a, b)], cmd_counts, total_events, total_window_pairs
        )
        if entry is None:
            continue
        if entry["pmi"] > 1.2 and entry["co_success_rate"] >= 0.85:
            friends.append(entry)
        elif abs(entry["pmi"]) <= 0.5:
            neutrals.append(entry)
    friends.sort(key=lambda x: (x["pmi"], x["co_occurrences"]), reverse=True)
    neutrals.sort(key=lambda x: x["co_occurrences"], reverse=True)
    return friends, neutrals


def _group_events_by_session(events: list[AtomicEvent]) -> dict[str, list[AtomicEvent]]:
    by_session: dict[str, list[AtomicEvent]] = defaultdict(list)
    for ev in events:
        by_session[ev.session_id].append(ev)
    return by_session


def _format_relationship_entries(
    cmd_slice: list[tuple[str, int]],
    cmd_cats: dict[str, str],
    cmd_success: Counter[str],
    cmd_fail: Counter[str],
    backward_prereqs: dict[str, Counter[str]],
    forward_next: dict[str, Counter[str]],
) -> list[dict[str, Any]]:
    return [
        _build_command_entry(
            cmd, cnt, cmd_cats, cmd_success, cmd_fail, backward_prereqs, forward_next
        )
        for cmd, cnt in cmd_slice
    ]


def mine_relationships(events: list[AtomicEvent]) -> dict[str, Any]:
    """Compute +/-3 window co-occurrence, sequential edges, PMI friends, neutrals, and failure->recovery opponents."""
    by_session = _group_events_by_session(events)

    cmd_counts: Counter[str] = Counter()
    cmd_success: Counter[str] = Counter()
    cmd_fail: Counter[str] = Counter()
    cmd_cats: dict[str, str] = {}
    seq_edges: Counter[tuple[str, str]] = Counter()
    backward_prereqs: dict[str, Counter[str]] = defaultdict(Counter)
    forward_next: dict[str, Counter[str]] = defaultdict(Counter)
    window_pairs: Counter[tuple[str, str]] = Counter()
    window_both_ok: Counter[tuple[str, str]] = Counter()
    recovery_edges: Counter[tuple[str, str, str]] = Counter()

    total_events = len(events)
    total_window_pairs = sum(
        _accumulate_session_events(
            evs,
            cmd_counts,
            cmd_success,
            cmd_fail,
            cmd_cats,
            seq_edges,
            backward_prereqs,
            forward_next,
            window_pairs,
            window_both_ok,
            recovery_edges,
        )
        for evs in by_session.values()
    )

    friends, neutrals = _classify_pmi_pairs(
        window_pairs, window_both_ok, cmd_counts, total_events, total_window_pairs
    )

    top_commands = _format_relationship_entries(
        cmd_counts.most_common(120),
        cmd_cats,
        cmd_success,
        cmd_fail,
        backward_prereqs,
        forward_next,
    )

    all_recurring = [(cmd, cnt) for cmd, cnt in cmd_counts.most_common() if cnt >= 2]
    recurring_atomic_total = sum(cnt for _, cnt in all_recurring)
    recurring_slice = all_recurring[:MAX_RECURRING_COMMANDS]
    recurring_commands = _format_relationship_entries(
        recurring_slice,
        cmd_cats,
        cmd_success,
        cmd_fail,
        backward_prereqs,
        forward_next,
    )
    recurring_atomic_covered = sum(cnt for _, cnt in recurring_slice)
    recurring_coverage_ratio = (
        round(recurring_atomic_covered / recurring_atomic_total, 4)
        if recurring_atomic_total
        else 1.0
    )
    total_events_recurring_coverage = (
        round(recurring_atomic_covered / total_events, 4) if total_events else 0.0
    )

    opponents_recovery = [
        {
            "failed_cmd": fc,
            "recovery_cmd": rc,
            "failure_tag": ftag,
            "count": cnt,
        }
        for (fc, rc, ftag), cnt in recovery_edges.most_common(60)
        if cnt >= 2
    ]

    top_seq_edges = [
        {"from": a, "to": b, "count": cnt}
        for (a, b), cnt in seq_edges.most_common(80)
    ]

    return {
        "unique_canonical_commands": len(cmd_counts),
        "total_atomic_events": total_events,
        "total_window_pairs": total_window_pairs,
        "recurring_commands_total": len(all_recurring),
        "recurring_commands_exported": len(recurring_commands),
        "recurring_atomic_events_total": recurring_atomic_total,
        "recurring_atomic_events_covered": recurring_atomic_covered,
        "recurring_coverage_ratio": recurring_coverage_ratio,
        "total_events_recurring_coverage_ratio": total_events_recurring_coverage,
        "top_commands": top_commands,
        "recurring_commands": recurring_commands,
        "sequential_edges_top": top_seq_edges,
        "friends_pmi_gt_1_2_cosuccess_ge_0_85": friends[:80],
        "friends_total_count": len(friends),
        "neutrals_abs_pmi_le_0_5": neutrals[:60],
        "neutrals_total_count": len(neutrals),
        "opponents_failure_to_recovery": opponents_recovery,
    }


def self_audit_json(json_text: str) -> dict[str, int]:
    """Run regex self-audit on serialized JSON to guarantee zero leaked secrets/PII."""
    leaks: dict[str, int] = {}
    for name, pat in SELF_AUDIT_PATTERNS.items():
        hits = pat.findall(json_text)
        if hits:
            leaks[name] = len(hits)
    return leaks


def build_report(
    brain_dir: Path = BRAIN_DIR,
    tmp_dir: Path = TMP_DIR,
    output_path: Path = DEFAULT_OUTPUT,
) -> dict[str, Any]:
    """Execute end-to-end session mining, scrubbing, relationship analysis, and self-audit."""
    transcript_events, transcript_summary, tc_counts, scratch_invocations, quarantine = scan_brain_transcripts(brain_dir)
    tmp_events, tmp_summary, tmp_tool_counts = scan_tmp_chat_logs(tmp_dir, quarantine)
    scratch_stats = scan_scratch_scripts(brain_dir, scratch_invocations)
    static_entrypoints = scan_static_entrypoints()

    all_events = transcript_events + tmp_events
    cat_counts = Counter(ev.category for ev in all_events)
    cat_success = Counter(ev.category for ev in all_events if ev.is_success)
    cat_fail = Counter(ev.category for ev in all_events if ev.is_failure)

    categories_summary = []
    for cid, desc in CANONICAL_CATEGORIES:
        cnt = cat_counts[cid]
        succ = cat_success[cid]
        fail = cat_fail[cid]
        denom = succ + fail
        categories_summary.append(
            {
                "category_id": cid,
                "description": desc,
                "atomic_command_count": cnt,
                "success_count": succ,
                "failure_count": fail,
                "success_rate": round(succ / denom, 3) if denom else None,
            }
        )

    relationships = mine_relationships(all_events)

    quarantine_report = []
    for spec in QUARANTINE_SPECS:
        qid = spec["id"]
        qt = quarantine.get(qid, QuarantineTracker())
        quarantine_report.append(
            {
                "pattern_id": qid,
                "occurrences": qt.occurrences,
                "session_frequency": len(qt.sessions),
                "failure_count": qt.failure_count,
                "failure_cause": spec["cause"],
                "gate0_cwe_rule": spec["rule"],
                "canonical_friend_replacement": spec["replacement"],
                "sample_contexts": qt.samples,
            }
        )

    payload: dict[str, Any] = {
        "generated_at": datetime.now(UTC).isoformat(),
        "totals": {
            "total_sessions_scanned": (
                transcript_summary["transcript_sessions_scanned"] + tmp_summary["tmp_files_scanned"]
            ),
            "brain_transcript_sessions": transcript_summary["transcript_sessions_scanned"],
            "tmp_chat_sessions": tmp_summary["tmp_files_scanned"],
            "total_tool_calls_all_types": (
                transcript_summary["transcript_total_tool_calls"] + tmp_summary["tmp_total_tool_calls"]
            ),
            "transcript_tool_calls": transcript_summary["transcript_total_tool_calls"],
            "tmp_tool_calls": tmp_summary["tmp_total_tool_calls"],
            "total_atomic_command_events": len(all_events),
            "unique_canonical_commands": relationships["unique_canonical_commands"],
            "recurring_canonical_commands": relationships["recurring_commands_total"],
            "recurring_commands_exported": relationships["recurring_commands_exported"],
            "recurring_coverage_ratio": relationships["recurring_coverage_ratio"],
            "total_events_recurring_coverage_ratio": relationships[
                "total_events_recurring_coverage_ratio"
            ],
            "quarantine_patterns_defined": len(quarantine_report),
            "quarantine_patterns_observed": sum(1 for q in quarantine_report if q["occurrences"] > 0),
        },
        "transcript_summary": transcript_summary,
        "tmp_summary": tmp_summary,
        "tool_call_distributions": {
            "transcript_top_tools": dict(tc_counts.most_common(30)),
            "tmp_top_tools": dict(tmp_tool_counts.most_common(30)),
        },
        "categories": categories_summary,
        "relationships": relationships,
        "quarantine_patterns": quarantine_report,
        "scratch_archetypes": scratch_stats,
        "static_entrypoints": static_entrypoints,
    }

    scrubbed = scrub_recursive(payload)
    json_text = json.dumps(scrubbed, ensure_ascii=False, indent=2)
    leaks = self_audit_json(json_text)
    if leaks:
        raise RuntimeError(f"Secret/PII self-audit failed! Leaks detected: {leaks}")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json_text + "\n", encoding="utf-8")
    return scrubbed


def main() -> int:
    parser = argparse.ArgumentParser(description="Mine editorial_corpus/TQR session logs and CLI entrypoints.")
    parser.add_argument("--brain-dir", type=Path, default=BRAIN_DIR)
    parser.add_argument("--tmp-dir", type=Path, default=TMP_DIR)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    result = build_report(brain_dir=args.brain_dir, tmp_dir=args.tmp_dir, output_path=args.output)
    totals = result["totals"]
    print(
        f"Mined {totals['total_sessions_scanned']} sessions | "
        f"{totals['total_tool_calls_all_types']} tool calls | "
        f"{totals['unique_canonical_commands']} canonical commands | "
        f"{totals['quarantine_patterns_observed']}/{totals['quarantine_patterns_defined']} quarantine patterns observed"
    )
    print(f"Saved clean JSON to {args.output} (self-audit: 0 leaks)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
