#!/usr/bin/env python3
"""Bilingual (EN/UK/RU) Human Prose & Anti-AI-Slop / Kantselearyt Linter.

Detects 22 AI-writing and bureaucratic-jargon (kantselyaryt) failure classes across
English, Ukrainian, and Russian prose, and merges deterministic checks with the
TQR ``publishing-craft`` battery via ``TqrClient``.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

try:
    from ._tqr_compat import invoke_pack_tool, resolve_tqr_home
except ImportError:
    from _tqr_compat import invoke_pack_tool, resolve_tqr_home

WORD_RE = re.compile(r"[^\W_]+", re.UNICODE)
SENTENCE_SPLIT_RE = re.compile(r"[.!?]+(?:\s+|$)")
FRONTMATTER_RE = re.compile(r"\A---\s*\n.*?\n---\s*\n?", re.DOTALL)
CODE_BLOCK_RE = re.compile(r"```.*?```", re.DOTALL)
BOLD_BULLET_RE = re.compile(r"^\s*[-*]\s+\*\*[^*]{1,80}:\*\*", re.MULTILINE)
EMOJI_BULLET_RE = re.compile(r"(?:^|\s)[\U0001F300-\U0001FAFF\u2600-\u27BF](?:\s|$)")

UK_SPECIFIC_RE = re.compile(r"[\u0404\u0454\u0406\u0456\u0407\u0457\u0490\u0491]")
RU_SPECIFIC_RE = re.compile(r"[\u0401\u0451\u042a\u044a\u042b\u044b\u042d\u044d]")
CYRILLIC_RE = re.compile(r"[\u0400-\u04FF]")


@dataclass(frozen=True, slots=True)
class FailureRule:
    """Definition of a single prose failure class."""

    rule_id: str
    category: str  # "ai_slop" | "kantselearyt"
    severity: float
    description: str
    patterns: tuple[re.Pattern[str], ...] = ()


def _compile_all(items: Sequence[str], flags: int = re.IGNORECASE | re.UNICODE) -> tuple[re.Pattern[str], ...]:
    return tuple(re.compile(p, flags) for p in items)


FAILURE_CLASS_CATALOG: tuple[FailureRule, ...] = (
    FailureRule(
        rule_id="contrastive_reversal_pivot",
        category="ai_slop",
        severity=10.0,
        description="Formulaic 'It's not X, it's Y' / 'Tse ne prosto X, tse Y' contrastive pivot.",
        patterns=_compile_all((
            r"\bit(?:'s| is)\s+not\s+(?:just|only|merely|about)\b[^.!?]{2,90}[,;\u2013\u2014-]\s*(?:it(?:'s| is)|but)\b",
            r"\bnot\s+just\s+[^.!?,;]{2,60},\s*but\b",
            r"tse\s+ne\s+(?:prosto|lyshe|tilky)\s+[^.!?]{2,90}[,;\u2013\u2014-]\s*(?:tse|a)\b",
            r"eto\s+ne\s+(?:prosto|tolko|lysh)\s+[^.!?]{2,90}[,;\u2013\u2014-]\s*(?:eto|a)\b",
        )),
    ),
    FailureRule(
        rule_id="em_dash_overuse",
        category="ai_slop",
        severity=8.0,
        description="More than 2 em-dashes (--) per 150 words.",
    ),
    FailureRule(
        rule_id="rlhf_throat_clearing",
        category="ai_slop",
        severity=12.0,
        description="RLHF chatbot throat-clearing and empty scene-setting.",
        patterns=_compile_all((
            r"\b(?:certainly|sure|absolutely|great question)\s*!",
            r"\blet(?:'s| us)\s+dive\s+in\b",
            r"\bin\s+today(?:'s|s)\s+fast-paced\b",
            r"\bu\s+suchasnomu\s+shvydkoplynnomu\s+sviti\b",
            r"\bvarto\s+zaznachyty,\s*shcho\b",
            r"\bna\s+sohodnishniy\s+den\b",
            r"\bv\s+sovremennom\s+bystro\s+menyayushchemsya\s+myre\b",
            r"\bstoyt\s+otmetyt,\s*chto\b",
        )),
    ),
    FailureRule(
        rule_id="significance_inflation",
        category="ai_slop",
        severity=10.0,
        description="Grandiose significance inflation ('testament to', 'pivotal', 'vidihraye klyuchovu rol').",
        patterns=_compile_all((
            r"\b(?:testament\s+to|pivotal|indelible\s+mark|watershed\s+moment)\b",
            r"vidihra(?:ye|yut)\s+klyuchovu\s+rol",
            r"bezpretsedentn\w+",
            r"nezabutn\w+\s+slid",
            r"yhra(?:et|yut)\s+klyuchevuyu\s+rol",
            r"bespretsedentn\w+",
        )),
    ),
    FailureRule(
        rule_id="copula_avoidance",
        category="kantselearyt",
        severity=8.0,
        description="Pompous copula avoidance instead of 'is/are/ye'.",
        patterns=_compile_all((
            r"\b(?:serves|stands|acts|functions)\s+as\b",
            r"vystupa(?:ye|yut)\s+(?:yak|v\s+yakosti)",
            r"sluhu(?:ye|yut)\s+yak",
            r"vystupa(?:et|yut)\s+v\s+kachestve",
            r"sluzh(?:yt|at)\s+v\s+kachestve",
        )),
    ),
    FailureRule(
        rule_id="banned_ai_buzzwords",
        category="ai_slop",
        severity=10.0,
        description="High-frequency LLM vocabulary ('delve', 'tapestry', 'seamless', 'zanurytysya').",
        patterns=_compile_all((
            r"\b(?:delve|tapestry|seamless|seamlessly|leverage|foster|unleash|landscape|underscores|vibrant|symphony|synergy)\b",
            r"zanuryt\w+|hobelen\w*|bezshovn\w+|rozkryt\w+\s+potentsial|landshaft\w*|pidkreslyu\w+",
            r"pohruzyt\w+|besshovn\w+|raskryt\w+\s+potentsyal",
        )),
    ),
    FailureRule(
        rule_id="uk_kantselearyt_calques",
        category="kantselearyt",
        severity=12.0,
        description="Ukrainian bureaucratic calques per Kurylo / Antonenko-Davydovych / Ponomariv.",
        patterns=_compile_all((
            r"pryyma(?:ty|ye|yut|v|la|ly)\s+uchast",
            r"na\s+protyazi\s+(?:roku|dnya|tyzhnya|misyatsya|chasu|stolit|\d)",
            r"yavlya(?:yetsya|yutsya|vsya|lasya)\b",
            r"zdiysnyu(?:vaty|ye|yut)\s+(?:vykonannya|perevirku|oplatu|kontrol)",
            r"po\s+krayniy\s+miri",
            r"dan(?:yy|a|e|i|oho|omu|ym|oyi|iy|ykh)\s+(?:pidkhid|metod|instrument|dokument|fayl)",
            r"v\s+zv['']yazku\s+z\s+tym",
            r"na\s+rakhunok\s+(?:tsoho|toho)",
            r"bilsh\s+(?:detalnishe|krashche|hirshe|tochnishe)",
            r"sam(?:yy|a|e|i)\s+(?:krashchyy|hirshyy|holovnyy|vazhlyvyy)",
        )),
    ),
    FailureRule(
        rule_id="uk_active_participles",
        category="kantselearyt",
        severity=10.0,
        description="Unnatural Ukrainian active participles in -uyuchyy/-yuyuchyy/-ayuchyy/-yayuchyy.",
        patterns=_compile_all((
            r"\b(?:diyuch|isnuyuch|pratsyuyuch|zrostayuch|keruyuch|vykonuyuch|nastupayuch|otochuyuch|pochatkuyuch|vidpochyvayuch)(?:yy|a|e|i|oho|omu|ym|oyi|iy|ykh|ymy)\b",
        )),
    ),
    FailureRule(
        rule_id="monotone_sentence_cadence",
        category="ai_slop",
        severity=10.0,
        description="Monotone sentence length distribution (sigma < 2.8 across >= 5 sentences).",
    ),
    FailureRule(
        rule_id="false_urgency_or_hype",
        category="ai_slop",
        severity=8.0,
        description="Inflated hype labels ('game-changer', 'revolutionary', 'revolyutsiynyy').",
        patterns=_compile_all((
            r"\b(?:game-?changer|revolutionary|groundbreaking|cutting-edge|paradigm\s+shift)\b",
            r"revolyutsiyn\w+|proryvn\w+",
            r"revolyutsyonn\w+",
        )),
    ),
    FailureRule(
        rule_id="sycophantic_opening_closing",
        category="ai_slop",
        severity=8.0,
        description="Sycophantic assistant framing ('I hope this helps', 'Spodivayusya, tse dopomozhe').",
        patterns=_compile_all((
            r"\b(?:i\s+hope\s+this\s+helps|feel\s+free\s+to\s+ask|happy\s+to\s+help|thrilled\s+to\s+announce|humbled\s+to\s+announce)\b",
            r"spodivayusya,\s*tse\s+dopomozhe|zvertaytesya,\s*yakshcho",
            r"nadeyus,\s*eto\s+pomozhet",
        )),
    ),
    FailureRule(
        rule_id="vague_attribution",
        category="ai_slop",
        severity=7.0,
        description="Weasel-word authority without named source ('experts say', 'eksperty zaznachayut').",
        patterns=_compile_all((
            r"\b(?:experts\s+say|studies\s+show|many\s+believe|it\s+is\s+widely\s+known)\b",
            r"eksperty\s+zaznachayut|doslidzhennya\s+pokazuyut|zahalnovidomo",
            r"eksperty\s+otmechayut|yssledovanyya\s+pokazyvayut",
        )),
    ),
    FailureRule(
        rule_id="rule_of_three_padding",
        category="ai_slop",
        severity=6.0,
        description="Formulaic adjective/noun triad padding.",
        patterns=_compile_all((
            r"\b(?:fast,\s*scalable,\s*and\s*reliable|speed,\s*accuracy,\s*and\s*efficiency|simple,\s*flexible,\s*and\s*powerful)\b",
            r"shvydkist,\s*tochnist\s+i\s+nadiynist|prostota,\s*hnuchkist\s+i\s+potuzhnist",
        )),
    ),
    FailureRule(
        rule_id="superficial_ing_participle",
        category="ai_slop",
        severity=7.0,
        description="Superficial participial tailing ('highlighting the', 'pidkreslyuyuchy vazhlyvist').",
        patterns=_compile_all((
            r",\s*(?:highlighting|underscoring|reflecting|ensuring)\s+(?:the|a|that)\b",
            r",\s*(?:pidkreslyuyuchy|zabezpechuyuchy|vidobrazhayuchy)\s+(?:vazhlyvist|vysoku|efektyvnist)",
            r",\s*(?:podcherkyvaya|obespechyvaya)\s+(?:vazhnost|vysokuyu)",
        )),
    ),
    FailureRule(
        rule_id="zombie_nominalizations",
        category="kantselearyt",
        severity=8.0,
        description="Abstract noun chains replacing active verbs ('the implementation of', 'zdiysnennya realizatsiyi').",
        patterns=_compile_all((
            r"\bthe\s+(?:implementation|utilization|facilitation|execution|optimization)\s+of\b",
            r"(?:zdiysnennya|zabezpechennya|provedennya)\s+(?:realizatsiyi|funktsionuvannya|analizu|vykonannya)",
            r"(?:osushchestvlenye|obespechenye|provedenye)\s+(?:realyzatsyy|funktsyonyrovanyya|analyza)",
        )),
    ),
    FailureRule(
        rule_id="hedging_and_filler",
        category="ai_slop",
        severity=6.0,
        description="Empty hedging and throat-clearing filler.",
        patterns=_compile_all((
            r"\b(?:it\s+is\s+important\s+to\s+note|needless\s+to\s+say|at\s+the\s+end\s+of\s+the\s+day)\b",
            r"slid\s+zauvazhyty,\s*shcho|neobkhidno\s+pidkreslyty,\s*shcho",
            r"sleduet\s+otmetyt,\s*chto",
        )),
    ),
    FailureRule(
        rule_id="passive_voice_chain",
        category="kantselearyt",
        severity=8.0,
        description="Impersonal bureaucratic passive chains ('bulo pryynyato rishennya', 'bylo osushchestvleno').",
        patterns=_compile_all((
            r"\b(?:was|were)\s+(?:conducted|implemented|executed|facilitated)\s+(?:by|to|in\s+order)\b",
            r"bulo\s+(?:zdiysneno|provedeno|pryynyato\s+rishennya|realizovano)",
            r"bylo\s+(?:osushchestvleno|provedeno|prynyato\s+reshenye)",
        )),
    ),
    FailureRule(
        rule_id="preposition_stacking",
        category="kantselearyt",
        severity=8.0,
        description="Heavy bureaucratic preposition stacking ('z metoyu zabezpechennya', 'u ramkakh realizatsiyi').",
        patterns=_compile_all((
            r"\b(?:for\s+the\s+purpose\s+of|in\s+order\s+to\s+facilitate|with\s+respect\s+to\s+the)\b",
            r"z\s+metoyu\s+zabezpechennya|u\s+ramkakh\s+realizatsiyi|v\s+konteksti\s+podalshoho",
            r"v\s+tselyakh\s+obespechenyya|v\s+ramkakh\s+realyzatsyy",
        )),
    ),
    FailureRule(
        rule_id="emoji_and_markdown_decoration",
        category="ai_slop",
        severity=6.0,
        description="Decorative AI emoji markers in prose.",
    ),
    FailureRule(
        rule_id="bold_lead_in_bullets",
        category="ai_slop",
        severity=6.0,
        description="Formulaic '**Bold Label:**' repetition (>= 3 bullets).",
    ),
    FailureRule(
        rule_id="generic_conclusion_wrapup",
        category="ai_slop",
        severity=7.0,
        description="Mechanical wrap-up signposting ('In conclusion,', 'Pidsumovuyuchy,').",
        patterns=_compile_all((
            r"\b(?:in\s+conclusion|to\s+summarize|ultimately),",
            r"(?:pidsumovuyuchy|na\s+zavershennya),",
            r"(?:v\s+zaklyuchenye|podvodya\s+ytoh),",
        )),
    ),
    FailureRule(
        rule_id="placeholder_slop",
        category="ai_slop",
        severity=10.0,
        description="Generic placeholder tokens ('foo', 'bar', 'baz', 'MyClass', 'lorem ipsum').",
        patterns=_compile_all((
            r"\b(?:foo|bar|baz|qux|myclass|lorem\s+ipsum)\b",
        )),
    ),
    FailureRule(
        rule_id="faux_insight_throat_clearing",
        category="ai_slop",
        severity=8.0,
        description="Performative faux-insight setups ('Here's the thing:', 'Let that sink in', 'Full stop.').",
        patterns=_compile_all((
            r"\b(?:here(?:'s| is)\s+the\s+(?:thing|secret|catch)|let\s+me\s+be\s+clear)\s*:",
            r"\blet\s+that\s+sink\s+in[.!]?",
            r"\bfull\s+stop[.!]?",
            r"os\s+u\s+chomu\s+(?:rich|sut)\s*:",
            r"nekhay\s+tse\s+vkladetsya\s+v\s+holovi",
        )),
    ),
    FailureRule(
        rule_id="fake_profound_ending",
        category="ai_slop",
        severity=8.0,
        description="Dramatic LinkedIn/AI-slop pseudo-profound closers ('The future isn't coming. It's already here.').",
        patterns=_compile_all((
            r"\bthe\s+future\s+isn(?:'t| is\s+not)\s+coming\b",
            r"\band\s+that\s+changes\s+everything\b",
            r"maybutnye\s+vzhe\s+nastalo",
            r"i\s+tse\s+zminyuye\s+vse",
        )),
    ),
)

_RULES_BY_ID: dict[str, FailureRule] = {rule.rule_id: rule for rule in FAILURE_CLASS_CATALOG}


def detect_language(text: str, language: str = "auto") -> str:
    """Resolve language code ('en', 'uk', or 'ru') from explicit input or text script."""
    normalized = (language or "auto").strip().lower()
    if normalized in {"en", "uk", "ru"}:
        return normalized
    if UK_SPECIFIC_RE.search(text):
        return "uk"
    if RU_SPECIFIC_RE.search(text):
        return "ru"
    if CYRILLIC_RE.search(text):
        return "uk"
    return "en"


def _strip_markdown_scaffolding(text: str) -> str:
    stripped = FRONTMATTER_RE.sub("", text or "")
    stripped = CODE_BLOCK_RE.sub("", stripped)
    return stripped.strip()


def _compute_sentence_sigma(prose: str) -> tuple[float, int]:
    sentences = [s.strip() for s in SENTENCE_SPLIT_RE.split(prose) if s.strip()]
    lengths = [len(WORD_RE.findall(s)) for s in sentences]
    lengths = [n for n in lengths if n > 0]
    if len(lengths) < 2:
        return 0.0, len(lengths)
    mean = sum(lengths) / len(lengths)
    variance = sum((n - mean) ** 2 for n in lengths) / len(lengths)
    return round(math.sqrt(variance), 2), len(lengths)


def _record_hit(
    rule_id: str,
    evidence: str,
    ai_slop_hits: list[dict[str, Any]],
    kantselearyt_hits: list[dict[str, Any]],
    triggered_ids: set[str],
) -> None:
    rule = _RULES_BY_ID[rule_id]
    triggered_ids.add(rule_id)
    entry = {
        "rule_id": rule_id,
        "category": rule.category,
        "severity": rule.severity,
        "evidence": evidence,
        "description": rule.description,
    }
    if rule.category == "kantselearyt":
        kantselearyt_hits.append(entry)
    else:
        ai_slop_hits.append(entry)


def audit_human_prose(
    text: str,
    language: str = "auto",
    profile: str = "oreilly",
    protect_terms: Sequence[str] = (),
) -> dict[str, Any]:
    """Audit prose for 24 AI-slop and kantselearyt failure classes and merge publishing-craft."""
    prose = _strip_markdown_scaffolding(text)
    detected_lang = detect_language(prose, language)
    lang_norm = "uk" if detected_lang in {"uk", "ru"} else "en"
    protected = tuple(
        re.compile(re.escape(t.strip()), re.IGNORECASE)
        for t in protect_terms
        if t and t.strip()
    )
    scan_prose = prose
    for pattern in protected:
        scan_prose = pattern.sub(" ", scan_prose)

    words = WORD_RE.findall(prose)
    word_count = len(words)
    sigma, sentence_count = _compute_sentence_sigma(prose)

    ai_slop_hits: list[dict[str, Any]] = []
    kantselearyt_hits: list[dict[str, Any]] = []
    triggered_ids: set[str] = set()

    for rule in FAILURE_CLASS_CATALOG:
        if not rule.patterns:
            continue
        matches: list[str] = []
        for pattern in rule.patterns:
            for m in pattern.finditer(scan_prose):
                snippet = m.group(0).strip()
                if snippet and snippet not in matches:
                    matches.append(snippet)
        if matches:
            _record_hit(
                rule.rule_id,
                ", ".join(matches[:4]),
                ai_slop_hits,
                kantselearyt_hits,
                triggered_ids,
            )

    em_dash_count = prose.count("--")
    em_dash_per_150 = round((em_dash_count / max(word_count, 1)) * 150.0, 2)
    if em_dash_count > 2 and (word_count <= 150 or em_dash_per_150 > 2.0):
        _record_hit(
            "em_dash_overuse",
            f"{em_dash_count} em-dashes ({em_dash_per_150}/150 words)",
            ai_slop_hits,
            kantselearyt_hits,
            triggered_ids,
        )

    if sentence_count >= 5 and sigma < 2.8:
        _record_hit(
            "monotone_sentence_cadence",
            f"sigma={sigma} < 2.8 across {sentence_count} sentences",
            ai_slop_hits,
            kantselearyt_hits,
            triggered_ids,
        )

    emoji_hits = EMOJI_BULLET_RE.findall(prose)
    if len(emoji_hits) >= 2:
        _record_hit(
            "emoji_and_markdown_decoration",
            f"{len(emoji_hits)} decorative emoji markers",
            ai_slop_hits,
            kantselearyt_hits,
            triggered_ids,
        )

    bold_bullets = BOLD_BULLET_RE.findall(prose)
    if len(bold_bullets) >= 3:
        _record_hit(
            "bold_lead_in_bullets",
            f"{len(bold_bullets)} '**Label:**' bullets",
            ai_slop_hits,
            kantselearyt_hits,
            triggered_ids,
        )

    publishing_craft_report = invoke_pack_tool(
        "publishing-craft",
        {
            "text": text,
            "profile": profile,
            "language": lang_norm,
        },
    )

    local_penalty = sum(_RULES_BY_ID[rid].severity for rid in triggered_ids)
    local_score = max(0.0, 100.0 - local_penalty)
    craft_score = float(publishing_craft_report.get("score", 100.0))
    merged_score = round(min(local_score, craft_score), 1)

    craft_issues = list(publishing_craft_report.get("issues", []))
    passed = len(triggered_ids) == 0 and bool(publishing_craft_report.get("passed", True)) and merged_score >= 80.0

    return {
        "passed": passed,
        "score": merged_score,
        "language": detected_lang,
        "profile": profile,
        "word_count": word_count,
        "sentence_count": sentence_count,
        "sentence_len_sigma": sigma,
        "em_dash_per_150_words": em_dash_per_150,
        "failure_classes": sorted(triggered_ids),
        "ai_slop_hits": ai_slop_hits,
        "kantselearyt_hits": kantselearyt_hits,
        "publishing_craft_issues": craft_issues,
        "publishing_craft_report": publishing_craft_report,
        "tqr_home": str(resolve_tqr_home()),
    }


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint for human_prose_linter."""
    parser = argparse.ArgumentParser(description="Audit prose for AI-slop and Ukrainian/Russian/English kantselearyt.")
    parser.add_argument("--file", type=Path, default=None, help="Path to markdown or text file.")
    parser.add_argument("--text", type=str, default=None, help="Inline text to audit.")
    parser.add_argument("--lang", type=str, default="auto", choices=["auto", "en", "uk", "ru"], help="Language code.")
    parser.add_argument("--profile", type=str, default="oreilly", help="Editorial house profile (oreilly, editorial_corpus, kr, pragprog, nostarch, ste).")
    parser.add_argument("--protect-term", action="append", default=[], help="Authorial or domain term to exempt from slop matching.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Emit JSON output.")
    args = parser.parse_args(argv)

    if args.file is not None:
        content = args.file.read_text(encoding="utf-8")
    elif args.text is not None:
        content = args.text
    else:
        content = sys.stdin.read()

    report = audit_human_prose(content, language=args.lang, profile=args.profile, protect_terms=args.protect_term)

    if args.as_json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        status = "PASS" if report["passed"] else "FAIL"
        print(
            f"[{status}] score={report['score']} lang={report['language']} "
            f"sigma={report['sentence_len_sigma']} failures={len(report['failure_classes'])}"
        )
        for hit in report["ai_slop_hits"] + report["kantselearyt_hits"]:
            print(f"  - ({hit['category']}) {hit['rule_id']}: {hit['evidence']}")

    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
