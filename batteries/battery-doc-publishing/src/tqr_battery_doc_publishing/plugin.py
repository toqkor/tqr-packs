"""Self-contained harness-pack/v1.1 plugin for documentation publishing checks."""

from __future__ import annotations

import re
from collections.abc import Callable
from typing import TYPE_CHECKING, Any, TypeVar

_F = TypeVar("_F", bound=Callable[..., Any])
_HOOKIMPL_ATTR = "_harness_pack_v1_impl"

if TYPE_CHECKING:

    def hookimpl(function: _F) -> _F: ...
else:
    try:
        from tqr.sdk import hookimpl
    except ImportError:

        def hookimpl(function: _F) -> _F:
            setattr(function, _HOOKIMPL_ATTR, {})
            return function


BATTERY_NAME = "battery-doc-publishing"
PACK_NAME = BATTERY_NAME
BATTERY_VERSION = "2.6.0"
PACK_PROTOCOL = "harness-pack/v1.1"
MAX_HOOK_CHARS = 8000
WORKFLOW_ID = "battery_doc_publication_flow"
FACTORY_STAGES: tuple[str, ...] = (
    "intake",
    "spec",
    "qloom-wave",
    "implement",
    "holdout-qa",
    "doc-publish",
    "release",
)
DIATAXIS_REGISTERS: tuple[str, ...] = ("tutorial", "howto", "reference", "explanation")

_REGISTER_KEYWORDS: dict[str, tuple[str, ...]] = {
    "tutorial": (
        "quickstart",
        "onboarding",
        "lesson",
        "walkthrough",
        "step 1",
        "first pack",
        "learning",
        "hands-on",
        "getting started",
    ),
    "howto": (
        "how to",
        "how-to",
        "runbook",
        "troubleshooting",
        "symptom",
        "remediation",
        "fix",
        "recipe",
        "playbook",
        "procedure",
        "ordered steps",
    ),
    "reference": (
        "specification",
        "schema",
        "endpoint",
        "configuration",
        "parameters",
        "exit code",
        "contract",
        "changelog",
        "api reference",
        "cli",
        "table",
    ),
    "explanation": (
        "architecture",
        "rationale",
        "trade-off",
        "tradeoff",
        "why ",
        "because",
        "design decision",
        "comparison",
        "dialectical",
        "overview",
        "concepts",
    ),
}

_ADR_SECTIONS: dict[str, tuple[str, ...]] = {
    "status": ("status",),
    "context": ("context", "problem", "background"),
    "alternatives": ("alternative", "option", "candidates"),
    "tradeoffs": ("trade-off", "tradeoff", "dialectical", "tension", "pros and cons"),
    "decision": ("decision", "resolution", "verdict"),
    "consequences": ("consequence", "verification", "impact", "rollout"),
}

_STE100_REPLACEMENTS: dict[str, str] = {
    "utilize": "use",
    "commence": "start",
    "terminate": "stop",
    "subsequently": "then",
    "prior to": "before",
    "in order to": "to",
    "facilitate": "help",
    "ascertain": "find",
}

_SLOP_PHRASES: tuple[str, ...] = (
    "delve",
    "tapestry",
    "seamlessly",
    "game-changer",
    "synergy",
    "holistic",
    "multifaceted",
    "in conclusion",
    "it is important to note",
    "unlock the power",
)

_PASSIVE_RE = re.compile(
    r"\b(?:is|are|was|were|be|been|being)\s+([a-z]{3,}(?:ed|en))\b",
    re.IGNORECASE,
)
_PASSIVE_ADJECTIVES: frozenset[str] = frozenset(
    {
        "enabled",
        "disabled",
        "required",
        "optional",
        "allowed",
        "deprecated",
        "isolated",
        "open",
        "closed",
        "fixed",
        "bounded",
        "broken",
        "hidden",
        "frozen",
        "pinned",
        "signed",
    }
)
_CODE_FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+)$", re.MULTILINE)
_RAW_SCRIPT_RE = re.compile(r"(?i)<\s*scr" + r"ipt\b")
_META_BANNER_RE = re.compile(r"(?im)^\s*[*_]{0,2}diataxis\s+register\s*:")
_INLINE_STATUS_RE = re.compile(r"^\s*(?:\*\*)?status(?:\*\*)?\s*:", re.MULTILINE)
_INLINE_CODE_RE = re.compile(r"`[^`]+`")
_SENTENCE_SPLIT_RE = re.compile(r"[.!?]+")
_PROSE_WORD_RE = re.compile(r"[A-Za-z0-9_-]+")
_STE100_PATTERNS: tuple[tuple[str, str, re.Pattern[str]], ...] = tuple(
    (bad_term, approved, re.compile(rf"\b{re.escape(bad_term)}\b"))
    for bad_term, approved in _STE100_REPLACEMENTS.items()
)
_SLOP_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = tuple(
    (slop, re.compile(rf"\b{re.escape(slop)}\b")) for slop in _SLOP_PHRASES
)
_SEVERITY_PENALTIES: dict[str, int] = {
    "critical": 40,
    "high": 15,
    "medium": 8,
    "low": 4,
}


