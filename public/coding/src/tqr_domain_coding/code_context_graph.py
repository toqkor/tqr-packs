"""Semantic Code Context Graph with dual AST/compiler accuracy tiers and blast-radius search."""

from __future__ import annotations

import ast
import contextlib
import hashlib
import re
import sqlite3
from collections import deque
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

CODE_GRAPH_EDGE_KINDS: tuple[str, ...] = (
    "calls",
    "imports",
    "extends",
    "contains",
    "instantiates",
    "references",
    "decorates",
)

ACCURACY_TIERS: tuple[str, ...] = (
    "ast_best_effort",
    "compiler_index_verified",
)

_TIER_RANK: dict[str, int] = {
    "ast_best_effort": 1,
    "compiler_index_verified": 2,
}

_FORBIDDEN_CENSUS_KEYS: frozenset[str] = frozenset(
    {
        "dsn",
        "password",
        "passwd",
        "token",
        "secret",
        "connection_string",
        "api_key",
        "apikey",
        "credential",
        "credentials",
        "private_key",
        "auth_header",
    }
)

_SECRET_VALUE_RE = re.compile(
    r"(?:://[^/\s@]+:[^/\s@]+@|\b(?:sk-[A-Za-z0-9]{12,}|gh[po]_[A-Za-z0-9]{12,}|AIza[A-Za-z0-9_-]{20,})\b)"
)


def _scan_forbidden_census_fields(obj: Any, prefix: str = "") -> list[str]:
    violations: list[str] = []
    if isinstance(obj, Mapping):
        for raw_key, value in obj.items():
            key = str(raw_key).strip()
            lowered = key.lower()
            path = f"{prefix}.{key}" if prefix else key
            if lowered in _FORBIDDEN_CENSUS_KEYS or any(
                marker in lowered for marker in ("password", "secret", "token", "connection_string")
            ):
                violations.append(f"CENSUS_FORBIDDEN_SECRET_KEY:{path}")
            violations.extend(_scan_forbidden_census_fields(value, path))
    elif isinstance(obj, (list, tuple)):
        for idx, item in enumerate(obj):
            violations.extend(_scan_forbidden_census_fields(item, f"{prefix}[{idx}]"))
    elif isinstance(obj, str) and _SECRET_VALUE_RE.search(obj):
        violations.append(f"CENSUS_INLINE_CREDENTIAL_DETECTED:{prefix or 'root'}")
    return violations


def validate_codegraph_census(manifest: Mapping[str, Any]) -> dict[str, Any]:
    """Validate a codegraph census manifest, rejecting secret or connection-string leaks."""
    violations = _scan_forbidden_census_fields(manifest)
    repo_name = str(manifest.get("repo_name", "")).strip()
    if not repo_name:
        violations.append("CENSUS_MISSING_REPO_NAME")

    languages = manifest.get("languages")
    if not isinstance(languages, (list, tuple)) or not languages or not all(
        isinstance(lang, str) and lang.strip() for lang in languages
    ):
        violations.append("CENSUS_INVALID_LANGUAGES")

    file_count = manifest.get("file_count", 0)
    symbol_count = manifest.get("symbol_count", 0)
    if isinstance(file_count, bool) or not isinstance(file_count, int) or file_count < 0:
        violations.append("CENSUS_INVALID_FILE_COUNT")
    if isinstance(symbol_count, bool) or not isinstance(symbol_count, int) or symbol_count < 0:
        violations.append("CENSUS_INVALID_SYMBOL_COUNT")

    tier = str(manifest.get("accuracy_tier", "ast_best_effort")).strip()
    if tier not in ACCURACY_TIERS:
        violations.append(f"CENSUS_UNKNOWN_ACCURACY_TIER:{tier}")

    edge_kinds = manifest.get("edge_kinds")
    if edge_kinds is not None and (
        not isinstance(edge_kinds, (list, tuple))
        or any(str(kind) not in CODE_GRAPH_EDGE_KINDS for kind in edge_kinds)
    ):
        violations.append("CENSUS_UNSUPPORTED_EDGE_KIND")

    return {
        "valid": len(violations) == 0,
        "repo_name": repo_name,
        "accuracy_tier": tier,
        "violations": sorted(set(violations)),
    }


