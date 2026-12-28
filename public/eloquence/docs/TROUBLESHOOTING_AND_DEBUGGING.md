# Troubleshooting and Debugging

This playbook fixes common scoring failures, CLI mounting errors, and HTTP 422 responses in `tqr-domain-eloquence`.

Deterministic findings point directly to offending lines, so operators resolve failed documentation gates rapidly instead of guessing why a score dropped.

## Error Reference

| Symptom | Root Cause | Fix |
| :--- | :--- | :--- |
| `passed: false` with `passive_voice_hits > 0` | Auxiliary `be`-verb followed by a past participle | Rewrite with an explicit actor and active verb |
| `ai_slop_hits > 0` or `em_dashes > 0` | Matched one of 21 slop rules or `\u2014` | Strip filler phrases and replace em-dashes with commas |
| `long_sentences_count > 0` | Sentence exceeds 20 (procedural) or 25 (descriptive) words | Split into two concise sentences |
| `HTTP 422` on `/audit` or `/ste100` | Empty `text` string or unknown `mode` | Pass non-empty `text` and `procedural` or `descriptive` |

## CLI Subcommand Missing from `tqr`

If `tqr eloquence --help` reports an unrecognized command, verify three prerequisites:

1. **Discovery Path:** Confirm `paths.packs_search_paths` includes the directory containing `eloquence/pack.toml`.
2. **Zero Load Errors:** Inspect `tqr pack list --json` and verify `eloquence` appears under tier `public`.
3. **Standalone Import Check:** Execute the zero-mutation demo to confirm stdlib integrity:

```bash
python3 examples/01_quickstart_demo.py
```

## Optional FastAPI Extra

When `fastapi` lacks installation, `register_fastapi_routers()` returns an empty list gracefully so CLI and MCP modes still operate without errors. Install `pip install -e ".[server]"` when serving HTTP endpoints.
