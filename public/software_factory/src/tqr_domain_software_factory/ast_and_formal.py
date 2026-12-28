"""AST semantic intent, diff delta extraction, DesignBureau, and formal interleaving checks."""

from __future__ import annotations

import ast
import copy
import hashlib
import json
import re
from collections import defaultdict, deque
from collections.abc import Callable, Mapping, Sequence
from dataclasses import asdict, dataclass, field
from pathlib import Path, PurePosixPath
from typing import Any

from .forge_crm import SEMANTIC_INTENT_GROUPS, AstSymbolDelta

_COMPLEXITY_THRESHOLD = 12

_TEST_DIR_PARTS = frozenset({"tests", "test", "__tests__", "fixtures", "e2e"})
_TEST_FILE_PATTERNS = (
    "test_*.py",
    "*_test.py",
    "*.test.ts",
    "*.spec.ts",
    "*.test.js",
    "*.spec.js",
    "*_test.go",
    "*_test.rs",
    "conftest.py",
)

_DOC_EXTS = frozenset({".md", ".rst", ".txt", ".adoc"})
_DOC_DIR_PARTS = frozenset({"docs", "doc", "specs", "rfc", "rfcs", "adr", "adrs"})
_DOC_STEMS = frozenset({"README", "CHANGELOG", "LICENSE", "CONTRIBUTING", "AGENTS"})

_PERSISTENCE_DIR_PARTS = frozenset(
    {"migrations", "migration", "alembic", "schema", "schemas", "db", "database", "models", "sql"}
)
_PERSISTENCE_EXTS = frozenset({".sql", ".prisma", ".ddl"})
_PERSISTENCE_NAME_TOKENS = ("schema", "migration", "models", "contracts", "db")

_CONFIG_EXTS = frozenset(
    {".toml", ".yaml", ".yml", ".json", ".ini", ".cfg", ".conf", ".env", ".lock", ".mk"}
)
_CONFIG_FILENAMES = frozenset(
    {
        "Dockerfile",
        "Makefile",
        "Justfile",
        "pyproject.toml",
        "package.json",
        "Cargo.toml",
        "requirements.txt",
        ".gitignore",
    }
)
_CONFIG_DIR_PARTS = frozenset(
    {".github", ".gitlab", "ci", "config", "configs", "deploy", "helm", "k8s", "terraform"}
)

_PUBLIC_API_DIR_PARTS = frozenset(
    {"api", "routes", "router", "routers", "endpoints", "handlers", "controllers", "views", "cli", "rpc", "public"}
)
_PUBLIC_API_EXTS = frozenset({".proto", ".graphql", ".gql", ".openapi"})
_PUBLIC_API_FILENAMES = frozenset(
    {"__init__.py", "main.py", "app.py", "server.py", "routes.py", "urls.py", "index.ts", "index.js", "mod.rs", "lib.rs"}
)

_STUB_COMMENT_RE = re.compile(r"\b(TODO|FIXME|XXX|HACK)\b")
_SQL_DDL_RE = re.compile(r"\b(CREATE\s+TABLE|ALTER\s+TABLE|DROP\s+TABLE|ADD\s+COLUMN)\b", re.IGNORECASE)
_ROUTE_PATCH_RE = re.compile(
    r"(@(?:app|router|bp)\.(?:get|post|put|patch|delete|route)\b|APIRouter\b|^\+\s*pub\s+fn\b|^\+\s*export\s+(?:async\s+)?function\b)",
    re.MULTILINE,
)


def _validated_group(group: str) -> str:
    return group if group in SEMANTIC_INTENT_GROUPS else "core_logic"


def classify_file_intent(rel_path: str, patch_text: str = "") -> str:
    """Map a repository relative path and optional patch into SEMANTIC_INTENT_GROUPS."""
    norm = rel_path.replace("\\", "/").strip()
    p = PurePosixPath(norm)
    parts = {part.lower() for part in p.parts[:-1]}
    name = p.name
    stem_upper = p.stem.upper()
    suffix = p.suffix.lower()

    if parts & _TEST_DIR_PARTS or any(p.match(pat) for pat in _TEST_FILE_PATTERNS):
        return _validated_group("tests_witnesses")
    if suffix in _DOC_EXTS or parts & _DOC_DIR_PARTS or stem_upper in _DOC_STEMS:
        return _validated_group("docs_specs")
    if (
        parts & _PERSISTENCE_DIR_PARTS
        or suffix in _PERSISTENCE_EXTS
        or any(tok in name.lower() for tok in _PERSISTENCE_NAME_TOKENS)
        or (patch_text and _SQL_DDL_RE.search(patch_text))
    ):
        return _validated_group("persistence_schema")
    if suffix in _CONFIG_EXTS or name in _CONFIG_FILENAMES or parts & _CONFIG_DIR_PARTS:
        return _validated_group("config_deps")
    if (
        parts & _PUBLIC_API_DIR_PARTS
        or suffix in _PUBLIC_API_EXTS
        or name in _PUBLIC_API_FILENAMES
        or (patch_text and _ROUTE_PATCH_RE.search(patch_text))
    ):
        return _validated_group("public_api")
    return _validated_group("core_logic")


