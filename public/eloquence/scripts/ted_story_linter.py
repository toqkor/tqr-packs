"""Deterministic TED-style micro-story linter for living speech and high-EQ persuasion."""

from __future__ import annotations

import argparse
import json
import math
import re
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

HASHTAG_RE = re.compile(r"(?<!\w)#[A-Za-z0-9_]{2,50}")
WORD_RE = re.compile(r"[^\W_]+", re.UNICODE)
SENTENCE_SPLIT_RE = re.compile(r"[.!?]+(?:\s+|$)")

MIN_STORY_CHARS = 600
MAX_STORY_CHARS = 1150
MIN_STORY_WORDS = 85
MAX_STORY_WORDS = 185
MAX_HOOK_CHARS = 220
MIN_SENTENCE_STDDEV = 2.5

HARD_SELL_PHRASES: tuple[str, ...] = (
    "hire me",
    "open to work",
    "looking for a role",
    "looking for a job",
    "dm me for opportunities",
    "schedule an interview",
)

AI_CLICHE_PHRASES: tuple[str, ...] = (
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


@dataclass(frozen=True, slots=True)
class TedStoryReport:
    """Evaluation report for a TED-style short story or LinkedIn post."""

    passed: bool
    char_count: int
    word_count: int
    hook_chars: int
    sentence_length_stddev: float
    violations: tuple[str, ...]


def _sentence_stddev(prose: str) -> float:
    chunks = [chunk.strip() for chunk in SENTENCE_SPLIT_RE.split(prose) if chunk.strip()]
    lengths = [len(WORD_RE.findall(chunk)) for chunk in chunks]
    lengths = [n for n in lengths if n > 0]
    if len(lengths) < 2:
        return 0.0
    mean = sum(lengths) / len(lengths)
    variance = sum((n - mean) ** 2 for n in lengths) / len(lengths)
    return math.sqrt(variance)


def evaluate_ted_micro_story(text: str) -> TedStoryReport:
    """Audit a post against Chris Anderson TED Talk brevity, rhythm, and gift-over-pitch laws."""
    clean = text.strip()
    char_count = len(clean)
    prose_without_tags = HASHTAG_RE.sub("", clean).strip()
    words = WORD_RE.findall(prose_without_tags)
    word_count = len(words)

    non_empty_lines = [line.strip() for line in clean.splitlines() if line.strip()]
    hook_chars = len("\n".join(non_empty_lines[:2])) if non_empty_lines else 0
    stddev = _sentence_stddev(prose_without_tags)

    violations: list[str] = []
    if char_count < MIN_STORY_CHARS or char_count > MAX_STORY_CHARS:
        violations.append(f"char_count {char_count} outside [{MIN_STORY_CHARS}, {MAX_STORY_CHARS}]")
    if word_count < MIN_STORY_WORDS or word_count > MAX_STORY_WORDS:
        violations.append(f"word_count {word_count} outside [{MIN_STORY_WORDS}, {MAX_STORY_WORDS}]")
    if hook_chars == 0 or hook_chars > MAX_HOOK_CHARS:
        violations.append(f"hook_chars {hook_chars} exceeds {MAX_HOOK_CHARS}")
    if stddev < MIN_SENTENCE_STDDEV:
        violations.append(f"monotone sentence rhythm stddev={stddev:.2f} < {MIN_SENTENCE_STDDEV}")

    lowered = prose_without_tags.lower()
    for phrase in HARD_SELL_PHRASES:
        if phrase in lowered:
            violations.append(f"hard-sell phrase detected: '{phrase}'")
    for phrase in AI_CLICHE_PHRASES:
        if phrase in lowered:
            violations.append(f"AI/corporate cliche detected: '{phrase}'")

    if "?" not in prose_without_tags and "..." not in prose_without_tags:
        violations.append("missing conversational reflection or open question")

    return TedStoryReport(
        passed=len(violations) == 0,
        char_count=char_count,
        word_count=word_count,
        hook_chars=hook_chars,
        sentence_length_stddev=round(stddev, 2),
        violations=tuple(violations),
    )


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint for auditing a markdown/text file or 12-post JSON queue."""
    parser = argparse.ArgumentParser(description="Audit TED-style micro-stories in domain:eloquence.")
    parser.add_argument("--file", type=Path, default=None, help="Single text/markdown file to evaluate.")
    parser.add_argument(
        "--plan-json",
        type=Path,
        default=None,
        help="Path to a JSON post queue ({'posts': [{'id', 'body'}]}).",
    )
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.file is not None:
        report = evaluate_ted_micro_story(args.file.read_text(encoding="utf-8"))
        status = "PASS" if report.passed else "FAIL"
        print(
            f"{status}: chars={report.char_count} words={report.word_count} "
            f"hook={report.hook_chars} stddev={report.sentence_length_stddev} violations={report.violations}"
        )
        return 0 if report.passed else 1

    if args.plan_json is None:
        parser.error("either --file or --plan-json is required")
    if args.plan_json is None:
        parser.error("either --file or --plan-json is required")
    raw = json.loads(args.plan_json.read_text(encoding="utf-8"))
    posts = raw.get("posts", [])
    passed = 0
    for item in posts:
        rep = evaluate_ted_micro_story(str(item.get("body", "")))
        if rep.passed:
            passed += 1
        else:
            print(f"FAIL {item.get('id')}: {rep.violations}")
    print(f"TED_LINT: {passed}/{len(posts)} posts passed.")
    return 0 if passed == len(posts) else 1


if __name__ == "__main__":
    raise SystemExit(main())
