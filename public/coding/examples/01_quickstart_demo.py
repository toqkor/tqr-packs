"""Quickstart demo for the coding public domain pack (zero host mutations)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

PACK_SRC = Path(__file__).resolve().parents[1] / "src"
if str(PACK_SRC) not in sys.path:
    sys.path.insert(0, str(PACK_SRC))

from tqr_domain_coding.plugin import (  # noqa: E402
    analyze_python_source,
    analyze_rust_source,
    check_refactoring_safety,
    lookup_lexicon_term,
)

SAMPLE_PY_BEFORE = """
def classify_score(value: int, strict: bool = False) -> str:
    if value < 0:
        return "invalid"
    if strict and value < 80:
        return "fail"
    if value >= 80:
        return "pass"
    return "warn"
"""

SAMPLE_PY_AFTER = """
def classify_score(value: int, strict: bool = False) -> str:
    if value < 0:
        return "invalid"
    if value >= 80:
        return "pass"
    return "fail" if strict else "warn"
"""

SAMPLE_RUST = """
#![forbid(unsafe_code)]

pub fn bounded_add(a: u64, b: u64) -> Option<u64> {
    if a == 0 {
        return Some(b);
    }
    a.checked_add(b)
}
"""


def main() -> int:
    """Demonstrate Python/Rust AST analysis, CRAP risk, refactoring safety, and CS lexicon."""
    py_metrics = analyze_python_source(SAMPLE_PY_AFTER, coverage_map={"classify_score": 0.9})
    rust_metrics = analyze_rust_source(SAMPLE_RUST, coverage_map={"bounded_add": 1.0})
    refactor = check_refactoring_safety(SAMPLE_PY_BEFORE, SAMPLE_PY_AFTER)
    term = lookup_lexicon_term("crap")

    assert py_metrics["valid_syntax"] is True
    assert rust_metrics["forbid_unsafe_code"] is True
    assert refactor["safe"] is True
    assert term is not None and term["term"] == "crap"

    print(
        json.dumps(
            {
                "pack": "coding",
                "python_max_crap": py_metrics["max_crap_score"],
                "rust_forbid_unsafe": rust_metrics["forbid_unsafe_code"],
                "refactoring_safe": refactor["safe"],
                "lexicon_lookup": term["term"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
