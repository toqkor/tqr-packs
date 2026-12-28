"""Clean-room COD-R001..R008 review gates, AST complexity delta checker, and UndoTheFixVerifier."""

from __future__ import annotations

import ast
import base64
import json
import marshal
import re
import subprocess
import sys
import tempfile
import types
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any

MAX_SLICE_NON_TEST_LOC = 700

REVIEW_GATE_RULES: tuple[dict[str, str], ...] = (
    {
        "rule_id": "COD-R001",
        "title": "Bounded Non-Test Slice LOC",
        "description": "Keep non-test changed or module LOC at or below 700 lines per slice.",
        "severity": "error",
    },
    {
        "rule_id": "COD-R002",
        "title": "Non-Increasing AST Complexity Delta",
        "description": "Avoid increasing per-function McCabe complexity beyond approved delta.",
        "severity": "warning",
    },
    {
        "rule_id": "COD-R003",
        "title": "No Bare Except Clauses",
        "description": "Catch explicit exception types instead of bare except: blocks.",
        "severity": "error",
    },
    {
        "rule_id": "COD-R004",
        "title": "No Mutable Default Arguments",
        "description": "Use None or immutable defaults instead of list/dict/set literals in signatures.",
        "severity": "error",
    },
    {
        "rule_id": "COD-R005",
        "title": "Explicit Return Annotations",
        "description": "Annotate return types on all public and helper functions.",
        "severity": "warning",
    },
    {
        "rule_id": "COD-R006",
        "title": "No Dynamic Shell or Eval Execution",
        "description": "Forbid raw shell=True, eval(), and exec() in production modules.",
        "severity": "error",
    },
    {
        "rule_id": "COD-R007",
        "title": "Public Signature Compatibility",
        "description": "Preserve exported function signatures unless a breaking bump is declared.",
        "severity": "error",
    },
    {
        "rule_id": "COD-R008",
        "title": "Undo-the-Fix Non-Vacuous Proof",
        "description": "Verify regression tests fail when the fix is reverted and pass when applied.",
        "severity": "error",
    },
)


def _is_test_path(path_str: str) -> bool:
    parts = Path(path_str).parts
    name = Path(path_str).name
    return "tests" in parts or name.startswith("test_") or name.endswith("_test.py")


def _count_non_empty_non_comment_loc(source: str) -> int:
    count = 0
    for line in source.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        count += 1
    return count


def _function_complexities(source: str) -> dict[str, int]:
    tree = ast.parse(source)
    out: dict[str, int] = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            comp = 1
            for child in ast.walk(node):
                if isinstance(
                    child,
                    (ast.If, ast.For, ast.AsyncFor, ast.While, ast.With, ast.AsyncWith, ast.ExceptHandler, ast.IfExp),
                ):
                    comp += 1
                elif isinstance(child, ast.BoolOp):
                    comp += max(0, len(child.values) - 1)
            out[node.name] = comp
    return out


def audit_slice_loc(
    file_sources: dict[str, str],
    *,
    max_non_test_loc: int = MAX_SLICE_NON_TEST_LOC,
) -> dict[str, Any]:
    """Audit COD-R001: verify total non-test LOC across a slice is <= max_non_test_loc."""
    non_test_loc = 0
    test_loc = 0
    per_file: list[dict[str, Any]] = []
    for rel_path, content in sorted(file_sources.items()):
        loc = _count_non_empty_non_comment_loc(content)
        is_test = _is_test_path(rel_path)
        if is_test:
            test_loc += loc
        else:
            non_test_loc += loc
        per_file.append({"path": rel_path, "loc": loc, "is_test": is_test})

    passed = non_test_loc <= max_non_test_loc
    return {
        "rule_id": "COD-R001",
        "passed": passed,
        "non_test_loc": non_test_loc,
        "test_loc": test_loc,
        "max_non_test_loc": max_non_test_loc,
        "per_file": per_file,
    }


