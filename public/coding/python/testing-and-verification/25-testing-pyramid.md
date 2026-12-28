---
type: Reference
title: Testing Pyramid for Python (2026)
description: 'Why → Most Python codebases have unit tests and nothing else. The pyramid is where Staff-Engineer judgment shows: pick the right layer for the risk, not all layers for all risks.'
tags:
- tqr
- coding
- python
- testing-and-verification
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

# Testing Pyramid for Python (2026)

> **Scope:** Unit + property-based (Hypothesis), contract (schemathesis, pact-python), component (testcontainers), mutation (mutmut, cosmic-ray), BDD.

**Why →** Most Python codebases have unit tests and nothing else. The pyramid is where Staff-Engineer judgment shows: pick the right layer for the risk, not all layers for all risks.

---

## The pyramid (decision-ready)

| Layer | Tool | Why for maintainer |
|---|---|---|
| Unit | pytest + Hypothesis | Property-based for graph invariants |
| Component | pytest + testcontainers | Real Postgres/Redis, no mocks |
| Contract (API) | schemathesis | Auto-generated from OpenAPI |
| Contract (consumer) | pact-python | Service-to-service stability |
| Mutation | mutmut | Confirm tests catch real bugs |
| BDD (if org requires) | pytest-bdd | pytest-native Gherkin |
| E2E | Playwright | Last resort, expensive |

---

## Current versions (May 2026)

| Tool | Version |
|---|---|
| Hypothesis | 6.153.5 |
| schemathesis | 4.18.5 |
| pact-python | 3.4.0 (Rust FFI core) |
| testcontainers-python | 4.14.2 |
| mutmut | 3.5.0 |
| cosmic-ray | 8.4.6 |
| pytest-bdd | 8.1.0 (Cucumber gherkin-official parser) |

---

## Unit + property-based (Hypothesis)

```python
# tests/test_graph.py
# Why: properties catch edge cases unit examples don't think of
from hypothesis import given, strategies as st, settings, HealthCheck
from src.graph import topological_sort, has_cycle

@given(edges=st.lists(st.tuples(st.text(min_size=1), st.text(min_size=1)), max_size=20))
def test_topo_sort_is_valid_when_acyclic(edges):
    if has_cycle(edges):
        return  # property only applies to DAGs
    order = topological_sort(edges)
    for src, dst in edges:
        assert order.index(src) < order.index(dst), \
            f"{src} should appear before {dst}"
```

**Hypothesis Stateful Testing** for state machines (graph mutation):

```python
# tests/test_graph_stateful.py
# Why: stateful testing finds sequences of operations that break invariants
from hypothesis.stateful import RuleBasedStateMachine, rule, invariant

class GraphMachine(RuleBasedStateMachine):
    def __init__(self):
        super().__init__()
        self.graph = Graph()

    @rule(name=st.text(min_size=1))
    def add_node(self, name): self.graph.add(name)

    @rule(src=st.text(min_size=1), dst=st.text(min_size=1))
    def add_edge(self, src, dst): self.graph.connect(src, dst)

    @invariant()
    def acyclic(self): assert not self.graph.has_cycle()

TestGraph = GraphMachine.TestCase
```

---

## Contract testing — schemathesis (OpenAPI-driven)

**schemathesis 4.0 (2025) rewrite** added a "coverage phase" generating edge cases (empty strings, large arrays, deep enums).

```bash
# Why: tests every endpoint declared in the OpenAPI spec automatically
schemathesis run --checks all --hypothesis-suppress-health-check=filter_too_much \
  http://localhost:8000/openapi.json
```

Wire into CI: schemathesis fails when response shape doesn't match declared schema or unexpected 500s appear.

---

## Component tests — testcontainers (real Postgres, not SQLite)

