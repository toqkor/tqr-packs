"""Self-contained harness-pack/v1 plugin for command atlas, prefix checks, and 17 quarantine rules."""

from __future__ import annotations

import importlib
import re
import shlex
import sqlite3
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TypeVar, cast

PACK_NAME = "commands"
PACK_VERSION = "2.6.0"
PACK_PROTOCOL = "harness-pack/v1.1"
MAX_HOOK_CHARS = 8000
_IMPL_ATTR = "_harness_pack_v1_impl"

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
class CommandRecipe:
    """Verified deterministic CLI or MCP command recipe inside the curated atlas."""

    id: str
    category: str
    command: str
    summary: str
    prefix_matchable: bool
    read_only: bool
    tags: tuple[str, ...]
    replaces_pattern: str | None = None

    def to_dict(self) -> dict[str, Any]:
        """Serialize a command recipe into a JSON-compatible dictionary."""
        return {
            "id": self.id,
            "category": self.category,
            "command": self.command,
            "summary": self.summary,
            "prefix_matchable": self.prefix_matchable,
            "read_only": self.read_only,
            "tags": list(self.tags),
            "replaces_pattern": self.replaces_pattern,
        }


# 17 deterministic, linear-time shell and script quarantine rules.
# Sensitive tokens use concatenation so static scanners do not false-positive on rule text.
QUARANTINE_RULES: tuple[dict[str, Any], ...] = (
    {
        "rule_id": "CMD_Q01_BARE_SYSTEM_PYTHON",
        "pattern": r"(?:^|\s)/usr/bin/python3?\b",
        "message": "Avoid bare /usr/bin/python; invoke the active virtual environment interpreter.",
        "severity": "MEDIUM",
        "applies_to_tools": ["run_command"],
    },
    {
        "rule_id": "CMD_Q02_INLINE_PYTHON_MULTILINE",
        "pattern": r"\bpython3?\s+-c\s+['\"][^'\"]*(?:\\n|;\s*import\b)",
        "message": "Avoid multiline or compound inline python -c scripts; write a dedicated script file.",
        "severity": "HIGH",
        "applies_to_tools": ["run_command"],
    },
    {
        "rule_id": "CMD_Q03_SUBPROCESS_SHELL_MODE",
        "pattern": r"\bshell\s*" + r"=\s*True\b",
        "message": "Disable shell mode in subprocess calls (CWE-78); pass an explicit argument list.",
        "severity": "CRITICAL",
        "applies_to_tools": ["run_command"],
    },
    {
        "rule_id": "CMD_Q04_OS_SHELL_EXEC",
        "pattern": r"\bos\." + r"system\s*\(",
        "message": "Avoid raw OS shell execution (CWE-78); call subprocess.run with list arguments.",
        "severity": "CRITICAL",
        "applies_to_tools": ["run_command"],
    },
    {
        "rule_id": "CMD_Q05_REMOTE_CURL_PIPE_SH",
        "pattern": r"\b(?:curl|wget)\b[^|\n]*\|\s*(?:ba)?sh\b",
        "message": "Never pipe remote downloads directly into a shell interpreter.",
        "severity": "CRITICAL",
        "applies_to_tools": ["run_command"],
    },
    {
        "rule_id": "CMD_Q06_DESTRUCTIVE_RM_RF",
        "pattern": r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f[a-zA-Z]*\s+(?:/|\$HOME|~|\*)\b",
        "message": "Block recursive force removal targeting root, home, or wildcard paths.",
        "severity": "CRITICAL",
        "applies_to_tools": ["run_command"],
    },
    {
        "rule_id": "CMD_Q07_DESTRUCTIVE_GIT_RESET",
        "pattern": r"\bgit\s+(?:reset\s+--hard|clean\s+-[a-zA-Z]*f|push\s+(?:--force|-f)\b)",
        "message": "Avoid destructive Git history or working-tree resets without an explicit backup.",
        "severity": "HIGH",
        "applies_to_tools": ["run_command"],
    },
    {
        "rule_id": "CMD_Q08_REMOTE_PRIVILEGED_MUTATION",
        "pattern": r"\b(?:ssh\s+\S+[^\n]*\bsudo\b|sudo\s+(?:systemctl|service|chmod\s+777|rm\s+-rf))",
        "message": "Block privileged remote daemon or host mutations; use declarative APIs instead.",
        "severity": "CRITICAL",
        "applies_to_tools": ["run_command"],
    },
    {
        "rule_id": "CMD_Q09_WORLD_WRITABLE_CHMOD",
        "pattern": r"\bchmod\s+(?:-R\s+)?(?:0?777|a\+rwx)\b",
        "message": "Never grant world-writable permissions (CWE-732); apply 0600 or 0755 instead.",
        "severity": "HIGH",
        "applies_to_tools": ["run_command"],
    },
    {
        "rule_id": "CMD_Q10_INSECURE_TLS_BYPASS",
        "pattern": r"\bcurl\b[^|\n]*(?:-k|--insecure)\b|\bver" + r"ify\s*=\s*False\b",
        "message": "Keep TLS certificate verification active (CWE-295).",
        "severity": "HIGH",
        "applies_to_tools": ["run_command"],
    },
    {
        "rule_id": "CMD_Q11_UNBOUNDED_SHELL_POLLING",
        "pattern": r"\b(?:sleep\s+(?:[1-9]\d{2,}|infinity)|while\s+true\s*;)",
        "message": "Avoid long shell sleeps or infinite polling loops; use bounded event notifications.",
        "severity": "MEDIUM",
        "applies_to_tools": ["run_command"],
    },
    {
        "rule_id": "CMD_Q12_HEREDOC_SHELL_INJECTION",
        "pattern": r"\b(?:sh|bash|python3?)\s+<<\s*['\"]?EOF['\"]?",
        "message": "Avoid brittle stdin heredoc script injection; write and verify an explicit file.",
        "severity": "MEDIUM",
        "applies_to_tools": ["run_command"],
    },
    {
        "rule_id": "CMD_Q13_CROSS_OS_MOUNT_ARCHIVE",
        "pattern": r"/mnt/[a-zA-Z]/[^\s]*\.(?:sqlite|db|tar|zip|whl)\b",
        "message": "Keep active databases and build archives on native POSIX filesystems, not cross-OS mounts.",
        "severity": "MEDIUM",
        "applies_to_tools": ["run_command"],
    },
    {
        "rule_id": "CMD_Q14_UNPINNED_SYSTEM_PIP",
        "pattern": r"\bpip\s+install\s+[^\n]*(?:--break-system-packages|--trusted-host)\b",
        "message": "Avoid mutating system site-packages or disabling TLS trust during package installs.",
        "severity": "HIGH",
        "applies_to_tools": ["run_command"],
    },
    {
        "rule_id": "CMD_Q15_RAW_OFFICE_ZIP_MUTATION",
        "pattern": r"\bzipfile\.ZipFile\([^)\n]*\.docx['\"]",
        "message": "Avoid raw zip XML edits on office archives; use high-level document libraries.",
        "severity": "MEDIUM",
        "applies_to_tools": ["run_command"],
    },
    {
        "rule_id": "CMD_Q16_DYNAMIC_CODE_EVAL",
        "pattern": r"\b(?:ev" + r"al|ex" + r"ec)\s*\(",
        "message": "Avoid dynamic code evaluation on untrusted input strings (CWE-94).",
        "severity": "HIGH",
        "applies_to_tools": ["run_command"],
    },
    {
        "rule_id": "CMD_Q17_UNBOUNDED_LOG_HOOK_DUMP",
        "pattern": r"\bcat\s+[^\n]*\.(?:log|jsonl)\s*$|\btee\s+/dev/stdout\b",
        "message": "Avoid streaming unbounded logs into hook stdout (keep hook output <= 8000 chars).",
        "severity": "MEDIUM",
        "applies_to_tools": ["run_command"],
    },
)

