"""v2.3.0 unit tests for coding review_gates and 4 pure-stdlib labs."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parents[1]
PACK_SRC = PACK_ROOT / "src"
if str(PACK_SRC) not in sys.path:
    sys.path.insert(0, str(PACK_SRC))

from tqr_domain_coding import (  # noqa: E402
    REVIEW_GATE_RULES,
    UndoTheFixVerifier,
    audit_python_review_gates,
    audit_slice_loc,
    check_ast_complexity_delta,
)


def test_review_gates_and_undo_the_fix() -> None:
    assert len(REVIEW_GATE_RULES) == 8

    loc_ok = audit_slice_loc({"src/mod.py": "x = 1\n" * 10, "tests/test_mod.py": "y = 2\n" * 900})
    assert loc_ok["passed"] is True
    assert loc_ok["non_test_loc"] == 10

    loc_bad = audit_slice_loc({"src/mod.py": "x = 1\n" * 705})
    assert loc_bad["passed"] is False

    before = "def f(x: int) -> int:\n    return x\n"
    after = (
        "def f(x: int) -> int:\n"
        "    if x > 0:\n        if x > 1:\n            if x > 2:\n                if x > 3:\n                    return x\n"
        "    return 0\n"
    )
    delta = check_ast_complexity_delta(before, after, max_delta=2)
    assert delta["passed"] is False

    dirty = "def bad(xs=[]):\n    try:\n        return xs\n    except:\n        return []\n"
    gate_res = audit_python_review_gates(dirty)
    assert gate_res["passed"] is False
    ids = {f["rule_id"] for f in gate_res["findings"]}
    assert {"COD-R003", "COD-R004", "COD-R005"}.issubset(ids)

    verifier = UndoTheFixVerifier()
    buggy = "def add_one(x: int) -> int:\n    return x\n"
    fixed = "def add_one(x: int) -> int:\n    return x + 1\n"
    proof = verifier.verify(buggy, fixed, lambda ns: ns["add_one"](2) == 3)
    assert proof.passed is True
    assert proof.buggy_failed_as_expected is True
    assert proof.fixed_passed_as_expected is True

    vacuous = verifier.verify(buggy, fixed, lambda _ns: True)
    assert vacuous.passed is False


def test_four_labs_run_cleanly() -> None:
    for lab_name in (
        "lab01_ast_refactoring.py",
        "lab02_sans_io_state_machine.py",
        "lab03_statefuzz_invariants.py",
        "lab04_dual_kernel_parity.py",
    ):
        lab_path = PACK_ROOT / "labs" / lab_name
        spec = importlib.util.spec_from_file_location(lab_name[:-3], lab_path)
        assert spec is not None and spec.loader is not None
        mod = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = mod
        spec.loader.exec_module(mod)
        assert mod.main() == 0
