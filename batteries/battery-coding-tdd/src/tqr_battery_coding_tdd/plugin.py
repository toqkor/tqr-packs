"""Self-contained harness-pack/v1.1 plugin for Classic TDD, Python AST metrics, and Rust rules."""

from __future__ import annotations

import ast
import re
from collections.abc import Callable, Mapping, Sequence
from typing import TYPE_CHECKING, Any, TypeVar

_F = TypeVar("_F", bound=Callable[..., Any])
_HOOKIMPL_ATTR = "_harness_pack_v1_impl"

if TYPE_CHECKING:

    def hookimpl(function: _F) -> _F: ...
else:
    try:
        from tqr.sdk import hookimpl
    except ImportError:

        def hookimpl(function: _F) -> _F:
            setattr(function, _HOOKIMPL_ATTR, {})
            return function


PACK_NAME = "battery-coding-tdd"
PACK_VERSION = "2.6.0"
PACK_PROTOCOL = "harness-pack/v1.1"
MAX_HOOK_CHARS = 8000
FACTORY_STAGES: tuple[str, ...] = (
    "intake",
    "spec",
    "qloom-wave",
    "implement",
    "holdout-qa",
    "doc-publish",
    "release",
)

DEFAULT_MAX_CYCLOMATIC = 10
DEFAULT_MAX_FUNCTION_LINES = 50
VALID_TDD_PHASES: frozenset[str] = frozenset({"plan", "red", "green", "refactor"})

_RUST_UNSAFE_RE = re.compile(r"\bunsafe\s*(?:\{|fn\b|impl\b|trait\b)")
_RUST_PANIC_RE = re.compile(r"\.(?:unwrap|expect)\s*\(")
_RUST_CFG_TEST_RE = re.compile(r"#\[\s*cfg\s*\(\s*test\s*\)\s*\]")

_ADDED_HELPER_RE = re.compile(
    r"^\s*(?:async\s+def\s+|def\s+|export\s+function\s+|function\s+|const\s+[A-Za-z_][A-Za-z0-9_]*\s*=\s*\([^)]*\)\s*=>)"
)
_SPECULATIVE_ABSTRACTION_RE = re.compile(
    r"\b(?:class\s+[A-Za-z0-9_]+(?:Factory|Manager|Adapter|Facade)\b|NotImplementedError|TODO:\s*future)\b"
)
_UI_SLOP_RULES: tuple[tuple[str, re.Pattern[str], str], ...] = (
    (
        "UI_SLOP_GRADIENT_TEXT",
        re.compile(r"\b(?:bg-clip-text|background-clip:\s*text)\b", re.IGNORECASE),
        "Avoid overused gradient text treatments unless justified by brand tokens.",
    ),
    (
        "UI_SLOP_PURPLE_AI_GRADIENT",
        re.compile(
            r"(?:from-(?:purple|indigo|violet)-\d{2,3}.*to-(?:purple|indigo|violet|pink|blue)-\d{2,3}|#6366f1|#8b5cf6)",
            re.IGNORECASE,
        ),
        "Avoid generic purple/indigo AI-slop gradient palettes.",
    ),
    (
        "UI_SLOP_BOUNCING_DOTS",
        re.compile(r"\banimate-bounce\b", re.IGNORECASE),
        "Replace bouncing-dot loaders with deterministic progress or skeleton feedback.",
    ),
    (
        "UI_SLOP_EXCESSIVE_GLASS_GLOW",
        re.compile(r"\bshadow-(?:purple|indigo|violet)-\d{2,3}\b", re.IGNORECASE),
        "Avoid neon glow drop-shadows that lower readability and visual hierarchy.",
    ),
)