def check_ast_complexity_delta(
    before_source: str,
    after_source: str,
    *,
    max_delta: int = 2,
) -> dict[str, Any]:
    """Audit COD-R002: compute per-function AST McCabe complexity delta between revisions."""
    try:
        before_map = _function_complexities(before_source)
        after_map = _function_complexities(after_source)
    except SyntaxError as exc:
        return {
            "rule_id": "COD-R002",
            "passed": False,
            "error": f"SyntaxError: {exc.msg}",
            "deltas": [],
        }

    deltas: list[dict[str, Any]] = []
    violations: list[str] = []
    for fn_name in sorted(set(before_map) | set(after_map)):
        b_val = before_map.get(fn_name, 0)
        a_val = after_map.get(fn_name, 0)
        delta = a_val - b_val
        deltas.append({"function": fn_name, "before": b_val, "after": a_val, "delta": delta})
        if delta > max_delta:
            violations.append(f"{fn_name}: +{delta} > +{max_delta}")

    return {
        "rule_id": "COD-R002",
        "passed": len(violations) == 0,
        "max_delta": max_delta,
        "violations": violations,
        "deltas": deltas,
    }


def audit_python_review_gates(
    source: str,
    *,
    rel_path: str = "module.py",
    max_non_test_loc: int = MAX_SLICE_NON_TEST_LOC,
) -> dict[str, Any]:
    """Run COD-R001 and COD-R003..R006 static review gates on a Python source module."""
    findings: list[dict[str, Any]] = []
    loc_report = audit_slice_loc({rel_path: source}, max_non_test_loc=max_non_test_loc)
    if not loc_report["passed"]:
        findings.append(
            {
                "rule_id": "COD-R001",
                "severity": "error",
                "message": f"Non-test LOC {loc_report['non_test_loc']} exceeds {max_non_test_loc}.",
            }
        )

    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        findings.append({"rule_id": "COD-R000", "severity": "error", "message": f"SyntaxError: {exc.msg}"})
        return {"passed": False, "findings": findings, "rules_checked": len(REVIEW_GATE_RULES)}

    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler) and node.type is None:
            findings.append(
                {
                    "rule_id": "COD-R003",
                    "severity": "error",
                    "line": node.lineno,
                    "message": "Bare except: clause detected.",
                }
            )
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for default in node.args.defaults + node.args.kw_defaults:
                if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                    findings.append(
                        {
                            "rule_id": "COD-R004",
                            "severity": "error",
                            "line": node.lineno,
                            "message": f"Mutable default argument in {node.name}.",
                        }
                    )
            if node.returns is None and not node.name.startswith("_"):
                findings.append(
                    {
                        "rule_id": "COD-R005",
                        "severity": "warning",
                        "line": node.lineno,
                        "message": f"Missing return annotation on public function {node.name}.",
                    }
                )
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in {"eval", "exec"}:
            findings.append(
                {
                    "rule_id": "COD-R006",
                    "severity": "error",
                    "line": node.lineno,
                    "message": f"Forbidden dynamic execution call: {node.func.id}().",
                }
            )

    if re.search(r"\bshell\s*" + r"=\s*True\b", source):
        findings.append(
            {
                "rule_id": "COD-R006",
                "severity": "error",
                "message": "Forbidden subprocess shell=True detected.",
            }
        )

    errors = [f for f in findings if f["severity"] == "error"]
    return {
        "passed": len(errors) == 0,
        "error_count": len(errors),
        "finding_count": len(findings),
        "findings": findings,
        "loc": loc_report["non_test_loc"],
        "rules_checked": len(REVIEW_GATE_RULES),
    }


@dataclass(frozen=True, slots=True)
class UndoFixResult:
    """Result of UndoTheFixVerifier counterfactual test-validity check."""

    rule_id: str
    passed: bool
    buggy_failed_as_expected: bool
    fixed_passed_as_expected: bool
    reason: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule_id": self.rule_id,
            "passed": self.passed,
            "buggy_failed_as_expected": self.buggy_failed_as_expected,
            "fixed_passed_as_expected": self.fixed_passed_as_expected,
            "reason": self.reason,
        }