def _added_lines_from_patch(patch_text: str) -> list[tuple[int, str]]:
    added: list[tuple[int, str]] = []
    cur_new = 0
    hunk_re = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")
    for raw in patch_text.splitlines():
        m = hunk_re.match(raw)
        if m:
            cur_new = int(m.group(1))
            continue
        if raw.startswith(("+++", "---")):
            continue
        if raw.startswith("+"):
            added.append((max(1, cur_new), raw[1:]))
            cur_new += 1
        elif not raw.startswith("-"):
            cur_new += 1
    return added


def _py_param_spec(node: ast.FunctionDef | ast.AsyncFunctionDef) -> dict[str, Any]:
    args = node.args
    all_pos = [a.arg for a in args.posonlyargs] + [a.arg for a in args.args]
    num_pos_defaults = len(args.defaults)
    required_pos_count = len(all_pos) - num_pos_defaults
    required_pos = all_pos[:required_pos_count]
    kwonly = [a.arg for a in args.kwonlyargs]
    required_kw = [
        a.arg for a, default in zip(args.kwonlyargs, args.kw_defaults, strict=False) if default is None
    ]
    sig_parts: list[str] = []
    for idx, name in enumerate(all_pos):
        sig_parts.append(f"{name}=..." if idx >= required_pos_count else name)
    if args.vararg:
        sig_parts.append(f"*{args.vararg.arg}")
    elif args.kwonlyargs:
        sig_parts.append("*")
    for kw_arg, default in zip(args.kwonlyargs, args.kw_defaults, strict=False):
        sig_parts.append(f"{kw_arg.arg}=..." if default is not None else kw_arg.arg)
    if args.kwarg:
        sig_parts.append(f"**{args.kwarg.arg}")
    return {
        "signature": f"({', '.join(sig_parts)})",
        "all_pos": all_pos,
        "required_pos": required_pos,
        "kwonly": kwonly,
        "required_kw": required_kw,
        "has_vararg": args.vararg is not None,
        "has_kwarg": args.kwarg is not None,
    }


def _py_cyclomatic_complexity(node: ast.AST) -> int:
    complexity = 1
    for child in ast.walk(node):
        if isinstance(
            child,
            (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith, ast.ExceptHandler, ast.Assert, ast.IfExp),
        ):
            complexity += 1
        elif isinstance(child, ast.BoolOp):
            complexity += max(0, len(child.values) - 1)
        elif isinstance(child, ast.comprehension):
            complexity += 1 + len(child.ifs)
        elif isinstance(child, ast.Match):
            complexity += max(0, len(child.cases) - 1)
    return complexity


