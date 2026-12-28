"""Self-contained harness-pack/v1 plugin for AST complexity, CRAP risk, and CS lexicon."""

from __future__ import annotations

import ast
import importlib
import json
import logging
import re
import sys
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TypeVar, cast

from tqr_domain_coding.code_context_graph import (
    ACCURACY_TIERS,
    CODE_GRAPH_EDGE_KINDS,
    CodeContextGraph,
    validate_codegraph_census,
)
from tqr_domain_coding.symlease import (
    SymLeaseCoordinator,
    classify_source_delta,
    extract_symbol_signatures,
)

_DEFAULT_SYMLEASE = SymLeaseCoordinator(":memory:")

PACK_NAME = "coding"
PACK_VERSION = "2.5.0"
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
class LexiconEntry:
    """Single clean-code, computer science, or defensive engineering lexicon record."""

    term: str
    category: str
    summary: str
    invariants: tuple[str, ...]
    anti_pattern: str
    remediation: str
    aliases: tuple[str, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        """Serialize a lexicon entry into a JSON-compatible dictionary."""
        return {
            "term": self.term,
            "category": self.category,
            "summary": self.summary,
            "invariants": list(self.invariants),
            "anti_pattern": self.anti_pattern,
            "remediation": self.remediation,
            "aliases": list(self.aliases),
        }


@dataclass(frozen=True, slots=True)
class FunctionMetric:
    """Deterministic complexity, length, and CRAP risk measurement for one function."""

    name: str
    language: str
    lineno: int
    lines: int
    complexity: int
    coverage: float
    crap_score: float
    risk_band: str
    param_count: int
    issues: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        """Serialize a function metric into a JSON-compatible dictionary."""
        return {
            "name": self.name,
            "language": self.language,
            "lineno": self.lineno,
            "lines": self.lines,
            "complexity": self.complexity,
            "coverage": self.coverage,
            "crap_score": self.crap_score,
            "risk_band": self.risk_band,
            "param_count": self.param_count,
            "issues": list(self.issues),
        }


CS_LEXICON: tuple[LexiconEntry, ...] = (
    LexiconEntry(
        term="crap",
        category="complexity",
        summary="Change Risk Anti-Patterns metric combining cyclomatic complexity and test coverage.",
        invariants=(
            "CRAP(m) = comp(m)^2 * (1 - cov(m))^3 + comp(m).",
            "Keep CRAP at or below 15 for core modules and at or below 30 everywhere.",
        ),
        anti_pattern="Untested functions with nested conditionals and high branch count.",
        remediation="Add characterization tests and decompose branching logic into pure helpers.",
        aliases=("crap-score", "change-risk-anti-patterns"),
    ),
    LexiconEntry(
        term="cyclomatic-complexity",
        category="complexity",
        summary="McCabe count of linearly independent control-flow paths through a routine.",
        invariants=(
            "Base complexity starts at 1 and increments on each branch or boolean short-circuit.",
            "Target complexity <= 10 per function.",
        ),
        anti_pattern="Monolithic dispatchers mixing parsing, validation, and I/O in one block.",
        remediation="Replace nested branches with dispatch tables or early returns.",
        aliases=("mccabe", "complexity"),
    ),
    LexiconEntry(
        term="deep-module",
        category="architecture",
        summary="Module exposing a narrow, simple interface over substantial hidden implementation.",
        invariants=(
            "Callers interact with minimal public parameters.",
            "Internal invariants stay encapsulated behind stable boundaries.",
        ),
        anti_pattern="Shallow pass-through wrappers that mirror every internal field.",
        remediation="Merge leaky layers and expose domain-meaningful operations.",
        aliases=("information-hiding",),
    ),
    LexiconEntry(
        term="sans-io",
        category="architecture",
        summary="Protocol design separating pure byte-to-event state machines from socket I/O.",
        invariants=(
            "Core protocol transitions perform zero blocking system calls.",
            "Sync and async drivers share one deterministic parser.",
        ),
        anti_pattern="Embedding retry loops and network reads inside frame parsers.",
        remediation="Accept bytes and emit structured events; keep transport loops at the shell.",
        aliases=("functional-core", "imperative-shell"),
    ),
    LexiconEntry(
        term="parse-dont-validate",
        category="defensive-python",
        summary="Transform raw boundary input into typed domain objects instead of boolean checks.",
        invariants=(
            "Invalid states remain unrepresentable after boundary parsing.",
            "Downstream functions accept validated dataclasses rather than raw strings.",
        ),
        anti_pattern="Re-checking raw dict keys repeatedly across deep call stacks.",
        remediation="Parse untrusted inputs once into frozen dataclasses with __post_init__ checks.",
        aliases=("boundary-parsing", "type-driven-design"),
    ),
    LexiconEntry(
        term="mutable-default-argument",
        category="defensive-python",
        summary="Python hazard where a list, dict, or set default shares state across calls.",
        invariants=(
            "Default parameter values stay immutable (None, tuple, frozenset, scalar).",
            "Allocate fresh mutable containers inside the function body.",
        ),
        anti_pattern="Defining def collect(items=[]) and mutating items in place.",
        remediation="Accept items: Sequence[T] | None = None and copy inside the function.",
        aliases=("mutable-default",),
    ),
    LexiconEntry(
        term="constant-time-compare",
        category="defensive-python",
        summary="Timing-safe equality check for cryptographic digests, HMACs, and tokens.",
        invariants=(
            "Use hmac.compare_digest() for secret and MAC comparisons.",
            "Avoid short-circuit == checks on authentication secrets.",
        ),
        anti_pattern="Comparing API signatures with plain string equality.",
        remediation="Normalize bytes and call hmac.compare_digest(actual, expected).",
        aliases=("timing-safe", "hmac-compare"),
    ),
    LexiconEntry(
        term="characterization-test",
        category="testing",
        summary="Behavioral regression test locking observable outputs before refactoring.",
        invariants=(
            "Capture existing edge cases and failure modes before altering code structure.",
            "Keep refactoring commits behavior-preserving under passing tests.",
        ),
        anti_pattern="Rewriting legacy modules first and inventing assertions afterward.",
        remediation="Write table-driven golden tests, confirm pass, then refactor incrementally.",
        aliases=("golden-test", "pinning-test"),
    ),
    LexiconEntry(
        term="bernstein-conditions",
        category="architecture",
        summary="Read/write set disjointness criteria proving two concurrent tasks cannot race.",
        invariants=(
            "W(A) intersect W(B) == empty.",
            "W(A) intersect R(B) == empty and R(A) intersect W(B) == empty.",
        ),
        anti_pattern="Parallel workers editing overlapping files without coordination.",
        remediation="Partition write sets strictly per worker and merge through serial gates.",
        aliases=("bernstein", "write-disjointness"),
    ),
    LexiconEntry(
        term="typestate",
        category="rust-systems",
        summary="Encoding protocol or resource lifecycle states directly in compile-time types.",
        invariants=(
            "Illegal state transitions fail at compile time rather than runtime.",
            "Consuming methods move ownership from the prior state type to the next.",
        ),
        anti_pattern="Boolean flags like is_initialized checked at runtime inside every method.",
        remediation="Model distinct state structs and return the next state from transitions.",
        aliases=("state-machine-types",),
    ),
    LexiconEntry(
        term="forbid-unsafe",
        category="rust-systems",
        summary="Crate-level Rust lint attribute preventing unsafe blocks across a library.",
        invariants=(
            "Declare #![forbid(unsafe_code)] at the crate root for pure-safe kernels.",
            "Isolate FFI shims inside dedicated audited crates when unavoidable.",
        ),
        anti_pattern="Sprinkling unchecked pointer casts inside high-level parsers.",
        remediation="Use safe slice indexing, iterators, and checked arithmetic.",
        aliases=("safe-rust", "no-unsafe"),
    ),
    LexiconEntry(
        term="fail-closed",
        category="defensive-python",
        summary="Security posture that denies access or halts when validation encounters errors.",
        invariants=(
            "Missing keys, invalid schemas, and unknown states return explicit errors.",
            "Catch narrow expected exceptions rather than silencing all failures.",
        ),
        anti_pattern="Bare except blocks that return True or empty defaults on error.",
        remediation="Catch concrete exception classes and return structured error diagnostics.",
        aliases=("default-deny",),
    ),
    LexiconEntry(
        term="command-query-separation",
        category="refactoring",
        summary="Design rule separating side-effecting commands from read-only queries.",
        invariants=(
            "Query functions return values without mutating observable state.",
            "Command functions mutate state and make side effects explicit.",
        ),
        anti_pattern="Getter methods that silently mutate caches or disk files.",
        remediation="Split inspection calls from write transactions with dry-run support.",
        aliases=("cqs",),
    ),
    LexiconEntry(
        term="strangler-fig",
        category="refactoring",
        summary="Incremental migration pattern routing new behavior alongside legacy code.",
        invariants=(
            "Legacy paths stay operational until replacement parity passes tests.",
            "Each slice cuts over behind a narrow seam with fast rollback.",
        ),
        anti_pattern="Big-bang rewrites that block verification for weeks.",
        remediation="Introduce an adapter seam, migrate one vertical slice, and verify parity.",
        aliases=("incremental-migration",),
    ),
    LexiconEntry(
        term="idempotency",
        category="architecture",
        summary="Property ensuring repeated execution of an operation yields the same final state.",
        invariants=(
            "Re-running a setup, migration, or seal command produces identical receipts.",
            "Avoid duplicate records on retry.",
        ),
        anti_pattern="Append-only setup scripts that duplicate config blocks on every run.",
        remediation="Use keyed upserts, atomic rename commits, and deterministic content hashes.",
        aliases=("idempotent",),
    ),
    LexiconEntry(
        term="seam",
        category="refactoring",
        summary="Place where callers swap behavior during testing without editing production logic.",
        invariants=(
            "Inject clocks, filesystems, and clients through explicit parameters.",
            "Avoid monkey-patching private module internals in tests.",
        ),
        anti_pattern="Hardcoding global singletons and current wall-clock time deep in logic.",
        remediation="Pass lightweight protocols or dataclasses at function boundaries.",
        aliases=("dependency-seam",),
    ),
)

_RUST_FN_RE = re.compile(
    r"^\s*(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?(?:unsafe\s+)?fn\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(([^)]*)\)",
    re.MULTILINE,
)
_RUST_BRANCH_RE = re.compile(r"\b(?:if|for|while|loop|match)\b|&&|\|\||\?")
_RUST_UNSAFE_BLOCK_RE = re.compile(r"\bunsafe\s*\{")
_RUST_UNWRAP_RE = re.compile(r"\.(?:unwrap|expect)\s*\(")


CODING_PALACE_TUNNELS: tuple[dict[str, Any], ...] = (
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
        "id": "tunnel_durable_sagas_shadow_workspace",
        "domain_a": "okf",
        "domain_b": "coding",
        "type": "governance_gate",
        "hall": "verification_gate",
        "weight": 0.86,
        "bidirectional": True,
        "corpus_lending": ["quality", "experiences"],
        "boundary_object": "Write-Ahead Log Saga Recovery & Ephemeral Worktree Sandbox",
        "description": "Connects durable saga WAL to ephemeral shadow workspace staging",
        "node_a": "okf/standards/durable_sagas.md",
        "node_b": "okf/standards/shadow_workspace.md",
    },
    {
        "id": "tunnel_agent_redteam_security",
        "domain_a": "evals_governance",
        "domain_b": "coding",
        "type": "peer_association",
        "hall": "algedonic_bypass",
        "weight": 0.94,
        "bidirectional": True,
        "corpus_lending": ["quality", "experiences"],
        "boundary_object": "Adversarial Red-Team Canary & OWASP ASI Defense-in-Depth",
        "description": "Connects adversarial red-team invariant fuzzing to defense-in-depth security guide",
        "node_a": "okf/standards/agent_redteam.md",
        "node_b": "domains/coding/security/Security-Guide/00-master-index.md",
    },
    {
        "id": "tunnel_coding_quality_iso_delivery",
        "domain_a": "coding",
        "domain_b": "quality",
        "type": "governance_gate",
        "hall": "verification_gate",
        "weight": 0.95,
        "bidirectional": True,
        "corpus_lending": ["quality", "experiences"],
        "boundary_object": "ISO/IEC 25010, DORA Metrics & Classic TDD Gate",
        "description": "Lends Quality FTS5 corpus and ISO/DORA delivery gates to software engineering and refactoring",
        "node_a": "domains/coding/ccm/README.md",
        "node_b": "domains/quality/standards/quality-metrics-and-gates.md",
    },
    {
        "id": "tunnel_coding_science_formal_methods",
        "domain_a": "coding",
        "domain_b": "science",
        "type": "operational_bridge",
        "hall": "formal_isomorphism",
        "weight": 0.84,
        "bidirectional": True,
        "corpus_lending": ["science", "quality"],
        "boundary_object": "CS Algorithms, Causal DAGs & Popperian Falsification Tests",
        "description": "Bridges computer science fundamentals and debugging with causal inference and experimental falsification",
        "node_a": "domains/coding/cs-fundamentals/README.md",
        "node_b": "domains/science/ccm/README.md",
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
        "id": "tunnel_coding_linguistics_ste100",
        "domain_a": "coding",
        "domain_b": "linguistics",
        "type": "peer_association",
        "hall": "methodological",
        "weight": 0.82,
        "bidirectional": True,
        "corpus_lending": ["eloquence"],
        "boundary_object": "ASD-STE100 Controlled Specs & Error Message Clarity",
        "description": "Applies controlled technical English and EXCEPT/UNLESS AST invariance to specs and docstrings",
        "node_a": "domains/coding/software-engineering/README.md",
        "node_b": "domains/linguistics/ccm/standards/overview.md",
    },
    {
        "id": "tunnel_decision_coding_adr_doors",
        "domain_a": "decision_making",
        "domain_b": "coding",
        "type": "governance_gate",
        "hall": "algedonic_bypass",
        "weight": 0.91,
        "bidirectional": True,
        "corpus_lending": ["quality", "experiences"],
        "boundary_object": "One-Way vs Two-Way Door Taxonomy & 5-Layer Architecture ADR",
        "description": "Routes irreversible software architecture changes through One-Way Door human approval",
        "node_a": "domains/decision_making/ccm/standards/decision_taxonomy_and_routing_fsm.md",
        "node_b": "domains/coding/ccm/README.md",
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
)


def _pack_root() -> Path:
    return Path(__file__).resolve().parents[2]


def search_codegraph_vault(
    query: str,
    *,
    limit: int = 10,
    index_id: str = "codegraph",
    legacy_root: Path | None = None,
    config: Any | None = None,
    registry: Any | None = None,
) -> dict[str, Any]:
    """Query the mounted read-only codegraph SQLite vault via VaultMountService with fallback."""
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


def compute_crap_score(complexity: int, coverage: float = 0.0) -> float:
    """Compute exact CRAP risk score: comp^2 * (1 - cov)^3 + comp."""
    comp = max(1, int(complexity))
    cov = max(0.0, min(1.0, float(coverage)))
    score = (comp * comp) * ((1.0 - cov) ** 3) + comp
    return round(score, 2)


def classify_crap_band(score: float) -> str:
    """Classify a CRAP score into LOW, MODERATE, HIGH, or CRITICAL risk bands."""
    if score <= 5.0:
        return "LOW"
    if score <= 15.0:
        return "MODERATE"
    if score <= 30.0:
        return "HIGH"
    return "CRITICAL"


def lookup_lexicon_term(term: str) -> dict[str, Any] | None:
    """Look up a CS/clean-code lexicon entry by canonical term or alias."""
    needle = term.strip().lower().replace("_", "-")
    if not needle:
        return None
    for entry in CS_LEXICON:
        if entry.term == needle or needle in entry.aliases:
            return entry.to_dict()
    for entry in CS_LEXICON:
        if needle in entry.term or any(needle in alias for alias in entry.aliases):
            return entry.to_dict()
    return None


def list_lexicon_terms(category: str | None = None) -> list[dict[str, Any]]:
    """List curated CS/clean-code lexicon entries, optionally filtered by category."""
    cat_filter = category.strip().lower() if category else None
    items = [
        entry.to_dict()
        for entry in CS_LEXICON
        if cat_filter is None or entry.category == cat_filter
    ]
    return sorted(items, key=lambda item: (str(item["category"]), str(item["term"])))


def _python_function_complexity(node: ast.FunctionDef | ast.AsyncFunctionDef) -> int:
    complexity = 1
    for child in ast.walk(node):
        if isinstance(
            child,
            (
                ast.If,
                ast.For,
                ast.AsyncFor,
                ast.While,
                ast.ExceptHandler,
                ast.With,
                ast.AsyncWith,
                ast.IfExp,
            ),
        ):
            complexity += 1
        elif isinstance(child, ast.BoolOp):
            complexity += max(0, len(child.values) - 1)
        elif isinstance(child, ast.comprehension):
            complexity += len(child.ifs)
        elif isinstance(child, ast.match_case):
            complexity += 1
    return complexity


def _python_function_issues(node: ast.FunctionDef | ast.AsyncFunctionDef) -> list[str]:
    issues: list[str] = []
    for default in list(node.args.defaults) + [d for d in node.args.kw_defaults if d is not None]:
        if isinstance(default, (ast.List, ast.Dict, ast.Set)):
            issues.append("MUTABLE_DEFAULT_ARG")
            break
    if node.returns is None and not node.name.startswith("__"):
        issues.append("MISSING_RETURN_ANNOTATION")
    for child in ast.walk(node):
        if isinstance(child, ast.ExceptHandler) and child.type is None:
            issues.append("BARE_EXCEPT")
            break
    return issues


def analyze_python_source(
    source: str,
    *,
    coverage_map: Mapping[str, float] | None = None,
) -> dict[str, Any]:
    """Analyze Python AST functions for cyclomatic complexity, CRAP risk, and smells."""
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return {
            "language": "python",
            "valid_syntax": False,
            "error": f"SyntaxError at line {exc.lineno}: {exc.msg}",
            "function_count": 0,
            "max_complexity": 0,
            "max_crap_score": 0.0,
            "functions": [],
        }

    cov_lookup = dict(coverage_map or {})
    metrics: list[FunctionMetric] = []

    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        comp = _python_function_complexity(node)
        cov = float(cov_lookup.get(node.name, 0.0))
        crap = compute_crap_score(comp, cov)
        end_line = getattr(node, "end_lineno", node.lineno) or node.lineno
        lines = max(1, int(end_line) - int(node.lineno) + 1)
        param_count = (
            len(node.args.posonlyargs)
            + len(node.args.args)
            + len(node.args.kwonlyargs)
            + (1 if node.args.vararg is not None else 0)
            + (1 if node.args.kwarg is not None else 0)
        )
        issues = _python_function_issues(node)
        if comp > 10:
            issues.append("HIGH_COMPLEXITY")
        if lines > 60:
            issues.append("LONG_FUNCTION")
        metrics.append(
            FunctionMetric(
                name=node.name,
                language="python",
                lineno=int(node.lineno),
                lines=lines,
                complexity=comp,
                coverage=round(max(0.0, min(1.0, cov)), 4),
                crap_score=crap,
                risk_band=classify_crap_band(crap),
                param_count=param_count,
                issues=tuple(sorted(set(issues))),
            )
        )

    metrics.sort(key=lambda item: (item.lineno, item.name))
    return {
        "language": "python",
        "valid_syntax": True,
        "function_count": len(metrics),
        "max_complexity": max((m.complexity for m in metrics), default=0),
        "max_crap_score": max((m.crap_score for m in metrics), default=0.0),
        "functions": [m.to_dict() for m in metrics],
    }


def _extract_brace_body(source: str, open_pos: int) -> str:
    depth = 0
    idx = open_pos
    while idx < len(source):
        ch = source[idx]
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return source[open_pos : idx + 1]
        idx += 1
    return source[open_pos:]


def analyze_rust_source(
    source: str,
    *,
    coverage_map: Mapping[str, float] | None = None,
) -> dict[str, Any]:
    """Analyze Rust source functions for branch complexity, CRAP risk, and safety invariants."""
    cov_lookup = dict(coverage_map or {})
    forbid_unsafe = "#![forbid(unsafe_code)]" in source
    metrics: list[FunctionMetric] = []

    for match in _RUST_FN_RE.finditer(source):
        fn_name = match.group(1)
        params_raw = match.group(2).strip()
        param_count = len([p for p in params_raw.split(",") if p.strip()]) if params_raw else 0
        lineno = source[: match.start()].count("\n") + 1
        brace_pos = source.find("{", match.end())
        body = _extract_brace_body(source, brace_pos) if brace_pos != -1 else ""
        lines = max(1, body.count("\n") + 1)
        comp = 1 + len(_RUST_BRANCH_RE.findall(body))
        cov = float(cov_lookup.get(fn_name, 0.0))
        crap = compute_crap_score(comp, cov)

        issues: list[str] = []
        if _RUST_UNSAFE_BLOCK_RE.search(body):
            issues.append("UNSAFE_BLOCK")
        if _RUST_UNWRAP_RE.search(body):
            issues.append("UNWRAP_OR_EXPECT")
        if comp > 10:
            issues.append("HIGH_COMPLEXITY")

        metrics.append(
            FunctionMetric(
                name=fn_name,
                language="rust",
                lineno=lineno,
                lines=lines,
                complexity=comp,
                coverage=round(max(0.0, min(1.0, cov)), 4),
                crap_score=crap,
                risk_band=classify_crap_band(crap),
                param_count=param_count,
                issues=tuple(sorted(set(issues))),
            )
        )

    return {
        "language": "rust",
        "valid_syntax": True,
        "forbid_unsafe_code": forbid_unsafe,
        "function_count": len(metrics),
        "max_complexity": max((m.complexity for m in metrics), default=0),
        "max_crap_score": max((m.crap_score for m in metrics), default=0.0),
        "functions": [m.to_dict() for m in metrics],
    }


def _extract_public_signatures(source: str) -> dict[str, tuple[str, ...]]:
    tree = ast.parse(source)
    sigs: dict[str, tuple[str, ...]] = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and not node.name.startswith(
            "_"
        ):
            params = [a.arg for a in node.args.posonlyargs + node.args.args + node.args.kwonlyargs]
            sigs[node.name] = tuple(params)
    return sigs


def check_refactoring_safety(before_source: str, after_source: str) -> dict[str, Any]:
    """Compare Python public API signatures and complexity deltas across a refactoring."""
    before_metrics = analyze_python_source(before_source)
    after_metrics = analyze_python_source(after_source)
    if not before_metrics["valid_syntax"] or not after_metrics["valid_syntax"]:
        return {
            "safe": False,
            "removed_symbols": [],
            "signature_changes": [],
            "complexity_delta": 0,
            "error": "Both before_source and after_source must parse cleanly.",
        }

    before_sigs = _extract_public_signatures(before_source)
    after_sigs = _extract_public_signatures(after_source)

    removed = sorted(name for name in before_sigs if name not in after_sigs)
    sig_changes: list[dict[str, Any]] = []
    for name, old_params in sorted(before_sigs.items()):
        if name in after_sigs and after_sigs[name] != old_params:
            sig_changes.append(
                {
                    "symbol": name,
                    "before_params": list(old_params),
                    "after_params": list(after_sigs[name]),
                }
            )

    complexity_delta = int(after_metrics["max_complexity"]) - int(before_metrics["max_complexity"])
    safe = not removed and not sig_changes and complexity_delta <= 0
    return {
        "safe": safe,
        "removed_symbols": removed,
        "signature_changes": sig_changes,
        "before_max_complexity": before_metrics["max_complexity"],
        "after_max_complexity": after_metrics["max_complexity"],
        "complexity_delta": complexity_delta,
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


def _cmd_cs_lexicon(args: Any) -> int:
    action = getattr(args, "cs_lexicon_action", None) or "list"
    as_json = bool(getattr(args, "as_json", False))

    if action == "lookup":
        term = str(getattr(args, "term", ""))
        entry = lookup_lexicon_term(term)
        if entry is None:
            payload: dict[str, Any] = {"found": False, "term": term, "entry": None}
            if as_json:
                sys.stdout.write(json.dumps(payload, indent=2, sort_keys=True) + "\n")
            else:
                sys.stdout.write(f"Term not found: {term}\n")
            return 1
        payload = {"found": True, "term": entry["term"], "entry": entry}
        if as_json:
            sys.stdout.write(json.dumps(payload, indent=2, sort_keys=True) + "\n")
        else:
            sys.stdout.write(
                f"{entry['term']} [{entry['category']}]: {entry['summary']}\n"
                f"Remediation: {entry['remediation']}\n"
            )
        return 0

    category = getattr(args, "category", None)
    entries = list_lexicon_terms(category=str(category) if category else None)
    if as_json:
        sys.stdout.write(
            json.dumps(
                {
                    "pack": PACK_NAME,
                    "count": len(entries),
                    "categories": sorted({str(e["category"]) for e in entries}),
                    "entries": entries,
                },
                indent=2,
                sort_keys=True,
            )
            + "\n"
        )
    else:
        for item in entries:
            sys.stdout.write(f"- {item['term']} ({item['category']}): {item['summary']}\n")
    return 0


def _emit_coding_cli(payload: dict[str, Any], *, as_json: bool) -> int:
    if as_json:
        sys.stdout.write(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    else:
        summary = ", ".join(
            f"{k}={v}" for k, v in payload.items() if not isinstance(v, (list, dict))
        )
        sys.stdout.write(f"[coding] {summary}\n")
    return 0


def _cmd_coding(args: Any) -> int:
    action = str(getattr(args, "coding_action", None) or "status")
    as_json = bool(getattr(args, "as_json", False))

    if action == "analyze":
        target_path = Path(str(getattr(args, "path", ""))).expanduser()
        if not target_path.is_file():
            _emit_coding_cli(
                {"valid_syntax": False, "error": f"File not found: {target_path}"},
                as_json=as_json,
            )
            return 1
        lang = str(getattr(args, "language", "") or "").strip().lower()
        if not lang:
            lang = "rust" if target_path.suffix.lower() == ".rs" else "python"
        src = target_path.read_text(encoding="utf-8")
        res = analyze_rust_source(src) if lang == "rust" else analyze_python_source(src)
        res["path"] = str(target_path)
        _emit_coding_cli(res, as_json=as_json)
        return 0 if bool(res.get("valid_syntax", False)) else 1

    if action == "refactor-check":
        before_p = Path(str(getattr(args, "before", ""))).expanduser()
        after_p = Path(str(getattr(args, "after", ""))).expanduser()
        if not before_p.is_file() or not after_p.is_file():
            _emit_coding_cli(
                {"safe": False, "error": "Both before and after files must exist."},
                as_json=as_json,
            )
            return 1
        res = check_refactoring_safety(
            before_p.read_text(encoding="utf-8"),
            after_p.read_text(encoding="utf-8"),
        )
        _emit_coding_cli(res, as_json=as_json)
        return 0 if bool(res.get("safe", False)) else 1

    if action == "vault-search":
        query = str(getattr(args, "query", ""))
        limit = int(getattr(args, "limit", 10))
        res = search_codegraph_vault(query, limit=limit)
        return _emit_coding_cli(res, as_json=as_json)

    if action == "code-graph":
        target_dir = Path(str(getattr(args, "root", "."))).expanduser()
        seed = str(getattr(args, "target", "")).strip()
        max_hops = int(getattr(args, "max_hops", 3))
        if not target_dir.is_dir():
            _emit_coding_cli(
                {"valid": False, "error": f"Directory not found: {target_dir}"},
                as_json=as_json,
            )
            return 1
        sources = {
            p.relative_to(target_dir).as_posix(): p.read_text(encoding="utf-8", errors="ignore")
            for p in sorted(target_dir.rglob("*.py"))[:200]
        }
        graph = CodeContextGraph()
        indexed = graph.index_sources(sources)
        if seed:
            radius = graph.query_blast_radius(seed, max_hops=max_hops)
            tests = graph.select_affected_tests([seed], max_hops=max_hops)
            return _emit_coding_cli({"indexed": indexed, "blast_radius": radius, "affected_tests": tests}, as_json=as_json)
        return _emit_coding_cli({"indexed": indexed, "edge_kinds": list(CODE_GRAPH_EDGE_KINDS)}, as_json=as_json)

    if action == "symlease":
        sym_action = str(getattr(args, "symlease_action", "status") or "status").strip().lower()
        db_opt = str(getattr(args, "db", "") or "").strip()
        coord = SymLeaseCoordinator(db_opt) if db_opt else _DEFAULT_SYMLEASE
        lang = str(getattr(args, "language", "python") or "python").strip().lower()
        mod_name = str(getattr(args, "module_name", "module") or "module").strip()
        if sym_action == "signatures":
            src_path = Path(str(getattr(args, "path", "") or "")).expanduser()
            if not src_path.is_file():
                _emit_coding_cli({"ok": False, "error": f"File not found: {src_path}"}, as_json=as_json)
                return 1
            syms = extract_symbol_signatures(
                src_path.read_text(encoding="utf-8"),
                module_name=mod_name or src_path.stem,
                language=lang,
            )
            return _emit_coding_cli(
                {"ok": True, "count": len(syms), "symbols": {k: v.to_dict() for k, v in syms.items()}},
                as_json=as_json,
            )
        if sym_action == "delta":
            before_p = Path(str(getattr(args, "before", "") or "")).expanduser()
            after_p = Path(str(getattr(args, "after", "") or "")).expanduser()
            if not before_p.is_file() or not after_p.is_file():
                _emit_coding_cli({"ok": False, "error": "Both --before and --after files must exist."}, as_json=as_json)
                return 1
            res = classify_source_delta(
                before_p.read_text(encoding="utf-8"),
                after_p.read_text(encoding="utf-8"),
                module_name=mod_name,
                language=lang,
            )
            return _emit_coding_cli(res, as_json=as_json)
        if sym_action == "acquire":
            agent_id = str(getattr(args, "agent", "") or "").strip()
            reads = [s.strip() for s in str(getattr(args, "read_symbols", "") or "").split(",") if s.strip()]
            w_body = [s.strip() for s in str(getattr(args, "write_body_symbols", "") or "").split(",") if s.strip()]
            w_sig = [s.strip() for s in str(getattr(args, "write_sig_symbols", "") or "").split(",") if s.strip()]
            res = coord.acquire(
                agent_id,
                read_symbols=reads,
                write_body_symbols=w_body,
                write_sig_symbols=w_sig,
                allow_deferred_ssi=bool(getattr(args, "allow_deferred_ssi", False)),
            )
            _emit_coding_cli(res, as_json=as_json)
            return 0 if bool(res.get("granted", False)) else 1
        if sym_action == "verify-edit":
            agent_id = str(getattr(args, "agent", "") or "").strip()
            before_p = Path(str(getattr(args, "before", "") or "")).expanduser()
            after_p = Path(str(getattr(args, "after", "") or "")).expanduser()
            if not before_p.is_file() or not after_p.is_file():
                _emit_coding_cli({"valid": False, "error": "Both --before and --after files must exist."}, as_json=as_json)
                return 1
            res = coord.verify_edit(
                agent_id,
                before_p.read_text(encoding="utf-8"),
                after_p.read_text(encoding="utf-8"),
                module_name=mod_name,
                language=lang,
            )
            _emit_coding_cli(res, as_json=as_json)
            return 0 if bool(res.get("valid", False)) else 1
        if sym_action == "cycles":
            return _emit_coding_cli(coord.detect_ssi_cycles(), as_json=as_json)
        if sym_action == "release":
            return _emit_coding_cli(coord.release(str(getattr(args, "agent", "") or "")), as_json=as_json)
        return _emit_coding_cli(coord.status(), as_json=as_json)

    status_payload: dict[str, Any] = {
        "status": "ok",
        "pack": PACK_NAME,
        "version": PACK_VERSION,
        "protocol": PACK_PROTOCOL,
        "lexicon_count": len(CS_LEXICON),
        "tunnel_count": len(CODING_PALACE_TUNNELS),
        "source_index": "codegraph",
    }
    return _emit_coding_cli(status_payload, as_json=as_json)


def _run_code_graph_action(arguments: Mapping[str, Any]) -> dict[str, Any]:
    action = str(arguments.get("action", "index")).strip().lower()
    if action == "census":
        raw_manifest = arguments.get("census_manifest")
        manifest = raw_manifest if isinstance(raw_manifest, Mapping) else {}
        return validate_codegraph_census(manifest)

    graph = CodeContextGraph()
    raw_sources = arguments.get("sources")
    sources = (
        {str(k): str(v) for k, v in raw_sources.items()}
        if isinstance(raw_sources, Mapping)
        else {}
    )
    indexed = graph.index_sources(sources)

    raw_compiler = arguments.get("compiler_occurrences")
    compiler_res: dict[str, Any] | None = None
    if isinstance(raw_compiler, list) and raw_compiler:
        compiler_res = graph.ingest_compiler_index_occurrences(
            [o for o in raw_compiler if isinstance(o, Mapping)]
        )

    max_hops = int(arguments.get("max_hops", 3))
    max_nodes = int(arguments.get("max_nodes", 50))
    if action == "blast_radius":
        target = str(arguments.get("target", ""))
        return {
            "indexed": indexed,
            "compiler_index": compiler_res,
            "blast_radius": graph.query_blast_radius(target, max_hops=max_hops, max_nodes=max_nodes),
        }
    if action == "select_tests":
        raw_targets = arguments.get("changed_targets")
        targets = [str(t) for t in raw_targets] if isinstance(raw_targets, list) else []
        if not targets and arguments.get("target"):
            targets = [str(arguments["target"])]
        return {
            "indexed": indexed,
            "compiler_index": compiler_res,
            "affected_tests": graph.select_affected_tests(targets, max_hops=max_hops),
        }
    return {
        "indexed": indexed,
        "compiler_index": compiler_res,
        "edge_kinds": list(CODE_GRAPH_EDGE_KINDS),
        "accuracy_tiers": list(ACCURACY_TIERS),
    }


def _run_symlease_action(arguments: Mapping[str, Any]) -> dict[str, Any]:
    action = str(arguments.get("action", "status")).strip().lower()
    db_path = str(arguments.get("db_path", "") or "").strip()
    coord = SymLeaseCoordinator(db_path) if db_path else _DEFAULT_SYMLEASE
    lang = str(arguments.get("language", "python")).strip().lower()
    mod_name = str(arguments.get("module_name", "module")).strip() or "module"

    if action == "signatures":
        syms = extract_symbol_signatures(
            str(arguments.get("source", "")),
            module_name=mod_name,
            language=lang,
        )
        return {
            "ok": True,
            "module": mod_name,
            "count": len(syms),
            "symbols": {k: v.to_dict() for k, v in syms.items()},
        }
    if action == "delta":
        return classify_source_delta(
            str(arguments.get("before_source", "")),
            str(arguments.get("after_source", "")),
            module_name=mod_name,
            language=lang,
        )
    if action == "acquire":
        return coord.acquire(
            str(arguments.get("agent_id", "")),
            read_symbols=[str(s) for s in (arguments.get("read_symbols") or [])],
            write_body_symbols=[str(s) for s in (arguments.get("write_body_symbols") or [])],
            write_sig_symbols=[str(s) for s in (arguments.get("write_sig_symbols") or [])],
            ttl_sec=int(arguments.get("ttl_sec", 300)),
            allow_deferred_ssi=bool(arguments.get("allow_deferred_ssi", False)),
        )
    if action == "verify_edit":
        return coord.verify_edit(
            str(arguments.get("agent_id", "")),
            str(arguments.get("before_source", "")),
            str(arguments.get("after_source", "")),
            module_name=mod_name,
            language=lang,
        )
    if action == "cycles":
        return coord.detect_ssi_cycles()
    if action == "release":
        return coord.release(str(arguments.get("agent_id", "")))
    return coord.status()


def _build_fastapi_router() -> Any | None:
    try:
        from fastapi import APIRouter
    except ImportError:
        return None

    router = APIRouter()

    @router.get("/status")
    def coding_status() -> dict[str, Any]:
        return {
            "status": "ok",
            "pack": PACK_NAME,
            "version": PACK_VERSION,
            "protocol": PACK_PROTOCOL,
            "cli_subcommands": ["cs-lexicon", "coding"],
            "supported_languages": ["python", "rust"],
            "lexicon_count": len(CS_LEXICON),
            "capabilities": [
                "ast-complexity",
                "crap-risk-scoring",
                "refactoring-safety",
                "cs-lexicon",
                "codegraph-vault-search",
                "code-context-graph",
                "symlease-ssi-concurrency",
            ],
        }

    @router.post("/diagnostics")
    def coding_diagnostics(payload: dict[str, Any]) -> dict[str, Any]:
        source = str(payload.get("source", ""))
        language = str(payload.get("language", "python")).strip().lower()
        raw_cov = payload.get("coverage")
        cov_map = (
            {str(k): float(v) for k, v in raw_cov.items()} if isinstance(raw_cov, dict) else None
        )
        result = (
            analyze_rust_source(source, coverage_map=cov_map)
            if language == "rust"
            else analyze_python_source(source, coverage_map=cov_map)
        )
        before_source = payload.get("before_source")
        if isinstance(before_source, str) and language == "python":
            result["refactoring_safety"] = check_refactoring_safety(before_source, source)
        return result

    @router.get("/lexicon")
    def coding_lexicon(term: str | None = None, category: str | None = None) -> dict[str, Any]:
        if term:
            found = lookup_lexicon_term(term)
            return {"found": found is not None, "term": term, "entry": found}
        entries = list_lexicon_terms(category=category)
        return {"count": len(entries), "entries": entries}

    @router.post("/code-graph")
    def coding_code_graph(payload: dict[str, Any]) -> dict[str, Any]:
        return _run_code_graph_action(payload)

    @router.post("/symlease")
    def coding_symlease(payload: dict[str, Any]) -> dict[str, Any]:
        return _run_symlease_action(payload)

    return router


class CodingPackPlugin:
    """HarnessPack v1 plugin for Python/Rust AST complexity, CRAP risk, and CS lexicon."""

    name = PACK_NAME
    version = PACK_VERSION
    pack_protocol = PACK_PROTOCOL
    tier = "public"
    private_quarantined = False
    allow_public_release = True

    @hookimpl
    def register_cli_commands(self, subparsers: Any) -> list[str]:
        """Attach the cs-lexicon and coding CLI subcommands dynamically."""
        p_lex = subparsers.add_parser(
            "cs-lexicon",
            help="Query the curated clean-code and defensive engineering CS lexicon.",
        )
        p_lex.add_argument(
            "--json",
            action="store_true",
            dest="as_json",
            help="Emit machine-readable JSON output.",
        )
        lex_sub = p_lex.add_subparsers(dest="cs_lexicon_action", required=False)

        p_lookup = lex_sub.add_parser("lookup", help="Look up a single CS or clean-code term.")
        p_lookup.add_argument("term", help="Term or alias to resolve (for example: crap).")
        p_lookup.add_argument("--json", action="store_true", dest="as_json")
        p_lookup.set_defaults(func=_cmd_cs_lexicon)

        p_list = lex_sub.add_parser("list", help="List all curated CS lexicon terms.")
        p_list.add_argument("--category", default=None, help="Optional category filter.")
        p_list.add_argument("--json", action="store_true", dest="as_json")
        p_list.set_defaults(func=_cmd_cs_lexicon)

        p_lex.set_defaults(func=_cmd_cs_lexicon)

        p_cod = subparsers.add_parser(
            "coding",
            help="Run Python/Rust AST complexity, refactoring safety, and codegraph vault search.",
        )
        p_cod.add_argument("--json", action="store_true", dest="as_json")
        p_cod.set_defaults(func=_cmd_coding)
        cod_sub = p_cod.add_subparsers(dest="coding_action", required=False)

        p_cod_st = cod_sub.add_parser("status", help="Display coding pack status.")
        p_cod_st.add_argument("--json", action="store_true", dest="as_json")
        p_cod_st.set_defaults(func=_cmd_coding)

        p_an = cod_sub.add_parser("analyze", help="Analyze Python or Rust source complexity and CRAP.")
        p_an.add_argument("path", help="Path to source file.")
        p_an.add_argument("--language", default="", choices=["", "python", "rust"])
        p_an.add_argument("--json", action="store_true", dest="as_json")
        p_an.set_defaults(func=_cmd_coding)

        p_ref = cod_sub.add_parser("refactor-check", help="Check Python refactoring signature safety.")
        p_ref.add_argument("before", help="Path to original Python file.")
        p_ref.add_argument("after", help="Path to refactored Python file.")
        p_ref.add_argument("--json", action="store_true", dest="as_json")
        p_ref.set_defaults(func=_cmd_coding)

        p_vs = cod_sub.add_parser("vault-search", help="Search the read-only codegraph SQLite vault.")
        p_vs.add_argument("query", help="Search query text.")
        p_vs.add_argument("--limit", type=int, default=10)
        p_vs.add_argument("--json", action="store_true", dest="as_json")
        p_vs.set_defaults(func=_cmd_coding)

        p_cg = cod_sub.add_parser("code-graph", help="Index Python sources into CodeContextGraph and trace blast radius.")
        p_cg.add_argument("--root", default=".", help="Source directory to index.")
        p_cg.add_argument("--target", default="", help="Optional symbol or file path for blast-radius query.")
        p_cg.add_argument("--max-hops", type=int, default=3)
        p_cg.add_argument("--json", action="store_true", dest="as_json")
        p_cg.set_defaults(func=_cmd_coding)

        p_sl = cod_sub.add_parser("symlease", help="Coordinate AST symbol signature leases and Cahill SSI checks.")
        p_sl.add_argument(
            "--action",
            dest="symlease_action",
            default="status",
            choices=["signatures", "delta", "acquire", "verify-edit", "cycles", "release", "status"],
        )
        p_sl.add_argument("--path", default="", help="Source file path for signature extraction.")
        p_sl.add_argument("--before", default="", help="Original source file path.")
        p_sl.add_argument("--after", default="", help="Modified source file path.")
        p_sl.add_argument("--module-name", dest="module_name", default="module")
        p_sl.add_argument("--language", default="python", choices=["python", "rust"])
        p_sl.add_argument("--db", default="", help="Optional SQLite-WAL ledger path.")
        p_sl.add_argument("--agent", default="", help="Agent identifier for lease operations.")
        p_sl.add_argument("--read-symbols", dest="read_symbols", default="", help="Comma-separated read symbol IDs.")
        p_sl.add_argument("--write-body-symbols", dest="write_body_symbols", default="", help="Comma-separated body-write symbol IDs.")
        p_sl.add_argument("--write-sig-symbols", dest="write_sig_symbols", default="", help="Comma-separated signature-write symbol IDs.")
        p_sl.add_argument("--allow-deferred-ssi", dest="allow_deferred_ssi", action="store_true")
        p_sl.add_argument("--json", action="store_true", dest="as_json")
        p_sl.set_defaults(func=_cmd_coding)

        return ["cs-lexicon", "coding"]

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose coding_cs_lexicon and coding_ast_metrics MCP tools."""

        def _handle_lexicon(arguments: dict[str, Any]) -> dict[str, Any]:
            action = str(arguments.get("action", "list")).strip().lower()
            term = arguments.get("term")
            if action == "lookup" or (isinstance(term, str) and term.strip()):
                entry = lookup_lexicon_term(str(term or ""))
                return {"found": entry is not None, "term": str(term or ""), "entry": entry}
            category = arguments.get("category")
            entries = list_lexicon_terms(category=str(category) if category else None)
            return {"count": len(entries), "entries": entries}

        def _handle_ast_metrics(arguments: dict[str, Any]) -> dict[str, Any]:
            source = str(arguments.get("source", ""))
            language = str(arguments.get("language", "python")).strip().lower()
            raw_cov = arguments.get("coverage")
            cov_map = (
                {str(k): float(v) for k, v in raw_cov.items()}
                if isinstance(raw_cov, dict)
                else None
            )
            result = (
                analyze_rust_source(source, coverage_map=cov_map)
                if language == "rust"
                else analyze_python_source(source, coverage_map=cov_map)
            )
            before_source = arguments.get("before_source")
            if isinstance(before_source, str) and language == "python":
                result["refactoring_safety"] = check_refactoring_safety(before_source, source)
            return result

        return [
            {
                "name": "coding_cs_lexicon",
                "description": (
                    "Look up or list curated computer science, clean-code, and defensive "
                    "Python/Rust engineering invariants."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "action": {"type": "string", "enum": ["lookup", "list"]},
                        "term": {"type": "string"},
                        "category": {"type": "string"},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_lexicon,
                "source": PACK_NAME,
            },
            {
                "name": "coding_ast_metrics",
                "description": (
                    "Compute Python or Rust cyclomatic complexity, CRAP risk scores, "
                    "defensive smells, and optional refactoring signature safety."
                ),
                "inputSchema": {
                    "type": "object",
                    "required": ["source"],
                    "properties": {
                        "source": {"type": "string"},
                        "language": {"type": "string", "enum": ["python", "rust"]},
                        "coverage": {
                            "type": "object",
                            "additionalProperties": {"type": "number"},
                        },
                        "before_source": {"type": "string"},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_ast_metrics,
                "source": PACK_NAME,
            },
            {
                "name": "coding_code_graph",
                "description": (
                    "Build an AST and compiler-indexed Code Context Graph, validate census manifests, "
                    "compute multi-hop blast radius, and select affected tests."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "action": {
                            "type": "string",
                            "enum": ["index", "blast_radius", "select_tests", "census"],
                        },
                        "sources": {
                            "type": "object",
                            "additionalProperties": {"type": "string"},
                        },
                        "compiler_occurrences": {
                            "type": "array",
                            "items": {"type": "object"},
                        },
                        "target": {"type": "string"},
                        "changed_targets": {
                            "type": "array",
                            "items": {"type": "string"},
                        },
                        "max_hops": {"type": "integer", "minimum": 1, "maximum": 8},
                        "max_nodes": {"type": "integer", "minimum": 1, "maximum": 200},
                        "census_manifest": {"type": "object"},
                    },
                    "additionalProperties": False,
                },
                "handler": _run_code_graph_action,
                "source": PACK_NAME,
            },
            {
                "name": "coding_symlease",
                "description": (
                    "Hash AST symbol signatures, classify body vs signature deltas, "
                    "and coordinate Cahill SSI SQLite-WAL leases across parallel agents."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "action": {
                            "type": "string",
                            "enum": [
                                "signatures",
                                "delta",
                                "acquire",
                                "verify_edit",
                                "cycles",
                                "release",
                                "status",
                            ],
                        },
                        "source": {"type": "string"},
                        "before_source": {"type": "string"},
                        "after_source": {"type": "string"},
                        "module_name": {"type": "string"},
                        "language": {"type": "string", "enum": ["python", "rust"]},
                        "db_path": {"type": "string"},
                        "agent_id": {"type": "string"},
                        "read_symbols": {"type": "array", "items": {"type": "string"}},
                        "write_body_symbols": {"type": "array", "items": {"type": "string"}},
                        "write_sig_symbols": {"type": "array", "items": {"type": "string"}},
                        "ttl_sec": {"type": "integer", "minimum": 1, "maximum": 86400},
                        "allow_deferred_ssi": {"type": "boolean"},
                    },
                    "additionalProperties": False,
                },
                "handler": _run_symlease_action,
                "source": PACK_NAME,
            },
        ]

    @hookimpl
    def register_fastapi_routers(self) -> list[Any]:
        """Mount the /api/v1/packs/coding/{status,diagnostics,lexicon} HTTP router."""
        router = _build_fastapi_router()
        return [(PACK_NAME, router)] if router is not None else []

    @hookimpl
    def register_workbench_views(self) -> list[dict[str, Any]]:
        """Register the Coding Workbench navigation tab."""
        return [
            {
                "id": "pack-coding",
                "label": "Coding",
                "route": "#view=pack-coding",
                "endpoint": "/api/v1/packs/coding/status",
                "pack": PACK_NAME,
                "description": (
                    "Python and Rust AST complexity, CRAP risk analyzer, and CS lexicon."
                ),
            }
        ]

    @hookimpl
    def register_palace_wings(self) -> list[dict[str, Any]]:
        """Declare the dynamic Coding knowledge wing and canonical 8-field tunnels."""
        return [
            {
                "id": "coding",
                "name": "Coding Wing",
                "pack": PACK_NAME,
                "tier": "public",
                "halls": [
                    "methodological",
                    "formal_isomorphism",
                    "verification_gate",
                    "algedonic_bypass",
                ],
                "tunnels": [dict(tunnel) for tunnel in CODING_PALACE_TUNNELS],
                "description": (
                    "AST complexity, CRAP risk scoring, refactoring safety, and CS lexicon."
                ),
            }
        ]

    @hookimpl
    def register_data_vaults(self) -> list[dict[str, Any]]:
        """Declare the read-only local SQLite codegraph vault descriptor."""
        return [
            {
                "id": "coding-codegraph-vault",
                "vault_id": "coding-codegraph-vault",
                "pack": PACK_NAME,
                "tier": "public",
                "kind": "code-graph",
                "engine": "sqlite-fts5",
                "source_index": "codegraph",
                "source_relpath": "var/state/codegraph.sqlite",
                "read_only": True,
                "storage_scope": "local-xdg-data",
                "relative_path": "vaults/coding",
                "description": "Read-only SQLite codegraph symbol and call-edge index.",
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
                "id": "coding-line",
                "line_id": "coding-line",
                "name": "coding-line",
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
        """Return the declarative coding diagnostics workflow formula."""
        return [
            {
                "id": "coding_flow",
                "pack": PACK_NAME,
                "spec": "workflows/coding_flow.yaml",
                "protocol": PACK_PROTOCOL,
                "stages": ["analyze", "verify-refactor", "report"],
            }
        ]