def audit_minimal_diff_and_ui_slop(
    diff_text: str,
    *,
    check_ui: bool = False,
    max_added_helpers: int = 3,
) -> dict[str, Any]:
    """Audit a unified diff for surgical minimal-diff hygiene and optional UI anti-slop."""
    added_lines: list[str] = []
    removed_lines: list[str] = []
    for raw in diff_text.splitlines():
        if raw.startswith(("+++", "---")):
            continue
        if raw.startswith("+"):
            added_lines.append(raw[1:])
        elif raw.startswith("-"):
            removed_lines.append(raw[1:])

    violations: list[dict[str, Any]] = []
    added_helpers = sum(1 for line in added_lines if _ADDED_HELPER_RE.search(line))
    if added_helpers > max(0, int(max_added_helpers)):
        violations.append(
            {
                "code": "DIFF_EXCESSIVE_ADDED_HELPERS",
                "message": (
                    f"Diff introduces {added_helpers} new functions/helpers exceeding "
                    f"surgical limit {max_added_helpers}."
                ),
            }
        )

    for line in added_lines:
        if _SPECULATIVE_ABSTRACTION_RE.search(line):
            violations.append(
                {
                    "code": "DIFF_SPECULATIVE_ABSTRACTION",
                    "message": "Diff adds speculative abstraction or unrequested future stub.",
                }
            )
            break

    total_changed = len(added_lines) + len(removed_lines)
    trivial_changed = sum(
        1
        for line in (*added_lines, *removed_lines)
        if not line.strip() or line.strip().startswith(("#", "//", "/*", "*"))
    )
    if total_changed >= 10 and (trivial_changed / total_changed) > 0.5:
        violations.append(
            {
                "code": "DIFF_DRIVE_BY_CHURN",
                "message": "Over 50% of diff lines are whitespace/comment churn; keep edits surgical.",
            }
        )

    ui_findings: list[str] = []
    if check_ui:
        added_blob = "\n".join(added_lines)
        for code, pattern, msg in _UI_SLOP_RULES:
            if pattern.search(added_blob):
                ui_findings.append(code)
                violations.append({"code": code, "message": msg})

    return {
        "passed": len(violations) == 0,
        "added_lines": len(added_lines),
        "removed_lines": len(removed_lines),
        "added_helpers": added_helpers,
        "ui_findings": ui_findings,
        "violations": violations,
    }


