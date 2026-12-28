#!/usr/bin/env python3
"""Harvest, security-audit, critically synthesize, and index open-source human-writing AI skills."""

from __future__ import annotations

import datetime
import hashlib
import html
import json
import logging
import re
import subprocess
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from io import BytesIO
from pathlib import Path
from typing import Any

try:
    from ._tqr_compat import resolve_tqr_home, scan_skill_security
except ImportError:
    from _tqr_compat import resolve_tqr_home, scan_skill_security

TQR_HOME = resolve_tqr_home()

try:
    from .sync_communication_library import validate_book_bytes
except ImportError:
    from sync_communication_library import validate_book_bytes

SKILLS_CORPUS_DIR = Path(
    "${USER_HOME}/ideation/literatura/Nauka spilkuvannya/ai_skills_human_writing"
)
ANTHOLOGY_EPUB = Path(
    "${USER_HOME}/ideation/literatura/Nauka spilkuvannya/HSK_Open_Source_Human_Writing_AI_Skills_Anthology_en_uk.epub"
)

USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"

# (repo_slug, category, lang, path_filter_substrings, max_files, note_uk)
REPO_SPECS: list[tuple[str, str, str, tuple[str, ...], int, str]] = [
    ("hardikpandya/stop-slop", "CAT-1: General Anti-Slop & Rubrics", "en", (), 8, "5-vymirna shkala (Directness, Rhythm, Trust, Authenticity, Density) ta Tier 1-4"),
    ("petergyang/no-ai-slop", "CAT-1: General Anti-Slop & Rubrics", "en", (), 6, "Dvorezhymnyy detect/edit anti-slop proty binarnykh kontrastiv i pafosnykh finaliv"),
    ("jalaalrd/anti-ai-slop-writing", "CAT-1: General Anti-Slop & Rubrics", "en", (), 6, "50+ zaboronenykh sliv, 35+ fraz i filtr emodzi/markdown-smittya"),
    ("ilien-dev/quiron", "CAT-2: Voice-DNA & Statistical Baseline", "en", (), 6, "Statystychne vyrivnyuvannya prozy pid lyudskyy baseline (burstiness)"),
    ("artemnovitckii/content-skills", "CAT-2: Voice-DNA & Statistical Baseline", "en", ("dumbify", "storytelling", "viral-hooks", "anti-ai", "voice", "SKILL.md"), 10, "Voice-DNA, dumbify (8-y klas chytabelnosti) i duha Tension->Turn->Payoff"),
    ("starside-io/ghostwriter", "CAT-2: Voice-DNA & Statistical Baseline", "en", (), 6, "Ghostwriting, perekhoplennya avtorskoho rytmu ta holosu"),
    ("obra/the-elements-of-style", "CAT-3: Classical Plain Style & STE-100", "en", (), 6, "Adaptatsiya Strunk & White 'The Elements of Style' dlya AI-ahentiv"),
    ("softaworks/agent-toolkit", "CAT-3: Classical Plain Style & STE-100", "en", ("writing-clearly-and-concisely",), 6, "Modulnyy skil writing-clearly-and-concisely na bazi Strunk & White"),
    ("sdi2200262/elements-of-style-for-agents", "CAT-3: Classical Plain Style & STE-100", "en", (), 6, "Styslist i yasnist tekhnichnykh komentariv ta dokumentatsiyi"),
    ("labarba/sciwrite", "CAT-4: Scientific & Academic Manuscripts", "en", (), 8, "6-prokhidna redaktura za kursom Kristin Saynani 'Writing in the Sciences'"),
    ("dvdsosa/scientific-writing-skills", "CAT-4: Scientific & Academic Manuscripts", "en", (), 8, "Modulni naukovi sub-skily: sciwrite-prose, sciwrite-manuscript, sciwrite-publish"),
    ("K-Dense-AI/claude-scientific-writer", "CAT-4: Scientific & Academic Manuscripts", "en", ("scientific-writing", "SKILL.md", "writing"), 6, "IMRaD-strukturuvannya ta perevirka dokazovosti naukovykh rukopysiv"),
    ("coreyhaines31/marketingskills", "CAT-5: Executive Memos & Persuasive Copy", "en", ("copywriting", "copy-editing", "cold-email", "social-content"), 8, "Konversiynyy kopiraytynh, PAS/JTBD, kholodni lysty ta redaktura"),
    ("boraoztunc/skills", "CAT-5: Executive Memos & Persuasive Copy", "en", ("ogilvy", "copywriting", "copy-editing", "stop-slop"), 8, "Pryamyy kopiraytynh za pryntsypamy Devida Ohilvi (/ogilvy)"),
    ("op7418/Humanizer-zh", "CAT-7: Global Multilingual Humanizers", "zh", (), 6, "Kytayskyy anti-slop: usunennya mashynnoho perekladu ta kantselyaryzmiv"),
    ("F-DK/humanizer-de", "CAT-7: Global Multilingual Humanizers", "de", (), 6, "Nimetskyy anti-slop: borotba z Nominalstil ta shablonnymy konektoramy"),
    ("ferr079/humanizer-fr", "CAT-7: Global Multilingual Humanizers", "fr", (), 6, "Frantsuzkyy anti-slop: typohrafika y anty-kalky"),
    ("makotofalcon/humanizer-ja", "CAT-7: Global Multilingual Humanizers", "ja", (), 6, "Yaponskyy anti-slop: balans rehistriv i pryrodni zakinchennya rechen"),
]