COMMAND_ATLAS: tuple[CommandRecipe, ...] = (
    CommandRecipe(
        id="tqr-doctor-json",
        category="diagnostics",
        command="tqr doctor --json",
        summary="Verify flat-XDG config, schema validity, dual-kernel backend, and discovered packs.",
        prefix_matchable=True,
        read_only=True,
        tags=("doctor", "health", "diagnostics", "config", "packs"),
    ),
    CommandRecipe(
        id="tqr-config-validate",
        category="diagnostics",
        command="tqr config validate --json",
        summary="Validate `~/.config/<slug>/config.toml` against Draft 2020-12 schema.",
        prefix_matchable=True,
        read_only=True,
        tags=("config", "schema", "validate"),
    ),
    CommandRecipe(
        id="tqr-pack-list",
        category="governance",
        command="tqr pack list --json",
        summary="List all discovered starter batteries and domain packs deterministically.",
        prefix_matchable=True,
        read_only=True,
        tags=("packs", "discovery", "list"),
    ),
    CommandRecipe(
        id="tqr-publish-audit",
        category="governance",
        command="tqr publish-audit --strict . --json",
        summary="Run the 5-layer zero-leakage publication firewall on the current repository.",
        prefix_matchable=True,
        read_only=True,
        tags=("audit", "firewall", "publish", "security", "release"),
    ),
    CommandRecipe(
        id="tqr-gate0-scan",
        category="governance",
        command="tqr gate0 . --json",
        summary="Scan workspace files with core and dynamic pack Gate-0 security rules.",
        prefix_matchable=True,
        read_only=True,
        tags=("gate0", "security", "scan", "quarantine"),
        replaces_pattern="CMD_Q03_SUBPROCESS_SHELL_MODE",
    ),
    CommandRecipe(
        id="tqr-mcp-list-tools",
        category="mcp",
        command="tqr-mcp --list-tools",
        summary="Inspect all registered core and pack MCP JSON-RPC tools without starting stdio.",
        prefix_matchable=True,
        read_only=True,
        tags=("mcp", "tools", "jsonrpc"),
    ),
    CommandRecipe(
        id="tqr-hook-list-events",
        category="hooks",
        command="tqr-hook --list-events",
        summary="List all 15 supported lifecycle hook events and the 8000-char ceiling.",
        prefix_matchable=True,
        read_only=True,
        tags=("hooks", "lifecycle", "budget"),
        replaces_pattern="CMD_Q17_UNBOUNDED_LOG_HOOK_DUMP",
    ),
    CommandRecipe(
        id="pytest-quiet",
        category="testing",
        command="pytest -q tests",
        summary="Execute unit and integration tests cleanly with concise output.",
        prefix_matchable=True,
        read_only=True,
        tags=("pytest", "test", "unit", "verification"),
    ),
    CommandRecipe(
        id="ruff-check",
        category="linting",
        command="ruff check src tests",
        summary="Run fast Python lint and import-order verification.",
        prefix_matchable=True,
        read_only=True,
        tags=("ruff", "lint", "python", "style"),
    ),
    CommandRecipe(
        id="mypy-strict",
        category="typing",
        command="mypy --config-file pyproject.toml --warn-unreachable src",
        summary="Run strict static type verification across package modules.",
        prefix_matchable=True,
        read_only=True,
        tags=("mypy", "types", "strict", "python"),
    ),
    CommandRecipe(
        id="git-status-short",
        category="git-readonly",
        command="git status --short --branch",
        summary="Inspect working tree state safely without mutating index or HEAD.",
        prefix_matchable=True,
        read_only=True,
        tags=("git", "status", "vcs", "readonly"),
        replaces_pattern="CMD_Q07_DESTRUCTIVE_GIT_RESET",
    ),
    CommandRecipe(
        id="git-diff-stat",
        category="git-readonly",
        command="git diff --stat",
        summary="Summarize uncommitted file deltas cleanly before staging or review.",
        prefix_matchable=True,
        read_only=True,
        tags=("git", "diff", "review"),
        replaces_pattern="CMD_Q07_DESTRUCTIVE_GIT_RESET",
    ),
    CommandRecipe(
        id="rg-files-with-matches",
        category="search",
        command="rg --files-with-matches --max-count 1 <pattern> src",
        summary="Run bounded file-level ripgrep search before reading targeted line windows.",
        prefix_matchable=True,
        read_only=True,
        tags=("search", "rg", "ripgrep", "bounded"),
    ),
    CommandRecipe(
        id="venv-script-run",
        category="packaging",
        command=".venv/bin/python scripts/check_repo.py",
        summary="Execute a dedicated Python script using the active virtual environment binary.",
        prefix_matchable=True,
        read_only=True,
        tags=("python", "venv", "script", "deterministic"),
        replaces_pattern="CMD_Q02_INLINE_PYTHON_MULTILINE",
    ),
)

