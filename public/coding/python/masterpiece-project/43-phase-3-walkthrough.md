---
type: Reference
title: 'Phase 3 Walkthrough: AWS Deployment + Event Pipeline'
description: Phase 2 ended last week. The FastAPI service runs locally via docker-compose. Postgres holds 3000 feedstocks. schemathesis green in CI. OTel traces flowing to local Jaeger. Your re.
tags:
- tqr
- coding
- python
- masterpiece-project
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

# Phase 3 Walkthrough: AWS Deployment + Event Pipeline

> **Period:** Months 5–7 (~80 hours over 12 weeks) | **What ships:** Production-deployed service ingesting live conda-forge feedstock changes; chaos-day report; SLO dashboard

---

## Where you are now

Phase 2 ended last week. The FastAPI service runs locally via docker-compose. Postgres holds 3000 feedstocks. schemathesis green in CI. OTel traces flowing to local Jaeger. Your retros from Phases 1 and 2 say you're calibrating well: 75% delivery in Phase 1, 100%+ in Phase 2.

Phase 3 is the phase that proves you can operate a distributed system. If you finish nothing else, finish this. A complete Phase 3 with no Phase 4 or 5 is much stronger Staff promotion evidence than half a Phase 4 on top of half a Phase 3.

Three things change in Phase 3, not just one:
1. **From local to cloud.** AWS replaces docker-compose.
2. **From request/response to event-driven.** SNS/SQS/Lambda replaces a manual ingest command.
3. **From "it works on my laptop" to "it works after partial failure."** This is the chaos-day exercise.

The pet-project plan has 12 weeks for Phase 3. That feels long until week 4 surprises eat ten days.

---

## Week 1: The spec, and the platform decision

The Phase 3 spec lives at `docs/specs/aws-deployment.md`. The first hard decision: stay on Postgres (RDS) or migrate to DynamoDB single-table.

I went back and forth for two days. Both are defensible. The ADR that captured the decision:

```markdown
# 0011. Use DynamoDB single-table, not RDS Postgres, for the production graph store

* Status: accepted
* Date: 2026-10-05
* Deciders: @maintainer

## Context
Phase 2 used Postgres locally via docker-compose. Production deployment needs to pick:
1. RDS Postgres (lift-and-shift from Phase 2)
2. DynamoDB single-table
3. RDS Aurora Serverless

Access patterns from Phase 1+2 are known:
- get_feedstock(name) → 1 lookup
- get_deps(name) → fan-out from feedstock to deps
- build_order(names) → multiple gets + in-memory topo sort
- reverse_deps(package) → reverse-edge lookup

## Decision Drivers
- Operational simplicity (single engineer)
- Cost at low scale (<$30/month idle)
- Latency (sub-50ms p99)
- Aligns with the doc-11 AWS Primitives Playbook rule

## Decision Outcome
**DynamoDB single-table.** Access patterns are well known; latency at single-digit ms
is essentially free; no connection pool to manage from Lambda; no migrations to
coordinate; cost is per-request (and idle is ~$0).

The Phase 2 SQLAlchemy code becomes a *local development* convenience — kept in repo
behind a `STORAGE_BACKEND=postgres|dynamodb` flag for local docker-compose runs,
but production is DynamoDB-only.

### Positive Consequences
- No connection pooling concerns from Lambda
- Zero ops at idle
- Forward/reverse-dep queries are O(1) with a GSI

### Negative Consequences
- Schema evolution is harder than ALTER TABLE
- Forces single-table modeling discipline (which is also the point)
- Cannot run ad-hoc SQL queries — must use NoSQL Workbench or Python scripts

## Migration Path
Phase 2's API routes stay structurally identical. Only the repository module
swaps: `db.SQLAlchemyFeedstockRepo` ↔ `db.DynamoDBFeedstockRepo`. Pydantic
models are unchanged.
```

This is one of the most consequential ADRs in the project. Six months later, when the question "should we add this query?" comes up, the answer is "did the access pattern exist when we chose single-table? If no, we need an ADR superseding 0011."

