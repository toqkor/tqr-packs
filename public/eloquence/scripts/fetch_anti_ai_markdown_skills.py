"""Harvest, security-audit, index, and compile open-source anti-AI-writing Markdown skills into an EPUB anthology."""

from __future__ import annotations

import hashlib
import json
import logging
import re
import subprocess
import tempfile
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import requests

try:
    from ._tqr_compat import resolve_tqr_home
except ImportError:
    from _tqr_compat import resolve_tqr_home

COMMUNICATION_LIBRARY_DIR = Path("${USER_HOME}/ideation/literatura/Nauka spilkuvannya")
PANDOC_BIN = Path("pandoc")

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/json,text/plain;q=0.9,*/*;q=0.8",
    "Accept-Language": "uk-UA,uk;q=0.9,en-US;q=0.8,en;q=0.7",
}
TIMEOUT_S = 25

SKILLS_DIR = COMMUNICATION_LIBRARY_DIR / "ai_skills_human_writing"
ANTHOLOGY_FILENAME = "HSK_Open_Source_Human_Writing_AI_Skills_Anthology_en_uk.epub"
ANTHOLOGY_PATH = COMMUNICATION_LIBRARY_DIR / ANTHOLOGY_FILENAME

ANTI_AI_SKILLS_CATALOG_ENTRIES: list[dict[str, Any]] = [
    {
        "id": "hsk_open_source_human_writing_ai_skills_anthology",
        "title": (
            "Antolohiya vidkrytykh Markdown AI-skiliv dlya zhyvoho lyudskoho pysma "
            "(Humanizer, Anti-Slop, Beautiful Prose, Signs of AI Writing)"
        ),
        "author": (
            "Open-Source AI Writing Community "
            "(blader, conorbronsdon, kjmagnan1s, WikiProject AI Cleanup, TQR)"
        ),
        "lang": "en",
        "hearts": 3,
        "pub_year": 2025,
        "in_reading_list": False,
        "category": "CAT-12",
        "targets": [
            "article",
            "book",
            "social_media_post",
            "email",
            "website",
            "ai_chat_response",
        ],
        "local_rel": None,
        "dest_filename": ANTHOLOGY_FILENAME,
        "notes": "Zbirka naykrashchykh vidkrytykh Markdown AI-skiliv proty AI-shtampiv, kantselyarytu ta shablonnoho rytmu.",
    }
]


@dataclass(frozen=True)
class SkillSource:
    """Descriptor for an open-source Markdown skill or guide to harvest."""

    slug: str
    kind: str  # "github_repo" | "github_raw" | "wikipedia" | "local"
    source_ref: str
    lang: str
    focus: str
    best_use_case_uk: str
    subpaths: tuple[str, ...] = ()


SKILL_SOURCES: tuple[SkillSource, ...] = (
    SkillSource(
        slug="wikipedia_signs_of_ai_writing",
        kind="wikipedia",
        source_ref="Wikipedia:Signs_of_AI_writing",
        lang="en",
        focus="Empirychnyy kataloh WikiProject AI Cleanup: leksyka, typovi konstruktsiyi, oformlennya, faktolohichni paterny ShI",
        best_use_case_uk="Bazovyy dovidnyk dlya audytu bud-yakykh anhlomovnykh tekstiv ta formuvannya pravyl detektsiyi AI-shtampiv",
    ),
    SkillSource(
        slug="blader_humanizer",
        kind="github_repo",
        source_ref="blader/humanizer",
        lang="en",
        focus="Klasychnyy 24-paternovyy humanizer na bazi Wikipedia Signs of AI Writing + dodavannya avtorskoho holosu",
        best_use_case_uk="Shvydka pravka statey, ese ta bloh-postiv z fokusom na zhyvyy rytm ta konkretyku",
        subpaths=("SKILL.md", "README.md"),
    ),
    SkillSource(
        slug="conorbronsdon_avoid_ai_writing",
        kind="github_repo",
        source_ref="conorbronsdon/avoid-ai-writing",
        lang="en",
        focus="21 katehoriya AI-paterniv, tablytsya z 43 zamin, rezhym detect-only ta iteratyvna konverhentsiya",
        best_use_case_uk="Systemnyy audyt i perepysuvannya tekhnichnykh ta biznes-tekstiv bez vtraty sensu",
        subpaths=("SKILL.md",),
    ),
    SkillSource(
        slug="kjmagnan1s_anti_slop",
        kind="github_repo",
        source_ref="kjmagnan1s/anti-slop",
        lang="en",
        focus="Zhyvyy korpus anti-slop z protect-list dlya zberezhennya avtorskoho holosu ta blokuvannya novykh shtampiv",
        best_use_case_uk="Dovhotryvala pidtrymka stylyu avtora abo brendu iz zakhystom vlasnykh zvorotiv",
        subpaths=("SKILL.md",),
    ),
    SkillSource(
        slug="iamharrie_labs_humanizer_skill",
        kind="github_repo",
        source_ref="IamHarrie-Labs/humanizer-skill",
        lang="en",
        focus="Modulnyy humanizer-skil dlya vydalennya klishe, shtuchnykh perekhodiv ta nadmirnoyi symetriyi",
        best_use_case_uk="Ochyshchennya marketynhovykh i produktovykh tekstiv pered publikatsiyeyu",
        subpaths=("SKILL.md",),
    ),
    SkillSource(
        slug="celestialdust_humanize_prose",
        kind="github_repo",
        source_ref="celestialdust/humanize-prose",
        lang="en",
        focus="Fokus na prozi: pryrodna kadentsiya rechen, usunennya syntetychnoho pafosu",
        best_use_case_uk="Khudozhnya ta naratyvna proza, storitelinh, avtorski kolonky",
        subpaths=("SKILL.md",),
    ),
    SkillSource(
        slug="jpeggdev_humanize_writing",
        kind="github_repo",
        source_ref="jpeggdev/humanize-writing",
        lang="en",
        focus="Praktychnyy redaktorskyy cheklist proty shablonnykh zv'yazok ta uzahalnen",
        best_use_case_uk="Dilovi lysty, dokumentatsiya, korotki publikatsiyi",
        subpaths=("SKILL.md",),
    ),
    SkillSource(
        slug="agent_toolkit_writing_clearly",
        kind="github_repo",
        source_ref="agent-toolkit/skills",
        lang="en",
        focus="Pryntsypy yasnosti ta styslosti (inspired by Strunk & White): aktyvnyy stan, tochni diyeslova",
        best_use_case_uk="Lakonichna dokumentatsiya, tekhnichni spetsyfikatsiyi, publitsystyka",
        subpaths=("writing-clearly-and-concisely",),
    ),
    SkillSource(
        slug="aiscientists_academic_humanizer",
        kind="github_repo",
        source_ref="AIScientists-Dev/academic-humanizer",
        lang="en",
        focus="Akademichnyy humanizer dlya naukovykh statey i hrantiv (NSF/NIH) bez inflyatsiyi znachushchosti",
        best_use_case_uk="Naukovi statti, anotatsiyi, hrantovi zayavky, analitychni zvity",
        subpaths=("SKILL.md",),
    ),
    SkillSource(
        slug="aboudjem_humanizer_skill",
        kind="github_repo",
        source_ref="Aboudjem/humanizer-skill",
        lang="en",
        focus="Otsinyuvannya AI-tell za shkaloyu 0-100 ta profilovani pravyla pid rizni zhanry",
        best_use_case_uk="Kilkisnyy kontrol rivnya [shtuchnosti] tekstu do i pislya redaktury",
        subpaths=("SKILL.md",),
    ),
    SkillSource(
        slug="kimhons_humanize",
        kind="github_repo",
        source_ref="kimhons/humanize",
        lang="en",
        focus="Domenni profili (academic, docs, blog, commits) ta anty-slop obmezhennya",
        best_use_case_uk="Bahatoprofilna redaktura v mezhakh odnoho proyektu",
        subpaths=("SKILL.md",),
    ),
    SkillSource(
        slug="neuromechanist_research_humanizer",
        kind="github_repo",
        source_ref="neuromechanist/research-skills",
        lang="en",
        focus="Redaktura naukovykh rukopysiv z zhorstkoyu perevirkoyu vidpovidnosti tverdzhen dokazam",
        best_use_case_uk="Retsenzovani naukovi publikatsiyi ta ohlyady literatury",
        subpaths=("manuscript/skills/humanizer/SKILL.md",),
    ),
    SkillSource(
        slug="duducoco_humanizer_academic_en",
        kind="github_repo",
        source_ref="Duducoco/humanizer-academic-en",
        lang="en",
        focus="Kompaktnyy nabir pravyl dlya akademichnoyi anhliyskoyi z minimalnym vykorystannyam kontekstu",
        best_use_case_uk="Shvydka postobrobka akademichnykh chernetok",
        subpaths=("SKILL.md",),
    ),
    SkillSource(
        slug="arhappy777_humanizer_ru_uk",
        kind="github_repo",
        source_ref="arhappy777/humanizer-ru-uk",
        lang="uk/ru",
        focus="Anty-kantselyaryt ta anty-AI shtampy dlya ukrayinskoyi ta rosiyskoyi mov (Telegram/Instagram)",
        best_use_case_uk="Sotsmerezhi, zhyvi ukrayinskomovni posty, ochyshchennya vid kalok ta pustykh vstupiv",
        subpaths=("SKILL.md",),
    ),
    SkillSource(
        slug="snjrusmn_jev_humanizer",
        kind="github_repo",
        source_ref="snjrusmn/jev-humanizer",
        lang="ru",
        focus="Antyslop-pravyla ta lintynh dlya usunennya kantselyarytu y neyroyazu",
        best_use_case_uk="Redaktura rosiyskomovnykh tekstiv ta vyyavlennya kalkovanykh konstruktsiy",
        subpaths=("SKILL.md",),
    ),
    SkillSource(
        slug="local_beautiful_prose",
        kind="local",
        source_ref="${HOME}/.agents/skills/beautiful-prose/SKILL.md",
        lang="en",
        focus="Maysternist khudozhnoyi ta intelektualnoyi prozy: rytm, konkretyka, emotsiynyy rezonans",
        best_use_case_uk="Eseyistyka, knyzhkovi rozdily, lonhridy vysokoyi stylistychnoyi yakosti",
    ),
    SkillSource(
        slug="local_avoid_ai_writing",
        kind="local",
        source_ref="${HOME}/.agents/skills/avoid-ai-writing/SKILL.md",
        lang="en",
        focus="Lokalna versiya 21 katehoriyi AI-paterniv iz tablytseyu z 43 zamin",
        best_use_case_uk="Shchodennyy vbudovanyy filtr dlya ahentiv u tsomu robochomu prostori",
    ),
    SkillSource(
        slug="local_unslop",
        kind="local",
        source_ref="${HOME}/.agents/skills/unslop/SKILL.md",
        lang="en",
        focus="Determinovana perevirka y ochyshchennya zhenerovanoho tekstu vid typovykh AI-markeriv",
        best_use_case_uk="Finalnyy prokhid pered publikatsiyeyu statey ta postiv",
    ),
    SkillSource(
        slug="local_publishing_craft",
        kind="local",
        source_ref="~/.local/share/tqr/skills/publishing-craft/SKILL.md",
        lang="uk/en",
        focus="Vydavnycha kultura TQR: typohrafika, kompozytsiya, redaktsiyna hihiyena",
        best_use_case_uk="Pidhotovka knyzhkovykh vydan, antolohiy ta entsyklopedychnykh statey",
    ),
)


# Security audit patterns: detect shell execution / exfiltration / dangerous injection
DANGEROUS_LINE_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("curl_or_wget_pipe_shell", re.compile(r"\b(?:curl|wget)\b[^|\n]*\|\s*(?:ba)?sh\b", re.IGNORECASE)),
    ("eval_or_exec_call", re.compile(r"\b(?:eval|exec)\s*\(", re.IGNORECASE)),
    ("rm_rf_root", re.compile(r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f[a-zA-Z]*\s+/(\s|$)", re.IGNORECASE)),
    ("base64_decode_pipe", re.compile(r"base64\s+(?:-d|--decode)[^|\n]*\|\s*(?:ba)?sh\b", re.IGNORECASE)),
    ("script_tag", re.compile(r"<script\b[^>]*>.*?</script>", re.IGNORECASE | re.DOTALL)),
    ("exfil_env_secrets", re.compile(r"(?:OPENAI_API_KEY|ANTHROPIC_API_KEY|AWS_SECRET|~/.ssh)[^\n]*(?:curl|wget|nc\b|http)", re.IGNORECASE)),
)


def audit_and_sanitize_markdown(text: str) -> tuple[str, list[str]]:
    """Strip dangerous shell/exfiltration lines while preserving pure linguistic rules."""
    stripped_findings: list[str] = []
    cleaned_text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove inline <script> blocks first
    for name, pat in DANGEROUS_LINE_PATTERNS:
        if name == "script_tag":
            matches = pat.findall(cleaned_text)
            if matches:
                stripped_findings.append(f"{name}:{len(matches)}")
                cleaned_text = pat.sub("[STRIPPED_SCRIPT_TAG]", cleaned_text)

    out_lines: list[str] = []
    for line in cleaned_text.splitlines():
        line_flagged = False
        for name, pat in DANGEROUS_LINE_PATTERNS:
            if name == "script_tag":
                continue
            if pat.search(line):
                stripped_findings.append(name)
                line_flagged = True
        if line_flagged:
            out_lines.append("<!-- [SECURITY_AUDIT_STRIPPED_COMMAND] -->")
        else:
            out_lines.append(line)

    return "\n".join(out_lines).strip() + "\n", sorted(set(stripped_findings))


def _http_get_json(url: str) -> Any:
    resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT_S)
    resp.raise_for_status()
    return resp.json()


def _http_get_text(url: str) -> str:
    resp = requests.get(url, headers=HEADERS, timeout=TIMEOUT_S)
    resp.raise_for_status()
    return resp.text


def fetch_wikipedia_signs_of_ai_writing() -> tuple[str, str]:
    """Fetch Wikipedia:Signs_of_AI_writing via MediaWiki API and convert wikitext to Markdown."""
    api_url = (
        "https://en.wikipedia.org/w/api.php"
        "?action=parse&page=Wikipedia:Signs_of_AI_writing&prop=wikitext&format=json"
    )
    data = _http_get_json(api_url)
    wikitext = data["parse"]["wikitext"]["*"]

    if PANDOC_BIN.is_file():
        res = subprocess.run(
            [str(PANDOC_BIN), "-f", "mediawiki", "-t", "gfm", "--wrap=none"],
            input=wikitext,
            capture_output=True,
            text=True,
            timeout=60,
            shell=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            md_body = res.stdout.strip()
            header = (
                "# Wikipedia: Signs of AI writing (WikiProject AI Cleanup)\n\n"
                "> Source: https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing\n\n"
            )
            return header + md_body + "\n", api_url

    # Fallback: minimal wikitext cleanup
    md_body = re.sub(r"\{\{[^}]+\}\}", "", wikitext)
    md_body = re.sub(r"===\s*(.*?)\s*===", r"### \1", md_body)
    md_body = re.sub(r"==\s*(.*?)\s*==", r"## \1", md_body)
    return f"# Wikipedia: Signs of AI writing\n\n{md_body}\n", api_url


_SAFE_SUBPATH_RE = re.compile(r"[^a-zA-Z0-9._-]+")


def fetch_github_repo_markdowns(
    repo: str, subpaths: tuple[str, ...] = ()
) -> list[tuple[str, str, str]]:
    """Fetch SKILL.md and reference .md files from a GitHub repo using REST API + raw URLs."""
    meta = _http_get_json(f"https://api.github.com/repos/{repo}")
    default_branch = meta.get("default_branch", "main")
    tree_data = _http_get_json(
        f"https://api.github.com/repos/{repo}/git/trees/{default_branch}?recursive=1"
    )
    tree = tree_data.get("tree", [])

    candidates: list[str] = []
    for item in tree:
        if item.get("type") != "blob":
            continue
        p = str(item.get("path", ""))
        if not p.lower().endswith(".md"):
            continue
        p_low = p.lower()
        # Exclude noise files
        if any(skip in p_low for skip in ("changelog", "license", "contributing", "code_of_conduct")):
            continue
        if subpaths:
            if any(sp.lower() in p_low for sp in subpaths) or p_low.endswith("skill.md") or "reference" in p_low:
                candidates.append(p)
        else:
            if p_low.endswith("skill.md") or "reference" in p_low or p_low == "readme.md":
                candidates.append(p)

    # Deduplicate and prioritize SKILL.md and references first, cap at 5 files per repo
    candidates = sorted(
        set(candidates),
        key=lambda x: (
            0 if x.lower().endswith("skill.md") else (1 if "reference" in x.lower() else 2),
            len(x),
            x,
        ),
    )[:5]

    results: list[tuple[str, str, str]] = []
    for path_in_repo in candidates:
        raw_url = f"https://raw.githubusercontent.com/{repo}/{default_branch}/{path_in_repo}"
        try:
            content = _http_get_text(raw_url)
            if len(content.strip()) >= 100:
                results.append((path_in_repo, raw_url, content))
        except (requests.RequestException, OSError, ValueError) as exc:
            logging.getLogger(__name__).warning("Failed fetching %s: %s", raw_url, exc)
            continue
    return results


def _strip_yaml_frontmatter_for_epub(md_text: str) -> str:
    """Convert leading YAML frontmatter into a blockquote so multi-file EPUB Pandoc build stays clean."""
    if md_text.startswith("---\n"):
        end_idx = md_text.find("\n---\n", 4)
        if end_idx != -1:
            fm = md_text[4:end_idx].strip()
            body = md_text[end_idx + 5 :].lstrip("\n")
            fm_lines = "\n".join(f"> {line}" for line in fm.splitlines() if line.strip())
            return f"{fm_lines}\n\n{body}" if fm_lines else body
    return md_text


def _demote_h1_to_h2(md_text: str) -> str:
    """Demote H1 headings inside included skills so each skill has one top-level EPUB chapter H1."""
    out: list[str] = []
    in_fence = False
    for line in md_text.splitlines():
        if line.strip().startswith("```"):
            in_fence = not in_fence
            out.append(line)
            continue
        if not in_fence and line.startswith("# "):
            out.append("## " + line[2:])
        else:
            out.append(line)
    return "\n".join(out)


def build_index_markdown(records: list[dict[str, Any]]) -> str:
    """Generate Ukrainian analytical index comparing all harvested Markdown AI skills."""
    now_iso = datetime.now(UTC).strftime("%Y-%m-%d %H:%M UTC")
    lines: list[str] = [
        "# Indeks vidkrytykh Markdown AI-skiliv dlya zhyvoho lyudskoho pysma",
        "",
        f"**Zhenerovano:** {now_iso}  ",
        f"**Kilkist fayliv u korpusi:** {len(records)}  ",
        f"**Antolohiya EPUB:** `{ANTHOLOGY_FILENAME}`",
        "",
        "Tsey analitychnyy reyestr ob'yednuye perevireni open-source Markdown-skily (`SKILL.md` ta dovidkovi tablytsi), "
        "empirychnyy kataloh Vikipediyi (*Signs of AI writing*), a takozh kuratorski skily robochoho prostoru TQR. "
        "Usi fayly proyshly avtomatychnyy audyt bezpeky (vydalennya potentsiyno nebezpechnykh shell-instruktsiy zi zberezhennyam chystykh linhvistychnykh pravyl).",
        "",
        "## Porivnyalna tablytsya skiliv",
        "",
        "| No | Fayl | Dzherelo | Mova | Sliv | Klyuchovi zaboroneni paterny ta fokus | Naykrashche zastosuvannya |",
        "|---:|---|---|---|---:|---|---|",
    ]
    for idx, rec in enumerate(records, start=1):
        lines.append(
            f"| {idx} | `{rec['filename']}` | {rec['source_label']} | {rec['lang']} | {rec['words']} | "
            f"{rec['focus']} | {rec['best_use_case_uk']} |"
        )

    lines.extend(
        [
            "",
            "## Zvedeni katehoriyi AI-shtampiv (shcho prybyrayut tsi skily)",
            "",
            "1. **Leksychni markery ([AI-isms]):** *delve, tapestry, testament, underscores, pivotal, landscape, multifaceted, foster, showcase, leverage*, a v ukrayinskiy/rosiyskiy -- *klyuchova rol, bezshovnyy, synerhiya, u suchasnomu sviti, ne ye tayemnytseyu, varto zaznachyty*.",
            "2. **Inflyatsiya znachushchosti ta porozhniy pafos:** shtuchne perebilshennya vazhlyvosti podiyi chy tekhnolohiyi bez faktiv i tsyfr.",
            "3. **Shablonnyy syntaksys i rytm:** triady prykmetnykiv/imennykiv, symetrychni kontrasty ([Ne prosto X, a Y]), nadmirna kilkist dovhykh tyre (`--`) ta odnotypna dovzhyna rechen.",
            "4. **Kantselyaryt i nominalizatsiya:** nanyzuvannya viddiyeslivnykh imennykiv (*zdiysnennya perevirky* zamist *pereviryty*, *zabezpechennya realizatsiyi* zamist *realizuvaty*).",
            "5. **Artefakty chat-botiv:** pidlabuzlyvi vstupy ([Chudove zapytannya!]), porozhni pidsumky ([Na zavershennya slid pidkreslyty...]), nadmirni bulity z zhyrnym pochatkom (`**Klyuchovyy aspekt:** ...`).",
            "",
            "## Rekomendovanyy payplayn redaktury",
            "",
            "- **Anhlomovni statti ta ese:** `blader/humanizer` + `conorbronsdon/avoid-ai-writing` + `local_beautiful_prose`.",
            "- **Naukovi ta analitychni teksty:** `AIScientists-Dev/academic-humanizer` + `neuromechanist/research-skills` + `Wikipedia:Signs_of_AI_writing`.",
            "- **Ukrayinski ta rosiyski posty/statti:** `arhappy777/humanizer-ru-uk` + `snjrusmn/jev-humanizer` + `local_publishing_craft`.",
            "- **Zakhyst avtorskoho holosu:** `kjmagnan1s/anti-slop` (protect-list) + `Aboudjem/humanizer-skill` (skorynh 0-100).",
            "",
        ]
    )
    return "\n".join(lines)


def compile_anthology_epub(index_md: str, skill_files: list[tuple[dict[str, Any], str]]) -> dict[str, Any]:
    """Compile all harvested Markdown skills into a single validated EPUB using PANDOC_BIN."""
    if not PANDOC_BIN.is_file():
        raise FileNotFoundError(f"Pandoc binary not found at {PANDOC_BIN}")

    entry = ANTI_AI_SKILLS_CATALOG_ENTRIES[0]
    parts: list[str] = [_demote_h1_to_h2(index_md)]

    for rec, content in skill_files:
        clean_body = _demote_h1_to_h2(_strip_yaml_frontmatter_for_epub(content))
        chapter = (
            f"# {rec['filename']} ({rec['source_label']})\n\n"
            f"- **Mova:** {rec['lang']}\n"
            f"- **Fokus:** {rec['focus']}\n"
            f"- **Dzherelo:** `{rec['origin']}`\n\n"
            f"{clean_body}\n"
        )
        parts.append(chapter)

    combined_md = "\n\n---\n\n".join(parts)

    with tempfile.TemporaryDirectory(prefix="anti_ai_epub_") as tmpdir:
        tmp = Path(tmpdir)
        src_md = tmp / "anthology.md"
        out_epub = tmp / "anthology.epub"
        src_md.write_text(combined_md, encoding="utf-8")

        res = subprocess.run(
            [
                str(PANDOC_BIN),
                str(src_md),
                "-f",
                "gfm",
                "-t",
                "epub",
                "--toc",
                "--toc-depth=2",
                "--metadata",
                f"title={entry['title']}",
                "--metadata",
                f"author={entry['author']}",
                "--metadata",
                "lang=en",
                "-o",
                str(out_epub),
            ],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=120,
            shell=False,
        )
        if res.returncode != 0 or not out_epub.is_file():
            raise RuntimeError(f"Pandoc EPUB build failed ({res.returncode}): {res.stderr}")

        try:
            from .sync_communication_library import _atomic_copy, validate_book_bytes
        except ImportError:
            from sync_communication_library import _atomic_copy, validate_book_bytes

        epub_bytes = out_epub.read_bytes()
        validation = validate_book_bytes(epub_bytes, ".epub")
        _atomic_copy(out_epub, ANTHOLOGY_PATH)
        return validation


def harvest_all() -> dict[str, Any]:
    """Run full harvest, security audit, index/manifest generation, and EPUB compilation."""
    try:
        from .sync_communication_library import _atomic_write_text
    except ImportError:
        from sync_communication_library import _atomic_write_text

    _ = resolve_tqr_home()
    SKILLS_DIR.mkdir(parents=True, exist_ok=True)

    records: list[dict[str, Any]] = []
    skill_contents: list[tuple[dict[str, Any], str]] = []
    errors: list[dict[str, str]] = []

    for src in SKILL_SOURCES:
        try:
            fetched_items: list[tuple[str, str, str]] = []
            if src.kind == "wikipedia":
                content, origin = fetch_wikipedia_signs_of_ai_writing()
                fetched_items.append((f"{src.slug}.md", origin, content))
            elif src.kind == "local":
                p = Path(src.source_ref)
                if not p.is_file():
                    errors.append({"slug": src.slug, "error": f"Missing local file: {p}"})
                    continue
                fetched_items.append((f"{src.slug}_SKILL.md", str(p), p.read_text(encoding="utf-8")))
            elif src.kind == "github_repo":
                repo_files = fetch_github_repo_markdowns(src.source_ref, src.subpaths)
                if not repo_files:
                    errors.append({"slug": src.slug, "error": f"No .md files found in {src.source_ref}"})
                    continue
                for path_in_repo, raw_url, content in repo_files:
                    safe_sub = _SAFE_SUBPATH_RE.sub("_", path_in_repo).strip("_")
                    fname = f"{src.slug}__{safe_sub}"
                    if not fname.lower().endswith(".md"):
                        fname += ".md"
                    fetched_items.append((fname, raw_url, content))

            for fname, origin, raw_content in fetched_items:
                cleaned, stripped = audit_and_sanitize_markdown(raw_content)
                dest = SKILLS_DIR / fname
                _atomic_write_text(dest, cleaned)
                sha256 = hashlib.sha256(cleaned.encode("utf-8")).hexdigest()
                rec = {
                    "slug": src.slug,
                    "filename": fname,
                    "source_kind": src.kind,
                    "source_label": src.source_ref,
                    "origin": origin,
                    "lang": src.lang,
                    "focus": src.focus,
                    "best_use_case_uk": src.best_use_case_uk,
                    "bytes": len(cleaned.encode("utf-8")),
                    "lines": len(cleaned.splitlines()),
                    "words": len(cleaned.split()),
                    "sha256": sha256,
                    "security_audit": "sanitized" if stripped else "clean",
                    "stripped_patterns": stripped,
                }
                records.append(rec)
                skill_contents.append((rec, cleaned))
        except Exception as exc:
            errors.append({"slug": src.slug, "error": str(exc)})

    index_md = build_index_markdown(records)
    _atomic_write_text(SKILLS_DIR / "INDEX_AI_SKILLS_HUMAN_WRITING.md", index_md)

    epub_validation = compile_anthology_epub(index_md, skill_contents)

    manifest = {
        "generated_at": datetime.now(UTC).isoformat(),
        "skills_dir": str(SKILLS_DIR),
        "anthology_epub": str(ANTHOLOGY_PATH),
        "anthology_validation": epub_validation,
        "total_skill_files": len(records),
        "records": records,
        "errors": errors,
    }
    _atomic_write_text(
        SKILLS_DIR / "MANIFEST_AI_SKILLS.json",
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
    )
    return manifest


if __name__ == "__main__":
    summary = harvest_all()
    print(
        json.dumps(
            {
                "total_skill_files": summary["total_skill_files"],
                "anthology_epub": summary["anthology_epub"],
                "anthology_validation": summary["anthology_validation"],
                "errors": summary["errors"],
            },
            ensure_ascii=False,
            indent=2,
        )
    )
