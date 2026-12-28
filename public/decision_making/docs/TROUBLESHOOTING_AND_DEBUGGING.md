# Troubleshooting and Debugging

This playbook resolves common validation, discovery, and HTTP errors in `tqr-domain-decision-making`.

Clear diagnostics save debugging hours, because deterministic validation rejects malformed matrices or graphs immediately rather than producing silent wrong ranks.

## Error Reference

| Symptom | Root Cause | Fix |
| :--- | :--- | :--- |
| `ValueError: undeclared argument` | Attack edge cites an ID absent from `arguments` | Add every attacker and target string to `arguments` |
| `ValueError: Matrix row count` | `len(matrix)` differs from `len(alternatives)` | Supply exactly one numeric row per alternative |
| `ValueError: weight must be positive` | Criterion weight equals `0`, negative, or `NaN` | Set strictly positive finite weights for all criteria |
| `HTTP 422` on `/adjudicate` or `/mcda` | Missing required key or wrong JSON type | Check payload schema in [SPECIFICATION.md](SPECIFICATION.md) |

## Pack Discovery Diagnostics

If `PackRegistry.discover()` skips `decision_making` or logs load errors, check three items:

1. **Manifest Protocol:** Open `pack.toml` and confirm `pack_protocol = "harness-pack/v1"` and `tier = "public"`.
2. **Search Path:** Run `tqr config get paths.packs_search_paths --json` and verify the parent `public/` directory appears in the list.
3. **Self-Contained Plugin:** Confirm `src/tqr_domain_decision_making/plugin.py` runs cleanly with bare Python stdlib:

```bash
python3 examples/01_quickstart_demo.py
```

## Optional FastAPI Router Absence

When `fastapi` lacks installation in a minimal environment, `register_fastapi_routers()` returns an empty list cleanly instead of crashing discovery. Install the `[server]` extra (`pip install -e ".[server]"`) when you want live HTTP routes.

## Hook and Asset Length Failures

If host adapter sync rejects a skill or rule file, measure character counts across `skills/` and `rules/`. Every file must stay at or below `8000` characters (`ccm/README.md` stays at or below `2500` characters).
