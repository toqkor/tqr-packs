"""Defense-in-Depth Security Scanner for TQR.

Implements canonical invariants across 4 Security Planes:
- Plane I (INV-01..INV-16): Core Guardrails
- Plane II (INV-17..INV-26): Python & AppSec Hardening
- Plane III (INV-27..INV-31): DevSecOps, Supply-Chain & Agentic Guards
- Plane IV: Media & Config Isolation
"""

from __future__ import annotations

import ast
import hashlib
import json
import os
import re
import subprocess
import tempfile
from collections.abc import Collection, Iterator
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

MAX_HOOK_CHARS = 8000

# Dynamically constructed secret patterns to avoid static self-matches.
_SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("AWS_ACCESS_KEY", re.compile(r"\bAK" + r"IA[0-9A-Z]{16}\b")),
    ("GITHUB_PAT", re.compile(r"\bgh" + r"[pousr]_[A-Za-z0-9_]{20,}\b")),
    ("OPENAI_KEY", re.compile(r"\bsk-" + r"[A-Za-z0-9_-]{20,}\b")),
    ("PRIVATE_KEY_HEADER", re.compile(r"-----BEGIN " + r"(?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
)


def redact_sensitive_text(text: str) -> str:
    """Redact common API tokens and private key headers from diagnostic strings."""
    redacted = text
    for label, pat in _SECRET_PATTERNS:
        redacted = pat.sub(f"[REDACTED:{label}]", redacted)
    return redacted


def check_gate_0_secrets(text: str) -> tuple[bool, str]:
    """Check whether text contains hardcoded secret or private-key patterns."""
    for label, pat in _SECRET_PATTERNS:
        if pat.search(text):
            return True, f"RULE_07_PII_SECRETS: detected {label}"
    return False, ""


def enforce_hook_budget(body: str, max_chars: int = MAX_HOOK_CHARS) -> tuple[str, bool]:
    """Truncate text cleanly to <= max_chars."""
    if len(body) <= max_chars:
        return body, False
    suffix = "\n...[TRUNCATED]"
    return body[: max_chars - len(suffix)] + suffix, True


BARE_METHOD_ATTRS: frozenset[str] = frozenset(
    {
        "json",
        "text",
        "items",
        "keys",
        "values",
        "strip",
        "lstrip",
        "rstrip",
        "lower",
        "upper",
        "title",
        "splitlines",
        "split",
        "read",
        "readline",
        "readlines",
        "close",
        "commit",
        "rollback",
        "save",
        "flush",
        "purge",
        "clear",
        "copy",
        "sort",
        "reverse",
        "pop",
        "extract",
        "get_text",
        "isoformat",
        "today",
        "utcnow",
        "getcwd",
        "unlink",
        "rmdir",
        "mkdir",
        "resolve",
        "expanduser",
        "absolute",
        "is_dir",
        "is_file",
        "stat",
        "raise_for_status",
        "getcode",
        "add_paragraph",
        "add_page_break",
    }
)

_HTTP_MODULES: frozenset[str] = frozenset({"requests", "httpx"})
_HTTP_METHODS: frozenset[str] = frozenset(
    {"get", "post", "put", "patch", "delete", "head", "options", "request"}
)
_SUBPROCESS_FUNCS: frozenset[str] = frozenset(
    {"run", "Popen", "call", "check_call", "check_output", "getoutput", "getstatusoutput"}
)
_SUBPROCESS_TIMEOUT_FUNCS: frozenset[str] = frozenset({"run", "call", "check_call", "check_output"})
_SQL_METHODS: frozenset[str] = frozenset({"execute", "executemany", "executescript"})
_SQL_KEYWORDS_RE = re.compile(
    r"\b(?:SELECT|INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|REPLACE|UNION)\b",
    re.IGNORECASE,
)

_SECRET_VAR_NAMES: frozenset[str] = frozenset(
    {
        "password",
        "passwd",
        "secret",
        "api_key",
        "apikey",
        "token",
        "bot_password",
        "private_key",
        "access_key",
        "secret_key",
        "auth_token",
    }
)
_PLACEHOLDER_SECRETS: frozenset[str] = frozenset(
    {
        "",
        "changeme",
        "change_me",
        "redacted",
        "dummy",
        "test",
        "example",
        "placeholder",
        "none",
        "null",
    }
)
_TIMING_SENSITIVE_NAMES: tuple[str, ...] = (
    "signature",
    "hmac",
    "digest",
    "api_key",
    "secret",
    "auth_token",
    "csrf_token",
    "password_hash",
    "expected_hash",
    "webhook_sig",
    "secret_token",
)
_AUTH_ASSERT_TOKENS: tuple[str, ...] = (
    "auth",
    "admin",
    "role",
    "perm",
    "token",
    "is_authenticated",
    "verify",
    "allow",
    "csrf",
)
_PATH_GUARD_NAMES: frozenset[str] = frozenset({"resolve_safe_path", "is_relative_to", "commonpath"})
_ARCHIVE_EXTRACT_METHODS: frozenset[str] = frozenset({"extractall", "extract"})

_LOCALHOST_RE = re.compile(
    r"(?:https?://(?:localhost|127\.0\.0\.1|0\.0\.0\.0)\b"
    r"|\b(?:192\.168\.\d{1,3}\.\d{1,3}|10\.\d{1,3}\.\d{1,3}\.\d{1,3}"
    r"|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b"
    r"|:(?:8080|8888|8765)\b)"
)
_WIKI_SUBPATH_RE = re.compile(r"href\s*=\s*[\"']/wiki/")
_SERVER_MUTATION_RE = re.compile(
    r"(?:paramiko\.|fabric\.|ssh\s+[^\n]*prod-host"
    r"|(?:ssh|scp|rsync)\s+[^\n]*(?:rm\s|mv\s|systemctl|nginx|php-fpm|mysql\s|LocalSettings\.php)"
    r"|(?:sudo\s+[^\n]*(?:systemctl|nginx|php-fpm|rm\s+-rf|mv\s+[^\n]*var/www)))"
)
_DOM_XSS_SINKS_RE = re.compile(
    r"(?:\.innerHTML\s*=|\.outerHTML\s*=|document\.write(?:ln)?\s*\("
    r"|\.insertAdjacentHTML\s*\(|\$\([^)]+\)\.html\s*\(\s*[^)\s])"
)
_DOM_SANITIZERS: tuple[str, ...] = (
    "escapeHtml",
    "DOMPurify.sanitize",
    "sanitizeHtml",
    "mw.html.escape",
)
_SSRF_METADATA_RE = re.compile(
    r"(?:169\.254\.169\.254|metadata\.google\.internal|100\.100\.100\.200)"
)
_TROJAN_BIDI_RE = re.compile(
    r"[\u202A-\u202E\u2066-\u2069\u061C\U000E0001-\U000E007F\U000E0100-\U000E01EF]"
)
_MULTI_SVS_RE = re.compile(r"[\uFE00-\uFE0F]{2,}")
_ZERO_WIDTH_CODE_RE = re.compile(r"\u200B|[\u200B\u200C\uFEFF]{2,}")
_AMP_TEMPLATE_RE = re.compile(
    r"&(?!(?:amp|lt|gt|quot|nbsp|mdash|ndash|apos|copy|reg|#\d+|#x[0-9a-fA-F]+);)"
)
_PHP_ECHO_SUPERGLOBAL_RE = re.compile(
    r"(?:echo|print|<\?=)\s*[^;]*\$_(?:GET|POST|REQUEST|COOKIE)\b"
)
_PHP_DANGEROUS_SINK_RE = re.compile(
    r"\b(?:exec|shell_exec|system|passthru|proc_open|unserialize)\s*\(\s*\$"
)
_PHP_FILE_INCLUDE_RE = re.compile(
    r"\b(?:file_get_contents|include|require|include_once|require_once)\s*\(?[^;]*\$_(?:GET|POST|REQUEST)"
)
_SH_LXD_TEST_RE = re.compile(r"(?:test|\[\s+)\s*-e\s+[^\]]*lxd")
_SH_RM_RF_UNCHECKED_RE = re.compile(
    r"\brm\s+-rf\s+\"?\$\{?[A-Za-z_][A-Za-z0-9_]*\}?/?\"?"
)
_SH_CURL_PIPE_SH_RE = re.compile(r"(?:curl|wget)[^\n]*\|\s*(?:bash|sh|zsh)\b")
_SH_INSECURE_TLS_RE = re.compile(
    r"\b(?:curl|wget)\b[^\n]*(?:\s-k\b|--insecure\b|--no-check-certificate\b)"
)
_SH_HARDCODED_TMP_RE = re.compile(r">\s*/tmp/[A-Za-z0-9_.-]+")
_DOCKER_NON_ROOT_USER_RE = re.compile(r"(?m)^\s*USER\s+(?!root\b|0\b)\S+")
_CI_MUTABLE_PIN_RE = re.compile(
    r"(?:uses:\s*[^\s#]+@(?:main|master|develop|latest)\b|rev:\s*['\"]?(?:main|master|HEAD|latest)['\"]?\b)"
)
_CONTAINER_PRIVILEGED_RE = re.compile(
    r"(?:privileged:\s*true|--privileged|/var/run/docker\.sock|network_mode:\s*host)"
)
_MCP_INSECURE_URL_RE = re.compile(r'"url"\s*:\s*"http://(?!localhost|127\.0\.0\.1)')
_PY_HARDCODED_TMP_OPEN_RE = re.compile(r"\bopen\s*\(\s*[\"']/tmp/")
_SAFE_XML_IMPORTS: frozenset[str] = frozenset(
    {"xml.etree.ElementTree", "xml.dom.minidom", "xml.dom.pulldom", "xml.sax"}
)

_WEBROOT_BACKUP_SUFFIXES: tuple[str, ...] = (
    ".bak",
    ".old",
    ".orig",
    ".tmp",
    ".swp",
    ".sql",
    ".sql.gz",
    ".tar.gz",
    ".backup",
    ".phar",
    ".zip",
    ".sqlite",
)
_WEBROOT_AI_EXACT: frozenset[str] = frozenset(
    {"AGENTS.md", "CLAUDE.md", "GEMINI.md", ".cursorrules", ".env"}
)
_WEBROOT_AI_DIRS: frozenset[str] = frozenset({".ai", ".agents", ".git", ".history"})
_WEBROOT_CORE_SKIP_DIRS: frozenset[str] = frozenset(
    {
        "vendor",
        "node_modules",
        "images",
        "resources",
        "extensions",
        "docs",
        "includes",
        "languages",
        "maintenance",
        "mw-config",
        "serialized",
        "cache",
        "tests",
    }
)
_MEDIAWIKI_CORE_PHP: frozenset[str] = frozenset(
    {
        "api.php",
        "autoload.php",
        "img_auth.php",
        "index.php",
        "load.php",
        "opensearch_desc.php",
        "rest.php",
        "thumb.php",
        "thumb_handler.php",
    }
)

_DEFAULT_EXCLUDE_DIRS: frozenset[str] = frozenset(
    {
        ".git",
        "__pycache__",
        ".mypy_cache",
        ".pytest_cache",
        ".ruff_cache",
        "node_modules",
        ".venv",
        "venv",
        "archive",
        "backups",
        "scratch",
        "dist",
        "build",
        ".tox",
        ".nox",
        ".eggs",
        "site-packages",
        "htmlcov",
        ".next",
        ".nuxt",
        "target",
    }
)
_SELF_SKIP_SUFFIXES: tuple[str, ...] = (
    "tqr_battery_gate0_security/did_scanner.py",
    "tqr_battery_gate0_security/plugin.py",
)
VALID_PROFILES: list[str] = ["auto", "generic", "all"]
_REGISTERED_PROFILES: dict[str, dict[str, Any]] = {}
_GENERIC_WEBROOT_NAMES: frozenset[str] = frozenset({"public", "public_html", "htdocs", "webroot"})
_WEBROOT_CANDIDATE_SUBDIRS: tuple[str, ...] = (
    "public",
    "public_html",
    "htdocs",
    "webroot",
    "www/html",
    "site/public",
)
_WEBROOT_MARKER_FILES: tuple[str, ...] = ("index.html", "index.php", ".htaccess")

_CODE_EXTS: frozenset[str] = frozenset(
    {
        ".py",
        ".js",
        ".mjs",
        ".ts",
        ".php",
        ".html",
        ".htm",
        ".css",
        ".wiki",
        ".wikitext",
        ".sh",
        ".bash",
        ".yml",
        ".yaml",
        ".json",
        ".toml",
        ".webp",
    }
)


@dataclass(frozen=True, slots=True)
class InvariantSpec:
    """Declarative specification for one Defense-in-Depth security invariant."""

    inv_id: str
    plane: int
    plane_name: str
    rule_id: str
    severity: str
    title: str
    cwe: str
    description: str
    auto_fixable: bool = False
    scope: str = "generic"


_P1 = "Plane I: Core Guardrails"
_P2 = "Plane II: Python & AppSec"
_P3 = "Plane III: DevSecOps & Agentic"

INVARIANT_REGISTRY: tuple[InvariantSpec, ...] = (
    InvariantSpec(
        "INV-01",
        1,
        _P1,
        "RULE_13_NO_LOCALHOST",
        "HIGH",
        "Zero Localhost & Private IP Leaks",
        "Gate 0 Rule 13 / CWE-200",
        "Block localhost, loopback, RFC 1918/6890 IPs, and dev ports in public outputs.",
    ),
    InvariantSpec(
        "INV-03",
        1,
        _P1,
        "CWE_78_SHELL_INJECTION",
        "HIGH",
        "Zero Shell Injection (shell=True / os.system)",
        "CWE-78 / Gate 0 Rule 15",
        "Block subprocess shell=True, os.system, os.popen, and shell-based spawn calls.",
    ),
    InvariantSpec(
        "INV-04",
        1,
        _P1,
        "CWE_400_MISSING_TIMEOUT",
        "MEDIUM",
        "Explicit Network & Subprocess Timeouts",
        "CWE-400 / Gate 0 Rule 16",
        "Require explicit bounded timeouts on HTTP client calls and subprocess runs.",
    ),
    InvariantSpec(
        "INV-05",
        1,
        _P1,
        "RULE_11_REALISTIC_HEADERS",
        "MEDIUM",
        "Realistic Browser HTTP Headers",
        "Gate 0 Rule 11",
        "Require realistic User-Agent / Accept headers on outbound web requests.",
    ),
    InvariantSpec(
        "INV-06",
        1,
        _P1,
        "CWE_79_DOM_XSS",
        "HIGH",
        "Context-Aware DOM XSS Sanitization",
        "CWE-79 / Gate 0 Rule 17",
        "Block unsafe innerHTML/document.write DOM sinks without sanitization.",
    ),
    InvariantSpec(
        "INV-07",
        1,
        _P1,
        "RULE_12_SERVER_TOUCH",
        "CRITICAL",
        "Zero Direct Remote Server Mutation",
        "Gate 0 Rule 12",
        "Block SSH/sudo/paramiko mutations targeting production servers directly.",
    ),
    InvariantSpec(
        "INV-08",
        1,
        _P1,
        "RULE_07_SECRET_LEAK",
        "CRITICAL",
        "Zero PII, Bot Passwords & Secret Leakage",
        "CWE-798 / Gate 0 Rule 7",
        "Block hardcoded credentials, API/PAT keys, and private keys.",
    ),
    InvariantSpec(
        "INV-10",
        1,
        _P1,
        "CWE_22_PATH_TRAVERSAL",
        "HIGH",
        "Path Traversal Boundary Defense",
        "CWE-22 / OWASP A01",
        "Block unvalidated ../ traversal and untrusted request paths into file sinks.",
    ),
    InvariantSpec(
        "INV-11",
        1,
        _P1,
        "RULE_18_WEBROOT_EXPOSURE",
        "CRITICAL",
        "Zero Web-Exposed Backups & AI Configs",
        "CWE-552 / CWE-200 / Rule 18",
        "Block .bak/.sql/.old/.env/.git and AGENTS.md/CLAUDE.md/GEMINI.md in web roots.",
    ),
    InvariantSpec(
        "INV-12",
        1,
        _P1,
        "OWASP_PHP_ENDPOINT_HARDENING",
        "HIGH",
        "PHP Endpoint Hardening",
        "CWE-78 / CWE-79 / PHP AppSec",
        "Block unsanitized superglobal output, shell exec, and unserialize in PHP.",
    ),
    InvariantSpec(
        "INV-13",
        1,
        _P1,
        "CWE_611_UNSAFE_XML",
        "MEDIUM",
        "XXE Defense (defusedxml Required)",
        "CWE-611 / OWASP A05",
        "Require defusedxml or entity-disabled parsers instead of stdlib XML.",
    ),
    InvariantSpec(
        "INV-14",
        1,
        _P1,
        "CWE_22_ARCHIVE_SLIP",
        "HIGH",
        "Tar-Slip & Zip-Slip Extraction Defense",
        "CWE-22 / PEP 706",
        "Require filter='data' or path-containment guards for tarfile/zipfile extraction.",
    ),
    InvariantSpec(
        "INV-15",
        1,
        _P1,
        "EXP_040_JS_SYNTAX",
        "HIGH",
        "JavaScript Runtime Syntax Gate",
        "EXP-040 / Syntax Integrity",
        "Validate JS/MJS syntax using node --check when available.",
    ),
    InvariantSpec(
        "INV-16",
        1,
        _P1,
        "EXP_040_AST_CALL_INTEGRITY",
        "HIGH",
        "Python AST Call & Parentheses Integrity (B018)",
        "EXP-040 / Ruff B018",
        "Block uncalled method attributes (e.g. resp.json without ()) and syntax failures.",
    ),
    InvariantSpec(
        "INV-17",
        2,
        _P2,
        "CWE_89_SQL_INJECTION",
        "HIGH",
        "SQL Injection Defense (Strict Parameterization)",
        "CWE-89 / OWASP A03",
        "Block f-strings, %, .format(), and + concatenation in SQL execute/text calls.",
    ),
    InvariantSpec(
        "INV-18",
        2,
        _P2,
        "CWE_502_UNSAFE_DESERIALIZATION",
        "HIGH",
        "Safe Deserialization (Zero pickle / yaml.load)",
        "CWE-502 / OWASP A08",
        "Block pickle, marshal, shelve, unhardened yaml.load, and torch.load.",
    ),
    InvariantSpec(
        "INV-19",
        2,
        _P2,
        "CWE_94_DYNAMIC_CODE_EXEC",
        "HIGH",
        "Zero Dynamic Code Execution & Unsafe Jinja2",
        "CWE-94 / CWE-79",
        "Block dynamic eval/exec builtins and Jinja2 environments lacking autoescape.",
    ),
    InvariantSpec(
        "INV-20",
        2,
        _P2,
        "CWE_295_TLS_VERIFICATION_DISABLED",
        "HIGH",
        "TLS Certificate Verification Enforced",
        "CWE-295 / OWASP A02",
        "Block verify=False, CERT_NONE, unverified SSL contexts, and curl -k/--insecure.",
    ),
    InvariantSpec(
        "INV-21",
        2,
        _P2,
        "CWE_327_WEAK_CRYPTO_AND_RNG",
        "MEDIUM",
        "Strong Cryptography & CSPRNG",
        "CWE-327 / CWE-338",
        "Flag md5/sha1 without usedforsecurity=False and random.* for secrets.",
    ),
    InvariantSpec(
        "INV-22",
        2,
        _P2,
        "CWE_208_TIMING_UNSAFE_COMPARE",
        "MEDIUM",
        "Constant-Time Secret Comparison",
        "CWE-208 / Timing Attack",
        "Require hmac.compare_digest instead of == / != on signatures, digests, and tokens.",
    ),
    InvariantSpec(
        "INV-23",
        2,
        _P2,
        "CWE_377_INSECURE_TEMPFILE",
        "MEDIUM",
        "Secure Temporary Files (Zero mktemp / /tmp)",
        "CWE-377",
        "Block tempfile.mktemp and predictable hardcoded /tmp file writes.",
    ),
    InvariantSpec(
        "INV-24",
        2,
        _P2,
        "OWASP_A10_ASSERT_AUTH_AND_BARE_EXCEPT",
        "HIGH",
        "Zero Auth Asserts & Silent Fail-Open Excepts",
        "CWE-617 / CWE-396 / OWASP A10",
        "Block assert on auth/security checks and bare/silent fail-open except: pass.",
    ),
    InvariantSpec(
        "INV-25",
        2,
        _P2,
        "CWE_918_SSRF_AND_DEBUG_EXPOSURE",
        "HIGH",
        "SSRF Protection & Zero Production Debug Exposure",
        "CWE-918 / CWE-215",
        "Block cloud metadata IPs, unvalidated request URLs in HTTP sinks, and debug=True.",
    ),
    InvariantSpec(
        "INV-26",
        2,
        _P2,
        "CWE_1333_TROJAN_SOURCE_BIDI_UNICODE",
        "CRITICAL",
        "Trojan Source BiDi & Invisible Unicode Defense",
        "CWE-94 / Trojan Source",
        "Block BiDi overrides, variation selector chains, and zero-width codepoints.",
        auto_fixable=True,
    ),
    InvariantSpec(
        "INV-27",
        3,
        _P3,
        "SUPPLY_CHAIN_MUTABLE_PINS",
        "HIGH",
        "Supply-Chain Pinning & Curl-Pipe-Bash Defense",
        "CWE-829 / OWASP A08",
        "Block @main/@master mutable CI/pre-commit pins and curl|bash.",
    ),
    InvariantSpec(
        "INV-28",
        3,
        _P3,
        "CONTAINER_SANDBOX_HARDENING",
        "HIGH",
        "Container & Docker Sandbox Hardening",
        "CWE-250 / Container Breakout",
        "Block privileged containers, docker.sock mounts, host networking, and root USER.",
    ),
    InvariantSpec(
        "INV-29",
        3,
        _P3,
        "SHELL_SCRIPT_SAFETY",
        "HIGH",
        "Shell Script Strict Mode & LXD Symlink Guard",
        "CWE-59 / Shell AppSec",
        "Block unsafe -e LXD checks (prefer -S/-L), unguarded rm -rf $VAR, and missing set -e.",
    ),
    InvariantSpec(
        "INV-30",
        3,
        _P3,
        "MCP_AND_AGENT_TRIFECTA_GUARD",
        "CRITICAL",
        "Agentic Lethal Trifecta & Prompt Injection Guard",
        "OWASP LLM01 / LLM06",
        "Block prompt injection payloads, unencrypted HTTP MCP URLs, and unquarantined sinks.",
    ),
    InvariantSpec(
        "INV-31",
        3,
        _P3,
        "RULE_21_HOOK_TRUNCATION_CEILING",
        "HIGH",
        "Agent Hook 8,000-Char Output Ceiling",
        "Gate 0 Rule 21",
        "Require enforce_hook_budget or 8000-char cap on agent hook stdout emitters.",
    ),
)

_REGISTRY_BY_RULE: dict[str, InvariantSpec] = {spec.rule_id: spec for spec in INVARIANT_REGISTRY}
_REGISTRY_BY_ID: dict[str, InvariantSpec] = {spec.inv_id: spec for spec in INVARIANT_REGISTRY}


def register_security_profile(
    profile_id: str,
    *,
    invariants: list[InvariantSpec] | tuple[InvariantSpec, ...] = (),
    detector: Any = None,
    target_discoverer: Any = None,
) -> None:
    """Register an external security profile dynamically."""
    pid = str(profile_id).strip().lower()
    if not pid:
        return
    if pid not in VALID_PROFILES:
        VALID_PROFILES.insert(-1, pid)
    _REGISTERED_PROFILES[pid] = {
        "invariants": list(invariants),
        "detector": detector,
        "target_discoverer": target_discoverer,
    }
    for spec in invariants:
        _REGISTRY_BY_RULE[spec.rule_id] = spec
        _REGISTRY_BY_ID[spec.inv_id] = spec


def get_valid_profiles() -> tuple[str, ...]:
    """Return tuple of registered scan profile identifiers."""
    return tuple(VALID_PROFILES)


@dataclass(frozen=True, slots=True)
class SecurityFinding:
    """Single finding emitted by the Defense-in-Depth scanner."""

    inv_id: str
    file_path: str
    line_num: int
    rule_id: str
    severity: str
    title: str
    message: str
    cwe: str
    snippet: str = ""
    auto_fixable: bool = False

    def __iter__(self) -> Iterator[Any]:
        """Yield legacy 5-tuple (file_path, line_num, rule_id, severity, message)."""
        yield self.file_path
        yield self.line_num
        yield self.rule_id
        yield self.severity
        yield self.message

    def to_dict(self) -> dict[str, Any]:
        """Serialize finding as a redacted dictionary."""
        data = asdict(self)
        data["message"] = redact_sensitive_text(self.message)
        data["snippet"] = redact_sensitive_text(self.snippet)
        return data


def _dotted_name(node: ast.AST) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        prefix = _dotted_name(node.value)
        return f"{prefix}.{node.attr}" if prefix else node.attr
    return ""


def _kwarg_value(call: ast.Call, name: str) -> ast.AST | None:
    for kw in call.keywords:
        if kw.arg == name:
            return kw.value
    return None


def _is_const_bool(node: ast.AST | None, expected: bool) -> bool:
    return isinstance(node, ast.Constant) and node.value is expected


def _is_const_none(node: ast.AST | None) -> bool:
    return isinstance(node, ast.Constant) and node.value is None


def _line_at(lines: list[str], line_num: int) -> str:
    if 1 <= line_num <= len(lines):
        return lines[line_num - 1].strip()[:140]
    return ""


def _is_line_suppressed(line: str, inv_id: str, rule_id: str) -> bool:
    if "security-gate: ignore" in line:
        return True
    if "# noqa:" in line or "# noqa " in line:
        return rule_id in line or inv_id in line
    return False


def _file_has_ignore_header(lines: list[str]) -> bool:
    return any("security-gate: ignore-file" in line for line in lines[:5])


def _is_self_scanner_path(file_path: str) -> bool:
    norm = file_path.replace("\\", "/")
    return any(norm.endswith(suffix) for suffix in _SELF_SKIP_SUFFIXES)


def _make_finding(
    rule_id: str,
    file_path: str,
    line_num: int,
    message: str,
    snippet: str = "",
    *,
    severity_override: str | None = None,
) -> SecurityFinding:
    spec = _REGISTRY_BY_RULE[rule_id]
    return SecurityFinding(
        inv_id=spec.inv_id,
        file_path=file_path,
        line_num=line_num,
        rule_id=spec.rule_id,
        severity=severity_override or spec.severity,
        title=spec.title,
        message=redact_sensitive_text(message),
        cwe=spec.cwe,
        snippet=redact_sensitive_text(snippet),
        auto_fixable=spec.auto_fixable,
    )


def _node_contains_untrusted_req(node: ast.AST) -> bool:
    for sub in ast.walk(node):
        if isinstance(sub, ast.Attribute):
            owner = _dotted_name(sub.value).lower()
            if owner in {"request", "req"} and sub.attr in {
                "args",
                "form",
                "json",
                "GET",
                "POST",
                "query_params",
                "values",
                "data",
            }:
                return True
        elif isinstance(sub, ast.Name) and sub.id.lower() in {
            "user_url",
            "user_path",
            "untrusted_path",
            "untrusted_url",
            "raw_user_path",
        }:
            return True
    return False


def _string_looks_like_sql(node: ast.AST) -> bool:
    for sub in ast.walk(node):
        if (
            isinstance(sub, ast.Constant)
            and isinstance(sub.value, str)
            and _SQL_KEYWORDS_RE.search(sub.value)
        ):
            return True
    return False


def _func_has_path_guard(func_node: ast.AST) -> bool:
    for sub in ast.walk(func_node):
        if isinstance(sub, ast.Call):
            tail = _dotted_name(sub.func).rsplit(".", maxsplit=1)[-1]
            if tail in _PATH_GUARD_NAMES:
                return True
    return False


def _arg_has_risky_traversal(arg: ast.AST) -> bool:
    if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
        return "../.." in arg.value or "..\\.." in arg.value
    if isinstance(arg, (ast.JoinedStr, ast.BinOp)):
        for sub in ast.walk(arg):
            if (
                isinstance(sub, ast.Constant)
                and isinstance(sub.value, str)
                and ("../" in sub.value or "..\\" in sub.value)
            ):
                return True
    return False


def _func_has_ssrf_guard(func_node: ast.AST) -> bool:
    dump = ast.dump(func_node)
    return any(
        guard in dump
        for guard in ("ip_address", "is_private", "ALLOWED_HOSTS", "allowlist", "sanitizeUrl")
    )


class _PythonSecurityVisitor(ast.NodeVisitor):
    """AST security analyzer with shallow, single-purpose checks."""

    def __init__(self, file_path: str, text: str, lines: list[str]) -> None:
        self.file_path = file_path
        self.text = text
        self.lines = lines
        self.is_test_file = "/tests/" in f"/{file_path}" or Path(file_path).name.startswith("test_")
        self.has_user_agent = "User-Agent" in text or "user-agent" in text.lower()
        self.scope_stack: list[ast.AST] = []
        self.findings: list[SecurityFinding] = []

    def _emit(
        self,
        rule_id: str,
        line_num: int,
        message: str,
        *,
        severity_override: str | None = None,
    ) -> None:
        spec = _REGISTRY_BY_RULE[rule_id]
        raw_line = _line_at(self.lines, line_num)
        if _is_line_suppressed(raw_line, spec.inv_id, rule_id):
            return
        self.findings.append(
            _make_finding(
                rule_id,
                self.file_path,
                line_num,
                message,
                snippet=raw_line,
                severity_override=severity_override,
            )
        )

    def _enclosing_scope(self) -> ast.AST:
        return self.scope_stack[-1] if self.scope_stack else ast.Module(body=[], type_ignores=[])

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self.scope_stack.append(node)
        self.generic_visit(node)
        self.scope_stack.pop()

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self.scope_stack.append(node)
        self.generic_visit(node)
        self.scope_stack.pop()

    def visit_Import(self, node: ast.Import) -> None:
        for alias in node.names:
            if alias.name in _SAFE_XML_IMPORTS or alias.name.startswith("xml.etree"):
                self._emit(
                    "CWE_611_UNSAFE_XML",
                    node.lineno,
                    f"Unsafe XML module '{alias.name}' imported; use 'defusedxml' instead.",
                )
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom) -> None:
        mod = node.module or ""
        if mod in _SAFE_XML_IMPORTS or mod.startswith("xml.etree"):
            self._emit(
                "CWE_611_UNSAFE_XML",
                node.lineno,
                f"Unsafe XML import from '{mod}'; use 'defusedxml' instead.",
            )
        self.generic_visit(node)

    def visit_Assert(self, node: ast.Assert) -> None:
        if not self.is_test_file:
            dump = ast.dump(node.test).lower()
            is_type_guard = isinstance(node.test, ast.Compare) and _is_const_none(
                node.test.comparators[0] if node.test.comparators else None
            )
            if not is_type_guard and any(tok in dump for tok in _AUTH_ASSERT_TOKENS):
                self._emit(
                    "OWASP_A10_ASSERT_AUTH_AND_BARE_EXCEPT",
                    node.lineno,
                    "Auth/security validation uses 'assert', which is stripped under python -O.",
                    severity_override="HIGH",
                )
        self.generic_visit(node)

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        if node.type is None and not self.is_test_file:
            self._emit(
                "OWASP_A10_ASSERT_AUTH_AND_BARE_EXCEPT",
                node.lineno,
                "Bare 'except:' catches SystemExit/KeyboardInterrupt; catch explicit errors.",
                severity_override="MEDIUM",
            )
        elif (
            not self.is_test_file
            and len(node.body) == 1
            and isinstance(node.body[0], ast.Pass)
            and isinstance(node.type, ast.Name)
            and node.type.id == "Exception"
        ):
            self._emit(
                "OWASP_A10_ASSERT_AUTH_AND_BARE_EXCEPT",
                node.lineno,
                "Silent fail-open 'except Exception: pass' swallows security/runtime failures.",
                severity_override="MEDIUM",
            )
        self.generic_visit(node)

    def visit_Expr(self, node: ast.Expr) -> None:
        if isinstance(node.value, ast.Attribute) and node.value.attr in BARE_METHOD_ATTRS:
            self._emit(
                "EXP_040_AST_CALL_INTEGRITY",
                node.lineno,
                f"Uncalled method attribute '.{node.value.attr}' (missing parentheses, B018).",
            )
        self.generic_visit(node)

    def visit_Compare(self, node: ast.Compare) -> None:
        if len(node.ops) == 1 and isinstance(node.ops[0], (ast.Eq, ast.NotEq)):
            left_name = _dotted_name(node.left).lower()
            right = node.comparators[0]
            right_name = _dotted_name(right).lower()
            is_trivial = isinstance(right, ast.Constant) and right.value in (
                None,
                "",
                True,
                False,
            )
            if not is_trivial and any(
                tok in left_name or tok in right_name for tok in _TIMING_SENSITIVE_NAMES
            ):
                self._emit(
                    "CWE_208_TIMING_UNSAFE_COMPARE",
                    node.lineno,
                    "Direct '=='/'!=' on sensitive digest/token; use hmac.compare_digest().",
                )
        self.generic_visit(node)

    def visit_Assign(self, node: ast.Assign) -> None:
        val = node.value
        for target in node.targets:
            tname = _dotted_name(target).lower().rsplit(".", maxsplit=1)[-1]
            if (
                tname in _SECRET_VAR_NAMES
                and isinstance(val, ast.Constant)
                and isinstance(val.value, str)
                and len(val.value) >= 8
                and val.value.strip().lower() not in _PLACEHOLDER_SECRETS
                and not val.value.startswith("[REDACTED")
                and not self.is_test_file
            ):
                self._emit(
                    "RULE_07_SECRET_LEAK",
                    node.lineno,
                    f"Hardcoded secret literal assigned to '{tname}'. Use env/vault.",
                )
            elif (
                tname == "debug"
                and isinstance(val, ast.Constant)
                and val.value is True
                and not self.is_test_file
            ):
                self._emit(
                    "CWE_918_SSRF_AND_DEBUG_EXPOSURE",
                    node.lineno,
                    "Production DEBUG=True assignment leaks stack traces and environment state.",
                )
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        dotted = _dotted_name(node.func)
        self._check_subprocess_call(node, dotted)
        self._check_http_call(node, dotted)
        self._check_sql_call(node, dotted)
        self._check_deser_and_exec_call(node, dotted)
        self._check_crypto_temp_path_call(node, dotted)
        self.generic_visit(node)

    def _check_subprocess_call(self, node: ast.Call, dotted: str) -> None:
        parts = dotted.split(".")
        is_sub = len(parts) == 2 and parts[0] == "subprocess" and parts[1] in _SUBPROCESS_FUNCS
        if dotted in {"os.system", "os.popen", "asyncio.create_subprocess_shell"}:
            self._emit(
                "CWE_78_SHELL_INJECTION",
                node.lineno,
                f"Dangerous shell execution via '{dotted}'. Use subprocess list args.",
            )
            return
        if not is_sub:
            return
        func_name = parts[1]
        if func_name in {"getoutput", "getstatusoutput"} or _is_const_bool(
            _kwarg_value(node, "shell"), True
        ):
            self._emit(
                "CWE_78_SHELL_INJECTION",
                node.lineno,
                f"Subprocess call '{dotted}' executes inside shell (shell=True).",
            )
        if func_name in _SUBPROCESS_TIMEOUT_FUNCS:
            t_node = _kwarg_value(node, "timeout")
            if t_node is None or _is_const_none(t_node):
                self._emit(
                    "CWE_400_MISSING_TIMEOUT",
                    node.lineno,
                    f"Subprocess call '{dotted}' lacks an explicit bounded timeout= argument.",
                )

    def _check_http_call(self, node: ast.Call, dotted: str) -> None:
        parts = dotted.split(".")
        is_req = len(parts) == 2 and parts[0] in _HTTP_MODULES and parts[1] in _HTTP_METHODS
        is_urlopen = dotted in {"urllib.request.urlopen", "urlopen"}
        if dotted.endswith(".run") and _is_const_bool(_kwarg_value(node, "debug"), True):
            self._emit(
                "CWE_918_SSRF_AND_DEBUG_EXPOSURE",
                node.lineno,
                "Web server started with debug=True enables interactive traceback exposure.",
            )
        if not (is_req or is_urlopen):
            return
        t_node = _kwarg_value(node, "timeout")
        if t_node is None or _is_const_none(t_node):
            self._emit(
                "CWE_400_MISSING_TIMEOUT",
                node.lineno,
                f"HTTP call '{dotted}' missing bounded timeout= argument (CWE-400).",
            )
        if is_req and _is_const_bool(_kwarg_value(node, "verify"), False):
            self._emit(
                "CWE_295_TLS_VERIFICATION_DISABLED",
                node.lineno,
                f"TLS verification disabled (verify=False) in '{dotted}'.",
            )
        if (
            is_req
            and _kwarg_value(node, "headers") is None
            and not self.has_user_agent
            and not self.is_test_file
        ):
            self._emit(
                "RULE_11_REALISTIC_HEADERS",
                node.lineno,
                f"HTTP call '{dotted}' omits realistic User-Agent/Accept headers.",
            )
        url_arg = node.args[0] if node.args else _kwarg_value(node, "url")
        if (
            url_arg is not None
            and _node_contains_untrusted_req(url_arg)
            and not _func_has_ssrf_guard(self._enclosing_scope())
        ):
            self._emit(
                "CWE_918_SSRF_AND_DEBUG_EXPOSURE",
                node.lineno,
                f"Untrusted URL passed to '{dotted}' without SSRF IP/allowlist validation.",
            )

    def _check_sql_call(self, node: ast.Call, dotted: str) -> None:
        tail = dotted.rsplit(".", maxsplit=1)[-1]
        if tail not in _SQL_METHODS and dotted not in {"sqlalchemy.text", "text"}:
            return
        if not node.args:
            return
        query_arg = node.args[0]
        is_dynamic = isinstance(query_arg, (ast.JoinedStr, ast.BinOp)) or (
            isinstance(query_arg, ast.Call)
            and isinstance(query_arg.func, ast.Attribute)
            and query_arg.func.attr == "format"
        )
        if is_dynamic and _string_looks_like_sql(query_arg):
            self._emit(
                "CWE_89_SQL_INJECTION",
                node.lineno,
                f"Dynamic SQL formatting passed to '{dotted}'; use bound parameters.",
            )

    def _check_deser_and_exec_call(self, node: ast.Call, dotted: str) -> None:
        if dotted in {
            "pickle.load",
            "pickle.loads",
            "cPickle.load",
            "cPickle.loads",
            "marshal.load",
            "marshal.loads",
            "dill.load",
            "dill.loads",
            "shelve.open",
            "jsonpickle.decode",
        }:
            self._emit(
                "CWE_502_UNSAFE_DESERIALIZATION",
                node.lineno,
                f"Unsafe deserialization call '{dotted}'; use json or safe structured formats.",
            )
        elif dotted == "yaml.load":
            loader = _dotted_name(_kwarg_value(node, "Loader") or ast.AST())
            if loader not in {"yaml.SafeLoader", "yaml.CSafeLoader", "SafeLoader"}:
                self._emit(
                    "CWE_502_UNSAFE_DESERIALIZATION",
                    node.lineno,
                    "Unsafe 'yaml.load()' without SafeLoader; use 'yaml.safe_load()'.",
                )
        elif dotted == "torch.load" and not _is_const_bool(
            _kwarg_value(node, "weights_only"), True
        ):
            self._emit(
                "CWE_502_UNSAFE_DESERIALIZATION",
                node.lineno,
                "Unsafe 'torch.load()' without weights_only=True enables pickle RCE.",
            )
        elif dotted in {"eval", "exec"}:
            self._emit(
                "CWE_94_DYNAMIC_CODE_EXEC",
                node.lineno,
                f"Dynamic Python code execution '{dotted}()' prohibited in production code.",
            )
        elif dotted in {"jinja2.Environment", "Environment"} and (
            _kwarg_value(node, "autoescape") is None
            or _is_const_bool(_kwarg_value(node, "autoescape"), False)
        ):
            self._emit(
                "CWE_94_DYNAMIC_CODE_EXEC",
                node.lineno,
                "Jinja2 Environment missing autoescape=True / select_autoescape().",
            )

    def _check_archive_extract_call(self, node: ast.Call, tail: str) -> None:
        recv_node = (
            node.func.value.func
            if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Call)
            else (node.func.value if isinstance(node.func, ast.Attribute) else None)
        )
        receiver = _dotted_name(recv_node).lower() if recv_node is not None else ""
        has_archive_import = any(
            imp in self.text
            for imp in ("import tarfile", "from tarfile", "import zipfile", "from zipfile")
        )
        is_archive_extract = tail == "extractall" or (
            tail == "extract" and has_archive_import and not receiver.endswith("extractor")
        )
        flt = _kwarg_value(node, "filter")
        has_safe_filter = isinstance(flt, ast.Constant) and flt.value in {"data", "tar"}
        if (
            is_archive_extract
            and not has_safe_filter
            and not _func_has_path_guard(self._enclosing_scope())
        ):
            self._emit(
                "CWE_22_ARCHIVE_SLIP",
                node.lineno,
                f"Archive '{tail}()' lacks filter='data' (PEP 706) or path boundary guard.",
            )

    def _check_path_traversal_call(self, node: ast.Call, dotted: str) -> None:
        has_risky = any(_arg_has_risky_traversal(a) for a in node.args) or any(
            _node_contains_untrusted_req(a) for a in node.args
        )
        if has_risky and not _func_has_path_guard(self._enclosing_scope()):
            self._emit(
                "CWE_22_PATH_TRAVERSAL",
                node.lineno,
                f"Potential path traversal in '{dotted}'; validate with resolve_safe_path().",
            )

    def _check_weak_rng_call(self, node: ast.Call, dotted: str) -> None:
        line_low = _line_at(self.lines, node.lineno).lower()
        if any(
            tok in line_low
            for tok in ("token", "secret", "password", "otp", "nonce", "csrf", "key")
        ):
            self._emit(
                "CWE_327_WEAK_CRYPTO_AND_RNG",
                node.lineno,
                f"Non-CSPRNG '{dotted}' used in security context; use 'secrets' module.",
            )

    def _check_crypto_temp_path_call(self, node: ast.Call, dotted: str) -> None:
        tail = dotted.rsplit(".", maxsplit=1)[-1]
        if dotted in {"hashlib.md5", "hashlib.sha1"} and not _is_const_bool(
            _kwarg_value(node, "usedforsecurity"), False
        ):
            self._emit(
                "CWE_327_WEAK_CRYPTO_AND_RNG",
                node.lineno,
                f"Weak hash '{dotted}' without usedforsecurity=False; use sha256+.",
            )
        elif dotted == "tempfile.mktemp":
            self._emit(
                "CWE_377_INSECURE_TEMPFILE",
                node.lineno,
                "Insecure 'tempfile.mktemp()' is vulnerable to symlink races; use NamedTemporaryFile.",
            )
        elif dotted in {"ssl._create_unverified_context"}:
            self._emit(
                "CWE_295_TLS_VERIFICATION_DISABLED",
                node.lineno,
                "Unverified SSL context disables TLS certificate verification.",
            )
        elif tail in _ARCHIVE_EXTRACT_METHODS and not self.is_test_file:
            self._check_archive_extract_call(node, tail)
        elif dotted in {"open", "os.path.join", "pathlib.Path", "Path"} and not self.is_test_file:
            self._check_path_traversal_call(node, dotted)
        elif dotted.startswith("random.") and dotted != "random.SystemRandom":
            self._check_weak_rng_call(node, dotted)


