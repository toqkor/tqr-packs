---
type: Reference
title: "Docs & Operational Runbooks — Pre-2022 Gold-Standard Exemplars & Rewrite Lab"
description: "Pre-AI operational runbook exemplars and bilingual EN/UK before/after rewrite exercises."
tags: [eloquence, targets, docs_runbook, examples, okf]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-29T20:20:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-29T20:20:00Z" }
stale_after: "2027-05-29"
ccm_layer: domain
tqr_version: "2026.11.29"
---

# Docs & Operational Runbooks — Pre-2022 Gold-Standard Exemplars & Rewrite Lab

## Pre-2022 Gold-Standard Exemplars

### Exemplar 1: NIST SP 800-61 Rev. 2 — *Computer Security Incident Handling Guide* (2012)

> "Incident response checklists should specify concrete containment actions, evidence-preservation steps before remediation, and explicit escalation criteria when impact exceeds thresholds."

**Why it works:** Enforces diagnostic/evidence preservation before mutation and ties escalation to objective thresholds.

### Exemplar 2: Beyer et al. — *Site Reliability Engineering* (2016)

> "Playbooks should be clear, concise, and actionable under stress: state the symptom, the diagnostic command, the mitigation, and how to verify the fix."

**Why it works:** Strips away narrative history so an on-call engineer executes in linear, verifiable steps.

---

## Before / After Rewrite Lab

### English (`EN`)

**Before (AI Slop — Vague Prose):**
> When the payment worker queue backs up, it is important to investigate the root cause carefully. First, check the cluster health and inspect the worker logs to see if there are any memory or database issues. If everything looks stuck, you can try restarting the deployment and monitoring the metrics to ensure the queue drains properly.

**After (Pre-AI Craft — Actionable Runbook):**
> **Alert:** `PaymentQueueDepthHigh` (`depth > 5,000` for `5m`) | **Owner:** Payments On-Call
>
> 1. **Check worker pod status (read-only):**
>    ```bash
>    kubectl -n payments get pods -l app=payment-worker
>    ```
>    *If `OOMKilled` appears, escalate to `@payments-primary` and skip to Step 3.*
> 2. **Inspect last 50 error lines:**
>    ```bash
>    kubectl -n payments logs deploy/payment-worker --tail=50 | grep -E "ERROR|TIMEOUT"
>    ```
> 3. **Mitigate stuck consumers (safe rolling restart):**
>    ```bash
>    kubectl -n payments rollout restart deploy/payment-worker
>    ```
> 4. **Verify recovery:** Confirm `payment_queue_depth < 500` within `5m` via Grafana `Payments / Queue` panel. If depth rises after `10m`, roll back latest release (`kubectl -n payments rollout undo deploy/payment-worker`) and page `@payments-secondary`.

### Ukrainian (`UK`)

**Before (AI Slop):**
> Yakshcho cherha vorkera platezhiv perepovnyuyetsya, varto uvazhno pereviryty stan klastera ta lohy, shchob vyyavyty mozhlyvi problemy z bazoyu danykh abo pam'yattyu. Za potreby perezapustit servis i perekonaytesya, shcho systema povernulasya do normalnoyi roboty.

**After (Pre-AI Craft):**
> **Alert:** `PaymentQueueDepthHigh` (`depth > 5 000` protyahom `5 khv`) | **Vidpovidalnyy:** Payments On-Call
>
> 1. **Pereviryty stan podiv (read-only):**
>    ```bash
>    kubectl -n payments get pods -l app=payment-worker
>    ```
>    *Yakshcho ye `OOMKilled`, eskalyuyte na `@payments-primary` i pereydit do kroku 3.*
> 2. **Perehlyanuty ostanni 50 pomylok u lohakh:**
>    ```bash
>    kubectl -n payments logs deploy/payment-worker --tail=50 | grep -E "ERROR|TIMEOUT"
>    ```
> 3. **Perezapustyty vorkery (rolling restart):**
>    ```bash
>    kubectl -n payments rollout restart deploy/payment-worker
>    ```
> 4. **Pereviryty vidnovlennya:** Za `5 khv` hlybyna cherhy maye vpasty nyzhche `500`. Yakshcho za `10 khv` cherha znovu zrostaye — vykonayte `kubectl -n payments rollout undo deploy/payment-worker` i vyklychte `@payments-secondary`.