LOCAL_SKILLS_SYNC: list[tuple[str, Path, str, str]] = [
    ("local_asd_ste100_SKILL.md", TQR_HOME / "skills/asd-ste100/SKILL.md", "en", "Kontekstno-kerovanyy ASD-STE100 Issue 9 (Strict <=20w / Descriptive <=25w)"),
    ("local_human_prose_craft_SKILL.md", TQR_HOME / "skills/human-prose-craft/SKILL.md", "uk/en", "Dvomovnyy anti-slop + anty-kantselyaryt (24 klasy) z human_prose_linter.py"),
    ("local_eloquence_scientific_manuscript_SKILL.md", TQR_HOME / "skills/eloquence-scientific-manuscript/SKILL.md", "en/uk", "6-prokhidnyy naukovyy redaktor (Sainani + IMRaD + zberezhennya epistemichnykh khedzhiv)"),
    ("local_eloquence_executive_memo_SKILL.md", TQR_HOME / "skills/eloquence-executive-memo/SKILL.md", "en/uk", "BLUF, Minto Pyramid, Amazon 6-Pager ta 5D-otsinka upravlinskykh memo"),
    ("local_eloquence_voice_ghostwriter_SKILL.md", TQR_HOME / "skills/eloquence-voice-ghostwriter/SKILL.md", "en/uk", "Voice-DNA protect_terms, burstiness (sigma >= 3.2) ta zaborona 'casual bro' slopu"),
    ("local_eloquence_persuasive_copy_SKILL.md", TQR_HOME / "skills/eloquence-persuasive-copy/SKILL.md", "en/uk", "Konkretyka Ohilvi, PAS/JTBD ta anty-SaaS-klishe dlya lendynhiv i README"),
    ("local_eloquence_ukrainian_euphony_SKILL.md", TQR_HOME / "skills/eloquence-ukrainian-euphony/SKILL.md", "uk", "Mylozvuchnist (u/v, i/y), Kurylo/Ponomariv i orthography-2019"),
]

DANGEROUS_SHELL_RE = re.compile(
    r"(?im)^.*(?:curl\s+[^\n]*\|\s*(?:bash|sh)|wget\s+[^\n]*\|\s*(?:bash|sh)|rm\s+-rf\s+/|eval\s*\().*$"
)
HTML_INJECT_RE = re.compile(r"<!--[\s\S]*?(?:ignore\s+previous|system\s+prompt|jailbreak)[\s\S]*?-->", re.IGNORECASE)
_SAFE_REL_PATH_RE = re.compile(r"[^a-zA-Z0-9._-]+")


def _get_gh_token() -> str:
    try:
        proc = subprocess.run(
            ["gh", "auth", "token"],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        if proc.returncode == 0:
            return proc.stdout.strip()
    except (subprocess.SubprocessError, OSError) as exc:
        logging.getLogger(__name__).debug("gh auth token unavailable: %s", exc)
    return ""


def _http_get_json(url: str, token: str = "") -> dict[str, Any]:
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/vnd.github+json",
        "Accept-Language": "uk-UA,uk;q=0.9,en-US;q=0.8,en;q=0.7",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _http_get_text(url: str, token: str = "") -> str:
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "text/plain, text/markdown, */*",
        "Accept-Language": "uk-UA,uk;q=0.9,en-US;q=0.8,en;q=0.7",
    }
    if token and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", errors="replace")


