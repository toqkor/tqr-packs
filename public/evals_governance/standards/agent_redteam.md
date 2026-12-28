---
type: Standard
title: "Adversarial Agent Red-Team Verification Standard (Evals Mirror)"
description: "Evals-wing mirror of the adversarial red-team verification standard governing isolated canary testing and prompt-injection resilience."
tags: [tqr, evals-governance, standard, redteam, security]
status: draft
generated: { by: "agent:w11-pub-corpora-a", at: "2026-12-25T12:45:00Z" }
verified: []
stale_after: "2027-06-25"
x-tqr-ccm-layer: standards
---

# Adversarial Agent Red-Team Verification Standard (Evals Mirror)

## Scope

Defines repeatable adversarial canary tests confirming security hooks, boundary parsers, and publication firewalls fail closed under hostile payloads.

## Mandatory Invariants

1. Execute untrusted red-team trajectories solely inside isolated offline sandboxes with zero host credentials.
2. Separate red-team grader suites from agent write sets (`author != verifier`).
3. Record every discovered bypass as a permanent regression case (`harness-ratchet.md`).