_ISOLATED_UNDO_FIX_HARNESS = """
import base64
import importlib
import importlib.util
import json
import marshal
import pathlib
import sys
import types

def _load_module(mod_name: str, file_path: pathlib.Path) -> types.ModuleType:
    spec = importlib.util.spec_from_file_location(mod_name, file_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to build module spec for {file_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def _main() -> None:
    work_dir = pathlib.Path(sys.argv[1])
    payload = json.loads((work_dir / "payload.json").read_text(encoding="utf-8"))
    try:
        buggy_mod = _load_module("_tqr_undo_buggy", work_dir / "buggy.py")
        fixed_mod = _load_module("_tqr_undo_fixed", work_dir / "fixed.py")
    except BaseException as exc:
        sys.stdout.write(json.dumps({"compile_error": f"{type(exc).__name__}: {exc}"}))
        return

    fn_globals = {"__builtins__": __builtins__}
    for alias, mod_target in payload.get("global_modules", {}).items():
        try:
            fn_globals[alias] = importlib.import_module(mod_target)
        except BaseException:
            pass
    consts_b64 = payload.get("global_consts_b64")
    if consts_b64:
        fn_globals.update(marshal.loads(base64.b64decode(consts_b64)))

    code_obj = marshal.loads(base64.b64decode(payload["code_b64"]))
    defaults = marshal.loads(base64.b64decode(payload["defaults_b64"]))
    closure_vals = marshal.loads(base64.b64decode(payload["closure_b64"]))
    closure = tuple(types.CellType(v) for v in closure_vals) if closure_vals else None
    check_fn = types.FunctionType(code_obj, fn_globals, "<check_fn>", defaults, closure)

    buggy_ok = False
    try:
        buggy_ok = bool(check_fn(dict(vars(buggy_mod))))
    except BaseException:
        buggy_ok = False

    fixed_ok = False
    try:
        fixed_ok = bool(check_fn(dict(vars(fixed_mod))))
    except BaseException:
        fixed_ok = False

    sys.stdout.write(json.dumps({"buggy_ok": buggy_ok, "fixed_ok": fixed_ok}))

_main()
"""


def _collect_code_names(code_obj: types.CodeType) -> set[str]:
    names = set(code_obj.co_names)
    for const in code_obj.co_consts:
        if isinstance(const, types.CodeType):
            names.update(_collect_code_names(const))
    return names


def _serialize_check_fn(check_fn: Callable[[dict[str, Any]], bool]) -> dict[str, Any]:
    target_fn: Any = check_fn
    if not isinstance(target_fn, types.FunctionType):
        raise TypeError(f"Expected Python function or lambda for check_fn, got {type(check_fn).__name__}")

    code_obj = target_fn.__code__
    code_b64 = base64.b64encode(marshal.dumps(code_obj)).decode("ascii")
    defaults_b64 = base64.b64encode(marshal.dumps(target_fn.__defaults__)).decode("ascii")
    closure_vals = tuple(cell.cell_contents for cell in (target_fn.__closure__ or ()))
    closure_b64 = base64.b64encode(marshal.dumps(closure_vals)).decode("ascii")

    global_modules: dict[str, str] = {}
    global_consts: dict[str, Any] = {}
    for name in _collect_code_names(code_obj):
        if name in target_fn.__globals__:
            val = target_fn.__globals__[name]
            if isinstance(val, types.ModuleType):
                global_modules[name] = val.__name__
            else:
                try:
                    marshal.dumps(val)
                    global_consts[name] = val
                except (TypeError, ValueError):
                    continue

    global_consts_b64 = base64.b64encode(marshal.dumps(global_consts)).decode("ascii")
    return {
        "code_b64": code_b64,
        "defaults_b64": defaults_b64,
        "closure_b64": closure_b64,
        "global_modules": global_modules,
        "global_consts_b64": global_consts_b64,
    }


