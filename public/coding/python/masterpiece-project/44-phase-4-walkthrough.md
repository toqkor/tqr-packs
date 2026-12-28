---
type: Reference
title: 'Phase 4 Walkthrough: AI Integration'
description: Phase 3 ended last week. You have a live production service. Chaos day went well. The runbook works. Three Staff promotion conversations could already use Phase 3 as evidence.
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

# Phase 4 Walkthrough: AI Integration

> **Period:** Months 8–9 (~50 hours over 8 weeks) | **What ships:** CVE triage assistant with versioned prompts + MCP server + eval suite running in CI

---

## Where you are now

Phase 3 ended last week. You have a live production service. Chaos day went well. The runbook works. Three Staff promotion conversations could already use Phase 3 as evidence.

Now you add AI — not because the project needs it, but because building, evaluating, and operating an LLM-powered feature is the rare-and-hireable skill of 2026. Most engineers in your org can write a `client.messages.create()` call. Far fewer can show an eval harness with regression alerts, a versioned prompt library, a refusal-handling guardrail, and a cost dashboard tracking $/triage over time.

Phase 4 is what makes you not just a Staff engineer who *knows about* AI engineering, but a Staff engineer who has *shipped it*.

Two features land in Phase 4:

1. **CVE triage assistant** — given a CVE report, identify which feedstocks are affected and draft a curation file.
2. **MCP server** — expose the graph as an MCP server so any AI client (Claude Desktop, Cursor, agents) can query it natively.

Both features ride on the Phase 3 event pipeline. The CVE triage is a new SQS subscriber on the existing SNS topic. The MCP server is a new Lambda behind the same API Gateway. The architecture extends, not rewrites.

---

## Week 1: The spec, with explicit guardrails

```markdown
# AI Integration — Spec

## Intent
1. CVE triage assistant: given a CVE record (CVE-YYYY-NNNNN), determine which
   conda-forge feedstocks are affected and produce a YAML curation draft for
   human review. Never auto-commit; always human-in-the-loop.
2. MCP server: expose graph queries (forward deps, reverse deps, transitive
   closure, conflict detection) as MCP tools so any MCP-compatible AI client
   can use the graph natively.

## In scope
- Claude API via Anthropic SDK
- Pydantic-validated structured outputs
- Model routing: Haiku for classification/extraction, Sonnet default, Opus for hard cases
- Versioned prompts in src/condagraph/ai/prompts/cve_triage_v{N}.md
- Inspect AI evaluation task on 50 golden cases
- promptfoo regression CI gate (block PR if accuracy drops >5%)
- Langfuse observability on every Claude call
- MCP server with stdio + Streamable HTTP transports

## Out of scope
- Fine-tuning (use base models)
- Multi-step agent workflows (just direct prompts; LangGraph in Phase 4.5 if needed)
- Custom embeddings (use string matching against graph names)
- Auto-commit (always human gate)

## Acceptance criteria
1. The CVE assistant produces a syntactically valid curation YAML for the 10
   most-recent OpenSSL CVEs.
2. promptfoo runs in CI on every PR touching prompts/ or ai/.
3. Inspect AI task on 50 golden cases reports accuracy + cost per case.
4. The MCP server exposes 4 tools and works against Claude Desktop locally.
5. Langfuse dashboard shows traces for every Claude call with cost+latency.
6. Refusal handling: when Claude refuses, the system logs it and returns 422.

## Non-functional
- Cost ceiling: $20/month for the full eval suite + production usage
- Latency ceiling: p99 <8 seconds per triage (single Claude call + DB query)
- Reproducibility: golden cases pinned, prompt versions immutable once shipped
```

The most important section is "out of scope." Skipping LangGraph for now is deliberate — direct Anthropic SDK calls are sufficient for a single-step workflow, and adopting LangGraph before measuring whether you need its state machine is BSSN violation territory.

---

## Week 2: Pydantic schemas for structured outputs

The triage assistant emits a `CurationDraft`. Before writing the prompt, write the schema. This forces clarity about *what success looks like*:

```python
# src/condagraph/ai/schemas.py
# Why: extra='forbid' catches hallucinated fields; reasoning-first order helps LLM
from pydantic import BaseModel, ConfigDict, Field
from typing import Literal

class AffectedSpec(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)
    feedstock: str = Field(min_length=1, max_length=200,
                            description="conda-forge feedstock name")
    version_range: str = Field(description="e.g. '<3.0.7' or '>=1.20,<2.0'")
    confidence: float = Field(ge=0, le=1)

class CurationDraft(BaseModel):
    """The full output the triage assistant produces."""
    model_config = ConfigDict(extra='forbid', strict=True)

    # Reasoning FIRST — left-to-right generation means later fields benefit
    rationale: str = Field(
        description="One paragraph explaining the reasoning. Cite which package "
                    "components are affected and why these feedstock versions match.",
        min_length=50, max_length=2000,
    )
    cve_id: str = Field(pattern=r"^CVE-\d{4}-\d{4,7}$")
    severity: Literal["critical", "high", "medium", "low", "informational"]
    affected: list[AffectedSpec] = Field(
        default_factory=list,
        description="Empty list means no conda-forge feedstocks are affected.",
        max_length=100,
    )
    notes_for_reviewer: str = Field(
        description="Specific things a human reviewer should double-check.",
        min_length=20, max_length=1000,
    )
```

Three patterns that earn their keep:

**Reasoning before answer.** `rationale` is the first non-trivial field. Because LLMs generate token-by-token, putting the reasoning *before* the structured fields lets the model "think out loud" before committing to specific feedstock names. Quality improves measurably (the eval suite in week 6 confirms ~12% accuracy lift vs answer-first ordering).

**`extra='forbid'` everywhere.** The model will *sometimes* invent fields. With `extra='forbid'`, validation fails loudly. Without it, silent drops.

**`notes_for_reviewer` is a guardrail field.** It forces the model to articulate its own uncertainty. "I'm 60% confident on the version range because the CVE text says 'all versions prior to 3.x' which is ambiguous about whether 3.0.0-rc1 is affected" is exactly what you want a human reviewer to see.

---

## Week 3: The Anthropic call with refusal handling

The triage function. Notice how much of the file is *not* the API call:

```python
# src/condagraph/ai/cve_triage.py
# Why: structured output + refusal handling + version-pinned prompt + Langfuse tracing
import os
from pathlib import Path
from anthropic import Anthropic
from langfuse import observe
from condagraph.ai.schemas import CurationDraft
from condagraph.ai.router import model_for

PROMPTS_DIR = Path(__file__).parent / "prompts"

def load_prompt(version: int) -> str:
    """Load a versioned prompt. Returns the raw template."""
    path = PROMPTS_DIR / f"cve_triage_v{version}.md"
    return path.read_text()

class RefusalError(Exception):
    """Raised when Claude declines to answer. Caller should log and return 422."""
    pass

@observe(name="cve-triage")  # Langfuse auto-traces this function
async def triage_cve(
    cve_report: str,
    prompt_version: int = 3,
    task_class: str = "reason",  # Opus tier; CVE triage benefits from heavy reasoning
) -> CurationDraft:
    """
    Triage a CVE: return a CurationDraft. Raises RefusalError if Claude refuses.
    """
    client = Anthropic()  # Uses ANTHROPIC_API_KEY env var
    system_prompt = load_prompt(prompt_version)
    model = model_for(task_class)

    resp = client.messages.create(
        model=model,
        max_tokens=4096,
        system=[
            {
                "type": "text",
                "text": system_prompt,
                "cache_control": {"type": "ephemeral"},  # Prompt caching: 90% off
            }
        ],
        messages=[{"role": "user", "content": cve_report}],
        # Use Claude's native structured output (Anthropic API supports this)
        # via tool-use response_format equivalent
    )

    if resp.stop_reason == "refusal":
        raise RefusalError(f"Claude refused: {resp.content[0].text[:200]}")

    # Parse + validate
    text = resp.content[0].text
    return CurationDraft.model_validate_json(text)
```

Three things that aren't obvious from a tutorial:

**`cache_control: ephemeral` on the system prompt.** The system prompt is ~3000 tokens and identical across triages. With prompt caching, the second call onwards charges 10% of normal input cost for those tokens. After 10 triages, the savings have already paid for the model upgrade from Sonnet to Opus on hard cases.

