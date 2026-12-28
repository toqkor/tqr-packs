"""Clean-room EngineeringResponseAdvisor with 8 archetypes, 4 Diataxis quadrants, and 9 editorial house profiles."""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class ResponseArchetype:
    """Structured engineering communication archetype."""

    id: str
    title: str
    default_quadrant: str
    default_house: str
    sections: tuple[str, ...]
    keywords: tuple[str, ...]
    cli_query: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "default_quadrant": self.default_quadrant,
            "default_house": self.default_house,
            "sections": list(self.sections),
            "keywords": list(self.keywords),
            "cli_query": self.cli_query,
        }


@dataclass(frozen=True, slots=True)
class DiataxisQuadrant:
    """Diataxis documentation quadrant specification."""

    id: str
    title: str
    orientation: str
    reader_need: str
    anti_pattern: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "orientation": self.orientation,
            "reader_need": self.reader_need,
            "anti_pattern": self.anti_pattern,
        }


@dataclass(frozen=True, slots=True)
class EditorialHouseProfile:
    """Pre-AI authoritative editorial house style profile."""

    id: str
    name: str
    authority: str
    voice: str
    rules: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "authority": self.authority,
            "voice": self.voice,
            "rules": list(self.rules),
        }


ARCHETYPES: tuple[ResponseArchetype, ...] = (
    ResponseArchetype(
        id="incident_triage",
        title="Incident Triage & Containment Brief",
        default_quadrant="howto",
        default_house="ieee_editorial",
        sections=("Impact & Scope", "Immediate Containment", "Root Signal", "Verification", "Follow-up"),
        keywords=("incident", "outage", "sev", "triage", "rollback", "alert", "crash", "500"),
        cli_query="diagnostics status check",
    ),
    ResponseArchetype(
        id="architecture_decision",
        title="Architecture Decision Record (ADR)",
        default_quadrant="explanation",
        default_house="oxford_style",
        sections=("Context", "Decision", "Alternatives Considered", "Consequences", "Verification Gate"),
        keywords=("architecture", "adr", "design", "tradeoff", "protocol", "boundary", "schema"),
        cli_query="governance audit schema",
    ),
    ResponseArchetype(
        id="code_review",
        title="Surgical Code Review & Risk Audit",
        default_quadrant="reference",
        default_house="google_dev_docs",
        sections=("Verdict", "Correctness & Invariants", "Complexity & Security", "Required Edits"),
        keywords=("review", "diff", "pr", "patch", "complexity", "refactor", "lint", "mypy"),
        cli_query="lint typecheck diff",
    ),
    ResponseArchetype(
        id="debugging_root_cause",
        title="Systematic Root-Cause Analysis",
        default_quadrant="howto",
        default_house="microsoft_style",
        sections=("Observed Failure", "Reproduction", "Root Cause", "Minimal Fix", "Regression Proof"),
        keywords=("bug", "debug", "traceback", "fail", "regression", "broken", "error", "pytest"),
        cli_query="test pytest debug",
    ),
    ResponseArchetype(
        id="migration_plan",
        title="Zero-Downtime Migration Runbook",
        default_quadrant="howto",
        default_house="diataxis_canon",
        sections=("Preconditions", "Step-by-Step Cutover", "Dual-Write / Parity", "Rollback Plan"),
        keywords=("migrate", "migration", "upgrade", "cutover", "legacy", "bump", "version"),
        cli_query="git status diff",
    ),
    ResponseArchetype(
        id="performance_tuning",
        title="Performance & Latency Optimization Report",
        default_quadrant="explanation",
        default_house="ieee_editorial",
        sections=("Baseline Benchmark", "Bottleneck Profile", "Optimization", "Post-Change Measurement"),
        keywords=("perf", "latency", "throughput", "memory", "cpu", "cache", "benchmark", "slow"),
        cli_query="benchmark profile test",
    ),
    ResponseArchetype(
        id="security_hardening",
        title="Security & Publish Firewall Audit",
        default_quadrant="reference",
        default_house="iso_24495",
        sections=("Threat Surface", "Controls & Quarantine", "Evidence", "Residual Risk"),
        keywords=("security", "audit", "publish", "secret", "cwe", "quarantine", "sandbox", "token"),
        cli_query="publish firewall security",
    ),
    ResponseArchetype(
        id="api_specification",
        title="Deterministic CLI / API Specification",
        default_quadrant="reference",
        default_house="asd_ste100",
        sections=("Endpoint / Command Signature", "Parameters", "Response Schema", "Error Codes"),
        keywords=("api", "cli", "mcp", "endpoint", "contract", "openapi", "parameter", "spec"),
        cli_query="mcp server status",
    ),
)

