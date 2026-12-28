---
type: Skill
name: commands-curator
title: "Commands Curator"
description: "Empirical CLI, script, and MCP command curation skill. Routes agents to verified commands, prevents all 17 Gate-0/runtime quarantine patterns, leverages co-occurrence recovery edges, and refreshes session_mining_stats.json."
status: draft
tags: [tqr, skill, commands]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Commands Curator (`commands-curator`)

Empirical command-governance skill backed by `586` mined sessions (`43,132` atomic commands, `3,083` unique canonical forms, `17` quarantine patterns, `88,374` co-occurrence pairs).

## 1. JIT Routing Sequence

1. **Fast Known-First Lookup (`< 2 ms`):** Run `tqr commands advise "<task>"` or `tqr commands search "<query>"` (backed by seal-keyed `commands_fts.db`) before writing `scratch/*.py` or ad-hoc CLI chains.
2. **Domain Entry:** Read [`../../domains/commands/ccm/README.md`](../../ccm/README.md) (`< 85` lines).
3. **Command Lookup:** Check [`../../domains/commands/ccm/catalog/commands_register.md`](../../ccm/catalog/commands_register.md) before inventing CLI flags or scripts (`C01`–`C10`).
4. **Quarantine Pre-Flight:** Screen planned shell commands against [`../../domains/commands/ccm/quarantine/dangerous_and_failed.md`](../../ccm/quarantine/dangerous_and_failed.md).
5. **Chain & Recovery Routing:** Consult [`../../domains/commands/ccm/relations/cooccurrence_matrix.md`](../../ccm/relations/cooccurrence_matrix.md) for high-PMI friends and failure recovery paths.
6. **Stack Audit:** Verify plugins, skills, 8k hooks, `oss/` CLIs, `prototypes/` Track-3 CLIs (`tqr prototypes advise`), and MCPs in [`../../domains/commands/ccm/ecosystem/mandatory_stack.md`](../../ccm/ecosystem/mandatory_stack.md).

## 2. Fast Lookup Engine & 4-Layer Known-First Lifecycle

- **Seal-Keyed FTS5 Index (`commands_fts.db`):** SQLite FTS5 index over `commands_atlas.quipu`, `qloom/weaves/`, and `commands_register.md` delivering `< 2 ms` lookups for `tqr commands advise` and `tqr commands search`. Index rebuilds trigger strictly when source seal hashes change.
- **Layer 1 — `PreInvocation`:** Matches prompt intent against `commands_fts.db` and injects a compact Known-First card (verified scripts, `tqr` CLIs, weaves, and Gate-0 guards) prior to tool planning.
- **Layer 2 — `PreToolUse` (`write_file`):** Inspects `scratch/*.py` creation intents via `commands_fts.db` so agents reuse existing `scripts/` or CLI commands instead of duplicating tooling.
- **Layer 3 — `PreToolUse` (`invoke_subagent`):** Attaches domain-relevant `tqr commands advise` entries and quarantine warnings directly to delegated subagent payloads.
- **Layer 4 — `PostToolUse` (recovery):** On command failure or Gate-0 block, queries `commands_fts.db` and co-occurrence PMI edges to return verified recovery commands.

## 3. Pre-Flight Command Hygiene Gates

- **Never inline Python (`INLINE_PYTHON_MULTILINE_GATE0`, 6,038 hits):** Write `scratch/&lt;script>.py` via `write_file` and execute `python3 scratch/&lt;script>.py` with `BypassSandbox: true`.
- **Never bare `/usr/bin/python3` (`BARE_USR_BIN_PYTHON`, 227 hits):** Always use `gemini-env-python`.
- **Stage-0 Path & Storage Guard (`MISSING_FILE_OR_BAD_PATH`, 1,097 hits; `MNT_C_DISK_EXHAUSTION`, 1,385 hits):** Verify paths before invocation; stage heavy artifacts under WSL `~/...`, never `/mnt/c`.
- **Zero `shell=True` & Heredocs (`SHELL_TRUE_OR_HEREDOC_INJECTION`, 631 hits):** Use `subprocess.run(list_of_args, shell=False, input=...)`.
- **Portal & HTTP Discipline (`HTTP_403_MISSING_UA_HEADERS`, 255 hits; `PORTAL_WIKI_PREFIX_404`, 97 hits):** Pass realistic browser `User-Agent` + `Accept-Language: uk-UA`, `timeout=15..30`, and route `example.org` at `/<Title>` (never `/wiki/<Title>`).
- **Safe VCS (`DESTRUCTIVE_GIT_RESET`, 48 hits):** Prefer `git status && git diff` or `git stash push` over `git reset --hard`.

## 4. Refreshing Empirical Telemetry

When new sessions or `src/domain/scripts` accumulate, re-run the deterministic miner and verify OKF/L0 compliance:

```bash
python3 scripts/mine_sessions.py
python3 -m pytest -q
python3 .agent-pack/hooks/l0_budget.py
```

## 5. Curation Invariants

- Preserve Gate 0 Rule 9 **Dual Ledgers** without truncation (`...`, `etc.`).
- Keep `ccm/README.md` under `85` lines and `< 3,400` bytes; keep `SKILL.md` `<= 220` lines and `< 12 KB`.
- Scrub all PII, bot accounts, passwords (`-p[REDACTED_PASSWORD]`), and tokens before writing stats or examples.
- Follow domain Orthography 2026 (`domain`) for domain ledger descriptions.

## domain Prototypes Arsenal Bindings

- **CLI/Skill Mesh:** `#53 mycelium-desirepath-gestalt-graph`, `#60 spotcom-tacit-skill-marketplace`, `#58 neural-intent-dere-codec`, `#33 thermo-wavelet-chronos-cache`
- **Quipu/Qloom:** `domains/commands/qloom/weaves/09_domain_prototypes_arsenal.qloom` (`63` prototypes registered).
