"""Deterministic multi-target eloquence linter & corpus auditor for domain:eloquence/targets/."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

try:
    import fitz  # type: ignore[import-untyped]
except ImportError:  # pragma: no cover - optional in bare stdlib environments
    fitz = None  # type: ignore[assignment]

try:
    from ._tqr_compat import invoke_pack_tool, pack_root
except ImportError:
    from _tqr_compat import invoke_pack_tool, pack_root


WORD_RE = re.compile(r"[^\W_]+", re.UNICODE)
SENTENCE_SPLIT_RE = re.compile(r"[.!?]+(?:\s+|$)")
NO_HELLO_ONLY_RE = re.compile(
    r"^\s*(?:hi|hello|hey|pryvit|vitayu|dobryy den)[!.,?\s]*(?:quick question|are you around|ye khvylyna|ty tut)?[?!.\s]*$",
    re.IGNORECASE,
)

AI_SLOP_PHRASES: tuple[str, ...] = (
    "certainly!",
    "great question!",
    "let's dive in",
    "let us dive in",
    "in today's fast-paced world",
    "it is important to note",
    "thrilled to announce",
    "humbled to announce",
    "game-changer",
    "game changer",
    "revolutionary",
    "delve",
    "tapestry",
    "synergy",
    "unleash",
    "paradigm shift",
)

METASYNTACTIC_RE = re.compile(r"\b(?:foo|bar|baz|qux)\b", re.IGNORECASE)
_CODE_FENCE_RE = re.compile(r"```[\s\S]*?```")
_ENCYC_QUOTES_RE = re.compile(r'["""][^"""]{0,200}["""]|\[[^\]\n]{1,250}\]')
_ENCYC_FP_UK_RE = re.compile(r"\b(?:my|nash[aeiy]?|meni|nam|vy|vash[aeiy]?)\b", re.IGNORECASE)
_ENCYC_FP_ANY_RE = re.compile(
    r"\b(?:i|we|our|us|you|your|my|nash[aeiy]?|meni|nam|vy|vash[aeiy]?)\b",
    re.IGNORECASE,
)
_ENCYC_HEADING_RE = re.compile(r"^\s*(?:#{1,6}\s+|={2,6}[^=\n]+={2,6}\s*$)", re.MULTILINE)
_ENCYC_PARA_SPLIT_RE = re.compile(r"\n\s*\n")
_ENCYC_SENT_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")
_ENCYC_DEF_LEAD_RE = re.compile(r"(?:--|\b(?:is|are|was|were|ye|tse)\b)", re.IGNORECASE)


@dataclass(frozen=True, slots=True)
class TargetProfile:
    """Constraint profile for a single eloquence output target."""

    slug: str
    house_profile: str
    diataxis_quadrant: str
    min_words: int
    max_words: int
    min_sentence_stddev: float
    require_quickstart: bool = False
    require_when_not_to_use: bool = False
    ban_nohello: bool = False


TARGET_PROFILES: dict[str, TargetProfile] = {
    "email": TargetProfile("email", "pragprog", "how-to", 25, 350, 1.8),
    "slack_messengers": TargetProfile("slack_messengers", "pragprog", "how-to", 12, 220, 1.5, ban_nohello=True),
    "social_media_post": TargetProfile("social_media_post", "oreilly", "explanation", 85, 220, 2.5),
    "article": TargetProfile("article", "oreilly", "explanation", 150, 4500, 3.0),
    "book": TargetProfile("book", "nostarch", "explanation", 250, 25000, 3.5),
    "research": TargetProfile("research", "editorial_corpus", "explanation", 200, 12000, 3.0),
    "encyclopedic_article": TargetProfile("encyclopedic_article", "editorial_corpus", "reference", 40, 2500, 2.0),
    "ai_chat_response": TargetProfile("ai_chat_response", "pragprog", "how-to", 20, 1200, 1.8, require_when_not_to_use=True),
    "speech": TargetProfile("speech", "oreilly", "explanation", 120, 3000, 3.0),
    "presentation": TargetProfile("presentation", "kr", "reference", 15, 600, 1.2),
    "website": TargetProfile("website", "oreilly", "explanation", 40, 2500, 2.5),
    "github_readme": TargetProfile("github_readme", "pragprog", "how-to", 30, 2500, 1.5, require_quickstart=True),
    "rfc_adr_memo": TargetProfile("rfc_adr_memo", "oreilly", "explanation", 80, 4000, 2.5),
    "docs_runbook": TargetProfile("docs_runbook", "pragprog", "how-to", 40, 3000, 1.8, require_when_not_to_use=True),
    "personal_note": TargetProfile("personal_note", "oreilly", "explanation", 25, 600, 2.0),
    "executive_brief": TargetProfile("executive_brief", "oreilly", "explanation", 80, 1200, 2.2),
    "legal_forensic_brief": TargetProfile("legal_forensic_brief", "editorial_corpus", "reference", 150, 6000, 2.2),
}