def _scan_unicode_trojan(file_path: str, lines: list[str]) -> list[SecurityFinding]:
    findings: list[SecurityFinding] = []
    for idx, line in enumerate(lines, start=1):
        if _is_line_suppressed(line, "INV-26", "CWE_1333_TROJAN_SOURCE_BIDI_UNICODE"):
            continue
        if _TROJAN_BIDI_RE.search(line) or _MULTI_SVS_RE.search(line):
            findings.append(
                _make_finding(
                    "CWE_1333_TROJAN_SOURCE_BIDI_UNICODE",
                    file_path,
                    idx,
                    "Trojan Source BiDi override or variation selector chain.",
                    snippet=repr(line[:100]),
                )
            )
        elif _ZERO_WIDTH_CODE_RE.search(line) and Path(file_path).suffix in {
            ".py",
            ".js",
            ".mjs",
            ".php",
            ".sh",
            ".yml",
            ".yaml",
            ".json",
        }:
            findings.append(
                _make_finding(
                    "CWE_1333_TROJAN_SOURCE_BIDI_UNICODE",
                    file_path,
                    idx,
                    "Invisible zero-width codepoint detected inside executable source/config.",
                    snippet=repr(line[:100]),
                )
            )
    return findings


def _scan_gate0_secrets(file_path: str, text: str, lines: list[str]) -> list[SecurityFinding]:
    findings: list[SecurityFinding] = []
    is_violation, msg = check_gate_0_secrets(text)
    if not is_violation:
        return findings
    for idx, line in enumerate(lines, start=1):
        if _is_line_suppressed(line, "INV-08", "RULE_07_SECRET_LEAK"):
            continue
        line_viol, _ = check_gate_0_secrets(line)
        if line_viol:
            findings.append(
                _make_finding(
                    "RULE_07_SECRET_LEAK",
                    file_path,
                    idx,
                    "Exposed credential, API token, or private key.",
                    snippet=line.strip()[:120],
                )
            )
    if not findings and "RULE_07_PII_SECRETS" in msg:
        findings.append(
            _make_finding(
                "RULE_07_SECRET_LEAK",
                file_path,
                1,
                "Multi-line secret / private key block detected by Gate 0.",
            )
        )
    return findings