class UndoTheFixVerifier:
    """COD-R008 verifier ensuring a regression check fails on buggy code and passes on fixed code."""

    def __init__(self, *, timeout_seconds: float = 5.0) -> None:
        self.timeout_seconds = max(0.5, float(timeout_seconds))

    def verify(
        self,
        buggy_source: str,
        fixed_source: str,
        check_fn: Callable[[dict[str, Any]], bool],
    ) -> UndoFixResult:
        """Execute check_fn against buggy_source and fixed_source inside an isolated subprocess."""
        try:
            ast.parse(buggy_source, filename="<buggy>")
            ast.parse(fixed_source, filename="<fixed>")
        except SyntaxError as exc:
            return UndoFixResult(
                rule_id="COD-R008",
                passed=False,
                buggy_failed_as_expected=False,
                fixed_passed_as_expected=False,
                reason=f"Compilation failed: {exc}",
            )

        try:
            payload = _serialize_check_fn(check_fn)
        except (TypeError, ValueError) as exc:
            return UndoFixResult(
                rule_id="COD-R008",
                passed=False,
                buggy_failed_as_expected=False,
                fixed_passed_as_expected=False,
                reason=f"Check serialization failed: {exc}",
            )

        with tempfile.TemporaryDirectory(prefix="tqr_undo_fix_") as tmp_str:
            tmp_dir = Path(tmp_str)
            (tmp_dir / "buggy.py").write_text(buggy_source, encoding="utf-8")
            (tmp_dir / "fixed.py").write_text(fixed_source, encoding="utf-8")
            (tmp_dir / "payload.json").write_text(json.dumps(payload), encoding="utf-8")

            try:
                proc = subprocess.run(
                    [sys.executable, "-I", "-B", "-c", _ISOLATED_UNDO_FIX_HARNESS, str(tmp_dir)],
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    text=True,
                    timeout=self.timeout_seconds,
                    check=False,
                )
            except subprocess.TimeoutExpired:
                return UndoFixResult(
                    rule_id="COD-R008",
                    passed=False,
                    buggy_failed_as_expected=False,
                    fixed_passed_as_expected=False,
                    reason=f"Execution timed out after {self.timeout_seconds:.1f}s in isolated subprocess.",
                )

        if proc.returncode != 0 or not proc.stdout.strip():
            stderr_tail = (proc.stderr or "").strip().splitlines()[-1:]
            detail = stderr_tail[0] if stderr_tail else f"exit code {proc.returncode}"
            return UndoFixResult(
                rule_id="COD-R008",
                passed=False,
                buggy_failed_as_expected=False,
                fixed_passed_as_expected=False,
                reason=f"Isolated verification subprocess failed: {detail}",
            )

        try:
            outcome = json.loads(proc.stdout)
        except json.JSONDecodeError as exc:
            return UndoFixResult(
                rule_id="COD-R008",
                passed=False,
                buggy_failed_as_expected=False,
                fixed_passed_as_expected=False,
                reason=f"Invalid verification payload from subprocess: {exc}",
            )

        if "compile_error" in outcome:
            return UndoFixResult(
                rule_id="COD-R008",
                passed=False,
                buggy_failed_as_expected=False,
                fixed_passed_as_expected=False,
                reason=f"Compilation failed: {outcome['compile_error']}",
            )

        buggy_ok = bool(outcome.get("buggy_ok", False))
        fixed_ok = bool(outcome.get("fixed_ok", False))
        buggy_failed = not buggy_ok
        passed = buggy_failed and fixed_ok
        if passed:
            reason = "Regression check failed on buggy revision and passed on fixed revision."
        elif not buggy_failed:
            reason = "Vacuous test: check passed even after undoing the fix."
        else:
            reason = "Fixed revision failed the regression check."

        return UndoFixResult(
            rule_id="COD-R008",
            passed=passed,
            buggy_failed_as_expected=buggy_failed,
            fixed_passed_as_expected=fixed_ok,
            reason=reason,
        )
