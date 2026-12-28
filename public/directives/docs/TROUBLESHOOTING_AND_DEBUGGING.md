# Troubleshooting and Debugging

| Symptom | Root Cause | Deterministic Fix |
| :--- | :--- | :--- |
| `decode_frame` returns `valid: false` on a valid word like `PASS` | Missing column-zero `@@` sentinel prefix | Emit `@@PASS target=tests/` so parser separates frames from logs |
| `SCHEMA_ERR` on `sha256` slot | Non-hex characters or fewer than 8 hex digits | Pass lowercase 8..64 hex characters (for example `e3b0c44298fc`) |
| `PATH` validation rejects slot value | Control characters or `..` traversal segments | Normalize paths relative to repository root before encoding |
| `verify_dialogue` emits `transition_warnings` | Reply token outside declared `DirectiveSpec.replies` | Inspect valid reply tokens with `tqr directives lookup --query <TOKEN>` |
| `render_prompt_reference` truncates categories | Requested `max_chars` smaller than full category table | Pass `categories=[...]` or raise `max_chars` up to `8000` |
| FastAPI endpoints absent in bare `python3 -S` | Optional `fastapi` extra not installed | Install `fastapi` and `httpx` or invoke pure-stdlib Python/CLI APIs |