def _strip_code_blocks(text: str) -> str:
    return _CODE_FENCE_RE.sub("", text)


def classify_diataxis_register(text: str) -> dict[str, Any]:
    """Classify Markdown text into tutorial, howto, reference, or explanation."""
    lowered = text.lower()
    scores: dict[str, int] = dict.fromkeys(DIATAXIS_REGISTERS, 0)
    matched: dict[str, list[str]] = {reg: [] for reg in DIATAXIS_REGISTERS}

    for reg, keywords in _REGISTER_KEYWORDS.items():
        for kw in keywords:
            if kw in lowered:
                scores[reg] += 1
                matched[reg].append(kw)

    # Structural cues: numbered procedures favor tutorial/howto; tables favor reference.
    if re.search(r"^\s*1\.\s+", text, re.MULTILINE):
        scores["howto"] += 1
        scores["tutorial"] += 1
    if "| :---" in text or "|---" in text:
        scores["reference"] += 2

    best_register = max(
        DIATAXIS_REGISTERS,
        key=lambda reg: (scores[reg], -DIATAXIS_REGISTERS.index(reg)),
    )
    total_hits = sum(scores.values())
    confidence = round(scores[best_register] / total_hits, 3) if total_hits > 0 else 0.25

    return {
        "register": best_register,
        "confidence": confidence,
        "scores": scores,
        "matched_cues": matched[best_register],
    }


def check_adr_rubric(text: str) -> dict[str, Any]:
    """Score a Markdown Architecture Decision Record against the dialectical ADR rubric."""
    headings = [match.group(2).strip().lower() for match in _HEADING_RE.finditer(text)]
    body_lower = text.lower()
    present: list[str] = []
    missing: list[str] = []

    for section, aliases in _ADR_SECTIONS.items():
        found_heading = any(any(alias in h for alias in aliases) for h in headings)
        found_inline = section == "status" and bool(_INLINE_STATUS_RE.search(body_lower))
        if found_heading or found_inline:
            present.append(section)
        else:
            missing.append(section)

    score = round((len(present) / len(_ADR_SECTIONS)) * 100.0, 1)
    return {
        "passed": len(missing) == 0,
        "score": score,
        "present_sections": present,
        "missing_sections": missing,
        "required_total": len(_ADR_SECTIONS),
    }


def _check_heading_jumps(prose: str, findings: list[dict[str, Any]]) -> None:
    prev_level = 0
    for match in _HEADING_RE.finditer(prose):
        level = len(match.group(1))
        if prev_level > 0 and level > prev_level + 1:
            findings.append(
                {
                    "rule_id": "DOC_HEADING_JUMP",
                    "severity": "medium",
                    "message": f"Heading jumped from H{prev_level} to H{level}: {match.group(2).strip()}",
                }
            )
        prev_level = level