TARGET_ALIASES: dict[str, str] = {
    "blog_article": "article",
    "pop_science_article": "article",
    "scientific_paper": "research",
}

EXTENDED_TARGETS: frozenset[str] = frozenset(
    {
        "personal_note",
        "executive_brief",
        "legal_forensic_brief",
    }
)


def resolve_target_slug(target: str) -> str:
    """Resolve canonical target slug or catalog alias to a TARGET_PROFILES key."""
    norm = (target or "").strip().lower()
    return TARGET_ALIASES.get(norm, norm)


@dataclass(frozen=True, slots=True)
class TargetAuditReport:
    """Result of auditing a draft against its target profile and TQR publishing-craft."""

    target: str
    passed: bool
    word_count: int
    char_count: int
    sentence_length_stddev: float
    violations: tuple[str, ...]


def _sentence_stddev(text: str) -> float:
    no_code = _CODE_FENCE_RE.sub(" ", text)
    chunks = [c.strip() for c in SENTENCE_SPLIT_RE.split(no_code) if c.strip()]
    lengths = [len(WORD_RE.findall(c)) for c in chunks]
    lengths = [n for n in lengths if n > 0]
    if len(lengths) < 2:
        return 0.0
    mean = sum(lengths) / len(lengths)
    var = sum((n - mean) ** 2 for n in lengths) / len(lengths)
    return math.sqrt(var)


def _check_profile_constraints(
    clean: str,
    lowered: str,
    word_count: int,
    stddev: float,
    resolved_target: str,
    profile: TargetProfile,
) -> list[str]:
    violations: list[str] = []
    if word_count < profile.min_words or word_count > profile.max_words:
        violations.append(f"word_count {word_count} outside [{profile.min_words}, {profile.max_words}]")
    if stddev < profile.min_sentence_stddev and word_count >= 40:
        violations.append(f"monotone sentence rhythm stddev={stddev:.2f} < {profile.min_sentence_stddev}")
    for phrase in AI_SLOP_PHRASES:
        if phrase in lowered:
            violations.append(f"AI-slop phrase detected: {phrase!r}")
    if METASYNTACTIC_RE.search(clean):
        violations.append("metasyntactic placeholder (foo/bar/baz/qux) detected")
    if profile.ban_nohello and NO_HELLO_ONLY_RE.match(clean):
        violations.append("bare greeting without payload violates nohello protocol")
    if profile.require_quickstart and ("quickstart" not in lowered and "install" not in lowered and "```" not in clean):
        violations.append("github_readme missing Quickstart / install command block")
    if profile.require_when_not_to_use and "when not to" not in lowered and "koly ne" not in lowered:
        violations.append(f"{resolved_target} missing 'When NOT to Use/Apply' boundary")
    return violations


def _check_encyclopedic_article(clean: str, language: str) -> list[str]:
    violations: list[str] = []
    no_quotes = _ENCYC_QUOTES_RE.sub(" ", clean)
    fp_re = _ENCYC_FP_UK_RE if language == "uk" else _ENCYC_FP_ANY_RE
    if fp_re.search(no_quotes):
        violations.append("encyclopedic_article prohibits first/second-person pronouns outside quotes")
    is_section_headed = bool(_ENCYC_HEADING_RE.match(clean))
    non_heading = "\n".join(ln for ln in clean.splitlines() if not _ENCYC_HEADING_RE.match(ln))
    paras = [p.strip() for p in _ENCYC_PARA_SPLIT_RE.split(non_heading) if p.strip()]
    first_para = paras[0] if paras else ""
    if not first_para:
        return violations
    first_sent = _ENCYC_SENT_SPLIT_RE.split(first_para)[0]
    lead_window = "\n\n".join(paras[:2]) if is_section_headed else first_para
    if first_sent.rstrip().endswith("?") or not _ENCYC_DEF_LEAD_RE.search(lead_window):
        violations.append("encyclopedic_article must open with a Genus+Differentia definition lead")
    return violations