_WRAPPER_BINARIES: frozenset[str] = frozenset({"env", "sudo", "timeout", "xargs", "eval"})
_CHAIN_TOKENS_RE = re.compile(r"&&|\|\||[;|]")
_CMD_SUBST_RE = re.compile(r"\$\(|`")
_VAR_EXPAND_RE = re.compile(r"\$(?:\{[A-Za-z_][A-Za-z0-9_]*\}|[A-Za-z_][A-Za-z0-9_]*)")
_BRACE_EXPAND_RE = re.compile(r"\{[^{}\s]+,[^{}\s]+\}")
_BG_AMP_RE = re.compile(r"(?:^|\s)&(?:\s|$)")
_QUERY_TOKEN_RE = re.compile(r"[a-z0-9_-]+")
_COMPILED_QUARANTINE_RULES: tuple[tuple[dict[str, Any], re.Pattern[str]], ...] = tuple(
    (rule, re.compile(str(rule["pattern"]))) for rule in QUARANTINE_RULES
)
_PREFIX_HAZARD_CHECKS: tuple[tuple[re.Pattern[str], str], ...] = (
    (_CMD_SUBST_RE, "COMMAND_SUBSTITUTION"),
    (_VAR_EXPAND_RE, "VARIABLE_EXPANSION"),
    (_CHAIN_TOKENS_RE, "SHELL_CHAIN_OR_PIPE"),
    (_BRACE_EXPAND_RE, "BRACE_EXPANSION"),
    (_BG_AMP_RE, "SHELL_BACKGROUNDING"),
)


