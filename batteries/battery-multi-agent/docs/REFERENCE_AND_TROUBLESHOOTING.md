# Reference and Troubleshooting (`battery-multi-agent`)

This document specifies the wave conflict rules, `author != verifier` checks, YAML summary contract format, MCP schema, and troubleshooting table for `battery-multi-agent` (`v2.0.0`).

## Specification Contracts

### Subagent Assignment Schema

```json
{
  "agent": "builder-a",
  "wave": 1,
  "read_set": ["docs/SPECIFICATION.md"],
  "write_set": ["src/module_a/"]
}
```

Tasks sharing the same `wave` value undergo pairwise Bernstein checks (`write_write`, `write_read`, `read_write`). Tasks in different waves execute sequentially, so they do not conflict.

### YAML Summary Contract Format

```yaml
task_id: WAVE-4-SLICE-1
author: agent:builder-a
verifier: agent:qa-verifier
status: pass
files_changed:
  - src/module_a/plugin.py
  - tests/test_module_a.py
```

Required fields default to `("task_id", "author", "verifier", "status", "files_changed")`. Valid `status` values belong strictly to `{"pass", "fail", "blocked", "pending"}`.

## MCP Tool Schema (`battery_multi_agent_check`)

```json
{
  "type": "object",
  "properties": {
    "assignments": { "type": "array", "items": { "type": "object" } },
    "author": { "type": "string" },
    "verifier": { "type": "string" },
    "reviewers": { "type": "array", "items": { "type": "string" } },
    "summary_yaml": { "type": "string" }
  },
  "additionalProperties": false
}
```

### Configuration Keys

`battery-multi-agent` reads zero host environment variables and requires zero third-party packages. Declarative metadata lives in [pack.toml](../pack.toml) and [factory.yaml](../factory.yaml).

## Troubleshooting Matrix

| Symptom | Root Cause | Fix |
| :--- | :--- | :--- |
| `detect_write_set_conflicts` flags `write_read` across two workers | One worker reads a directory another worker writes during the same wave | Move the reader to `wave + 1` or narrow its `read_set` to immutable files |
| `verify_author_verifier_separation` rejects `"Builder-A"` vs `"builder-a"` | Normalization folds case and strips surrounding whitespace | Assign a genuinely independent verifier identity |
| `validate_yaml_summary_contract` reports `missing_field:files_changed` | Summary omitted `files_changed` or used nested map syntax | Provide a YAML block list (`- path/to/file`) or inline list (`[a.py, b.py]`) |
| `validate_yaml_summary_contract` reports `invalid_status` | Summary used an ad-hoc label like `"done"` or `"ok"` | Set `status` to one of `pass`, `fail`, `blocked`, or `pending` |
| `PackRegistry.discover()` ignores `battery-multi-agent` | `packs_search_paths` does not point to the batteries directory | Verify `~/src/tqr/tqr-packs/batteries` appears in `config.toml` |
