---
type: Reference
title: 'Phase 2 (Months 4–6): Distributed Systems & Cloud Through Real Hands-On Work'
description: Why → You named the AWS gap explicitly. The right antidote is not a certification — those reward memorization over judgment. The right antidote is shipping one real distributed ser.
tags:
- tqr
- coding
- python
- roadmaps
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: L3
tqr_version: 2026.11.13
---

# Phase 2 (Months 4–6): Distributed Systems & Cloud Through Real Hands-On Work

> **Period:** Sep–Nov 2026 | **Hours/week:** ~6 | **Pet-project phase:** AWS persistence (DynamoDB, S3) → event pipeline (SQS, SNS, Lambda)

**Why →** You named the AWS gap explicitly. The right antidote is not a certification — those reward memorization over judgment. The right antidote is shipping one real distributed service end-to-end. Your pet project's AWS phases are exactly this.

---

## Tracks

### Track 1: Distributed systems primitives by hand

**Why →** "I read about Paxos" ≠ "I shipped at-least-once delivery and now understand what idempotency demands of my code." You only internalize partial failure by feeling it once.

Implement three primitives in plain Python — none production-grade; the point is to feel the failure modes:

1. **Leader election via DynamoDB conditional write** — what most "distributed locks" actually are. No Paxos, no Raft, just a row.
2. **Consumer group reading SQS with DynamoDB dedup** — at-least-once delivery + idempotency keys.
3. **Saga across three Lambdas** — compensating transactions, no XA.

```python
# pet-project/distributed/leader_election.py
# Why: conditional-write lease; renew before TTL expires; competitors back off
import boto3, time, uuid

def acquire_lease(table, key: str, ttl_s: int = 30) -> str | None:
    me, now = str(uuid.uuid4()), int(time.time())
    try:
        table.put_item(
            Item={"pk": key, "owner": me, "expires": now + ttl_s},
            ConditionExpression="attribute_not_exists(pk) OR expires < :n",
            ExpressionAttributeValues={":n": now},
        )
        return me
    except table.meta.client.exceptions.ConditionalCheckFailedException:
        return None
```

### Track 2: Pet-project AWS implementation

The 22-week project's phases 3 (AWS persistence) and 4 (event pipeline) **are** Phase 2 of the learning plan. See [11-aws-primitives-playbook.md](../systems-and-data/11-aws-primitives-playbook.md) for the playbook.

**Phase 2 pet-project deliverables:**

1. **DynamoDB single-table schema** for the conda dep graph (forward edges, reverse edges, version constraints). Access patterns documented first, schema designed second.
2. **S3 artifact storage** for serialized graph snapshots; lifecycle policy.
3. **SNS → SQS fan-out pipeline** triggered by feedstock changes; Lambda consumer writes graph deltas to DynamoDB.
4. **Lambda Powertools v3.29+** for: structured logger, idempotency, batch processor, Pydantic parser.
5. **CDK stack** in Python deploying all of the above; dev + prod environments.
6. **One "chaos day"** — kill a Lambda mid-execution and double-publish a message; verify idempotency holds; document at `pet-project/docs/chaos-day-1.md`.

### Track 3: IaC with AWS CDK (Python)

**Why →** Click-ops cloud experience does not transfer between teams. CDK in Python keeps you in your primary language and sharpens typing/decorator skills as a side effect.

Single language choice: **CDK in Python**, not Terraform.

```python
# pet-project/infra/stacks/event_pipeline.py
# Why: minimal SNS → SQS → Lambda fan-out; one stack, two environments
from aws_cdk import Stack, aws_sns as sns, aws_sqs as sqs, aws_lambda as _lambda
from aws_cdk.aws_sns_subscriptions import SqsSubscription
from constructs import Construct

class EventPipeline(Stack):
    def __init__(self, scope: Construct, id: str, **kwargs):
        super().__init__(scope, id, **kwargs)
        topic = sns.Topic(self, "FeedstockChanges")
        dlq = sqs.Queue(self, "GraphDLQ")
        queue = sqs.Queue(self, "GraphUpdates",
            dead_letter_queue=sqs.DeadLetterQueue(max_receive_count=3, queue=dlq))
        topic.add_subscription(SqsSubscription(queue, raw_message_delivery=True))
```

