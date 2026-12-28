---
type: Reference
title: Formal Verification with AI Assistance (2026)
description: Why → Kleppmann's Dec 2025 post argues AI will make formal verification mainstream because LLMs can write proofs humans wouldn't bother with — and AI-generated code needs verificat.
tags:
- tqr
- coding
- python
- ai-engineering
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

# Formal Verification with AI Assistance (2026)

> **Scope:** Kleppmann's prediction, CrossHair, Hypothesis stateful, icontract/deal, Dafny/Lean/F* horizon.

**Why →** Kleppmann's Dec 2025 post argues AI will make formal verification mainstream because LLMs can write proofs humans wouldn't bother with — and AI-generated code *needs* verification because humans can't review it all. This is the "10× engineer" horizon for systems work.

---

## The argument (Kleppmann, Dec 8, 2025)

1. LLMs make verification-language barrier (Dafny, F*, Lean, Verus, Nagini) practical for everyday code.
2. AI-generated code needs verification *more*, not less, because humans can't review it all.
3. The combination is mainstream-able for the first time.

Full post: https://martin.kleppmann.com/2025/12/08/ai-formal-verification.html

---

## What "formal verification" means here

A spectrum, not a binary:

| Level | What you write | What you check | Tools |
|---|---|---|---|
| **Tests** | Examples | Specific cases | pytest |
| **Property-based** | Invariants | Random inputs | Hypothesis |
| **Symbolic execution** | Contracts | All paths to depth N | CrossHair |
| **Lightweight formal** | Contracts + types | Type-level proofs | mypy strict, refinement types |
| **Heavy formal** | Math specs | Total correctness | Dafny, Lean 4, F*, Verus |

Each step up costs more upfront, gives stronger guarantees.

---

## Pragmatic 2026 stack for Python

### 1. Hypothesis (property-based) — start here

See [25-testing-pyramid.md](../testing-and-verification/25-testing-pyramid.md). Property tests cost ~3× unit-test effort, catch ~30× more bugs.

### 2. icontract or deal — design by contract

```python
# pet-project/graph/topo.py
# Why: icontract preconds/postconds at function boundaries; reads as docs
from icontract import require, ensure
from typing import Sequence

@require(lambda edges: all(len(e) == 2 for e in edges))
@ensure(lambda result, edges: len(result) == len({n for e in edges for n in e}))
def topological_sort(edges: Sequence[tuple[str, str]]) -> list[str]:
    """Returns vertices in topological order."""
    ...
```

`deal` adds automatic test generation via Hypothesis.

### 3. CrossHair — symbolic execution for Python

```python
# Why: CrossHair finds counterexamples to contracts via Z3
# Run: crosshair check pet-project/graph/topo.py
from typing import List

def transitive(edges: List[tuple]) -> List[tuple]:
    """
    post: all((a, c) in __return__ for (a, b) in __old__.edges
                                    for (b2, c) in __old__.edges if b == b2)
    """
    ...
```

CrossHair finds inputs where the postcondition fails. Where Hypothesis tries randomly, CrossHair tries *systematically* using Z3.

GitHub: https://github.com/pschanely/CrossHair

### 4. Type system as lightweight proof

```python
# Why: NewType + Literal at boundaries proves "this string came from validation"
from typing import NewType, Literal

ValidatedPackage = NewType("ValidatedPackage", str)
Platform = Literal["linux-64", "osx-arm64", "win-64"]

def validate_pkg(name: str) -> ValidatedPackage:
    if not name.isascii() or " " in name:
        raise ValueError(f"invalid: {name}")
    return ValidatedPackage(name)

def install(pkg: ValidatedPackage, platform: Platform) -> None:
    # type-checker proves pkg passed through validate_pkg
    ...
```

Free with `mypy --strict` or `ty`. The "cheapest formal verification" available.

---

## Heavy formal — when worth it

| Language | Sweet spot | Python interop |
|---|---|---|
| **Dafny** | Algorithmic correctness (.NET-based) | None direct; verify spec, port to Python |
| **Lean 4** | Math-grade proofs | None; research-heavy |
| **F***  | Cryptographic code | None; OCaml-derived |
| **Verus** | Rust verification | Via PyO3 — verify Rust core, expose to Python |
| **Nagini** | Python verification | **Direct** — annotate Python with contracts |

For a Python-shop SAT-solver or distributed-consensus core: **Verus on the Rust side** is the realistic 2026 bet.

---

## AI-assisted proof generation (the new piece)

| Tool / Project | What |
|---|---|
| **AlphaProof** (DeepMind, Nov 2025) | Trained on 80M synthesized Lean statements; toward LLM-generated Lean proofs |
| **DeepSeek-Prover-V2** | OSS proof-generation LLM |
| **Claude / GPT for Dafny** | Per JetBrains Research (Mar 2025): "Claude 3.5 Sonnet showed promising results for Dafny, Verus, Nagini" |
| **"Vericoding"** (Sep 2025 paper) | LLM → verified code workflow benchmark |

Practical workflow today:
1. Write spec/contract in natural language.
2. Ask Claude to translate to Hypothesis property tests + icontract decorators.
3. Run CrossHair against the contracts.
4. If counterexample → fix code, repeat.
5. Iterate with Claude until clean.

This is achievable *today* on the SAT/graph-resolution core of your pet project.

---

## When NOT to verify

- Glue code that calls 3 APIs and returns a dict. Tests are enough.
- Code that will be deleted in 3 months.
- UI / templating / formatting.
- Anything where the spec is fuzzier than the code.

**Rule:** verification effort should be inversely proportional to how often the requirement changes.

---

## Closing sections

**Lesson →** Formal verification in Python is a spectrum: every type annotation, every Hypothesis property, every contract is a step up. The Kleppmann thesis is that AI will collapse the cost of the heavy end. Start light, climb when the bug cost justifies it.

**For future →** The SAT/topo-sort core of the graph service is the right place to pilot CrossHair + icontract + AI-assisted proofs in 2027. By then, AlphaProof-class tools may make Lean specifications viable.

**Automate it →** `conda-helpers/verification/contract_check.py` — runs CrossHair on annotated functions; emits report; fails CI on counterexamples.

**Watch out for →**
1. Treating type annotations as documentation. They are proofs only when `mypy --strict` (or `ty`) is gated in CI.
2. CrossHair timeouts on complex code. Default depth + iterations; tune per function.
3. Believing "the LLM proved it." LLM-generated proofs still need the verifier (Lean/Dafny) to type-check.
4. Specifying performance properties in formal logic. Formal verification proves correctness, not throughput.

**Post-mortem →** Bug shipped despite verification? Was the *spec* wrong? (Most common.) Was the verifier scope too small? Did the contract not match deployment env?

**Utility improvement →** `conda-helpers/verification/{contract_check.py, hypothesis_to_crosshair.py, ai_proof_assistant.py}`.

**Docs →** This doc lives at `~/leadership/docs/reference/31-formal-verification-ai.md`.
