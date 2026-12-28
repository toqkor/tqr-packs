---
type: Skill
name: aci-commands-methodology
title: "Aci Commands Methodology"
description: "Pick, guard, and run CLI/MCP/hook commands safely: Known-First FTS5 lookup, 17-rule quarantine, zero shell=True and python -c, HTTP timeout=15..30s with Rule 11 headers, 8000-char hook ceiling, and prefix-matchable invocations."
status: stable
tags: [tqr, skill, commands]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: ["human:maintainer"]
stale_after: "2027-06-28"
---

# ACI & Commands Methodology

Use this skill before running a CLI tool, writing `scratch/*.py` automation, designing an MCP tool schema, editing a hook, or touching the quarantine register. Deep rationale: the domain manual.

## Do NOT trigger when:
- The task is prose or documentation editing with no command to run.
- The task is eval statistics or judge calibration (use [`evals-governance-methodology`](../../../evals_governance/skills/evals-governance-methodology/SKILL.md)).
- You only need to view a file and no shell, script, or tool schema is involved.

## 📐 TQR Concept Contract
```yaml
routing:
  when: [cli-invocation, scratch-script, mcp-schema, hook-edit, quarantine-update, http-fetch]
  reads:
    - ../../methodologies/agent_instructions_commands.md
    - ../../ccm/quarantine/dangerous_and_failed.md
    - ../../ccm/catalog/commands_register.md
  never_load:
    - ../../scripts/mine_sessions.py
  tools: [run_command, read_file, write_file]
  computations: ["tqr gate0 --json", "tqr commands advise --json"]
  artifact: <scope>
  eval_cases: [gp-02, gp-03, gp-04]
```

## JIT Reads
- [`../../methodologies/agent_instructions_commands.md`](../../methodologies/agent_instructions_commands.md) — §2 gate, §3.3 hook ceiling, §3.4 HTTP hardening, §6.1 safe patterns.
- [`../../ccm/quarantine/dangerous_and_failed.md`](../../ccm/quarantine/dangerous_and_failed.md) — 17 quarantine rules.
- [`../../ccm/catalog/commands_register.md`](../../ccm/catalog/commands_register.md) — C01–C10 categories.
- `../../standards/tool_result_envelope.md` — receipt envelope.

## Gate 1 — SDD × BSSN Triage
1. **BSSN (Best Simple System for Now):** existing `tqr` subcommand → existing `domains/commands/scripts/*` → native Python API → `subprocess.run(list[str])` → new CLI. Stop at the first rung that works.
2. **SDD 5-ON:** new CLI subcommand or MCP server, new/relaxed quarantine rule, `hooks.json` change, atlas schema change.
3. **SDD 4-OFF:** single lookup, read-only alias, index rebuild, help-string fix → BSSN direct.
4. **Blast radius:** Tier 1 lookups/`--help` · Tier 2 scoped scripts/rebuilds · Tier 3 network, `BypassSandbox: true`, destructive ops → human confirmation.

## Gate 2 — Known-First & Guard Commands
```bash
tqr commands advise "<task in plain words>" --json
tqr commands search --query "<keyword>" --json
tqr commands check --cmd "<exact command line>" --json
tqr commands quarantine --risk-class @T3 --json
tqr gate0 "<exact command line>" --json
```
Stop on any `@T3` block. Reuse a matched command instead of writing a new script.

## Gate 3 — Hard Rules
| Rule | Requirement |
| :--- | :--- |
| CWE-78 | Never `shell=True`, `os.system`, `os.popen`; pass `list[str]`. |
| Inline code | Never `python -c`; write `scratch/<task>.py`, run via `gemini-env`. |
| CWE-400 | Every HTTP/subprocess call has `timeout=15..30`. |
| Rule 11 | HTTP sends `User-Agent`, `Accept`, `Accept-Language: uk-UA`. |
| Hook ceiling | Hook/tool payloads `<= 8000` chars (`tqr.security.hook_guard`, DOU-62577). |
| Prefix-match | No `$(...)`, `$VAR`, brace expansion, `env`/`xargs`/`eval` wrappers. |
| Batching | `>3` probes → one deterministic script. |
| Sandbox | `BypassSandbox: false` first; elevate one atomic step, same `toolSummary`. |
| Windowing | `<= 200` lines / `<= 46 KB` per read; `--json` when non-TTY. |
| MCP | Strict JSON Schema, `additionalProperties: false`, regex on paths. |

## Gate 4 — Curate & Rebuild
When a new failure pattern appears:
```bash
# 1. add pattern + safe replacement to the quarantine register (ccm/ + quipu/)
# 2. rebuild atlas and FTS index
python3 domains/commands/scripts/build_commands_domain.py
python3 domains/commands/scripts/build_fast_index.py
# 3. verify
bin/tqr commands verify
python3 domains/commands/scripts/benchmark_commands_domain.py
```

## Verification Before "Done"
- [ ] `commands advise` consulted; Known-First hit cited or new script justified.
- [ ] `commands check` / `gate0` clean for every command run.
- [ ] Zero `shell=True` and zero `python -c` in touched files (search them).
- [ ] HTTP calls carry `timeout` and Rule 11 headers.
- [ ] Hook payloads measured `<= 8000` chars.
- [ ] `verified: []` on anything you authored (author != verifier).

## Output Markers
`SDD check ->` · `Diagnose ->` (command, exit code, bounded `[BLOCKER]`) · `Why ->` · `Verify ->` · `Lesson ->` (quarantine/atlas delta).

## Anti-Patterns to Reject
- Inline `python -c` or `shell=True` pipelines.
- HTTP calls with no timeout or bare library User-Agent.
- Hook output that silently exceeds 8000 chars.
- Unwindowed file or log dumps.
- Repeating a failing command 3+ times without the 5-Whys Breaker.
- Building a new CLI when an atlas command already covers the task (BSSN breach).
