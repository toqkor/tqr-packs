---
type: Reference
title: 'Phase 3 (Months 7–9): AI-Augmented Engineering as a First-Class Skill'
description: 'Why → Most engineers in 2026 are guessing here. That makes investment high-return. Mistake to avoid: treating AI tooling as "clever autocomplete" or "magic." Right model — matches.'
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

# Phase 3 (Months 7–9): AI-Augmented Engineering as a First-Class Skill

> **Period:** Dec 2026–Feb 2027 | **Hours/week:** ~6 | **Pet-project phase:** PBP integration + AI-augmented operations

**Why →** Most engineers in 2026 are guessing here. That makes investment high-return. Mistake to avoid: treating AI tooling as "clever autocomplete" or "magic." Right model — matches your Iceberg framework — AI is a junior engineer who is fast, confident, and occasionally catastrophically wrong; your skill is the **judgment layer** deciding when to trust, how to verify, what to delegate.

---

## Tracks

### Track 1: Build one LLM-powered tool with real engineering discipline

Pick a tool that would actually help at work. Recommended: **CVE triage assistant** — reads a CVE report, pulls relevant feedstock recipes via `percy`, proposes a curation file draft.

Build as a small FastAPI service with:

1. **Anthropic SDK** with structured outputs (Pydantic models validated server-side).
2. **Versioned prompts** in `prompts/v{N}.md`; never inline.
3. **Eval suite** using a held-out set of past CVE curations as ground truth.
4. **Guardrails** that refuse to commit anything without human confirmation.

```python
# pet-project/cve_triage/agent.py
# Why: structured output + refusal handling + version-pinned prompt
from anthropic import Anthropic
from pydantic import BaseModel, Field

class CurationDraft(BaseModel):
    cve_id: str
    affected: list[str] = Field(description="package@version specs")
    rationale: str
    confidence: float = Field(ge=0, le=1)

client = Anthropic()
PROMPT = open("prompts/cve_triage_v3.md").read()

def triage(cve_report: str) -> CurationDraft | None:
    resp = client.messages.create(
        model="claude-sonnet-4-6",  # default tier
        max_tokens=2048,
        system=PROMPT,
        messages=[{"role": "user", "content": cve_report}],
    )
    if resp.stop_reason == "refusal":
        return None  # bypass schema; handle explicitly
    return CurationDraft.model_validate_json(resp.content[0].text)
```

### Track 2: Agent orchestration patterns

Your dep-graph instincts transfer directly — an agent workflow is a DAG of tool calls + decision nodes.

1. Read **LangGraph** + **LlamaIndex Workflows** docs to make patterns concrete.
2. **Then build the same workflow yourself** in plain Python + Pydantic — Cross-Paradigm Implementation. You learn what each abstraction actually buys you.
3. Expose your conda-graph as an **MCP server** so Claude (or any MCP client) can query it natively.

Framework verdict for maintainer's stack:
- **Pydantic AI** for typed agents (matches your existing Pydantic-strict patterns).
- **LangGraph** for complex stateful workflows with HITL / branching.
- **Plain Python + MCP** when the workflow is simple.

