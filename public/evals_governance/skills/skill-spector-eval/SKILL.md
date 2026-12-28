---
type: Skill
name: skill-spector-eval
title: "Skill Spector Eval"
description: "Run Stemma/trigger_tree config-drift checks, Skill-Creator paired A/B & trigger evaluations (SWE-Skills-Bench), Snyk/NVIDIA SkillSpector security scans, real invoice cost benchmarks, SQLite compaction snapshots, anti-amnesia memory, and NCM coarse-to-fine refinement."
status: draft
tags: [tqr, skill, evals-governance]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Skill: Config-Drift, Skill-Creator Evals, SkillSpector, Invoice & NCM (`skill-spector-eval`)

Prevents bloated/malicious skills, stale `AGENTS.md` instructions, post-compaction amnesia, vanity token-counter traps, and forward-only constraint errors.

## Core Workflows

1. **Stemma Config-Drift & `trigger_tree` (`ConfigDriftChecker`):** Verify `AGENTS.md` stays `<= 200` lines, contains zero deleted file paths, links `docs/*.md` cleanly, and keeps ADRs complete (`Status`, `Decision`, `Reasons`, `Rejected alternative`).
2. **Paired Skill Evals & `SkillSpector` (`SkillEvalRunner`, `inspect_skill_spector`):**
   - Scan any external skill with `inspect_skill_spector` before installation (blocks prompt injection, `.env`/`~/.ssh` exfiltration, and `settings.json` tampering).
   - Scaffold `evals/evals.json` + `evals/eval_set.json` and grade `with_skill` vs `without_skill` (`EFFECTIVE | REDUNDANT | HARMFUL`).
3. **Invoice Cost Benchmark & Anti-Amnesia Memory (`tqr.harness.invoice_and_memory`):**
   - Compare provider-billed tokens (`InvoiceCostBenchmark.evaluate_paired_ab`) across $\ge 3$ real tasks and $\ge 2$ runs per arm rather than `bytes / 4` stdout counters.
   - Persist intra-session edits/decisions in `CompactionStateStore` (local SQLite) and supersede corrected cross-session facts via `VersionedMemoryIndex.supersede()`.
4. **NCM & Hybrid Reasoning (`tqr.harness.ncm_hybrid`):** Use `NCMIterativeRefiner` for coupled global constraints and `HybridReasoningController` (`[STATE_READOUT_TRANSLATION]`) for compact state deductions.

```python
from tqr import (
    CompactionStateStore,
    ConfigDriftChecker,
    InvoiceCostBenchmark,
    NCMIterativeRefiner,
    SkillEvalRunner,
    TQRClient,
    VersionedMemoryIndex,
    inspect_skill_spector,
)

drift = TQRClient().harness.audit_drift(".")
scan = TQRClient().harness.scan_skill_spector("skills/transportive-ai/SKILL.md")
```

```bash
tqr harness drift .
tqr harness spector skills/transportive-ai/SKILL.md
tqr battery run skill-spector-eval
```

## Gotchas
-SWE-Skills-Bench showed 39/49 popular skills made zero pass-rate difference and 3/49 *lowered* pass rates by teaching stale APIs: delete `REDUNDANT` or `HARMFUL` skills.
- Never save unverified agent guesses into permanent `MEMORY.md` (`verified=False` must be rejected to prevent Session-3 amnesia).

## TQR Package Integration
Always use `tqr` (`from tqr import TQRClient, ConfigDriftChecker, SkillEvalRunner, inspect_skill_spector`), MCP tool `tqr_skill_eval`, and `tqr battery run skill-spector-eval`.
