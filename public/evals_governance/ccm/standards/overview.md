---
type: Standard
title: "Evals & Governance Overview & Architecture"
description: "Core architectural standards and design invariants for the evals_governance domain."
tags: [tqr, evals_governance, standards, sealed-harness, canary, eu-ai-act]
status: stable
generated: { by: "tqr:domain-scaffolder", at: "2026-12-07T06:20:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-12-07T06:20:00Z" }
stale_after: "2027-06-07"
ccm_layer: L3
tqr_version: "2026.12.07"
---

# Evals & Governance Architecture & Standards

Return to [`../README.md`](../README.md) or proceed to [`../workflows/README.md`](../workflows/README.md).

## 1. Sealed Evaluation Harnesses

- **Offline Container Isolation:** Agent execution containers mount only the target workspace snapshot with egress disabled (`--network=none`). Hidden tests, grading rubrics, and reference patches reside outside the container mount.
- **Single-Commit Git Squash Handoff:** Candidate changes are extracted via a single deterministic git squash diff (`HEAD~1..HEAD`) onto a clean base commit prior to scoring, eliminating workspace state leakage or side-channel artifacts.
- **Dual-Metric Capability vs. Reliability:**
  - `pass@k`: Probability that at least one of `k` independent samples solves the task (capability ceiling).
  - `pass^k`: Probability that all `k` independent samples solve the task (production reliability floor).
- **Sample Size & Confidence Intervals:** Every benchmark claim MUST run `n >= 5` independent trials per task and report Wilson/bootstrap `95%` confidence interval (CI) bands alongside point estimates.
- **Judge Calibration (Cohen `kappa`):** LLM-as-judge or human-rubric graders require paired calibration against a gold set with Cohen's `kappa >= 0.80` before automated gating; disagreements trigger rubric refinement.

## 2. Agent Canary OS-Isolation

- **Least-Privilege Containment:** Canary runs execute under dedicated unprivileged UIDs, read-only rootfs, seccomp/AppArmor syscall filters, and strict cgroup CPU/memory/PID ceilings.
- **Tripwire & Exfiltration Canaries:** Seeded decoy tokens (`[REDACTED_CANARY]`) and filesystem/network tripwires detect boundary probes or unauthorized reads immediately, halting the run and recording an incident receipt.
- **Zero Host Mutation:** Canary environments never bind host sockets, mutate `~/.ssh`, or share mutable caches across trials.

## 3. EU AI Act (Dec 2027) Compliance

- **Risk & Conformity Classification:** Map autonomous agent pipelines to EU AI Act risk tiers ahead of the December 2027 enforcement milestone for high-risk obligations.
- **Tamper-Evident Logging & Traceability:** Retain immutable run manifests (model version, prompt/harness hash, `n>=5` CI metrics, `kappa` calibration, canary verdicts) linked via [`../../../../okf/index.md`](../../../../okf/index.md) provenance.
- **Human Oversight & Override Gates:** High-impact (`ONE_WAY_DOOR`) outputs require verifiable human sign-off (`verified[].by: human:<id>`) and documented fallback/stop controls.

## 4. Cross-Domain Boundaries

- Code verification mechanics align with [`../../../coding/ccm/README.md`](../../../coding/ccm/README.md) and quarantined execution rules in [`../../../commands/ccm/README.md`](../../../commands/ccm/README.md).
- High-throughput synthesis and commercial risk governance align with [`../../../automation_line/ccm/README.md`](../../../automation_line/ccm/README.md) and [`../../../enterprise/ccm/README.md`](../../../enterprise/ccm/README.md).
