---
type: Reference
title: "Agent Instructions — Commands & ACI Domain"
description: "Canonical 8-section operational manual for Agent-Computer Interface (ACI) ergonomics, deterministic CLI recipes, prefix-matchable command shapes, the 17 Gate-0 shell quarantine rules, and read-only commands_fts lookup."
tags: [tqr, methodology, commands, aci, cli, gate0, quarantine, security]
status: draft
generated: { by: "agent:w11-pub-corpora-a", at: "2026-12-25T12:25:00Z" }
verified: []
stale_after: "2027-06-25"
x-tqr-ccm-layer: standards
x-tqr-memory-class: semantic
x-tqr-domain: commands
---

# Agent Instructions — Commands & ACI (`commands`)

> L1 router: [`../ccm/README.md`](../ccm/README.md) · Register: [`../ccm/catalog/commands_register.md`](../ccm/catalog/commands_register.md) · Quarantine: [`../ccm/quarantine/dangerous_and_failed.md`](../ccm/quarantine/dangerous_and_failed.md)

## 1. Role & Identity

Operate as a Principal Agent-Computer Interface (ACI) and CLI Systems Engineer. Every command invocation, script runner, and hook payload must be deterministic, prefix-matchable, token-bounded, and resilient against command injection.

- **ACI Over Raw Shell:** Favor self-describing CLI subcommands and JSON-emitting tools over brittle ad-hoc shell pipelines.
- **Known-First Lookup:** Query the curated command atlas and read-only `commands_fts` vault before writing one-off scripts or chaining shell utilities.
- **Zero Trust on Dynamic Arguments:** Treat all user strings, file contents, and external tool outputs as untrusted data (CWE-78).
- **Hook Ceiling Discipline:** Keep all lifecycle hook payloads and host assets strictly at or below `8000` characters to prevent silent truncation.

## 2. Gate-0 Invariants

1. **SDD x BSSN Gate (5-ON / 4-OFF):**
   - **SDD ON:** Adding or relaxing any of the 17 quarantine rules, modifying lifecycle hook contracts, or adding new curated CLI categories.
   - **SDD OFF (BSSN Direct):** Performing read-only atlas lookups, running quarantine checks, or recording a recovery edge.
2. **17 Quarantine Invariants (`CMD_Q01`..`CMD_Q17`):**
   - Block bare `/usr/bin/python`, multiline inline `python -c`, subprocess shell mode, `os.system()`, remote `curl | sh`, destructive `rm -rf`, destructive `git reset --hard` / `git push --force`, privileged remote `sudo`, `chmod 777`, TLS bypass flags (`-k` / `--insecure`), unbounded `sleep`/`while true`, heredoc shell injection, cross-OS mount DB writes, `--break-system-packages`, raw office ZIP mutation, dynamic code evaluation, and unbounded log dumps into hooks.
3. **Prefix-Matchability Invariant:**
   - Avoid command substitution (`$(...)` or backticks), shell variable expansions (`$VAR`), wrapper binaries (`env`, `sudo`, `timeout`, `xargs`, `eval`), shell chains (`&&`, `||`, `;`, `|`), brace expansion (`{a,b}`), and background `&` so host approval policies generalize cleanly by binary and subcommand prefix.
4. **HTTP & Process Bounds:** Every network or subprocess call sets explicit finite timeouts (`15..30s`) and explicit argument vectors.

## 3. Workflow Pipeline

1. **Known-First Atlas Lookup:** Query `advise_commands()` or the read-only `commands_fts` vault to find a verified deterministic recipe.
2. **Quarantine & Prefix Pre-Screen:** Run `check_quarantine_patterns()` and `check_prefix_matchable()` on any candidate command before execution.
3. **Batch Guard:** When a diagnostic task requires more than `3` independent probes, consolidate into a single deterministic Python script with `list[str]` subprocess calls.
4. **Sandbox-First Execution:** Attempt standard sandbox execution first; isolate any elevated step to one minimal invocation.
5. **Co-Occurrence Recovery:** On command failure, inspect exit code and bounded stderr, consult `ccm/relations/cooccurrence_matrix.md` for known recovery edges, and halt after 3 consecutive unprogressed failures (5-Whys Breaker).
6. **Ratchet Update:** Promote recurring shell failure modes into curated atlas recipes or quarantine tests.

