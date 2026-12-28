---
type: Reference
title: AWS Primitives Playbook (2026)
description: Why → A reference, not a tutorial. Use during the AWS pet-project phase and after. Decision rules + the smallest correct snippet for each primitive.
tags:
- tqr
- coding
- python
- systems-and-data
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

# AWS Primitives Playbook (2026)

> **Scope:** Lambda, DynamoDB, SQS, SNS, S3, CDK (Python). For Phase 2 of the plan and beyond.

**Why →** A reference, not a tutorial. Use during the AWS pet-project phase and after. Decision rules + the smallest correct snippet for each primitive.

---

## Lambda (Python runtime)

**Current runtimes (May 2026):**
- **Python 3.14** GA (`provided.al2023` base; `dnf` not `yum`); **GIL cannot be disabled, JIT unavailable** in managed runtime.
- **Python 3.13** support through **Jun 2029**.
- **Python 3.12** support through **Oct 2028**.
- **Python 3.9 EOL:** stopped patches Dec 15, 2025; function-create blocked Aug 31, 2026; function-update blocked Sep 30, 2026.

**Default:** 3.13 unless you need a 3.14 feature.

Docs: https://docs.aws.amazon.com/lambda/latest/dg/lambda-runtimes.html

### Lambda Powertools (Python) v3.29+

```python
# lambda/handlers/graph_update.py
# Why: structured logger + idempotency + Pydantic parsing in 5 LoC
from aws_lambda_powertools import Logger
from aws_lambda_powertools.utilities.idempotency import idempotent_function, DynamoDBPersistenceLayer
from aws_lambda_powertools.utilities.parser import event_parser
from pydantic import BaseModel

logger = Logger()
persistence = DynamoDBPersistenceLayer(table_name="IdempotencyStore")

class FeedstockEvent(BaseModel):
    feedstock: str
    version: str

@idempotent_function(data_keyword_argument="event", persistence_store=persistence)
@event_parser(model=FeedstockEvent)
def handler(event: FeedstockEvent, context):
    logger.info("processing", extra={"feedstock": event.feedstock})
    # ... update graph ...
```

**v3.29.0 highlight (May 4, 2026):** durable function-replay-aware idempotency.

Distribute via AWS-managed Lambda layer (recommended).

GitHub: https://github.com/aws-powertools/powertools-lambda-python

### X-Ray → OpenTelemetry migration

**AWS X-Ray SDK entered maintenance Feb 25, 2026.** Migration paths:
1. **ADOT** (AWS Distro for OpenTelemetry) — drop-in if you're already using X-Ray semantics.
2. **Native OTel Python SDK** — recommended for new code.
3. **Powertools Tracer** — RFC in progress for OTel backend.

---

## DynamoDB

### Single-table vs multi-table

| Use single-table when | Use multi-table when |
|---|---|
| Access patterns known | Patterns still evolving |
| Latency matters | Fronting with GraphQL (resolvers join in app anyway) |
| Multiple entity types fetched together | OLAP — export to S3 + Athena |

**Conda graph verdict:** single-table. Access patterns (forward deps, reverse deps, transitive closure) are known.

DeBrie's guide: https://www.alexdebrie.com/posts/dynamodb-single-table/

### Adjacency-list schema for the conda graph

```
PK                  | SK                   | type   | attrs
PKG#numpy           | METADATA             | pkg    | latest_version, ...
PKG#numpy           | DEP#blas             | dep    | constraint=">=3.8"
PKG#numpy           | DEP#python           | dep    | constraint=">=3.10"
PKG#blas            | REVDEP#numpy         | revdep | (mirror)
```

GSI1: `PK = REVDEP#blas` for "what depends on blas" queries.

```python
# pet-project/storage/ddb_graph.py
# Why: forward + reverse edge in one TransactWriteItems (consistent reverse-deps)
def add_edge(client, pkg: str, dep: str, constraint: str):
    client.transact_write_items(TransactItems=[
        {"Put": {"TableName": "Graph", "Item": {
            "PK": f"PKG#{pkg}", "SK": f"DEP#{dep}",
            "type": "dep", "constraint": constraint}}},
        {"Put": {"TableName": "Graph", "Item": {
            "PK": f"PKG#{dep}", "SK": f"REVDEP#{pkg}",
            "type": "revdep", "GSI1PK": f"REVDEP#{dep}"}}},
    ])
```

**Item size limit:** 400 KB. Design around partition-key cardinality first.

---

## SQS

### FIFO vs Standard

| Property | Standard | FIFO |
|---|---|---|
| Throughput | Unlimited TPS | 3,000 msg/s per API with batching; 300/s without |
| Delivery | At-least-once | Exactly-once |
| Order | Best-effort | Strict per `MessageGroupId` |
| Use for | Idempotent consumers | Payments, ledgers, inventory |
| Dedup | Manual (in app) | 5-min window by SHA-256 or `MessageDeduplicationId` |

**Conda-graph verdict:** Standard + idempotent Lambda consumers. Idempotency key = `(feedstock, version, action)`.

### Visibility timeout

Set visibility timeout **≥ 6× Lambda function timeout** (AWS recommendation). Otherwise: message reappears mid-processing, double-handles.

### DLQ

`redrive_policy` with `maxReceiveCount=3`. Always have one. Alarm on `ApproximateNumberOfMessagesVisible` on the DLQ.

---

## SNS fan-out

**Canonical:** Producer → SNS topic → N SQS subscribers → N Lambda consumers. Each subscriber has its own DLQ.