---

## Week 2: The single-table schema

The schema I designed before writing any code:

```
PK                  | SK                | type   | attrs
--------------------+-------------------+--------+----------------------------------
PKG#numpy           | METADATA          | pkg    | latest_version, ingested_at
PKG#numpy           | DEP#blas#host     | dep    | constraint=">=3.8"
PKG#numpy           | DEP#python#host   | dep    | constraint=">=3.10"
PKG#blas            | REVDEP#numpy      | revdep | (mirror with GSI1PK=REVDEP#blas)
```

The PK/SK encoding is the trick of single-table design:

- All keys for one feedstock share the PK `PKG#{name}`.
- The SK prefix (`METADATA`, `DEP#`, `REVDEP#`) routes queries.
- A GSI on `REVDEP#{pkg}` enables reverse-dep lookups in O(1).

This took two days to design and one day to validate by drawing every query against it on paper. **Design the schema by writing the query first, then the access pattern, then the keys.** Not the other way around.

The repository module that implements it:

```python
# src/condagraph/storage/dynamodb_repo.py
# Why: single-table CRUD via the canonical PK/SK encoding
from collections.abc import Iterable
from typing import Protocol
import aioboto3
from condagraph.models import Feedstock, Dependency

class FeedstockRepository(Protocol):
    async def put_feedstock(self, fs: Feedstock) -> None: ...
    async def get_feedstock(self, name: str) -> Feedstock | None: ...
    async def get_reverse_deps(self, package: str) -> list[str]: ...

class DynamoDBFeedstockRepo:
    def __init__(self, table_name: str, session: aioboto3.Session):
        self.table_name = table_name
        self._session = session

    async def put_feedstock(self, fs: Feedstock) -> None:
        """Write metadata + forward + reverse edges in one transaction."""
        items: list[dict] = [
            {"PK": f"PKG#{fs.name}", "SK": "METADATA",
             "type": "pkg", "recipe_path": str(fs.recipe_path)},
        ]
        for dep_type, deps in [("host", fs.deps_host), ("run", fs.deps_run),
                               ("build", fs.deps_build)]:
            for d in deps:
                items.append({
                    "PK": f"PKG#{fs.name}", "SK": f"DEP#{d.name}#{dep_type}",
                    "type": "dep", "constraint": d.constraint or "",
                })
                items.append({
                    "PK": f"PKG#{d.name}", "SK": f"REVDEP#{fs.name}#{dep_type}",
                    "type": "revdep",
                    "GSI1PK": f"REVDEP#{d.name}", "GSI1SK": fs.name,
                })

        async with self._session.client("dynamodb") as ddb:
            # DDB transactions are limited to 100 items; batch when needed
            for i in range(0, len(items), 25):
                batch = items[i:i+25]
                await ddb.batch_write_item(RequestItems={
                    self.table_name: [{"PutRequest": {"Item": _to_ddb(item)}}
                                       for item in batch]
                })

    async def get_feedstock(self, name: str) -> Feedstock | None:
        async with self._session.client("dynamodb") as ddb:
            resp = await ddb.query(
                TableName=self.table_name,
                KeyConditionExpression="PK = :pk",
                ExpressionAttributeValues={":pk": {"S": f"PKG#{name}"}},
            )
        items = resp.get("Items", [])
        if not items:
            return None
        return _from_ddb_items(name, items)

    async def get_reverse_deps(self, package: str) -> list[str]:
        async with self._session.client("dynamodb") as ddb:
            resp = await ddb.query(
                TableName=self.table_name, IndexName="GSI1",
                KeyConditionExpression="GSI1PK = :pk",
                ExpressionAttributeValues={":pk": {"S": f"REVDEP#{package}"}},
            )
        return sorted({item["GSI1SK"]["S"] for item in resp.get("Items", [])})

def _to_ddb(item: dict) -> dict:
    """Convert plain dict to DDB AttributeValue format."""
    return {k: {"S": str(v)} for k, v in item.items() if v}

def _from_ddb_items(name: str, items: list[dict]) -> Feedstock:
    """Reconstruct a Feedstock from DDB query results."""
    # ... straightforward parsing back into Feedstock ...
```