Best practices:
- `aws-cdk-lib` 2.257+ (May 2026); Python ≥3.10.
- One stack per deployment unit; not one stack per resource.
- `cdk-nag` for compliance guardrails.
- Projen for scaffolding (optional).
- AWS CDK guide: https://docs.aws.amazon.com/cdk/v2/guide/best-practices.html

### Track 4: Production-readiness habits

Read **Google SRE Book Ch. 3 (SLOs) and Ch. 4 (Error Budgets)** — free at https://sre.google/sre-book/table-of-contents/.

By end of Phase 2 you should be able to draw, from memory:
1. A complete production-ready architecture diagram.
2. Auth boundaries, retry policies, observability flows.
3. What happens when each component dies.

---

## Reading list (Phase 2)

| Resource | Sessions | Why |
|---|---|---|
| **DDIA 2nd ed** Ch. 5–11 (Replication → Stream) | 1/week | Per-chapter mapping in doc 10 |
| **Google SRE Book** Ch. 3–4 | 2 sessions | SLOs + error budgets |
| **AWS CDK best practices 2026** (Steenman) | 1 session | https://dev.to/dannysteenman/aws-cdk-best-practices-the-complete-guide-2026-2nhg |
| **Alex DeBrie**: DynamoDB single-table guide | 1 session | https://www.alexdebrie.com/posts/dynamodb-single-table/ |
| **lethain.com** + **Pragmatic Engineer** | Weekly | Continuous |

---

## Decision rules

| Question | Default | When to switch |
|---|---|---|
| FIFO or Standard SQS? | **Standard** + idempotent consumers | FIFO only when ordering/exactly-once is correctness-critical |
| Single-table or multi-table DDB? | **Single-table** when access patterns known | Multi-table if patterns still evolving or fronting with GraphQL |
| CDK or SAM? | **CDK** for new projects | SAM only for small pure-serverless apps |
| Powertools or vanilla boto3? | **Powertools** | Vanilla only if dependency size is truly critical |
| Lambda Python version? | **3.13** (support to Jun 2029) | 3.14 if you specifically need 3.14 features (no FT/JIT in Lambda anyway) |

---

## Pet-project checkpoint (end of Phase 2)

1. Distributed graph service deployed to AWS dev environment.
2. Graph updates triggered by SNS message land in DynamoDB within 5s p99.
3. Killing a Lambda mid-execution does not corrupt the graph (idempotency proven).
4. CDK stack synthesizes cleanly with `cdk-nag` zero high-severity findings.
5. OpenTelemetry traces flowing to a backend (Jaeger / Honeycomb / Grafana).
6. ADRs filed for: SQS Standard vs FIFO, DDB single-table schema, Lambda memory sizing.

---

## Closing sections

**Lesson →** Distributed systems are mostly about handling partial failure with explicit choices. You only internalize what idempotency demands by feeling it fail once. The "chaos day" exercise is the Phase 2 forcing function — without it, you have read about distributed systems, not built them.

**For future →** When you move to Phase 3, the AI orchestration patterns are structurally the same as the SNS/SQS/Lambda patterns: a directed graph of message-passing nodes with retry, idempotency, and observability. Recognize the isomorphism; do not re-learn it.

**Automate it →** `conda-helpers/aws/cdk_nag_check.py` — run `cdk synth` + `cdk-nag` in CI; fail on high-severity findings. Five-line wrapper.

**Watch out for →**
1. Building too much before deploying. Deploy on day 3 with one Lambda echoing a message; iterate.
2. Reading docs instead of writing CDK. The docs are a reference, not a curriculum.
3. Treating chaos day as optional. The fix-failures-once muscle is the entire point.
4. Skipping the SRE book chapters. SLOs/error budgets are how Staff engineers reason about reliability.

**Post-mortem →** End of Phase 2 (~Nov 30, 2026): retro to `docs/retrospectives/phase-2.md`. Note what surprised you about AWS — those are the gaps to bring forward.

**Utility improvement →** `conda-helpers/aws/idempotency_key.py` — generate idempotency keys from `(feedstock, version, action)` tuples; used by Lambda consumers + offline replay tools.

**Docs →** This phase plan lives at `~/leadership/docs/plans/phase-2-distributed-cloud.md`.
