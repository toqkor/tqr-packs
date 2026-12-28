---
name: verbwire-stdio
description: "Wrap CLI stdout/stderr streams into typed @@TOKEN control frames with content-addressed SHA-256 SPILL and lossless SLICE retrieval."
---

# Skill: VerbWire Typed Stdio Wrapper (`verbwire-stdio`)

Use `tqr_domain_directives.verbwire` when verbose test, lint, or build logs threaten to fill an agent's context window.

VerbWire separates verdict delivery from raw log inspection in time: at command completion it emits 1-2 typed `@@TOKEN key=val` frames (`@@PASS`/`@@FAIL` plus `@@SPILL sha256=... lines=...`), while storing the exact ANSI-stripped stream atomically in a SHA-256 content-addressed store (CAS) for lossless on-demand `@@SLICE` queries.

## Quick Execution

```bash
tqr directives verbwire-run --json -- pytest -q tests/
tqr directives verbwire-slice --cas-dir /tmp/vw-cas --sha256 <sha12> --start 1 --end 30 --json
```

## MCP Tool (`directives_verbwire`)

- `directives_verbwire(action="run", argv=["python3", "--version"])`
- `directives_verbwire(action="spill", text="...", target="pytest", exit_code=1)`
- `directives_verbwire(action="slice", sha256="<sha12>", start=1, end=30)`
- `directives_verbwire(action="status")`

## Safety Invariants

1. Always pass explicit `argv: list[str]` arrays with `shell=False` and `stdin=DEVNULL`.
2. Block `sh -c`, `bash -c`, `eval`, control bytes (`\x00-\x1f`), and destructive root deletes fail-closed via `screen_verbwire_argv`.
3. Validate `sha256` prefixes strictly against `^[0-9a-f]{8,64}$` before CAS lookups.
