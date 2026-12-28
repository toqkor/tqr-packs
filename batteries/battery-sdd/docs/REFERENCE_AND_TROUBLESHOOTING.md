# Reference and Troubleshooting (`battery-sdd`)

This document defines the exact contracts, configuration parameters, MCP schemas, and troubleshooting steps for `battery-sdd` (`v2.0.0`).

## Specification and Grammar Contracts

### ISO-29148 EARS Pattern Grammar

Every requirement sentence must state a clear subject and a mandatory `SHALL` clause. The validator classifies valid sentences into six deterministic categories:

| Pattern | Canonical Syntax | Example |
| :--- | :--- | :--- |
| `ubiquitous` | `THE <system> SHALL <response>.` | `THE SYSTEM SHALL reject empty manifests.` |
| `event_driven` | `WHEN <trigger>, THE <system> SHALL <response>.` | `WHEN a pack loads, THE SYSTEM SHALL verify pack.toml.` |
| `state_driven` | `WHILE <state>, THE <system> SHALL <response>.` | `WHILE dry_run holds, THE SYSTEM SHALL skip disk writes.` |
| `optional_feature` | `WHERE <feature>, THE <system> SHALL <response>.` | `WHERE Rust loads, THE SYSTEM SHALL run native hashing.` |
| `unwanted_behavior` | `IF <condition>, THEN THE <system> SHALL <response>.` | `IF validation fails, THEN THE SYSTEM SHALL exit nonzero.` |
| `complex` | `WHILE/WHERE <context>, WHEN/IF <event>, THE <system> SHALL <response>.` | `WHILE offline, WHEN audit runs, THE SYSTEM SHALL scan local files.` |

### 5-ON / 4-OFF SDD Gate Matrix

| Gate Class | Recognized Flags | Decision |
| :--- | :--- | :--- |
| **5-ON (Mandatory SDD)** | `new_feature`, `public_api_change`, `schema_migration`, `security_boundary`, `multi_file_refactor` | `sdd_required = true`, `mode = "spec_required"` |
| **4-OFF (Fast-Track)** | `typo_only`, `comment_only`, `format_only`, `single_line_log` | `sdd_required = false`, `mode = "fast_track"` when zero 5-ON triggers match |
| **Unknown / Empty** | No flags or unrecognized flags | Fail-safe default `sdd_required = true`, `mode = "spec_required"` |

## MCP Tool Schema (`battery_sdd_validate_ears`)

```json
{
  "type": "object",
  "properties": {
    "text": { "type": "string" },
    "criteria": { "type": "array", "items": { "type": "string" } },
    "change_profile": { "type": "object" },
    "template": { "type": "string", "enum": ["spec", "plan", "tasks"] },
    "title": { "type": "string" }
  },
  "additionalProperties": false
}
```

### Configuration Keys

`battery-sdd` reads no host environment variables and stores zero mutable state on disk. All metadata lives declaratively inside [pack.toml](../pack.toml) and [factory.yaml](../factory.yaml).

## Troubleshooting Matrix

| Symptom | Root Cause | Fix |
| :--- | :--- | :--- |
| `validate_ears_criterion` reports `missing_shall_clause` | Requirement uses `should`, `may`, `must`, or omits `THE <system> SHALL` | Rewrite the sentence with an explicit `THE SYSTEM SHALL <action>` clause |
| `evaluate_sdd_gate` returns `sdd_required: true` on a typo edit | One or more 5-ON flags also hold `true`, or no 4-OFF flag appears | Pass explicit 4-OFF flags (`{"typo_only": true}`) with all 5-ON flags false |
| `PackRegistry.discover()` skips `battery-sdd` | `packs_search_paths` omits `~/src/tqr/tqr-packs/batteries` | Verify `config.toml` includes the batteries directory and run `tqr pack list` |
| `render_sdd_template` raises `ValueError` | Caller passed a template name outside `spec`, `plan`, or `tasks` | Pass `"spec"`, `"plan"`, or `"tasks"` explicitly |
| Asset budget test fails `> 8000` chars | Local edits expanded `skills/battery-sdd/SKILL.md` or `rules/battery-sdd.md` | Trim verbose sections and verify character length stays at or below `8000` |