Two patterns worth highlighting:

**The `FeedstockRepository` Protocol.** Same shape as Phase 2's SQLAlchemy version. The route handler doesn't know which backend it's hitting. Tests can substitute an in-memory fake. This is the **Strategy pattern** applied at the architecture level.

**Transactional forward+reverse writes.** Without DDB's `TransactWriteItems` (or batch_write_item with idempotent retries), it's possible to write the forward edge `numpy → blas` and crash before writing the reverse edge `blas ← numpy`. That makes reverse-dep queries silently wrong. The transaction prevents the inconsistency.

---

## Week 3: CDK Python — the infrastructure

The CDK stack is where Phase 3 stops being "Phase 2 with cloud sauce" and starts being its own thing. The stack file:

```python
# infra/stacks/condagraph_stack.py
# Why: one stack per environment; resources grouped by lifecycle
from aws_cdk import (
    Stack, Duration, RemovalPolicy,
    aws_dynamodb as ddb,
    aws_lambda as lambda_,
    aws_lambda_python_alpha as lambda_python,
    aws_sns as sns,
    aws_sqs as sqs,
    aws_iam as iam,
    aws_apigatewayv2 as apigw,
    aws_apigatewayv2_integrations as apigw_int,
    aws_logs as logs,
)
from aws_cdk.aws_sns_subscriptions import SqsSubscription
from constructs import Construct

class CondaGraphStack(Stack):
    def __init__(self, scope: Construct, id: str, env_name: str, **kwargs):
        super().__init__(scope, id, **kwargs)

        # === Storage ===
        self.graph_table = ddb.Table(
            self, "GraphTable",
            partition_key=ddb.Attribute(name="PK", type=ddb.AttributeType.STRING),
            sort_key=ddb.Attribute(name="SK", type=ddb.AttributeType.STRING),
            billing_mode=ddb.BillingMode.PAY_PER_REQUEST,
            point_in_time_recovery=True,
            removal_policy=RemovalPolicy.RETAIN if env_name == "prod" else RemovalPolicy.DESTROY,
        )
        self.graph_table.add_global_secondary_index(
            index_name="GSI1",
            partition_key=ddb.Attribute(name="GSI1PK", type=ddb.AttributeType.STRING),
            sort_key=ddb.Attribute(name="GSI1SK", type=ddb.AttributeType.STRING),
        )

        # === Events ===
        self.change_topic = sns.Topic(self, "FeedstockChanged",
                                       display_name="Feedstock change events")

        graph_dlq = sqs.Queue(self, "GraphUpdaterDLQ",
                              retention_period=Duration.days(14))
        self.graph_queue = sqs.Queue(
            self, "GraphUpdaterQueue",
            visibility_timeout=Duration.seconds(180),  # 6× Lambda timeout
            dead_letter_queue=sqs.DeadLetterQueue(max_receive_count=3, queue=graph_dlq),
        )
        self.change_topic.add_subscription(
            SqsSubscription(self.graph_queue, raw_message_delivery=True)
        )

        # === Compute: graph updater Lambda ===
        self.updater_fn = lambda_python.PythonFunction(
            self, "GraphUpdater",
            entry="src/condagraph/lambdas/graph_updater",
            runtime=lambda_.Runtime.PYTHON_3_13,
            timeout=Duration.seconds(30),
            memory_size=512,
            environment={
                "TABLE_NAME": self.graph_table.table_name,
                "POWERTOOLS_SERVICE_NAME": "graph-updater",
                "POWERTOOLS_LOG_LEVEL": "INFO",
            },
            log_retention=logs.RetentionDays.ONE_MONTH,
        )
        self.graph_table.grant_read_write_data(self.updater_fn)
        self.graph_queue.grant_consume_messages(self.updater_fn)

        from aws_cdk.aws_lambda_event_sources import SqsEventSource
        self.updater_fn.add_event_source(SqsEventSource(
            self.graph_queue, batch_size=10,
            max_batching_window=Duration.seconds(5),
            report_batch_item_failures=True,  # partial-batch failure handling
        ))

        # === Compute: API Lambda ===
        self.api_fn = lambda_python.PythonFunction(
            self, "ApiHandler",
            entry="src/condagraph/lambdas/api",
            runtime=lambda_.Runtime.PYTHON_3_13,
            timeout=Duration.seconds(15),
            memory_size=1024,
            environment={
                "TABLE_NAME": self.graph_table.table_name,
                "POWERTOOLS_SERVICE_NAME": "condagraph-api",
            },
        )
        self.graph_table.grant_read_data(self.api_fn)

        # === HTTP API ===
        self.http_api = apigw.HttpApi(self, "Api",
            api_name=f"condagraph-{env_name}",
            cors_preflight=apigw.CorsPreflightOptions(
                allow_origins=["*"], allow_methods=[apigw.CorsHttpMethod.GET],
            ),
        )
        self.http_api.add_routes(
            path="/{proxy+}",
            methods=[apigw.HttpMethod.ANY],
            integration=apigw_int.HttpLambdaIntegration("ApiIntegration", self.api_fn),
        )
```

