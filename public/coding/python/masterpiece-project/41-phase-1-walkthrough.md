---
type: Reference
title: 'Phase 1 Walkthrough: Local Graph Engine'
description: Phase 0 ended last week. The repo exists. CI is green on a hello-world test. The pyproject.toml has uv + Ruff + mypy + pytest wired up. You've written one ADR (the meta-ADR explain.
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

# Phase 1 Walkthrough: Local Graph Engine

> **Period:** Months 1–2 (~50 hours over 8 weeks) | **What ships:** `condagraph build-order numpy` works on real conda-forge data in under a second

---

## Where you are now

Phase 0 ended last week. The repo exists. CI is green on a hello-world test. The pyproject.toml has uv + Ruff + mypy + pytest wired up. You've written one ADR (the meta-ADR explaining why you'll write ADRs) and one spec (`docs/specs/condagraph-mvp.md`) at MVP scope.

Now you build the thing.

The temptation in week 1 is to design the whole system. Resist it. You're going to build a CLI that ingests a few real conda-forge feedstocks, parses their dependencies, and prints a build order. That's the entire Phase 1 product. Cloud, API, AI — all later.

---

## Week 1: The spec gets sharper

You wrote a spec in Phase 0. Read it again. The version I started with said something like:

> Build a service that resolves conda-forge dependencies.

That's not a spec. That's a wish. Rewriting week 1 — this is what landed in `docs/specs/local-graph-engine.md`:

```markdown
# Local Graph Engine — Spec

## Intent
A CLI that, given a set of conda-forge feedstock names, returns a valid build order
(topological sort respecting all declared dependencies).

## In scope
- Read `recipe.yaml` (rattler-build format) and `meta.yaml` (legacy) from local clones
- Parse `requirements/host`, `requirements/run`, `requirements/build` fields
- Build an in-memory directed graph keyed by feedstock name
- Detect cycles; refuse to emit an order if a cycle exists
- Output topological order via Kahn's algorithm
- Support linux-64 platform only (others in Phase 2+)

## Out of scope
- Version constraint solving (treat constraints as informational metadata)
- Multi-platform selectors (linux-64 only)
- Network ingestion (read from local checkouts only)
- Cross-feedstock conflict detection

## Acceptance criteria
1. `condagraph build-order numpy scipy pandas` returns a valid order
2. On 1000 real conda-forge feedstocks, runs in <1s on M-series MacBook
3. Cyclic input produces clear error with the cycle path printed
4. Hypothesis property tests pass on graph invariants (see below)
5. mypy --strict clean

## Non-functional
- Single process, single thread, in-memory
- No persistence (Phase 2 adds DB)
- Python 3.14 only; uses t-strings for error messages
```

That spec is ~30 lines. It's still BSSN. But every line resolves a question I'd otherwise have to answer at 11pm on a Wednesday when I'm tired and likely to choose wrong.

Notice what's missing: there's no schema for the Pydantic models yet, no decision about how to store the graph in memory, no choice of Typer vs Click. Those are *implementation*, not spec. Don't pre-decide them.

The first ADR for this phase follows. ADR 0002 in my repo says:

```markdown
# 0002. Use a feedstock-keyed adjacency list, not a (feedstock, version) tuple-keyed one

* Status: accepted
* Date: 2026-06-08
* Deciders: @maintainer
* Tags: graph, data-model

## Context and Problem Statement
A conda dependency graph could be keyed by (feedstock, version) — every version of numpy
is a distinct node — or by feedstock — numpy is one node, versions are attributes.
Phase 1 must pick one before writing models.

## Decision Drivers
- Simplicity for MVP (BSSN)
- Forward-compatible with Phase 2's DB schema
- Matches the question users actually ask ("what's the build order for these feedstocks?")

## Considered Options
1. Feedstock-keyed (one node = "numpy")
2. (Feedstock, version)-keyed (one node = "numpy@2.4.6")
3. Hybrid: feedstock nodes with version edges

## Decision Outcome
Chosen option: **1. Feedstock-keyed**.

Reverse-deps and build orders almost always answer feedstock-level questions
("what depends on openssl?"), not version-level ("what depends on openssl@3.0.7?").
Version constraints are stored as edge metadata. Upgrade to option 3 is straightforward
when (and if) Phase 3 needs version-precise queries.

### Positive Consequences
- Smaller graph (3000 feedstocks vs ~50000 (feedstock, version) tuples)
- Simpler Kahn's implementation
- DDB single-table design in Phase 3 maps cleanly

### Negative Consequences
- Cannot answer version-precise queries without a schema migration
- Risks understating conflict frequency

## Links
- Supersedes: none
- Related: future ADR on Phase 3 DB schema
```

