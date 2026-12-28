---
type: Skill
name: evals-governance-methodology
title: "Evals Governance Methodology"
description: "Design, run, or audit AI agent evals: sealed harnesses, n>=5 trials with pass@k/pass^k, CompletionFn pipelines, calibrated LLM-as-a-Judge, Agent Canary isolation, CI eval gates, and EU AI Act / NIST AI RMF evidence."
status: stable
tags: [tqr, skill, evals-governance]
generated: { by: "agent:tqr-pack-curator", at: "2026-12-25T22:30:00Z" }
verified: ["human:maintainer"]
stale_after: "2027-06-28"
---

# Evals & Governance Methodology

Use this skill to design, run, or audit agent evaluations, judge pipelines, Agent Canary sandboxes, and audit trails. Full rationale lives in the domain manual; this card holds commands and gates.

## Do NOT trigger when:
- The task is ordinary unit-test debugging with no eval suite or release threshold (use the `coding` manual).
- The task is prompt or copy wording with no measurable pass criterion.
- The task only edits OKF frontmatter or catalog entries (use `okf` manual`).

## 📐 TQR Concept Contract
```yaml
routing:
  when: [eval-suite-design, judge-calibration, release-gate, governance-audit, agent-canary]
  reads:
    - ../../methodologies/agent_instructions_evals_governance.md
    - ../../ccm/standards/agent_eval_ci_gate.md
    - ../../ccm/standards/overview.md
  never_load:
    - tests/fixtures/
  tools: [read_file, write_file, run_command]
  computations: ["tqr evals status --json", "pytest -p no:cacheprovider -q"]
  artifact: <scope>
  eval_cases: [gp-02, gp-03, gp-06]
```

## JIT Reads
- [`../../methodologies/agent_instructions_evals_governance.md`](../../methodologies/agent_instructions_evals_governance.md) — §2 gate, §4 workflow, §6 output contract.
- `../../ccm/standards/agent_eval_ci_gate.md` — 6-part rubric, `kappa` floors, 20–50 task CI gate.
- [`../../ccm/standards/overview.md`](../../ccm/standards/overview.md) · [`../../ccm/workflows/README.md`](../../ccm/workflows/README.md)

## Gate 1 — SDD × BSSN Triage
1. **BSSN (Best Simple System for Now):** pick the simplest grader that decides the criterion. Deterministic check first; a model judge only when no code check can express it.
2. **SDD 5-ON:** new suite, change to `rules/` / `SKILL.md` / `hooks.json`, new judge rubric, threshold change, unclear pass criterion → `spec.md` + `plan.md` + `tasks.md` in `artifacts/<scope>/`.
3. **SDD 4-OFF:** one new regression case, re-run, read-only error analysis, label typo → BSSN direct.
4. **Blast radius** (`okf/standards/blast_radius.md`): Tier 1 read-only analysis · Tier 2 scoped suite edits · Tier 3 untrusted trajectories → Agent Canary + human confirmation.
5. **One-Way Doors:** lowering a `pass^k` floor, unsealing graders, disabling a canary → `WAITING_HUMAN`.

## Gate 2 — Execution Commands
Run via `tqr` CLI or MCP (`evals_audit`, `evals_canary_check`); never `python -c`, never `shell=True`.

```bash
tqr evals status --json
tqr evals rubric --author author-a --verifier verifier-b --proxy 0.90 --holdout 0.88 --json
tqr evals canary --metric pass_hat_k --mean 0.85 --std 0.03 --observed 0.84 --json
```
# State-verified mini terminal bench
bin/tqr bench
# OKF/CCM conformance (exit 0 clean, 1 warn, 2 block)
python3 harness/lint/okf_ccm_lint.py --root domains/evals_governance --strict
```

## Gate 3 — Mandatory Workflow
1. **Seal:** hidden tests, references, and graders outside the agent container; grade the post-run squash.
2. **Trials:** `n >= 5` per task; record seed/temperature; keep full transcripts.
3. **Layered grading:** L1 code → L2 calibrated judge (`kappa >= 0.60` standard, `>= 0.80` high-risk) → L3 human for disputes.
4. **Statistics:** `pass@k` and `pass^k` with Wilson or bootstrap intervals.
5. **Diagnose:** read raw failing transcripts, label axial modes, fix the top mode first.
6. **Ratchet:** every new production bug becomes a permanent regression case.
7. **Evidence:** Article 12/19 fields (model ID, input fingerprint, tool calls, guardrail verdicts, human overrides) in append-only storage `>= 6` months.

## Gate 4 — Verification Before "Done"
- [ ] `audit_eval_governance.py --json` exits 0 with `"status": "PASS"`.
- [ ] `okf_ccm_lint.py --strict` exits 0 for every touched file.
- [ ] Report shows `n`, `pass@k`, `pass^k`, intervals, `kappa` (or `N/A — deterministic only`).
- [ ] Dual ledger: grouped failure counts + full per-task verdict table.
- [ ] `verified: []` on anything you authored (author != verifier).
- [ ] PII, keys, bot accounts masked `[REDACTED_*]`.

## Output Markers
`SDD check ->` · `Diagnose ->` · `Why ->` · `Verify ->` · `Lesson ->` · release verdict `PASS | CONDITIONAL_PASS | BLOCKED`.

## Anti-Patterns to Reject
- `1/1` runs or public benchmark scores (MMLU) cited as production readiness.
- Graders mounted inside the agent's writable workspace.
- Uncalibrated judges; truncated tool-call audit trails.
- A generic eval framework built before a single real failing case exists (BSSN breach).
- Self-verifying your own rubric or grader.
- Unredacted PII or credentials in telemetry.
