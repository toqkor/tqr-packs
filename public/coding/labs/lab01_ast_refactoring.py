"""Lab 01: Pure-stdlib AST refactoring safety and complexity delta lab."""

from __future__ import annotations

import ast
from typing import Any


def extract_public_signatures(source: str) -> dict[str, tuple[int, list[str]]]:
    """Return mapping of function name -> (arg_count, arg_names) from Python AST."""
    tree = ast.parse(source)
    sigs: dict[str, tuple[int, list[str]]] = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            args = [a.arg for a in node.args.args]
            sigs[node.name] = (len(args), args)
    return sigs


def verify_refactor_preserves_contract(before: str, after: str) -> dict[str, Any]:
    """Verify that refactoring preserves public function names and parameter lists."""
    sig_before = extract_public_signatures(before)
    sig_after = extract_public_signatures(after)
    missing = sorted(set(sig_before) - set(sig_after))
    changed = [
        name
        for name in sorted(set(sig_before) & set(sig_after))
        if sig_before[name] != sig_after[name]
    ]
    return {
        "safe": not missing and not changed,
        "missing": missing,
        "changed": changed,
    }


def main() -> int:
    before = (
        "def compute_total(items: list[int], tax_rate: float) -> float:\n"
        "    subtotal = 0\n"
        "    for item in items:\n"
        "        if item > 0:\n"
        "            subtotal += item\n"
        "    return subtotal * (1.0 + tax_rate)\n"
    )
    after_safe = (
        "def _positive_sum(items: list[int]) -> int:\n"
        "    return sum(x for x in items if x > 0)\n\n"
        "def compute_total(items: list[int], tax_rate: float) -> float:\n"
        "    return _positive_sum(items) * (1.0 + tax_rate)\n"
    )
    after_broken = "def compute_total(items: list[int]) -> float:\n    return float(sum(items))\n"

    assert verify_refactor_preserves_contract(before, after_safe)["safe"] is True
    assert verify_refactor_preserves_contract(before, after_broken)["safe"] is False
    print("lab01_ast_refactoring: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