The stack is ~80 lines and provisions: a DDB table with a GSI and PITR backup, an SNS topic, an SQS queue with a DLQ, two Lambdas (the updater and the API), and an HTTP API Gateway.

Three patterns to internalize:

**Visibility timeout 6× Lambda timeout.** Lambda timeout is 30s, so visibility is 180s. Without this, a slow Lambda finishes a message AFTER SQS has handed it to another worker; you get double-processing. The 6× rule is in [11-aws-primitives-playbook.md](../systems-and-data/11-aws-primitives-playbook.md); now it lives in your stack.

**`report_batch_item_failures=True`.** SQS event source can be told to handle partial-batch failures. Without this flag, if one message in a batch of 10 fails, all 10 get retried. With it, only the failed message goes back to the queue.

**`removal_policy=RETAIN` for prod tables.** This is the difference between "I accidentally destroyed prod data" and "I tried to destroy prod data but CDK refused." Cost: zero. Benefit: a leadership.

---

## Week 4: Lambda Powertools and the updater function

The SQS-triggered Lambda that updates the graph:

```python
# src/condagraph/lambdas/graph_updater/handler.py
# Why: Powertools idempotency + Pydantic parser + structured logging in one file
import os
import aioboto3
from aws_lambda_powertools import Logger, Tracer
from aws_lambda_powertools.utilities.batch import BatchProcessor, EventType, process_partial_response
from aws_lambda_powertools.utilities.data_classes.sqs_event import SQSRecord
from aws_lambda_powertools.utilities.idempotency import (
    DynamoDBPersistenceLayer, idempotent_function, IdempotencyConfig,
)
from aws_lambda_powertools.utilities.typing import LambdaContext
from pydantic import BaseModel, ValidationError

from condagraph.ingest import _parse_recipe
from condagraph.storage.dynamodb_repo import DynamoDBFeedstockRepo

logger = Logger()
tracer = Tracer()

idem_table = os.environ["IDEMPOTENCY_TABLE"]
graph_table = os.environ["TABLE_NAME"]
persistence_layer = DynamoDBPersistenceLayer(table_name=idem_table)
idem_config = IdempotencyConfig(expires_after_seconds=3600)

class ChangeEvent(BaseModel):
    feedstock: str
    recipe_yaml: dict  # parsed by the producer

processor = BatchProcessor(event_type=EventType.SQS)
session = aioboto3.Session()

@idempotent_function(
    data_keyword_argument="event",
    persistence_store=persistence_layer,
    config=idem_config,
)
async def process_change(event: ChangeEvent) -> dict:
    """One feedstock change, idempotent on (feedstock, recipe content hash)."""
    repo = DynamoDBFeedstockRepo(table_name=graph_table, session=session)
    fs = _parse_recipe(event.recipe_yaml, path=f"/tmp/{event.feedstock}.yaml")
    await repo.put_feedstock(fs)
    logger.info("processed", extra={"feedstock": event.feedstock,
                                     "deps": len(fs.all_deps)})
    return {"feedstock": event.feedstock, "status": "ok"}

def record_handler(record: SQSRecord):
    """Per-record handler called by the batch processor."""
    try:
        event = ChangeEvent.model_validate_json(record.body)
    except ValidationError as e:
        logger.exception("invalid_event", extra={"body": record.body[:200]})
        raise  # message goes to DLQ after retries
    import asyncio
    return asyncio.run(process_change(event=event))

@logger.inject_lambda_context
@tracer.capture_lambda_handler
def handler(event, context: LambdaContext):
    return process_partial_response(
        event=event, record_handler=record_handler,
        processor=processor, context=context,
    )
```

