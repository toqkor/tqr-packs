# Reference and Troubleshooting (`battery-coding-tdd`)

This document defines the TDD state transitions, AST complexity thresholds, defensive Rust checks, MCP schema, and troubleshooting table for `battery-coding-tdd` (`v2.0.0`).

## Specification and Thresholds

### Classic TDD Ledger Transition Rules

| Phase | Allowed Predecessor | Required Test Outcome |
| :--- | :--- | :--- |
| `plan` | Start or `refactor` / `green` | Planning step; no failing run required |
| `red` | Start, `plan`, `green`, or `refactor` | Must fail (`tests_passed == false` or `exit_code != 0`) |
| `green` | Strictly `red` | Must pass (`tests_passed == true` and `exit_code == 0`) |
| `refactor` | `green` or `refactor` | Must pass (`tests_passed == true` and `exit_code == 0`) |

### Python AST Quality Defaults

| Metric / Rule | Default Ceiling | Violation Code |
| :--- | :---: | :--- |
| Cyclomatic complexity (McCabe) | `<= 10` per function | `AST_HIGH_COMPLEXITY` |
| Function line length | `<= 50` lines | `AST_LONG_FUNCTION` |
| Mutable default arguments (`[]`, `{}`, `set()`) | `0` allowed | `AST_MUTABLE_DEFAULT` |
| Bare exception handler (`except:`) | `0` allowed | `AST_BARE_EXCEPT` |

### Defensive Rust Checks

| Rule Code | Condition |
| :--- | :--- |
| `RUST_MISSING_FORBID_UNSAFE` | Crate root lacks `#![forbid(unsafe_code)]` when `require_forbid_unsafe=True` |
| `RUST_UNSAFE_BLOCK` | Source contains `unsafe {` or `unsafe fn` |
| `RUST_PRODUCTION_PANIC` | Non-test section calls `.unwrap()` or `.expect(` |

## MCP Tool Schema (`battery_tdd_check`)

```json
{
  "type": "object",
  "properties": {
    "ledger": { "type": "array", "items": { "type": "object" } },
    "python_source": { "type": "string" },
    "rust_source": { "type": "string" },
    "max_cyclomatic": { "type": "integer", "minimum": 1, "maximum": 50 },
    "max_function_lines": { "type": "integer", "minimum": 5, "maximum": 300 },
    "require_forbid_unsafe": { "type": "boolean" }
  },
  "additionalProperties": false
}
```

### Configuration Keys

`battery-coding-tdd` reads zero host environment variables and installs zero third-party packages. Declarative package metadata lives in [pack.toml](../pack.toml) and [factory.yaml](../factory.yaml).

## Troubleshooting Matrix

| Symptom | Root Cause | Fix |
| :--- | :--- | :--- |
| `validate_tdd_ledger` rejects a `green` entry | Ledger omitted the preceding failing `red` entry | Record the failing `red` step (`exit_code: 1`, `tests_passed: false`) before `green` |
| `validate_tdd_ledger` reports `completed_cycles: 0` | Ledger ended on `red` without reaching `green` | Implement minimal production code and record the passing `green` verification run |
| `analyze_python_ast_metrics` flags `AST_HIGH_COMPLEXITY` | Single function combines deep branching and loops (`complexity > 10`) | Extract focused pure helper functions and keep each branch flat |
| `analyze_python_ast_metrics` flags `AST_MUTABLE_DEFAULT` | Function signature uses `items: list[str] = []` | Change default to `None` and allocate a fresh list inside the function body |
| `check_rust_defensive_rules` flags `.unwrap()` in unit tests | Test helpers sit above the `#[cfg(test)]` marker | Place unit test modules strictly under `#[cfg(test)] mod tests { ... }` |
