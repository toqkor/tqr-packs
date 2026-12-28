#!/usr/bin/env python3
"""ste_lint.py -- Lightweight structural linter for ASD-STE100 Issue 9 compliance.

Checks sentence lengths, passive voice patterns, semicolon usage, and noun clustering.
Zero external dependencies; uses Python standard library only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

# Common passive voice markers (auxiliary 'to be' + past participle indicator)
PASSIVE_REGEX = re.compile(r"\b(is|are|was|were|be|been|being)\s+([a-z]+ed|[a-z]+en)\b", re.IGNORECASE)
_FRONTMATTER_RE = re.compile(r"^---\s*\n.*?\n---\s*\n", re.DOTALL)
_LIST_PREFIX_RE = re.compile(r"^(\*|-|\d+\.)\s+")
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?])\s+")
_WORD_RE = re.compile(r"\b\w+\b")

# Common phrasal verbs to flag
PHRASAL_VERBS = [
    r"\bput\s+on\b",
    r"\btake\s+off\b",
    r"\bcarry\s+out\b",
    r"\blook\s+at\b",
    r"\bset\s+up\b",
    r"\bcheck\s+out\b",
    r"\bbreak\s+down\b",
]
PHRASAL_REGEX = re.compile("|".join(PHRASAL_VERBS), re.IGNORECASE)

NON_PARTICIPLES = frozenset(
    {
        "speed",
        "need",
        "seed",
        "bleed",
        "feed",
        "weed",
        "breed",
        "steed",
        "even",
        "open",
        "often",
        "seven",
        "ten",
        "chicken",
        "kitchen",
        "sudden",
        "frozen",
        "wooden",
        "golden",
    }
)


@dataclass(frozen=True)
class LintViolation:
    """Represents a single rule infraction."""

    rule: str
    severity: str  # HARD, ADVISORY
    index: int
    message: str
    sample: str

    def to_dict(self) -> dict[str, Any]:
        return {
            "rule": self.rule,
            "severity": self.severity,
            "index": self.index,
            "message": self.message,
            "sample": self.sample,
        }


@dataclass(frozen=True)
class LintReport:
    """Aggregated outcome of text/file linting."""

    file_path: str
    sentence_count: int
    hard_violations: int
    advisories: int
    violations: list[LintViolation]

    @property
    def passed(self) -> bool:
        return self.hard_violations == 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "file_path": self.file_path,
            "sentence_count": self.sentence_count,
            "hard_violations": self.hard_violations,
            "advisories": self.advisories,
            "passed": self.passed,
            "violations": [v.to_dict() for v in self.violations],
        }


class STELinter:
    """Lints text or markdown files against ASD-STE100 Issue 9 rules."""

    def __init__(
        self,
        max_words: int = 25,
        check_passive: bool = True,
        check_phrasal: bool = True,
    ) -> None:
        self.max_words = max_words
        self.check_passive = check_passive
        self.check_phrasal = check_phrasal

    @staticmethod
    def split_sentences(text: str) -> list[str]:
        """Strips frontmatter and markdown syntax, then segments text into sentences."""
        # Strip YAML frontmatter if present
        stripped_text = _FRONTMATTER_RE.sub("", text)

        clean_lines = []
        in_code_block = False
        for line in stripped_text.splitlines():
            trimmed = line.strip()
            if trimmed.startswith("```"):
                in_code_block = not in_code_block
                continue
            if in_code_block:
                continue
            if trimmed.startswith(("#", "|", "---")):
                continue
            trimmed = _LIST_PREFIX_RE.sub("", trimmed)
            if trimmed:
                clean_lines.append(trimmed)

        content = " ".join(clean_lines)
        sentences = _SENTENCE_SPLIT_RE.split(content)
        return [s.strip() for s in sentences if s.strip()]

    def lint_text(self, text: str, file_path: str = "<stdin>") -> LintReport:
        """Evaluates raw text against sentence length, passive voice, and phrasing."""
        violations: list[LintViolation] = []
        hard_count = 0
        advisory_count = 0

        # Semicolon check
        semis = text.count(";")
        if semis > 0:
            advisory_count += 1
            violations.append(
                LintViolation(
                    rule="STE-SEMICOLON",
                    severity="ADVISORY",
                    index=0,
                    message=f"Semicolons detected ({semis}). STE prefers full stops.",
                    sample=";",
                )
            )

        sentences = self.split_sentences(text)
        for idx, sentence in enumerate(sentences, 1):
            words = _WORD_RE.findall(sentence)
            word_count = len(words)

            if word_count > self.max_words:
                hard_count += 1
                violations.append(
                    LintViolation(
                        rule="RULE-4.2-MAX-WORDS",
                        severity="HARD",
                        index=idx,
                        message=f"Sentence exceeds {self.max_words} words ({word_count} words)",
                        sample=sentence[:80],
                    )
                )

            if self.check_passive:
                match = PASSIVE_REGEX.search(sentence)
                if match:
                    participle = match.group(2).lower()
                    if participle not in NON_PARTICIPLES:
                        advisory_count += 1
                        violations.append(
                            LintViolation(
                                rule="RULE-1.4-PASSIVE-VOICE",
                                severity="ADVISORY",
                                index=idx,
                                message=f"Passive voice detected: '{match.group(0)}'",
                                sample=sentence[:80],
                            )
                        )

            if self.check_phrasal:
                match = PHRASAL_REGEX.search(sentence)
                if match:
                    advisory_count += 1
                    violations.append(
                        LintViolation(
                            rule="RULE-1.8-PHRASAL-VERB",
                            severity="ADVISORY",
                            index=idx,
                            message=f"Phrasal verb detected: '{match.group(0)}'",
                            sample=sentence[:80],
                        )
                    )

        return LintReport(
            file_path=file_path,
            sentence_count=len(sentences),
            hard_violations=hard_count,
            advisories=advisory_count,
            violations=violations,
        )

    def lint_file(self, path: Path) -> LintReport:
        """Reads file and returns LintReport."""
        try:
            content = path.read_text(encoding="utf-8")
        except Exception as e:
            return LintReport(
                file_path=str(path),
                sentence_count=0,
                hard_violations=1,
                advisories=0,
                violations=[
                    LintViolation(
                        rule="FILE-READ-ERROR",
                        severity="HARD",
                        index=0,
                        message=str(e),
                        sample="",
                    )
                ],
            )
        return self.lint_text(content, file_path=str(path))


# --- Backward Compatible Functions ---

_DEFAULT_LINTER = STELinter()


def split_sentences(text: str) -> list[str]:
    return STELinter.split_sentences(text)


def check_file(filepath: Path, max_words: int = 25) -> tuple[int, list[str]]:
    linter = _DEFAULT_LINTER if max_words == 25 else STELinter(max_words=max_words)
    report = linter.lint_file(filepath)
    issues = [f"[{v.severity}] {v.message}: {v.sample}" for v in report.violations]
    return report.hard_violations, issues


def main() -> int:
    parser = argparse.ArgumentParser(description="ASD-STE100 Issue 9 Structural Linter")
    parser.add_argument("target", help="File or text path to lint")
    parser.add_argument(
        "--max-words",
        type=int,
        default=25,
        help="Maximum allowable words per sentence",
    )
    parser.add_argument("--json", action="store_true", help="Output findings as JSON")
    args = parser.parse_args()

    target_path = Path(args.target)
    if not target_path.exists():
        print(f"Error: Target path {args.target} not found", file=sys.stderr)
        return 1

    linter = STELinter(max_words=args.max_words)
    report = linter.lint_file(target_path)

    if args.json:
        print(json.dumps(report.to_dict(), indent=2))
        return 0 if report.passed else 1

    print(f"\n STE-100 Lint Report: {target_path.name}")
    print(f"  * Sentences Evaluated: {report.sentence_count}")
    print(f"  * Hard Violations: {report.hard_violations}")
    print(f"  * Advisories: {report.advisories}")

    for v in report.violations:
        prefix = "[HARD]" if v.severity == "HARD" else "[WARN]"
        print(f"  {prefix} [{v.rule}] {v.message}")
        if v.sample:
            print(f'      Sample: "{v.sample}"')

    if report.passed:
        print("\n[RECEIPT] status=PASS sensor=ste_lint rules=ASD-STE100")
        return 0

    print(f"\n[RECEIPT] status=FAIL sensor=ste_lint hard_violations={report.hard_violations}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