Skip: LangChain "main" (deprecated patterns), CrewAI (role abstraction doesn't fit infra work).

### Track 3: Evaluation infrastructure (the most durable skill)

Most teams in 2026 still cannot answer "is my LLM feature getting better or worse?" with rigor. Build the muscle:

1. **Ground-truth dataset** — 50 past CVE curations with their correct outcomes.
2. **Automated evals** running on every prompt change.
3. **Regression alerts** — accuracy drop > 5% blocks the prompt change.

Tool combo:
- **Inspect AI** for rigorous capability/safety evals (Task → Solver → Scorer).
- **promptfoo** in CI/CD for regression + red-team (acquired by OpenAI March 2026; still MIT/OSS).
- **Langfuse** for runtime observability (OTel-native, self-host free, 10× LangSmith's free tier).

Build a **tiny version yourself first** before adopting any framework. The judgment skill is recognizing *what* to evaluate (correctness, latency, cost, harmlessness, expert-agreement) and *what trade-offs* to make.

```yaml
# pet-project/evals/promptfoo.yaml
# Why: regression suite — prompt change must not drop accuracy on golden set
prompts: [prompts/cve_triage_v3.md]
providers: [anthropic:claude-sonnet-4-6]
tests:
  - vars: {cve_report: file://golden/cve-2024-1234.txt}
    assert:
      - type: javascript
        value: output.affected.includes("openssl@3.0.0")
      - type: latency
        threshold: 5000
```

Full playbook: [12-ai-engineering-playbook.md](../ai-engineering/12-ai-engineering-playbook.md).

---

## Model routing strategy

| Tier | Model | $/MTok in / out | Use for |
|---|---|---|---|
| Cheap | **Claude Haiku 4.5** | $1 / $5 | Classification, routing, extraction, summarization |
| Default | **Claude Sonnet 4.6** | $3 / $15 | Most production workloads |
| Reasoning | **Claude Opus 4.7** | $5 / $25 | Multi-file refactoring, architecture, hard debugging |

**Why →** A tuned router cuts ~30–40% vs Sonnet-only. Always enable prompt caching for system prompts >2,048 tokens (90% off cached input). Use Batch API for offline workloads (50% off).

Caveat: Opus 4.7 ships with a new tokenizer that may use ~35% more tokens for the same text. Recompute cost models before migrating Opus 4.6 → 4.7.

Canonical pricing: https://platform.claude.com/docs/en/about-claude/pricing

---

## Pet-project deliverables (Phase 3)

1. **CVE triage assistant** deployed as FastAPI service; never commits without human approval.
2. **Conda-graph MCP server** — any MCP client can query forward/reverse deps, transitive closure, version constraints.
3. **Eval suite** — 50 golden cases; runs on every prompt change; promptfoo in CI.
4. **Langfuse observability** — every Claude call traced; cost + latency + quality tracked.
5. **One "agent failure post-mortem"** — deliberately design a case where the LLM gets it wrong; document the verification gate that catches it.

---

## Reading list (Phase 3)

| Resource | Why |
|---|---|
| Anthropic prompt engineering: https://docs.claude.com/en/docs/build-with-claude/prompt-engineering/overview | Canonical |
| MCP spec: https://modelcontextprotocol.io | Standard |
| "Code execution with MCP" (Anthropic): https://www.anthropic.com/engineering/code-execution-with-mcp | Pattern for many tools |
| Inspect AI docs: https://inspect.aisi.org.uk/ | Eval framework |
| Langfuse docs: https://langfuse.com/docs | LLM observability |
| OTel gen_ai semantic conventions: https://opentelemetry.io/docs/specs/semconv/gen-ai/ | Status: Development (May 2026); pin to spec version |
| **lethain.com** "Agents as scaffolding" | Larson on staff IC + AI (opinion piece, but useful framing) |

---

## Closing sections

**Lesson →** The Phase 3 differentiator is not "I can prompt an LLM." It is "I shipped an evaluable, observable, version-controlled LLM-powered tool with a refusal-handling guardrail." That artifact alone is Staff-Engineer-quality evidence in any interview.

**For future →** When Phase 4 begins, the eval harness from Phase 3 is what you'll demo in talks/blogs. It's the most durable artifact in this entire plan — eval discipline outlasts model generations.

**Automate it →** `conda-helpers/ai/eval_harness.py` — minimal regression suite runner (50 lines, Pydantic + Anthropic SDK). Reusable across any LLM-powered tool you build later.

**Watch out for →**
1. Reaching for a framework before understanding the underlying loop. Build plain-Python first; then adopt LangGraph if state genuinely demands it.
2. Treating evals as optional. Without them, you can't say if v3 prompt > v2 prompt.
3. Letting AI output skip Pydantic validation. Refusals bypass schemas; check `stop_reason`.
4. Trusting an unmeasured agent. "It worked in my testing" is not engineering evidence.

**Post-mortem →** End of Phase 3 (~Feb 28, 2027): retro to `docs/retrospectives/phase-3.md`. Quarterly Iceberg review.

**Utility improvement →** `conda-helpers/ai/claude_router.py` — model-selection rules based on task class; built-in caching + retry; logs to Langfuse.

**Docs →** This phase plan lives at `~/leadership/docs/plans/phase-3-ai-engineering.md`.