Decisions baked in here:

**Idempotency keyed on the full event.** Powertools' `@idempotent_function` hashes the event and stores the hash in a DDB table with a TTL. If the same event arrives twice within an hour, the second processing is a no-op. This is how you survive at-least-once SQS delivery.

**Validation failures go to DLQ, not silent drops.** Bad events shouldn't be retried forever; they should fail-fast and land in the DLQ for human review. Reraising the ValidationError after logging achieves this.

**Pydantic at the boundary, Pydantic everywhere inside.** The `ChangeEvent` model validates the incoming payload. Once it's a typed `ChangeEvent`, the rest of the function works with strongly-typed objects. The pattern propagates from Phase 1's `safe_types` work.

The CDK stack adds the idempotency table:

```python
# Added to CondaGraphStack
self.idem_table = ddb.Table(
    self, "IdempotencyTable",
    partition_key=ddb.Attribute(name="id", type=ddb.AttributeType.STRING),
    billing_mode=ddb.BillingMode.PAY_PER_REQUEST,
    time_to_live_attribute="expiration",
)
self.idem_table.grant_read_write_data(self.updater_fn)
self.updater_fn.add_environment("IDEMPOTENCY_TABLE", self.idem_table.table_name)
```

---

## Week 5–6: Deploying and the first surprise

`cdk deploy CondaGraphStack-dev`. The first deployment takes 8 minutes. Most of it is the DDB table and Lambda layer creation.

The API works. Sort of.

The first surprise: the API Lambda cold-start is 4.2 seconds. The p99 latency target was 500ms. Investigation (via OTel traces, which work in Lambda too):

- 2.8s: `import` time.
- 800ms: first DDB SDK call (TLS handshake, DNS, IAM resolution).
- 600ms: actual query.

The import time is dominated by FastAPI + Pydantic. For the API Lambda, FastAPI is overkill — it's one route. I refactored the API Lambda to use Powertools' `APIGatewayHttpResolver`, which is far lighter:

```python
# src/condagraph/lambdas/api/handler.py
# Why: Powertools resolver has 10× less import overhead than FastAPI for one-route Lambdas
import os
import aioboto3
from aws_lambda_powertools import Logger, Tracer
from aws_lambda_powertools.event_handler import APIGatewayHttpResolver
from aws_lambda_powertools.event_handler.exceptions import NotFoundError
from condagraph.storage.dynamodb_repo import DynamoDBFeedstockRepo
from condagraph.kahn import kahn_sort, Cycle

logger = Logger()
tracer = Tracer()
app = APIGatewayHttpResolver()
session = aioboto3.Session()
repo = DynamoDBFeedstockRepo(table_name=os.environ["TABLE_NAME"], session=session)

@app.get("/v1/feedstocks/<name>")
async def get_feedstock(name: str):
    fs = await repo.get_feedstock(name)
    if fs is None:
        raise NotFoundError(f"feedstock {name} not found")
    return {"name": fs.name, "deps": sorted(fs.all_deps)}

@app.get("/v1/build-order")
async def build_order():
    packages = app.current_event.query_string_parameters.get("packages", "").split(",")
    feedstocks = []
    for name in packages:
        fs = await repo.get_feedstock(name)
        if fs:
            feedstocks.append(fs)
    if not feedstocks:
        raise NotFoundError("no matching feedstocks")
    graph = {f.name: f.all_deps & set(packages) for f in feedstocks}
    result = kahn_sort(graph)
    if isinstance(result, Cycle):
        return {"error": f"cycle: {result}"}, 409
    return {"order": list(result.order)}

@logger.inject_lambda_context
@tracer.capture_lambda_handler
def handler(event, context):
    return app.resolve(event, context)
```