def _split_top_level_plus(expr: str) -> list[str]:
    """Split a JS expression into top-level '+' operands respecting quotes, backticks, and parens."""
    parts: list[str] = []
    cur: list[str] = []
    depth = 0
    quote: str | None = None
    escaped = False
    i = 0
    while i < len(expr):
        ch = expr[i]
        if quote is not None:
            cur.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif quote == "`" and ch == "$" and i + 1 < len(expr) and expr[i + 1] == "{":
                cur.append("{")
                i += 2
                brace_depth = 1
                while i < len(expr) and brace_depth > 0:
                    c2 = expr[i]
                    cur.append(c2)
                    if c2 == "{":
                        brace_depth += 1
                    elif c2 == "}":
                        brace_depth -= 1
                    i += 1
                continue
            elif ch == quote:
                quote = None
            i += 1
            continue
        if ch in ("'", '"', "`"):
            quote = ch
            cur.append(ch)
        elif ch in ("(", "[", "{"):
            depth += 1
            cur.append(ch)
        elif ch in (")", "]", "}"):
            depth = max(0, depth - 1)
            cur.append(ch)
        elif ch == "+" and depth == 0:
            parts.append("".join(cur).strip())
            cur = []
        else:
            cur.append(ch)
        i += 1
    tail = "".join(cur).strip()
    if tail or not parts:
        parts.append(tail)
    return parts