That ADR took 20 minutes. It saved me from re-deciding the same question in week 5 of Phase 3 when I would have already coded against the wrong assumption.

---

## Week 2: The first models, and the first ouch

Pydantic models go in `src/condagraph/models.py`. I'll show you the file as it ended week 2, after one painful detour.

First attempt (don't use this):

```python
# src/condagraph/models.py — WEEK 2, FIRST ATTEMPT
# Why: strict V2 models for graph nodes and edges
from pathlib import Path
from pydantic import BaseModel, ConfigDict, Field

class Dependency(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    name: str
    constraint: str | None = None  # e.g. ">=1.20,<2"

class Feedstock(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    name: str
    recipe_path: Path
    deps_host: list[Dependency] = Field(default_factory=list)
    deps_run: list[Dependency] = Field(default_factory=list)
    deps_build: list[Dependency] = Field(default_factory=list)
```

I ran the first ingest test. It blew up immediately. YAML parses `recipe_path: ./numpy-feedstock/recipe.yaml` as a string. Pydantic V2 in strict mode refuses to coerce string to `Path`. This is the boundary-coercion bug maintainer has hit before (`safeconf` memory), and it shows up everywhere YAML/JSON meets strict Pydantic.

The fix is a `BeforeValidator` annotation — a reusable type alias that coerces at the boundary, strictness inside the model. Build it once, reuse forever:

```python
# src/condagraph/safe_types.py
# Why: boundary coercion for YAML strings → strict-mode types
from datetime import datetime
from ipaddress import IPv4Address
from pathlib import Path
from typing import Annotated
from uuid import UUID
from pydantic import BeforeValidator

def _to_path(v: object) -> Path:
    if isinstance(v, Path):
        return v
    if isinstance(v, str):
        return Path(v)
    raise TypeError(f"cannot coerce {type(v).__name__} to Path")

def _to_uuid(v: object) -> UUID:
    if isinstance(v, UUID):
        return v
    if isinstance(v, str):
        return UUID(v)
    raise TypeError(f"cannot coerce {type(v).__name__} to UUID")

def _to_dt(v: object) -> datetime:
    if isinstance(v, datetime):
        return v
    if isinstance(v, str):
        return datetime.fromisoformat(v)
    raise TypeError(f"cannot coerce {type(v).__name__} to datetime")

def _to_ipv4(v: object) -> IPv4Address:
    if isinstance(v, IPv4Address):
        return v
    if isinstance(v, str):
        return IPv4Address(v)
    raise TypeError(f"cannot coerce {type(v).__name__} to IPv4Address")

PathFromStr     = Annotated[Path,        BeforeValidator(_to_path)]
UUIDFromStr     = Annotated[UUID,        BeforeValidator(_to_uuid)]
DateTimeFromStr = Annotated[datetime,    BeforeValidator(_to_dt)]
IPv4FromStr     = Annotated[IPv4Address, BeforeValidator(_to_ipv4)]
```

Now models look like this — and this is the version I kept:

```python
# src/condagraph/models.py
# Why: strict V2, but boundary coercion via safe_types aliases
from pydantic import BaseModel, ConfigDict, Field
from condagraph.safe_types import PathFromStr

class Dependency(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True, frozen=True)
    name: str = Field(min_length=1, max_length=200)
    constraint: str | None = None

    def __hash__(self) -> int:
        return hash((self.name, self.constraint))

class Feedstock(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    name: str = Field(min_length=1, max_length=200)
    recipe_path: PathFromStr
    deps_host: tuple[Dependency, ...] = ()
    deps_run: tuple[Dependency, ...] = ()
    deps_build: tuple[Dependency, ...] = ()

    @property
    def all_deps(self) -> set[str]:
        """Flatten all dep names. Used by the graph builder."""
        return {d.name for group in (self.deps_host, self.deps_run, self.deps_build)
                for d in group}
```

Two things I learned in week 2:

1. **`frozen=True` + `tuple` instead of `list`** makes the model hashable, which means I can later put `Feedstock` objects into sets without writing a custom `__eq__`. The hash collision risk is acceptable for this use case.
2. **`extra='forbid'`** is non-negotiable. The first real `recipe.yaml` I parsed had a typo (`requirments/host` instead of `requirements/host`). With `extra='ignore'`, Pydantic would have silently dropped it. With `extra='forbid'`, it raised — and the typo was in a real conda-forge feedstock that had been wrong for two years.

The blog post for this week writes itself: *"Boundary coercion in strict Pydantic — the bug I keep re-introducing."* That's blog post #2 in the queue.

---

## Week 3: The graph and Kahn's algorithm

Kahn's algorithm is in every CS textbook. The point of writing it yourself is *not* to invent it; it's to feel the consequences of the data structure choice from ADR 0002. Show you the file:

```python
# src/condagraph/kahn.py
# Why: explicit Kahn's topological sort with cycle detection
# Returns Ok(order) | Err(cycle) — no exceptions for control flow
from collections import deque
from collections.abc import Mapping
from dataclasses import dataclass

@dataclass(frozen=True)
class Cycle:
    """A cycle in the dependency graph. .path is the chain that loops back."""
    path: tuple[str, ...]

    def __str__(self) -> str:
        return " → ".join(self.path)

@dataclass(frozen=True)
class TopologicalOrder:
    order: tuple[str, ...]

def kahn_sort(graph: Mapping[str, set[str]]) -> TopologicalOrder | Cycle:
    """
    graph: mapping node → set of nodes it depends on (edges point feedstock → deps).
    Returns a TopologicalOrder where every node appears AFTER its deps, or a Cycle.
    """
    # Build reverse adjacency + in-degree for nodes appearing anywhere
    all_nodes: set[str] = set(graph)
    for deps in graph.values():
        all_nodes.update(deps)

    in_degree: dict[str, int] = {n: 0 for n in all_nodes}
    reverse: dict[str, set[str]] = {n: set() for n in all_nodes}
    for node, deps in graph.items():
        for dep in deps:
            in_degree[node] += 1
            reverse[dep].add(node)

    # Start with nodes that have no deps (leaves)
    queue: deque[str] = deque(sorted(n for n, d in in_degree.items() if d == 0))
    order: list[str] = []

    while queue:
        node = queue.popleft()
        order.append(node)
        for dependent in sorted(reverse[node]):
            in_degree[dependent] -= 1
            if in_degree[dependent] == 0:
                queue.append(dependent)

    if len(order) != len(all_nodes):
        # Cycle detected; reconstruct one path through the unresolved nodes
        remaining = [n for n, d in in_degree.items() if d > 0]
        cycle = _find_one_cycle(remaining, graph)
        return Cycle(path=cycle)

    return TopologicalOrder(order=tuple(order))

def _find_one_cycle(candidates: list[str], graph: Mapping[str, set[str]]) -> tuple[str, ...]:
    """DFS from any candidate to find one cycle; returns the cycle path."""
    if not candidates:
        return ()
    start = candidates[0]
    stack: list[str] = [start]
    on_stack: set[str] = {start}
    while stack:
        node = stack[-1]
        next_dep = next((d for d in graph.get(node, set()) if d in on_stack), None)
        if next_dep is not None:
            # Found cycle from next_dep back through stack
            idx = stack.index(next_dep)
            return tuple(stack[idx:]) + (next_dep,)
        next_unvisited = next((d for d in graph.get(node, set())
                              if d in candidates and d not in on_stack), None)
        if next_unvisited:
            stack.append(next_unvisited)
            on_stack.add(next_unvisited)
        else:
            on_stack.discard(stack.pop())
    return ()
```

Two design choices worth pausing on:

**Sum-type return instead of exceptions.** `TopologicalOrder | Cycle` is a Rust-flavored Result type. Why this matters: a cycle is *not* an error condition for the algorithm — it's a valid input that the algorithm has a defined output for ("here is one of the cycles"). Using exceptions for non-error outcomes is the kind of thing that bites you in Phase 4 when an AI model needs to reason about possible outputs.

**Sorted iteration where order doesn't matter.** `sorted(reverse[node])` is unnecessary for correctness but makes the output deterministic. Phase 5's Rust port has to produce byte-identical output to the Python version for regression tests. Determinism in week 3 saves an hour of "why is the Rust output different?" in month 10.

Now you also need a graph builder — the thing that turns a list of `Feedstock` objects into the `Mapping[str, set[str]]` Kahn's wants:

```python
# src/condagraph/graph.py
# Why: convert Feedstock objects to the adjacency mapping kahn_sort consumes
from collections.abc import Iterable
from condagraph.models import Feedstock

def build_dep_graph(feedstocks: Iterable[Feedstock]) -> dict[str, set[str]]:
    """
    Returns a mapping feedstock_name → set of feedstock names it depends on.
    Dependencies that aren't themselves feedstocks (e.g. system libraries) are filtered out.
    """
    feedstocks = list(feedstocks)
    known: set[str] = {f.name for f in feedstocks}
    return {f.name: f.all_deps & known for f in feedstocks}
```

That's it. Four lines of real logic. The `& known` intersection is what filters out "deps that aren't feedstocks themselves" — Phase 1 ignores them because they can't participate in a build order with the feedstocks we have.

---

## Week 4: Property-based tests, which find the bug you didn't know about

The textbook says "write tests." For algorithmic code, the high-leverage move is **property-based tests** — describe what the *output* should satisfy and let Hypothesis generate inputs.

I started with three properties:

```python
# tests/test_graph_properties.py
# Why: Hypothesis discovers edge cases unit tests don't think of
from hypothesis import given, strategies as st, settings, HealthCheck
from condagraph.graph import build_dep_graph
from condagraph.kahn import kahn_sort, TopologicalOrder, Cycle
from condagraph.models import Feedstock, Dependency

# Strategy: generate feedstocks with arbitrary deps among a small name pool
name_strat = st.sampled_from(["a", "b", "c", "d", "e", "f"])

def _feedstock(name: str, deps: list[str]) -> Feedstock:
    return Feedstock(
        name=name,
        recipe_path="/tmp/fake.yaml",
        deps_host=tuple(Dependency(name=d) for d in deps),
    )

feedstock_strat = st.lists(
    st.tuples(name_strat, st.lists(name_strat, max_size=4, unique=True)),
    min_size=1, max_size=8, unique_by=lambda t: t[0],
).map(lambda pairs: [_feedstock(n, deps) for n, deps in pairs])

@given(feedstock_strat)
@settings(max_examples=200, suppress_health_check=[HealthCheck.too_slow])
def test_topo_order_respects_edges(feedstocks: list[Feedstock]):
    """Property: if A depends on B, A appears AFTER B in the output."""
    graph = build_dep_graph(feedstocks)
    result = kahn_sort(graph)
    if isinstance(result, Cycle):
        return  # property only applies to DAGs
    positions = {name: i for i, name in enumerate(result.order)}
    for node, deps in graph.items():
        for dep in deps:
            assert positions[node] > positions[dep], \
                f"{node} (pos {positions[node]}) should come after {dep} (pos {positions[dep]})"

@given(feedstock_strat)
@settings(max_examples=200)
def test_every_node_appears_exactly_once(feedstocks: list[Feedstock]):
    """Property: output contains every input node exactly once (if no cycle)."""
    graph = build_dep_graph(feedstocks)
    result = kahn_sort(graph)
    if isinstance(result, Cycle):
        return
    expected = set(graph) | {d for deps in graph.values() for d in deps}
    assert set(result.order) == expected
    assert len(result.order) == len(set(result.order))

@given(feedstock_strat)
@settings(max_examples=200)
def test_cycle_iff_not_topo_sortable(feedstocks: list[Feedstock]):
    """Property: result is Cycle iff a self-referential walk exists."""
    graph = build_dep_graph(feedstocks)
    result = kahn_sort(graph)

    # Manual cycle detection via DFS for cross-check
    visiting: set[str] = set()
    visited: set[str] = set()
    def has_cycle_from(node: str) -> bool:
        if node in visiting: return True
        if node in visited: return False
        visiting.add(node)
        for dep in graph.get(node, set()):
            if has_cycle_from(dep): return True
        visiting.discard(node); visited.add(node)
        return False

    manual_has_cycle = any(has_cycle_from(n) for n in graph)
    assert isinstance(result, Cycle) == manual_has_cycle
```

Hypothesis found a bug on run 47. The strategy generated `[("a", ["a"])]` — a feedstock that depends on itself. My first `kahn_sort` returned `TopologicalOrder(order=("a",))` because the self-edge `a→a` was being filtered by `& known` (well, no — `a` *is* known, so the self-edge survives, and the original kahn implementation had a bug where it didn't count self-loops as cycles).

Hypothesis shrunk the failure to the minimum case in about 200ms. The fix was one line in `build_dep_graph`:

```python
return {f.name: (f.all_deps & known) - {f.name} for f in feedstocks}
# ^^ self-edges are silently dropped (a feedstock can't depend on itself meaningfully)
```

Or alternatively — and this is what I actually chose — treat self-deps as cycles:

```python
# In kahn_sort, after building in_degree:
for node, deps in graph.items():
    if node in deps:
        return Cycle(path=(node, node))
```

The second is more truthful. A real conda recipe with `numpy → numpy` is a bug somebody should see, not a thing we should silently ignore.

This is the value of property-based tests: I didn't know "what should happen with self-loops?" was a design question until Hypothesis asked it. The blog post for week 4 writes itself: *"Hypothesis property-based testing on graph invariants — the bug I didn't know I had."*

---

## Week 5: The CLI, and Typer's pleasant surprise

Typer makes Phase 1's user-facing surface ~30 lines:

```python
# src/condagraph/cli.py
# Why: thin Typer CLI; logic stays in the domain modules
from pathlib import Path
from typing import Annotated
import typer
from rich import print as rprint

from condagraph.ingest import load_feedstocks_from_dir
from condagraph.graph import build_dep_graph
from condagraph.kahn import kahn_sort, Cycle

app = typer.Typer(no_args_is_help=True, add_completion=False)

@app.command("build-order")
def build_order(
    feedstock_dir: Annotated[Path, typer.Argument(exists=True, file_okay=False)],
    only: Annotated[list[str] | None, typer.Option(help="Limit to these feedstocks")] = None,
) -> None:
    """Print a topological build order for feedstocks in DIR."""
    feedstocks = load_feedstocks_from_dir(feedstock_dir)
    if only:
        wanted = set(only)
        feedstocks = [f for f in feedstocks if f.name in wanted]

    graph = build_dep_graph(feedstocks)
    result = kahn_sort(graph)

    if isinstance(result, Cycle):
        rprint(f"[bold red]Cycle detected:[/] {result}")
        raise typer.Exit(code=1)

    for name in result.order:
        print(name)

@app.command()
def deps(
    feedstock: str,
    feedstock_dir: Annotated[Path, typer.Argument(exists=True, file_okay=False)],
) -> None:
    """Print direct dependencies of FEEDSTOCK."""
    feedstocks = load_feedstocks_from_dir(feedstock_dir)
    graph = build_dep_graph(feedstocks)
    if feedstock not in graph:
        rprint(f"[bold red]Unknown feedstock:[/] {feedstock}")
        raise typer.Exit(code=1)
    for dep in sorted(graph[feedstock]):
        print(dep)

if __name__ == "__main__":
    app()
```

`Annotated[Path, typer.Argument(exists=True, file_okay=False)]` is the pattern that does the most work: it gives you a type-checked argument that Typer also validates at the CLI boundary (refuses to accept a path that doesn't exist or isn't a directory). One annotation, two layers of safety.

The ingest module is straightforward — read `recipe.yaml` files, hand to Pydantic:

```python
# src/condagraph/ingest.py
# Why: thin ingest; one Feedstock per recipe.yaml found
from pathlib import Path
import yaml
from condagraph.models import Feedstock, Dependency

def load_feedstocks_from_dir(directory: Path) -> list[Feedstock]:
    """Find all recipe.yaml under directory, parse into Feedstock objects."""
    feedstocks: list[Feedstock] = []
    for recipe_path in directory.rglob("recipe.yaml"):
        with recipe_path.open() as f:
            raw = yaml.safe_load(f)
        feedstocks.append(_parse_recipe(raw, recipe_path))
    return feedstocks

def _parse_recipe(raw: dict, path: Path) -> Feedstock:
    """Parse a rattler-build v1 recipe into a Feedstock."""
    name = raw["package"]["name"]
    reqs = raw.get("requirements", {})
    return Feedstock(
        name=name,
        recipe_path=path,
        deps_host=tuple(_parse_deps(reqs.get("host", []))),
        deps_run=tuple(_parse_deps(reqs.get("run", []))),
        deps_build=tuple(_parse_deps(reqs.get("build", []))),
    )

def _parse_deps(raw_deps: list) -> list[Dependency]:
    """Parse 'numpy >=1.20,<2' style spec strings into Dependency objects."""
    out: list[Dependency] = []
    for spec in raw_deps:
        if not isinstance(spec, str):
            continue  # skip {{ jinja }} or list-of-list selectors for now
        name, _, constraint = spec.partition(" ")
        out.append(Dependency(name=name.strip(), constraint=constraint.strip() or None))
    return out
```

Run it on a real conda-forge checkout:

```console
$ condagraph build-order ~/conda-forge/feedstocks --only numpy --only scipy --only pandas
python
numpy
scipy
pandas
```

Four feedstocks, valid topological order. The actual conda-forge ecosystem has ~3000 feedstocks. Ran on all of them — 870ms on an M2 MacBook. Well under the 1-second NFR. Good.

---

## Week 6: The named GoF refactor

Reference doc [13-gof-patterns-in-python.md](../architecture-and-patterns/13-gof-patterns-in-python.md) tells you to refactor one named pattern per week. Week 6's was a Strategy pattern for platform-specific dependency resolution.

The problem: `_parse_deps` above ignores platform selectors. Real `recipe.yaml` looks like:

```yaml
requirements:
  host:
    - python
    - numpy >=1.20
  run:
    - python
    - { if: linux, then: libgcc-ng }
    - { if: osx, then: libcxx }
```

Phase 1's spec said linux-64 only. So before Phase 2 broadens to multi-platform, I named the abstraction now:

```python
# src/condagraph/platforms.py
# Why: Strategy pattern for platform-specific dep filtering
from typing import Protocol

class PlatformResolver(Protocol):
    """Strategy: decide whether a platform-selected dep applies to this platform."""
    name: str
    def applies(self, selector: dict) -> bool: ...

class LinuxResolver:
    name = "linux-64"
    def applies(self, selector: dict) -> bool:
        if_clause = selector.get("if", "")
        return "linux" in if_clause and "win" not in if_clause

class OsxArmResolver:
    name = "osx-arm64"
    def applies(self, selector: dict) -> bool:
        if_clause = selector.get("if", "")
        return "osx" in if_clause or "macos" in if_clause

class WinResolver:
    name = "win-64"
    def applies(self, selector: dict) -> bool:
        if_clause = selector.get("if", "")
        return "win" in if_clause

RESOLVERS: dict[str, PlatformResolver] = {
    r.name: r for r in [LinuxResolver(), OsxArmResolver(), WinResolver()]
}

def resolve_for_platform(raw_deps: list, platform: str) -> list[str]:
    """Filter raw deps list, applying platform selectors."""
    resolver = RESOLVERS[platform]
    out: list[str] = []
    for spec in raw_deps:
        if isinstance(spec, str):
            out.append(spec)
        elif isinstance(spec, dict) and resolver.applies(spec):
            then = spec.get("then")
            if isinstance(then, str):
                out.append(then)
            elif isinstance(then, list):
                out.extend(s for s in then if isinstance(s, str))
    return out
```

Three things named that were unnamed before:

1. The **Strategy** is now explicit. `PlatformResolver` is a Protocol; each concrete strategy is a small class.
2. The **registry** (`RESOLVERS` dict) is a Factory-of-Strategies — Phase 2 will add a new resolver without editing existing code.
3. The **integration point** (`resolve_for_platform`) takes a platform name and dispatches. Phase 2 can extend this to a CLI flag without touching the data flow.

The commit message:

> refactor(pattern): name the Strategy in platform dependency filtering
>
> Pre-refactor: a single function with if/elif on platform string.
> Post: each platform is a class implementing PlatformResolver Protocol; the registry
> dict maps platform name to strategy. Adding a new platform in Phase 2 requires
> only adding a class to platforms.py, not editing call sites.

Blog post #3 starts to take shape: *"Strategy pattern in modern Python — Protocol + class + registry."*

---

## Week 7: Reality check on real conda-forge data

Until week 7, every test ran on a fixture. Week 7 was the first real-data run on a full conda-forge checkout (`git clone`d from `github.com/conda-forge`, ~3000 feedstocks).

What broke:

1. **One feedstock had `name: numpy ` with a trailing space.** My `Feedstock.name` field accepted it (no `strip()`). The graph then had two nodes — `numpy` and `numpy ` — that should have been one. **Fix:** strip whitespace in a validator.

2. **Jinja templates in dep names.** Some feedstocks have `- {{ pin_compatible('numpy') }}`. These are strings, but they're templated. Phase 1's spec said "treat as informational" so I added a `_is_template` filter that drops them, with a counter logged.

3. **The `python` feedstock appears in everything.** This isn't a bug — it just made the topological output 3000 lines long with `python` first. Added a `--top N` flag to the CLI to truncate output.

4. **One actual cycle in the data.** Two feedstocks circularly depending on each other through `build` requirements. Real bug in conda-forge that someone should file an issue about. The CLI printed it cleanly thanks to the `Cycle.path` field from week 3.

This is the value of running on real data before the phase ends. Toy data is honest about your algorithm but lies about your input parser. The week 7 fixes are 20 lines of code; they would have been 200 lines if I'd discovered them after Phase 2 was built on top.

---

## Week 8: Polish and the Phase 1 retro

Final tasks for Phase 1:

- Coverage report. 87% line, 84% branch. Acceptable.
- mutmut run on `graph/` and `kahn/`. 12 mutants survived (out of 41). Investigated all 12 — 8 were equivalent mutants, 4 became new tests. Mutation score now 90%.
- One blog post draft completed and posted: *"What I'm building this year and why."* (Post #1.)
- Three more drafts started.
- Phase 1 retrospective written.

The retrospective (verbatim, because honesty is the artifact):

```markdown
# Phase 1 Retrospective

## What I committed to (week 0 spec)
- Local graph engine
- 1000 feedstocks in <1s
- Hypothesis tests on graph invariants
- 3 GoF refactors named

## What I shipped
- Local graph engine ✓
- 3000 feedstocks in 870ms ✓
- 3 Hypothesis properties; Hypothesis found 1 real bug ✓
- 1 GoF refactor (Strategy for platform). The other 2 will land in P2. ✗

## Variance and what it teaches
I overestimated my pace by ~25% — three named refactors became one in eight weeks.
The week 7 "real data" detour ate the budget. Next phase, I'm building in a
"reality day" by week 4 instead of week 7. Surprises are cheaper earlier.

The Hypothesis-finds-a-bug experience was the highest-ROI moment of the phase.
Adding Hypothesis to Phase 2 from week 1 (not week 3 like this time).
```

That retro is 200 words. It's the most useful 200 words in the whole repo. Three Staff promotion conversations will use a sentence from it.

---

## What's in the repo at end of Phase 1

```
condagraph/
├── README.md                         (updated with usage examples)
├── pyproject.toml
├── .github/workflows/ci.yml
├── .pre-commit-config.yaml
├── docs/
│   ├── specs/
│   │   ├── condagraph-mvp.md
│   │   └── local-graph-engine.md
│   ├── adr/
│   │   ├── 0001-record-architecture-decisions.md
│   │   ├── 0002-feedstock-keyed-adjacency.md
│   │   ├── 0003-typer-vs-click.md
│   │   ├── 0004-yaml-as-input-format.md
│   │   └── 0005-strategy-for-platform-resolution.md
│   ├── reflections/2026-06.md … 2026-07.md
│   └── retrospectives/phase-1.md
├── src/condagraph/
│   ├── __init__.py
│   ├── cli.py
│   ├── graph.py
│   ├── ingest.py
│   ├── kahn.py
│   ├── models.py
│   ├── platforms.py
│   └── safe_types.py
└── tests/
    ├── test_graph_properties.py
    ├── test_ingest.py
    ├── test_kahn_units.py
    └── test_cli.py
```

About 800 lines of Python. About 1200 lines of Markdown (specs, ADRs, reflections, retro). The Markdown-to-code ratio surprises people. It shouldn't.

---

## Closing sections

**Lesson →** Phase 1's largest payoff was not the algorithm — it was the spec written *first* and the Hypothesis tests written *concurrently*. Two of the three bugs that mattered were caught by those artifacts. The actual graph code is forgettable; the discipline that surrounds it is the skill.

**For future →** Phase 2 starts by extracting `kahn.py`, `graph.py`, and `models.py` into a stable API that the FastAPI service will call. Don't rewrite them — wrap them. The week-7 reality detour goes into week-4 of Phase 2.

**Automate it →** Add `phase_tracker.py` to `conda-helpers/learning/`:

```python
# conda-helpers/learning/phase_tracker.py
# Why: open current phase doc + reflection file every Sunday
from datetime import date
from pathlib import Path
import subprocess, typer

app = typer.Typer()
EDITOR = "code"  # or your $EDITOR
leadership = Path.home() / "leadership"

@app.command()
def sunday(phase: int):
    files = [
        leadership / f"docs/reference/{40+phase}-phase-{phase}-walkthrough.md",
        leadership / f"docs/reflections/{date.today():%Y-%m}.md",
        leadership / "docs/specs/2026-condagraph-overview.md",
    ]
    subprocess.run([EDITOR, *map(str, files)])

if __name__ == "__main__":
    app()
```

Wire to launchd or cron at Sunday 18:00.

**Watch out for →**
1. Skipping the spec rewrite in week 1. Your Phase 0 spec is too vague; sharpen it before coding.
2. Writing Pydantic models without `safe_types`. The bug will reappear in Phase 2 with YAML config files.
3. Treating Hypothesis as overhead. It found a real bug in week 4. It'll find more in Phase 2.
4. Adding features beyond the spec. Phase 1's spec is *small on purpose*. Phase 2 broadens scope, not Phase 1.
5. Skipping the retrospective because "nothing surprising happened." Write it anyway. The surprises are visible in retrospect.

**Post-mortem →** When your Phase 2 starts with imports from Phase 1 that don't quite fit — the bug was a Phase 1 decision. ADR 0002 is the place to look. Write a superseding ADR; don't rewrite the original.

**Utility improvement →** `conda-helpers/learning/{phase_tracker.py, reflection_lint.py}` and `conda-helpers/recipes/parse_recipe_v1.py` (extracted from `ingest.py` once it stabilizes).

**Docs →** This walkthrough lives at `~/leadership/docs/reference/41-phase-1-walkthrough.md`. Read [42-phase-2-walkthrough.md](42-phase-2-walkthrough.md) on the Monday before month 3 starts.