DIATAXIS_QUADRANTS: tuple[DiataxisQuadrant, ...] = (
    DiataxisQuadrant(
        id="tutorial",
        title="Tutorial (Learning-Oriented)",
        orientation="practical-study",
        reader_need="Guided hands-on lesson with safe, repeatable steps and immediate feedback.",
        anti_pattern="Dumping exhaustive reference tables or branching into edge-case theory.",
    ),
    DiataxisQuadrant(
        id="howto",
        title="How-To Guide (Task-Oriented)",
        orientation="practical-work",
        reader_need="Actionable sequence of steps to solve a concrete operational problem.",
        anti_pattern="Explaining background history when the operator needs an immediate procedure.",
    ),
    DiataxisQuadrant(
        id="reference",
        title="Reference (Information-Oriented)",
        orientation="theoretical-work",
        reader_need="Accurate, dry, structured facts, signatures, defaults, and constraints.",
        anti_pattern="Mixing opinionated prose or tutorial narrative into schema specifications.",
    ),
    DiataxisQuadrant(
        id="explanation",
        title="Explanation (Understanding-Oriented)",
        orientation="theoretical-study",
        reader_need="Context, design rationale, trade-offs, and mental models connecting parts.",
        anti_pattern="Giving step-by-step clicks instead of clarifying why a design exists.",
    ),
)

EDITORIAL_HOUSE_PROFILES: tuple[EditorialHouseProfile, ...] = (
    EditorialHouseProfile(
        id="ap_stylebook",
        name="AP Stylebook",
        authority="Associated Press",
        voice="Concise, inverted-pyramid factual reporting.",
        rules=("Lead with the decisive outcome.", "Use active verbs and concrete numbers.", "Avoid jargon."),
    ),
    EditorialHouseProfile(
        id="chicago_manual",
        name="Chicago Manual of Style",
        authority="University of Chicago Press",
        voice="Rigorous scholarly precision and consistent citation.",
        rules=("Enforce serial commas for clarity.", "Define acronyms on first use.", "Cite exact sources."),
    ),
    EditorialHouseProfile(
        id="oxford_style",
        name="New Oxford Style Manual",
        authority="Oxford University Press",
        voice="Measured analytical prose with tight logical transitions.",
        rules=("Prefer short declarative clauses.", "Distinguish evidence from inference.", "Avoid hyperbole."),
    ),
    EditorialHouseProfile(
        id="microsoft_style",
        name="Microsoft Writing Style Guide",
        authority="Microsoft Technical Publications",
        voice="Warm, crisp, action-first developer guidance.",
        rules=("Use second person for procedures.", "Start steps with imperative verbs.", "Keep sentences <= 25 words."),
    ),
    EditorialHouseProfile(
        id="google_dev_docs",
        name="Google Developer Documentation Style",
        authority="Google Technical Writing",
        voice="Direct, scannable, second-person engineering clarity.",
        rules=("Use present tense.", "Put conditions before instructions.", "Prefer tables over dense prose."),
    ),
    EditorialHouseProfile(
        id="diataxis_canon",
        name="Diataxis Authoring Canon",
        authority="Daniele Procida",
        voice="Strictly separated functional documentation quadrants.",
        rules=("Never mix tutorial, how-to, reference, and explanation.", "Match reader intent."),
    ),
    EditorialHouseProfile(
        id="asd_ste100",
        name="ASD-STE100 Simplified Technical English",
        authority="AeroSpace and Defence Industries Association",
        voice="Controlled vocabulary with one instruction per sentence.",
        rules=("One action per procedural sentence.", "Avoid passive voice.", "Use approved unambiguous verbs."),
    ),
    EditorialHouseProfile(
        id="iso_24495",
        name="ISO 24495-1 Plain Language",
        authority="International Organization for Standardization",
        voice="Reader-centric relevant, findable, understandable, usable text.",
        rules=("Verify reader can find key facts fast.", "Eliminate bureaucratic filler.", "Test comprehension."),
    ),
    EditorialHouseProfile(
        id="ieee_editorial",
        name="IEEE Editorial Style Manual",
        authority="IEEE Publications",
        voice="Quantitative, reproducible engineering and scientific rigor.",
        rules=("State units and tolerances.", "Separate measured results from projections.", "Avoid vague qualifiers."),
    ),
)