def _extract_python_symbols(tree: ast.Module) -> dict[str, dict[str, Any]]:
    symbols: dict[str, dict[str, Any]] = {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            spec = _py_param_spec(node)
            symbols[node.name] = {
                "name": node.name,
                "kind": "function",
                "line": node.lineno,
                "spec": spec,
                "signature": f"def {node.name}{spec['signature']}",
                "complexity": _py_cyclomatic_complexity(node),
                "is_public": not node.name.startswith("_"),
                "node": node,
            }
        elif isinstance(node, ast.ClassDef):
            bases = [str(ast.unparse(b)) if hasattr(ast, "unparse") else "" for b in node.bases]
            symbols[node.name] = {
                "name": node.name,
                "kind": "class",
                "line": node.lineno,
                "spec": None,
                "signature": f"class {node.name}({', '.join(bases)})",
                "complexity": 1,
                "is_public": not node.name.startswith("_"),
                "node": node,
            }
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    qname = f"{node.name}.{item.name}"
                    spec = _py_param_spec(item)
                    symbols[qname] = {
                        "name": qname,
                        "kind": "method",
                        "line": item.lineno,
                        "spec": spec,
                        "signature": f"def {qname}{spec['signature']}",
                        "complexity": _py_cyclomatic_complexity(item),
                        "is_public": not node.name.startswith("_") and not item.name.startswith("_"),
                        "node": item,
                    }
    return symbols


def _detect_py_breaking_change(old_spec: dict[str, Any], new_spec: dict[str, Any]) -> str | None:
    removed_pos = [p for p in old_spec["all_pos"] if p not in new_spec["all_pos"]]
    if removed_pos:
        return f"removed parameter(s): {', '.join(removed_pos)}"
    added_req_pos = [p for p in new_spec["required_pos"] if p not in old_spec["required_pos"]]
    if added_req_pos:
        return f"added required parameter(s): {', '.join(added_req_pos)}"
    removed_kw = [k for k in old_spec["kwonly"] if k not in new_spec["kwonly"]]
    if removed_kw:
        return f"removed keyword-only parameter(s): {', '.join(removed_kw)}"
    added_req_kw = [k for k in new_spec["required_kw"] if k not in old_spec["required_kw"]]
    if added_req_kw:
        return f"added required keyword-only parameter(s): {', '.join(added_req_kw)}"
    return None


def extract_diff_ast_deltas(
    rel_path: str,
    old_source: str | None,
    new_source: str | None,
    patch_text: str = "",
) -> dict[str, Any]:
    """Extract AST/structural symbol deltas, signature breaks, complexity spikes, and stub smells."""
    lang = "python" if PurePosixPath(rel_path).suffix.lower() == ".py" else "other"
    old_syms: dict[str, dict[str, Any]] = {}
    new_syms: dict[str, dict[str, Any]] = {}
    parse_errors: list[str] = []

    if lang == "python":
        if old_source:
            try:
                old_syms = _extract_python_symbols(ast.parse(old_source))
            except SyntaxError as exc:
                parse_errors.append(f"old_source syntax error: {exc}")
        if new_source:
            try:
                new_syms = _extract_python_symbols(ast.parse(new_source))
            except SyntaxError as exc:
                parse_errors.append(f"new_source syntax error: {exc}")

    deltas: list[dict[str, Any]] = []
    breaking: list[dict[str, Any]] = []
    complexity_spikes: list[dict[str, Any]] = []
    stubs: list[dict[str, Any]] = []

    for name, info in sorted(new_syms.items(), key=lambda kv: kv[1]["line"]):
        if name not in old_syms:
            deltas.append(
                AstSymbolDelta(
                    name=name,
                    kind=info["kind"],
                    path=rel_path,
                    change="added",
                    old_signature="",
                    new_signature=info["signature"],
                    line=info["line"],
                ).to_dict()
            )
        else:
            old_info = old_syms[name]
            if old_info["signature"] != info["signature"] or ast.dump(old_info["node"]) != ast.dump(info["node"]):
                deltas.append(
                    AstSymbolDelta(
                        name=name,
                        kind=info["kind"],
                        path=rel_path,
                        change="modified",
                        old_signature=old_info["signature"],
                        new_signature=info["signature"],
                        line=info["line"],
                    ).to_dict()
                )
            if info["is_public"] and info["spec"] and old_info["spec"]:
                reason = _detect_py_breaking_change(old_info["spec"], info["spec"])
                if reason:
                    breaking.append(
                        {
                            "symbol": name,
                            "kind": info["kind"],
                            "path": rel_path,
                            "line": info["line"],
                            "old_signature": old_info["signature"],
                            "new_signature": info["signature"],
                            "reason": reason,
                        }
                    )
        if info["kind"] in {"function", "method"} and info["complexity"] > _COMPLEXITY_THRESHOLD:
            complexity_spikes.append(
                {
                    "symbol": name,
                    "path": rel_path,
                    "line": info["line"],
                    "complexity": info["complexity"],
                    "threshold": _COMPLEXITY_THRESHOLD,
                }
            )

    for name, old_info in sorted(old_syms.items(), key=lambda kv: kv[1]["line"]):
        if name not in new_syms:
            deltas.append(
                AstSymbolDelta(
                    name=name,
                    kind=old_info["kind"],
                    path=rel_path,
                    change="removed",
                    old_signature=old_info["signature"],
                    line=old_info["line"],
                ).to_dict()
            )
            if old_info["is_public"]:
                breaking.append(
                    {
                        "symbol": name,
                        "kind": old_info["kind"],
                        "path": rel_path,
                        "line": old_info["line"],
                        "old_signature": old_info["signature"],
                        "new_signature": "",
                        "reason": f"removed public {old_info['kind']} '{name}'",
                    }
                )

    for line_no, text in _added_lines_from_patch(patch_text):
        m = _STUB_COMMENT_RE.search(text)
        if m:
            stubs.append(
                {
                    "kind": "todo_marker",
                    "symbol": "",
                    "path": rel_path,
                    "line": line_no,
                    "detail": f"Added {m.group(1)} marker: {text.strip()[:120]}",
                }
            )

    return {
        "path": rel_path,
        "language": lang,
        "semantic_group": classify_file_intent(rel_path, patch_text),
        "symbols": deltas,
        "added_symbols": [s["name"] for s in deltas if s["change"] == "added"],
        "modified_symbols": [s["name"] for s in deltas if s["change"] == "modified"],
        "removed_symbols": [s["name"] for s in deltas if s["change"] == "removed"],
        "breaking_signature_changes": breaking,
        "complexity_spikes": complexity_spikes,
        "hallucination_stubs": stubs,
        "parse_errors": parse_errors,
        "has_breaking_change": bool(breaking),
        "has_complexity_spike": bool(complexity_spikes),
        "has_stub_smell": bool(stubs),
    }


ARCHETYPES: tuple[str, ...] = (
    "pure-python",
    "rust-python-hybrid",
    "open-core-venture",
    "prototype",
    "legacy-archive",
    "internal",
)


@dataclass(frozen=True)
class LineBlueprint:
    """Declarative production-line contract for a product archetype."""

    archetype: str
    description: str
    stages: tuple[str, ...]
    test_command: str
    build_command: str
    gates: tuple[str, ...]
    staffing: tuple[str, ...]
    private_quarantined_default: bool = False
    allow_public_release: bool = True

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


_DEFAULT_BLUEPRINTS: dict[str, LineBlueprint] = {
    "pure-python": LineBlueprint(
        archetype="pure-python",
        description="Pure Python OSS package line (MIT).",
        stages=("intake", "openspec", "build", "qa-backpressure", "orbit-release"),
        test_command="pytest --lf -q",
        build_command="python -m build --no-isolation",
        gates=("ruff", "mypy --strict", "semver-gate", "security-gate"),
        staffing=("corp-vp-engineering", "corp-tech-lead-engineer", "corp-vp-qa-reliability"),
    ),
    "rust-python-hybrid": LineBlueprint(
        archetype="rust-python-hybrid",
        description="Zero-unsafe Rust core + Python wrapper hybrid OSS line.",
        stages=("intake", "openspec", "rust-build", "qa-backpressure", "orbit-release"),
        test_command="cargo test -j 2 && pytest --lf -q",
        build_command="cargo build --release -j 2",
        gates=("forbid-unsafe", "ruff", "mypy --strict", "semver-gate", "security-gate"),
        staffing=("corp-rust-developer", "corp-vp-engineering", "corp-ciso-security"),
    ),
    "open-core-venture": LineBlueprint(
        archetype="open-core-venture",
        description="Commercial/open-core venture line with unit-economics and Docker gates.",
        stages=("portfolio-charter", "invention", "openspec", "build", "docker-qa", "portfolio-release"),
        test_command="pytest --lf -q",
        build_command="docker build --check .",
        gates=("unit-economics", "openspec-delta", "ruff", "security-gate", "human-approve"),
        staffing=("corp-venture-analyst", "corp-cto-architect", "corp-clo-legal"),
        allow_public_release=False,
    ),
    "prototype": LineBlueprint(
        archetype="prototype",
        description="Track-3 prototype line with Fire Filters and DurableLogbook.",
        stages=("invention", "durable-build", "qa-backpressure", "registry-sync"),
        test_command="pytest --lf -q",
        build_command="python -m compileall -q .",
        gates=("fire-filters", "ruff", "security-gate", "private-quarantine-check"),
        staffing=("corp-cpo-product", "corp-cto-architect", "corp-ciso-security"),
        private_quarantined_default=False,
        allow_public_release=True,
    ),
    "legacy-archive": LineBlueprint(
        archetype="legacy-archive",
        description="Legacy archive repository line with characterization and human approve gates.",
        stages=("characterization", "ast-migration", "human-approve"),
        test_command="pytest --lf -q",
        build_command="make -n",
        gates=("characterization-tests", "security-gate", "human-approve"),
        staffing=("corp-tech-lead-engineer", "corp-vp-qa-reliability"),
        allow_public_release=False,
    ),
    "internal": LineBlueprint(
        archetype="internal",
        description="Internal kernel, engine, and workspace governance line.",
        stages=("sdd-spec", "disjoint-waves", "rust-python-qa", "budget-parity-gate"),
        test_command="cargo test -j 2 && pytest --lf -q",
        build_command="cargo build --release -j 2",
        gates=("l0-budget", "okf-ccm-lint", "tool-registry-parity", "security-gate"),
        staffing=("corp-ceo-chief-of-staff", "corp-cto-architect", "corp-vp-qa-reliability"),
        allow_public_release=False,
    ),
}


class DesignBureau:
    """Design Bureau managing 6-archetype production lines and Bernstein wave planning."""

    def __init__(self, workspace_root: Path | str | None = None) -> None:
        self.workspace_root = Path(workspace_root).resolve() if workspace_root else Path.cwd().resolve()
        self._blueprints: dict[str, LineBlueprint] = dict(_DEFAULT_BLUEPRINTS)

    def list_lines(self) -> list[dict[str, Any]]:
        return [self._blueprints[a].to_dict() for a in ARCHETYPES]

    def classify_repo(self, repo_path: str | Path) -> dict[str, Any]:
        p = Path(repo_path).resolve()
        name = p.name
        parts = {part.lower() for part in p.parts}
        if "legacy-archive" in parts:
            archetype = "legacy-archive"
        elif "ventures" in parts:
            archetype = "open-core-venture"
        elif "prototypes" in parts:
            archetype = "prototype"
        elif (p / "rust" / "Cargo.toml").is_file() or (p / "Cargo.toml").is_file():
            archetype = "rust-python-hybrid"
        else:
            archetype = "pure-python"
        return {
            "id": name,
            "path": str(p),
            "archetype": archetype,
            "has_pyproject": (p / "pyproject.toml").is_file(),
            "has_cargo": (p / "Cargo.toml").is_file() or (p / "rust" / "Cargo.toml").is_file(),
            "has_tests": (p / "tests").is_dir(),
        }

    def plan_waves(
        self,
        nodes: Sequence[Mapping[str, Any]],
        edges: Sequence[Sequence[str]] = (),
        *,
        max_wave_width: int = 8,
    ) -> dict[str, Any]:
        node_map = {str(n["id"]): dict(n) for n in nodes if "id" in n}
        adj: dict[str, list[str]] = defaultdict(list)
        indeg: dict[str, int] = dict.fromkeys(node_map, 0)
        for edge in edges:
            if len(edge) != 2:
                continue
            up, down = str(edge[0]), str(edge[1])
            if up in node_map and down in node_map and down not in adj[up]:
                adj[up].append(down)
                indeg[down] += 1

        q = deque(sorted(nid for nid, deg in indeg.items() if deg == 0))
        order: list[str] = []
        while q:
            cur = q.popleft()
            order.append(cur)
            for nxt in sorted(adj[cur]):
                indeg[nxt] -= 1
                if indeg[nxt] == 0:
                    q.append(nxt)

        has_cycle = len(order) != len(node_map)
        waves: list[list[str]] = []
        current_wave: list[str] = []
        current_writes: set[str] = set()
        bernstein_splits = 0

        for nid in order:
            wset = {str(p) for p in node_map[nid].get("write_set", [])}
            if (wset & current_writes) or len(current_wave) >= max(1, int(max_wave_width)):
                if wset & current_writes:
                    bernstein_splits += 1
                if current_wave:
                    waves.append(current_wave)
                current_wave = [nid]
                current_writes = set(wset)
            else:
                current_wave.append(nid)
                current_writes.update(wset)
        if current_wave:
            waves.append(current_wave)

        return {
            "has_cycle": has_cycle,
            "cycle_nodes": sorted(set(node_map.keys()) - set(order)),
            "waves": waves,
            "bernstein_splits": bernstein_splits,
        }


class ModelBoundTooTightError(ValueError):
    """Raised when model bounds are too small to expose real multi-actor interleavings."""


@dataclass(frozen=True)
class RaceRiskAssessment:
    """Result of evaluating the 4 concurrency race signs."""

    requires_formal_model: bool
    decision: str
    active_signs: tuple[str, ...]
    missing_signs: tuple[str, ...]
    sign_count: int
    concurrent_actors: int
    reason: str

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["active_signs"] = list(self.active_signs)
        payload["missing_signs"] = list(self.missing_signs)
        return payload


class ConcurrencyRaceRiskDetector:
    """Evaluate the 4 race signs to decide formal verification vs simple CRUD skip."""

    SIGN_NAMES: tuple[str, ...] = (
        "shared_mutable_state",
        "concurrent_actors_ge_2",
        "interleaving_gap_between_check_and_write",
        "high_price_invariant",
    )

    def assess(
        self,
        *,
        shared_mutable_state: bool,
        concurrent_actors: int,
        interleaving_gap_between_check_and_write: bool,
        high_price_invariant: bool,
        is_simple_crud: bool = False,
    ) -> RaceRiskAssessment:
        actors = max(0, int(concurrent_actors))
        flags = {
            "shared_mutable_state": bool(shared_mutable_state),
            "concurrent_actors_ge_2": actors >= 2,
            "interleaving_gap_between_check_and_write": bool(interleaving_gap_between_check_and_write),
            "high_price_invariant": bool(high_price_invariant),
        }
        active = tuple(name for name in self.SIGN_NAMES if flags[name])
        missing = tuple(name for name in self.SIGN_NAMES if not flags[name])

        if is_simple_crud:
            return RaceRiskAssessment(
                requires_formal_model=False,
                decision="skip_simple_crud",
                active_signs=active,
                missing_signs=missing,
                sign_count=len(active),
                concurrent_actors=actors,
                reason="simple_crud_exempt_from_formal_model",
            )

        requires = len(active) == len(self.SIGN_NAMES)
        return RaceRiskAssessment(
            requires_formal_model=requires,
            decision="formal_model_required" if requires else "skip_simple_crud",
            active_signs=active,
            missing_signs=missing,
            sign_count=len(active),
            concurrent_actors=actors,
            reason="all_four_race_signs_present" if requires else f"missing_race_signs:{','.join(missing)}",
        )


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def snapshot_covered_files(repo_root: Path | str, rel_paths: Sequence[str]) -> dict[str, str]:
    root = Path(repo_root)
    result: dict[str, str] = {}
    for rel in rel_paths:
        target = root / rel
        if not target.is_file():
            raise FileNotFoundError(f"Covered file not found: {target}")
        result[str(rel)] = _file_sha256(target)
    return result


@dataclass(frozen=True)
class FormalRuleSpec:
    """Plain-language safety & liveness specification with SHA-256 staleness guard."""

    name: str
    safety_rules: tuple[str, ...]
    liveness_rules: tuple[str, ...]
    min_actors: int = 2
    covered_files: dict[str, str] = field(default_factory=dict)
    scope_omissions: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.name or not self.name.strip():
            raise ValueError("FormalRuleSpec.name must be non-empty")
        safety = tuple(str(r).strip() for r in self.safety_rules if str(r).strip())
        liveness = tuple(str(r).strip() for r in self.liveness_rules if str(r).strip())
        if not safety:
            raise ValueError("FormalRuleSpec requires at least one safety rule")
        if not liveness:
            raise ValueError("FormalRuleSpec requires at least one liveness rule")
        if int(self.min_actors) < 2:
            raise ModelBoundTooTightError(f"min_actors={self.min_actors} is too tight; require >= 2")
        object.__setattr__(self, "safety_rules", safety)
        object.__setattr__(self, "liveness_rules", liveness)
        object.__setattr__(self, "min_actors", int(self.min_actors))
        object.__setattr__(self, "covered_files", dict(self.covered_files))
        object.__setattr__(self, "scope_omissions", tuple(str(o).strip() for o in self.scope_omissions if str(o).strip()))

    def check_staleness(self, repo_root: Path | str) -> dict[str, Any]:
        root = Path(repo_root)
        missing_files: list[str] = []
        drifted_files: list[dict[str, str]] = []
        verified_files: list[str] = []
        for rel_path, expected_sha in sorted(self.covered_files.items()):
            target = root / rel_path
            if not target.is_file():
                missing_files.append(rel_path)
                continue
            actual_sha = _file_sha256(target)
            if actual_sha.lower() != str(expected_sha).strip().lower():
                drifted_files.append({"path": rel_path, "expected_sha256": expected_sha, "actual_sha256": actual_sha})
            else:
                verified_files.append(rel_path)
        return {
            "spec_name": self.name,
            "stale": bool(missing_files or drifted_files),
            "checked_count": len(self.covered_files),
            "verified_files": verified_files,
            "missing_files": missing_files,
            "drifted_files": drifted_files,
        }


@dataclass(frozen=True)
class ActorStep:
    """Single atomic step executed by a concurrent actor in the BFS interleaving model."""

    name: str
    effect: Callable[[dict[str, Any], str], dict[str, Any] | None]
    guard: Callable[[dict[str, Any], str], bool] | None = None
    description: str = ""

    def is_enabled(self, state: dict[str, Any], actor_id: str) -> bool:
        return True if self.guard is None else bool(self.guard(state, actor_id))

    def apply(self, state: dict[str, Any], actor_id: str) -> dict[str, Any]:
        next_state = copy.deepcopy(state)
        returned = self.effect(next_state, actor_id)
        return returned if isinstance(returned, dict) else next_state


@dataclass(frozen=True)
class ModelCheckResult:
    """Outcome of exhaustive deterministic BFS interleaving model checking."""

    spec_name: str
    passed: bool
    states_explored: int
    interleavings_checked: int
    counterexample_steps: tuple[str, ...] = ()
    scope_omissions: tuple[str, ...] = ()
    violated_rule: str | None = None
    violation_kind: str | None = None
    truncated: bool = False

    def to_dict(self) -> dict[str, Any]:
        return {
            "spec_name": self.spec_name,
            "passed": self.passed,
            "states_explored": self.states_explored,
            "interleavings_checked": self.interleavings_checked,
            "counterexample_steps": list(self.counterexample_steps),
            "scope_omissions": list(self.scope_omissions),
            "violated_rule": self.violated_rule,
            "violation_kind": self.violation_kind,
            "truncated": self.truncated,
        }


class ExhaustiveInterleavingChecker:
    """Deterministic BFS state-space explorer over all interleavings of N actors."""

    def __init__(self, spec: FormalRuleSpec, *, max_states: int = 5_000) -> None:
        if int(max_states) < 2:
            raise ModelBoundTooTightError(f"max_states={max_states} is too tight; require >= 2")
        self.spec = spec
        self.max_states = int(max_states)

    @staticmethod
    def _state_key(state: Mapping[str, Any], pc: Mapping[str, int], actor_ids: Sequence[str]) -> str:
        pc_tuple = [[aid, pc[aid]] for aid in actor_ids]
        return json.dumps({"state": state, "pc": pc_tuple}, sort_keys=True, default=str)

    @staticmethod
    def _format_trace(
        trace: Sequence[tuple[str, str, str, dict[str, Any]]],
        violation_label: str,
    ) -> tuple[str, ...]:
        lines: list[str] = []
        for idx, (actor_id, step_name, desc, snap) in enumerate(trace, start=1):
            lines.append(f"{idx}. [{actor_id}] {step_name}: {desc or step_name} -> state={json.dumps(snap, sort_keys=True, default=str)}")
        lines.append(f"{len(lines) + 1}. [VIOLATION] {violation_label}")
        return tuple(lines)

    def check(
        self,
        *,
        initial_state: Mapping[str, Any],
        actors: Mapping[str, Sequence[ActorStep]],
        safety_invariants: Mapping[str, Callable[[dict[str, Any]], bool]],
        liveness_invariants: Mapping[str, Callable[[dict[str, Any]], bool]],
        scope_omissions: Sequence[str] = (),
    ) -> ModelCheckResult:
        actor_ids = tuple(actors.keys())
        if len(actor_ids) < self.spec.min_actors:
            raise ModelBoundTooTightError(f"Provided {len(actor_ids)} actors, below min_actors={self.spec.min_actors}")
        if not safety_invariants:
            raise ValueError("safety_invariants mapping must not be empty")
        if not liveness_invariants:
            raise ValueError("liveness_invariants mapping must not be empty")

        omissions = tuple(dict.fromkeys([*self.spec.scope_omissions, *(str(x).strip() for x in scope_omissions if str(x).strip())]))
        init_state = copy.deepcopy(dict(initial_state))
        init_pc = dict.fromkeys(actor_ids, 0)

        for rule_name, pred in safety_invariants.items():
            if not pred(init_state):
                return ModelCheckResult(
                    spec_name=self.spec.name,
                    passed=False,
                    states_explored=1,
                    interleavings_checked=0,
                    counterexample_steps=self._format_trace([], f"safety:{rule_name}"),
                    scope_omissions=omissions,
                    violated_rule=rule_name,
                    violation_kind="safety",
                )

        visited: set[str] = {self._state_key(init_state, init_pc, actor_ids)}
        queue: deque[tuple[dict[str, Any], dict[str, int], tuple[tuple[str, str, str, dict[str, Any]], ...]]] = deque([(init_state, init_pc, ())])
        states_explored = 0
        interleavings_checked = 0

        while queue:
            cur_state, cur_pc, cur_trace = queue.popleft()
            states_explored += 1
            if all(cur_pc[aid] >= len(actors[aid]) for aid in actor_ids):
                for rule_name, pred in liveness_invariants.items():
                    if not pred(cur_state):
                        return ModelCheckResult(
                            spec_name=self.spec.name,
                            passed=False,
                            states_explored=states_explored,
                            interleavings_checked=interleavings_checked,
                            counterexample_steps=self._format_trace(cur_trace, f"liveness:{rule_name}"),
                            scope_omissions=omissions,
                            violated_rule=rule_name,
                            violation_kind="liveness",
                        )
                continue

            enabled: list[tuple[str, ActorStep]] = []
            for aid in actor_ids:
                idx = cur_pc[aid]
                if idx < len(actors[aid]) and actors[aid][idx].is_enabled(cur_state, aid):
                    enabled.append((aid, actors[aid][idx]))

            if not enabled:
                return ModelCheckResult(
                    spec_name=self.spec.name,
                    passed=False,
                    states_explored=states_explored,
                    interleavings_checked=interleavings_checked,
                    counterexample_steps=self._format_trace(cur_trace, "deadlock:no_enabled_actors"),
                    scope_omissions=omissions,
                    violated_rule="no_deadlock",
                    violation_kind="deadlock",
                )

            for aid, step in enabled:
                interleavings_checked += 1
                next_state = step.apply(cur_state, aid)
                next_pc = dict(cur_pc)
                next_pc[aid] += 1
                next_trace = (*cur_trace, (aid, step.name, step.description, next_state))
                for rule_name, pred in safety_invariants.items():
                    if not pred(next_state):
                        return ModelCheckResult(
                            spec_name=self.spec.name,
                            passed=False,
                            states_explored=states_explored + 1,
                            interleavings_checked=interleavings_checked,
                            counterexample_steps=self._format_trace(next_trace, f"safety:{rule_name}"),
                            scope_omissions=omissions,
                            violated_rule=rule_name,
                            violation_kind="safety",
                        )
                key = self._state_key(next_state, next_pc, actor_ids)
                if key not in visited:
                    if len(visited) >= self.max_states:
                        return ModelCheckResult(
                            spec_name=self.spec.name,
                            passed=False,
                            states_explored=states_explored,
                            interleavings_checked=interleavings_checked,
                            counterexample_steps=self._format_trace(next_trace, f"bound_exceeded:max_states={self.max_states}"),
                            scope_omissions=(*omissions, "state_space_truncated_at_max_states"),
                            violated_rule="max_states",
                            violation_kind="bound_exceeded",
                            truncated=True,
                        )
                    visited.add(key)
                    queue.append((next_state, next_pc, next_trace))

        return ModelCheckResult(
            spec_name=self.spec.name,
            passed=True,
            states_explored=states_explored,
            interleavings_checked=interleavings_checked,
            counterexample_steps=(),
            scope_omissions=omissions,
        )


def run_demo_race_check() -> dict[str, Any]:
    """Run a self-contained demo check showing a TOCTOU race and its atomic fix."""
    spec = FormalRuleSpec(
        name="demo_claim_slot",
        safety_rules=("At most one actor may claim the slot.",),
        liveness_rules=("The slot is eventually claimed.",),
        min_actors=2,
    )
    checker = ExhaustiveInterleavingChecker(spec, max_states=500)
    racy_steps = (
        ActorStep("check", lambda s, a: {**s, f"saw_{a}": s["owner"] is None}),
        ActorStep("write", lambda s, a: {**s, "owner": a, "claims": s["claims"] + 1}, guard=lambda s, a: s.get(f"saw_{a}", False)),
    )
    racy = checker.check(
        initial_state={"owner": None, "claims": 0},
        actors={"a1": racy_steps, "a2": racy_steps},
        safety_invariants={"single_claim": lambda s: s["claims"] <= 1},
        liveness_invariants={"claimed": lambda s: s["owner"] is not None},
    )
    atomic_step = (
        ActorStep("atomic_claim", lambda s, a: {**s, "owner": a, "claims": s["claims"] + 1} if s["owner"] is None else s),
    )
    fixed = checker.check(
        initial_state={"owner": None, "claims": 0},
        actors={"a1": atomic_step, "a2": atomic_step},
        safety_invariants={"single_claim": lambda s: s["claims"] <= 1},
        liveness_invariants={"claimed": lambda s: s["owner"] is not None},
    )
    return {"racy": racy.to_dict(), "fixed": fixed.to_dict()}


__all__ = [
    "ARCHETYPES",
    "ActorStep",
    "ConcurrencyRaceRiskDetector",
    "DesignBureau",
    "ExhaustiveInterleavingChecker",
    "FormalRuleSpec",
    "LineBlueprint",
    "ModelBoundTooTightError",
    "ModelCheckResult",
    "RaceRiskAssessment",
    "classify_file_intent",
    "extract_diff_ast_deltas",
    "run_demo_race_check",
    "snapshot_covered_files",
]