```python
# pet-project/infra/stacks/event_pipeline.py
# Why: raw delivery (no SNS envelope) + per-subscriber DLQ
from aws_cdk import Stack, aws_sns as sns, aws_sqs as sqs, Duration
from aws_cdk.aws_sns_subscriptions import SqsSubscription
from constructs import Construct

class EventPipeline(Stack):
    def __init__(self, scope: Construct, id: str, **kw):
        super().__init__(scope, id, **kw)
        topic = sns.Topic(self, "FeedstockChanges")
        for name in ["graph", "cve", "audit"]:
            dlq = sqs.Queue(self, f"{name}DLQ")
            q = sqs.Queue(self, f"{name}Q",
                visibility_timeout=Duration.seconds(180),
                dead_letter_queue=sqs.DeadLetterQueue(max_receive_count=3, queue=dlq))
            topic.add_subscription(SqsSubscription(q, raw_message_delivery=True))
```

**Filter policies:** apply at subscription level so each subscriber only receives messages it cares about. Saves on Lambda invocations.

**SNS FIFO topics fan out only to SQS FIFO queues.**

---

## CDK (Python)

### Versions
- `aws-cdk-lib` 2.257+ (May 2026)
- Python ≥3.10 required

### Best practices

1. **One stack per deployment unit** — not one stack per resource.
2. **Pin CDK CLI to lib version** in CI.
3. **`cdk-nag`** for compliance guardrails (fail build on high-severity findings).
4. **Projen** for project scaffolding (optional but reduces toil).
5. Treat CloudFormation output as implementation detail — don't write CFN by hand.
6. **CDKTF deprecated by HashiCorp in 2025** — don't pick it.

Best-practices guide: https://docs.aws.amazon.com/cdk/v2/guide/best-practices.html

Recent additions (2024–2026):
- Data Firehose L2
- AppSync Events L2
- EKS v2 L2 (alpha, with Auto Mode)
- **CDK Mixins** (March 2026)
- CDK Refactor
- CDK Toolkit Library

### CDK vs SAM (2026 verdict)

**CDK** for new AWS-native projects (mixed serverless + infra).
**SAM** only for small pure-serverless apps where YAML simplicity wins (and `sam local invoke` saves you).

Both compile to CloudFormation → ~2–3× slower than raw Terraform.

---

## S3

### Conda graph snapshot storage

```python
# pet-project/storage/snapshots.py
# Why: append-only versioned snapshots; lifecycle → Glacier after 30d
def write_snapshot(s3, bucket: str, graph_id: str, payload: bytes):
    key = f"snapshots/{graph_id}/{int(time.time())}.json.zst"
    s3.put_object(Bucket=bucket, Key=key, Body=payload,
                  ContentType="application/json", ContentEncoding="zstd")
    return key
```

Use `compression.zstd` (Python 3.14 stdlib) for compression — drops a dep.

Lifecycle policy:
- Standard for 30 days
- IA after 30 days
- Glacier Instant Retrieval after 90 days
- Glacier Deep Archive after 1 year

---

## Idempotency keys

```python
# conda-helpers/aws/idempotency_key.py
# Why: stable hash from action tuple; used by Powertools @idempotent and offline replay
import hashlib

def idempotency_key(feedstock: str, version: str, action: str) -> str:
    raw = f"{feedstock}|{version}|{action}".encode()
    return hashlib.sha256(raw).hexdigest()[:32]
```

---

## Observability

**For application code:** OpenTelemetry Python (traces + metrics stable; logs still stabilizing).

**For Lambda:** Powertools Tracer (X-Ray today; OTel backend RFC in progress) + Powertools Logger (structured JSON) + Powertools Metrics (EMF).

**Future:** OTel Declarative Configuration (stable April 2026) — single YAML defines pipelines. Watch the Python implementation.

---

## Decision table summary

| Question | Default |
|---|---|
| Lambda Python version? | 3.13 |
| Lambda observability? | Powertools (today); migrate to OTel |
| DDB table strategy? | Single-table when patterns known |
| Queue type? | SQS Standard + idempotent |
| Fan-out? | SNS → SQS-per-subscriber + DLQ each |
| IaC? | CDK Python |
| CDK vs SAM? | CDK for new |
| Idempotency? | Powertools `@idempotent` + DDB persistence |
| Compression? | zstd (Python 3.14 stdlib) |

---

## Closing sections

**Lesson →** AWS primitives are simple individually; the trouble is composition. Reach for Powertools before vanilla boto3 unless dependency size is critical.

**For future →** When AWS releases new primitives (Step Functions distributed map, AgentCore agents), evaluate against this playbook's decision table. If it doesn't fit existing rows, add a row.

**Automate it →** `conda-helpers/aws/cdk_nag_check.py` — `cdk synth && cdk-nag` in CI; fail on high-severity.

**Watch out for →**
1. FIFO when Standard would do. FIFO is expensive in throughput.
2. Single-table DDB when access patterns aren't actually known. Multi-table first, denormalize later.
3. CDK in JavaScript "because that's what the docs show." Use Python; the typing improvements compound.
4. Lambda 3.14 in production expecting free-threading. **Lambda doesn't enable it.**
5. Forgetting visibility timeout ≥ 6× function timeout.

**Post-mortem →** When a Lambda fails in prod, the post-mortem template asks: visibility timeout correct? Idempotency key correct? DLQ has a consumer? Filter policy too broad?

**Utility improvement →** `conda-helpers/aws/idempotency_key.py`, `conda-helpers/aws/cdk_nag_check.py`, `conda-helpers/aws/ddb_single_table_schema.py` (validator).

**Docs →** This playbook lives at `~/leadership/docs/reference/11-aws-primitives-playbook.md`.