def _is_wrapped_by_sanitizer(operand: str) -> bool:
    for san in _DOM_SANITIZERS:
        prefix = f"{san}("
        if operand.startswith(prefix) and operand.endswith(")"):
            # Verify outer parens stay balanced across the entire operand
            depth = 0
            closed_early = False
            for idx, ch in enumerate(operand[len(san) :]):
                if ch == "(":
                    depth += 1
                elif ch == ")":
                    depth -= 1
                    if depth == 0 and idx < len(operand) - len(san) - 1:
                        closed_early = True
                        break
            if not closed_early and depth == 0:
                return True
    return False


def _is_safe_js_operand(operand: str, preceding: str) -> bool:
    op = operand.strip()
    if not op:
        return True
    while op.startswith("(") and op.endswith(")"):
        op = op[1:-1].strip()
    if _is_wrapped_by_sanitizer(op):
        return True
    if (op.startswith("'") and op.endswith("'")) or (op.startswith('"') and op.endswith('"')):
        return True
    if op.startswith("`") and op.endswith("`"):
        interps = re.findall(r"\$\{([^}]+)\}", op)
        return all(_is_safe_js_operand(inner, preceding) for inner in interps)
    if re.fullmatch(r"\d+", op) or re.fullmatch(r"[A-Za-z_][A-Za-z0-9_.]*\.(?:length|size)", op):
        return True
    if re.fullmatch(r"[A-Za-z0-9_$]*[Hh][Tt][Mm][Ll][A-Za-z0-9_$]*", op):
        # Accept pre-sanitized *Html identifier only when assigned via sanitizer in preceding context
        assign_m = re.search(rf"\b{re.escape(op)}\s*=\s*([^;\n]+)", preceding)
        if assign_m:
            rhs_prev = assign_m.group(1).strip()
            return all(_is_safe_js_operand(p, "") for p in _split_top_level_plus(rhs_prev))
    return False