def evaluate_target_draft(text: str, target: str, language: str = "auto") -> TargetAuditReport:
    """Evaluate a prose draft against target constraints and TQR publishing-craft."""
    resolved_target = resolve_target_slug(target)
    if resolved_target not in TARGET_PROFILES:
        raise ValueError(f"Unknown target profile: {target!r}")

    profile = TARGET_PROFILES[resolved_target]
    clean = text.strip()
    word_count = len(WORD_RE.findall(clean))
    char_count = len(clean)
    stddev = _sentence_stddev(clean)
    lowered = clean.lower()

    violations = _check_profile_constraints(clean, lowered, word_count, stddev, resolved_target, profile)
    if resolved_target == "encyclopedic_article":
        violations.extend(_check_encyclopedic_article(clean, language))

    # Invoke TQR publishing-craft battery when available for long-form prose
    if word_count >= 60:
        battery_res = invoke_pack_tool(
            "publishing-craft",
            {
                "text": clean,
                "profile": profile.house_profile,
                "language": language,
            },
        )
        for issue in battery_res.get("critical_issues", []):
            violations.append(f"publishing-craft:{issue}")

    return TargetAuditReport(
        target=resolved_target,
        passed=len(violations) == 0,
        word_count=word_count,
        char_count=char_count,
        sentence_length_stddev=round(stddev, 2),
        violations=tuple(violations),
    )


def audit_targets_corpus(root: Path | None = None) -> dict[str, Any]:
    """Verify all 17 target directories (14 core PDF bundles + 3 extended canonical surfaces)."""
    targets_dir = pack_root(root) / "targets"
    issues: list[str] = []
    pdf_total = 0

    for slug in TARGET_PROFILES:
        tdir = targets_dir / slug
        if not tdir.is_dir():
            issues.append(f"{slug}:missing_dir")
            continue

        if slug in EXTENDED_TARGETS:
            readme_path = tdir / "README.md"
            if not readme_path.is_file():
                issues.append(f"{slug}:missing_README.md")
                continue
            raw = readme_path.read_text(encoding="utf-8")
            if not raw.startswith("---\n"):
                issues.append(f"{slug}:README.md:missing_frontmatter")
            if "## When NOT to Use" not in raw:
                issues.append(f"{slug}:README.md:missing_when_not_to_use")
            continue

        for fname in ("rules.md", "examples.md", "guides_and_books.md"):
            fpath = tdir / fname
            if not fpath.is_file():
                issues.append(f"{slug}:missing_{fname}")
                continue
            raw = fpath.read_text(encoding="utf-8")
            if not raw.startswith("---\n"):
                issues.append(f"{slug}:{fname}:missing_frontmatter")
            if fname == "rules.md" and "## When NOT to Use" not in raw:
                issues.append(f"{slug}:rules.md:missing_when_not_to_use")

        manifest_path = tdir / "resources" / "manifest.json"
        if not manifest_path.is_file():
            issues.append(f"{slug}:missing_manifest")
            continue
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        entries = manifest.get("resources", [])
        if len(entries) < 2:
            issues.append(f"{slug}:fewer_than_2_pdfs:{len(entries)}")
        for entry in entries:
            pdf_path = tdir / "resources" / entry["filename"]
            if not pdf_path.is_file():
                issues.append(f"{slug}:missing_pdf:{entry['filename']}")
                continue
            data = pdf_path.read_bytes()
            if data[:5] != b"%PDF-" or hashlib.sha256(data).hexdigest() != entry.get("sha256"):
                issues.append(f"{slug}:corrupt_pdf:{entry['filename']}")
                continue
            if fitz is not None:
                with fitz.open(pdf_path) as doc:
                    if len(doc) < 2 or len(doc) != entry.get("pages"):
                        issues.append(f"{slug}:bad_pages:{entry['filename']}")
            pdf_total += 1

    return {
        "passed": len(issues) == 0 and pdf_total >= 26,
        "targets_checked": len(TARGET_PROFILES),
        "verified_pdfs": pdf_total,
        "issues": issues,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit domain:eloquence/targets/ drafts and corpus.")
    parser.add_argument(
        "--audit-corpus",
        action="store_true",
        help="Audit all 17 target directories (14 core PDF bundles + 3 extended surfaces).",
    )
    parser.add_argument(
        "--target",
        default="",
        help="Target slug or catalog alias (e.g. legal_forensic_brief, blog_article) to lint a single file.",
    )
    parser.add_argument("--file", type=Path, default=None, help="Markdown/text draft file to lint.")
    parser.add_argument("--language", default="auto", choices=["auto", "en", "uk"])
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.audit_corpus:
        res = audit_targets_corpus()
        status = "PASS" if res["passed"] else "FAIL"
        print(f"{status}: targets={res['targets_checked']} pdfs={res['verified_pdfs']} issues={res['issues']}")
        return 0 if res["passed"] else 1

    if not args.target or args.file is None:
        parser.error("Provide --audit-corpus OR (--target and --file)")

    rep = evaluate_target_draft(args.file.read_text(encoding="utf-8"), target=args.target, language=args.language)
    status = "PASS" if rep.passed else "FAIL"
    print(
        f"{status} [{rep.target}]: words={rep.word_count} chars={rep.char_count} "
        f"stddev={rep.sentence_length_stddev} violations={rep.violations}"
    )
    return 0 if rep.passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
