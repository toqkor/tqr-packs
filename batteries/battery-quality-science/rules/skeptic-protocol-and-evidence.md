---
type: Rule
title: "Skeptic Protocol and Empirical Proof-Before-Completion Rule"
description: "Prohibit unverified completion claims and require reproducible command output, test counts, and sensor logs before marking work done."
trigger: model_decision
globs: "**/tests/**/*.py, **/evals/**, **/reports/**/*.md"
status: draft
tags: [rule, battery, quality, skeptic, evidence]
generated: { by: "agent:w12-agents-skills-mcp", at: "2026-12-25T13:00:00Z" }
verified: []
stale_after: "2027-06-25"
---

# Rule: Skeptic Protocol and Empirical Proof-Before-Completion Rule (`battery-quality-science`)

Prohibit unverified completion claims and require reproducible command output, test counts, and sensor logs before marking work done.

1. **Never Claim Success Without Fresh Output:** Re-run target test, lint, typecheck, and audit commands after the final edit before reporting completion.
2. **Record Exact Metric Counts:** Report concrete pass/fail tallies, file counts, and verified invariants rather than vague assurances.
3. **Separate Author and Verifier Roles:** Require independent verification against specifications and holdout checks on release-critical deliverables.
4. **Trigger 5-Whys Breaker After Three Failures:** Stop blind retries after 3 consecutive failures, diagnose root cause, and pivot cleanly.
5. **Verify Every Written File Synchronously Before Turn Exit:** After creating or editing any JSON, Python, or Markdown file (including orchestration plans and report artifacts), run a synchronous zero-exit validation command (`json.tool`, `py_compile`, or `tqr gate0 --json`) in the foreground before ending the turn.