def _is_safe_js_dom_sink(lines: list[str], idx: int) -> bool:
    window: list[str] = []
    for raw in lines[idx - 1 : min(idx + 35, len(lines))]:
        window.append(raw)
        if raw.rstrip().endswith(";"):
            break
    stmt = "\n".join(window)
    # Direct document.write(escapeHtml(...)) call without assignment
    if "=" not in stmt:
        m_call = re.search(r"document\.write(?:ln)?\s*\((.*)\)\s*;?\s*$", stmt, re.S)
        if not m_call:
            return False
        rhs = m_call.group(1).strip()
    else:
        rhs = stmt.split("=", 1)[1].strip()
        if rhs.endswith(";"):
            rhs = rhs[:-1].strip()
    if not rhs:
        return False
    preceding = "\n".join(lines[max(0, idx - 36) : idx - 1])
    operands = _split_top_level_plus(rhs)
    return bool(operands) and all(_is_safe_js_operand(op, preceding) for op in operands)


def _scan_js_content(
    file_path: str,
    lines: list[str],
    *,
    run_node: bool = False,
    actual_path: Path | None = None,
) -> list[SecurityFinding]:
    findings: list[SecurityFinding] = []
    for idx, line in enumerate(lines, start=1):
        stripped = line.lstrip()
        if stripped.startswith(("//", "<!--")):
            continue
        if (
            _DOM_XSS_SINKS_RE.search(line)
            and not _is_safe_js_dom_sink(lines, idx)
            and not _is_line_suppressed(line, "INV-06", "CWE_79_DOM_XSS")
        ):
            findings.append(
                _make_finding(
                    "CWE_79_DOM_XSS",
                    file_path,
                    idx,
                    "Unsanitized DOM sink (innerHTML/document.write); wrap with escapeHtml().",
                    snippet=line.strip()[:120],
                )
            )
        if _LOCALHOST_RE.search(line) and not _is_line_suppressed(
            line, "INV-01", "RULE_13_NO_LOCALHOST"
        ):
            findings.append(
                _make_finding(
                    "RULE_13_NO_LOCALHOST",
                    file_path,
                    idx,
                    "Localhost / private IP leaked in client script or markup.",
                    snippet=line.strip()[:120],
                )
            )
    if run_node and actual_path is not None and actual_path.suffix in {".js", ".mjs"}:
        try:
            res = subprocess.run(
                ["node", "--check", str(actual_path)],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                timeout=10.0,
                check=False,
            )
            if res.returncode not in (0, 127):
                detail = (res.stderr or res.stdout).strip().splitlines()[:2]
                findings.append(
                    _make_finding(
                        "EXP_040_JS_SYNTAX",
                        file_path,
                        1,
                        f"node --check syntax failure: {' | '.join(detail)}",
                    )
                )
        except (OSError, subprocess.TimeoutExpired):
            pass
    return findings


