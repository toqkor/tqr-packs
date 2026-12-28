"""Typed single-word uppercase control directive and command-verb lexicon.

Provides 240 canonical, strictly typed control directives across 12 orthogonal
categories covering bidirectional Agent <-> Harness <-> Script communication.
Pure Python 3.11+ standard library with zero external runtime dependencies.
"""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from dataclasses import dataclass
from enum import StrEnum
from typing import Any

TOKEN_PATTERN = re.compile(r"^[A-Z][A-Z0-9]*(?:_[A-Z0-9]+){0,2}$")
SINGLE_WORD_MIN_RATIO = 0.85


class Direction(StrEnum):
    """Flow direction for a control directive across Agent, Harness, and Script."""

    AI_TO_CODE = "ai_to_code"
    CODE_TO_AI = "code_to_ai"
    BIDIRECTIONAL = "bidirectional"


class DirectiveKind(StrEnum):
    """Syntactic and behavioral class of a control directive."""

    IMPERATIVE = "imperative"
    VERDICT = "verdict"
    STATE = "state"
    GATE = "gate"
    FLOW = "flow"
    FAULT = "fault"
    MODIFIER = "modifier"
    PROTOCOL = "protocol"


class DirectiveCategory(StrEnum):
    """Twelve orthogonal functional categories organizing the directive lexicon."""

    EXECUTION = "execution"
    FILESYSTEM = "filesystem"
    SEARCH_DATA = "search_data"
    VERIFICATION = "verification"
    CODEC_TRANSFORM = "codec_transform"
    LIFECYCLE_OPS = "lifecycle_ops"
    ORCHESTRATION = "orchestration"
    VERDICTS = "verdicts"
    STATES = "states"
    GATES_SAFETY = "gates_safety"
    FAULTS = "faults"
    WIRE_MODIFIERS = "wire_modifiers"


class ScalarType(StrEnum):
    """Strict scalar value types for typed key=value slots on wire frames."""

    STR = "str"
    INT = "int"
    FLOAT = "float"
    BOOL = "bool"
    PATH = "path"
    HEX_HASH = "hex_hash"
    EXIT_CODE = "exit_code"
    DURATION_MS = "duration_ms"
    RATIO = "ratio"
    DIRECTIVE_REF = "directive_ref"
    ENUM = "enum"


