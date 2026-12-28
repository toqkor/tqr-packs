# Troubleshooting and Debugging

This playbook fixes common orthography findings, CNL failures, Markov drift errors, and CLI discovery issues in `tqr-domain-linguistics`.

Exact rule IDs and transition deltas show why a check failed immediately, so maintainers fix documentation cleanly rather than guessing.

## Error Reference

| Symptom | Root Cause | Fix |
| :--- | :--- | :--- |
| `ORTHO-004` triggered on prose | Em-dash or curly quote character in input | Replace with plain ASCII hyphen, comma, or straight quote |
| `ORTHO-005` spelling alert | Common technical misspelling detected | Apply the suggested canonical English spelling |
| `ValueError: at least two alphabetic words` | Empty or single-word corpus passed to drift check | Supply multi-word baseline and target passages |
| `drift_detected: true` | Bigram JS divergence reached or exceeded `threshold` | Inspect `top_drifted_transitions` and align terms |
| `HTTP 422` on `/orthography` or `/drift` | Missing required JSON key or invalid threshold | Verify schema in [SPECIFICATION.md](SPECIFICATION.md) |

## `orthography` CLI Command Missing

If `tqr orthography --help` reports an unknown command, inspect three settings:

1. **Search Path:** Check `tqr config get paths.packs_search_paths --json` to confirm the `public/` folder contains `linguistics/pack.toml`.
2. **Discovery Status:** Run `tqr pack list --json` and verify `linguistics` loads with zero errors.
3. **Standalone Check:** Run the bundled demo script to verify pure-stdlib execution:

```bash
python3 examples/01_quickstart_demo.py
```

## Optional FastAPI Extra

When `fastapi` lacks installation, `register_fastapi_routers()` returns an empty list cleanly so CLI and MCP modes still work. Install `pip install -e ".[server]"` when serving HTTP endpoints.