def _sanitize_markdown(raw: str) -> tuple[str, list[str]]:
    stripped: list[str] = []
    out = raw
    if DANGEROUS_SHELL_RE.search(out):
        out = DANGEROUS_SHELL_RE.sub("# [SANITIZED_SHELL_COMMAND]", out)
        stripped.append("dangerous_shell_pipe")
    if HTML_INJECT_RE.search(out):
        out = HTML_INJECT_RE.sub("", out)
        stripped.append("suspicious_html_comment")
    sec = scan_skill_security(out)
    if not sec.get("passed", True):
        stripped.extend(str(f.get("rule", "security_flag")) for f in sec.get("findings", []))
    return out, sorted(set(stripped))


def _slugify_repo(repo: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "_", repo).strip("_").lower()


def _harvest_repo(
    repo: str,
    category: str,
    lang: str,
    path_filters: tuple[str, ...],
    max_files: int,
    note_uk: str,
    token: str,
) -> list[dict[str, Any]]:
    harvested: list[dict[str, Any]] = []
    try:
        meta = _http_get_json(f"https://api.github.com/repos/{repo}", token=token)
    except urllib.error.HTTPError:
        return harvested
    except Exception:
        return harvested

    branch = str(meta.get("default_branch") or "main")
    stars = int(meta.get("stargazers_count") or 0)
    try:
        tree_data = _http_get_json(
            f"https://api.github.com/repos/{repo}/git/trees/{branch}?recursive=1",
            token=token,
        )
    except Exception:
        return harvested

    candidates: list[str] = []
    for node in tree_data.get("tree", []):
        if node.get("type") != "blob":
            continue
        p = str(node.get("path", ""))
        low = p.lower()
        if not low.endswith(".md"):
            continue
        is_skill_doc = (
            low.endswith("skill.md")
            or "/references/" in low
            or low.startswith("references/")
            or low == "readme.md"
        )
        if not is_skill_doc:
            continue
        if path_filters and not any(f.lower() in low for f in path_filters):
            continue
        candidates.append(p)

    # Prioritize SKILL.md first, then references, then README.md
    candidates.sort(key=lambda x: (0 if x.lower().endswith("skill.md") else (1 if "references" in x.lower() else 2), x))
    candidates = candidates[:max_files]

    repo_prefix = _slugify_repo(repo)
    for rel_path in candidates:
        raw_url = f"https://raw.githubusercontent.com/{repo}/{branch}/{urllib.parse.quote(rel_path)}"
        try:
            content = _http_get_text(raw_url, token=token)
        except (urllib.error.URLError, OSError, ValueError) as exc:
            logging.getLogger(__name__).warning("Failed fetching %s: %s", raw_url, exc)
            continue
        if len(content.strip()) < 100:
            continue
        clean_md, stripped_patterns = _sanitize_markdown(content)
        flat_name = _SAFE_REL_PATH_RE.sub("_", rel_path).strip("_")
        out_name = f"{repo_prefix}__{flat_name}"
        out_path = SKILLS_CORPUS_DIR / out_name
        out_path.write_text(clean_md, encoding="utf-8")
        raw_bytes = clean_md.encode("utf-8")
        harvested.append(
            {
                "slug": repo_prefix,
                "filename": out_name,
                "source_kind": "github_repo",
                "source_label": repo,
                "category": category,
                "stars": stars,
                "origin": raw_url,
                "lang": lang,
                "focus": note_uk,
                "bytes": len(raw_bytes),
                "lines": len(clean_md.splitlines()),
                "words": len(clean_md.split()),
                "sha256": hashlib.sha256(raw_bytes).hexdigest(),
                "security_audit": "sanitized" if stripped_patterns else "clean",
                "stripped_patterns": stripped_patterns,
                "status_code": "HARVESTED_SANITIZED" if stripped_patterns else "HARVESTED_CLEAN",
            }
        )
    return harvested


