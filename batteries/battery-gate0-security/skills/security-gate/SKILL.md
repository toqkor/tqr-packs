---
type: Skill
name: security-gate
title: "Security Gate"
description: "Profile-aware Defense-in-Depth pre-flight security scanner (`tqr security-gate`) enforcing 29 universal AppSec/DevSecOps/Agentic invariants on any folder or 36 invariants on domain workspaces."
status: draft
tags: [tqr, skill, battery-gate0-security]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# TQR Generic Defense-in-Depth Security Gate (`security-gate`) v3.0

Powered by the `tqr` package (`tqr.security.did_scanner` and built-in battery `security-gate`), this skill runs **Defense-in-Depth v3.0** across **any project folder, repository, or file** — automatically selecting the `generic` (**29 universal invariants**) or `domain` (**36 invariants**) profile via `detect_project_profile()`.

---

## Profile Scopes (`INVARIANT_REGISTRY`)

| Profile | Invariants | Scope Covered |
| :--- | :--- | :--- |
| **`generic`** | **29** (`INV-01`, `03`–`08`, `10`–`31`) | Any Python, JS/TS, PHP, Shell, Docker, CI/CD, or MCP codebase (`CWE-78/79/89/94/208/295/327/377/400/502/611/918/1333`, Gate 0 Rules 7/11/12/13/18/21, OWASP A01–A10 & LLM01/06) |
| **`domain`** / **`all`** | **36** (+ `INV-02`, `09`, `32`–`36`) | Adds domain/MediaWiki editorial guards (no `/wiki/` subpaths, raw template `&`, static single-frame `.webp`, `LocalSettings.php` isolation, MySQL `\n` unescape, NS0 template/category isolation, hyphenation/bolding) |
| **`auto`** *(default)* | `29` or `36` | Resolves to `"domain"` when domain/MediaWiki markers exist; `"generic"` everywhere else |

---

## CLI, Battery, MCP & SDK Invocation

### CLI (`tqr security-gate` / alias `tqr secgate`)
```bash
python3 -m tqr security-gate --all /path/to/any/project
python3 -m tqr secgate /path/to/repo --profile generic --strict-medium --json
python3 -m tqr security-gate . --skip INV-21,INV-29 --exclude-dir legacy --receipt logs/sec.jsonl
```

- `--all` discovers nested child webroots (`public`, `public_html`, `htdocs`, `webroot`) for Rule 18 `.env`/`.bak`/`.git`/`AGENTS.md` checks (`INV-11`) without double-scanning code.
- Place project exclusions in `<root>/.secgateignore` (one directory/filename per line; `#` comments allowed).
- Inline suppression: `# security-gate: ignore` or `# noqa: <INV-XX|RULE_ID>`, or `# security-gate: ignore-file` in the top 5 lines.

### Built-In Battery, MCP Tool & Python SDK
```bash
python3 -m tqr battery run security-gate --params '{"target": "/path/to/project", "discover_all": true}' --json
```

```python
from tqr.sdk import TQRClient
from tqr.security import DefenseInDepthScanner

client = TQRClient()
result = client.gate0.scan_path("/path/to/project", profile="auto", discover_all=True)

scanner = DefenseInDepthScanner(profile="generic")
scanner.scan_path(Path("/path/to/project"), auto_detect_webroots=True)
```

MCP tool: `tqr_security_gate` (`target`, `profile`, `discover_all`, `strict_medium`, `skip_invariants`, `exclude_dirs`, `fix`, `webroot_mode`).

- Detailed 36-invariant guide: `security-gate` 36-invariant specification (`tqr gate0 --json`)
