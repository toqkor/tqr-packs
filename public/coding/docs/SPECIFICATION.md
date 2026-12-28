# Normative Specification

This specification defines the CRAP risk formula, Python and Rust AST metrics, refactoring safety invariants, and `harness-pack/v1` hook contracts for `tqr-domain-coding`.

## 1. Cyclomatic Complexity and CRAP Formula

`compute_crap_score(complexity, coverage)` computes the exact Change Risk Anti-Patterns metric:

```text
CRAP(m) = comp(m)^2 * (1 - cov(m))^3 + comp(m)
```

- `comp(m)` clamps at `>= 1` and counts `1` plus each control-flow branch (`if`, `for`, `while`, `except`, `with`, ternary `if`, comprehension guards, `match` cases, and boolean operator extra branches).
- `cov(m)` clamps to `[0.0, 1.0]` and defaults to `0.0` when omitted.

### Risk Band Classification

| Band | CRAP Score Range | Action |
| :--- | :--- | :--- |
| `LOW` | `<= 5.0` | Ready for merge |
| `MODERATE` | `5.01 .. 15.0` | Acceptable with unit tests |
| `HIGH` | `15.01 .. 30.0` | Add tests or extract pure helpers |
| `CRITICAL` | `> 30.0` | Split branching logic before release |

## 2. Defensive Smell Codes

- **Python (`analyze_python_source`):** Flags `MUTABLE_DEFAULT_ARG`, `MISSING_RETURN_ANNOTATION`, `BARE_EXCEPT`, `HIGH_COMPLEXITY` (`> 10`), and `LONG_FUNCTION` (`> 60` lines).
- **Rust (`analyze_rust_source`):** Reports `forbid_unsafe_code` header presence and flags `UNSAFE_BLOCK`, `UNWRAP_OR_EXPECT`, and `HIGH_COMPLEXITY` (`> 10`).

## 3. Refactoring Safety Contract

`check_refactoring_safety(before_source, after_source)` parses both versions with Python's `ast` module and enforces three gates:

1. Zero removed public top-level functions (`not name.startswith("_")`).
2. Zero altered parameter lists on preserved public functions.
3. Non-increasing maximum cyclomatic complexity (`complexity_delta <= 0`).

## 4. `HarnessPackSpec` Hook Contracts

`CodingPackPlugin` implements eight `@hookimpl` hooks:

- `register_cli_commands(subparsers)` -> attaches `cs-lexicon` (`lookup`, `list`, `--json`) and returns `["cs-lexicon"]`
- `register_mcp_tools()` -> `[coding_cs_lexicon, coding_ast_metrics]`
- `register_fastapi_routers()` -> `[("coding", router)]` exposing `GET /status`, `POST /diagnostics`, and `GET /lexicon`
- `register_workbench_views()` -> `id = "pack-coding"`, `route = "#view=pack-coding"`, `endpoint = "/api/v1/packs/coding/status"`
- `register_palace_wings()` -> `id = "coding"`, `tunnels = ["commands", "quality"]`
- `register_host_assets()`, `register_factory_lines()`, and `register_workflows()`