@dataclass(frozen=True, slots=True)
class ParamSpec:
    """Typed slot definition attached to a DirectiveSpec."""

    name: str
    scalar_type: ScalarType
    required: bool = False
    enum_values: tuple[str, ...] = ()
    description: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Serialize ParamSpec into a deterministic JSON-compatible mapping."""
        data: dict[str, Any] = {
            "name": self.name,
            "type": str(self.scalar_type),
            "required": self.required,
            "description": self.description,
        }
        if self.enum_values:
            data["enum_values"] = list(self.enum_values)
        return data


@dataclass(frozen=True, slots=True)
class DirectiveSpec:
    """Immutable specification of one typed uppercase control directive."""

    token: str
    kind: DirectiveKind
    category: DirectiveCategory
    direction: Direction
    actors: tuple[str, str]
    summary: str
    typed_params: tuple[ParamSpec, ...] = ()
    replies: tuple[str, ...] = ()
    replaces: tuple[str, ...] = ()
    tier: str = "core"
    example: str = ""

    @property
    def word_count(self) -> int:
        """Return the number of underscore-separated lexical parts."""
        return self.token.count("_") + 1

    def to_dict(self) -> dict[str, Any]:
        """Serialize DirectiveSpec into a deterministic JSON-compatible dictionary."""
        return {
            "token": self.token,
            "word_count": self.word_count,
            "kind": str(self.kind),
            "category": str(self.category),
            "direction": str(self.direction),
            "actors": list(self.actors),
            "summary": self.summary,
            "typed_params": [param.to_dict() for param in self.typed_params],
            "replies": list(self.replies),
            "replaces": list(self.replaces),
            "tier": self.tier,
            "example": self.example,
        }


# Reusable typed parameter definitions for consistent cross-directive schemas.
_P_TARGET = ParamSpec("target", ScalarType.PATH, False, (), "Target path, module, or resource")
_P_PATH = ParamSpec("path", ScalarType.PATH, False, (), "Filesystem path")
_P_DST = ParamSpec("dst", ScalarType.PATH, False, (), "Destination path")
_P_QUERY = ParamSpec("query", ScalarType.STR, False, (), "Search query or selector")
_P_MODE = ParamSpec(
    "mode",
    ScalarType.ENUM,
    False,
    ("DRY_RUN", "LIVE_RUN", "STRICT", "READ_ONLY", "SANDBOXED", "ATOMIC"),
    "Execution safety modifier",
)
_P_DOOR = ParamSpec(
    "door",
    ScalarType.ENUM,
    False,
    ("ONE_WAY_DOOR", "TWO_WAY_DOOR"),
    "Reversibility door classification",
)
_P_SEV = ParamSpec(
    "severity",
    ScalarType.ENUM,
    False,
    ("LOW", "MEDIUM", "HIGH", "CRITICAL"),
    "Severity level",
)
_P_COUNT = ParamSpec("count", ScalarType.INT, False, (), "Item, finding, or test count")
_P_LIMIT = ParamSpec("limit", ScalarType.INT, False, (), "Upper result or character bound")
_P_ACTUAL = ParamSpec("actual", ScalarType.INT, False, (), "Measured count or size")
_P_START = ParamSpec("start", ScalarType.INT, False, (), "Start line or offset (1-indexed)")
_P_END = ParamSpec("end", ScalarType.INT, False, (), "End line or offset (inclusive)")
_P_RC = ParamSpec("rc", ScalarType.EXIT_CODE, False, (), "Process exit code")
_P_MS = ParamSpec("ms", ScalarType.DURATION_MS, False, (), "Elapsed or timeout milliseconds")
_P_SHA = ParamSpec("sha256", ScalarType.HEX_HASH, False, (), "SHA-256 hex digest or prefix")
_P_RATIO = ParamSpec("ratio", ScalarType.RATIO, False, (), "Normalized ratio in [0.0, 1.0]")
_P_SCORE = ParamSpec("score", ScalarType.FLOAT, False, (), "Numeric score or metric")
_P_OK = ParamSpec("ok", ScalarType.BOOL, False, (), "Boolean pass flag")
_P_ROLE = ParamSpec("role", ScalarType.STR, False, (), "Agent, worker, or actor role")
_P_ACTOR = ParamSpec("actor", ScalarType.STR, False, (), "Acting entity or approver")
_P_RULE = ParamSpec("rule", ScalarType.STR, False, (), "Rule or policy identifier")
_P_REASON = ParamSpec("reason", ScalarType.STR, False, (), "Compact reason or fault code")
_P_GEN = ParamSpec("gen", ScalarType.STR, False, (), "Atomic generation identifier")
_P_KEY = ParamSpec("key", ScalarType.STR, False, (), "Cache, config, or registry key")
_P_TAG = ParamSpec("tag", ScalarType.STR, False, (), "Version or release tag")
_P_REF = ParamSpec("ref", ScalarType.DIRECTIVE_REF, False, (), "Referenced directive token")
_P_ATTEMPT = ParamSpec("attempt", ScalarType.INT, False, (), "Retry attempt number")
_P_LINES = ParamSpec("lines", ScalarType.INT, False, (), "Line count")
_P_CHARS = ParamSpec("chars", ScalarType.INT, False, (), "Character count")
_P_VER = ParamSpec("version", ScalarType.STR, False, (), "SemVer or schema version")
_P_PERM = ParamSpec("perm", ScalarType.STR, False, (), "Octal POSIX file mode")

_R_EXEC = ("OK", "PASS", "FAIL", "ERR", "TIMEOUT", "BLOCK")
_R_FS = ("OK", "WRITTEN", "UPDATED", "CREATED", "DELETED", "ERR", "PERM_ERR", "MISSING")
_R_SEARCH = ("OK", "CACHE_HIT", "CACHE_MISS", "MISSING", "ERR")
_R_VERIFY = ("PASS", "FAIL", "VERIFIED", "UNVERIFIED", "WARN", "DRIFT", "BLOCK", "ERR")
_R_TRANSFORM = ("OK", "DONE", "REDACTED", "SYNTAX_ERR", "SCHEMA_ERR", "ERR")
_R_LIFECYCLE = ("OK", "DONE", "SYNCED", "HEALED", "SEALED", "WAIT_HUMAN", "BLOCK", "ERR")
_R_ORCH = ("ACK", "READY", "RUNNING", "WAITING", "DONE", "KILLED", "TIMEOUT", "ERR")
_R_NONE: tuple[str, ...] = ()

# Shorthand tuple format:
# (token, kind, category, direction, actors, summary, params, replies, replaces, tier, example)
_RAW_SPECS: tuple[
    tuple[
        str,
        DirectiveKind,
        DirectiveCategory,
        Direction,
        tuple[str, str],
        str,
        tuple[ParamSpec, ...],
        tuple[str, ...],
        tuple[str, ...],
        str,
        str,
    ],
    ...,
] = (
    # --- 1. EXECUTION (14) ---
    ("EXEC", DirectiveKind.IMPERATIVE, DirectiveCategory.EXECUTION, Direction.AI_TO_CODE, ("agent", "runner"), "Execute command or tool directly without shell expansion.", (_P_TARGET, _P_MODE, _P_MS), _R_EXEC, ("run command", "execute process", "invoke binary"), "core", "@@EXEC target=pytest mode=SANDBOXED"),
    ("RUN", DirectiveKind.IMPERATIVE, DirectiveCategory.EXECUTION, Direction.AI_TO_CODE, ("agent", "runner"), "Run registered workflow, target, or task entrypoint.", (_P_TARGET, _P_MODE, _P_MS), _R_EXEC, ("run workflow", "start job", "execute target"), "core", "@@RUN target=ci-gate mode=STRICT"),
    ("BUILD", DirectiveKind.IMPERATIVE, DirectiveCategory.EXECUTION, Direction.AI_TO_CODE, ("agent", "runner"), "Build package, wheel, binary, or distribution artifact.", (_P_TARGET, _P_MODE), _R_EXEC, ("build artifact", "package wheel", "cargo build"), "core", "@@BUILD target=pkg mode=STRICT"),
    ("COMPILE", DirectiveKind.IMPERATIVE, DirectiveCategory.EXECUTION, Direction.AI_TO_CODE, ("agent", "runner"), "Compile source files, genome manifest, or bytecode.", (_P_TARGET, _P_MODE), _R_EXEC, ("compile genome", "py_compile", "compile source"), "core", "@@COMPILE target=pack.toml"),
    ("TEST", DirectiveKind.IMPERATIVE, DirectiveCategory.EXECUTION, Direction.AI_TO_CODE, ("agent", "runner"), "Run automated unit, contract, or integration test suite.", (_P_TARGET, _P_MODE, _P_MS), _R_EXEC, ("run pytest", "execute tests", "unittest discover"), "core", "@@TEST target=tests/ mode=STRICT"),
    ("BENCH", DirectiveKind.IMPERATIVE, DirectiveCategory.EXECUTION, Direction.AI_TO_CODE, ("agent", "runner"), "Execute deterministic latency or conformance benchmark.", (_P_TARGET, _P_COUNT, _P_MS), ("PASS", "FAIL", "OK", "ERR"), ("run benchmark", "measure performance"), "operational", "@@BENCH target=suite count=5"),
    ("FUZZ", DirectiveKind.IMPERATIVE, DirectiveCategory.EXECUTION, Direction.AI_TO_CODE, ("agent", "runner"), "Run seeded property or fuzz verification harness.", (_P_TARGET, _P_COUNT, _P_MS), ("PASS", "FAIL", "ERR", "TIMEOUT"), ("run fuzz gate", "property fuzzing"), "operational", "@@FUZZ target=parser count=200"),
    ("FORMAT", DirectiveKind.IMPERATIVE, DirectiveCategory.EXECUTION, Direction.AI_TO_CODE, ("agent", "runner"), "Format source code to canonical style rules.", (_P_TARGET, _P_MODE), ("OK", "CLEAN", "DIRTY", "WRITTEN", "ERR"), ("ruff format", "autoformat code"), "core", "@@FORMAT target=src/ mode=DRY_RUN"),
    ("LINT", DirectiveKind.IMPERATIVE, DirectiveCategory.EXECUTION, Direction.AI_TO_CODE, ("agent", "runner"), "Run static lint checks across source or docs.", (_P_TARGET, _P_MODE), _R_VERIFY, ("ruff check", "run linter", "static lint"), "core", "@@LINT target=src/ mode=STRICT"),
    ("TYPECHECK", DirectiveKind.IMPERATIVE, DirectiveCategory.EXECUTION, Direction.AI_TO_CODE, ("agent", "runner"), "Run strict static type verification across modules.", (_P_TARGET, _P_MODE), _R_VERIFY, ("mypy strict", "static type check"), "core", "@@TYPECHECK target=src/ mode=STRICT"),
    ("PROBE", DirectiveKind.IMPERATIVE, DirectiveCategory.EXECUTION, Direction.AI_TO_CODE, ("agent", "runner"), "Run lightweight read-only liveness or readiness probe.", (_P_TARGET, _P_MS), ("HEALTHY", "DEGRADED", "BROKEN", "TIMEOUT", "OK"), ("health check", "probe endpoint"), "core", "@@PROBE target=service ms=1000"),
    ("SCRIPT", DirectiveKind.IMPERATIVE, DirectiveCategory.EXECUTION, Direction.AI_TO_CODE, ("agent", "runner"), "Execute verified standalone script file under scratch or scripts.", (_P_PATH, _P_MODE, _P_MS), _R_EXEC, ("run python script", "execute script file"), "operational", "@@SCRIPT path=scripts/check.py"),
    ("PROFILE", DirectiveKind.IMPERATIVE, DirectiveCategory.EXECUTION, Direction.AI_TO_CODE, ("agent", "runner"), "Capture CPU, memory, or token-budget execution profile.", (_P_TARGET, _P_MS), ("OK", "DONE", "ERR"), ("profile latency", "profile hot path"), "operational", "@@PROFILE target=codec ms=500"),
    ("TRACE", DirectiveKind.IMPERATIVE, DirectiveCategory.EXECUTION, Direction.AI_TO_CODE, ("agent", "runner"), "Record bounded execution trace for root-cause analysis.", (_P_TARGET, _P_LIMIT), ("OK", "DONE", "MORE", "ERR"), ("trace execution", "collect call trace"), "operational", "@@TRACE target=runner limit=50"),
    # --- 2. FILESYSTEM (16) ---
    ("READ", DirectiveKind.IMPERATIVE, DirectiveCategory.FILESYSTEM, Direction.AI_TO_CODE, ("agent", "runner"), "Read bounded line window from a file without mutation.", (_P_PATH, _P_START, _P_END), ("OK", "MORE", "MISSING", "PERM_ERR", "IO_ERR"), ("read file", "view file", "open bounded lines"), "core", "@@READ path=pack.toml start=1 end=40"),
    ("WRITE", DirectiveKind.IMPERATIVE, DirectiveCategory.FILESYSTEM, Direction.AI_TO_CODE, ("agent", "runner"), "Write complete file contents atomically to target path.", (_P_PATH, _P_MODE, _P_SHA), _R_FS, ("write file", "create or overwrite file"), "core", "@@WRITE path=src/mod.py mode=ATOMIC"),
    ("EDIT", DirectiveKind.IMPERATIVE, DirectiveCategory.FILESYSTEM, Direction.AI_TO_CODE, ("agent", "runner"), "Apply targeted in-place replacement to an existing file.", (_P_PATH, _P_LINES), _R_FS, ("edit file", "replace content"), "core", "@@EDIT path=src/mod.py lines=6"),
    ("PATCH", DirectiveKind.IMPERATIVE, DirectiveCategory.FILESYSTEM, Direction.AI_TO_CODE, ("agent", "runner"), "Apply minimal verified diff patch to target path.", (_P_PATH, _P_LINES, _P_SHA), _R_FS, ("apply patch", "patch file"), "core", "@@PATCH path=src/mod.py lines=12"),
    ("APPEND", DirectiveKind.IMPERATIVE, DirectiveCategory.FILESYSTEM, Direction.AI_TO_CODE, ("agent", "runner"), "Append immutable log or ledger record to file tail.", (_P_PATH, _P_LINES), _R_FS, ("append record", "append wal line"), "operational", "@@APPEND path=wal.jsonl lines=1"),
    ("CREATE", DirectiveKind.IMPERATIVE, DirectiveCategory.FILESYSTEM, Direction.AI_TO_CODE, ("agent", "runner"), "Create new file or resource failing if target exists.", (_P_PATH, _P_MODE), _R_FS, ("create new file", "touch resource"), "core", "@@CREATE path=src/new.py"),
    ("DELETE", DirectiveKind.IMPERATIVE, DirectiveCategory.FILESYSTEM, Direction.AI_TO_CODE, ("agent", "runner"), "Delete scoped file after verifying safety bounds.", (_P_PATH, _P_DOOR), ("DELETED", "BLOCK", "WAIT_HUMAN", "MISSING", "ERR"), ("remove file", "rm file", "delete artifact"), "core", "@@DELETE path=tmp/stale.txt door=TWO_WAY_DOOR"),
    ("MKDIR", DirectiveKind.IMPERATIVE, DirectiveCategory.FILESYSTEM, Direction.AI_TO_CODE, ("agent", "runner"), "Create directory hierarchy idempotently.", (_P_PATH, _P_PERM), ("CREATED", "OK", "PERM_ERR", "IO_ERR"), ("mkdir -p", "create directory"), "operational", "@@MKDIR path=docs/ perm=0755"),
    ("RMDIR", DirectiveKind.IMPERATIVE, DirectiveCategory.FILESYSTEM, Direction.AI_TO_CODE, ("agent", "runner"), "Remove empty directory safely.", (_P_PATH,), ("DELETED", "BLOCK", "IO_ERR", "MISSING"), ("remove empty directory", "rmdir"), "operational", "@@RMDIR path=tmp/empty"),
    ("COPY", DirectiveKind.IMPERATIVE, DirectiveCategory.FILESYSTEM, Direction.AI_TO_CODE, ("agent", "runner"), "Copy source file to destination path cleanly.", (_P_PATH, _P_DST), ("OK", "WRITTEN", "MISSING", "IO_ERR"), ("cp file", "copy artifact"), "operational", "@@COPY path=a.json dst=b.json"),
    ("MOVE", DirectiveKind.IMPERATIVE, DirectiveCategory.FILESYSTEM, Direction.AI_TO_CODE, ("agent", "runner"), "Move or rename path atomically via POSIX replace.", (_P_PATH, _P_DST, _P_MODE), ("OK", "UPDATED", "MISSING", "IO_ERR"), ("mv file", "atomic rename", "os.replace"), "operational", "@@MOVE path=tmp.json dst=final.json mode=ATOMIC"),
    ("LINK", DirectiveKind.IMPERATIVE, DirectiveCategory.FILESYSTEM, Direction.AI_TO_CODE, ("agent", "runner"), "Create or flip symbolic link atomically.", (_P_PATH, _P_DST), ("OK", "UPDATED", "IO_ERR"), ("symlink", "ln -sfn", "flip generation link"), "operational", "@@LINK path=gen-0005 dst=current"),
    ("CHMOD", DirectiveKind.IMPERATIVE, DirectiveCategory.FILESYSTEM, Direction.AI_TO_CODE, ("agent", "runner"), "Set strict POSIX file permissions such as 0600 or 0755.", (_P_PATH, _P_PERM), ("OK", "BLOCK", "PERM_ERR"), ("chmod 0600", "set permissions"), "operational", "@@CHMOD path=secrets.env perm=0600"),
    ("ARCHIVE", DirectiveKind.IMPERATIVE, DirectiveCategory.FILESYSTEM, Direction.AI_TO_CODE, ("agent", "runner"), "Pack files into a deterministic release or backup archive.", (_P_TARGET, _P_DST, _P_SHA), ("OK", "EXPORTED", "IO_ERR"), ("create tarball", "archive bundle"), "operational", "@@ARCHIVE target=bundle/ dst=bundle.tar.gz"),
    ("UNPACK", DirectiveKind.IMPERATIVE, DirectiveCategory.FILESYSTEM, Direction.AI_TO_CODE, ("agent", "runner"), "Extract archive safely blocking path traversal.", (_P_PATH, _P_DST), ("OK", "BLOCK", "IO_ERR"), ("extract archive", "untar safely"), "operational", "@@UNPACK path=bundle.tar.gz dst=stage/"),
    ("TRUNCATE", DirectiveKind.IMPERATIVE, DirectiveCategory.FILESYSTEM, Direction.BIDIRECTIONAL, ("any", "any"), "Bound payload or output cleanly within character ceiling.", (_P_TARGET, _P_LIMIT), ("OK", "DONE", "BUDGET_CAP"), ("truncate output", "enforce 8000 char ceiling"), "core", "@@TRUNCATE target=hook limit=8000"),
    # --- 3. SEARCH_DATA (21) ---
    ("FIND", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.AI_TO_CODE, ("agent", "runner"), "Locate files by name or bounded directory pattern.", (_P_TARGET, _P_QUERY, _P_LIMIT), _R_SEARCH, ("find_by_name", "find files"), "core", "@@FIND target=src/ query=*.py limit=50"),
    ("GREP", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.AI_TO_CODE, ("agent", "runner"), "Search bounded text patterns across workspace files.", (_P_TARGET, _P_QUERY, _P_LIMIT), _R_SEARCH, ("grep_search", "rg_search", "pattern match"), "core", "@@GREP target=src/ query=hookimpl limit=20"),
    ("SCAN", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.AI_TO_CODE, ("agent", "runner"), "Scan files or streams for security or invariant hits.", (_P_TARGET, _P_MODE), _R_VERIFY, ("scan bytes", "security scan", "gate0 scan"), "core", "@@SCAN target=repo/ mode=STRICT"),
    ("QUERY", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.AI_TO_CODE, ("agent", "runner"), "Execute read-only structured query against vault or store.", (_P_TARGET, _P_QUERY, _P_LIMIT), _R_SEARCH, ("sql query", "vault query", "query docs"), "core", "@@QUERY target=vault query=framing limit=10"),
    ("SEARCH", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.AI_TO_CODE, ("agent", "runner"), "Run ranked FTS5, palace, or web search with result cap.", (_P_TARGET, _P_QUERY, _P_LIMIT), _R_SEARCH, ("vault_search", "palace_search", "search_web"), "core", "@@SEARCH target=palace query=codecs limit=10"),
    ("LOOKUP", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.AI_TO_CODE, ("agent", "runner"), "Fetch single canonical entry by exact key or token.", (_P_KEY, _P_TARGET), _R_SEARCH, ("lexicon lookup", "registry lookup"), "core", "@@LOOKUP key=VERIFY target=lexicon"),
    ("LIST", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.AI_TO_CODE, ("agent", "runner"), "List bounded collection items, packs, tools, or directories.", (_P_TARGET, _P_LIMIT), ("OK", "MISSING", "ERR"), ("list_dir", "list packs", "list tools"), "core", "@@LIST target=packs limit=50"),
    ("COUNT", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.AI_TO_CODE, ("agent", "runner"), "Return exact cardinality of lines, files, or records.", (_P_TARGET,), ("OK", "MISSING", "ERR"), ("wc -l", "count entries"), "operational", "@@COUNT target=tests/"),
    ("INDEX", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.AI_TO_CODE, ("agent", "runner"), "Build or refresh read-only FTS5 or symbol search index.", (_P_TARGET, _P_MODE), ("OK", "DONE", "ERR"), ("build code graph", "index corpus"), "operational", "@@INDEX target=src/ mode=READ_ONLY"),
    ("FETCH", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.AI_TO_CODE, ("agent", "runner"), "Retrieve remote or local resource under explicit timeout.", (_P_TARGET, _P_MS), ("OK", "CACHE_HIT", "TIMEOUT", "NET_ERR", "BLOCK"), ("http get", "fetch resource"), "operational", "@@FETCH target=schema.json ms=5000"),
    ("EXTRACT", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.AI_TO_CODE, ("agent", "runner"), "Extract structured symbols, facts, or frames from raw input.", (_P_TARGET, _P_LIMIT), ("OK", "DONE", "SYNTAX_ERR", "ERR"), ("extract symbols", "extract topics"), "core", "@@EXTRACT target=stdout.log limit=20"),
    ("PARSE", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.AI_TO_CODE, ("agent", "runner"), "Parse structured text into typed records or AST nodes.", (_P_TARGET, _P_MODE), ("OK", "SYNTAX_ERR", "SCHEMA_ERR", "ERR"), ("parse json", "parse frame", "ast parse"), "core", "@@PARSE target=frame.dirc mode=STRICT"),
    ("COMPRESS", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.AI_TO_CODE, ("agent", "runner"), "Compress verbose prose or output into minimal tokens.", (_P_TARGET, _P_RATIO, _P_LIMIT), ("OK", "DONE", "ERR"), ("compress context", "skeletonize prompt"), "core", "@@COMPRESS target=log.txt limit=8000"),
    ("RENDER", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.AI_TO_CODE, ("agent", "runner"), "Render deterministic template, prompt block, or view.", (_P_TARGET, _P_LIMIT), ("OK", "DONE", "ERR"), ("render html", "render prompt block"), "operational", "@@RENDER target=prompt limit=3600"),
    ("EXPORT", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.AI_TO_CODE, ("agent", "runner"), "Export clean-room bundle, logs, or portable distribution.", (_P_TARGET, _P_DST, _P_MODE), ("EXPORTED", "BLOCK", "LEAK_ERR", "ERR"), ("export portable", "export logs"), "core", "@@EXPORT target=bundle dst=out/ mode=DRY_RUN"),
    ("IMPORT", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.AI_TO_CODE, ("agent", "runner"), "Ingest validated external data or bundle through intake.", (_P_PATH, _P_MODE), ("OK", "BLOCK", "SCHEMA_ERR", "ERR"), ("import bundle", "load fixture"), "operational", "@@IMPORT path=seed.json mode=STRICT"),
    ("MOUNT", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.AI_TO_CODE, ("agent", "runner"), "Mount read-only data vault or plugin adapter dynamically.", (_P_TARGET, _P_MODE), ("OK", "BLOCK", "MISSING", "ERR"), ("mount vault", "mount fts5 read-only"), "operational", "@@MOUNT target=vaults/directives mode=READ_ONLY"),
    ("UNMOUNT", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.AI_TO_CODE, ("agent", "runner"), "Detach mounted vault or runtime adapter cleanly.", (_P_TARGET,), ("OK", "DONE", "ERR"), ("unmount vault", "detach adapter"), "operational", "@@UNMOUNT target=vaults/directives"),
    ("SAMPLE", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.AI_TO_CODE, ("agent", "runner"), "Return bounded representative sample without full scan.", (_P_TARGET, _P_COUNT), ("OK", "MISSING", "ERR"), ("head -n", "sample rows"), "operational", "@@SAMPLE target=dataset.jsonl count=5"),
    ("SPILL", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.CODE_TO_AI, ("runner", "agent"), "Spill verbose stdout to content-addressed store and emit digest.", (_P_TARGET, _P_SHA, _P_LINES, _P_CHARS), ("OK", "RECEIPT", "MORE"), ("spill raw log", "cas spill pointer"), "core", "@@SPILL target=pytest sha256=9f86d081884c lines=420"),
    ("SLICE", DirectiveKind.IMPERATIVE, DirectiveCategory.SEARCH_DATA, Direction.AI_TO_CODE, ("agent", "runner"), "Fetch exact line slice from a spilled content-addressed artifact.", (_P_SHA, _P_START, _P_END), ("OK", "MISSING", "ERR"), ("read spilled slice", "fetch cas line window"), "core", "@@SLICE sha256=9f86d081884c start=38 end=52"),
    # --- 4. VERIFICATION (21) ---
    ("VERIFY", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.AI_TO_CODE, ("agent", "runner"), "Verify cryptographic chain, contract, or postcondition independently.", (_P_TARGET, _P_SHA, _P_MODE), _R_VERIFY, ("verify integrity", "verify chain", "verify receipt"), "core", "@@VERIFY target=wal.jsonl mode=STRICT"),
    ("VALIDATE", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.AI_TO_CODE, ("agent", "runner"), "Validate manifest or payload against JSON Schema contract.", (_P_TARGET, _P_MODE), _R_VERIFY, ("schema validate", "ofs-validate", "config validate"), "core", "@@VALIDATE target=factory.yaml mode=STRICT"),
    ("AUDIT", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.AI_TO_CODE, ("agent", "runner"), "Run multi-layer security, publish, or compliance audit.", (_P_TARGET, _P_MODE), _R_VERIFY, ("publish-audit", "security audit", "eloquence audit"), "core", "@@AUDIT target=pack/ mode=STRICT"),
    ("CHECK", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.AI_TO_CODE, ("agent", "runner"), "Run fast deterministic invariant or version parity check.", (_P_TARGET, _P_MODE), _R_VERIFY, ("versions check", "drift check", "quick check"), "core", "@@CHECK target=versions mode=STRICT"),
    ("SCREEN", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.AI_TO_CODE, ("agent", "gate"), "Screen command or text against Gate-0 pre-flight rules.", (_P_TARGET, _P_MODE), ("ALLOW", "DENY", "BLOCK", "QUARANTINE", "WARN"), ("pre-flight screen", "quarantine check"), "core", "@@SCREEN target=cmd mode=STRICT"),
    ("INSPECT", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.AI_TO_CODE, ("agent", "runner"), "Inspect metadata, genotype, or state without side effects.", (_P_TARGET,), ("OK", "HEALTHY", "DRIFT", "MISSING", "ERR"), ("config_inspect", "artifacts_inspect"), "core", "@@INSPECT target=config.toml"),
    ("DIAGNOSE", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.AI_TO_CODE, ("agent", "runner"), "Diagnose failure cause across logs, services, and locks.", (_P_TARGET,), ("HEALTHY", "DEGRADED", "BROKEN", "DRIFT", "OK"), ("maint_diagnose", "root cause diagnosis"), "core", "@@DIAGNOSE target=runtime"),
    ("DOCTOR", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.AI_TO_CODE, ("agent", "runner"), "Run full ecosystem doctor across config, skills, and kernel.", (_P_MODE,), ("HEALTHY", "DEGRADED", "BROKEN", "PASS", "FAIL"), ("tqr doctor", "harness_doctor"), "core", "@@DOCTOR mode=STRICT"),
    ("DIFF", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.AI_TO_CODE, ("agent", "runner"), "Compute structural, SemVer, or file diff between revisions.", (_P_PATH, _P_DST), ("CLEAN", "DIRTY", "DRIFT", "OK", "ERR"), ("git diff", "semver diff"), "core", "@@DIFF path=v1.json dst=v2.json"),
    ("HASH", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.AI_TO_CODE, ("agent", "runner"), "Compute deterministic SHA-256 digest of file or payload.", (_P_TARGET,), ("OK", "RECEIPT", "MISSING", "ERR"), ("sha256sum", "compute digest"), "core", "@@HASH target=pack.toml"),
    ("SIGN", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.AI_TO_CODE, ("agent", "runner"), "Attach hash-chained or HMAC signature to attestation record.", (_P_TARGET, _P_SHA), ("SEALED", "RECEIPT", "AUTH_ERR", "ERR"), ("sign receipt", "hmac sign"), "operational", "@@SIGN target=receipt.json"),
    ("SEAL", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.AI_TO_CODE, ("agent", "runner"), "Seal immutable release receipt or holdout manifest digest.", (_P_TARGET, _P_SHA), ("SEALED", "RECEIPT", "BLOCK", "ERR"), ("seal release", "seal skills-lock"), "core", "@@SEAL target=PUBLISH_RECEIPT.json"),
    ("ATTEST", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.BIDIRECTIONAL, ("any", "any"), "Emit verifiable provenance attestation linking artifact and check.", (_P_TARGET, _P_SHA, _P_OK), ("RECEIPT", "VERIFIED", "ERR"), ("emit attestation", "supply-chain attest"), "operational", "@@ATTEST target=wheel sha256=e3b0c44298fc ok=true"),
    ("PROVE", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.AI_TO_CODE, ("agent", "runner"), "Prove acyclicity, Bernstein disjointness, or fixed-point law.", (_P_TARGET, _P_MODE), ("PASS", "FAIL", "VERIFIED", "CYCLE_ERR", "CONFLICT"), ("prove disjointness", "kahn toposort"), "operational", "@@PROVE target=wave.json mode=STRICT"),
    ("COMPARE", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.AI_TO_CODE, ("agent", "runner"), "Compare paired candidates or baseline versus target metrics.", (_P_PATH, _P_DST, _P_SCORE), ("OK", "PASS", "FAIL", "DRIFT"), ("paired comparison", "ab compare"), "operational", "@@COMPARE path=base.json dst=cand.json"),
    ("SCORE", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.AI_TO_CODE, ("agent", "runner"), "Compute deterministic rubric, quality, or complexity score.", (_P_TARGET, _P_SCORE), ("OK", "PASS", "FAIL"), ("score rubric", "compute quality score"), "operational", "@@SCORE target=docs/README.md"),
    ("RANK", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.AI_TO_CODE, ("agent", "runner"), "Rank alternatives deterministically via MCDA TOPSIS and VIKOR.", (_P_TARGET, _P_COUNT), ("OK", "DONE", "SCHEMA_ERR"), ("decision_mcda_rank", "rank options"), "operational", "@@RANK target=options.json count=4"),
    ("CLASSIFY", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.AI_TO_CODE, ("agent", "gate"), "Classify reversibility door type, risk tier, or register.", (_P_TARGET, _P_DOOR), ("ONE_WAY_DOOR", "TWO_WAY_DOOR", "OK", "ERR"), ("classify door", "classify risk"), "core", "@@CLASSIFY target=release"),
    ("ADVISE", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.AI_TO_CODE, ("agent", "runner"), "Retrieve curated verified recipes or guidance for a query.", (_P_QUERY, _P_LIMIT), ("OK", "MISSING", "ERR"), ("commands_advise", "advise recipe"), "core", "@@ADVISE query=audit limit=3"),
    ("ADJUDICATE", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.AI_TO_CODE, ("agent", "gate"), "Solve Dung grounded argumentation over conflicting proposals.", (_P_TARGET,), ("APPROVE", "REJECT", "ABSTAIN", "OK", "CONFLICT"), ("decision_adjudicate", "solve grounded extension"), "operational", "@@ADJUDICATE target=debate.json"),
    ("REVIEW", DirectiveKind.IMPERATIVE, DirectiveCategory.VERIFICATION, Direction.AI_TO_CODE, ("agent", "agent"), "Request independent read-only review enforcing author != verifier.", (_P_TARGET, _P_ROLE), ("APPROVE", "REJECT", "WARN", "VETO", "PASS"), ("code review", "independent verification"), "core", "@@REVIEW target=diff role=verifier"),
    # --- 5. CODEC_TRANSFORM (15) ---
    ("ENCODE", DirectiveKind.IMPERATIVE, DirectiveCategory.CODEC_TRANSFORM, Direction.BIDIRECTIONAL, ("any", "any"), "Encode structured intent or data into canonical compact wire format.", (_P_TARGET, _P_MODE), _R_TRANSFORM, ("encode frame", "serialize compact"), "core", "@@ENCODE target=payload.json mode=STRICT"),
    ("DECODE", DirectiveKind.IMPERATIVE, DirectiveCategory.CODEC_TRANSFORM, Direction.BIDIRECTIONAL, ("any", "any"), "Decode compact wire frame into typed structured representation.", (_P_TARGET, _P_MODE), _R_TRANSFORM, ("decode frame", "deserialize wire"), "core", "@@DECODE target=frame.dirc mode=STRICT"),
    ("TRANSDUCE", DirectiveKind.IMPERATIVE, DirectiveCategory.CODEC_TRANSFORM, Direction.BIDIRECTIONAL, ("any", "any"), "Transduce verbose natural prose into typed uppercase directives.", (_P_TARGET, _P_RATIO), _R_TRANSFORM, ("compress prose to directives", "transduce text"), "core", "@@TRANSDUCE target=status.txt"),
    ("NORMALIZE", DirectiveKind.IMPERATIVE, DirectiveCategory.CODEC_TRANSFORM, Direction.BIDIRECTIONAL, ("any", "any"), "Normalize document or frame idempotently so P(P(x)) == P(x).", (_P_TARGET,), ("OK", "CLEAN", "UPDATED", "SYNTAX_ERR"), ("canonicalize text", "idempotent normalize"), "core", "@@NORMALIZE target=stream.dirc"),
    ("CONVERGE", DirectiveKind.IMPERATIVE, DirectiveCategory.CODEC_TRANSFORM, Direction.AI_TO_CODE, ("agent", "runner"), "Verify iterative fixed-point convergence under repeated normalization.", (_P_TARGET, _P_COUNT), ("PASS", "FAIL", "OK", "ERR"), ("verify fixed point", "convergence check"), "operational", "@@CONVERGE target=spec.dirc count=2"),
    ("SANITIZE", DirectiveKind.IMPERATIVE, DirectiveCategory.CODEC_TRANSFORM, Direction.AI_TO_CODE, ("agent", "runner"), "Strip unsafe HTML, control characters, and injection payloads.", (_P_TARGET,), ("OK", "CLEAN", "REDACTED", "ERR"), ("sanitize html", "strip control chars"), "core", "@@SANITIZE target=output.txt"),
    ("REDACT", DirectiveKind.IMPERATIVE, DirectiveCategory.CODEC_TRANSFORM, Direction.BIDIRECTIONAL, ("any", "any"), "Mask secrets, credentials, PII, and personal paths before egress.", (_P_TARGET, _P_COUNT), ("REDACTED", "CLEAN", "OK", "ERR"), ("redact pii", "mask secrets"), "core", "@@REDACT target=transcript.txt"),
    ("MASK", DirectiveKind.IMPERATIVE, DirectiveCategory.CODEC_TRANSFORM, Direction.AI_TO_CODE, ("agent", "runner"), "Replace sensitive field values with deterministic placeholders.", (_P_KEY, _P_TARGET), ("REDACTED", "OK", "ERR"), ("mask token", "placeholder substitution"), "operational", "@@MASK key=api_token target=log.json"),
    ("ESCAPE", DirectiveKind.IMPERATIVE, DirectiveCategory.CODEC_TRANSFORM, Direction.AI_TO_CODE, ("agent", "runner"), "Escape untrusted strings for safe HTML, shell, or wire output.", (_P_TARGET,), ("OK", "DONE", "ERR"), ("escapeHtml", "quote wire scalar"), "operational", "@@ESCAPE target=label"),
    ("FILTER", DirectiveKind.IMPERATIVE, DirectiveCategory.CODEC_TRANSFORM, Direction.AI_TO_CODE, ("agent", "runner"), "Filter stream or records by typed predicate or category.", (_P_TARGET, _P_QUERY, _P_LIMIT), ("OK", "DONE", "ERR"), ("filter rows", "predicate filter"), "operational", "@@FILTER target=lexicon query=verdicts limit=20"),
    ("MERGE", DirectiveKind.IMPERATIVE, DirectiveCategory.CODEC_TRANSFORM, Direction.AI_TO_CODE, ("agent", "runner"), "Merge disjoint branches, manifests, or graphs without loss.", (_P_PATH, _P_DST), ("MERGED", "CONFLICT", "BLOCK", "ERR"), ("git merge", "merge manifests"), "core", "@@MERGE path=branch_a dst=main"),
    ("SPLIT", DirectiveKind.IMPERATIVE, DirectiveCategory.CODEC_TRANSFORM, Direction.AI_TO_CODE, ("agent", "runner"), "Partition task or file set into Bernstein-disjoint slices.", (_P_TARGET, _P_COUNT), ("OK", "DONE", "CONFLICT"), ("shard tasks", "partition wave"), "operational", "@@SPLIT target=files count=4"),
    ("ROUTE", DirectiveKind.IMPERATIVE, DirectiveCategory.CODEC_TRANSFORM, Direction.BIDIRECTIONAL, ("harness", "agent"), "Route request, intake artifact, or compute load to target lane.", (_P_TARGET, _P_ROLE), ("OK", "DISPATCH", "BLOCK", "ERR"), ("intake route", "compute_route"), "core", "@@ROUTE target=artifact role=public"),
    ("MAP", DirectiveKind.IMPERATIVE, DirectiveCategory.CODEC_TRANSFORM, Direction.AI_TO_CODE, ("agent", "runner"), "Map keys or domain symbols through a canonical lookup table.", (_P_TARGET, _P_KEY), ("OK", "MISSING", "ERR"), ("translate symbol", "map domain id"), "operational", "@@MAP target=domains key=directives"),
    ("SORT", DirectiveKind.IMPERATIVE, DirectiveCategory.CODEC_TRANSFORM, Direction.AI_TO_CODE, ("agent", "runner"), "Order graph nodes topologically or sort allowlist entries.", (_P_TARGET,), ("OK", "CYCLE_ERR", "ERR"), ("kahn toposort", "sort allowlist"), "operational", "@@SORT target=PUBLISH_ALLOWLIST.toml"),
    # --- 6. LIFECYCLE_OPS (24) ---
    ("INIT", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "runner"), "Initialize clean workspace, Git repository, or protocol handshake.", (_P_TARGET, _P_MODE), _R_LIFECYCLE, ("git init", "mcp initialize", "bootstrap"), "core", "@@INIT target=tqr-packs/public/directives"),
    ("PLAN", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "harness"), "Produce read-only execution plan before any disk mutation.", (_P_TARGET, _P_MODE), ("OK", "READY", "WAIT_HUMAN", "ERR"), ("dry-run plan", "plan waves"), "core", "@@PLAN target=upgrade mode=DRY_RUN"),
    ("STAGE", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "runner"), "Stage transactional artifacts into temporary generation directory.", (_P_TARGET, _P_GEN), ("OK", "READY", "ERR", "IO_ERR"), ("stage tmp generation", "git add"), "core", "@@STAGE target=bundle gen=tmp-gen-0006"),
    ("APPLY", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "runner"), "Apply previously staged transactional plan after pre-flight pass.", (_P_TARGET, _P_MODE), _R_LIFECYCLE, ("apply changes", "--apply"), "core", "@@APPLY target=sync mode=ATOMIC"),
    ("COMMIT", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "runner"), "Commit verified changes or flip current generation atomically.", (_P_TARGET, _P_SHA), ("DONE", "SEALED", "CONFLICT", "BLOCK", "ERR"), ("git commit", "commit generation"), "core", "@@COMMIT target=directives sha256=4a8b9c1d2e3f"),
    ("SYNC", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "runner"), "Synchronize versions, locks, or plugin indices across repos.", (_P_TARGET, _P_MODE), ("SYNCED", "DRIFT", "OK", "ERR"), ("versions sync", "sync plugin"), "core", "@@SYNC target=VERSIONS.toml mode=DRY_RUN"),
    ("ADAPT", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "runner"), "Project non-destructive host IDE bundles and seal skills-lock.", (_P_MODE,), ("SYNCED", "DONE", "BLOCK", "ERR"), ("tqr adapt", "adapt workspace"), "core", "@@ADAPT mode=DRY_RUN"),
    ("UPDATE", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "runner"), "Update installed pack, lockfile digest, or live checklist state.", (_P_TARGET, _P_MODE), ("UPDATED", "SYNCED", "DRIFT", "ERR"), ("tqr update", "update_plugin", "update_steps"), "core", "@@UPDATE target=directives mode=DRY_RUN"),
    ("UPGRADE", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "runner"), "Upgrade package or schema version across waves safely.", (_P_TARGET, _P_VER), ("UPDATED", "WAIT_HUMAN", "BLOCK", "ERR"), ("portfolio upgrade", "migrate schema"), "operational", "@@UPGRADE target=pack version=2.5.0"),
    ("INSTALL", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "runner"), "Install or link plugin into XDG runtime with lock verification.", (_P_TARGET, _P_MODE), ("OK", "READY", "BLOCK", "ERR"), ("tqr plugin install", "install_plugin"), "core", "@@INSTALL target=public/directives mode=ATOMIC"),
    ("UNINSTALL", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "runner"), "Remove plugin registration cleanly without mutating source repo.", (_P_TARGET,), ("DELETED", "OK", "MISSING", "ERR"), ("tqr plugin uninstall", "uninstall_plugin"), "operational", "@@UNINSTALL target=directives"),
    ("ACTIVATE", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "runner"), "Transition locked pack state to active in packs.lock.", (_P_TARGET,), ("OK", "READY", "MISSING", "ERR"), ("activate_plugin", "enable pack"), "core", "@@ACTIVATE target=directives"),
    ("DEACTIVATE", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "runner"), "Suspend pack in packs.lock without deleting workspace files.", (_P_TARGET,), ("OK", "DONE", "MISSING", "ERR"), ("deactivate_plugin", "suspend pack"), "core", "@@DEACTIVATE target=directives"),
    ("ONBOARD", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "runner"), "Attach external sidecar repository or tool cleanly via adapter.", (_P_TARGET, _P_MODE), ("OK", "READY", "BLOCK", "ERR"), ("plugins attach", "onboard plugin"), "operational", "@@ONBOARD target=ext-tool mode=DRY_RUN"),
    ("CUTOVER", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "runner"), "Perform reversible host cutover after SHA-256 backup verification.", (_P_TARGET, _P_MODE), ("DONE", "WAIT_HUMAN", "ROLLBACK", "BLOCK"), ("agy cutover", "host cutover"), "operational", "@@CUTOVER target=host mode=DRY_RUN"),
    ("ROLLBACK", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.BIDIRECTIONAL, ("any", "runner"), "Restore previous Merkle-verified generation after failed check.", (_P_GEN, _P_REASON), ("OK", "HEALED", "DONE", "FATAL", "ERR"), ("rollback_generation", "revert atomic link"), "core", "@@ROLLBACK gen=gen-0004 reason=DRIFT"),
    ("HEAL", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "runner"), "Run transactional self-healing with automatic rollback guard.", (_P_TARGET, _P_MODE), ("HEALED", "CLEAN", "ROLLBACK", "BLOCK", "ERR"), ("tqr-maintenance heal", "self-heal drift"), "core", "@@HEAL target=locks mode=DRY_RUN"),
    ("REPAIR", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "runner"), "Invoke registered service repair handler after probe degradation.", (_P_TARGET,), ("HEALED", "HEALTHY", "BROKEN", "ERR"), ("service repair", "repair_all"), "operational", "@@REPAIR target=service:drift"),
    ("PURGE", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "runner"), "Purge rebuildable caches or stale temporary state safely.", (_P_TARGET, _P_DOOR), ("DELETED", "CLEAN", "WAIT_HUMAN", "BLOCK"), ("purge cache", "clear temp state"), "operational", "@@PURGE target=cache door=TWO_WAY_DOOR"),
    ("RESET", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "runner"), "Reset ephemeral session or circuit breaker state cleanly.", (_P_TARGET, _P_DOOR), ("OK", "READY", "WAIT_HUMAN", "BLOCK"), ("reset circuit breaker", "reset state"), "operational", "@@RESET target=breaker door=TWO_WAY_DOOR"),
    ("PUBLISH", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "gate"), "Request public release after passing all 5 firewall layers.", (_P_TARGET, _P_DOOR), ("PUBLISHED", "WAIT_HUMAN", "BLOCK", "LEAK_ERR"), ("public publish", "publish package"), "core", "@@PUBLISH target=directives door=ONE_WAY_DOOR"),
    ("RELEASE", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "gate"), "Cut versioned RC or final release after holdout gate pass.", (_P_TARGET, _P_VER, _P_DOOR), ("RELEASED", "WAIT_HUMAN", "BLOCK", "ERR"), ("release package", "cut release"), "core", "@@RELEASE target=directives version=2.5.0 door=ONE_WAY_DOOR"),
    ("TAG", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "gate"), "Create annotated version tag gated on maintainer approval.", (_P_TAG, _P_DOOR), ("DONE", "WAIT_HUMAN", "BLOCK"), ("git tag", "tag release"), "operational", "@@TAG tag=v2.5.0 door=ONE_WAY_DOOR"),
    ("BACKUP", DirectiveKind.IMPERATIVE, DirectiveCategory.LIFECYCLE_OPS, Direction.AI_TO_CODE, ("agent", "runner"), "Capture immutable 0700 SHA-256 backup bundle before mutation.", (_P_TARGET, _P_DST), ("SEALED", "RECEIPT", "IO_ERR"), ("create backup bundle", "snapshot state"), "operational", "@@BACKUP target=config/ dst=backup/"),
    # --- 7. ORCHESTRATION (28) ---
    ("SPAWN", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.AI_TO_CODE, ("agent", "harness"), "Launch isolated worker or subagent with explicit role and scope.", (_P_ROLE, _P_MODE), _R_ORCH, ("invoke_subagent", "swarm add", "spawn worker"), "core", "@@SPAWN role=verifier mode=READ_ONLY"),
    ("FORK", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.AI_TO_CODE, ("agent", "harness"), "Branch worker conversation or isolated workspace copy.", (_P_ROLE, _P_TARGET), _R_ORCH, ("swarm fork", "branch workspace"), "operational", "@@FORK role=critic target=coordinator"),
    ("DISPATCH", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.AI_TO_CODE, ("agent", "harness"), "Dispatch Bernstein-disjoint work slice to active worker wave.", (_P_ROLE, _P_TARGET), _R_ORCH, ("dispatch wave", "dispatch squad"), "core", "@@DISPATCH role=builder target=src/"),
    ("DELEGATE", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.AI_TO_CODE, ("agent", "agent"), "Delegate bounded read-only research or verification task.", (_P_ROLE, _P_TARGET), _R_ORCH, ("delegate task", "assign subagent"), "core", "@@DELEGATE role=scout target=docs/"),
    ("ASSIGN", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.AI_TO_CODE, ("agent", "agent"), "Assign explicit file ownership slice to prevent write conflicts.", (_P_ROLE, _P_PATH), ("ACK", "CONFLICT", "ERR"), ("assign write_set", "own path"), "operational", "@@ASSIGN role=tester path=tests/"),
    ("POST", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.BIDIRECTIONAL, ("agent", "harness"), "Post structured status update onto shared coordination board.", (_P_ROLE, _P_REASON), ("ACK", "OK", "ERR"), ("post_message", "board update"), "core", "@@POST role=verifier reason=PASS"),
    ("SEND", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.BIDIRECTIONAL, ("agent", "agent"), "Send direct peer message or input to running worker.", (_P_ACTOR, _P_REASON), ("ACK", "OK", "MISSING", "ERR"), ("send_message", "send_input"), "core", "@@SEND actor=worker-1 reason=RESUME"),
    ("BROADCAST", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.AI_TO_CODE, ("agent", "harness"), "Broadcast coordination directive to every active worker.", (_P_REASON,), ("ACK", "OK"), ("@all broadcast", "notify all workers"), "operational", "@@BROADCAST reason=HALT"),
    ("NOTIFY", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.CODE_TO_AI, ("harness", "agent"), "Deliver asynchronous task completion or timer wakeup notice.", (_P_ACTOR, _P_REF), ("ACK", "OK"), ("system wakeup", "task finished notice"), "core", "@@NOTIFY actor=task-1 ref=DONE"),
    ("ASK", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.AI_TO_CODE, ("agent", "human"), "Request clarification or decision from user when underspecified.", (_P_QUERY, _P_DOOR), ("APPROVE", "REJECT", "DEFER", "OK"), ("ask_question", "request clarification"), "core", "@@ASK query=confirm_door door=ONE_WAY_DOOR"),
    ("AWAIT", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.AI_TO_CODE, ("agent", "harness"), "Yield turn cleanly to await reactive asynchronous event.", (_P_ACTOR, _P_MS), ("NOTIFY", "DONE", "TIMEOUT", "OK"), ("swarm_wait", "reactive wait"), "core", "@@AWAIT actor=verifier ms=30000"),
    ("WAIT", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.BIDIRECTIONAL, ("any", "any"), "Wait for dependent step or upstream lock release.", (_P_TARGET, _P_MS), ("READY", "TIMEOUT", "OK"), ("wait for dependency", "bounded wait"), "core", "@@WAIT target=wave-1 ms=10000"),
    ("SCHEDULE", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.AI_TO_CODE, ("agent", "harness"), "Register bounded one-shot timer or recurring cron trigger.", (_P_TARGET, _P_MS), ("QUEUED", "OK", "ERR"), ("schedule timer", "cron trigger"), "operational", "@@SCHEDULE target=monitor ms=60000"),
    ("POLL", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.AI_TO_CODE, ("agent", "runner"), "Perform single bounded non-looping status check on task.", (_P_ACTOR,), ("RUNNING", "DONE", "FAIL", "IDLE", "KILLED"), ("manage_task status", "check status"), "operational", "@@POLL actor=task-58"),
    ("CANCEL", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.AI_TO_CODE, ("agent", "harness"), "Cancel scheduled timer or queued task cleanly.", (_P_ACTOR,), ("CANCELED", "OK", "MISSING"), ("cancel timer", "abort queued job"), "core", "@@CANCEL actor=timer-1"),
    ("KILL", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.AI_TO_CODE, ("agent", "harness"), "Terminate single background task or finished worker cleanly.", (_P_ACTOR,), ("KILLED", "OK", "MISSING"), ("manage_task kill", "swarm kill"), "core", "@@KILL actor=worker-1"),
    ("KILL_ALL", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.AI_TO_CODE, ("agent", "harness"), "Terminate all direct child workers after landing outputs.", (_P_DOOR,), ("KILLED", "DONE", "WAIT_HUMAN"), ("manage_subagents kill_all", "terminate all workers"), "operational", "@@KILL_ALL door=TWO_WAY_DOOR"),
    ("PAUSE", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.BIDIRECTIONAL, ("any", "any"), "Pause active execution loop while preserving state.", (_P_ACTOR, _P_REASON), ("WAITING", "IDLE", "ACK"), ("pause worker", "pause pipeline"), "operational", "@@PAUSE actor=conveyor reason=WARN"),
    ("SUSPEND", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.AI_TO_CODE, ("agent", "harness"), "Suspend pack or background service cleanly in lock state.", (_P_TARGET,), ("OK", "IDLE", "ERR"), ("suspend pack", "state=suspended"), "operational", "@@SUSPEND target=demo-pack"),
    ("RESUME", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.BIDIRECTIONAL, ("any", "any"), "Resume paused workflow or worker from latest checkpoint.", (_P_ACTOR, _P_GEN), ("RUNNING", "READY", "ACK"), ("resume checkpoint", "continue execution"), "core", "@@RESUME actor=worker-1 gen=cp-02"),
    ("RETRY", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.BIDIRECTIONAL, ("any", "any"), "Retry transient failure with bounded jitter and attempt cap.", (_P_TARGET, _P_ATTEMPT, _P_MS), ("OK", "PASS", "FAIL", "ABORT", "TIMEOUT"), ("jitter retry", "retry transient fault"), "core", "@@RETRY target=probe attempt=2 ms=2000"),
    ("HANDOFF", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.BIDIRECTIONAL, ("agent", "agent"), "Transfer compact structured state packet to next role.", (_P_ROLE, _P_SHA), ("ACK", "READY", "ERR"), ("agent handoff", "pass context"), "core", "@@HANDOFF role=verifier sha256=1a2b3c4d5e6f"),
    ("ESCALATE", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.BIDIRECTIONAL, ("agent", "harness"), "Escalate unresolved failure or veto to planner or human.", (_P_ROLE, _P_REASON, _P_SEV), ("WAIT_HUMAN", "ACK", "HOLD"), ("escalate blocker", "escalate to planner"), "core", "@@ESCALATE role=planner reason=CONFLICT severity=HIGH"),
    ("CHECKPOINT", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.BIDIRECTIONAL, ("any", "any"), "Record resumable milestone state with digest receipt.", (_P_GEN, _P_SHA), ("RECEIPT", "OK", "DONE"), ("[CHECKPOINT]", "save milestone"), "core", "@@CHECKPOINT gen=step-3 sha256=abcdef123456"),
    ("CONCLUDE", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.AI_TO_CODE, ("agent", "harness"), "Close verified session or deliberation with final verdict.", (_P_REF, _P_SHA), ("DONE", "COMPLETED", "SEALED"), ("action conclude", "finalize session"), "operational", "@@CONCLUDE ref=PASS sha256=abcdef123456"),
    ("ENTER_PLAN", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.AI_TO_CODE, ("agent", "harness"), "Hand control back to planning model for design review.", (_P_REASON,), ("ACK", "READY"), ("enter_plan_mode", "plan review due"), "core", "@@ENTER_PLAN reason=REPLAN_NEEDED"),
    ("EXIT_PLAN", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.AI_TO_CODE, ("agent", "harness"), "Hand verified implementation plan to execution model.", (_P_COUNT,), ("ACK", "RUNNING"), ("exit_plan_mode", "start execution"), "core", "@@EXIT_PLAN count=6"),
    ("WATCH", DirectiveKind.IMPERATIVE, DirectiveCategory.ORCHESTRATION, Direction.AI_TO_CODE, ("agent", "runner"), "Observe event stream or drift signal in read-only mode.", (_P_TARGET, _P_MS), ("NOTIFY", "DRIFT", "TIMEOUT"), ("watch stream", "drift watch"), "operational", "@@WATCH target=locks ms=5000"),
    # --- 8. VERDICTS (19) ---
    ("OK", DirectiveKind.VERDICT, DirectiveCategory.VERDICTS, Direction.CODE_TO_AI, ("runner", "agent"), "Operation succeeded cleanly with zero errors.", (_P_TARGET, _P_COUNT, _P_MS), _R_NONE, ("[OK]", "status ok", "succeeded cleanly"), "core", "@@OK target=pack.toml ms=4"),
    ("ACK", DirectiveKind.VERDICT, DirectiveCategory.VERDICTS, Direction.BIDIRECTIONAL, ("any", "any"), "Directive received and accepted for processing.", (_P_REF, _P_ACTOR), _R_NONE, ("acknowledged", "accepted command"), "core", "@@ACK ref=SPAWN actor=harness"),
    ("NACK", DirectiveKind.VERDICT, DirectiveCategory.VERDICTS, Direction.BIDIRECTIONAL, ("any", "any"), "Directive rejected before execution due to invalid contract.", (_P_REF, _P_REASON), _R_NONE, ("negative acknowledgement", "rejected command"), "core", "@@NACK ref=EXEC reason=SCHEMA_ERR"),
    ("PASS", DirectiveKind.VERDICT, DirectiveCategory.VERDICTS, Direction.CODE_TO_AI, ("runner", "agent"), "Verification gate, test suite, or audit passed completely.", (_P_TARGET, _P_COUNT, _P_MS, _P_SCORE), _R_NONE, ("[PASS]", "PASSED_GATE0", "all tests passed"), "core", "@@PASS target=tests/ count=64 ms=180"),
    ("FAIL", DirectiveKind.VERDICT, DirectiveCategory.VERDICTS, Direction.CODE_TO_AI, ("runner", "agent"), "Verification gate, test suite, or assertion failed.", (_P_TARGET, _P_COUNT, _P_RC, _P_SHA), ("RETRY", "ROLLBACK", "SLICE", "ESCALATE", "ABORT"), ("[FAIL]", "test failed", "gate failed"), "core", "@@FAIL target=tests/ count=2 rc=1"),
    ("WARN", DirectiveKind.VERDICT, DirectiveCategory.VERDICTS, Direction.CODE_TO_AI, ("runner", "agent"), "Non-blocking diagnostic warning requiring attention.", (_P_TARGET, _P_RULE, _P_REASON), _R_NONE, ("[WARN]", "severity warning"), "core", "@@WARN target=docs/ rule=ORTHO-002"),
    ("INFO", DirectiveKind.VERDICT, DirectiveCategory.VERDICTS, Direction.CODE_TO_AI, ("runner", "agent"), "Bounded informational telemetry without action requirement.", (_P_TARGET, _P_COUNT), _R_NONE, ("[INFO]", "informational note"), "core", "@@INFO target=lexicon count=240"),
    ("NOTICE", DirectiveKind.VERDICT, DirectiveCategory.VERDICTS, Direction.CODE_TO_AI, ("harness", "agent"), "Advisory notice injected by lifecycle hook within budget.", (_P_RULE, _P_TARGET), _R_NONE, ("[Notice]", "JIT advisory"), "operational", "@@NOTICE rule=HOOK_BUDGET target=skills"),
    ("ALLOW", DirectiveKind.VERDICT, DirectiveCategory.VERDICTS, Direction.CODE_TO_AI, ("gate", "agent"), "Pre-flight security gate permitted requested tool call.", (_P_TARGET, _P_MS), _R_NONE, ("decision allow", "gate0 allow"), "core", "@@ALLOW target=cmd ms=2"),
    ("DENY", DirectiveKind.VERDICT, DirectiveCategory.VERDICTS, Direction.CODE_TO_AI, ("gate", "agent"), "Policy or permission gate denied requested action.", (_P_TARGET, _P_RULE, _P_SEV), ("ADVISE", "ESCALATE", "ABORT"), ("decision deny", "permission denied"), "core", "@@DENY target=cmd rule=CMD_Q07 severity=HIGH"),
    ("BLOCK", DirectiveKind.VERDICT, DirectiveCategory.VERDICTS, Direction.CODE_TO_AI, ("gate", "agent"), "Hard fail-closed gate blocked unsafe or leaking action.", (_P_TARGET, _P_RULE, _P_SEV, _P_DOOR), ("REDACT", "HEAL", "WAIT_HUMAN", "ABORT"), ("FORBIDDEN_BLOCKED", "[BLOCKER]", "blocked by hook"), "core", "@@BLOCK target=publish rule=LANG-001 severity=CRITICAL"),
    ("HOLD", DirectiveKind.VERDICT, DirectiveCategory.VERDICTS, Direction.BIDIRECTIONAL, ("gate", "agent"), "Hold execution at gate until precondition or approval clears.", (_P_TARGET, _P_DOOR, _P_REASON), ("APPROVE", "REJECT", "WAIT_HUMAN", "RESUME"), ("andon hold", "execution hold"), "core", "@@HOLD target=release door=ONE_WAY_DOOR"),
    ("VETO", DirectiveKind.VERDICT, DirectiveCategory.VERDICTS, Direction.BIDIRECTIONAL, ("verifier", "agent"), "Independent read-only verifier exercised binding quality veto.", (_P_ACTOR, _P_RULE, _P_REASON), ("PATCH", "ROLLBACK", "ESCALATE", "ABORT"), ("read-only veto", "security veto"), "core", "@@VETO actor=verifier rule=CWE-78"),
    ("APPROVE", DirectiveKind.VERDICT, DirectiveCategory.VERDICTS, Direction.BIDIRECTIONAL, ("human", "agent"), "Explicit approval clearing a held gate or one-way door.", (_P_ACTOR, _P_TARGET), ("APPLY", "COMMIT", "PUBLISH", "RELEASE", "RESUME"), ("APPROVED", "human sign-off"), "core", "@@APPROVE actor=maintainer target=release"),
    ("REJECT", DirectiveKind.VERDICT, DirectiveCategory.VERDICTS, Direction.BIDIRECTIONAL, ("verifier", "agent"), "Proposal or artifact failed review and requires rework.", (_P_ACTOR, _P_REASON), ("PATCH", "PLAN", "ABORT"), ("rejected proposal", "rework required"), "core", "@@REJECT actor=verifier reason=SCHEMA_ERR"),
    ("DEFER", DirectiveKind.VERDICT, DirectiveCategory.VERDICTS, Direction.BIDIRECTIONAL, ("any", "any"), "Defer non-urgent action cleanly to a later wave.", (_P_TARGET, _P_REASON), _R_NONE, ("postpone task", "defer to next wave"), "operational", "@@DEFER target=docs reason=BUDGET_CAP"),
    ("ABSTAIN", DirectiveKind.VERDICT, DirectiveCategory.VERDICTS, Direction.CODE_TO_AI, ("runner", "agent"), "Epistemic gate abstained due to insufficient evidence.", (_P_TARGET, _P_SCORE), ("QUERY", "SEARCH", "ESCALATE"), ("abstention state", "insufficient power"), "operational", "@@ABSTAIN target=claim score=0.42"),
    ("REFUTE", DirectiveKind.VERDICT, DirectiveCategory.VERDICTS, Direction.CODE_TO_AI, ("runner", "agent"), "Falsification check refuted hypothesis with counterexample.", (_P_TARGET, _P_REASON), ("PLAN", "REJECT", "PATCH"), ("popperian refutation", "falsified claim"), "operational", "@@REFUTE target=claim reason=COUNTEREXAMPLE"),
    ("RECEIPT", DirectiveKind.VERDICT, DirectiveCategory.VERDICTS, Direction.CODE_TO_AI, ("runner", "agent"), "Emit tamper-evident SHA-256 verification witness digest.", (_P_TARGET, _P_SHA, _P_OK), _R_NONE, ("[RECEIPT]", "quipu witness", "receipt_sha256"), "core", "@@RECEIPT target=audit sha256=e3b0c44298fc ok=true"),
    # --- 9. STATES (36) ---
    ("DONE", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Step, task, or protocol exchange finished cleanly.", (_P_TARGET, _P_MS), _R_NONE, ("status done", "[DONE]", "finished"), "core", "@@DONE target=step-1 ms=45"),
    ("READY", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Worker, service, or staged bundle is ready for execution.", (_P_TARGET, _P_ACTOR), ("EXEC", "RUN", "APPLY", "DISPATCH"), ("READY_FOR_EXECUTION", "worker ready"), "core", "@@READY target=bundle actor=runner"),
    ("IDLE", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("harness", "agent"), "Worker or conversation is idle and awaiting input.", (_P_ACTOR,), ("DISPATCH", "SEND", "KILL"), ("state idle", "RUN_STATE_IDLE"), "core", "@@IDLE actor=verifier"),
    ("PENDING", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("harness", "agent"), "Step is registered and waiting to start.", (_P_TARGET,), _R_NONE, ("status pending", "not started"), "core", "@@PENDING target=step-4"),
    ("QUEUED", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("harness", "agent"), "Task is enqueued in bounded execution queue.", (_P_TARGET, _P_COUNT), _R_NONE, ("status queued", "enqueued"), "core", "@@QUEUED target=job-9 count=1"),
    ("RUNNING", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Task or worker is actively executing.", (_P_ACTOR, _P_MS), ("POLL", "AWAIT", "KILL", "PAUSE"), ("status RUNNING", "ACTIVE_RUNNING"), "core", "@@RUNNING actor=task-58 ms=1200"),
    ("WORKING", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("harness", "agent"), "Swarm worker is mid-turn executing assigned slice.", (_P_ACTOR,), ("AWAIT", "POLL"), ("state working", "in_progress"), "core", "@@WORKING actor=builder-1"),
    ("WAITING", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("harness", "agent"), "Worker is asleep on board awaiting wake message.", (_P_ACTOR, _P_TARGET), ("SEND", "RESUME", "KILL"), ("state waiting", "waiting_for_dependents"), "core", "@@WAITING actor=verifier target=builder"),
    ("PROGRESS", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Report bounded fractional progress of long-running task.", (_P_TARGET, _P_COUNT, _P_ACTUAL, _P_RATIO), _R_NONE, ("[PROGRESS]", "in_progress"), "core", "@@PROGRESS target=audit count=27 actual=18 ratio=0.67"),
    ("STALLED", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("harness", "agent"), "No state progress observed within heartbeat window.", (_P_ACTOR, _P_MS), ("POLL", "RETRY", "KILL", "ESCALATE"), ("swarm stalled", "no progress"), "core", "@@STALLED actor=worker-2 ms=120000"),
    ("SKIPPED", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Optional test or step was skipped cleanly by policy.", (_P_TARGET, _P_REASON), _R_NONE, ("[SKIP]", "status skipped", "skipTest"), "core", "@@SKIPPED target=fastapi_test reason=OPTIONAL_EXTRA"),
    ("CANCELED", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("harness", "agent"), "Queued task or timer was canceled prior to completion.", (_P_ACTOR,), _R_NONE, ("cancelled", "timer canceled"), "core", "@@CANCELED actor=timer-1"),
    ("KILLED", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("harness", "agent"), "Worker or background process terminated permanently.", (_P_ACTOR, _P_RC), _R_NONE, ("state killed", "status killed"), "core", "@@KILLED actor=worker-1 rc=0"),
    ("COMPLETED", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Multi-step workflow or epic reached verified terminal state.", (_P_TARGET, _P_COUNT), _R_NONE, ("status completed", "status COMPLETED"), "core", "@@COMPLETED target=wave-1 count=6"),
    ("VERIFIED", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("verifier", "agent"), "Independent verification confirmed all acceptance checks.", (_P_TARGET, _P_SHA), ("COMMIT", "SEAL", "CONCLUDE"), ("verdict VERIFIED", "verified_200"), "core", "@@VERIFIED target=directives sha256=9f86d081884c"),
    ("UNVERIFIED", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("verifier", "agent"), "Artifact lacks independent verification witness.", (_P_TARGET,), ("VERIFY", "TEST", "AUDIT"), ("[UNVERIFIED]", "verified: []"), "core", "@@UNVERIFIED target=draft.md"),
    ("CLEAN", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Repository, drift vector, or diff has zero discrepancies.", (_P_TARGET, _P_COUNT), _R_NONE, ("clean true", "zero findings", "clean git tree"), "core", "@@CLEAN target=drift count=0"),
    ("DIRTY", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Working tree contains uncommitted or unformatted changes.", (_P_TARGET, _P_COUNT), ("DIFF", "FORMAT", "COMMIT", "ROLLBACK"), ("dirty working tree", "uncommitted edits"), "core", "@@DIRTY target=repo count=3"),
    ("DRIFT", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Detected hash, genome, version, or lockfile drift.", (_P_TARGET, _P_COUNT), ("HEAL", "SYNC", "COMPILE", "DIFF"), ("status DRIFT", "drift_detected true"), "core", "@@DRIFT target=packs.lock count=1"),
    ("HEALED", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Transactional self-healing resolved drift cleanly.", (_P_TARGET, _P_GEN), ("VERIFY", "CHECK"), ("healed true", "drift resolved"), "core", "@@HEALED target=locks gen=gen-0006"),
    ("SYNCED", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Catalog, versions, and host bundles match source of truth.", (_P_TARGET, _P_COUNT), _R_NONE, ("status SYNCED", "versions synchronized"), "core", "@@SYNCED target=VERSIONS.toml count=37"),
    ("SEALED", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Cryptographic receipt or lock digest is sealed immutably.", (_P_TARGET, _P_SHA), _R_NONE, ("status SEALED", "mode sealed"), "core", "@@SEALED target=skills-lock.json sha256=e3b0c44298fc"),
    ("EXPORTED", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Clean-room archive or repository export finished cleanly.", (_P_DST, _P_SHA), _R_NONE, ("status EXPORTED", "archive written"), "operational", "@@EXPORTED dst=bundle.tar.gz sha256=1234567890ab"),
    ("MERGED", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Branch or graph overlay merged cleanly with zero conflicts.", (_P_TARGET, _P_SHA), _R_NONE, ("state MERGED", "status merged"), "operational", "@@MERGED target=main sha256=abcdef012345"),
    ("PUBLISHED", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Public artifact published after passing firewall gates.", (_P_TARGET, _P_VER), _R_NONE, ("status published", "published release"), "operational", "@@PUBLISHED target=directives version=2.5.0"),
    ("RELEASED", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Versioned release finalized and tagged.", (_P_TARGET, _P_VER), _R_NONE, ("status released", "release complete"), "operational", "@@RELEASED target=directives version=2.5.0"),
    ("WRITTEN", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "File write completed atomically and flushed to disk.", (_P_PATH, _P_CHARS, _P_SHA), _R_NONE, ("[WRITTEN]", "mode written"), "core", "@@WRITTEN path=src/plugin.py chars=4200"),
    ("UPDATED", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Existing resource updated cleanly in place.", (_P_PATH, _P_LINES), _R_NONE, ("[UPDATED]", "entry updated"), "core", "@@UPDATED path=WORKSPACE.toml lines=4"),
    ("CREATED", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "New file, directory, or repository created cleanly.", (_P_PATH,), _R_NONE, ("[NEW]", "NEWLY_ADDED", "created file"), "core", "@@CREATED path=pack.toml"),
    ("DELETED", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Target file or plugin link removed cleanly.", (_P_PATH,), _R_NONE, ("[DELETE]", "removed path"), "core", "@@DELETED path=tmp/old.txt"),
    ("REDACTED", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Sensitive tokens were stripped prior to output emission.", (_P_TARGET, _P_COUNT), _R_NONE, ("[REDACTED]", "REDACTED_SECRET", "REDACTED_EMAIL"), "core", "@@REDACTED target=log count=2"),
    ("HEALTHY", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Service, doctor check, or homeostasis check is healthy.", (_P_TARGET, _P_SCORE), _R_NONE, ("status HEALTHY", "homeostasis healthy"), "core", "@@HEALTHY target=ecosystem score=1.0"),
    ("DEGRADED", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Subsystem operates below target SLO or fallback active.", (_P_TARGET, _P_REASON), ("DIAGNOSE", "REPAIR", "HEAL"), ("service degraded", "fallback active"), "core", "@@DEGRADED target=kernel reason=PYTHON_FALLBACK"),
    ("BROKEN", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Service probe or symlink integrity check failed.", (_P_TARGET, _P_REASON), ("DIAGNOSE", "REPAIR", "ROLLBACK", "ESCALATE"), ("state broken", "broken symlink"), "core", "@@BROKEN target=index-link reason=MISSING"),
    ("CACHE_HIT", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "Result served deterministically from verified cache.", (_P_KEY, _P_MS), _R_NONE, ("cache hit", "prompt cache hit"), "core", "@@CACHE_HIT key=lexicon_v1 ms=1"),
    ("CACHE_MISS", DirectiveKind.STATE, DirectiveCategory.STATES, Direction.CODE_TO_AI, ("runner", "agent"), "No valid cached entry existed; fresh execution required.", (_P_KEY,), _R_NONE, ("cache miss", "cold lookup"), "core", "@@CACHE_MISS key=ast_graph"),
    # --- 10. GATES_SAFETY (12) ---
    ("QUARANTINE", DirectiveKind.GATE, DirectiveCategory.GATES_SAFETY, Direction.BIDIRECTIONAL, ("gate", "agent"), "Isolate unsafe command, failing conveyor, or private asset.", (_P_TARGET, _P_RULE), ("SCREEN", "AUDIT", "ABORT"), ("QUARANTINE-LOCK-001", "andon quarantine"), "core", "@@QUARANTINE target=cmd rule=CMD_Q06"),
    ("ANDON", DirectiveKind.GATE, DirectiveCategory.GATES_SAFETY, Direction.BIDIRECTIONAL, ("gate", "agent"), "Pull stop-the-line cord on critical quality defect.", (_P_TARGET, _P_REASON, _P_SEV), ("HALT", "DIAGNOSE", "ROLLBACK", "WAIT_HUMAN"), ("andon cord", "stop the line"), "core", "@@ANDON target=conveyor reason=DRIFT severity=CRITICAL"),
    ("HALT", DirectiveKind.GATE, DirectiveCategory.GATES_SAFETY, Direction.BIDIRECTIONAL, ("gate", "any"), "Stop execution immediately without further tool mutations.", (_P_REASON, _P_SEV), ("WAIT_HUMAN", "ROLLBACK", "CONCLUDE"), ("halt execution", "stop immediately"), "core", "@@HALT reason=LEAK_ERR severity=CRITICAL"),
    ("ABORT", DirectiveKind.GATE, DirectiveCategory.GATES_SAFETY, Direction.BIDIRECTIONAL, ("any", "any"), "Abort active workflow or transaction without committing.", (_P_TARGET, _P_REASON), ("ROLLBACK", "DONE", "KILLED"), ("abort transaction", "cancel run"), "core", "@@ABORT target=release reason=FAIL"),
    ("WAIT_HUMAN", DirectiveKind.GATE, DirectiveCategory.GATES_SAFETY, Direction.CODE_TO_AI, ("gate", "agent"), "Halt at irreversible boundary awaiting human authorization.", (_P_TARGET, _P_DOOR), ("APPROVE", "REJECT", "ABORT"), ("WAITING_HUMAN", "requires_human_approval"), "core", "@@WAIT_HUMAN target=release door=ONE_WAY_DOOR"),
    ("ONE_WAY_DOOR", DirectiveKind.GATE, DirectiveCategory.GATES_SAFETY, Direction.BIDIRECTIONAL, ("gate", "agent"), "Irreversible or public-blast decision requiring human sign-off.", (_P_TARGET, _P_SCORE), ("WAIT_HUMAN", "HOLD", "ASK"), ("door_type ONE_WAY_DOOR", "irreversible change"), "core", "@@ONE_WAY_DOOR target=publish score=85.0"),
    ("TWO_WAY_DOOR", DirectiveKind.GATE, DirectiveCategory.GATES_SAFETY, Direction.BIDIRECTIONAL, ("gate", "agent"), "Reversible local decision safe for autonomous verified execution.", (_P_TARGET, _P_SCORE), ("ALLOW", "APPLY", "EXEC"), ("door_type TWO_WAY_DOOR", "reversible change"), "core", "@@TWO_WAY_DOOR target=refactor score=10.0"),
    ("BUDGET_CAP", DirectiveKind.GATE, DirectiveCategory.GATES_SAFETY, Direction.CODE_TO_AI, ("gate", "agent"), "Payload, token, or hook size hit configured ceiling.", (_P_TARGET, _P_LIMIT, _P_ACTUAL), ("TRUNCATE", "COMPRESS", "SPILL", "DEFER"), ("8000-char ceiling", "token budget exceeded"), "core", "@@BUDGET_CAP target=hook limit=8000 actual=8412"),
    ("RATE_LIMIT", DirectiveKind.GATE, DirectiveCategory.GATES_SAFETY, Direction.CODE_TO_AI, ("runner", "agent"), "Upstream API throttled request; back off before retry.", (_P_TARGET, _P_MS), ("WAIT", "RETRY", "DEFER"), ("HTTP 429", "rate limited"), "core", "@@RATE_LIMIT target=api ms=5000"),
    ("QUOTA_LOW", DirectiveKind.GATE, DirectiveCategory.GATES_SAFETY, Direction.CODE_TO_AI, ("harness", "agent"), "Remaining compute or token quota dropped below safe margin.", (_P_TARGET, _P_RATIO), ("COMPRESS", "DEFER", "HALT"), ("low quota warning", "compute budget low"), "operational", "@@QUOTA_LOW target=tokens ratio=0.12"),
    ("TRIPWIRE", DirectiveKind.GATE, DirectiveCategory.GATES_SAFETY, Direction.CODE_TO_AI, ("gate", "agent"), "Parallel safety guardrail fired mid-flight; isolate immediately.", (_P_RULE, _P_SEV), ("HALT", "BLOCK", "QUARANTINE"), ("parallel tripwire", "guardrail triggered"), "operational", "@@TRIPWIRE rule=PII_LEAK severity=CRITICAL"),
    ("SHIELD", DirectiveKind.GATE, DirectiveCategory.GATES_SAFETY, Direction.AI_TO_CODE, ("agent", "gate"), "Engage strict firewall screening mode on target boundary.", (_P_TARGET, _P_MODE), ("ALLOW", "BLOCK", "OK"), ("enable firewall", "engage guard"), "operational", "@@SHIELD target=egress mode=STRICT"),
    # --- 11. FAULTS (16) ---
    ("ERR", DirectiveKind.FAULT, DirectiveCategory.FAULTS, Direction.CODE_TO_AI, ("runner", "agent"), "General deterministic command or runtime error.", (_P_TARGET, _P_RC, _P_REASON), ("DIAGNOSE", "RETRY", "SLICE", "ABORT"), ("[ERROR]", "status ERROR", "error"), "core", "@@ERR target=runner rc=1 reason=IO_ERR"),
    ("FATAL", DirectiveKind.FAULT, DirectiveCategory.FAULTS, Direction.CODE_TO_AI, ("runner", "agent"), "Unrecoverable failure requiring immediate halt and rollback.", (_P_TARGET, _P_REASON), ("HALT", "ROLLBACK", "ESCALATE"), ("fatal error", "unrecoverable crash"), "core", "@@FATAL target=tx reason=CORRUPT_WAL"),
    ("PANIC", DirectiveKind.FAULT, DirectiveCategory.FAULTS, Direction.CODE_TO_AI, ("runner", "agent"), "Invariant assertion panicked inside worker process.", (_P_TARGET, _P_REASON), ("HALT", "ESCALATE", "DIAGNOSE"), ("kernel panic", "unexpected invariant breach"), "operational", "@@PANIC target=worker reason=ASSERT"),
    ("TIMEOUT", DirectiveKind.FAULT, DirectiveCategory.FAULTS, Direction.CODE_TO_AI, ("runner", "agent"), "Operation exceeded explicit bounded timeout budget.", (_P_TARGET, _P_MS), ("RETRY", "KILL", "ABORT", "ESCALATE"), ("TimeoutExpired", "deadline exceeded"), "core", "@@TIMEOUT target=suite ms=30000"),
    ("EXPIRED", DirectiveKind.FAULT, DirectiveCategory.FAULTS, Direction.CODE_TO_AI, ("runner", "agent"), "Lease, token, cache entry, or freshness date expired.", (_P_TARGET,), ("SYNC", "UPDATE", "AUDIT"), ("stale_after expired", "ttl expired"), "operational", "@@EXPIRED target=doc_freshness"),
    ("CONFLICT", DirectiveKind.FAULT, DirectiveCategory.FAULTS, Direction.CODE_TO_AI, ("runner", "agent"), "Write-write, merge, or Bernstein wave overlap detected.", (_P_PATH, _P_REASON), ("SPLIT", "DIFF", "ESCALATE", "ABORT"), ("merge conflict", "bernstein overlap"), "core", "@@CONFLICT path=plugin.py reason=WRITE_WRITE"),
    ("COLLISION", DirectiveKind.FAULT, DirectiveCategory.FAULTS, Direction.CODE_TO_AI, ("runner", "agent"), "Namespace collision across CLI commands, MCP tools, or URIs.", (_P_KEY, _P_TARGET), ("PATCH", "BLOCK", "ABORT"), ("conflicting subparser", "duplicate tool name"), "core", "@@COLLISION key=commands target=cli"),
    ("MISSING", DirectiveKind.FAULT, DirectiveCategory.FAULTS, Direction.CODE_TO_AI, ("runner", "agent"), "Required file, manifest, key, or dependency was not found.", (_P_PATH, _P_KEY), ("CREATE", "INSTALL", "FIND", "ABORT"), ("Errno 2", "FileNotFoundError", "-32002"), "core", "@@MISSING path=pack.toml"),
    ("SYNTAX_ERR", DirectiveKind.FAULT, DirectiveCategory.FAULTS, Direction.CODE_TO_AI, ("runner", "agent"), "Malformed source, JSON, TOML, or wire frame syntax.", (_P_PATH, _P_START), ("PATCH", "NORMALIZE", "ABORT"), ("SYNTAX_ERROR", "-32700", "JSONDecodeError"), "core", "@@SYNTAX_ERR path=frame.dirc start=3"),
    ("SCHEMA_ERR", DirectiveKind.FAULT, DirectiveCategory.FAULTS, Direction.CODE_TO_AI, ("runner", "agent"), "Payload violated typed parameter or JSON Schema contract.", (_P_KEY, _P_REASON), ("PATCH", "VALIDATE", "NACK"), ("-32602", "ValidationError", "invalid params"), "core", "@@SCHEMA_ERR key=count reason=EXPECTED_INT"),
    ("AUTH_ERR", DirectiveKind.FAULT, DirectiveCategory.FAULTS, Direction.CODE_TO_AI, ("runner", "agent"), "Missing or rejected authentication credential or CSRF token.", (_P_TARGET,), ("HALT", "WAIT_HUMAN", "ESCALATE"), ("HTTP 401", "HTTP 403", "auth failed"), "core", "@@AUTH_ERR target=api"),
    ("PERM_ERR", DirectiveKind.FAULT, DirectiveCategory.FAULTS, Direction.CODE_TO_AI, ("runner", "agent"), "Sandbox or filesystem permission denied target access.", (_P_PATH,), ("ESCALATE", "ABORT", "CHMOD"), ("PermissionError", "EACCES", "sandbox blocked"), "core", "@@PERM_ERR path=protected.env"),
    ("IO_ERR", DirectiveKind.FAULT, DirectiveCategory.FAULTS, Direction.CODE_TO_AI, ("runner", "agent"), "Filesystem read, write, or pipe I/O operation failed.", (_P_PATH, _P_RC), ("RETRY", "DIAGNOSE", "ABORT"), ("OSError", "BrokenPipeError"), "core", "@@IO_ERR path=wal.jsonl rc=5"),
    ("NET_ERR", DirectiveKind.FAULT, DirectiveCategory.FAULTS, Direction.CODE_TO_AI, ("runner", "agent"), "Network connection refused or unreachable in offline mode.", (_P_TARGET, _P_MS), ("RETRY", "DEFER", "ABORT"), ("URLError", "connection refused"), "operational", "@@NET_ERR target=endpoint ms=1500"),
    ("CYCLE_ERR", DirectiveKind.FAULT, DirectiveCategory.FAULTS, Direction.CODE_TO_AI, ("runner", "agent"), "Topological DAG check detected a dependency cycle.", (_P_TARGET,), ("SPLIT", "PLAN", "BLOCK"), ("dag cycle detected", "kahn failed"), "operational", "@@CYCLE_ERR target=wave_dag"),
    ("LEAK_ERR", DirectiveKind.FAULT, DirectiveCategory.FAULTS, Direction.CODE_TO_AI, ("gate", "agent"), "Egress firewall detected secret, PII, or non-ASCII leak.", (_P_PATH, _P_RULE), ("REDACT", "HALT", "BLOCK"), ("SEC-001", "LANG-001", "egress leak"), "core", "@@LEAK_ERR path=README.md rule=LANG-001"),
    # --- 12. WIRE_MODIFIERS (18) ---
    ("PING", DirectiveKind.PROTOCOL, DirectiveCategory.WIRE_MODIFIERS, Direction.BIDIRECTIONAL, ("any", "any"), "Check liveness of peer script, harness, or MCP channel.", (_P_MS,), ("PONG", "TIMEOUT"), ("liveness ping", "keepalive"), "core", "@@PING ms=500"),
    ("PONG", DirectiveKind.PROTOCOL, DirectiveCategory.WIRE_MODIFIERS, Direction.BIDIRECTIONAL, ("any", "any"), "Confirm liveness reply to peer PING frame.", (_P_MS,), _R_NONE, ("liveness pong", "alive reply"), "core", "@@PONG ms=1"),
    ("HEARTBEAT", DirectiveKind.PROTOCOL, DirectiveCategory.WIRE_MODIFIERS, Direction.CODE_TO_AI, ("runner", "agent"), "Periodic alive pulse emitted by long-running task.", (_P_ACTOR, _P_MS), _R_NONE, ("task heartbeat", "alive pulse"), "operational", "@@HEARTBEAT actor=worker-1 ms=5000"),
    ("NOOP", DirectiveKind.PROTOCOL, DirectiveCategory.WIRE_MODIFIERS, Direction.BIDIRECTIONAL, ("any", "any"), "Explicit no-operation confirming clean allow with zero change.", (_P_REASON,), _R_NONE, ("empty hook {}", "no action needed"), "core", "@@NOOP reason=ALREADY_CLEAN"),
    ("BEGIN", DirectiveKind.FLOW, DirectiveCategory.WIRE_MODIFIERS, Direction.BIDIRECTIONAL, ("any", "any"), "Open bounded multi-frame directive block on stdio.", (_P_TARGET, _P_VER), ("END", "EOF", "ABORT"), ("begin block", "open envelope"), "core", "@@BEGIN target=wave-1 version=1.0"),
    ("END", DirectiveKind.FLOW, DirectiveCategory.WIRE_MODIFIERS, Direction.BIDIRECTIONAL, ("any", "any"), "Close bounded multi-frame directive block cleanly.", (_P_TARGET, _P_OK), _R_NONE, ("end block", "close envelope"), "core", "@@END target=wave-1 ok=true"),
    ("EOF", DirectiveKind.FLOW, DirectiveCategory.WIRE_MODIFIERS, Direction.CODE_TO_AI, ("runner", "agent"), "Signal clean end-of-stream with zero remaining chunks.", (_P_COUNT,), _R_NONE, ("end of stream", "stream closed"), "core", "@@EOF count=12"),
    ("MORE", DirectiveKind.FLOW, DirectiveCategory.WIRE_MODIFIERS, Direction.CODE_TO_AI, ("runner", "agent"), "Indicate additional paginated chunks remain available.", (_P_COUNT, _P_LIMIT), ("SLICE", "READ", "EOF"), ("has_more true", "truncated_fields"), "core", "@@MORE count=80 limit=20"),
    ("CHUNK", DirectiveKind.FLOW, DirectiveCategory.WIRE_MODIFIERS, Direction.CODE_TO_AI, ("runner", "agent"), "Deliver numbered chunk within bounded streamed response.", (_P_START, _P_END, _P_CHARS), ("ACK", "MORE", "EOF"), ("stream chunk", "windowed slice"), "operational", "@@CHUNK start=1 end=40 chars=1420"),
    ("DRY_RUN", DirectiveKind.MODIFIER, DirectiveCategory.WIRE_MODIFIERS, Direction.BIDIRECTIONAL, ("any", "any"), "Preview planned actions with zero disk or remote mutation.", (_P_TARGET,), ("OK", "READY", "PLAN"), ("[DRY-RUN]", "--dry-run", "dry_run=true"), "core", "@@DRY_RUN target=adapt"),
    ("LIVE_RUN", DirectiveKind.MODIFIER, DirectiveCategory.WIRE_MODIFIERS, Direction.AI_TO_CODE, ("agent", "runner"), "Authorize live state mutation after dry-run verification.", (_P_TARGET, _P_DOOR), ("APPLY", "WAIT_HUMAN", "BLOCK"), ("--apply", "live mutation"), "core", "@@LIVE_RUN target=sync door=TWO_WAY_DOOR"),
    ("STRICT", DirectiveKind.MODIFIER, DirectiveCategory.WIRE_MODIFIERS, Direction.BIDIRECTIONAL, ("any", "any"), "Fail closed on any warning, schema drift, or missing field.", (_P_TARGET,), _R_NONE, ("--strict", "fail-closed mode"), "core", "@@STRICT target=publish-audit"),
    ("READ_ONLY", DirectiveKind.MODIFIER, DirectiveCategory.WIRE_MODIFIERS, Direction.BIDIRECTIONAL, ("any", "any"), "Enforce zero writes and immutable read-only mounts.", (_P_TARGET,), _R_NONE, ("mode=ro&immutable=1", "read_only=true"), "core", "@@READ_ONLY target=vault"),
    ("SANDBOXED", DirectiveKind.MODIFIER, DirectiveCategory.WIRE_MODIFIERS, Direction.BIDIRECTIONAL, ("any", "any"), "Execute strictly inside isolated workspace sandbox with no network.", (_P_TARGET,), _R_NONE, ("BypassSandbox=false", "sandboxed exec"), "core", "@@SANDBOXED target=tests"),
    ("UNSANDBOXED", DirectiveKind.MODIFIER, DirectiveCategory.WIRE_MODIFIERS, Direction.AI_TO_CODE, ("agent", "harness"), "Request minimal isolated unsandboxed call for host or network access.", (_P_TARGET, _P_DOOR), ("ALLOW", "WAIT_HUMAN", "DENY"), ("BypassSandbox=true", "host access"), "operational", "@@UNSANDBOXED target=live_xdg door=TWO_WAY_DOOR"),
    ("ATOMIC", DirectiveKind.MODIFIER, DirectiveCategory.WIRE_MODIFIERS, Direction.BIDIRECTIONAL, ("any", "any"), "Commit update via temp staging and POSIX atomic replace.", (_P_TARGET,), _R_NONE, ("atomic_write_text", "atomic swap"), "core", "@@ATOMIC target=packs.lock"),
    ("IDEMPOTENT", DirectiveKind.MODIFIER, DirectiveCategory.WIRE_MODIFIERS, Direction.BIDIRECTIONAL, ("any", "any"), "Guarantee repeated execution produces identical state P^2 = P.", (_P_TARGET,), _R_NONE, ("idempotent op", "P(P(x)) == P(x)"), "core", "@@IDEMPOTENT target=normalize"),
    ("LOCKED", DirectiveKind.MODIFIER, DirectiveCategory.WIRE_MODIFIERS, Direction.CODE_TO_AI, ("gate", "agent"), "Indicate immutable lock or quarantine seal is active.", (_P_TARGET, _P_SHA), _R_NONE, ("locked manifest", "immutable guard"), "core", "@@LOCKED target=packs.lock sha256=abcdef123456"),
)

DIRECTIVE_LEXICON: tuple[DirectiveSpec, ...] = tuple(
    DirectiveSpec(
        token=row[0],
        kind=row[1],
        category=row[2],
        direction=row[3],
        actors=row[4],
        summary=row[5],
        typed_params=row[6],
        replies=row[7],
        replaces=row[8],
        tier=row[9],
        example=row[10],
    )
    for row in _RAW_SPECS
)

DIRECTIVE_REGISTRY: dict[str, DirectiveSpec] = {
    spec.token: spec for spec in DIRECTIVE_LEXICON
}


def _canonical_sha256(payload: dict[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def audit_lexicon_integrity() -> dict[str, Any]:
    """Verify lexical, uniqueness, single-word ratio, and FSM reply invariants."""
    errors: list[str] = []
    seen: set[str] = set()
    single_word_count = 0
    two_word_count = 0
    three_word_count = 0

    for spec in DIRECTIVE_LEXICON:
        if spec.token in seen:
            errors.append(f"Duplicate directive token: {spec.token}")
        seen.add(spec.token)
        if not TOKEN_PATTERN.fullmatch(spec.token):
            errors.append(f"Invalid uppercase directive token format: {spec.token}")
        if spec.word_count == 1:
            single_word_count += 1
        elif spec.word_count == 2:
            two_word_count += 1
        else:
            three_word_count += 1
        if not spec.summary.strip():
            errors.append(f"Empty summary for token: {spec.token}")
        summary_words = len(spec.summary.split())
        if summary_words > 20:
            errors.append(f"Summary exceeds 20 words ({summary_words}) for {spec.token}")
        if not spec.example.startswith(f"@@{spec.token}"):
            errors.append(f"Example for {spec.token} must start with '@@{spec.token}'")
        for reply in spec.replies:
            if reply not in DIRECTIVE_REGISTRY:
                errors.append(f"Unknown reply token {reply!r} referenced by {spec.token}")

    total = len(DIRECTIVE_LEXICON)
    single_ratio = round(single_word_count / total, 4) if total else 0.0
    if single_ratio < SINGLE_WORD_MIN_RATIO:
        errors.append(
            f"Single-word ratio {single_ratio} is below threshold {SINGLE_WORD_MIN_RATIO}"
        )

    result: dict[str, Any] = {
        "valid": len(errors) == 0,
        "total_directives": total,
        "unique_tokens": len(seen),
        "single_word_count": single_word_count,
        "two_word_count": two_word_count,
        "three_word_count": three_word_count,
        "single_word_ratio": single_ratio,
        "categories_count": len(DirectiveCategory),
        "scalar_types_count": len(ScalarType),
        "errors": errors,
    }
    result["receipt_sha256"] = _canonical_sha256(result)
    return result


def list_directives(
    *,
    category: str | None = None,
    kind: str | None = None,
    direction: str | None = None,
    single_word_only: bool = False,
) -> list[dict[str, Any]]:
    """List directives filtered deterministically by category, kind, direction, or width."""
    cat_norm = category.strip().lower() if category else None
    kind_norm = kind.strip().lower() if kind else None
    dir_norm = direction.strip().lower() if direction else None

    out: list[dict[str, Any]] = []
    for spec in DIRECTIVE_LEXICON:
        if cat_norm and str(spec.category) != cat_norm:
            continue
        if kind_norm and str(spec.kind) != kind_norm:
            continue
        if dir_norm and str(spec.direction) != dir_norm:
            continue
        if single_word_only and spec.word_count != 1:
            continue
        out.append(spec.to_dict())
    return out


def lookup_directive(
    query: str = "",
    *,
    category: str | None = None,
    kind: str | None = None,
    direction: str | None = None,
    single_word_only: bool = False,
    limit: int = 25,
) -> dict[str, Any]:
    """Look up an exact directive token, alias replacement, or ranked keyword matches."""
    bounded = max(1, min(250, int(limit)))
    cleaned = query.strip()
    upper = cleaned.lstrip("@").upper()

    if upper and upper in DIRECTIVE_REGISTRY:
        spec = DIRECTIVE_REGISTRY[upper]
        return {
            "query": cleaned,
            "exact_match": True,
            "count": 1,
            "entries": [spec.to_dict()],
        }

    candidates = list_directives(
        category=category,
        kind=kind,
        direction=direction,
        single_word_only=single_word_only,
    )
    if not cleaned:
        sliced = candidates[:bounded]
        return {
            "query": cleaned,
            "exact_match": False,
            "count": len(sliced),
            "total_matching": len(candidates),
            "entries": sliced,
        }

    q_lower = cleaned.lower()
    q_terms = [tok for tok in re.findall(r"[a-z0-9_]+", q_lower) if len(tok) >= 2]
    scored: list[tuple[int, str, dict[str, Any]]] = []
    for entry in candidates:
        token = str(entry["token"])
        token_low = token.lower()
        summary_low = str(entry["summary"]).lower()
        replaces_list = [str(r).lower() for r in entry["replaces"]]
        score = 0
        if q_lower == token_low or q_lower in replaces_list:
            score += 100
        if q_lower in token_low:
            score += 40
        for alias in replaces_list:
            if q_lower in alias:
                score += 30
        if q_lower in summary_low:
            score += 20
        for term in q_terms:
            if term == token_low:
                score += 35
            elif term in token_low:
                score += 12
            if any(term in alias for alias in replaces_list):
                score += 10
            if term in summary_low:
                score += 5
            if term == str(entry["category"]):
                score += 8
        if score > 0:
            scored.append((score, token, entry))

    scored.sort(key=lambda item: (-item[0], item[1]))
    results = [item[2] for item in scored[:bounded]]
    return {
        "query": cleaned,
        "exact_match": False,
        "count": len(results),
        "total_matching": len(scored),
        "entries": results,
    }


def lexicon_stats() -> dict[str, Any]:
    """Compute summary statistics by category, kind, direction, and word count."""
    by_category = Counter(str(spec.category) for spec in DIRECTIVE_LEXICON)
    by_kind = Counter(str(spec.kind) for spec in DIRECTIVE_LEXICON)
    by_direction = Counter(str(spec.direction) for spec in DIRECTIVE_LEXICON)
    integrity = audit_lexicon_integrity()
    return {
        "total_directives": integrity["total_directives"],
        "single_word_count": integrity["single_word_count"],
        "single_word_ratio": integrity["single_word_ratio"],
        "categories_count": len(by_category),
        "scalar_types": [str(t) for t in ScalarType],
        "by_category": dict(sorted(by_category.items())),
        "by_kind": dict(sorted(by_kind.items())),
        "by_direction": dict(sorted(by_direction.items())),
        "integrity_valid": integrity["valid"],
        "receipt_sha256": integrity["receipt_sha256"],
    }


__all__ = [
    "DIRECTIVE_LEXICON",
    "DIRECTIVE_REGISTRY",
    "SINGLE_WORD_MIN_RATIO",
    "TOKEN_PATTERN",
    "Direction",
    "DirectiveCategory",
    "DirectiveKind",
    "DirectiveSpec",
    "ParamSpec",
    "ScalarType",
    "audit_lexicon_integrity",
    "lexicon_stats",
    "list_directives",
    "lookup_directive",
]