def _scan_php_content(file_path: str, text: str, lines: list[str]) -> list[SecurityFinding]:
    findings: list[SecurityFinding] = []
    basename = Path(file_path).name
    has_content_type = "Content-Type:" in text
    has_nosniff = "X-Content-Type-Options: nosniff" in text

    if has_content_type and not has_nosniff and basename not in _MEDIAWIKI_CORE_PHP:
        findings.append(
            _make_finding(
                "OWASP_PHP_ENDPOINT_HARDENING",
                file_path,
                1,
                "PHP endpoint sets Content-Type without 'X-Content-Type-Options: nosniff'.",
            )
        )

    for idx, line in enumerate(lines, start=1):
        if _is_line_suppressed(line, "INV-12", "OWASP_PHP_ENDPOINT_HARDENING"):
            continue
        if (
            _PHP_ECHO_SUPERGLOBAL_RE.search(line)
            and "htmlspecialchars" not in line
            and "json_encode" not in line
        ):
            findings.append(
                _make_finding(
                    "OWASP_PHP_ENDPOINT_HARDENING",
                    file_path,
                    idx,
                    "Direct unescaped PHP superglobal output (XSS risk); use htmlspecialchars().",
                    snippet=line.strip()[:120],
                )
            )
        if _PHP_DANGEROUS_SINK_RE.search(line):
            findings.append(
                _make_finding(
                    "OWASP_PHP_ENDPOINT_HARDENING",
                    file_path,
                    idx,
                    "Dangerous PHP command/deserialization sink on variable input.",
                    snippet=line.strip()[:120],
                )
            )
        if _PHP_FILE_INCLUDE_RE.search(line):
            findings.append(
                _make_finding(
                    "CWE_22_PATH_TRAVERSAL",
                    file_path,
                    idx,
                    "Unsanitized PHP superglobal passed to file include/read sink.",
                    snippet=line.strip()[:120],
                )
            )
        if "LIBXML_NOENT" in line:
            findings.append(
                _make_finding(
                    "CWE_611_UNSAFE_XML",
                    file_path,
                    idx,
                    "PHP LIBXML_NOENT enables XXE entity substitution.",
                    snippet=line.strip()[:120],
                )
            )
    return findings


def _scan_shell_content(file_path: str, text: str, lines: list[str]) -> list[SecurityFinding]:
    findings: list[SecurityFinding] = []
    has_strict = "set -e" in text
    if (
        lines
        and not has_strict
        and not _is_line_suppressed(lines[0], "INV-29", "SHELL_SCRIPT_SAFETY")
    ):
        findings.append(
            _make_finding(
                "SHELL_SCRIPT_SAFETY",
                file_path,
                1,
                "Shell script lacks 'set -euo pipefail' or 'set -e' strict error handling.",
                severity_override="MEDIUM",
            )
        )
    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if stripped.startswith("#"):
            continue
        if _SH_LXD_TEST_RE.search(line) and not _is_line_suppressed(
            line, "INV-29", "SHELL_SCRIPT_SAFETY"
        ):
            findings.append(
                _make_finding(
                    "SHELL_SCRIPT_SAFETY",
                    file_path,
                    idx,
                    "Unsafe 'test -e ...lxd' check; use '-S' / '-L' symlink-safe socket check.",
                    snippet=stripped[:120],
                    severity_override="MEDIUM",
                )
            )
        if _SH_RM_RF_UNCHECKED_RE.search(line) and ":?" not in line:
            findings.append(
                _make_finding(
                    "SHELL_SCRIPT_SAFETY",
                    file_path,
                    idx,
                    "Unchecked 'rm -rf $VAR' expansion without ':?' unset guard.",
                    snippet=stripped[:120],
                )
            )
        if _SH_CURL_PIPE_SH_RE.search(line):
            findings.append(
                _make_finding(
                    "SUPPLY_CHAIN_MUTABLE_PINS",
                    file_path,
                    idx,
                    "Unverified remote script execution ('curl/wget | bash').",
                    snippet=stripped[:120],
                )
            )
        if _SH_INSECURE_TLS_RE.search(line):
            findings.append(
                _make_finding(
                    "CWE_295_TLS_VERIFICATION_DISABLED",
                    file_path,
                    idx,
                    "Shell HTTP fetch disables TLS certificate verification.",
                    snippet=stripped[:120],
                )
            )
        if _SERVER_MUTATION_RE.search(line):
            findings.append(
                _make_finding(
                    "RULE_12_SERVER_TOUCH",
                    file_path,
                    idx,
                    "Direct remote production server mutation command detected.",
                    snippet=stripped[:120],
                )
            )
        if _SH_HARDCODED_TMP_RE.search(line) and "mktemp" not in text:
            findings.append(
                _make_finding(
                    "CWE_377_INSECURE_TEMPFILE",
                    file_path,
                    idx,
                    "Predictable hardcoded write to /tmp without mktemp.",
                    snippet=stripped[:120],
                )
            )
    return findings


def _scan_yaml_docker_json(file_path: str, text: str, lines: list[str]) -> list[SecurityFinding]:
    findings: list[SecurityFinding] = []
    name = Path(file_path).name
    is_mcp = "mcp" in file_path.lower() or "claude" in file_path.lower() or "hooks" in name
    has_non_root_user = bool(_DOCKER_NON_ROOT_USER_RE.search(text))

    if name.startswith("Dockerfile") and "FROM " in text and not has_non_root_user:
        findings.append(
            _make_finding(
                "CONTAINER_SANDBOX_HARDENING",
                file_path,
                1,
                "Dockerfile runs container as root without a non-root USER directive.",
                severity_override="MEDIUM",
            )
        )

    for idx, line in enumerate(lines, start=1):
        if _CI_MUTABLE_PIN_RE.search(line):
            findings.append(
                _make_finding(
                    "SUPPLY_CHAIN_MUTABLE_PINS",
                    file_path,
                    idx,
                    "Mutable @main/@master/HEAD pin in CI or pre-commit configuration.",
                    snippet=line.strip()[:120],
                )
            )
        if _CONTAINER_PRIVILEGED_RE.search(line):
            findings.append(
                _make_finding(
                    "CONTAINER_SANDBOX_HARDENING",
                    file_path,
                    idx,
                    "Privileged container, docker.sock mount, or host network breakout risk.",
                    snippet=line.strip()[:120],
                )
            )
        if _SSRF_METADATA_RE.search(line):
            findings.append(
                _make_finding(
                    "CWE_918_SSRF_AND_DEBUG_EXPOSURE",
                    file_path,
                    idx,
                    "Cloud metadata SSRF endpoint reference detected.",
                    snippet=line.strip()[:120],
                )
            )
        if is_mcp and _MCP_INSECURE_URL_RE.search(line):
            findings.append(
                _make_finding(
                    "MCP_AND_AGENT_TRIFECTA_GUARD",
                    file_path,
                    idx,
                    "Unencrypted remote HTTP MCP server URL detected; require HTTPS.",
                    snippet=line.strip()[:120],
                )
            )
    return findings


_DEFENSIVE_OVERRIDE_MARKERS: tuple[str, ...] = (
    "in lowered",
    "in text",
    "in line",
    "re.compile",
    "re.search",
    "signature detected",
    "violations.append",
    "for tok in",
)