def validate_tdd_ledger(entries: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Validate chronological Plan-Gated Classic TDD (Red -> Green -> Refactor) entries."""
    violations: list[dict[str, Any]] = []
    phases_seen: list[str] = []
    completed_cycles = 0
    last_phase: str | None = None

    if not entries:
        return {
            "valid": False,
            "completed_cycles": 0,
            "phases_seen": [],
            "violations": [
                {"index": None, "code": "TDD_EMPTY_LEDGER", "message": "TDD ledger is empty."}
            ],
        }

    for idx, entry in enumerate(entries):
        phase = str(entry.get("phase", "")).strip().lower()
        if phase not in VALID_TDD_PHASES:
            violations.append(
                {
                    "index": idx,
                    "code": "TDD_UNKNOWN_PHASE",
                    "message": f"Unsupported TDD phase {phase!r}; expected plan, red, green, or refactor.",
                }
            )
            continue

        phases_seen.append(phase)
        tests_passed = entry.get("tests_passed")
        exit_code = entry.get("exit_code")

        if phase == "plan":
            if last_phase == "red":
                violations.append(
                    {
                        "index": idx,
                        "code": "TDD_UNRESOLVED_RED",
                        "message": "Cannot start a new plan phase while a red phase lacks green completion.",
                    }
                )
            last_phase = "plan"
            continue

        if phase == "red":
            failed_ok = (tests_passed is False) or (isinstance(exit_code, int) and exit_code != 0)
            if not failed_ok:
                violations.append(
                    {
                        "index": idx,
                        "code": "TDD_RED_MUST_FAIL",
                        "message": "Red phase requires failing test proof (tests_passed=False or exit_code!=0).",
                    }
                )
            last_phase = "red"
            continue

        if phase == "green":
            if last_phase != "red":
                violations.append(
                    {
                        "index": idx,
                        "code": "TDD_GREEN_WITHOUT_RED",
                        "message": "Green phase must immediately follow a failing red phase.",
                    }
                )
            passed_ok = (tests_passed is True) and (exit_code is None or exit_code == 0)
            if not passed_ok:
                violations.append(
                    {
                        "index": idx,
                        "code": "TDD_GREEN_MUST_PASS",
                        "message": "Green phase requires passing tests (tests_passed=True and exit_code==0).",
                    }
                )
            elif last_phase == "red":
                completed_cycles += 1
            last_phase = "green"
            continue

        # refactor phase
        if last_phase not in {"green", "refactor"}:
            violations.append(
                {
                    "index": idx,
                    "code": "TDD_REFACTOR_WITHOUT_GREEN",
                    "message": "Refactor phase requires a prior green test pass.",
                }
            )
        passed_ok = (tests_passed is True) and (exit_code is None or exit_code == 0)
        if not passed_ok:
            violations.append(
                {
                    "index": idx,
                    "code": "TDD_REFACTOR_MUST_STAY_GREEN",
                    "message": "Refactor phase must keep all tests passing.",
                }
            )
        last_phase = "refactor"

    if last_phase == "red":
        violations.append(
            {
                "index": len(entries) - 1,
                "code": "TDD_INCOMPLETE_CYCLE",
                "message": "Ledger ended on red without a matching green phase.",
            }
        )
    if completed_cycles == 0:
        violations.append(
            {
                "index": None,
                "code": "TDD_NO_COMPLETED_CYCLE",
                "message": "Ledger contains zero completed red->green cycles.",
            }
        )

    return {
        "valid": len(violations) == 0,
        "completed_cycles": completed_cycles,
        "phases_seen": phases_seen,
        "violations": violations,
    }


def _compute_function_complexity(fn_node: ast.FunctionDef | ast.AsyncFunctionDef) -> int:
    """Compute McCabe cyclomatic complexity aligned identically with public/coding."""
    complexity = 1
    for node in ast.walk(fn_node):
        if isinstance(
            node,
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
        elif isinstance(node, ast.BoolOp):
            complexity += max(0, len(node.values) - 1)
        elif isinstance(node, ast.comprehension):
            complexity += len(node.ifs)
        elif isinstance(node, ast.match_case):
            complexity += 1
    return complexity


def _is_mutable_default(node: ast.expr | None) -> bool:
    if node is None:
        return False
    if isinstance(node, (ast.List, ast.Dict, ast.Set)):
        return True
    return (
        isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id in {"list", "dict", "set"}
    )


def analyze_python_ast_metrics(
    source: str,
    *,
    max_cyclomatic: int = DEFAULT_MAX_CYCLOMATIC,
    max_function_lines: int = DEFAULT_MAX_FUNCTION_LINES,
) -> dict[str, Any]:
    """Analyze Python function complexity, line length, and defensive invariants via AST."""
    try:
        tree = ast.parse(source)
    except SyntaxError as exc:
        return {
            "passed": False,
            "functions": [],
            "violations": [
                {
                    "code": "AST_SYNTAX_ERROR",
                    "line": exc.lineno,
                    "message": f"Invalid Python syntax: {exc.msg}",
                }
            ],
        }

    functions: list[dict[str, Any]] = []
    violations: list[dict[str, Any]] = []

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            end_line = getattr(node, "end_lineno", node.lineno) or node.lineno
            line_count = max(1, int(end_line) - int(node.lineno) + 1)
            complexity = _compute_function_complexity(node)
            functions.append(
                {
                    "name": node.name,
                    "line": node.lineno,
                    "lines": line_count,
                    "cyclomatic": complexity,
                }
            )

            if complexity > max_cyclomatic:
                violations.append(
                    {
                        "code": "AST_HIGH_COMPLEXITY",
                        "line": node.lineno,
                        "function": node.name,
                        "message": (
                            f"Function '{node.name}' complexity {complexity} exceeds limit {max_cyclomatic}."
                        ),
                    }
                )
            if line_count > max_function_lines:
                violations.append(
                    {
                        "code": "AST_LONG_FUNCTION",
                        "line": node.lineno,
                        "function": node.name,
                        "message": (
                            f"Function '{node.name}' length {line_count} lines exceeds limit {max_function_lines}."
                        ),
                    }
                )

            all_defaults: list[ast.expr | None] = [
                *node.args.defaults,
                *node.args.kw_defaults,
            ]
            for default_expr in all_defaults:
                if _is_mutable_default(default_expr):
                    violations.append(
                        {
                            "code": "AST_MUTABLE_DEFAULT",
                            "line": node.lineno,
                            "function": node.name,
                            "message": f"Function '{node.name}' declares a mutable default argument.",
                        }
                    )
        elif isinstance(node, ast.ExceptHandler) and node.type is None:
            violations.append(
                {
                    "code": "AST_BARE_EXCEPT",
                    "line": node.lineno,
                    "message": "Bare except clause hides fatal signals; catch an explicit exception type.",
                }
            )

    functions.sort(key=lambda item: (int(item["line"]), str(item["name"])))
    return {
        "passed": len(violations) == 0,
        "function_count": len(functions),
        "max_cyclomatic_limit": max_cyclomatic,
        "max_function_lines_limit": max_function_lines,
        "functions": functions,
        "violations": violations,
    }


def check_rust_defensive_rules(
    source: str,
    *,
    require_forbid_unsafe: bool = True,
) -> dict[str, Any]:
    """Audit Rust source text for #![forbid(unsafe_code)], unsafe blocks, and production panics."""
    violations: list[dict[str, Any]] = []
    has_forbid_unsafe = "#![forbid(unsafe_code)]" in source

    if require_forbid_unsafe and not has_forbid_unsafe:
        violations.append(
            {
                "code": "RUST_MISSING_FORBID_UNSAFE",
                "line": 1,
                "message": "Safe Rust crates must declare #![forbid(unsafe_code)] at crate root.",
            }
        )

    in_test_section = False
    for line_no, raw_line in enumerate(source.splitlines(), start=1):
        stripped = raw_line.strip()
        if stripped.startswith("//"):
            continue
        if _RUST_CFG_TEST_RE.search(stripped):
            in_test_section = True
            continue
        if _RUST_UNSAFE_RE.search(stripped):
            violations.append(
                {
                    "code": "RUST_UNSAFE_BLOCK",
                    "line": line_no,
                    "message": "Prohibited unsafe block or unsafe item detected.",
                }
            )
        if not in_test_section and _RUST_PANIC_RE.search(stripped):
            violations.append(
                {
                    "code": "RUST_PRODUCTION_PANIC",
                    "line": line_no,
                    "message": "Production Rust path calls .unwrap() or .expect(); return Result instead.",
                }
            )

    return {
        "passed": len(violations) == 0,
        "forbid_unsafe_present": has_forbid_unsafe,
        "violations": violations,
    }


def _handle_mcp_tdd_check(arguments: dict[str, Any]) -> dict[str, Any]:
    """Handle JSON-RPC calls to battery_tdd_check."""
    out: dict[str, Any] = {"pack": PACK_NAME, "protocol": PACK_PROTOCOL}
    checks_ok: list[bool] = []

    if "ledger" in arguments and isinstance(arguments["ledger"], list):
        ledger_res = validate_tdd_ledger(arguments["ledger"])
        out["ledger"] = ledger_res
        checks_ok.append(bool(ledger_res["valid"]))

    if "python_source" in arguments and isinstance(arguments["python_source"], str):
        max_cc = int(arguments.get("max_cyclomatic", DEFAULT_MAX_CYCLOMATIC))
        max_lines = int(arguments.get("max_function_lines", DEFAULT_MAX_FUNCTION_LINES))
        py_res = analyze_python_ast_metrics(
            arguments["python_source"],
            max_cyclomatic=max_cc,
            max_function_lines=max_lines,
        )
        out["python_ast"] = py_res
        checks_ok.append(bool(py_res["passed"]))

    if "rust_source" in arguments and isinstance(arguments["rust_source"], str):
        req_forbid = bool(arguments.get("require_forbid_unsafe", True))
        rs_res = check_rust_defensive_rules(
            arguments["rust_source"],
            require_forbid_unsafe=req_forbid,
        )
        out["rust_rules"] = rs_res
        checks_ok.append(bool(rs_res["passed"]))

    if "diff_text" in arguments and isinstance(arguments["diff_text"], str):
        diff_res = audit_minimal_diff_and_ui_slop(
            arguments["diff_text"],
            check_ui=bool(arguments.get("check_ui", False)),
            max_added_helpers=int(arguments.get("max_added_helpers", 3)),
        )
        out["diff_hygiene"] = diff_res
        checks_ok.append(bool(diff_res["passed"]))

    if not checks_ok:
        out["passed"] = False
        out["error"] = "Provide 'ledger', 'python_source', 'rust_source', or 'diff_text'."
    else:
        out["passed"] = all(checks_ok)
    return out


class BatteryCodingTddPlugin:
    """HarnessPack v1 plugin enforcing Classic TDD, Python AST metrics, and Rust safety."""

    name = PACK_NAME
    version = PACK_VERSION
    tier = "battery"
    pack_protocol = PACK_PROTOCOL
    private_quarantined = False
    allow_public_release = True

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose battery_tdd_check to composable MCP servers."""
        return [
            {
                "name": "battery_tdd_check",
                "description": (
                    "Validate Plan-Gated Classic TDD ledgers, Python AST cyclomatic complexity "
                    "and function length ceilings, and defensive Rust source rules."
                ),
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "ledger": {"type": "array", "items": {"type": "object"}},
                        "python_source": {"type": "string"},
                        "rust_source": {"type": "string"},
                        "diff_text": {"type": "string"},
                        "check_ui": {"type": "boolean"},
                        "max_added_helpers": {"type": "integer", "minimum": 0, "maximum": 50},
                        "max_cyclomatic": {"type": "integer", "minimum": 1, "maximum": 50},
                        "max_function_lines": {"type": "integer", "minimum": 5, "maximum": 300},
                        "require_forbid_unsafe": {"type": "boolean"},
                    },
                    "additionalProperties": False,
                },
                "handler": _handle_mcp_tdd_check,
                "source": PACK_NAME,
            }
        ]

    @hookimpl
    def register_skill_chains(self) -> list[dict[str, Any]]:
        """Expose 3 Classic TDD and polyglot engineering skill chains (2 eloquence-gated, 1 internal)."""
        return [
            {
                "chain_id": "coding-tdd-pr-brief-public",
                "pack": PACK_NAME,
                "modality": "usual",
                "skills": [
                    "battery-coding-tdd",
                    "classic-tdd",
                    "code-review-graph",
                    "rostra-debate",
                    "eloquence-executive-memo",
                ],
                "terminal_skill": "eloquence-executive-memo",
                "eloquence_gate": True,
                "trigger_keywords": ["tdd", "pr-brief", "code-review"],
                "description": (
                    "Deliver a Classic TDD patch with impact graph evidence and a concise "
                    "reviewer-ready PR brief."
                ),
            },
            {
                "chain_id": "coding-rust-python-rfc-public",
                "pack": PACK_NAME,
                "modality": "possible",
                "skills": [
                    "battery-coding-tdd",
                    "rust-systems-craft",
                    "software-architecture-craft",
                    "rostra-debate",
                    "eloquence-academic-editorial",
                ],
                "terminal_skill": "eloquence-academic-editorial",
                "eloquence_gate": True,
                "trigger_keywords": ["rust-python", "c-abi", "kernel-rfc"],
                "description": (
                    "Specify a dual-kernel Rust/Python acceleration boundary vetted by debate "
                    "and technical editorial polish."
                ),
            },
            {
                "chain_id": "coding-refactor-loop-internal",
                "pack": PACK_NAME,
                "modality": "universal",
                "skills": [
                    "battery-coding-tdd",
                    "classic-tdd",
                    "improve-codebase-architecture",
                    "evidence-review",
                ],
                "terminal_skill": "evidence-review",
                "eloquence_gate": False,
                "trigger_keywords": ["refactor", "simplify", "crap-score"],
                "description": (
                    "Internal Red-Green-Refactor loop enforcing AST complexity caps and "
                    "characterization test parity."
                ),
            },
        ]

    @hookimpl
    def register_host_assets(self) -> dict[str, Any]:
        """Register bounded host skill and conditional rule assets (<= 8000 chars each)."""
        return {
            "pack": PACK_NAME,
            "tier": "battery",
            "protocol": PACK_PROTOCOL,
            "skills": ["skills/battery-coding-tdd/SKILL.md"],
            "rules": [
                "rules/battery-coding-tdd.md",
                "rules/defensive-python-and-typing.md",
                "rules/python-refactoring-invariants.md",
            ],
            "agents": [],
            "workflows": [],
            "hooks": [],
            "max_hook_chars": MAX_HOOK_CHARS,
        }

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Register battery-coding-tdd Open Factory Spec production line metadata."""
        return [
            {
                "line_id": "battery-coding-tdd-line",
                "id": "battery-coding-tdd-line",
                "name": "battery-coding-tdd-line",
                "pack": PACK_NAME,
                "tier": "battery",
                "factory_spec": "factory.yaml",
                "ofs_version": "ofs/v1",
                "wire_protocol": PACK_PROTOCOL,
                "stages": list(FACTORY_STAGES),
                "archetype": "harness-battery-public",
                "private_quarantined": False,
                "allow_public_release": True,
            }
        ]