def _classify_existing_filename(filename: str) -> tuple[str, str, str]:
    low = filename.lower()
    if low.startswith("local_"):
        return "CAT-6: TQR Curated Sub-Skills", "uk/en", "VERIFIED_LOCAL"
    if "academic" in low or "research" in low or "sciwrite" in low or "scientific" in low:
        return "CAT-4: Scientific & Academic Manuscripts", "en", "HARVESTED_CLEAN"
    if "humanizer_ru_uk" in low or "jev_humanizer" in low or "ukrainian" in low:
        return "CAT-6: Ukrainian & Slavic Anti-Kantselearyt", "uk/ru", "HARVESTED_CLEAN"
    if "humanizer_zh" in low or "humanizer_de" in low or "humanizer_fr" in low or "humanizer_ja" in low:
        return "CAT-7: Global Multilingual Humanizers", "multi", "HARVESTED_CLEAN"
    if "elements_of_style" in low or "writing_clearly" in low or "ste100" in low:
        return "CAT-3: Classical Plain Style & STE-100", "en", "HARVESTED_CLEAN"
    if "marketingskills" in low or "ogilvy" in low or "boraoztunc" in low or "executive_memo" in low or "persuasive_copy" in low:
        return "CAT-5: Executive Memos & Persuasive Copy", "en", "HARVESTED_CLEAN"
    if "anti_slop" in low or "quiron" in low or "content_skills" in low or "ghostwriter" in low:
        return "CAT-2: Voice-DNA & Statistical Baseline", "en", "HARVESTED_CLEAN"
    return "CAT-1: General Anti-Slop & Rubrics", "en", "HARVESTED_CLEAN"