_ARCHETYPE_BY_ID: dict[str, ResponseArchetype] = {a.id: a for a in ARCHETYPES}
_QUADRANT_BY_ID: dict[str, DiataxisQuadrant] = {q.id: q for q in DIATAXIS_QUADRANTS}
_HOUSE_BY_ID: dict[str, EditorialHouseProfile] = {h.id: h for h in EDITORIAL_HOUSE_PROFILES}


class EngineeringResponseAdvisor:
    """Deterministic engineering response advisor integrating archetypes, Diataxis, house styles, and CLI atlas."""

    def __init__(self) -> None:
        self._archetypes = _ARCHETYPE_BY_ID
        self._quadrants = _QUADRANT_BY_ID
        self._houses = _HOUSE_BY_ID

    def list_archetypes(self) -> list[dict[str, Any]]:
        return [a.to_dict() for a in ARCHETYPES]

    def list_quadrants(self) -> list[dict[str, Any]]:
        return [q.to_dict() for q in DIATAXIS_QUADRANTS]

    def list_house_profiles(self) -> list[dict[str, Any]]:
        return [h.to_dict() for h in EDITORIAL_HOUSE_PROFILES]

    def _infer_archetype(self, query: str) -> ResponseArchetype:
        tokens = set(re.findall(r"[a-z0-9_]+", query.lower()))
        best = ARCHETYPES[2]  # code_review fallback
        best_score = 0
        for arch in ARCHETYPES:
            score = sum(1 for kw in arch.keywords if kw in tokens or kw in query.lower())
            if score > best_score:
                best_score = score
                best = arch
        return best

    def advise(
        self,
        query: str,
        *,
        archetype: str | None = None,
        quadrant: str | None = None,
        house_profile: str | None = None,
        cli_limit: int = 4,
    ) -> dict[str, Any]:
        """Produce a structured engineering response plan with curated CLI commands."""
        from tqr_domain_commands.plugin import advise_commands, check_prefix_matchable

        arch = self._archetypes.get(archetype) if archetype else None
        if arch is None:
            arch = self._infer_archetype(query)

        quad_id = quadrant if quadrant in self._quadrants else arch.default_quadrant
        quad = self._quadrants[quad_id]

        house_id = house_profile if house_profile in self._houses else arch.default_house
        house = self._houses[house_id]

        combined_cli_query = f"{query} {arch.cli_query}".strip()
        recipes = advise_commands(combined_cli_query, limit=max(1, min(cli_limit, 10)))
        cli_recommendations = []
        for r in recipes:
            prefix_info = check_prefix_matchable(str(r.get("command", "")))
            cli_recommendations.append(
                {
                    "id": r.get("id", ""),
                    "command": r.get("command", ""),
                    "summary": r.get("summary", ""),
                    "prefix_matchable": prefix_info["prefix_matchable"],
                }
            )

        return {
            "query": query,
            "archetype": arch.to_dict(),
            "diataxis_quadrant": quad.to_dict(),
            "editorial_house": house.to_dict(),
            "section_blueprint": list(arch.sections),
            "cli_recommendations": cli_recommendations,
            "counts": {
                "archetypes": len(ARCHETYPES),
                "quadrants": len(DIATAXIS_QUADRANTS),
                "house_profiles": len(EDITORIAL_HOUSE_PROFILES),
            },
        }