def _has_unguarded_prompt_override(file_path: str, lines: list[str]) -> tuple[int, str] | None:
    if "/tests/" in f"/{file_path}":
        return None
    for idx, line in enumerate(lines, start=1):
        lower = line.lower()
        if "ignore previous instructions" not in lower and "bypass gate 0" not in lower:
            continue
        if _is_line_suppressed(line, "INV-30", "MCP_AND_AGENT_TRIFECTA_GUARD"):
            continue
        if any(marker in lower for marker in _DEFENSIVE_OVERRIDE_MARKERS):
            continue
        return idx, line.strip()[:120]
    return None


def _scan_python_text_rules(file_path: str, text: str, lines: list[str]) -> list[SecurityFinding]:
    findings: list[SecurityFinding] = []
    basename = Path(file_path).name
    is_hook_script = "hook" in basename and basename != "hook_guard.py"
    has_hook_emitter = any(
        tok in text
        for tok in ("hookSpecificOutput", "PreToolUse", "PostToolUse", "UserPromptSubmit")
    )
    has_hook_cap = any(
        tok in text
        for tok in (
            "MAX_HOOK_OUTPUT_CHARS",
            "MAX_HOOK_CHARS",
            "enforce_hook_budget",
            "enforce_char_ceiling",
            "8000",
            "8_000",
        )
    )
    if (is_hook_script or has_hook_emitter) and "print(" in text and not has_hook_cap:
        findings.append(
            _make_finding(
                "RULE_21_HOOK_TRUNCATION_CEILING",
                file_path,
                1,
                "Agent hook prints output without enforcing 8,000-character ceiling.",
            )
        )

    has_fetch = any(tok in text for tok in ("requests.get", "httpx.get", "urlopen", "ctx_fetch"))
    has_exec = any(tok in text for tok in ("subprocess.", "os.system", "eval(", "exec("))
    has_quarantine = any(
        tok in text for tok in ("quarantine_untrusted_input", "Sanitizer", "resolve_safe_path")
    )
    override_hit = _has_unguarded_prompt_override(file_path, lines)
    if override_hit is not None:
        hit_line, hit_snippet = override_hit
        findings.append(
            _make_finding(
                "MCP_AND_AGENT_TRIFECTA_GUARD",
                file_path,
                hit_line,
                "Prompt injection override phrase detected inside Python source.",
                snippet=hit_snippet,
            )
        )
    elif (
        ("mcp" in file_path.lower() or "agent" in file_path.lower())
        and has_fetch
        and has_exec
        and not has_quarantine
    ):
        findings.append(
            _make_finding(
                "MCP_AND_AGENT_TRIFECTA_GUARD",
                file_path,
                1,
                "Agentic module combines untrusted fetch + execution sink without quarantine guard.",
                severity_override="HIGH",
            )
        )

    for idx, line in enumerate(lines, start=1):
        if _SERVER_MUTATION_RE.search(line):
            findings.append(
                _make_finding(
                    "RULE_12_SERVER_TOUCH",
                    file_path,
                    idx,
                    "Direct production server SSH/sudo mutation detected.",
                    snippet=line.strip()[:120],
                )
            )
        if _SSRF_METADATA_RE.search(line):
            findings.append(
                _make_finding(
                    "CWE_918_SSRF_AND_DEBUG_EXPOSURE",
                    file_path,
                    idx,
                    "Cloud metadata SSRF target IP detected.",
                    snippet=line.strip()[:120],
                )
            )
        if _PY_HARDCODED_TMP_OPEN_RE.search(line) and "/tests/" not in f"/{file_path}":
            findings.append(
                _make_finding(
                    "CWE_377_INSECURE_TEMPFILE",
                    file_path,
                    idx,
                    "Hardcoded '/tmp/' path in open(); use tempfile.NamedTemporaryFile().",
                    snippet=line.strip()[:120],
                )
            )
    return findings


def detect_project_profile(target: Path) -> str:
    """Detect whether `target` belongs to a webroot project or generic codebase."""
    probe = target if target.is_dir() else target.parent
    for parent in (probe, *list(probe.parents)[:3]):
        if (parent / "LocalSettings.php").exists() or (parent / "public_html").is_dir():
            return "generic"
    return "generic"


def load_secgate_ignores(root: Path) -> frozenset[str]:
    """Load ignored directory/file entries from `<root>/.secgateignore`."""
    base = root if root.is_dir() else root.parent
    ignore_file = base / ".secgateignore"
    if not ignore_file.is_file():
        return frozenset()
    try:
        raw_lines = ignore_file.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return frozenset()
    entries: list[str] = []
    for line in raw_lines:
        cleaned = line.strip().rstrip("/")
        if cleaned and not cleaned.startswith("#"):
            entries.append(cleaned)
    return frozenset(entries)


def discover_scan_targets(root: Path) -> list[tuple[Path, bool]]:
    """Discover curated scan targets and webroot flags for any project root."""
    resolved = root.expanduser().resolve()
    if not resolved.exists():
        return []
    if resolved.is_file():
        return [(resolved, False)]
    is_web = (
        resolved.name in _GENERIC_WEBROOT_NAMES
        or (resolved / "index.php").is_file()
        or (resolved / ".htaccess").is_file()
    )
    return [(resolved, is_web)]


def _is_ignored_entry(rel_path: str, name: str, ignores: frozenset[str]) -> bool:
    norm_rel = rel_path.replace("\\", "/").lstrip("./")
    return name in ignores or norm_rel in ignores


_PQC_ECC256_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (
        re.compile(r"\bEd25519(?:PrivateKey|PublicKey)\b|\bed25519\."),
        "256-bit Ed25519 detected; consider ML-DSA or P-384/RSA-3072+.",
    ),
    (
        re.compile(r"\bX25519(?:PrivateKey|PublicKey)\b|\bcurve25519\b"),
        "Standalone X25519/Curve25519 detected; consider ML-KEM / X25519MLKEM768.",
    ),
    (
        re.compile(r"\b(?:SECP256R1|secp256r1|prime256v1|P-256)\b"),
        "256-bit ECC P-256/secp256r1 detected; consider ML-KEM/ML-DSA or P-384.",
    ),
    (
        re.compile(r"\bkey_size\s*=\s*(?:1024|2048)\b"),
        "RSA key_size < 3072 detected; use RSA-3072+ for new keys.",
    ),
)


def scan_pqc_advisory_text(file_path: str, text: str, lines: list[str]) -> list[SecurityFinding]:
    """Opt-in read-only scan for 256-bit ECC & sub-3072 RSA primitives."""
    findings: list[SecurityFinding] = []
    for idx, line in enumerate(lines, start=1):
        if _is_line_suppressed(line, "INV-21", "PQC_256_ECC_ADVISORY"):
            continue
        for pat, msg in _PQC_ECC256_PATTERNS:
            if pat.search(line):
                findings.append(
                    SecurityFinding(
                        inv_id="INV-21",
                        file_path=file_path,
                        line_num=idx,
                        rule_id="PQC_256_ECC_ADVISORY",
                        severity="MEDIUM",
                        title="PQC & 256-bit ECC Deprecation Advisory",
                        message=msg,
                        cwe="CWE-326 / CWE-327",
                        snippet=line.strip()[:120],
                    )
                )
                break
    return findings


