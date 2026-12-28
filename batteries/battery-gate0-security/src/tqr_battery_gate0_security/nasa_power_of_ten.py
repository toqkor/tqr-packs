"""NASA JPL Power-of-10 / 12-Rule Python AST Gate.

Implements deterministic stdlib AST checks for nesting depth, recursion,
unbounded loops, resource scoping, function length, exception swallowing,
mutable globals, hidden I/O side effects, and decorator complexity.
"""

from __future__ import annotations

import ast
from typing import Any

_PURE_PREFIXES = ("get_", "compute_", "is_", "has_", "calculate_")
_IO_CALL_NAMES = frozenset({"open", "write", "connect", "execute", "post", "put"})


class _NasaAuditVisitor(ast.NodeVisitor):
    """AST visitor enforcing nesting, loop bounds, resource scoping, and purity."""

    def __init__(self) -> None:
        self.findings: list[dict[str, Any]] = []
        self._with_depth = 0

    def _add(self, rule_id: str, line: int, message: str) -> None:
        self.findings.append({"rule_id": rule_id, "line": line, "message": message})

    def visit_Module(self, node: ast.Module) -> None:
        for stmt in node.body:
            if isinstance(stmt, ast.Assign):
                for target in stmt.targets:
                    if (
                        isinstance(target, ast.Name)
                        and not target.id.startswith("_")
                        and isinstance(stmt.value, (ast.List, ast.Dict, ast.Set))
                    ):
                        self._add(
                            "NASA-07-MUTABLE-GLOBAL",
                            stmt.lineno,
                            f"Mutable global '{target.id}'.",
                        )
        self.generic_visit(node)

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        self._check_fn(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        self._check_fn(node)

    def _check_fn(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        end_ln = getattr(node, "end_lineno", node.lineno) or node.lineno
        if (end_ln - node.lineno + 1) > 60:
            self._add("NASA-04-LONG-FUNCTION", node.lineno, f"Function '{node.name}' > 60 lines.")
        if len(node.decorator_list) > 2:
            self._add(
                "NASA-09-DECORATOR-MAGIC",
                node.lineno,
                f"Function '{node.name}' has >2 decorators.",
            )
        max_nest = _max_if_depth(node.body, 0)
        if max_nest > 3:
            self._add(
                "NASA-01-NESTING",
                node.lineno,
                f"Function '{node.name}' nesting depth {max_nest} > 3.",
            )
        if _calls_self(node):
            self._add("NASA-01-RECURSION", node.lineno, f"Direct recursion in '{node.name}'.")
        if node.name.startswith(_PURE_PREFIXES) and _has_io_call(node):
            self._add(
                "NASA-08-HIDDEN-SIDE-EFFECT",
                node.lineno,
                f"Pure-named '{node.name}' performs I/O.",
            )
        self.generic_visit(node)

    def visit_While(self, node: ast.While) -> None:
        if isinstance(node.test, ast.Constant) and node.test.value is True:
            self._add("NASA-02-UNBOUNDED-LOOP", node.lineno, "Unbounded 'while True' loop.")
        self.generic_visit(node)

    def visit_With(self, node: ast.With) -> None:
        self._with_depth += 1
        self.generic_visit(node)
        self._with_depth -= 1

    def visit_Call(self, node: ast.Call) -> None:
        if isinstance(node.func, ast.Name) and node.func.id == "open" and self._with_depth == 0:
            self._add(
                "NASA-03-RESOURCE-LEAK",
                node.lineno,
                "open() called outside 'with' context manager.",
            )
        self.generic_visit(node)

    def visit_ExceptHandler(self, node: ast.ExceptHandler) -> None:
        is_empty = len(node.body) == 1 and isinstance(node.body[0], (ast.Pass, ast.Continue))
        if node.type is None or is_empty:
            self._add(
                "NASA-06-SWALLOWED-ERROR",
                node.lineno,
                "Bare or swallowed exception handler.",
            )
        self.generic_visit(node)


def _max_if_depth(stmts: list[ast.stmt], cur: int) -> int:
    best = cur
    for stmt in stmts:
        if isinstance(stmt, ast.If):
            best = max(best, _max_if_depth(stmt.body, cur + 1), _max_if_depth(stmt.orelse, cur + 1))
    return best


def _calls_self(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    return any(
        isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == fn.name
        for node in ast.walk(fn)
    )


def _has_io_call(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    for node in ast.walk(fn):
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in _IO_CALL_NAMES:
                return True
            if isinstance(node.func, ast.Attribute) and node.func.attr in _IO_CALL_NAMES:
                return True
    return False


def audit_nasa_power_of_ten(source: str) -> dict[str, Any]:
    """Audit Python source code against NASA Power-of-10 / 12-Rule AST invariants."""
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return {
            "passed": False,
            "findings_count": 1,
            "findings": [{"rule_id": "SYNTAX", "line": 0, "message": str(exc)}],
        }
    visitor = _NasaAuditVisitor()
    visitor.visit(tree)
    return {
        "passed": len(visitor.findings) == 0,
        "findings_count": len(visitor.findings),
        "findings": visitor.findings,
    }