def _lint_prose_line(
    lineno: int,
    line: str,
    max_sentence_words: int,
    findings: list[dict[str, Any]],
) -> None:
    stripped = line.strip()
    if not stripped or stripped.startswith(("|", "---")):
        return

    if _RAW_SCRIPT_RE.search(line):
        findings.append(
            {
                "rule_id": "DOC_RAW_SCRIPT_TAG",
                "severity": "critical",
                "line": lineno,
                "message": "Raw script HTML tag forbidden in technical Markdown.",
            }
        )

    if _META_BANNER_RE.search(line):
        findings.append(
            {
                "rule_id": "DOC_META_BANNER",
                "severity": "high",
                "line": lineno,
                "message": "Synthetic 'Diataxis register:' meta-banner forbidden in public Markdown.",
            }
        )

    if "\u2014" in line or " -- " in line:
        findings.append(
            {
                "rule_id": "DOC_EM_DASH",
                "severity": "medium",
                "line": lineno,
                "message": "Em-dash punctuation detected; use colons, commas, or split sentences.",
            }
        )

    for p_match in _PASSIVE_RE.finditer(line):
        participle = p_match.group(1).lower()
        if participle not in _PASSIVE_ADJECTIVES:
            findings.append(
                {
                    "rule_id": "STE100_PASSIVE_VOICE",
                    "severity": "medium",
                    "line": lineno,
                    "message": f"Passive construction '{p_match.group(0)}'; rewrite in active voice.",
                }
            )

    lowered_line = line.lower()
    for bad_term, approved, pat in _STE100_PATTERNS:
        if pat.search(lowered_line):
            findings.append(
                {
                    "rule_id": "STE100_UNAPPROVED_WORD",
                    "severity": "low",
                    "line": lineno,
                    "message": f"Replace '{bad_term}' with approved ASD-STE100 term '{approved}'.",
                }
            )

    for slop, pat in _SLOP_PATTERNS:
        if pat.search(lowered_line):
            findings.append(
                {
                    "rule_id": "DOC_AI_SLOP",
                    "severity": "high",
                    "line": lineno,
                    "message": f"Cliche filler phrase '{slop}' detected; replace with concrete fact.",
                }
            )

    if not stripped.startswith("#") and not stripped.startswith(">"):
        clean_line = _INLINE_CODE_RE.sub("CODE", stripped)
        for sentence in _SENTENCE_SPLIT_RE.split(clean_line):
            words = [w for w in _PROSE_WORD_RE.findall(sentence) if w]
            if len(words) > max_sentence_words:
                findings.append(
                    {
                        "rule_id": "STE100_SENTENCE_LENGTH",
                        "severity": "low",
                        "line": lineno,
                        "message": f"Sentence has {len(words)} words (limit {max_sentence_words}).",
                    }
                )


def lint_technical_prose(text: str, *, max_sentence_words: int = 28) -> dict[str, Any]:
    """Lint Markdown prose for ASD-STE100 clarity, passive voice, em-dashes, and slop."""
    prose = _strip_code_blocks(text)
    findings: list[dict[str, Any]] = []
    _check_heading_jumps(prose, findings)
    for lineno, line in enumerate(prose.splitlines(), start=1):
        _lint_prose_line(lineno, line, max_sentence_words, findings)

    penalty = sum(_SEVERITY_PENALTIES.get(item["severity"], 4) for item in findings)
    score = max(0.0, round(100.0 - penalty, 1))
    blocking = [f for f in findings if f["severity"] in {"critical", "high", "medium"}]
    return {
        "passed": len(blocking) == 0 and score >= 80.0,
        "score": score,
        "finding_count": len(findings),
        "findings": findings,
    }


def evaluate_doc_publication(
    text: str,
    *,
    require_adr: bool = False,
    expected_register: str | None = None,
) -> dict[str, Any]:
    """Run Diataxis classification, ASD-STE100 linting, and optional ADR rubric check."""
    diataxis = classify_diataxis_register(text)
    prose_lint = lint_technical_prose(text)
    adr = check_adr_rubric(text) if require_adr else None

    register_match = (
        expected_register is None or diataxis["register"] == expected_register.strip().lower()
    )
    passed = bool(prose_lint["passed"]) and register_match and (adr["passed"] if adr else True)
    return {
        "battery": BATTERY_NAME,
        "version": BATTERY_VERSION,
        "workflow": WORKFLOW_ID,
        "passed": passed,
        "diataxis": diataxis,
        "expected_register": expected_register,
        "register_match": register_match,
        "prose_lint": prose_lint,
        "adr_rubric": adr,
    }