def _module_symbol_id(file_path: str) -> str:
    return f"mod:{file_path}"


def _is_test_path(file_path: str) -> bool:
    name = Path(file_path).name
    parts = Path(file_path).parts
    return (
        name.startswith("test_")
        or name.endswith("_test.py")
        or any(part in {"tests", "test"} for part in parts)
    )


def _attr_name(node: ast.AST) -> str | None:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    return None


def _extract_python_file_graph(
    file_path: str,
    source: str,
) -> tuple[list[dict[str, Any]], list[tuple[str, str, str]]]:
    """Extract symbols and 7-kind semantic code graph edges from one Python source file."""
    mod_id = _module_symbol_id(file_path)
    symbols: list[dict[str, Any]] = [
        {
            "symbol_id": mod_id,
            "name": Path(file_path).stem,
            "qualname": file_path,
            "kind": "module",
            "file_path": file_path,
            "lineno": 1,
            "accuracy_tier": "ast_best_effort",
        }
    ]
    raw_edges: list[tuple[str, str, str]] = []
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return symbols, raw_edges

    class_names: set[str] = set()
    for node in tree.body:
        if isinstance(node, ast.ClassDef):
            class_names.add(node.name)

    def _collect_body_refs(owner_id: str, body_node: ast.AST) -> None:
        for child in ast.walk(body_node):
            if isinstance(child, ast.Call):
                callee = _attr_name(child.func)
                if callee:
                    kind = "instantiates" if (callee in class_names or callee[:1].isupper()) else "calls"
                    raw_edges.append((owner_id, callee, kind))
            elif (
                isinstance(child, ast.Name)
                and isinstance(child.ctx, ast.Load)
                and child.id not in {"self", "cls", "True", "False", "None"}
            ):
                raw_edges.append((owner_id, child.id, "references"))

    for node in tree.body:
        if isinstance(node, ast.Import):
            for alias in node.names:
                raw_edges.append((mod_id, alias.name, "imports"))
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if base:
                raw_edges.append((mod_id, base, "imports"))
            for alias in node.names:
                if alias.name != "*":
                    raw_edges.append((mod_id, alias.name, "imports"))
        elif isinstance(node, ast.ClassDef):
            cls_id = f"{file_path}::{node.name}"
            symbols.append(
                {
                    "symbol_id": cls_id,
                    "name": node.name,
                    "qualname": node.name,
                    "kind": "class",
                    "file_path": file_path,
                    "lineno": int(node.lineno),
                    "accuracy_tier": "ast_best_effort",
                }
            )
            raw_edges.append((mod_id, cls_id, "contains"))
            for dec in node.decorator_list:
                dec_name = _attr_name(dec.func if isinstance(dec, ast.Call) else dec)
                if dec_name:
                    raw_edges.append((cls_id, dec_name, "decorates"))
            for base_expr in node.bases:
                base_name = _attr_name(base_expr)
                if base_name:
                    raw_edges.append((cls_id, base_name, "extends"))
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    meth_id = f"{file_path}::{node.name}.{item.name}"
                    symbols.append(
                        {
                            "symbol_id": meth_id,
                            "name": item.name,
                            "qualname": f"{node.name}.{item.name}",
                            "kind": "method",
                            "file_path": file_path,
                            "lineno": int(item.lineno),
                            "accuracy_tier": "ast_best_effort",
                        }
                    )
                    raw_edges.append((cls_id, meth_id, "contains"))
                    for dec in item.decorator_list:
                        dec_name = _attr_name(dec.func if isinstance(dec, ast.Call) else dec)
                        if dec_name:
                            raw_edges.append((meth_id, dec_name, "decorates"))
                    _collect_body_refs(meth_id, item)
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            fn_id = f"{file_path}::{node.name}"
            symbols.append(
                {
                    "symbol_id": fn_id,
                    "name": node.name,
                    "qualname": node.name,
                    "kind": "function",
                    "file_path": file_path,
                    "lineno": int(node.lineno),
                    "accuracy_tier": "ast_best_effort",
                }
            )
            raw_edges.append((mod_id, fn_id, "contains"))
            for dec in node.decorator_list:
                dec_name = _attr_name(dec.func if isinstance(dec, ast.Call) else dec)
                if dec_name:
                    raw_edges.append((fn_id, dec_name, "decorates"))
            _collect_body_refs(fn_id, node)

    return symbols, raw_edges