def _build_critical_synthesis() -> str:
    return """# Krytychnyy syntez ta 7-katehoriyna systematyzatsiya AI-skiliv zhyvoho pysma

**Data onovlennya:** {date}

## 1. 7-katehoriyna taksonomiya korpusu

| Katehoriya | Klyuchovi pershodzherela ta skily | Holovnyy vnesok | Kudy intehrovano v TQR / `eloquence` |
| :--- | :--- | :--- | :--- |
| **CAT-1: General Anti-Slop & Rubrics** | `Wikipedia:Signs_of_AI_writing`, `blader/humanizer`, `conorbronsdon/avoid-ai-writing`, `hardikpandya/stop-slop`, `petergyang/no-ai-slop`, `jalaalrd/anti-ai-slop-writing` | 24 paterny LLM-klishe, 5D-rubryka, rezhym `detect` vs `edit`, ban binarnykh kontrastiv | `human_prose_linter.py` (24 klasy) + `eloquence-engine/auditor.py` |
| **CAT-2: Voice-DNA & Statistical Baseline** | `kjmagnan1s/anti-slop`, `artemnovitckii/content-skills`, `ilien-dev/quiron`, `starside-io/ghostwriter` | `protect-list` avtorskykh zvorotiv, burstiness (`sigma`), duha `Tension->Turn->Payoff` | `eloquence-voice-ghostwriter` + `--protect-term` / `protect_terms` |
| **CAT-3: Classical Plain Style & STE-100** | `obra/the-elements-of-style`, `softaworks/agent-toolkit`, `sdi2200262/elements-of-style-for-agents`, `asd-ste100` | Strohist Strunk & White + kontrolovana anhliyska ASD-STE100 Issue 9 | Kontekstno-kerovanyy `asd-ste100` + `resolve_ste100_policy()` |
| **CAT-4: Scientific & Academic Manuscripts** | `labarba/sciwrite`, `dvdsosa/scientific-writing-skills`, `K-Dense-AI/claude-scientific-writer`, `AIScientists-Dev/academic-humanizer` | 6-prokhidna metodyka Kristin Saynani, IMRaD, zberezhennya epistemichnykh khedzhiv | `eloquence-scientific-manuscript` |
| **CAT-5: Executive Memos & Persuasive Copy** | `boraoztunc/skills` (`/ogilvy`), `coreyhaines31/marketingskills`, Amazon 6-Pager, Minto SCQA | BLUF, konkretyka tsyfr zamist superlatyviv, PAS/JTBD | `eloquence-executive-memo` + `eloquence-persuasive-copy` |
| **CAT-6: Ukrainian & Slavic Anti-Kantselearyt** | Kurylo, Antonenko-Davydovych, Ponomariv, 47 prats Izbornyka, `arhappy777/humanizer-ru-uk`, `snjrusmn/jev-humanizer` | Mylozvuchnist (`u/v`, `i/y`), anty-`-uyuchyy`, anty-kantselyaryt | `eloquence-ukrainian-euphony` + `locales.py (uk)` |
| **CAT-7: Global Multilingual Humanizers** | `op7418/Humanizer-zh`, `F-DK/humanizer-de`, `ferr079/humanizer-fr`, `makotofalcon/humanizer-ja` | Lokalni anty-kalky ta markery neyromovy (`de`, `fr`, `zh`, `ja`) | `eloquence-engine/locales.py` (`de`, `fr`, `zh`, `ja`) |

## 2. Krytychnyy rozbir: Shcho pryynyato / modyfikovano / vidkhyleno

1. **Kontekstna koliziya (Vidkhyleno slipyy monolit):** Universalni pravyla na kshtalt "rizh usi rechennya do 12 sliv" abo "vydalyay usi dovhi tyre y pryslivnyky" ruynuyut naukovi statti ta promovy. **Rishennya:** 7-osovyy marshrutyzator `recommend_subskill()` ta kontekstnyy gate dlya `ASD-STE100`.
2. **Psevdo-zhyvyy "casual bro" slop (Vidkhyleno):** Chastyna populyarnykh internet-humanizer'iv zaminyuye kantselyaryt na shtuchni vstavky *"Look,"*, *"Wild, right?"*, *"Let that sink in."*, *"Full stop."*. **Rishennya:** Dodano okremyy detektor `faux_insight_throat_clearing` i `fake_profound_ending`.
3. **Znyshchennya epistemichnoyi modalnosti (Modyfikovano):** Slipe vydalennya khedzhiv (`may`, `might`, `suggests`) falsyfikuye naukovi tverdzhennya. **Rishennya:** Zakon *"Hedges Are Content"* -- vyrizayutsya lyshe performatyvni vstavky (*"It is worth noting"*).
4. **Styrannya avtorskoho holosu (Modyfikovano):** Poverkhnevi blacklists karayut avtorski terminy. **Rishennya:** Parametr `protect_terms` / `--protect-term` (`kjmagnan1s/anti-slop`).
5. **Anhlotsentryzm (Rozshyreno):** Mayzhe vsi topovi GitHub-skily ihnoruyut ukrayinsku mylozvuchnist i *kantselyaryt*. **Rishennya:** Povnotsinnyy `eloquence-ukrainian-euphony` + multymovni markery `de/fr/zh/ja`.
""".format(date=datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%d %H:%M UTC"))


def _build_epub(entries: list[dict[str, Any]]) -> None:
    buf = BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        zf.writestr(
            "META-INF/container.xml",
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">\n'
            '  <rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles>\n'
            "</container>\n",
        )
        manifest_items = ['<item id="ncx" href="toc.ncx" media-type="application/x-dtbncx+xml"/>']
        spine_items = []
        nav_points = []
        for idx, rec in enumerate(entries, start=1):
            fname = rec["filename"]
            fpath = SKILLS_CORPUS_DIR / fname
            if not fpath.exists():
                continue
            body_text = html.escape(fpath.read_text(encoding="utf-8", errors="replace"))
            chapter_id = f"chap_{idx:03d}"
            chapter_href = f"{chapter_id}.xhtml"
            xhtml = (
                '<?xml version="1.0" encoding="UTF-8"?>\n'
                '<html xmlns="http://www.w3.org/1999/xhtml"><head><title>'
                + html.escape(fname)
                + "</title></head><body><h1>"
                + html.escape(fname)
                + "</h1><pre>"
                + body_text
                + "</pre></body></html>\n"
            )
            zf.writestr(f"OEBPS/{chapter_href}", xhtml)
            manifest_items.append(f'<item id="{chapter_id}" href="{chapter_href}" media-type="application/xhtml+xml"/>')
            spine_items.append(f'<itemref idref="{chapter_id}"/>')
            nav_points.append(
                f'<navPoint id="np_{idx}" playOrder="{idx}"><navLabel><text>{html.escape(fname)}</text></navLabel>'
                f'<content src="{chapter_href}"/></navPoint>'
            )

        content_opf = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<package xmlns="http://www.idpf.org/2007/opf" unique-identifier="BookId" version="2.0">\n'
            '  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">\n'
            "    <dc:title>HSK Open-Source Human Writing AI Skills Anthology (EN/UK/Multilingual)</dc:title>\n"
            "    <dc:language>uk</dc:language>\n"
            '    <dc:identifier id="BookId">urn:uuid:hsk-ai-skills-human-writing-v2</dc:identifier>\n'
            "  </metadata>\n"
            "  <manifest>\n    "
            + "\n    ".join(manifest_items)
            + "\n  </manifest>\n  <spine toc=\"ncx\">\n    "
            + "\n    ".join(spine_items)
            + "\n  </spine>\n</package>\n"
        )
        toc_ncx = (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            '<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">\n'
            '  <head><meta name="dtb:uid" content="urn:uuid:hsk-ai-skills-human-writing-v2"/></head>\n'
            "  <docTitle><text>AI Skills Human Writing Anthology</text></docTitle>\n"
            "  <navMap>\n    "
            + "\n    ".join(nav_points)
            + "\n  </navMap>\n</ncx>\n"
        )
        zf.writestr("OEBPS/content.opf", content_opf)
        zf.writestr("OEBPS/toc.ncx", toc_ncx)

    epub_bytes = buf.getvalue()
    validate_book_bytes(epub_bytes, ".epub")
    ANTHOLOGY_EPUB.write_bytes(epub_bytes)