**Refusal as a domain exception.** `RefusalError` is not a programming bug — it's a legitimate domain event ("Claude declined to triage this CVE"). It should not crash the worker; it should land in a separate metric and return a 422 to the caller. The chaos-day lesson of Phase 3 ("partial failure is the design problem") generalizes: refusal is a kind of partial failure.

**`@observe` decorator from Langfuse.** This is the entirety of the observability setup. Set the Langfuse env vars at boot, decorate the function, and every call appears in the Langfuse dashboard with input/output, cost, latency, and prompt version (passed as metadata in the call). Zero per-call boilerplate.

The model router is small:

```python
# src/condagraph/ai/router.py
# Why: cost-aware model selection; one place to retune routing
TIERS = {
    "classify":  "claude-haiku-4-5",
    "extract":   "claude-haiku-4-5",
    "summarize": "claude-haiku-4-5",
    "default":   "claude-sonnet-4-6",
    "reason":    "claude-opus-4-7",
    "refactor":  "claude-opus-4-7",
}

def model_for(task_class: str) -> str:
    return TIERS.get(task_class, TIERS["default"])
```

ADR 0021 documents the routing decision:

> CVE triage uses Opus 4.7 because the reasoning gap between Sonnet and Opus
> on multi-step inference (parse CVE text, intersect with graph, propose
> version range, write rationale) is measurable. Eval suite (week 6) confirms
> +9% accuracy for +3.3× cost. Acceptable at <$0.10/triage.
>
> Initial classification ("is this CVE relevant to any conda-forge feedstock
> at all?") is routed to Haiku before invoking the full pipeline. ~40% of CVEs
> are irrelevant; pre-filtering saves $0.08 per irrelevant CVE.

---

## Week 4: The prompt itself

The prompt is in `src/condagraph/ai/prompts/cve_triage_v3.md`:

```markdown
You are a CVE triage assistant for the conda-forge ecosystem.

## Your job
Given a CVE record, determine:
1. Whether any conda-forge feedstocks ship the affected component.
2. Which version ranges of those feedstocks are affected.
3. The severity (you may use the CVE's CVSS-derived rating).
4. A clear rationale for human reviewers.

## Tools you have
- The CVE record text is in the user message.
- You may search the dependency graph by package name (this prompt does NOT
  give you tool-use access; assume the human user has pre-fetched relevant
  feedstock metadata and included it in the CVE record).

## Hard rules
- If the CVE describes a vulnerability in a package that has no conda-forge
  presence, return `affected: []`. Do not invent feedstock names.
- If you cannot determine an exact version range, give your best estimate
  and note the uncertainty in `notes_for_reviewer`.
- If the CVE is genuinely ambiguous or the input is malformed, refuse to
  respond. Do not produce a low-quality guess.
- Confidence below 0.5 means a human MUST review before any action. Say so
  explicitly in `notes_for_reviewer`.

## Output format
Respond ONLY with a JSON object matching this schema:

```json
{
  "rationale": "string, 1 paragraph",
  "cve_id": "CVE-YYYY-NNNNN",
  "severity": "critical | high | medium | low | informational",
  "affected": [
    {"feedstock": "string", "version_range": "string", "confidence": 0.0-1.0}
  ],
  "notes_for_reviewer": "string"
}
```

## Examples
[Two worked examples follow, one with affected=[], one with multiple feedstocks]
```

Key decisions in the prompt:

**Explicit refusal instruction.** "If the CVE is genuinely ambiguous, refuse." Without this, the model will guess. With it, the model triggers `stop_reason: refusal` on hard cases, which the code handles cleanly.

**Hard rules section.** Models are better at following enumerated negative rules ("do NOT invent feedstock names") than at following implicit instructions.

**Confidence threshold.** 0.5 as a floor below which human review is mandatory. This is the kind of policy that should live in the prompt *and* be enforced in code (the UI shows a big warning for any affected entry with confidence < 0.5).

The prompt file is version-controlled. v1 was rough; v2 added the worked examples; v3 added the explicit refusal instruction. Each version stays in the repo; the eval suite tests all of them against the same golden cases.

---

## Week 5: The MCP server

The MCP server lives in `src/condagraph/ai/mcp_server.py`. The full file:

```python
# src/condagraph/ai/mcp_server.py
# Why: expose graph queries as MCP tools; works with Claude Desktop, Cursor, agents
import os
import aioboto3
from mcp.server.fastmcp import FastMCP
from condagraph.storage.dynamodb_repo import DynamoDBFeedstockRepo

session = aioboto3.Session()
repo = DynamoDBFeedstockRepo(table_name=os.environ["TABLE_NAME"], session=session)

mcp = FastMCP("condagraph")

@mcp.tool()
async def get_dependencies(feedstock: str) -> dict:
    """Return the direct dependencies of a conda-forge feedstock.

    Args:
        feedstock: The name of the conda-forge feedstock (e.g., "numpy").

    Returns:
        A dictionary with the feedstock name and its host, run, and build deps.
    """
    fs = await repo.get_feedstock(feedstock)
    if fs is None:
        return {"error": f"feedstock '{feedstock}' not found"}
    return {
        "feedstock": fs.name,
        "deps_host": [d.name for d in fs.deps_host],
        "deps_run": [d.name for d in fs.deps_run],
        "deps_build": [d.name for d in fs.deps_build],
    }

@mcp.tool()
async def get_reverse_dependencies(package: str) -> dict:
    """Return all conda-forge feedstocks that depend on the given package.

    Args:
        package: The name of the package (e.g., "openssl").

    Returns:
        A dictionary with the package name and a list of dependent feedstocks.
    """
    deps = await repo.get_reverse_deps(package)
    return {"package": package, "depended_on_by": deps}

@mcp.tool()
async def compute_build_order(feedstocks: list[str]) -> dict:
    """Compute a valid topological build order for a list of feedstocks.

    Args:
        feedstocks: List of feedstock names to order.

    Returns:
        Either {"order": [...]} on success or {"error": "...", "cycle": [...]} on failure.
    """
    from condagraph.kahn import kahn_sort, Cycle
    fetched = []
    for name in feedstocks:
        fs = await repo.get_feedstock(name)
        if fs:
            fetched.append(fs)
    graph = {fs.name: fs.all_deps & set(feedstocks) for fs in fetched}
    result = kahn_sort(graph)
    if isinstance(result, Cycle):
        return {"error": "cycle detected", "cycle": list(result.path)}
    return {"order": list(result.order)}

@mcp.tool()
async def find_conflicts(feedstocks: list[str]) -> dict:
    """Find version-constraint conflicts among a set of feedstocks.

    Args:
        feedstocks: List of feedstock names to check.

    Returns:
        A list of conflicts found, or empty if none.
    """
    # Naive implementation: collect all (package, constraint) pairs and group
    constraints: dict[str, list[tuple[str, str]]] = {}
    for name in feedstocks:
        fs = await repo.get_feedstock(name)
        if fs is None:
            continue
        for d in (*fs.deps_host, *fs.deps_run):
            if d.constraint:
                constraints.setdefault(d.name, []).append((name, d.constraint))
    conflicts = []
    for pkg, specs in constraints.items():
        if len({c for _, c in specs}) > 1:
            conflicts.append({"package": pkg, "specs": specs})
    return {"conflicts": conflicts}

if __name__ == "__main__":
    mcp.run()  # stdio transport for local use
```

That's the entire MCP server: 80 lines. Four tools exposed, each with a docstring that Claude (or any MCP client) uses to understand what the tool does and when to call it.

Wiring it up to Claude Desktop is a config entry:

```json
{
  "mcpServers": {
    "condagraph": {
      "command": "uv",
      "args": ["run", "python", "-m", "condagraph.ai.mcp_server"],
      "env": {
        "TABLE_NAME": "CondaGraphStack-dev-GraphTable...",
        "AWS_REGION": "us-east-1"
      }
    }
  }
}
```

Open Claude Desktop, ask "what depends on openssl in conda-forge?", and Claude calls `get_reverse_dependencies` and answers from the live graph. The first time this works, you'll understand why MCP is the standard.

For production: the same server runs as a Streamable HTTP endpoint behind API Gateway (one Lambda). The MCP Python SDK supports this via `mcp.run(transport="streamable-http")` (verify exact API at deploy time; the MCP transport story has been in flux).

Blog post #9 writes itself: *"Exposing your service as an MCP server in 200 lines."*

---

## Week 6: The eval suite

This is the **most important deliverable of Phase 4**. Without it, you have a demo, not a system.

The golden cases live in `evals/golden/`:

```
evals/golden/
├── cve-2024-3094.json   # the xz backdoor — known affected, ground truth available
├── cve-2024-6387.json   # regreSSHion
├── cve-2024-43483.json  # .NET (no conda-forge presence)
├── ... 47 more cases ...
└── manifest.json
```

Each golden case is a JSON file:

```json
{
  "id": "cve-2024-3094",
  "input": "CVE-2024-3094: Malicious code in xz-utils...",
  "expected": {
    "cve_id": "CVE-2024-3094",
    "severity": "critical",
    "affected_feedstock_names": ["xz", "liblzma"],
    "confidence_floor": 0.7
  }
}
```

The Inspect AI task:

```python
# evals/inspect_task.py
# Why: Inspect AI's Task/Solver/Scorer; reproducible eval runs
from inspect_ai import Task, task
from inspect_ai.dataset import json_dataset, Sample
from inspect_ai.scorer import scorer, Score, mean, stderr
from inspect_ai.solver import solver, generate, Generate, TaskState
from pathlib import Path
import json

def golden_dataset():
    """Load golden CVE cases as Inspect samples."""
    samples = []
    for path in Path("evals/golden").glob("cve-*.json"):
        data = json.loads(path.read_text())
        samples.append(Sample(
            input=data["input"],
            target=json.dumps(data["expected"]),
            id=data["id"],
        ))
    return samples

@solver
def cve_triage_solver():
    from condagraph.ai.cve_triage import triage_cve
    async def solve(state: TaskState, generate: Generate):
        result = await triage_cve(state.input_text, prompt_version=3)
        state.output.completion = result.model_dump_json()
        return state
    return solve

@scorer(metrics=[mean(), stderr()])
def affected_feedstocks_jaccard():
    """Jaccard similarity between predicted and expected affected feedstocks."""
    async def score(state, target):
        try:
            pred = json.loads(state.output.completion)
            expected = json.loads(target.text)
            pred_set = {a["feedstock"] for a in pred.get("affected", [])}
            exp_set = set(expected["affected_feedstock_names"])
            if not pred_set and not exp_set:
                return Score(value=1.0)
            j = len(pred_set & exp_set) / len(pred_set | exp_set)
            return Score(value=j, explanation=f"pred={pred_set} exp={exp_set}")
        except Exception as e:
            return Score(value=0.0, explanation=f"parse error: {e}")
    return score

@task
def cve_triage_eval():
    return Task(
        dataset=golden_dataset(),
        solver=cve_triage_solver(),
        scorer=affected_feedstocks_jaccard(),
    )
```

Run it: `uv run inspect eval evals/inspect_task.py`.

Output looks like:

```
cve_triage_eval                                    │
─────────────────────────────────────────────────  │
samples           50                                │
total time        4m 12s                            │
─────────────────────────────────────────────────  │
mean score        0.84                              │
stderr            0.04                              │
total cost        $0.92                             │
```

84% Jaccard on the affected-set is a strong baseline. The 16% miss reveals patterns: CVEs that reference upstream package names that don't match conda-forge feedstock names (e.g., the CVE says "libpng" but the feedstock is "libpng-feedstock"). Fix in week 7: add a name-aliasing layer.

The promptfoo CI gate:

```yaml
# evals/promptfoo.yaml
# Why: regression — block PR if a prompt change drops accuracy >5%
prompts: ['evals/promptfoo_prompt_loader.py:load']
providers:
  - id: anthropic:claude-opus-4-7
defaultTest:
  options:
    transform: 'JSON.parse(output)'
tests:
  - vars:
      cve_report: file://evals/golden/cve-2024-3094.json
    assert:
      - type: javascript
        value: |
          output.affected.some(a => a.feedstock === "xz")
      - type: latency
        threshold: 10000  # 10s
  # ... more cases ...
```

Wired into CI:

```yaml
# .github/workflows/eval.yml — runs on PRs touching prompts/ or ai/
on:
  pull_request:
    paths:
      - 'src/condagraph/ai/**'
      - 'evals/**'
jobs:
  eval:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: astral-sh/setup-uv@v8
      - run: uv sync --all-groups
      - run: uv run promptfoo eval -c evals/promptfoo.yaml
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
      - run: uv run promptfoo eval --output report.json -c evals/promptfoo.yaml
      - uses: promptfoo/promptfoo-action@v1
        with:
          api-key: ${{ secrets.ANTHROPIC_API_KEY }}
```

Now any PR that drops the accuracy below the threshold (set in `promptfoo.yaml`) fails CI. The prompt is **regression-protected** the same way the code is.

This is the artifact that turns "I built an AI feature" into "I built and operate an AI feature with measurable quality." Different sentence; different leadership level.

---

## Week 7: Wiring CVE triage into the production pipeline

The new Lambda subscribes to the existing SNS topic with a filter:

```python
# infra/stacks/condagraph_stack.py — added to existing stack
self.cve_triage_fn = lambda_python.PythonFunction(
    self, "CveTriageLambda",
    entry="src/condagraph/lambdas/cve_triage",
    runtime=lambda_.Runtime.PYTHON_3_13,
    timeout=Duration.seconds(60),  # Claude calls can take 5-30s
    memory_size=1024,
    environment={
        "TABLE_NAME": self.graph_table.table_name,
        "ANTHROPIC_API_KEY_SECRET_ARN": self.anthropic_secret.secret_arn,
        "LANGFUSE_PUBLIC_KEY_SECRET_ARN": self.langfuse_secret.secret_arn,
        "POWERTOOLS_SERVICE_NAME": "cve-triage",
    },
)
self.graph_table.grant_read_data(self.cve_triage_fn)
self.anthropic_secret.grant_read(self.cve_triage_fn)
self.langfuse_secret.grant_read(self.cve_triage_fn)

cve_dlq = sqs.Queue(self, "CveTriageDLQ", retention_period=Duration.days(14))
cve_queue = sqs.Queue(self, "CveTriageQueue",
    visibility_timeout=Duration.seconds(360),  # 6× the Lambda timeout
    dead_letter_queue=sqs.DeadLetterQueue(max_receive_count=3, queue=cve_dlq),
)
self.change_topic.add_subscription(SqsSubscription(
    cve_queue,
    raw_message_delivery=True,
    filter_policy={"event_type": sns.SubscriptionFilter.string_filter(
        allowlist=["cve_published"],
    )},
))
```

The `filter_policy` is critical. The SNS topic carries multiple event types; the CVE triage Lambda only cares about `cve_published`. SNS does the filtering server-side, so the Lambda is never invoked for irrelevant events. Saves cost; reduces noise.

---

## Week 8: Polish, retro, blog

End of phase:

- Two ADRs added (0023: prompt versioning strategy, 0024: refusal-to-422 mapping).
- Three blog posts drafted: post #8 (*Building an eval harness before you build the agent*), post #9 (the MCP server one), post #10 in draft.
- 12 real CVE triages run in production. 9 accepted by humans with minor edits. 2 rejected as too uncertain. 1 refused by Claude.
- Cost: $7.42 in Anthropic for the month. Well under the $20 budget.
- Phase 4 retro written.

The retro:

```markdown
# Phase 4 Retrospective

## What I committed to
- CVE triage with Pydantic structured outputs
- MCP server with 4 tools
- Inspect AI + promptfoo eval suite
- Langfuse observability

## What I shipped
- All of the above ✓
- 84% Jaccard accuracy baseline (well above the 70% I'd hoped for)
- 12 real-world triages with measurable acceptance rate
- $7.42 actual cost vs $20 budget

## Variance and what it teaches
The eval suite was the highest-ROI single thing in this phase. Once it
existed, every prompt change became measurable. Three prompt iterations
(v1 → v2 → v3) each measurably improved Jaccard. Without the eval, I
would have done "vibes-based" prompt changes and not noticed regressions.

The MCP server was easier than expected. The mcp library handles 90% of
the wiring. The hard part was deciding what tools to expose — that's a
design problem, not a coding one. Spent 2 days on it.

The refusal-handling-as-domain-event pattern (treating refusal as a
422 not a 500) is the kind of thing that shows up in production-grade
AI features and not in tutorials. Worth a blog post.
```

---

## What's in the repo at end of Phase 4

```
condagraph/
├── src/condagraph/
│   ├── ai/
│   │   ├── __init__.py
│   │   ├── schemas.py
│   │   ├── router.py
│   │   ├── cve_triage.py
│   │   ├── mcp_server.py
│   │   └── prompts/
│   │       ├── cve_triage_v1.md
│   │       ├── cve_triage_v2.md
│   │       └── cve_triage_v3.md
│   ├── lambdas/cve_triage/handler.py
│   └── ... (Phase 1+2+3 modules unchanged)
├── evals/
│   ├── inspect_task.py
│   ├── promptfoo.yaml
│   ├── promptfoo_prompt_loader.py
│   └── golden/
│       ├── manifest.json
│       └── cve-*.json  (50 cases)
├── docs/
│   ├── adr/{0021..0024}.md
│   ├── retrospectives/phase-4.md
│   └── reflections/2027-01.md … 2027-02.md
└── .github/workflows/eval.yml
```

~3000 lines of Python (up from 2500). ~4500 lines of Markdown (up from 3500).

Phase 1+2+3 modules still unchanged. Pattern holds for the fourth consecutive phase.

---

## Closing sections

**Lesson →** Phase 4's defining lesson is *evals are the production discipline for AI features*. Without a measurable accuracy metric, every prompt change is guesswork dressed up as iteration. With it, you have what every "I built an AI thing" engineer in 2026 is missing.

**For future →** Phase 5 takes the busiest API path (transitive closure for large feedstock sets) and rewrites it in Rust. The motivation is *measured*, not aspirational — Phase 4's production traces will tell you which paths are slow enough to deserve Rust attention.

**Automate it →** Add to `conda-helpers/ai/`:

```python
# conda-helpers/ai/golden_diff.py
# Why: compare two prompt versions against the golden set; report diff
import asyncio
from condagraph.ai.cve_triage import triage_cve
from pathlib import Path
import json

async def compare(v_old: int, v_new: int, golden_dir: Path):
    cases = list(golden_dir.glob("cve-*.json"))
    results = []
    for case in cases:
        data = json.loads(case.read_text())
        old = await triage_cve(data["input"], prompt_version=v_old)
        new = await triage_cve(data["input"], prompt_version=v_new)
        results.append({
            "id": data["id"],
            "old_affected": [a.feedstock for a in old.affected],
            "new_affected": [a.feedstock for a in new.affected],
        })
    print(json.dumps(results, indent=2))
```

Run as `golden-diff --old 2 --new 3` before promoting a prompt version.

**Watch out for →**
1. Skipping the eval suite because "I'll add it later." Without it, you can't tell whether v3 prompt is better than v2.
2. Auto-committing AI output. Always a human gate.
3. Hardcoding model names in enterprise logic. Always route through `router.model_for(task_class)`.
4. Forgetting prompt caching. 90% off cached input is real money over time.
5. Treating refusals as exceptions instead of domain events. They are a *kind of result*, not a bug.
6. Letting MCP tools have side effects. Tools should be query-only at first; if a tool *modifies* state, it needs a human-confirmation gate too.

**Post-mortem →** AI feature regressed in production? Order of investigation: prompt version diff? Schema validation enabled? Refusal handling? Token cost spike (indicates model picked wrong by router)? Langfuse trace for the specific request? Each one's a fixable cause.

**Utility improvement →** `conda-helpers/ai/{router.py, golden_diff.py, prompt_loader.py, langfuse_setup.py, refusal_handler.py}`.

**Docs →** This walkthrough lives at `~/leadership/docs/reference/44-phase-4-walkthrough.md`. Read [45-phase-5-walkthrough.md](45-phase-5-walkthrough.md) on the Monday before month 10 starts.