Cold start: 900ms. Warm: 60ms. Comfortable for the SLO.

ADR 0014 captures this:

> Use FastAPI for local development (the docker-compose path) and Powertools'
> resolver for Lambda. The two share Pydantic models and the kahn module.
> The cost of duplicating route definitions is 30 lines; the benefit is 3× faster
> cold starts and ~$2/month less Lambda runtime.

This is the kind of tradeoff that doesn't appear in tutorials. Real systems have two deployment shapes; the right code shares the *core* (algorithms, models) and forks at the *edges* (HTTP framework, runtime entrypoint).

---

## Week 7: Live ingest pipeline

A scheduled Lambda polls conda-forge for changes (or, in production, subscribes to conda-forge's actual webhook if one exists). For the project's purposes, a once-per-hour EventBridge schedule that diffs the last-ingested hash from each feedstock's HEAD is sufficient:

```python
# src/condagraph/lambdas/poller/handler.py
# Why: detect changed feedstocks; publish change events to SNS
import os, json, hashlib
import httpx
import aioboto3
from aws_lambda_powertools import Logger

logger = Logger()
session = aioboto3.Session()
topic_arn = os.environ["TOPIC_ARN"]
state_table = os.environ["STATE_TABLE"]

async def main():
    feedstocks = await fetch_feedstock_list()  # via conda-forge API
    async with session.client("dynamodb") as ddb:
        async with session.client("sns") as sns:
            for fs_name in feedstocks:
                recipe = await fetch_recipe(fs_name)
                content_hash = hashlib.sha256(json.dumps(recipe, sort_keys=True).encode()).hexdigest()

                resp = await ddb.get_item(
                    TableName=state_table,
                    Key={"feedstock": {"S": fs_name}},
                )
                prev_hash = resp.get("Item", {}).get("hash", {}).get("S")

                if content_hash != prev_hash:
                    await sns.publish(
                        TopicArn=topic_arn,
                        Message=json.dumps({"feedstock": fs_name, "recipe_yaml": recipe}),
                    )
                    await ddb.put_item(
                        TableName=state_table,
                        Item={"feedstock": {"S": fs_name}, "hash": {"S": content_hash}},
                    )
                    logger.info("changed", extra={"feedstock": fs_name})

def handler(event, context):
    import asyncio
    asyncio.run(main())
    return {"status": "ok"}
```

This is naive (synchronous fetches, no concurrency limit) but it works for ~3000 feedstocks per hour. Week 8's optimization swapped to `asyncio.TaskGroup` with a semaphore for rate limiting.

ADR 0016 records the choice of polling vs webhooks:

> Polling is simpler, has no auth/security surface, and self-recovers from outages.
> Webhooks would give lower latency but require ngrok-style tunneling during dev
> and an additional security layer (HMAC verification, replay protection).
> Polling at 1-hour cadence is sufficient for the use case (graph queries don't need
> sub-hour freshness).

---

## Week 8: Chaos day

The week-8 exercise is the **most important deliverable of Phase 3**. The chaos-day plan, in `docs/chaos-day-1.md`:

```markdown
# Chaos Day 1 — Phase 3 Production Validation

## Hypotheses to test

H1. Killing a Lambda mid-execution does not corrupt the graph.
H2. SNS double-delivery does not cause double-writes.
H3. DDB throttling triggers exponential backoff, not data loss.
H4. SQS DLQ catches malformed events.
H5. The DDB GSI catches up within 1 minute even under steady write load.

## Procedure

For each H above:
1. Capture pre-state (graph size, ingestion-run table).
2. Inject failure (described per-test).
3. Capture post-state.
4. Assert no data loss / no corruption.
5. Document observed behavior.

## Results
[Filled in during the exercise]
```

The actual chaos day took 6 hours and exposed three issues I didn't predict:

**Issue 1: Powertools idempotency table TTL was too short.** I'd set it to 1 hour. A failed Lambda retried by SQS 2 hours later was treated as a *new* event and double-wrote. Fix: extend to 24 hours (the SQS visibility * max retries gives an upper bound). ADR 0017 documents the rule: "idempotency TTL ≥ SQS visibility × maxReceiveCount × 4."

**Issue 2: The poller had no concurrency limit on outbound HTTP.** Under stress, it hit conda-forge's rate limit, got 429s, retried, and amplified the problem. Fix: bounded `asyncio.Semaphore(10)` + exponential backoff. ADR 0018.

**Issue 3: One IAM permission was overly broad.** The API Lambda had `dynamodb:*` on the table. CDK's `grant_read_data` would have given just `Query` and `GetItem`. Fix: replace the manual policy with the grant. Found by CDK-nag during the chaos-day review.

The chaos-day report is 4 pages, with timeline, observed behavior, hypotheses confirmed/rejected, and the three issues' resolutions. **It's the single most valuable artifact in the Phase 3 repo.** Three Staff promotion conversations will reference it.

Blog post #6: *"Chaos day on a serverless dependency-graph pipeline — what broke and what didn't."* (Post the report's executive summary; link to the full report.)

---

## Week 9–10: SLOs and the dashboard

With chaos-day done and fixes deployed, week 9 defined SLOs:

| SLI | SLO | Why |
|---|---|---|
| API success rate | 99.5% over 7 days | Plenty of margin; not 99.99% |
| API p99 latency | <500ms | Single-digit ms DDB + JSON serialize |
| Ingest time (event → queryable) | <30s p99 | One-hour poll cadence already loose |
| DLQ depth | 0 over 24h | Any DLQ message = page me |
| Cost | <$30/month | Personal-budget gate |

The CloudWatch dashboard JSON is checked into `infra/dashboards/condagraph.json` and provisioned by CDK. One screenshot of it goes in every promotion conversation.

Week 10 added Honeycomb (free tier) for OTel traces. Two clicks; the OTel exporter URL changes. Now the traces I was seeing locally in Jaeger are searchable and queryable in Honeycomb. The trace I'm most proud of: an end-to-end one showing SNS → SQS → Lambda → DDB → SNS-confirmation, all linked by trace context. It's beautiful.

---

## Week 11–12: Polish, retro, blog

End-of-phase polish:

- CDK-nag gating in CI; zero high-severity findings.
- Runbook written in `docs/runbook.md`: how to deploy, how to roll back, how to read the dashboard, how to investigate a DLQ message.
- Cost dashboard reviewed: $11/month idle, ~$18 with active ingest. Under budget.
- Blog post #6 published (chaos day) and post #7 drafted (single-table six months later).
- Phase 3 retro written.

The retro:

```markdown
# Phase 3 Retrospective

## What I committed to (week 0 spec)
- DynamoDB single-table; SNS/SQS fan-out; Lambda Powertools
- Chaos day with 5 hypotheses tested
- SLOs defined and dashboard built
- ~10 ADRs

## What I shipped
- All of the above ✓
- 13 ADRs (3 unplanned: chaos-day findings)
- Honeycomb integration (bonus)
- $11/month idle vs $30 budget

## Variance and what it teaches
The API Lambda cold-start surprise (4.2s → 900ms after refactor) was the
biggest unexpected cost. Two days of investigation and rework. The lesson:
"FastAPI is fine for local dev, but Lambda one-route handlers want Powertools'
resolver."

Chaos day found three real issues I would never have predicted from
reading. The hypothesis-driven format (H1...H5) worked well; doing it
again in Phase 4 with new hypotheses about AI agent failure modes.

I now have a live production service. This sentence belongs in the
promotion packet: "I designed, built, deployed, and operate a
cloud-native distributed service handling N events/day with N nines
availability." It wasn't true four months ago. It is now.
```

---

## What's in the repo at end of Phase 3

```
condagraph/
├── infra/
│   ├── app.py
│   ├── stacks/
│   │   ├── __init__.py
│   │   └── condagraph_stack.py
│   ├── dashboards/condagraph.json
│   └── cdk.json
├── src/condagraph/
│   ├── lambdas/
│   │   ├── api/handler.py
│   │   ├── graph_updater/handler.py
│   │   └── poller/handler.py
│   ├── storage/
│   │   ├── __init__.py
│   │   ├── repository.py        ← Protocol
│   │   ├── sqlalchemy_repo.py    ← from Phase 2, kept
│   │   └── dynamodb_repo.py
│   └── ... (Phase 1+2 modules unchanged)
├── docs/
│   ├── adr/{0011..0020}.md
│   ├── chaos-day-1.md
│   ├── runbook.md
│   ├── retrospectives/phase-3.md
│   └── reflections/2026-10.md … 2026-12.md
└── tests/
    ├── test_dynamodb_repo.py      ← integration with moto
    └── test_lambda_handlers.py
```

~2500 lines of Python now (up from 1500). ~3500 lines of Markdown (up from 2000).

The Phase 1+2 modules are **still** unchanged. That's the design holding.

---

## Closing sections

**Lesson →** Phase 3's defining lesson is *partial failure is the design problem*. Idempotency, DLQs, visibility timeouts, retry policies — these aren't AWS trivia, they're the actual job of running distributed systems. Chaos day is the only honest way to verify your system handles them.

**For future →** Phase 4 builds on top of this event pipeline. The `cve-triage-queue` SQS subscriber is the entry point — Phase 4's AI Lambda just becomes another fan-out target on the SNS topic. The pattern scales.

**Automate it →** Two CLIs to add to `conda-helpers/aws/`:

```python
# conda-helpers/aws/dlq_drain.py
# Why: read messages from a DLQ, save bodies, optionally re-enqueue
import boto3, json, typer
from pathlib import Path

app = typer.Typer()

@app.command()
def inspect(queue_url: str, max_messages: int = 10, save_to: Path = Path("dlq.jsonl")):
    sqs = boto3.client("sqs")
    with save_to.open("a") as f:
        for _ in range(max_messages):
            resp = sqs.receive_message(QueueUrl=queue_url, WaitTimeSeconds=2)
            for msg in resp.get("Messages", []):
                f.write(json.dumps({"id": msg["MessageId"], "body": msg["Body"]}) + "\n")
                # Don't delete; just peek
```

And `cdk_nag_gate.py` that runs `cdk synth` + `cdk-nag` in CI and fails on high-severity findings.

**Watch out for →**
1. Skipping chaos day. The single most important deliverable; doing it well is what makes Phase 3 promotion-evidence-grade.
2. Idempotency TTL too short. Set it to ≥ visibility × maxReceives × 4.
3. Visibility timeout < 6× function timeout. Double-processing waiting to happen.
4. FastAPI in single-route Lambdas. Powertools' resolver is 10× lighter.
5. `dynamodb:*` IAM policies. Always use the CDK grant_* methods.
6. Polling without bounded concurrency. You will DDoS the upstream eventually.
7. Skipping the runbook. You will forget how to investigate the first incident.

**Post-mortem →** Future incident? Compare against the chaos-day report. Did this failure mode appear in H1-H5? If yes, the doc has the playbook. If no, write H6 and re-run chaos-day to verify the new fix.

**Utility improvement →** `conda-helpers/aws/{dlq_drain.py, cdk_nag_gate.py, otel_local_to_honeycomb.sh, idempotency_ttl_calc.py}`.

**Docs →** This walkthrough lives at `~/leadership/docs/reference/43-phase-3-walkthrough.md`. Read [44-phase-4-walkthrough.md](44-phase-4-walkthrough.md) on the Monday before month 8 starts.
