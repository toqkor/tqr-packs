---
type: Skill
title: Evals Governance Domain Pack
name: evals_governance
description: Verify sealed holdout SHA-256 digests, run canary z-score drift monitors, and audit Goodhart proxy gaming and AI risk tiers with strict author != verifier enforcement via evals_governance.
license: MIT
status: draft
generated: { by: "agent:w4-packs-gov", at: "2026-12-24T15:30:00Z" }
verified: []
stale_after: "2027-06-24"
tags: [evals, holdout, canary-drift, goodhart, harness-pack]
---

# `evals_governance` Pack Skill (`v2.0.0`)

Use `tqr-domain-evals-governance` before approving model updates, prompt changes, or harness releases so every quality claim rests on tamper-evident holdout checks and independent verification.

Proxy metrics climb quickly while real holdout accuracy decays silently. Therefore, pair holdout SHA-256 checks with canary drift alerts and strict actor separation before signing off any release.

## Prerequisites

Confirm Python `3.11+` and mount the pack through `PackRegistry.discover()`. Core evaluators use pure Python stdlib; however, live HTTP routes require `fastapi`.

```bash
python3 examples/01_quickstart_demo.py
pytest -q tests/test_pack.py
```

## When to Use

* Sealing or re-verifying holdout benchmark cases via `evals_audit` or `POST /api/v1/packs/evals-governance/verify`.
* Checking live metrics against historical baselines via `evals_canary_check` or `POST /api/v1/packs/evals-governance/canary`.
* Enforcing `author != verifier` and Goodhart proxy-gap ceilings alongside AI risk-tier classification.

## When Not to Use

* Rapid local prototyping before an evaluation baseline exists.

## Ordered Workflow

1. Review [docs/SPECIFICATION.md](docs/SPECIFICATION.md) to confirm payload keys and threshold defaults.
2. Call `evals_audit` with holdout `cases`, `expected_sha256`, `author_id`, `verifier_id`, `proxy_score`, and `holdout_score`.
3. Call `evals_canary_check` with `metric_name`, `baseline_mean`, `baseline_std`, and `observed`.
4. Block release immediately when `tampered == true`, `author_verifier_separated == false`, `goodhart_gaming_detected == true`, or `risk_tier == "unacceptable"`.

## Operational Rules

1. **Enforce `author != verifier`:** Reject any submission where the author identifier matches the verifier identifier.
2. **Check constant-time holdout digests:** Never override a failed `expected_sha256` match without explicit provenance review.
3. **Honor hook limits:** Keep all skills and rules under `8000` characters.

Read [docs/USAGE_AND_EXAMPLES.md](docs/USAGE_AND_EXAMPLES.md) and [docs/TROUBLESHOOTING_AND_DEBUGGING.md](docs/TROUBLESHOOTING_AND_DEBUGGING.md) for concrete workflows.
