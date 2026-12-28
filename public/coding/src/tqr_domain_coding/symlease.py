"""SymLease AST-symbol signature hashing and Cahill SSI SQLite-WAL lease coordinator.

Enables zero-copy concurrent editing across parallel agents by hashing AST symbol
signatures separately from implementation bodies. Body-only edits preserving public
signatures execute concurrently with active readers, while signature breaks or
Cahill Serializable Snapshot Isolation (rw-antidependency) cycles fail closed with
deterministic @@CONFLICT control frames. Pure Python stdlib (ast + sqlite3 WAL).
"""

from __future__ import annotations

import ast
import contextlib
import hashlib
import json
import re
import sqlite3
import time
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

_RUST_ITEM_RE = re.compile(
    r"^\s*(?P<vis>pub(?:\([^)]*\))?\s+)?(?P<async>async\s+)?"
    r"(?P<kind>fn|struct|trait|enum)\s+(?P<name>[A-Za-z_][A-Za-z0-9_]*)"
    r"(?P<sig>[^{;]*)",
    re.MULTILINE,
)


def _canonical_sha256(payload: Mapping[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _short_sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


@dataclass(frozen=True, slots=True)
class SymbolSignature:
    """Canonical AST signature and body fingerprint for one code symbol."""

    symbol_id: str
    kind: str
    sig_text: str
    sig_sha256: str
    body_sha256: str
    lineno: int
    end_lineno: int

    @property
    def versioned_ref(self) -> str:
        """Return canonical module:QualName@sig_sha256 symbol reference."""
        return f"{self.symbol_id}@{self.sig_sha256}"

    def to_dict(self) -> dict[str, Any]:
        """Serialize into a JSON-safe dictionary."""
        return {
            "symbol_id": self.symbol_id,
            "versioned_ref": self.versioned_ref,
            "kind": self.kind,
            "sig_text": self.sig_text,
            "sig_sha256": self.sig_sha256,
            "body_sha256": self.body_sha256,
            "lineno": self.lineno,
            "end_lineno": self.end_lineno,
        }


def _unparse_safe(node: ast.AST | None) -> str:
    if node is None:
        return ""
    return ast.unparse(node)


def _func_sig_text(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    prefix = "async def" if isinstance(node, ast.AsyncFunctionDef) else "def"
    decorators = [f"@{_unparse_safe(dec)}" for dec in node.decorator_list]
    args_str = _unparse_safe(node.args)
    ret_str = f" -> {_unparse_safe(node.returns)}" if node.returns is not None else ""
    header = f"{prefix} {node.name}({args_str}){ret_str}"
    if decorators:
        return "\n".join(decorators) + "\n" + header
    return header


def _body_hash(stmts: Sequence[ast.stmt]) -> str:
    dumped = "|".join(ast.dump(stmt, include_attributes=False) for stmt in stmts)
    return _short_sha256(dumped)


def extract_rust_symbol_signatures(
    source: str,
    *,
    module_name: str = "module",
) -> dict[str, SymbolSignature]:
    """Extract lightweight Rust fn/struct/trait/enum signature hashes without unsafe code."""
    results: dict[str, SymbolSignature] = {}
    lines = source.splitlines()
    for match in _RUST_ITEM_RE.finditer(source):
        kind = match.group("kind")
        name = match.group("name")
        vis = (match.group("vis") or "").strip()
        is_async = (match.group("async") or "").strip()
        sig_tail = " ".join(match.group("sig").split())
        sig_text = " ".join(p for p in (vis, is_async, kind, name, sig_tail) if p)
        lineno = source[: match.start()].count("\n") + 1
        end_lineno = min(len(lines), lineno + 1)
        brace_idx = source.find("{", match.end())
        body_slice = ""
        if brace_idx != -1:
            depth = 0
            end_pos = brace_idx
            for idx in range(brace_idx, len(source)):
                ch = source[idx]
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        end_pos = idx
                        break
            body_slice = source[brace_idx : end_pos + 1]
            end_lineno = source[: end_pos + 1].count("\n") + 1
        sym_id = f"{module_name}:{name}"
        results[sym_id] = SymbolSignature(
            symbol_id=sym_id,
            kind=f"rust_{kind}",
            sig_text=sig_text,
            sig_sha256=_short_sha256(sig_text),
            body_sha256=_short_sha256(" ".join(body_slice.split())),
            lineno=lineno,
            end_lineno=end_lineno,
        )
    return results


def extract_symbol_signatures(
    source: str,
    *,
    module_name: str = "module",
    language: str = "python",
) -> dict[str, SymbolSignature]:
    """Extract canonical AST symbol signature hashes independent of body edits."""
    if language.strip().lower() == "rust":
        return extract_rust_symbol_signatures(source, module_name=module_name)

    tree = ast.parse(source)
    symbols: dict[str, SymbolSignature] = {}

    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            sym_id = f"{module_name}:{node.name}"
            sig_text = _func_sig_text(node)
            kind = "async_function" if isinstance(node, ast.AsyncFunctionDef) else "function"
            symbols[sym_id] = SymbolSignature(
                symbol_id=sym_id,
                kind=kind,
                sig_text=sig_text,
                sig_sha256=_short_sha256(sig_text),
                body_sha256=_body_hash(node.body),
                lineno=int(node.lineno),
                end_lineno=int(node.end_lineno or node.lineno),
            )
        elif isinstance(node, ast.ClassDef):
            cls_id = f"{module_name}:{node.name}"
            decorators = [f"@{_unparse_safe(dec)}" for dec in node.decorator_list]
            bases = ", ".join(_unparse_safe(base) for base in node.bases)
            header = f"class {node.name}({bases})" if bases else f"class {node.name}"
            sig_text = ("\n".join(decorators) + "\n" + header) if decorators else header
            symbols[cls_id] = SymbolSignature(
                symbol_id=cls_id,
                kind="class",
                sig_text=sig_text,
                sig_sha256=_short_sha256(sig_text),
                body_sha256=_body_hash(node.body),
                lineno=int(node.lineno),
                end_lineno=int(node.end_lineno or node.lineno),
            )
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    meth_id = f"{module_name}:{node.name}.{item.name}"
                    meth_sig = _func_sig_text(item)
                    symbols[meth_id] = SymbolSignature(
                        symbol_id=meth_id,
                        kind="method",
                        sig_text=meth_sig,
                        sig_sha256=_short_sha256(meth_sig),
                        body_sha256=_body_hash(item.body),
                        lineno=int(item.lineno),
                        end_lineno=int(item.end_lineno or item.lineno),
                    )
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            sym_id = f"{module_name}:{node.target.id}"
            sig_text = f"{node.target.id}: {_unparse_safe(node.annotation)}"
            val_text = _unparse_safe(node.value) if node.value is not None else ""
            symbols[sym_id] = SymbolSignature(
                symbol_id=sym_id,
                kind="annotated_var",
                sig_text=sig_text,
                sig_sha256=_short_sha256(sig_text),
                body_sha256=_short_sha256(val_text),
                lineno=int(node.lineno),
                end_lineno=int(node.end_lineno or node.lineno),
            )
    return symbols


def classify_source_delta(
    before_source: str,
    after_source: str,
    *,
    module_name: str = "module",
    language: str = "python",
) -> dict[str, Any]:
    """Partition touched AST symbols into unchanged, body_only, signature, added, removed."""
    before = extract_symbol_signatures(before_source, module_name=module_name, language=language)
    after = extract_symbol_signatures(after_source, module_name=module_name, language=language)

    unchanged: list[str] = []
    body_only: list[str] = []
    sig_modified: list[str] = []
    added = sorted(set(after) - set(before))
    removed = sorted(set(before) - set(after))

    for sym_id in sorted(set(before) & set(after)):
        b_sym = before[sym_id]
        a_sym = after[sym_id]
        if b_sym.sig_sha256 != a_sym.sig_sha256:
            sig_modified.append(sym_id)
        elif b_sym.body_sha256 != a_sym.body_sha256:
            body_only.append(sym_id)
        else:
            unchanged.append(sym_id)

    payload: dict[str, Any] = {
        "module": module_name,
        "language": language,
        "unchanged": unchanged,
        "body_only_modified": body_only,
        "signature_modified": sig_modified,
        "added": added,
        "removed": removed,
        "signature_safe": len(sig_modified) == 0 and len(removed) == 0,
    }
    payload["receipt_sha256"] = _canonical_sha256(payload)
    return payload


def detect_rw_antidependency_cycles(edges: Sequence[tuple[str, str, str]]) -> dict[str, Any]:
    """Run deterministic 3-color DFS over Cahill rw-antidependency edges (reader -> writer)."""
    adj: dict[str, list[tuple[str, str]]] = {}
    nodes: set[str] = set()
    for src, dst, sym in edges:
        nodes.add(src)
        nodes.add(dst)
        adj.setdefault(src, []).append((dst, sym))
    for src in adj:
        adj[src].sort()

    color: dict[str, int] = dict.fromkeys(sorted(nodes), 0)
    parent: dict[str, str | None] = {}
    cycles: list[list[str]] = []

    for start in sorted(nodes):
        if color[start] != 0:
            continue
        stack: list[tuple[str, int]] = [(start, 0)]
        color[start] = 1
        parent[start] = None
        while stack:
            u, idx = stack[-1]
            neighbors = adj.get(u, [])
            if idx < len(neighbors):
                stack[-1] = (u, idx + 1)
                v, _sym = neighbors[idx]
                if color[v] == 0:
                    color[v] = 1
                    parent[v] = u
                    stack.append((v, 0))
                elif color[v] == 1:
                    cycle_path = [v]
                    cur: str | None = u
                    while cur is not None and cur != v:
                        cycle_path.append(cur)
                        cur = parent.get(cur)
                    cycle_path.append(v)
                    cycle_path.reverse()
                    if cycle_path not in cycles:
                        cycles.append(cycle_path)
            else:
                color[u] = 2
                stack.pop()

    return {
        "has_cycle": len(cycles) > 0,
        "cycle_count": len(cycles),
        "cycles": cycles,
        "edge_count": len(edges),
    }


class SymLeaseCoordinator:
    """Zero-daemon SQLite-WAL AST-symbol lease and Cahill SSI cycle coordinator."""

    def __init__(self, db_path: Path | str = ":memory:") -> None:
        self._db_path = str(db_path)
        self._conn: sqlite3.Connection | None = None
        if self._db_path == ":memory:":
            self._conn = self._open_conn()
            self._init_schema(self._conn)
        else:
            Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
            with contextlib.closing(self._open_conn()) as conn:
                self._init_schema(conn)

    def _open_conn(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path, timeout=5.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA busy_timeout=5000")
        if self._db_path != ":memory:":
            conn.execute("PRAGMA journal_mode=WAL")
        return conn

    @contextlib.contextmanager
    def _session(self) -> Any:
        if self._conn is not None:
            yield self._conn
            self._conn.commit()
        else:
            with contextlib.closing(self._open_conn()) as conn:
                yield conn
                conn.commit()

    @staticmethod
    def _init_schema(conn: sqlite3.Connection) -> None:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS leases (
                agent_id TEXT NOT NULL,
                symbol_id TEXT NOT NULL,
                mode TEXT NOT NULL CHECK(mode IN ('read', 'write_body', 'write_sig')),
                acquired_at REAL NOT NULL,
                expires_at REAL NOT NULL,
                PRIMARY KEY (agent_id, symbol_id, mode)
            );
            CREATE TABLE IF NOT EXISTS rw_edges (
                reader_agent TEXT NOT NULL,
                writer_agent TEXT NOT NULL,
                symbol_id TEXT NOT NULL,
                created_at REAL NOT NULL,
                PRIMARY KEY (reader_agent, writer_agent, symbol_id)
            );
            """
        )

    @staticmethod
    def _prune_expired(conn: sqlite3.Connection, now_ts: float) -> None:
        conn.execute("DELETE FROM leases WHERE expires_at <= ?", (now_ts,))
        conn.execute(
            """
            DELETE FROM rw_edges
            WHERE reader_agent NOT IN (SELECT DISTINCT agent_id FROM leases)
               OR writer_agent NOT IN (SELECT DISTINCT agent_id FROM leases)
            """
        )

    def acquire(
        self,
        agent_id: str,
        *,
        read_symbols: Sequence[str] = (),
        write_body_symbols: Sequence[str] = (),
        write_sig_symbols: Sequence[str] = (),
        ttl_sec: int = 300,
        allow_deferred_ssi: bool = False,
    ) -> dict[str, Any]:
        """Acquire symbol leases enforcing WAW exclusion, body-only parallelism, and Cahill SSI."""
        clean_agent = agent_id.strip()
        if not clean_agent:
            raise ValueError("agent_id must be non-empty.")

        reads = sorted({s.strip() for s in read_symbols if s.strip()})
        w_body = sorted({s.strip() for s in write_body_symbols if s.strip()})
        w_sig = sorted({s.strip() for s in write_sig_symbols if s.strip()})
        all_writes = sorted(set(w_body) | set(w_sig))

        now_ts = time.time()
        expires_at = now_ts + max(1, int(ttl_sec))

        with self._session() as conn:
            self._prune_expired(conn, now_ts)
            existing_rows = conn.execute(
                "SELECT agent_id, symbol_id, mode FROM leases WHERE agent_id != ?",
                (clean_agent,),
            ).fetchall()

            # 1. Check WAW symbol collision (two agents writing same symbol)
            for row in existing_rows:
                other_agent = str(row["agent_id"])
                sym = str(row["symbol_id"])
                mode = str(row["mode"])
                if mode in ("write_body", "write_sig") and sym in all_writes:
                    frame = f"@@CONFLICT path={sym} reason=WAW_SYMBOL_COLLISION"
                    res: dict[str, Any] = {
                        "granted": False,
                        "status": "CONFLICT",
                        "conflict_kind": "WAW_SYMBOL_COLLISION",
                        "agent_id": clean_agent,
                        "conflicting_agent": other_agent,
                        "symbol_id": sym,
                        "directive_frame": frame,
                    }
                    res["receipt_sha256"] = _canonical_sha256(res)
                    return res

            # 2. Compute new Cahill rw-antidependency edges (reader --rw--> sig_writer)
            new_rw_edges: list[tuple[str, str, str]] = []
            parallel_body_symbols: list[str] = []
            for row in existing_rows:
                other_agent = str(row["agent_id"])
                sym = str(row["symbol_id"])
                mode = str(row["mode"])
                if mode == "read" and sym in w_sig:
                    if not allow_deferred_ssi:
                        frame = f"@@CONFLICT path={sym} reason=RAW_SIGNATURE_BREAK"
                        res = {
                            "granted": False,
                            "status": "CONFLICT",
                            "conflict_kind": "RAW_SIGNATURE_BREAK",
                            "agent_id": clean_agent,
                            "conflicting_agent": other_agent,
                            "symbol_id": sym,
                            "directive_frame": frame,
                        }
                        res["receipt_sha256"] = _canonical_sha256(res)
                        return res
                    new_rw_edges.append((other_agent, clean_agent, sym))
                elif mode == "write_sig" and sym in reads:
                    new_rw_edges.append((clean_agent, other_agent, sym))
                elif (mode == "read" and sym in w_body) or (mode == "write_body" and sym in reads):
                    parallel_body_symbols.append(sym)

            existing_edges = [
                (str(r["reader_agent"]), str(r["writer_agent"]), str(r["symbol_id"]))
                for r in conn.execute("SELECT reader_agent, writer_agent, symbol_id FROM rw_edges").fetchall()
            ]
            candidate_edges = sorted(set(existing_edges) | set(new_rw_edges))
            cycle_check = detect_rw_antidependency_cycles(candidate_edges)
            if cycle_check["has_cycle"]:
                sym_witness = new_rw_edges[0][2] if new_rw_edges else "graph"
                frame = f"@@CONFLICT path={sym_witness} reason=SSI_DANGEROUS_CYCLE"
                res = {
                    "granted": False,
                    "status": "CONFLICT",
                    "conflict_kind": "SSI_DANGEROUS_CYCLE",
                    "agent_id": clean_agent,
                    "cycles": cycle_check["cycles"],
                    "directive_frame": frame,
                }
                res["receipt_sha256"] = _canonical_sha256(res)
                return res

            # 3. Persist leases and rw-antidependency edges atomically
            for sym in reads:
                conn.execute(
                    "INSERT OR REPLACE INTO leases VALUES (?, ?, 'read', ?, ?)",
                    (clean_agent, sym, now_ts, expires_at),
                )
            for sym in w_body:
                conn.execute(
                    "INSERT OR REPLACE INTO leases VALUES (?, ?, 'write_body', ?, ?)",
                    (clean_agent, sym, now_ts, expires_at),
                )
            for sym in w_sig:
                conn.execute(
                    "INSERT OR REPLACE INTO leases VALUES (?, ?, 'write_sig', ?, ?)",
                    (clean_agent, sym, now_ts, expires_at),
                )
            for reader_a, writer_a, sym in new_rw_edges:
                conn.execute(
                    "INSERT OR REPLACE INTO rw_edges VALUES (?, ?, ?, ?)",
                    (reader_a, writer_a, sym, now_ts),
                )

        concurrency_mode = (
            "BODY_ONLY_PARALLEL" if parallel_body_symbols else "DISJOINT_SERIALIZABLE"
        )
        granted_res: dict[str, Any] = {
            "granted": True,
            "status": "GRANTED",
            "agent_id": clean_agent,
            "concurrency_mode": concurrency_mode,
            "parallel_body_symbols": sorted(set(parallel_body_symbols)),
            "rw_edges_added": [
                {"reader": r, "writer": w, "symbol_id": s} for r, w, s in new_rw_edges
            ],
            "directive_frame": f"@@ALLOW target={clean_agent}",
        }
        granted_res["receipt_sha256"] = _canonical_sha256(granted_res)
        return granted_res

    def verify_edit(
        self,
        agent_id: str,
        before_source: str,
        after_source: str,
        *,
        module_name: str = "module",
        language: str = "python",
    ) -> dict[str, Any]:
        """Verify an agent's concrete source diff stayed within its acquired symbol leases."""
        clean_agent = agent_id.strip()
        delta = classify_source_delta(
            before_source, after_source, module_name=module_name, language=language
        )
        now_ts = time.time()
        with self._session() as conn:
            self._prune_expired(conn, now_ts)
            rows = conn.execute(
                "SELECT symbol_id, mode FROM leases WHERE agent_id = ?",
                (clean_agent,),
            ).fetchall()
        held_body = {str(r["symbol_id"]) for r in rows if r["mode"] in ("write_body", "write_sig")}
        held_sig = {str(r["symbol_id"]) for r in rows if r["mode"] == "write_sig"}

        violations: list[dict[str, str]] = []
        for sym in delta["body_only_modified"]:
            if sym not in held_body:
                violations.append({"symbol_id": sym, "reason": "MISSING_BODY_LEASE"})
        for sym in delta["signature_modified"] + delta["removed"]:
            if sym not in held_sig:
                violations.append({"symbol_id": sym, "reason": "LEASE_ESCALATION_REQUIRED"})

        valid = len(violations) == 0
        frame = (
            f"@@PASS target={module_name}"
            if valid
            else f"@@CONFLICT path={violations[0]['symbol_id']} reason={violations[0]['reason']}"
        )
        result: dict[str, Any] = {
            "valid": valid,
            "agent_id": clean_agent,
            "module": module_name,
            "violations": violations,
            "delta": delta,
            "directive_frame": frame,
        }
        result["receipt_sha256"] = _canonical_sha256(result)
        return result

    def detect_ssi_cycles(self) -> dict[str, Any]:
        """Inspect active rw-antidependency graph for Cahill SSI cycles."""
        now_ts = time.time()
        with self._session() as conn:
            self._prune_expired(conn, now_ts)
            edges = [
                (str(r["reader_agent"]), str(r["writer_agent"]), str(r["symbol_id"]))
                for r in conn.execute("SELECT reader_agent, writer_agent, symbol_id FROM rw_edges").fetchall()
            ]
        report = detect_rw_antidependency_cycles(edges)
        report["receipt_sha256"] = _canonical_sha256(report)
        return report

    def release(self, agent_id: str) -> dict[str, Any]:
        """Release all symbol leases and incident rw edges owned by one agent."""
        clean_agent = agent_id.strip()
        with self._session() as conn:
            cur = conn.execute("DELETE FROM leases WHERE agent_id = ?", (clean_agent,))
            conn.execute(
                "DELETE FROM rw_edges WHERE reader_agent = ? OR writer_agent = ?",
                (clean_agent, clean_agent),
            )
            released = int(cur.rowcount)
        return {
            "ok": True,
            "agent_id": clean_agent,
            "released_leases": released,
            "directive_frame": f"@@DONE target={clean_agent}",
        }

    def status(self) -> dict[str, Any]:
        """Return live summary of active leases and Cahill rw-antidependency edges."""
        now_ts = time.time()
        with self._session() as conn:
            self._prune_expired(conn, now_ts)
            lease_rows = conn.execute(
                "SELECT agent_id, symbol_id, mode, expires_at FROM leases ORDER BY agent_id, symbol_id, mode"
            ).fetchall()
            edge_rows = conn.execute(
                "SELECT reader_agent, writer_agent, symbol_id FROM rw_edges ORDER BY reader_agent, writer_agent, symbol_id"
            ).fetchall()
        leases = [
            {
                "agent_id": str(r["agent_id"]),
                "symbol_id": str(r["symbol_id"]),
                "mode": str(r["mode"]),
                "expires_at": float(r["expires_at"]),
            }
            for r in lease_rows
        ]
        edges = [
            {
                "reader_agent": str(r["reader_agent"]),
                "writer_agent": str(r["writer_agent"]),
                "symbol_id": str(r["symbol_id"]),
            }
            for r in edge_rows
        ]
        return {
            "ok": True,
            "active_leases": len(leases),
            "rw_edges_count": len(edges),
            "leases": leases,
            "rw_edges": edges,
        }


__all__ = [
    "SymLeaseCoordinator",
    "SymbolSignature",
    "classify_source_delta",
    "detect_rw_antidependency_cycles",
    "extract_rust_symbol_signatures",
    "extract_symbol_signatures",
]