class DocPublishingBatteryPlugin:
    """HarnessPack v1.1 starter battery for Diataxis, ADR, and ASD-STE100 checks."""

    name = BATTERY_NAME
    version = BATTERY_VERSION
    tier = "battery"
    pack_protocol = PACK_PROTOCOL
    private_quarantined = False
    allow_public_release = True

    def _tool_publish_check(self, arguments: dict[str, Any]) -> dict[str, Any]:
        text = str(arguments.get("text") or "")
        require_adr = bool(arguments.get("require_adr", False))
        expected_raw = arguments.get("expected_register")
        expected = str(expected_raw).strip().lower() if isinstance(expected_raw, str) else None
        return evaluate_doc_publication(
            text,
            require_adr=require_adr,
            expected_register=expected,
        )

    @hookimpl
    def register_workflows(self) -> list[dict[str, Any]]:
        """Register the declarative battery_doc_publication_flow workflow."""
        return [
            {
                "id": WORKFLOW_ID,
                "name": WORKFLOW_ID,
                "pack": PACK_NAME,
                "protocol": PACK_PROTOCOL,
                "source": PACK_NAME,
                "spec_path": "workflows/pack_doc_publication_flow.yaml",
                "spec_file": "workflows/pack_doc_publication_flow.yaml",
                "stages": [
                    "wave-1-classify",
                    "wave-2-lint",
                    "wave-3-adr-rubric",
                    "wave-4-publish-gate",
                ],
                "fail_closed": True,
            }
        ]

    @hookimpl
    def register_mcp_tools(self) -> list[dict[str, Any]]:
        """Expose battery_doc_publish_check over JSON-RPC 2.0 MCP."""
        return [
            {
                "name": "battery_doc_publish_check",
                "description": (
                    "Classify Diataxis register, lint ASD-STE100 active-voice prose, "
                    "and optionally score dialectical ADR rubric completeness."
                ),
                "source": BATTERY_NAME,
                "inputSchema": {
                    "type": "object",
                    "required": ["text"],
                    "properties": {
                        "text": {"type": "string"},
                        "require_adr": {"type": "boolean"},
                        "expected_register": {"type": "string"},
                    },
                    "additionalProperties": False,
                },
                "handler": self._tool_publish_check,
            }
        ]

    @hookimpl
    def register_skill_chains(self) -> list[dict[str, Any]]:
        """Expose 3 public-facing documentation and eloquence publishing skill chains."""
        return [
            {
                "chain_id": "doc-publishing-diataxis-public",
                "pack": PACK_NAME,
                "modality": "universal",
                "skills": [
                    "battery-doc-publishing",
                    "publishing-craft",
                    "eloquence-voice-ghostwriter",
                    "rostra-debate",
                    "eloquence-academic-editorial",
                ],
                "terminal_skill": "eloquence-academic-editorial",
                "eloquence_gate": True,
                "trigger_keywords": ["diataxis", "docs-publish", "editorial-audit"],
                "description": (
                    "Structure technical documentation along Diataxis quadrants and verify "
                    "factual rigor through debate and editorial polish."
                ),
            },
            {
                "chain_id": "doc-publishing-keynote-story-public",
                "pack": PACK_NAME,
                "modality": "desired",
                "skills": [
                    "battery-doc-publishing",
                    "publishing-craft",
                    "eloquence-storytelling-dramaturgy",
                    "rostra-debate",
                    "eloquence-story-keynote",
                ],
                "terminal_skill": "eloquence-story-keynote",
                "eloquence_gate": True,
                "trigger_keywords": ["keynote", "sparkline", "cadence"],
                "description": (
                    "Craft high-cadence technical keynotes with prosodic pause profiling, "
                    "debate pressure-testing, and keynote delivery structure."
                ),
            },
            {
                "chain_id": "doc-publishing-voice-essay-public",
                "pack": PACK_NAME,
                "modality": "possible",
                "skills": [
                    "battery-doc-publishing",
                    "publishing-craft",
                    "eloquence-forensic-debate",
                    "rostra-debate",
                    "eloquence-voice-ghostwriter",
                ],
                "terminal_skill": "eloquence-voice-ghostwriter",
                "eloquence_gate": True,
                "trigger_keywords": ["essay", "anti-slop", "voice-dna"],
                "description": (
                    "Strip AI-writing patterns and preserve authentic author voice across "
                    "long-form public technical essays."
                ),
            },
        ]

    @hookimpl
    def register_host_assets(self) -> dict[str, Any]:
        """Expose host skill, conditional rules, and workflow asset descriptors under 8000 chars."""
        return {
            "pack": PACK_NAME,
            "tier": "battery",
            "protocol": PACK_PROTOCOL,
            "skills": ["skills/battery-doc-publishing/SKILL.md"],
            "rules": [
                "rules/battery-doc-publishing.md",
                "rules/skill-chaining-eloquence-gate.md",
                "rules/keep-a-changelog-and-commits.md",
            ],
            "agents": [],
            "workflows": ["workflows/pack_doc_publication_flow.yaml"],
            "hooks": [],
            "max_hook_chars": MAX_HOOK_CHARS,
        }

    @hookimpl
    def register_factory_lines(self) -> list[dict[str, Any]]:
        """Register battery-doc-publishing Open Factory Spec production line metadata."""
        return [
            {
                "line_id": "battery-doc-publishing-line",
                "id": "battery-doc-publishing-line",
                "name": "battery-doc-publishing-line",
                "pack": PACK_NAME,
                "tier": "battery",
                "factory_spec": "factory.yaml",
                "ofs_version": "ofs/v1",
                "wire_protocol": PACK_PROTOCOL,
                "stages": list(FACTORY_STAGES),
                "archetype": "harness-battery-public",
                "private_quarantined": False,
                "allow_public_release": True,
            }
        ]
