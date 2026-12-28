---
type: Standard
title: "Evals & Governance Workflows"
description: "Operational execution playbooks and workflows for the evals_governance domain."
tags: [tqr, evals_governance, workflows, harness, canary, compliance]
status: stable
generated: { by: "tqr:domain-scaffolder", at: "2026-12-07T06:20:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-12-07T06:20:00Z" }
stale_after: "2027-06-07"
ccm_layer: L3
tqr_version: "2026.12.07"
---

# Evals & Governance Operational Workflows

Return to [`../README.md`](../README.md) or review invariants in [`../standards/overview.md`](../standards/overview.md).

## Workflow 1: Sealed Harness Execution (`EVAL-SEAL-01`)

1. **Snapshot & Freeze:** Pin base repo SHA, harness image digest, and hidden evaluation suite checksum outside the agent mount.
2. **Offline Trial Loop (`n >= 5`):** Spawn `n >= 5` isolated offline containers (`--network=none`) with identical seed/budget constraints.
3. **Single-Commit Squash:** Capture each trial's workspace diff as a single squashed patch (`git diff` / single commit on clean base) and discard container state.
4. **Post-Run Grading & CI Report:** Apply each squashed patch in a fresh grader container, execute hidden tests, and compute `pass@k`, `pass^k`, and `95%` CI bands.

## Workflow 2: Judge Calibration (`EVAL-KAPPA-02`)

1. **Gold Anchor Selection:** Sample stratified pass/fail/edge-case trajectories scored independently by two domain reviewers.
2. **Agreement Audit:** Compute Cohen's `kappa` between automated judge and gold rubric; block deployment if `kappa < 0.80`.
3. **Drift Re-Calibration:** Re-run calibration whenever the judge model, prompt, or target task distribution changes.

## Workflow 3: Agent Canary OS-Isolation Drill (`CANARY-ISO-03`)

1. **Sandbox Provisioning:** Launch ephemeral unprivileged namespace with seccomp profile, memory/PID limits, and seeded canary tripwires.
2. **Adversarial Probe Suite:** Run path-traversal, env-exfiltration, and egress-attempt probes; verify zero host leakage and immediate tripwire termination.
3. **Receipt Emission:** Archive kernel audit events and exit codes into the run evidence bundle.

## Workflow 4: EU AI Act (Dec 2027) Conformity Pack (`GOV-EU-04`)

1. **System Card & Risk Register:** Document intended purpose, risk tier, known failure modes (`pass^k` floor), and oversight checkpoints (aligned with [`../../../enterprise/ccm/README.md`](../../../enterprise/ccm/README.md)).
2. **Evidence Binding:** Link sealed harness CI reports, `kappa` logs, and OKF provenance ([`../../../../okf/index.md`](../../../../okf/index.md)) into a versioned conformity dossier.
3. **Pre-Release Gate:** Require passing `EVAL-SEAL-01`, `EVAL-KAPPA-02`, and `CANARY-ISO-03` verdicts before production promotion in [`../../../coding/ccm/README.md`](../../../coding/ccm/README.md) or [`../../../automation_line/ccm/README.md`](../../../automation_line/ccm/README.md).
