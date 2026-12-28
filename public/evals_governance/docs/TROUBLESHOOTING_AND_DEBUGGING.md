# Troubleshooting and Debugging

This playbook fixes common integrity failures, drift errors, actor separation blocks, and HTTP 422 issues in `tqr-domain-evals-governance`.

Explicit validation errors halt bad releases early, because silent evaluation corruption causes expensive production regressions.

## Error Reference

| Symptom | Root Cause | Fix |
| :--- | :--- | :--- |
| `tampered: true` on holdout verify | Case ordering or field value changed after sealing | Restore immutable holdout artifact or re-seal with approval |
| `author_verifier_separated: false` | `author_id` matches `verifier_id` case-insensitively | Assign an independent verifier actor before re-running |
| `goodhart_gaming_detected: true` | `proxy_score - holdout_score` exceeds `max_divergence` | Audit proxy rubric for shortcut overfitting |
| `ValueError: baseline_std must be strictly positive` | Zero or negative standard deviation supplied | Compute positive non-zero baseline variance |
| `HTTP 422` on `/verify` or `/canary` | Missing required fields or non-numeric score | Validate payload against [SPECIFICATION.md](SPECIFICATION.md) |

## Pack Discovery Diagnostics

If `PackRegistry.discover()` skips `evals_governance`, inspect three checks:

1. **Manifest Integrity:** Verify `pack.toml` declares `pack_protocol = "harness-pack/v1"` and `tier = "public"`.
2. **Search Path:** Check `tqr config get paths.packs_search_paths --json` to confirm the `public/` folder exists in search paths.
3. **Standalone Runtime Check:** Run the bundled quickstart demo to verify zero missing stdlib imports:

```bash
python3 examples/01_quickstart_demo.py
```

## Optional FastAPI Dependency

When `fastapi` lacks installation in bare environments, `register_fastapi_routers()` returns an empty list gracefully so MCP and Python APIs continue operating cleanly. Install `pip install -e ".[server]"` when serving HTTP endpoints.