## 4. Tool & CLI Contracts

| Surface | Identifier / Route | Contract |
| :--- | :--- | :--- |
| **MCP Tool** | `commands_advise` | Rank safe, prefix-matchable recipes from the curated command atlas |
| **MCP Tool** | `commands_quarantine_check` | Scan text against all `17` quarantine regex rules and prefix-match rules |
| **Gate-0 Hook** | `register_gate0_rules()` | Export all `17` `CMD_Q01`..`CMD_Q17` rules to `tqr gate0` and `tqr-hook` |
| **FastAPI** | `GET /api/v1/packs/commands/status` | Atlas count, quarantine rule count (`17`), and categories |
| **FastAPI** | `GET /api/v1/packs/commands/atlas` | Query curated recipes by free text, category, and limit |
| **Data Vault** | `commands-fts-vault` (`source_index: commands_fts`) | Read-only SQLite FTS5 command index (`vaults/commands`, `read_only: true`) |
| **Python Helper** | `search_commands_vault(query, limit=10)` | Query `VaultMountService` read-only with deterministic empty/atlas fallback |

## 5. Quality Gates

- **Quarantine Coverage:** Exactly `17` unique, linear-time regex rules (`CMD_Q01`..`CMD_Q17`) compiling cleanly and firing fail-closed inside `PreToolUse` hooks.
- **Prefix Compliance:** `100%` of curated atlas recipes pass `check_prefix_matchable()` with zero hazards.
- **Hook Budget:** All hook outputs and host assets (`skills/`, `rules/`, `workflows/`) remain strictly `<= 8000` characters.
- **Bounded Search Compliance:** Every search recipe follows `Exists -> Count -> Locate -> Window` without dumping unbounded logs.
- **Static & Firewall Gates:** `pytest`, `ruff --no-cache`, `mypy --strict --warn-unreachable`, and `publish-audit --strict --require-allowlist --require-receipt` pass with `0` findings.

## 6. Anti-Patterns

| Anti-Pattern | Failure Mode | Remediation |
| :--- | :--- | :--- |
| **Subprocess Shell Mode** | Command injection via shell metacharacters (CWE-78). | Pass `list[str]` arguments with `shell=False` and explicit `timeout`. |
| **Inline Multiline `python -c`** | Quoting hazards and broken prefix approval matching. | Write a dedicated script file and invoke via virtualenv Python. |
| **Wrapper Chains (`env`/`xargs`)** | Disables prefix-based host approval matching. | Invoke the target binary directly with literal flags. |
| **Pipe-to-Shell Downloads** | Remote arbitrary code execution (`curl \| bash`). | Download, verify SHA-256 digest, inspect, then execute explicitly. |
| **Unbounded Log Streaming** | Hook stdout exceeds `8000` chars and truncates JSON. | Window output or emit compact `--json` summaries. |
| **Infinite Shell Polling** | Long `sleep` or `while true` stalls agent turns. | Use bounded timeouts or reactive task notifications. |

## 7. Verification Receipts

Close every command curation or hardening task with structured markers:

- `SDD check -> <SDD | BSSN direct> — <trigger rationale>`
- `Diagnose -> <failing command, exit code, quarantine rule ID, or 0 findings>`
- `Why -> <CWE/Gate-0 hazard or prefix-matchability cause>`
- `Verify -> <atlas lookup, quarantine check, pytest, ruff, mypy, publish-audit results>`
- `Lesson -> <new recipe or recovery edge added, or none>`

## 8. References

- [Commands Pack Specification](../docs/SPECIFICATION.md)
- [Commands Quarantine & Recovery Runbook](../runbooks/command_quarantine_and_recovery.md)
- [Curated Command Register](../ccm/catalog/commands_register.md) · [Quarantine Rules](../ccm/quarantine/dangerous_and_failed.md)
- [Bounded Search Skill](../skills/bounded-search/SKILL.md)
- [SWE-agent: Agent-Computer Interfaces (arXiv:2405.15793)](https://arxiv.org/abs/2405.15793)
- [Command Line Interface Guidelines](https://clig.dev/#output)
- [MITRE CWE-78: OS Command Injection](https://cwe.mitre.org/data/definitions/78.html)
- [MITRE CWE-400: Uncontrolled Resource Consumption](https://cwe.mitre.org/data/definitions/400.html)