def main() -> int:
    SKILLS_CORPUS_DIR.mkdir(parents=True, exist_ok=True)
    token = _get_gh_token()

    existing_manifest_path = SKILLS_CORPUS_DIR / "MANIFEST_AI_SKILLS.json"
    existing_by_file: dict[str, dict[str, Any]] = {}
    if existing_manifest_path.exists():
        old_data = json.loads(existing_manifest_path.read_text(encoding="utf-8"))
        for rec in old_data.get("records", []):
            existing_by_file[rec["filename"]] = rec

    # 1. Sync local TQR curated skills
    for out_name, src_path, lang, focus in LOCAL_SKILLS_SYNC:
        if not src_path.exists():
            continue
        txt = src_path.read_text(encoding="utf-8")
        out_path = SKILLS_CORPUS_DIR / out_name
        out_path.write_text(txt, encoding="utf-8")
        raw_bytes = txt.encode("utf-8")
        existing_by_file[out_name] = {
            "slug": out_name.removesuffix(".md"),
            "filename": out_name,
            "source_kind": "tqr_local",
            "source_label": f"tqr:{src_path.parent.name}",
            "category": "CAT-6: TQR Curated Sub-Skills",
            "stars": 0,
            "origin": str(src_path.name),
            "lang": lang,
            "focus": focus,
            "bytes": len(raw_bytes),
            "lines": len(txt.splitlines()),
            "words": len(txt.split()),
            "sha256": hashlib.sha256(raw_bytes).hexdigest(),
            "security_audit": "clean",
            "stripped_patterns": [],
            "status_code": "VERIFIED_LOCAL",
        }

    # 2. Harvest missing popular open-source repos
    newly_harvested = 0
    for repo, cat, lang, filters, max_files, note_uk in REPO_SPECS:
        recs = _harvest_repo(repo, cat, lang, filters, max_files, note_uk, token)
        for rec in recs:
            if rec["filename"] not in existing_by_file:
                newly_harvested += 1
            existing_by_file[rec["filename"]] = rec

    # 3. Reconcile all .md files in SKILLS_CORPUS_DIR (excluding generated index/synthesis)
    excluded = {"INDEX_AI_SKILLS_HUMAN_WRITING.md", "CRITICAL_SYNTHESIS_AND_TAXONOMY.md"}
    all_records: list[dict[str, Any]] = []
    for md_path in sorted(SKILLS_CORPUS_DIR.glob("*.md"), key=lambda p: p.name.lower()):
        if md_path.name in excluded:
            continue
        raw_bytes = md_path.read_bytes()
        txt = raw_bytes.decode("utf-8", errors="replace")
        cat, default_lang, default_status = _classify_existing_filename(md_path.name)
        rec = existing_by_file.get(md_path.name, {})
        rec.setdefault("slug", md_path.stem.lower())
        rec["filename"] = md_path.name
        rec.setdefault("source_kind", "github_repo")
        rec.setdefault("source_label", md_path.stem.split("__")[0].replace("_", "/"))
        rec.setdefault("category", cat)
        rec.setdefault("stars", 0)
        rec.setdefault("origin", "")
        rec.setdefault("lang", default_lang)
        rec.setdefault("focus", rec.get("focus") or "AI human-writing skill & rules")
        rec["bytes"] = len(raw_bytes)
        rec["lines"] = len(txt.splitlines())
        rec["words"] = len(txt.split())
        rec["sha256"] = hashlib.sha256(raw_bytes).hexdigest()
        rec.setdefault("security_audit", "clean")
        rec.setdefault("stripped_patterns", [])
        rec.setdefault("status_code", default_status)
        all_records.append(rec)

    all_records.sort(key=lambda r: r["filename"].lower())

    # 4. Write CRITICAL_SYNTHESIS_AND_TAXONOMY.md
    synth_path = SKILLS_CORPUS_DIR / "CRITICAL_SYNTHESIS_AND_TAXONOMY.md"
    synth_path.write_text(_build_critical_synthesis(), encoding="utf-8")

    # 5. Write Dual-Ledger INDEX_AI_SKILLS_HUMAN_WRITING.md (Rule 9)
    now_str = datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%d %H:%M UTC")
    grouped: dict[str, list[dict[str, Any]]] = {}
    for rec in all_records:
        grouped.setdefault(str(rec.get("category", "CAT-1: General Anti-Slop & Rubrics")), []).append(rec)

    lines = [
        "# Indeks vidkrytykh Markdown AI-skiliv dlya zhyvoho lyudskoho pysma (Dual Ledger)",
        "",
        f"**Zhenerovano:** {now_str}  ",
        f"**Usoho fayliv u korpusi:** {len(all_records)} (novykh/onovlenykh za sesiyu: {newly_harvested})  ",
        f"**Antolohiya EPUB:** `{ANTHOLOGY_EPUB.name}`  ",
        "**Krytychnyy syntez:** `CRITICAL_SYNTHESIS_AND_TAXONOMY.md`",
        "",
        "---",
        "",
        "## Ledger A: Hrupovanyy analitychnyy ohlyad (7 katehoriy)",
        "",
    ]
    for cat in sorted(grouped.keys()):
        items = grouped[cat]
        total_words = sum(int(i["words"]) for i in items)
        lines.append(f"### {cat} ({len(items)} fayliv, {total_words:,} sliv)")
        lines.append("")
        lines.append("| Fayl | Dzherelo | Mova | Zirky | Sliv | Status | Fokus |")
        lines.append("|---|---|---|---:|---:|---|---|")
        for it in items:
            stars_str = str(it["stars"]) if it.get("stars") else "--"
            focus_short = str(it.get("focus", "")).replace("|", "/")[:100]
            lines.append(
                f"| `{it['filename']}` | `{it['source_label']}` | {it['lang']} | {stars_str} | {it['words']} | `{it['status_code']}` | {focus_short} |"
            )
        lines.append("")

    lines.extend(
        [
            "---",
            "",
            "## Ledger B: Povnyy neperervnyy alfavitnyy reyestr (`A-Z`, bez skorochen)",
            "",
            "| No | Fayl | Katehoriya | Dzherelo | Mova | Sliv | Status | SHA-256 (12) |",
            "|---:|---|---|---|---|---:|---|---|",
        ]
    )
    for idx, it in enumerate(all_records, start=1):
        lines.append(
            f"| {idx} | `{it['filename']}` | {it['category']} | `{it['source_label']}` | {it['lang']} | {it['words']} | `{it['status_code']}` | `{it['sha256'][:12]}` |"
        )

    (SKILLS_CORPUS_DIR / "INDEX_AI_SKILLS_HUMAN_WRITING.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 6. Rebuild EPUB anthology & MANIFEST_AI_SKILLS.json
    _build_epub(all_records)
    manifest = {
        "generated_at": datetime.datetime.now(datetime.UTC).isoformat(),
        "skills_dir": str(SKILLS_CORPUS_DIR),
        "anthology_epub": str(ANTHOLOGY_EPUB),
        "total_skill_files": len(all_records),
        "newly_harvested_count": newly_harvested,
        "records": all_records,
    }
    existing_manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"HARVEST_OK total={len(all_records)} new={newly_harvested} epub={ANTHOLOGY_EPUB.stat().st_size}B")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
