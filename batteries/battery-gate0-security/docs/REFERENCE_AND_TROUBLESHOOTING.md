# Reference and Troubleshooting (`battery-gate0-security`)

This document specifies the Gate-0 regex rule catalog, AST invariants, MCP input schema, and troubleshooting table for `battery-gate0-security` (`v2.0.0`).

## Specification and Rule Catalog

### Declarative `register_gate0_rules()` Entries

Every rule dictionary conforms strictly to `tqr.protocols.gate0._apply_extra_rule()` with four string keys (`rule_id`, `pattern`, `message`, `severity`) and linear-time regex syntax:

| Rule ID | Severity | Hazard Detected |
| :--- | :---: | :--- |
| `G0_BAT_HOOK_LINE_OVERFLOW` | `HIGH` | Single hook line exceeding `8000` characters |
| `G0_BAT_UNSAFE_EVAL` | `CRITICAL` | Dynamic expression evaluation builtin invocation |
| `G0_BAT_UNSAFE_EXEC` | `CRITICAL` | Dynamic statement execution builtin invocation |
| `G0_BAT_UNSAFE_PICKLE` | `HIGH` | Unsafe binary deserialization via standard pickle loader |
| `G0_BAT_YAML_UNSAFE_LOAD` | `HIGH` | Unsafe YAML loader invocation |
| `G0_BAT_SHELL_TRUE` | `HIGH` | Shell-mode subprocess flag enabled in source text |

### Python AST Invariants (`audit_python_ast`)

| Rule ID | Severity | AST Condition |
| :--- | :---: | :--- |
| `G0_AST_DYNAMIC_EXEC` | `CRITICAL` | Direct call to restricted dynamic evaluation or import builtins |
| `G0_AST_SHELL_FLAG` | `HIGH` | Keyword argument `shell` bound to constant `True` |
| `G0_AST_BARE_EXCEPT` | `MEDIUM` | Unqualified `except:` handler swallowing system exits |

## MCP Tool Schema (`battery_gate0_audit`)

```json
{
  "type": "object",
  "required": ["text"],
  "properties": {
    "text": { "type": "string" },
    "mode": { "type": "string", "enum": ["auto", "text", "python"] },
    "max_chars": { "type": "integer", "minimum": 1, "maximum": 8000 }
  },
  "additionalProperties": false
}
```

### Configuration Keys

`battery-gate0-security` uses zero environment variables and zero external packages. Its manifest lives in [pack.toml](../pack.toml), and its Open Factory Spec lives in [factory.yaml](../factory.yaml).

## Troubleshooting Matrix

| Symptom | Root Cause | Fix |
| :--- | :--- | :--- |
| `tqr-hook` blocks a valid payload with `G0_BAT_HOOK_LINE_OVERFLOW` | Serialized hook JSON exceeds `8000` characters | Truncate verbose context fields via `enforce_hook_budget()` before emitting |
| `audit_python_ast` skips AST checks in `auto` mode | Input text contains plain prose rather than valid Python syntax | Pass `mode="python"` when scanning Python modules to surface syntax errors explicitly |
| `check_hook_budget` raises `ValueError` | Caller supplied `max_chars <= 0` or `max_chars > 8000` | Pass an integer between `1` and `8000` inclusive |
| `PackRegistry.discover()` shows `0` dynamic rules | `packs_search_paths` does not include `~/src/tqr/tqr-packs/batteries` | Add the batteries path in `config.toml` and verify via `tqr pack list` |
| Bare `except:` flags legacy cleanup code | Handler catches `BaseException` silently | Narrow the handler to explicit exception classes such as `(OSError, ValueError)` |