```python
# tests/conftest.py
# Why: real Postgres catches type-coercion bugs that SQLite hides
import pytest
from testcontainers.postgres import PostgresContainer

@pytest.fixture(scope="session")
def postgres():
    with PostgresContainer("postgres:17-alpine") as pg:
        yield pg.get_connection_url().replace("psycopg2", "asyncpg")

@pytest.fixture
async def db_engine(postgres):
    engine = create_async_engine(postgres)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()
```

---

## Consumer-driven contracts (pact-python 3.x)

**pact-python 3.0 (Oct 2025)** is a ground-up rewrite on Rust FFI; defaults to Pact spec v4.

```python
# tests/contracts/test_feedstock_consumer.py
# Why: consumer asserts what it needs; producer verifies against that pact
from pact import Consumer, Provider

pact = Consumer("conda-graph-ui").has_pact_with(Provider("conda-graph-api"))

with pact:
    pact.given("feedstock numpy exists") \
        .upon_receiving("a request for numpy") \
        .with_request("GET", "/feedstocks/numpy") \
        .will_respond_with(200, body={"name": "numpy", "version": "2.4.6"})

    response = httpx.get(f"{pact.uri}/feedstocks/numpy")
    assert response.json()["name"] == "numpy"
```

---

## Mutation testing — confirms your tests actually catch bugs

```bash
# Why: mutmut mutates code; if tests still pass, tests are weak
mutmut run --paths-to-mutate=src/
mutmut results
mutmut show <id>  # inspect surviving mutants
```

**mutmut 3.x** adds `mutate_only_covered_lines` (skips uncovered lines) and uses mypy/pyrefly to filter invalid mutants.

Target: **>80% mutation score** on critical modules (graph engine, validation).

---

## Coverage with branches

```toml
# pyproject.toml
[tool.coverage.run]
source = ["src"]
branch = true
parallel = true

[tool.coverage.report]
fail_under = 85
exclude_lines = ["pragma: no cover", "raise NotImplementedError"]
```

`pytest --cov=src --cov-branch --cov-report=term-missing`.

---

## Async-test patterns

```python
# pyproject.toml
[tool.pytest.ini_options]
asyncio_mode = "auto"  # @pytest.mark.asyncio no longer needed
```

```python
# Why: anyio over asyncio fixture lets tests work with both backends
import pytest

@pytest.fixture(params=["asyncio"])
def anyio_backend(request):
    return request.param

async def test_concurrent_fetches(http_client):
    async with anyio.create_task_group() as tg:
        for url in urls:
            tg.start_soon(http_client.get, url)
```

---

## What NOT to test (BSSN)

- Third-party libraries (Pydantic, FastAPI, SQLAlchemy). They have their own tests.
- Generated code (OpenAPI clients, Pydantic from schema). The generator is the test.
- Trivial getters/setters. The compiler/type-checker is the test.
- Implementation details. Test behavior, not internals.

---

## Closing sections

**Lesson →** The pyramid is a budget, not a checklist. Spend it on property-based + contract layers; they catch the bugs your unit tests can't imagine and your E2E tests can't reproduce.

**For future →** When the conda graph service has 10+ endpoints, schemathesis + pact-python pay back hours per week. Adopt them at the 5-endpoint mark.

**Automate it →** `conda-helpers/testing/mutation_baseline.py` — runs mutmut; compares to last baseline; flags newly surviving mutants in CI.

**Watch out for →**
1. Testing implementation details. Refactors will break tests for no reason.
2. SQLite where you'll deploy Postgres. Different SQL dialect, different bugs.
3. Skipping mutation testing because "coverage is at 90%." 90% coverage with 30% mutation score is a false sense of safety.
4. Test fixtures that mutate global state. Parallel tests will be flaky.

**Post-mortem →** Flaky test? Test order? Shared fixtures? Time-based assertions? Real-network calls? Each is fixable in one change.

**Utility improvement →** `conda-helpers/testing/{mutation_baseline.py, schemathesis_runner.py, hypothesis_stateful_helpers.py}`.

**Docs →** This playbook lives at `~/leadership/docs/reference/25-testing-pyramid.md`.