class CodeContextGraph:
    """Deterministic Code Context Graph with optional SQLite persistence and compiler-index upgrade."""

    def __init__(self, db_path: str | Path = ":memory:") -> None:
        self._db_path: Path | None = None if str(db_path) == ":memory:" else Path(db_path)
        self._files: dict[str, tuple[str, int]] = {}
        self._symbols: dict[str, dict[str, Any]] = {}
        self._edges: dict[tuple[str, str, str], str] = {}
        if self._db_path is not None:
            self._init_sqlite()

    def _init_sqlite(self) -> None:
        assert self._db_path is not None
        self._db_path.parent.mkdir(parents=True, exist_ok=True)
        with contextlib.closing(sqlite3.connect(str(self._db_path))) as conn, conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS files (
                    path TEXT PRIMARY KEY,
                    sha256 TEXT NOT NULL,
                    line_count INTEGER NOT NULL
                );
                CREATE TABLE IF NOT EXISTS symbols (
                    symbol_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    qualname TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    lineno INTEGER NOT NULL,
                    accuracy_tier TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS edges (
                    src_id TEXT NOT NULL,
                    dst_id TEXT NOT NULL,
                    kind TEXT NOT NULL,
                    accuracy_tier TEXT NOT NULL,
                    PRIMARY KEY (src_id, dst_id, kind)
                );
                """
            )

    def _persist_sqlite(self) -> None:
        if self._db_path is None:
            return
        with contextlib.closing(sqlite3.connect(str(self._db_path))) as conn, conn:
            conn.execute("DELETE FROM files")
            conn.execute("DELETE FROM symbols")
            conn.execute("DELETE FROM edges")
            conn.executemany(
                "INSERT INTO files (path, sha256, line_count) VALUES (?, ?, ?)",
                [(p, sha, lines) for p, (sha, lines) in sorted(self._files.items())],
            )
            conn.executemany(
                "INSERT INTO symbols (symbol_id, name, qualname, kind, file_path, lineno, accuracy_tier) "
                "VALUES (?, ?, ?, ?, ?, ?, ?)",
                [
                    (
                        s["symbol_id"],
                        s["name"],
                        s["qualname"],
                        s["kind"],
                        s["file_path"],
                        int(s["lineno"]),
                        s["accuracy_tier"],
                    )
                    for s in sorted(self._symbols.values(), key=lambda x: str(x["symbol_id"]))
                ],
            )
            conn.executemany(
                "INSERT INTO edges (src_id, dst_id, kind, accuracy_tier) VALUES (?, ?, ?, ?)",
                [(src, dst, kind, tier) for (src, dst, kind), tier in sorted(self._edges.items())],
            )

    def _purge_file(self, file_path: str) -> None:
        removed_ids = {
            sid for sid, sym in self._symbols.items() if sym["file_path"] == file_path
        }
        for sid in removed_ids:
            self._symbols.pop(sid, None)
        self._files.pop(file_path, None)
        for key in list(self._edges):
            if key[0] in removed_ids or key[1] in removed_ids:
                self._edges.pop(key, None)

    def _resolve_raw_edges(self, pending: Sequence[tuple[str, str, str]]) -> None:
        by_name: dict[str, list[str]] = {}
        by_stem: dict[str, list[str]] = {}
        for sid, sym in self._symbols.items():
            by_name.setdefault(str(sym["name"]), []).append(sid)
            if sym["kind"] == "module":
                stem = Path(str(sym["file_path"])).stem
                by_stem.setdefault(stem, []).append(sid)

        for src_id, raw_dst, kind in pending:
            if kind not in CODE_GRAPH_EDGE_KINDS:
                continue
            if raw_dst in self._symbols:
                targets = [raw_dst]
            elif kind == "imports":
                leaf = raw_dst.split(".")[-1]
                targets = by_stem.get(leaf) or by_name.get(leaf) or []
            else:
                targets = by_name.get(raw_dst, [])
            for dst_id in targets:
                if dst_id == src_id:
                    continue
                edge_key = (src_id, dst_id, kind)
                existing = self._edges.get(edge_key)
                if (
                    existing is None
                    or _TIER_RANK["ast_best_effort"] >= _TIER_RANK.get(existing, 0)
                ) and existing != "compiler_index_verified":
                    self._edges[edge_key] = "ast_best_effort"

    def index_sources(self, sources: Mapping[str, str]) -> dict[str, Any]:
        """Index Python source mappings incrementally via SHA-256 freshness."""
        indexed = 0
        skipped = 0
        pending_edges: list[tuple[str, str, str]] = []
        for file_path, content in sorted(sources.items()):
            digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
            existing = self._files.get(file_path)
            if existing is not None and existing[0] == digest:
                skipped += 1
                continue
            self._purge_file(file_path)
            syms, raw_edges = _extract_python_file_graph(file_path, content)
            self._files[file_path] = (digest, max(1, len(content.splitlines())))
            for sym in syms:
                self._symbols[str(sym["symbol_id"])] = sym
            pending_edges.extend(raw_edges)
            indexed += 1

        self._resolve_raw_edges(pending_edges)
        self._persist_sqlite()
        return {
            "files_indexed": indexed,
            "files_skipped": skipped,
            "symbols_count": len(self._symbols),
            "edges_count": len(self._edges),
            "accuracy_tier": "ast_best_effort",
        }

    def ingest_compiler_index_occurrences(
        self, occurrences: Sequence[Mapping[str, Any]]
    ) -> dict[str, Any]:
        """Upgrade graph symbols and edges using compiler-verified symbol-index occurrences."""
        upgraded = 0
        rejected = 0
        for occ in occurrences:
            src_id = str(occ.get("src_id", "")).strip()
            dst_id = str(occ.get("dst_id", "")).strip()
            kind = str(occ.get("kind", "")).strip()
            if not src_id or not dst_id or kind not in CODE_GRAPH_EDGE_KINDS:
                rejected += 1
                continue
            for sym_id, name_key, file_key in (
                (src_id, "src_name", "src_file"),
                (dst_id, "dst_name", "dst_file"),
            ):
                if sym_id not in self._symbols:
                    file_val = str(occ.get(file_key, sym_id.split("::")[0]))
                    name_val = str(occ.get(name_key, sym_id.split("::")[-1]))
                    self._symbols[sym_id] = {
                        "symbol_id": sym_id,
                        "name": name_val,
                        "qualname": name_val,
                        "kind": str(occ.get("symbol_kind", "function")),
                        "file_path": file_val,
                        "lineno": int(occ.get("lineno", 1)),
                        "accuracy_tier": "compiler_index_verified",
                    }
                else:
                    self._symbols[sym_id]["accuracy_tier"] = "compiler_index_verified"
            self._edges[(src_id, dst_id, kind)] = "compiler_index_verified"
            upgraded += 1

        self._persist_sqlite()
        return {
            "upgraded_edges": upgraded,
            "rejected_occurrences": rejected,
            "accuracy_tier": "compiler_index_verified",
            "edges_count": len(self._edges),
        }

    def sync_diff(
        self,
        before_sources: Mapping[str, str],
        after_sources: Mapping[str, str],
    ) -> dict[str, Any]:
        """Incrementally synchronize graph state across a before/after file snapshot diff."""
        before_keys = set(before_sources)
        after_keys = set(after_sources)
        deleted = sorted(before_keys - after_keys)
        added = sorted(after_keys - before_keys)
        modified: list[str] = []
        untouched: list[str] = []

        for path in deleted:
            self._purge_file(path)

        to_index: dict[str, str] = {path: after_sources[path] for path in added}
        for path in sorted(before_keys & after_keys):
            if before_sources[path] != after_sources[path]:
                modified.append(path)
                to_index[path] = after_sources[path]
            else:
                untouched.append(path)

        if to_index:
            self.index_sources(to_index)
        else:
            self._persist_sqlite()

        return {
            "added": added,
            "modified": modified,
            "deleted": deleted,
            "untouched": untouched,
            "symbols_count": len(self._symbols),
            "edges_count": len(self._edges),
        }

    def _match_seeds(self, symbol_or_path: str) -> list[str]:
        needle = symbol_or_path.strip()
        if not needle:
            return []
        if needle in self._symbols:
            return [needle]
        matches = [
            sid
            for sid, sym in sorted(self._symbols.items())
            if sym["file_path"] == needle
            or sym["name"] == needle
            or sym["qualname"] == needle
        ]
        return matches

    def query_blast_radius(
        self,
        symbol_or_path: str,
        *,
        max_hops: int = 3,
        max_nodes: int = 50,
    ) -> dict[str, Any]:
        """Trace bounded multi-hop callers and dependents from a symbol or file path."""
        seeds = self._match_seeds(symbol_or_path)
        hop_cap = max(1, int(max_hops))
        node_cap = max(1, int(max_nodes))
        visited: dict[str, int] = dict.fromkeys(seeds, 0)
        queue: deque[tuple[str, int]] = deque((seed, 0) for seed in seeds)
        traversed_edges: list[dict[str, str]] = []
        truncated = False
        hops_reached = 0

        reverse_adj: dict[str, list[tuple[str, str, str]]] = {}
        for (src, dst, kind), tier in sorted(self._edges.items()):
            reverse_adj.setdefault(dst, []).append((src, kind, tier))

        while queue:
            current, depth = queue.popleft()
            if depth >= hop_cap:
                continue
            for neighbor, kind, tier in reverse_adj.get(current, ()):
                traversed_edges.append(
                    {"src_id": neighbor, "dst_id": current, "kind": kind, "accuracy_tier": tier}
                )
                if neighbor not in visited:
                    if len(visited) >= node_cap:
                        truncated = True
                        break
                    visited[neighbor] = depth + 1
                    hops_reached = max(hops_reached, depth + 1)
                    queue.append((neighbor, depth + 1))
            if truncated:
                break

        impacted_symbols = sorted(visited)
        impacted_files = sorted(
            {str(self._symbols[sid]["file_path"]) for sid in impacted_symbols if sid in self._symbols}
        )
        return {
            "seed": symbol_or_path,
            "matched_symbols": seeds,
            "impacted_symbols": impacted_symbols,
            "impacted_files": impacted_files,
            "hops_reached": hops_reached,
            "truncated": truncated,
            "edges": traversed_edges,
        }

    def select_affected_tests(
        self,
        changed_paths_or_symbols: Sequence[str],
        *,
        max_hops: int = 3,
    ) -> dict[str, Any]:
        """Select minimal affected test files and test functions via reverse blast radius."""
        impacted_symbols: set[str] = set()
        impacted_files: set[str] = set()
        seen_edges: list[dict[str, str]] = []

        for target in changed_paths_or_symbols:
            radius = self.query_blast_radius(target, max_hops=max_hops)
            impacted_symbols.update(radius["impacted_symbols"])
            impacted_files.update(radius["impacted_files"])
            seen_edges.extend(radius["edges"])

        test_files = sorted(path for path in impacted_files if _is_test_path(path))
        test_symbols = sorted(
            sid
            for sid in impacted_symbols
            if sid in self._symbols
            and _is_test_path(str(self._symbols[sid]["file_path"]))
            and str(self._symbols[sid]["name"]).startswith("test_")
        )
        compiler_edges = sum(
            1 for e in seen_edges if e["accuracy_tier"] == "compiler_index_verified"
        )
        compiler_ratio = round(compiler_edges / len(seen_edges), 4) if seen_edges else 0.0

        risk_level = "LOW"
        if len(impacted_files) >= 5 or len(impacted_symbols) >= 15:
            risk_level = "HIGH"
        elif len(impacted_files) >= 2 or len(impacted_symbols) >= 5:
            risk_level = "MODERATE"

        return {
            "changed_targets": list(changed_paths_or_symbols),
            "impacted_files": sorted(impacted_files),
            "impacted_symbols": sorted(impacted_symbols),
            "selected_test_files": test_files,
            "selected_test_symbols": test_symbols,
            "compiler_verified_ratio": compiler_ratio,
            "risk_level": risk_level,
        }