COMMANDS_PALACE_TUNNELS: tuple[dict[str, Any], ...] = (
    {
        "id": "tunnel_curriculum_skills",
        "domain_a": "okf",
        "domain_b": "commands",
        "type": "governance_gate",
        "hall": "mnemonic_index",
        "weight": 0.82,
        "bidirectional": True,
        "corpus_lending": ["experiences"],
        "boundary_object": "Voyager Skill Curriculum & Progressive Disclosure Index",
        "description": "Connects Voyager curricular contracts to progressive skill execution",
        "node_a": "okf/standards/skill_curriculum.md",
        "node_b": "skills/bounded-search/SKILL.md",
    },
    {
        "id": "tunnel_coding_commands_quarantine",
        "domain_a": "coding",
        "domain_b": "commands",
        "type": "governance_gate",
        "hall": "algedonic_bypass",
        "weight": 0.91,
        "bidirectional": True,
        "corpus_lending": ["experiences"],
        "boundary_object": "17 Command Quarantine Patterns & Verified CLI Recipes",
        "description": "Routes shell and Python tool invocations through empirical command quarantine guardrails",
        "node_a": "domains/coding/shell/README.md",
        "node_b": "domains/commands/ccm/quarantine/dangerous_and_failed.md",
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
)


def _pack_root() -> Path:
    return Path(__file__).resolve().parents[2]


def search_commands_vault(
    query: str,
    *,
    limit: int = 10,
    index_id: str = "commands_fts",
    legacy_root: Path | None = None,
    config: Any | None = None,
    registry: Any | None = None,
) -> dict[str, Any]:
    """Query the mounted read-only commands_fts vault via VaultMountService with atlas fallback."""
    bounded = max(1, int(limit))
    atlas_fallback = advise_commands(query, limit=min(5, bounded))
    try:
        vaults_mod = importlib.import_module("tqr.vaults.service")
    except (ImportError, ModuleNotFoundError):
        vaults_mod = None

    error_detail: str | None = None
    if vaults_mod is not None:
        service_cls = getattr(vaults_mod, "VaultMountService", None)
        if service_cls is not None:
            try:
                service = service_cls(config=config, registry=registry, legacy_root=legacy_root)
                result = service.search_index(index_id, query, limit=bounded)
                if isinstance(result, Mapping):
                    out = dict(result)
                    out.setdefault("atlas_fallback", atlas_fallback)
                    return out
                error_detail = "VaultMountService returned a non-mapping response"
            except (
                OSError,
                RuntimeError,
                ValueError,
                TypeError,
                LookupError,
                AttributeError,
                sqlite3.Error,
            ) as exc:
                error_detail = f"{type(exc).__name__}: {exc}"

    fallback: dict[str, Any] = {
        "index_id": index_id,
        "query": query,
        "mounted": False,
        "read_only": True,
        "hit_count": 0,
        "hits": [],
        "atlas_fallback": atlas_fallback,
    }
    if error_detail is not None:
        fallback["status"] = "error"
        fallback["error"] = error_detail
    return fallback


def get_gate0_quarantine_rules() -> list[dict[str, Any]]:
    """Return fresh copies of all 17 Gate-0 unsafe shell quarantine rule dictionaries."""
    return [
        {
            **rule,
            "applies_to_tools": list(rule["applies_to_tools"]),
        }
        for rule in QUARANTINE_RULES
    ]


def _score_recipe(recipe: CommandRecipe, tokens: set[str]) -> int:
    """Compute relevance score for one command recipe against normalized query tokens."""
    if not tokens:
        return 1
    haystack = " ".join(
        [recipe.id, recipe.category, recipe.command, recipe.summary, *recipe.tags]
    ).lower()
    score = 0
    for tok in tokens:
        if tok in recipe.tags or tok == recipe.category:
            score += 4
        elif tok in haystack:
            score += 2
    return score


def advise_commands(
    query: str = "",
    *,
    category: str | None = None,
    limit: int = 5,
) -> list[dict[str, Any]]:
    """Rank curated CLI/MCP command recipes matching a natural-language query or category."""
    cat_filter = category.strip().lower() if category else None
    tokens = {tok for tok in _QUERY_TOKEN_RE.findall(query.lower()) if len(tok) >= 2}
    scored: list[tuple[int, str, dict[str, Any]]] = []

    for recipe in COMMAND_ATLAS:
        if cat_filter and recipe.category != cat_filter:
            continue
        score = _score_recipe(recipe, tokens)
        if score > 0:
            entry = recipe.to_dict()
            entry["score"] = score
            scored.append((score, recipe.id, entry))

    scored.sort(key=lambda item: (-item[0], item[1]))
    bounded_limit = max(1, min(int(limit), len(COMMAND_ATLAS)))
    return [item[2] for item in scored[:bounded_limit]]


def check_prefix_matchable(command: str) -> dict[str, Any]:
    """Verify whether a shell command keeps a clean prefix-matchable approval shape."""
    stripped = command.strip()
    if not stripped:
        return {
            "prefix_matchable": False,
            "prefix": "",
            "hazards": ["EMPTY_COMMAND"],
            "recommendation": "Provide a direct binary and subcommand invocation.",
        }

    hazards = [label for pattern, label in _PREFIX_HAZARD_CHECKS if pattern.search(stripped)]

    try:
        argv = shlex.split(stripped)
    except ValueError:
        argv = stripped.split()
        hazards.append("UNBALANCED_QUOTES")

    first_bin = Path(argv[0]).name if argv else ""
    if first_bin in _WRAPPER_BINARIES:
        hazards.append(f"WRAPPER_BINARY:{first_bin}")

    prefix = " ".join(argv[:2]) if len(argv) >= 2 else (argv[0] if argv else "")
    ok = len(hazards) == 0
    rec = (
        "Command stays prefix-matchable."
        if ok
        else "Invoke the target binary directly with literal arguments and no shell chaining."
    )
    return {
        "prefix_matchable": ok,
        "prefix": prefix,
        "hazards": hazards,
        "recommendation": rec,
    }


def check_quarantine_patterns(command_text: str) -> dict[str, Any]:
    """Scan a command or script snippet against all 17 quarantine rules and prefix checks."""
    matches: list[dict[str, Any]] = []
    lines = command_text.splitlines() or [command_text]

    for rule, compiled in _COMPILED_QUARANTINE_RULES:
        for lineno, line_text in enumerate(lines, start=1):
            if compiled.search(line_text):
                matches.append(
                    {
                        "rule_id": rule["rule_id"],
                        "severity": rule["severity"],
                        "message": rule["message"],
                        "line": lineno,
                    }
                )

    prefix_report = check_prefix_matchable(command_text.splitlines()[0] if command_text else "")
    matched_ids = {str(m["rule_id"]) for m in matches}
    alternatives = [
        recipe.to_dict()
        for recipe in COMMAND_ATLAS
        if recipe.replaces_pattern in matched_ids
    ]

    return {
        "passed": len(matches) == 0,
        "rules_checked": len(QUARANTINE_RULES),
        "match_count": len(matches),
        "matches": matches,
        "prefix_check": prefix_report,
        "suggested_alternatives": alternatives,
    }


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
    def commands_status() -> dict[str, Any]:
        return {
            "status": "ok",
            "pack": PACK_NAME,
            "version": PACK_VERSION,
            "protocol": PACK_PROTOCOL,
            "atlas_count": len(COMMAND_ATLAS),
            "quarantine_rules_count": len(QUARANTINE_RULES),
            "categories": sorted({r.category for r in COMMAND_ATLAS}),
            "capabilities": [
                "curated-command-atlas",
                "prefix-matchable-checker",
                "17-pattern-gate0-quarantine",
            ],
        }

    @router.get("/atlas")
    def commands_atlas(q: str = "", category: str | None = None, limit: int = 14) -> dict[str, Any]:
        recipes = advise_commands(q, category=category, limit=limit)
        return {
            "pack": PACK_NAME,
            "query": q,
            "count": len(recipes),
            "recipes": recipes,
            "quarantine_rules_count": len(QUARANTINE_RULES),
        }

    @router.get("/response-advise")
    def commands_response_advise_route(
        q: str = "",
        archetype: str | None = None,
        quadrant: str | None = None,
        house: str | None = None,
        limit: int = 4,
    ) -> dict[str, Any]:
        from tqr_domain_commands.advisor import advise_engineering_response

        return advise_engineering_response(
            q,
            archetype=archetype,
            quadrant=quadrant,
            house_profile=house,
            cli_limit=limit,
        )

    return router


class CommandsPackPlugin:
    """HarnessPack v1 plugin for curated CLI/MCP command atlas and 17 Gate-0 quarantine rules."""

    name = PACK_NAME
    version = PACK_VERSION
    pack_protocol = PACK_PROTOCOL
    tier = "public"
    private_quarantined = False
    allow_public_release = True

    @hookimpl
    def register_gate0_rules(self) -> list[dict[str, Any]]:
        """Expose all 17 unsafe shell and CLI quarantine regex rules to Gate-0 and tqr-hook."""
        return get_gate0_quarantine_rules()

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose commands_advise and commands_quarantine_check MCP tools."""

        def _handle_advise(arguments: dict[str, Any]) -> dict[str, Any]:
            query = str(arguments.get("query", ""))
            category_raw = arguments.get("category")
            limit = int(arguments.get("limit", 5))
            recipes = advise_commands(
                query,
                category=str(category_raw) if category_raw else None,
                limit=limit,
            )
            return {"query": query, "count": len(recipes), "recipes": recipes}

        def _handle_quarantine(arguments: dict[str, Any]) -> dict[str, Any]:
            command = str(arguments.get("command", ""))
            return check_quarantine_patterns(command)

        def _handle_response_advise(arguments: dict[str, Any]) -> dict[str, Any]:
            from tqr_domain_commands.advisor import advise_engineering_response

            query = str(arguments.get("query", ""))
            arch = arguments.get("archetype")
            quad = arguments.get("quadrant")
            house = arguments.get("house_profile")
            limit = int(arguments.get("limit", 4))
            return advise_engineering_response(
                query,
                archetype=str(arch) if arch else None,
                quadrant=str(quad) if quad else None,
                house_profile=str(house) if house else None,
                cli_limit=limit,
            )

        return [
            {
                "name": "commands_advise",
                "description": (
                    "Query the curated deterministic CLI and MCP command atlas for safe, "
                    "prefix-matchable commands."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string"},
                        "category": {"type": "string"},
                        "limit": {"type": "integer", "minimum": 1, "maximum": 20},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_advise,
                "source": PACK_NAME,
            },
            {
                "name": "commands_quarantine_check",
                "description": (
                    "Check a command or snippet against all 17 shell quarantine rules and "
                    "prefix-matchability constraints."
                ),
                "inputSchema": {
                    "type": "object",
                    "required": ["command"],
                    "properties": {
                        "command": {"type": "string"},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_quarantine,
                "source": PACK_NAME,
            },
            {
                "name": "commands_response_advise",
                "description": "Advise engineering response archetype, Diataxis, house style, and CLI.",
                "inputSchema": {
                    "type": "object",
                    "required": ["query"],
                    "properties": {
                        "query": {"type": "string"},
                        "archetype": {"type": "string"},
                        "quadrant": {"type": "string"},
                        "house_profile": {"type": "string"},
                        "limit": {"type": "integer", "minimum": 1, "maximum": 10},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_response_advise,
                "source": PACK_NAME,
            },
        ]

    @hookimpl
    def register_cli_commands(self, subparsers: Any) -> list[str]:
        """Attach the `commands` CLI subcommand tree onto the root microkernel parser."""
        import json as _json

        from tqr_domain_commands.advisor import advise_engineering_response

        p_cmd = subparsers.add_parser(
            "commands-atlas",
            help="Query command atlas, quarantine checks, and engineering response advisor.",
        )
        p_cmd.add_argument("--json", action="store_true", dest="as_json")

        def _handle_root(args: Any) -> int:
            payload = {
                "pack": PACK_NAME,
                "version": PACK_VERSION,
                "atlas_count": len(COMMAND_ATLAS),
                "quarantine_rules_count": len(QUARANTINE_RULES),
            }
            print(_json.dumps(payload, indent=2) if getattr(args, "as_json", False) else f"commands v{PACK_VERSION}")
            return 0

        p_cmd.set_defaults(func=_handle_root)
        c_sub = p_cmd.add_subparsers(dest="commands_action")

        p_ra = c_sub.add_parser(
            "response-advise",
            help="Advise engineering response archetype, Diataxis quadrant, house style, and CLI.",
        )
        p_ra.add_argument("query", help="Engineering topic or request.")
        p_ra.add_argument("--archetype", default=None)
        p_ra.add_argument("--quadrant", default=None)
        p_ra.add_argument("--house", default=None)
        p_ra.add_argument("--limit", type=int, default=4)
        p_ra.add_argument("--json", action="store_true", dest="as_json")

        def _handle_ra(args: Any) -> int:
            res = advise_engineering_response(
                args.query,
                archetype=args.archetype,
                quadrant=args.quadrant,
                house_profile=args.house,
                cli_limit=args.limit,
            )
            if getattr(args, "as_json", False):
                print(_json.dumps(res, indent=2))
            else:
                print(
                    f"[{res['archetype']['id']}] {res['diataxis_quadrant']['id']} / "
                    f"{res['editorial_house']['id']}"
                )
            return 0

        p_ra.set_defaults(func=_handle_ra)
        return ["commands-atlas"]

    @hookimpl
    def register_fastapi_routers(self) -> list[Any]:
        """Mount the /api/v1/packs/commands/{status,atlas} HTTP router."""
        router = _build_fastapi_router()
        return [(PACK_NAME, router)] if router is not None else []

    @hookimpl
    def register_workbench_views(self) -> list[dict[str, Any]]:
        """Register the Commands Workbench navigation tab."""
        return [
            {
                "id": "pack-commands",
                "label": "Commands",
                "route": "#view=pack-commands",
                "endpoint": "/api/v1/packs/commands/status",
                "pack": PACK_NAME,
                "description": (
                    "Curated CLI/MCP command atlas, prefix-matchability checks, "
                    "and 17 quarantine rules."
                ),
            }
        ]

    @hookimpl
    def register_palace_wings(self) -> list[dict[str, Any]]:
        """Declare the dynamic Commands knowledge wing and canonical 8-field tunnels."""
        return [
            {
                "id": "commands",
                "name": "Commands Wing",
                "pack": PACK_NAME,
                "tier": "public",
                "halls": [
                    "evidentiary",
                    "verification_gate",
                    "mnemonic_index",
                    "algedonic_bypass",
                ],
                "tunnels": [dict(tunnel) for tunnel in COMMANDS_PALACE_TUNNELS],
                "description": "Deterministic CLI/MCP command atlas and 17 shell quarantine rules.",
            }
        ]

    @hookimpl
    def register_data_vaults(self) -> list[dict[str, Any]]:
        """Declare the read-only commands_fts SQLite vault descriptor."""
        return [
            {
                "id": "commands-fts-vault",
                "vault_id": "commands-fts-vault",
                "pack": PACK_NAME,
                "tier": "public",
                "kind": "command-atlas-fts5",
                "engine": "sqlite-fts5",
                "source_index": "commands_fts",
                "source_relpath": "var/indexes/commands_fts.db",
                "read_only": True,
                "storage_scope": "local-xdg-data",
                "relative_path": "vaults/commands",
                "description": "Read-only SQLite FTS5 curated command atlas and recovery index.",
            }
        ]

    @hookimpl
    def register_command_advisor(self) -> list[dict[str, Any]]:
        """Expose curated command recipes to the harness-pack/v1.1 command advisor hook."""
        return [
            {
                "command_id": recipe.id,
                "command": recipe.command,
                "pack": PACK_NAME,
                "category": recipe.category,
                "quarantined": False,
                "replacement": recipe.replaces_pattern or "",
                "tags": list(recipe.tags),
                "description": recipe.summary,
            }
            for recipe in COMMAND_ATLAS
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
                "id": "commands-line",
                "line_id": "commands-line",
                "name": "commands-line",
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
        """Return the declarative command advisory and quarantine workflow formula."""
        return [
            {
                "id": "commands_flow",
                "pack": PACK_NAME,
                "spec": "workflows/commands_flow.yaml",
                "protocol": PACK_PROTOCOL,
                "stages": ["advise", "quarantine-check", "approve"],
            }
        ]