def advise_engineering_response(
    query: str,
    *,
    archetype: str | None = None,
    quadrant: str | None = None,
    house_profile: str | None = None,
    cli_limit: int = 4,
) -> dict[str, Any]:
    """Convenience wrapper around EngineeringResponseAdvisor.advise."""
    return EngineeringResponseAdvisor().advise(
        query,
        archetype=archetype,
        quadrant=quadrant,
        house_profile=house_profile,
        cli_limit=cli_limit,
    )


_NUMBERED_ITEM_RE = re.compile(r"^\s*(?:\d+[.)]|[-*]\s+\*\*|\-\s+\[[ xX]\])\s+")


def _extract_checklist_items(text: str) -> list[str]:
    """Split numbered or bullet checklist items, stopping before archive/recurrence sections."""
    items: list[str] = []
    current: list[str] = []
    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if stripped.startswith("## ") and any(
            marker in stripped.lower() for marker in ("archive", "recurrence", "history")
        ):
            break
        if _NUMBERED_ITEM_RE.match(raw_line):
            if current:
                items.append("\n".join(current))
            current = [raw_line]
        elif current:
            current.append(raw_line)
    if current:
        items.append("\n".join(current))
    return items


def audit_checklist_bloat(
    before_text: str,
    after_text: str,
    *,
    max_items: int = 30,
    max_bytes: int = 20_000,
    max_item_bytes: int = 900,
    active_always_on_routers: int = 1,
) -> dict[str, Any]:
    """Anti-Goodhart checklist bloat and standing-router tax guard.

    Prevents both item-count creep and Goodhart single-item byte stuffing when rules grow,
    and enforces <= 1 always-on lifecycle router to avoid standing context-window tax.
    """
    before_items = _extract_checklist_items(before_text)
    after_items = _extract_checklist_items(after_text)

    before_bytes = len(before_text.encode("utf-8"))
    after_bytes = len(after_text.encode("utf-8"))
    before_max_item = max((len(it.encode("utf-8")) for it in before_items), default=0)
    after_max_item = max((len(it.encode("utf-8")) for it in after_items), default=0)

    violations: list[str] = []
    if len(after_items) > max_items and len(after_items) > len(before_items):
        violations.append(
            f"CHECKLIST_ITEM_CAP_EXCEEDED: items grew {len(before_items)} -> {len(after_items)} (cap {max_items})."
        )
    if after_bytes > max_bytes and after_bytes > before_bytes:
        violations.append(
            f"CHECKLIST_BYTE_CAP_EXCEEDED: bytes grew {before_bytes} -> {after_bytes} (cap {max_bytes})."
        )
    if after_max_item > max_item_bytes and after_max_item > before_max_item:
        violations.append(
            f"CHECKLIST_GOODHART_ITEM_STUFFING: max item bytes grew {before_max_item} -> {after_max_item} (cap {max_item_bytes})."
        )
    if int(active_always_on_routers) > 1:
        violations.append(
            f"MULTIPLE_ALWAYS_ON_ROUTERS: {active_always_on_routers} active always-on lifecycle routers detected (cap 1)."
        )

    return {
        "passed": len(violations) == 0,
        "before_items": len(before_items),
        "after_items": len(after_items),
        "before_bytes": before_bytes,
        "after_bytes": after_bytes,
        "before_max_item_bytes": before_max_item,
        "after_max_item_bytes": after_max_item,
        "active_always_on_routers": int(active_always_on_routers),
        "limits": {
            "max_items": max_items,
            "max_bytes": max_bytes,
            "max_item_bytes": max_item_bytes,
            "max_always_on_routers": 1,
        },
        "violations": violations,
    }