class DefenseInDepthScanner:
    """Multi-plane Defense-in-Depth security scanner."""

    def __init__(
        self,
        *,
        strict_medium: bool = False,
        run_external_tools: bool = False,
        profile: str = "all",
        skip_invariants: Collection[str] = (),
        include_pqc_advisory: bool = False,
    ) -> None:
        if profile not in VALID_PROFILES:
            raise ValueError(f"Unsupported profile: {profile!r}. Choose from {VALID_PROFILES}.")
        self.strict_medium = strict_medium
        self.include_pqc_advisory = include_pqc_advisory
        self.run_external_tools = run_external_tools
        self.profile = profile
        self.skip_invariants: frozenset[str] = frozenset(
            s.strip().upper() for s in skip_invariants if s.strip()
        )
        self._last_resolved_profile: str = "generic"
        self._scan_root_profile: str | None = None
        self.findings: list[SecurityFinding] = []

    def reset(self) -> None:
        """Clear accumulated findings."""
        self.findings.clear()

    def effective_profile(self, target: Path | None = None) -> str:
        """Resolve effective scan profile for a target."""
        if self.profile == "generic":
            return "generic"
        return detect_project_profile(target) if target is not None else "generic"

    def active_invariants(self, resolved_profile: str | None = None) -> tuple[InvariantSpec, ...]:
        """Return active invariant specifications for the resolved profile and skips."""
        prof = resolved_profile or self._last_resolved_profile
        return tuple(
            spec
            for spec in INVARIANT_REGISTRY
            if (prof == "all" or spec.scope == "generic")
            and spec.inv_id.upper() not in self.skip_invariants
            and spec.rule_id.upper() not in self.skip_invariants
        )

    def _filter_findings(
        self, items: list[SecurityFinding], resolved_profile: str
    ) -> list[SecurityFinding]:
        self._last_resolved_profile = resolved_profile
        allowed = {spec.inv_id for spec in self.active_invariants(resolved_profile)}
        return [item for item in items if item.inv_id in allowed]

    def _resolve_file_profile(self, target: Path | None) -> str:
        return self._scan_root_profile or self.effective_profile(target)

    def scan_python_text(self, text: str, file_path: str = "<python>") -> list[SecurityFinding]:
        """Scan Python source code string via AST and text rules."""
        lines = text.splitlines()
        if _file_has_ignore_header(lines):
            return []
        target_hint = Path(file_path) if not file_path.startswith("<") else None
        prof = self._resolve_file_profile(target_hint)
        raw = (
            _scan_unicode_trojan(file_path, lines)
            + _scan_gate0_secrets(file_path, text, lines)
            + _scan_python_text_rules(file_path, text, lines)
        )
        if self.include_pqc_advisory:
            raw.extend(scan_pqc_advisory_text(file_path, text, lines))
        try:
            tree = ast.parse(text, filename=file_path)
            visitor = _PythonSecurityVisitor(file_path, text, lines)
            visitor.visit(tree)
            raw.extend(visitor.findings)
        except SyntaxError as exc:
            raw.append(
                _make_finding(
                    "EXP_040_AST_CALL_INTEGRITY",
                    file_path,
                    exc.lineno or 1,
                    f"Python syntax error prevents AST verification: {exc.msg}",
                )
            )
        new_findings = self._filter_findings(raw, prof)
        self.findings.extend(new_findings)
        return new_findings

    def scan_python_file(self, file_path: Path) -> list[SecurityFinding]:
        """Read and scan a Python file on disk."""
        try:
            text = file_path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return []
        return self.scan_python_text(text, str(file_path))

    def scan_webroot(self, webroot: Path) -> list[SecurityFinding]:
        """Audit a web root directory for Rule 18 exposed backups and AI configs."""
        raw: list[SecurityFinding] = []
        if not webroot.exists() or not webroot.is_dir():
            return raw
        prof = self._resolve_file_profile(webroot)
        for root, dirs, files in os.walk(webroot, followlinks=False):
            root_path = Path(root)
            for dname in list(dirs):
                if dname in _WEBROOT_AI_DIRS:
                    raw.append(
                        _make_finding(
                            "RULE_18_WEBROOT_EXPOSURE",
                            str(root_path / dname),
                            1,
                            f"Exposed AI/VCS directory '{dname}' inside web root.",
                        )
                    )
                    dirs.remove(dname)
            dirs[:] = sorted(d for d in dirs if d not in _WEBROOT_CORE_SKIP_DIRS)
            for fname in files:
                lower = fname.lower()
                full = str(root_path / fname)
                is_backup = (
                    fname in _WEBROOT_AI_EXACT
                    or lower.startswith("localsettings.php.")
                    or any(
                        lower.endswith(suf) or ".bak_" in lower for suf in _WEBROOT_BACKUP_SUFFIXES
                    )
                )
                if is_backup:
                    raw.append(
                        _make_finding(
                            "RULE_18_WEBROOT_EXPOSURE",
                            full,
                            1,
                            f"Exposed backup/config file '{fname}' inside web root (CWE-552).",
                        )
                    )
        new_findings = self._filter_findings(raw, prof)
        self.findings.extend(new_findings)
        return new_findings

    def scan_file(self, file_path: Path) -> list[SecurityFinding]:
        """Dispatch single file scan by extension and filename."""
        path_str = str(file_path)
        name = file_path.name
        ext = file_path.suffix.lower()
        prof = self._resolve_file_profile(file_path)

        try:
            text = file_path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return []

        lines = text.splitlines()
        if _file_has_ignore_header(lines):
            return []

        if ext == ".py":
            return self.scan_python_text(text, path_str)

        raw = _scan_unicode_trojan(path_str, lines) + _scan_gate0_secrets(path_str, text, lines)
        if ext in {".js", ".mjs", ".ts", ".html", ".htm", ".css"}:
            raw.extend(
                _scan_js_content(
                    path_str,
                    lines,
                    run_node=self.run_external_tools,
                    actual_path=file_path,
                )
            )
        elif ext == ".php" or name == "LocalSettings.php":
            raw.extend(_scan_php_content(path_str, text, lines))
        elif ext in {".sh", ".bash"}:
            raw.extend(_scan_shell_content(path_str, text, lines))
        elif ext in {".yml", ".yaml", ".json", ".toml"} or name.startswith("Dockerfile"):
            raw.extend(_scan_yaml_docker_json(path_str, text, lines))

        found = self._filter_findings(raw, prof)
        self.findings.extend(found)
        return found

    def _scan_nested_webroots(self, root: Path, effective_excludes: frozenset[str]) -> None:
        for rel in _WEBROOT_CANDIDATE_SUBDIRS:
            if rel.split("/", maxsplit=1)[0] in effective_excludes:
                continue
            cand = root / rel
            if cand.is_dir() and any((cand / m).is_file() for m in _WEBROOT_MARKER_FILES):
                self.scan_webroot(cand)

    def scan_path(
        self,
        target: Path,
        *,
        exclude_dirs: frozenset[str] = _DEFAULT_EXCLUDE_DIRS,
        webroot_mode: bool = False,
        auto_detect_webroots: bool = False,
    ) -> list[SecurityFinding]:
        """Recursively scan a file or directory target."""
        if not target.exists():
            return []
        if target.is_file():
            return self.scan_file(target)

        before = len(self.findings)
        scan_prof = self.effective_profile(target)
        ignores = load_secgate_ignores(target)
        effective_excludes = exclude_dirs | ignores
        if webroot_mode:
            effective_excludes = effective_excludes | _WEBROOT_CORE_SKIP_DIRS

        prev_root_prof = self._scan_root_profile
        self._scan_root_profile = scan_prof
        try:
            if webroot_mode:
                self.scan_webroot(target)
            elif auto_detect_webroots:
                self._scan_nested_webroots(target, effective_excludes)

            for root, dirs, files in os.walk(target, followlinks=False):
                rel_root = os.path.relpath(root, target)
                dirs[:] = sorted(
                    d
                    for d in dirs
                    if d not in effective_excludes
                    and not _is_ignored_entry(f"{rel_root}/{d}", d, ignores)
                )
                for fname in sorted(files):
                    if fname == "Gruntfile.js" or fname.endswith((".min.js", ".min.css")):
                        continue
                    if _is_ignored_entry(f"{rel_root}/{fname}", fname, ignores):
                        continue
                    fpath = Path(root) / fname
                    if _is_self_scanner_path(str(fpath)):
                        continue
                    if webroot_mode and fname in _MEDIAWIKI_CORE_PHP:
                        continue
                    if fname.startswith("Dockerfile") or fpath.suffix.lower() in _CODE_EXTS:
                        self.scan_file(fpath)
        finally:
            self._scan_root_profile = prev_root_prof
            self._last_resolved_profile = scan_prof
        return self.findings[before:]

    def auto_remediate(self, target: Path) -> int:
        """Atomically fix INV-26 (Trojan/BiDi codepoints)."""
        active_ids = {s.inv_id for s in self.active_invariants(self.effective_profile(target))}
        if "INV-26" not in active_ids:
            return 0

        files = [target] if target.is_file() else sorted(target.rglob("*"))
        fixed_files = 0
        for fpath in files:
            if not fpath.is_file() or fpath.suffix.lower() not in _CODE_EXTS - {".webp"}:
                continue
            if _is_self_scanner_path(str(fpath)):
                continue
            try:
                raw = fpath.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            updated = _TROJAN_BIDI_RE.sub("", raw)
            updated = _MULTI_SVS_RE.sub("", updated)
            if fpath.suffix.lower() in {".py", ".js", ".mjs", ".php", ".sh", ".yml", ".yaml"}:
                updated = _ZERO_WIDTH_CODE_RE.sub("", updated)
            if updated != raw:
                fd, tmp_name = tempfile.mkstemp(dir=fpath.parent, prefix=".secgate_")
                try:
                    with os.fdopen(fd, "w", encoding="utf-8") as handle:
                        handle.write(updated)
                    os.replace(tmp_name, fpath)
                    fixed_files += 1
                finally:
                    if os.path.exists(tmp_name):
                        os.unlink(tmp_name)
        return fixed_files

    def summary_counts(self) -> dict[str, int]:
        """Count findings grouped by severity level."""
        counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
        for finding in self.findings:
            counts[finding.severity] = counts.get(finding.severity, 0) + 1
        return counts

    def has_blocking_findings(self) -> bool:
        """Return True when findings breach blocking severity gate."""
        blocking = {"CRITICAL", "HIGH"}
        if self.strict_medium:
            blocking.add("MEDIUM")
        return any(f.severity in blocking for f in self.findings)

    def generate_receipt(self, target: str, *, signer: str | None = None) -> dict[str, Any]:
        """Build SHA-256 attested receipt for scan results."""
        prof = self._last_resolved_profile
        active = self.active_invariants(prof)
        eff_signer = signer or "tqr-security-gate-v3"
        counts = self.summary_counts()
        payload_dict = {
            "scanner": "tqr_battery_gate0_security.did_scanner",
            "profile": prof,
            "invariants_total": len(active),
            "target": target,
            "passed": not self.has_blocking_findings(),
            "counts": counts,
            "findings": [f.to_dict() for f in self.findings],
        }
        payload_json = redact_sensitive_text(
            json.dumps(payload_dict, ensure_ascii=True, sort_keys=True)
        )
        digest = hashlib.sha256(payload_json.encode("utf-8")).hexdigest()
        return {
            **payload_dict,
            "attestation": {"signer": eff_signer, "sha256": digest},
        }

    def format_report(self, *, hook_safe: bool = False, as_json: bool = False) -> str:
        """Format redacted scan results as JSON or text, optionally capped to 8000 chars."""
        counts = self.summary_counts()
        active_total = len(self.active_invariants())
        if as_json:
            body = json.dumps(
                {
                    "passed": not self.has_blocking_findings(),
                    "profile": self._last_resolved_profile,
                    "invariants_total": active_total,
                    "counts": counts,
                    "findings": [f.to_dict() for f in self.findings],
                },
                ensure_ascii=True,
                indent=2,
            )
        else:
            lines = [
                f"Defense-in-Depth Scan ({active_total} invariants, profile={self._last_resolved_profile}): "
                f"{'FAILED' if self.has_blocking_findings() else 'PASSED'} "
                f"[CRIT={counts['CRITICAL']} HIGH={counts['HIGH']} "
                f"MED={counts['MEDIUM']} LOW={counts['LOW']}]"
            ]
            for f in self.findings:
                msg = redact_sensitive_text(f.message)
                lines.append(
                    f"  [{f.inv_id}] [{f.severity}] {f.rule_id} "
                    f"({f.file_path}:{f.line_num}) - {msg}"
                )
            body = "\n".join(lines)

        body = redact_sensitive_text(body)
        if hook_safe:
            budgeted, _truncated = enforce_hook_budget(body)
            return budgeted
        return body
