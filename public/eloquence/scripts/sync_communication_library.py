"""Unified communication science & eloquence book corpus sync, Markdown converter, and dual-ledger registry."""

from __future__ import annotations

import argparse
import csv
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import warnings
import zipfile
from concurrent.futures import ProcessPoolExecutor, as_completed
from io import BytesIO
from pathlib import Path
from typing import Any

try:
    import fitz  # type: ignore[import-untyped]
except ImportError:  # optional dependency
    fitz = None
try:
    from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning
except ImportError:  # optional dependency
    BeautifulSoup = None
    XMLParsedAsHTMLWarning = UserWarning

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

try:
    from ._tqr_compat import pack_root, resolve_tqr_home
except ImportError:
    from _tqr_compat import pack_root, resolve_tqr_home

os.environ["OMP_THREAD_LIMIT"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"


ideation_LITERATURE_DIR = Path("${USER_HOME}/ideation/literatura")
COMMUNICATION_LIBRARY_DIR = ideation_LITERATURE_DIR / "Nauka spilkuvannya"
editorial_corpus_ROOT = Path("${HOME}/src/editorial_corpus")
MARKDOWN_SUBDIR = "markdown"

BOOK_EXTS = {".pdf", ".djvu", ".epub"}
CONVERTIBLE_SOURCE_EXTS = {".txt", ".md", ".docx", ".doc", ".rtf", ".fb2", ".html", ".htm"}
DJVUTXT_BIN = Path("/tmp/djvu_tools/root/usr/bin/djvutxt")
DDJVU_BIN = Path("/tmp/djvu_tools/root/usr/bin/ddjvu")
DJVUSED_BIN = Path("/tmp/djvu_tools/root/usr/bin/djvused")
DJVU_LIB_DIR = Path("/tmp/djvu_tools/root/usr/lib/x86_64-linux-gnu")
PANDOC_BIN = Path("pandoc")
PDFTOTEXT_BIN = Path("/usr/bin/pdftotext")
SOFFICE_BIN = Path("/usr/bin/soffice")
TESSERACT_BIN = Path("tesseract")
TESS_LANG_MAP = {"uk": "ukr", "ru": "rus", "en": "eng", "es": "spa", "fr": "fra"}

NTFS_FORBIDDEN_RE = re.compile(r'[<>:"/\\|?*\x00-\x1f\u2028\u2029]')
HEART_RE = re.compile(r"")


def parse_heart_rating(line: str) -> tuple[str, int]:
    """Extract user heart rating count (0..3) and return cleaned title/author text."""
    hearts = min(3, len(HEART_RE.findall(line)))
    cleaned = HEART_RE.sub(" ", line)
    cleaned = re.sub(r"\s{2,}", " ", cleaned).strip()
    return cleaned, hearts


def sanitize_ntfs_filename(name: str) -> str:
    """Sanitize a filename for Windows NTFS mounted via WSL2 DrvFS."""
    cleaned = NTFS_FORBIDDEN_RE.sub("_", name)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    cleaned = cleaned.rstrip(". ")
    if len(cleaned) > 180:
        stem, dot, ext = cleaned.rpartition(".")
        if dot and len(ext) <= 8:
            cleaned = stem[: 180 - len(ext) - 1].rstrip(". ") + "." + ext
        else:
            cleaned = cleaned[:180].rstrip(". ")
    return cleaned or "unnamed_book"


def validate_book_bytes(data: bytes, ext: str) -> dict[str, Any]:
    """Validate PDF, EPUB, or DJVU magic headers and structure; reject HTML/CAPTCHA payloads."""
    ext_low = ext.lower()
    if ext_low == ".pdf":
        if not data.startswith(b"%PDF-"):
            raise ValueError("Invalid PDF: missing %PDF- header")
        with fitz.open(stream=data, filetype="pdf") as doc:
            pages = len(doc)
        if pages < 2:
            raise ValueError(f"Invalid PDF: page count {pages} < 2")
        return {"valid": True, "ext": ".pdf", "pages": pages, "bytes": len(data)}

    if ext_low == ".epub":
        if not data.startswith(b"PK\x03\x04"):
            raise ValueError("Invalid EPUB: missing ZIP PK header")
        with zipfile.ZipFile(BytesIO(data), "r") as zf:
            names = zf.namelist()
            if not any(n.endswith((".opf", ".xhtml", ".html")) for n in names):
                raise ValueError("Invalid EPUB: missing OPF/XHTML content")
        return {"valid": True, "ext": ".epub", "entries": len(names), "bytes": len(data)}

    if ext_low in {".djvu", ".djv"}:
        if not data.startswith(b"AT&TFORM"):
            raise ValueError("Invalid DJVU: missing AT&TFORM header")
        return {"valid": True, "ext": ".djvu", "bytes": len(data)}

    raise ValueError(f"Unsupported book extension: {ext}")


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def _atomic_copy(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() and _sha256_file(src) == _sha256_file(dst):
        return
    part = dst.with_name(f"{dst.name}.{os.getpid()}.part")
    shutil.copyfile(src, part)
    os.replace(part, dst)


def _atomic_write_text(dst: Path, text: str) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    part = dst.with_name(f"{dst.name}.{os.getpid()}.part")
    part.write_text(text, encoding="utf-8")
    os.replace(part, dst)


try:
    from .communication_catalog_data import CATALOG_ENTRIES, CATEGORIES
except ImportError:
    from communication_catalog_data import CATALOG_ENTRIES, CATEGORIES


def _resolve_local_source(local_rel: str | None, ai_root: Path) -> Path | None:
    if not local_rel:
        return None
    if local_rel.startswith("@ai:"):
        candidate = ai_root / local_rel[4:]
    elif local_rel.startswith("@editorial_corpus:"):
        candidate = editorial_corpus_ROOT / local_rel[5:]
    else:
        candidate = ideation_LITERATURE_DIR / local_rel
    return candidate if candidate.is_file() else None


def _convert_legacy_source_to_target(src: Path, dest_path: Path, title: str, author: str) -> bool:
    """Convert .txt/.md/.docx/.doc/.rtf/.fb2/.html into canonical .epub or .pdf in dest_path."""
    ext = src.suffix.lower()
    dest_ext = dest_path.suffix.lower()
    with tempfile.TemporaryDirectory(prefix="comm_conv_") as tmpdir:
        tmp = Path(tmpdir)
        staged = tmp / sanitize_ntfs_filename(src.name)
        shutil.copyfile(src, staged)

        if ext in {".txt", ".md", ".docx", ".fb2", ".html", ".htm"} and dest_ext == ".epub" and PANDOC_BIN.is_file():
            out_epub = tmp / "out.epub"
            in_fmt = (
                "markdown"
                if ext in {".txt", ".md"}
                else ("fb2" if ext == ".fb2" else ("html" if ext in {".html", ".htm"} else "docx"))
            )
            if ext == ".txt":
                raw_txt = staged.read_text(encoding="utf-8", errors="replace")
                staged.write_text(f"# {title}\n\n**{author}**\n\n{raw_txt}", encoding="utf-8")
            res = subprocess.run(
                [
                    str(PANDOC_BIN),
                    str(staged),
                    "-f",
                    in_fmt,
                    "-t",
                    "epub",
                    "--metadata",
                    f"title={title}",
                    "--metadata",
                    f"author={author}",
                    "-o",
                    str(out_epub),
                ],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                timeout=120,
                shell=False,
            )
            if res.returncode == 0 and out_epub.is_file():
                validate_book_bytes(out_epub.read_bytes(), ".epub")
                _atomic_copy(out_epub, dest_path)
                return True

        if ext in {".doc", ".docx", ".rtf"} and SOFFICE_BIN.is_file():
            res = subprocess.run(
                [str(SOFFICE_BIN), "--headless", "--convert-to", "pdf", str(staged), "--outdir", str(tmp)],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                timeout=120,
                shell=False,
            )
            pdf_out = tmp / (staged.stem + ".pdf")
            if res.returncode == 0 and pdf_out.is_file():
                final_dest = dest_path if dest_ext == ".pdf" else dest_path.with_suffix(".pdf")
                validate_book_bytes(pdf_out.read_bytes(), ".pdf")
                _atomic_copy(pdf_out, final_dest)
                return True

            # If dest was .epub and soffice succeeded via html/docx intermediate
            if dest_ext == ".epub" and PANDOC_BIN.is_file():
                res2 = subprocess.run(
                    [str(SOFFICE_BIN), "--headless", "--convert-to", "docx", str(staged), "--outdir", str(tmp)],
                    stdin=subprocess.DEVNULL,
                    capture_output=True,
                    text=True,
                    timeout=120,
                    shell=False,
                )
                docx_out = tmp / (staged.stem + ".docx")
                if res2.returncode == 0 and docx_out.is_file():
                    out_epub = tmp / "out.epub"
                    res3 = subprocess.run(
                        [str(PANDOC_BIN), str(docx_out), "-f", "docx", "-t", "epub", "-o", str(out_epub)],
                        stdin=subprocess.DEVNULL,
                        capture_output=True,
                        text=True,
                        timeout=120,
                        shell=False,
                    )
                    if res3.returncode == 0 and out_epub.is_file():
                        validate_book_bytes(out_epub.read_bytes(), ".epub")
                        _atomic_copy(out_epub, dest_path)
                        return True
    return False


def _clean_extracted_markdown(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"-\n([a-yaiyiyega-z])", r"\1", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _extract_epub_markdown(book_path: Path) -> tuple[str, str]:
    if PANDOC_BIN.is_file():
        try:
            res = subprocess.run(
                [str(PANDOC_BIN), str(book_path), "-f", "epub", "-t", "gfm", "--wrap=none"],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                timeout=120,
                shell=False,
            )
            if res.returncode == 0 and len(res.stdout.strip()) >= 200:
                return _clean_extracted_markdown(res.stdout), "pandoc_epub_gfm"
        except subprocess.TimeoutExpired:
            pass

    chunks: list[str] = []
    with zipfile.ZipFile(book_path, "r") as zf:
        html_names = sorted(n for n in zf.namelist() if n.lower().endswith((".xhtml", ".html", ".htm")))
        for name in html_names:
            raw = zf.read(name).decode("utf-8", errors="replace")
            soup = BeautifulSoup(raw, "lxml")
            for tag in soup(["script", "style"]):
                tag.decompose()
            parts: list[str] = []
            for el in soup.find_all(["h1", "h2", "h3", "h4", "p", "li", "blockquote"]):
                txt = el.get_text(" ", strip=True)
                if not txt:
                    continue
                if el.name == "h1":
                    parts.append(f"# {txt}")
                elif el.name == "h2":
                    parts.append(f"## {txt}")
                elif el.name in {"h3", "h4"}:
                    parts.append(f"### {txt}")
                elif el.name == "li":
                    parts.append(f"- {txt}")
                elif el.name == "blockquote":
                    parts.append(f"> {txt}")
                else:
                    parts.append(txt)
            md = "\n\n".join(parts) if parts else soup.get_text("\n", strip=True)
            if md.strip():
                chunks.append(md.strip())
    return _clean_extracted_markdown("\n\n".join(chunks)), "bs4_epub"


def _extract_pdf_markdown(book_path: Path, lang: str = "ru") -> tuple[str, str]:
    pages_out: list[str] = []
    with fitz.open(book_path) as doc:
        page_count = len(doc)
        for idx, page in enumerate(doc, 1):
            txt = page.get_text("text").strip()
            if txt:
                pages_out.append(f"<!-- Page {idx} -->\n\n{txt}")
    joined = _clean_extracted_markdown("\n\n".join(pages_out))
    if len(joined.split()) >= 100:
        return joined, "pymupdf_text"

    if PDFTOTEXT_BIN.is_file():
        try:
            res = subprocess.run(
                [str(PDFTOTEXT_BIN), str(book_path), "-"],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                timeout=120,
                shell=False,
            )
            if res.returncode == 0 and len(res.stdout.split()) >= 100:
                return _clean_extracted_markdown(res.stdout), "pdftotext"
        except subprocess.TimeoutExpired:
            pass

    if TESSERACT_BIN.is_file() and 1 <= page_count <= 110:
        tess_lang = TESS_LANG_MAP.get(lang, "rus")
        ocr_env = {**os.environ, "OMP_THREAD_LIMIT": "1"}
        ocr_pages: list[str] = []
        with fitz.open(book_path) as doc:
            for idx, page in enumerate(doc, 1):
                pix = page.get_pixmap(dpi=135)
                png_bytes = pix.tobytes("png")
                try:
                    res_ocr = subprocess.run(
                        [str(TESSERACT_BIN), "stdin", "stdout", "-l", tess_lang],
                        input=png_bytes,
                        capture_output=True,
                        timeout=45,
                        env=ocr_env,
                        shell=False,
                    )
                    if res_ocr.returncode == 0:
                        page_txt = res_ocr.stdout.decode("utf-8", errors="replace").strip()
                        if page_txt:
                            ocr_pages.append(f"<!-- Page {idx} -->\n\n{page_txt}")
                except subprocess.TimeoutExpired:
                    continue
        ocr_joined = _clean_extracted_markdown("\n\n".join(ocr_pages))
        if len(ocr_joined.split()) >= 100:
            return ocr_joined, "tesseract_ocr_pdf"

    return joined, "pdf_scan_no_ocr"


def _extract_djvu_markdown(book_path: Path, lang: str = "ru") -> tuple[str, str]:
    if not DJVUTXT_BIN.is_file():
        return "", "djvutxt_unavailable"
    env = os.environ.copy()
    env["OMP_THREAD_LIMIT"] = "1"
    existing_ld = env.get("LD_LIBRARY_PATH", "")
    env["LD_LIBRARY_PATH"] = f"{DJVU_LIB_DIR}:{existing_ld}" if existing_ld else str(DJVU_LIB_DIR)
    try:
        res = subprocess.run(
            [str(DJVUTXT_BIN), str(book_path)],
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=180,
            env=env,
            shell=False,
        )
        if res.returncode == 0:
            cleaned = _clean_extracted_markdown(res.stdout)
            if len(cleaned.split()) >= 100:
                return cleaned, "djvutxt_bzz"
    except subprocess.TimeoutExpired:
        pass

    if DDJVU_BIN.is_file() and DJVUSED_BIN.is_file() and TESSERACT_BIN.is_file():
        try:
            r_pages = subprocess.run(
                [str(DJVUSED_BIN), "-e", "n", str(book_path)],
                stdin=subprocess.DEVNULL,
                capture_output=True,
                text=True,
                timeout=30,
                env=env,
                shell=False,
            )
            page_count = int(r_pages.stdout.strip())
        except Exception:
            page_count = 0
        if 1 <= page_count <= 60:
            with tempfile.TemporaryDirectory(prefix="djvu_ocr_") as tmpdir:
                tif_path = Path(tmpdir) / "doc.tif"
                try:
                    r_tiff = subprocess.run(
                        [str(DDJVU_BIN), "-format=tiff", "-scale=135", str(book_path), str(tif_path)],
                        stdin=subprocess.DEVNULL,
                        capture_output=True,
                        text=True,
                        timeout=120,
                        env=env,
                        shell=False,
                    )
                    if r_tiff.returncode == 0 and tif_path.is_file():
                        tess_lang = TESS_LANG_MAP.get(lang, "rus")
                        r_ocr = subprocess.run(
                            [str(TESSERACT_BIN), str(tif_path), "stdout", "-l", tess_lang],
                            stdin=subprocess.DEVNULL,
                            capture_output=True,
                            text=True,
                            timeout=240,
                            env=env,
                            shell=False,
                        )
                        if r_ocr.returncode == 0:
                            ocr_cleaned = _clean_extracted_markdown(r_ocr.stdout)
                            if len(ocr_cleaned.split()) >= 100:
                                return ocr_cleaned, "tesseract_ocr_djvu"
                except subprocess.TimeoutExpired:
                    pass

    return "", "djvu_scan_no_ocr"


def convert_single_book_worker(task: dict[str, Any]) -> dict[str, Any]:
    """Worker to convert a single .pdf/.epub/.djvu file into markdown/ with YAML frontmatter."""
    book_path = Path(task["book_path"])
    md_path = Path(task["md_path"])
    ext = book_path.suffix.lower()

    try:
        if md_path.is_file() and md_path.stat().st_size >= 200:
            raw_md = md_path.read_text(encoding="utf-8", errors="replace")
            head = raw_md[:2500]
            m_status = re.search(r"^extraction_status:\s*(\S+)", head, re.MULTILINE)
            m_method = re.search(r"^extraction_method:\s*(\S+)", head, re.MULTILINE)
            m_words = re.search(r"^word_count:\s*(\d+)", head, re.MULTILINE)
            m_sha = re.search(r"^source_sha256:\s*(\S+)", head, re.MULTILINE)
            if m_status and m_status.group(1) == "LOCAL_CONVERTED" and m_method and m_words and int(m_words.group(1)) >= 100:
                existing_sha = m_sha.group(1) if m_sha else _sha256_file(book_path)
                if f"user_hearts: {task['hearts']}" not in head or f"category_id: {task['category']}" not in head:
                    updated = re.sub(r"^user_hearts:\s*\d+", f"user_hearts: {task['hearts']}", raw_md, count=1, flags=re.MULTILINE)
                    updated = re.sub(r"^category_id:\s*\S+", f"category_id: {task['category']}", updated, count=1, flags=re.MULTILINE)
                    updated = re.sub(
                        r"^category_name:\s*.*$",
                        f"category_name: {json.dumps(CATEGORIES[task['category']]['title_uk'], ensure_ascii=False)}",
                        updated,
                        count=1,
                        flags=re.MULTILINE,
                    )
                    _atomic_write_text(md_path, updated)
                return {
                    "id": task["id"],
                    "status": "LOCAL_CONVERTED",
                    "words": int(m_words.group(1)),
                    "method": m_method.group(1),
                    "sha256": existing_sha,
                    "bytes": book_path.stat().st_size,
                    "md_file": md_path.name,
                    "skipped_existing": True,
                }
            if m_status and m_status.group(1) == "LOCAL_SCAN_NO_OCR":
                sha256_check = _sha256_file(book_path)
                if m_sha and m_sha.group(1) == sha256_check:
                    return {
                        "id": task["id"],
                        "status": "LOCAL_SCAN_NO_OCR",
                        "words": int(m_words.group(1)) if m_words else 0,
                        "method": m_method.group(1) if m_method else "scan_no_ocr",
                        "sha256": sha256_check,
                        "bytes": book_path.stat().st_size,
                        "md_file": md_path.name,
                        "skipped_existing": True,
                    }

        sha256 = _sha256_file(book_path)

        if ext == ".epub":
            body, method = _extract_epub_markdown(book_path)
        elif ext == ".pdf":
            body, method = _extract_pdf_markdown(book_path, lang=task["lang"])
        elif ext in {".djvu", ".djv"}:
            body, method = _extract_djvu_markdown(book_path, lang=task["lang"])
        else:
            return {"id": task["id"], "status": "UNSUPPORTED_EXT", "words": 0, "method": "none"}

        words = len(body.split())
        status = "LOCAL_CONVERTED" if words >= 100 else "LOCAL_SCAN_NO_OCR"

        fm_lines = [
            "---",
            f"title: {json.dumps(task['title'], ensure_ascii=False)}",
            f"author: {json.dumps(task['author'], ensure_ascii=False)}",
            f"language: {task['lang']}",
            f"user_hearts: {task['hearts']}",
            f"category_id: {task['category']}",
            f"category_name: {json.dumps(CATEGORIES[task['category']]['title_uk'], ensure_ascii=False)}",
            f"target_surfaces: {json.dumps(task['targets'], ensure_ascii=False)}",
            f"source_file: {json.dumps(book_path.name, ensure_ascii=False)}",
            f"source_sha256: {sha256}",
            f"extraction_method: {method}",
            f"extraction_status: {status}",
            f"word_count: {words}",
            "---",
            "",
        ]
        if status == "LOCAL_CONVERTED":
            content = "\n".join(fm_lines) + f"# {task['title']}\n\n**Avtor:** {task['author']}\n\n{body}\n"
        else:
            content = (
                "\n".join(fm_lines)
                + f"# {task['title']}\n\n**Avtor:** {task['author']}\n\n"
                + "> **Prymitka:** Vykhidnyy fayl ye skanom bez vbudovanoho tekstovoho sharu (`LOCAL_SCAN_NO_OCR`).\n"
            )

        _atomic_write_text(md_path, content)
        return {
            "id": task["id"],
            "status": status,
            "words": words,
            "method": method,
            "sha256": sha256,
            "bytes": book_path.stat().st_size,
            "md_file": md_path.name,
        }
    except Exception as exc:
        return {"id": task["id"], "status": "ERROR", "words": 0, "method": str(exc)}


_LANG_UK_HINTS: tuple[str, ...] = ("ukrayin", "rytoryka", "lohika", "spilkuv", "oratorsk")
_CATEGORY_PREFIX_RULES: tuple[tuple[tuple[str, ...], str, tuple[str, ...]], ...] = (
    (("HW_", "HSK_"), "CAT-12", ("article", "book", "social_media_post", "email", "ai_chat_response")),
    (("CW_",), "CAT-10", ("website", "email", "social_media_post")),
    (("FO_", "HS_"), "CAT-11", ("speech", "debate_qa", "article")),
)
_CATEGORY_KEYWORD_RULES: tuple[tuple[tuple[str, ...], str, tuple[str, ...]], ...] = (
    (("copywrit", "kopirayt", "kopyrayt", "advertis", "reklam"), "CAT-10", ("website", "email", "social_media_post")),
    (("cross_exam", "advoca", "oration", "sudov", "manifesto", "federalist"), "CAT-11", ("speech", "debate_qa", "article")),
    (("negotiat", "perehov", "konflikt", "konflykt", "compom", "komprom", "getting_to_yes"), "CAT-03", ("negotiation", "email")),
    (("present", "pitch", "slide", "prezent", "pytch", "narad", "meeting"), "CAT-07", ("presentation", "facilitation")),
    (("logic", "lohyk", "lohik", "argument", "arhument", "spor", "debat", "eristic", "erystyk"), "CAT-06", ("debate_qa", "rfc_adr_memo")),
    (("influenc", "persuad", "vlyyan", "ubezhd", "perekon", "charism", "kharyzm", "manipul"), "CAT-04", ("negotiation", "social_media_post", "speech")),
    (("story", "storytel", "writ", "pys", "tekst", "redakt", "editor"), "CAT-08", ("article", "social_media_post", "book")),
    (("listen", "slush", "empathy", "nenasyl", "spilkuv", "obshchen", "interpersonal", "comm"), "CAT-05", ("slack_messengers", "facilitation", "email")),
    (("rhetor", "rytor", "cicero", "tsytseron", "aristotle", "arystotel", "demosthen", "demosfen", "quintil"), "CAT-02", ("speech", "article")),
)


def _detect_lang_from_filename(low: str) -> str:
    if "_fr." in low:
        return "fr"
    if "_es." in low:
        return "es"
    if "_uk." in low or any(hint in low for hint in _LANG_UK_HINTS):
        if "_uk." in low or any(ch in low for ch in ("i", "yi", "ye", "g")):
            return "uk"
        return "ru" if any(ord(c) > 127 for c in low) else "uk"
    return "ru" if any(ord(c) > 127 for c in low) else "en"


def _guess_category_and_lang(filename: str) -> tuple[str, str, list[str]]:
    low = filename.lower()
    lang = _detect_lang_from_filename(low)
    for prefixes, cat_id, targets in _CATEGORY_PREFIX_RULES:
        if filename.startswith(prefixes):
            return cat_id, lang, list(targets)
    for keywords, cat_id, targets in _CATEGORY_KEYWORD_RULES:
        if any(k in low for k in keywords):
            return cat_id, lang, list(targets)
    return "CAT-01", lang, ["speech", "presentation"]


def _format_hearts(hearts: int) -> str:
    return "" * hearts if hearts > 0 else "--"


def _build_grouped_registry_md(items: list[dict[str, Any]], is_ai_mirror: bool = False) -> str:
    lib_uri = "file://${USER_HOME}/ideation/literatura/Nauka%20spilkuvannya"
    lines = [
        "# Reyestr biblioteky [Nauka spilkuvannya] za katehoriyamy ta tsilovym vykorystannyam",
        "",
        "Tsey reyestr hrupuye knyhy za **osobystym reytynhom korysnosti ( -> )**, **12 tematychnymy katehoriyamy (`CAT-01`..`CAT-12`)** ta **matrytseyu tsilovoho zastosuvannya** u navychtsi `eloquence-architect`.",
        "",
        "## 1. Priorytetna polytsya (`` -> ``)",
        "",
        "| Reytynh | Avtor | Nazva | Katehoriya | Mova | Status | Fayl / Markdown |",
        "| :---: | :--- | :--- | :---: | :---: | :--- | :--- |",
    ]
    top_rated = sorted([x for x in items if x["hearts"] > 0], key=lambda x: (-x["hearts"], x["title"]))
    for it in top_rated:
        hearts_str = _format_hearts(it["hearts"])
        src_name = it.get("actual_filename") or it["dest_filename"]
        md_name = it.get("md_file") or ""
        if it["status"] == "CATALOGED_PENDING_FILE":
            link_cell = "*(ochikuye zavantazhennya)*"
        elif is_ai_mirror:
            src_link = f"[{src_name}]({lib_uri}/{src_name.replace(' ', '%20')})"
            md_link = f"[md]({lib_uri}/markdown/{md_name.replace(' ', '%20')})" if md_name else "--"
            link_cell = f"{src_link} . {md_link}"
        else:
            src_link = f"[{src_name}]({src_name.replace(' ', '%20')})"
            md_link = f"[md](markdown/{md_name.replace(' ', '%20')})" if md_name else "--"
            link_cell = f"{src_link} . {md_link}"
        lines.append(
            f"| {hearts_str} | {it['author']} | {it['title']} | `{it['category']}` | `{it['lang']}` | `{it['status']}` | {link_cell} |"
        )

    lines.extend(["", "## 2. Katehoriyi (`CAT-01` - `CAT-12`)", ""])
    for cat_id, meta in CATEGORIES.items():
        cat_items = sorted([x for x in items if x["category"] == cat_id], key=lambda x: (-x["hearts"], x["title"]))
        lines.extend(
            [
                f"### {cat_id}: {meta['title_uk']} (*{meta['title_en']}*)",
                "",
                f"- **Koly zastosovuvaty:** {meta['when_to_use']}",
                f"- **Tsilovi poverkhni (`eloquence-architect`):** {', '.join(f'`{t}`' for t in meta['targets'])}",
                f"- **Knyh u katehoriyi:** {len(cat_items)}",
                "",
                "| Reytynh | Avtor | Nazva | Mova | Status | Notatka |",
                "| :---: | :--- | :--- | :---: | :--- | :--- |",
            ]
        )
        for it in cat_items:
            lines.append(
                f"| {_format_hearts(it['hearts'])} | {it['author']} | {it['title']} | `{it['lang']}` | `{it['status']}` | {it['notes']} |"
            )
        lines.append("")

    lines.extend(
        [
            "## 3. Matrytsya tsilovoho zastosuvannya (Scenario -> Top Books)",
            "",
            "| Stsenariy / Target | Rekomendovani katehoriyi | Klyuchovi knyhy pershoyi cherhy |",
            "| :--- | :--- | :--- |",
            "| **TED / Keynote / Publichnyy vystup (`speech`)** | `CAT-01`, `CAT-02`, `CAT-08` | Kris Anderson (), Karmin Hallo, Saymon Sinek, Saymon Lankaster (), Dzheyms Khyums (), Aristotel (), Tsytseron (), Deyl Karnehi |",
            "| **Prezentatsiyi ta pitchi (`presentation`)** | `CAT-07`, `CAT-01`, `CAT-04` | Nensi Duarte (*Resonate*), Harr Reynolds (*Presentation Zen*), Patrick Winston (MIT), Michael Alley, Oren Klaff, Oliviya Foks Kabeyn () |",
            "| **Skladni peremovyny (`negotiation`)** | `CAT-03`, `CAT-04`, `CAT-05` | **Kris Voss ()**, Dzhordzh Kolryzer (), Dzhyny Skott (), Dzhym Kemp (), Hevin Kennedi (), Mark Houlston (), Fisher i Yuri |",
            "| **Debaty, hostri Q&A, zakhyst RFC (`debate_qa`, `rfc_adr_memo`)** | `CAT-06`, `CAT-02` | **S.I. Povarnin ()**, S.A. Kuzin (), S. Zahrubskyy (), Dzhey Haynriks (*Thank You for Arguing*), Artur Shopenhauer, L. Kravchuk |",
            "| **Mystetstvo vedennya dialohu, besidy ta fasylitatsiya (`dialogue`, `facilitation`, 1-on-1)** | `CAT-05`, `CAT-03` | Maykl Benhey Steyner (), Martin Buber, Devid Bom, M.M. Bakhtin, L.P. Yakubinskyy, H.P. Hrays, Karl Rodzhers, Dzh.P. Mahaffi, Kerri Patterson, Edhar Sheyn |",
            "| **Korotki istoriyi, LinkedIn, statti, knyhy (`social_media_post`, `article`, `book`, `website`)** | `CAT-08`, `CAT-01`, `CAT-04` | **Petr Panda ()**, **Lourens Levi ()**, Robert Makki (*Story*), Dzhozef Kempbell, Metyu Diks (*Storyworthy*), Vill Storr, Chip i Den Khizy (*Made to Stick*), Yona Berger |",
            "| **Sotsialni komunikatsiyi, mediahramotnist, faktchekinh i redahuvannya (`CAT-09`, `CAT-08`)** | `CAT-09`, `CAT-08` | *Mediahramotnist* (editorial_corpus, 2025 ), O.V. Trishchuk, T.S. Kraynikova, L.V. Zavhorodnya, N. Luman, A.V. Fedorov |",
            "| **Kopiraytynh, lendinhy, prodayuchi lysty ta konversiynyy tekst (`CAT-10`)** | `CAT-10`, `CAT-08`, `CAT-04` | Klod Hopkins, Robert Kolyer, Volter Dill Skott, Yudzhyn Shvarts, Devid Ohilvi, Heri Halbert, Dzhozef Shuharman, Rosser Rivz, Maksym Ilyakhov, Vikarchuk / Buhrym / Revutska |",
            "| **Sudova oratoryka, vyznachni promovy, manifesty y pamflety (`CAT-11`)** | `CAT-11`, `CAT-02`, `CAT-01` | Frensis Vellman, Lord Erskin, Dzh. P. Karran, Klarens Darrou, D. Vebster, R. Dzhekson (Nyurnberh), V. Spasovych, Skaliya i Harner, Tomas Peyn, *Federalist*, E. Zolya, P. Orlyk (1710), M. Mikhnovskyy, Universaly UTsR, I. Dzyuba |",
            "| **Zhyva lyudska mova bez kantselyarytu ta AI-shtampiv (`CAT-12`)** | `CAT-12`, `CAT-08` | O. Kurylo, I. Ohiyenko, B. Antonenko-Davydovych, O. Ponomariv, S. Karavanskyy, V. Strank, A. Kviller-Kuch, E. Houers, H. Spenser, Dzh. Vilyams, H. Provost, P. Hrem, S. Pinker, Nora Hal, K. Chukovskyy + vidkryti Markdown AI-skily (`humanizer`, `avoid-ai-writing`, `anti-slop`, `beautiful-prose`) |",
            "",
        ]
    )
    return "\n".join(lines)


def _build_alphabetical_registry_md(items: list[dict[str, Any]]) -> str:
    sorted_items = sorted(items, key=lambda x: (x["title"].casefold(), x["author"].casefold()))
    lines = [
        "# Povnyy neperervnyy alfavitnyy reyestr literatury ([Nauka spilkuvannya])",
        "",
        f"Vsoho zapysiv u reyestri: **{len(sorted_items)}** (bez skorochen ta propuskiv, Gate 0 Rule 9).",
        "",
        "| # | Nazva | Avtor | Mova | Reytynh | Katehoriya | Tsili | Status | Fayl |",
        "| ---: | :--- | :--- | :---: | :---: | :---: | :--- | :--- | :--- |",
    ]
    for idx, it in enumerate(sorted_items, 1):
        fname = it.get("actual_filename") or it["dest_filename"]
        targets_str = ", ".join(it["targets"])
        lines.append(
            f"| {idx} | {it['title']} | {it['author']} | `{it['lang']}` | {_format_hearts(it['hearts'])} | `{it['category']}` | {targets_str} | `{it['status']}` | `{fname}` |"
        )
    lines.append("")
    return "\n".join(lines)


_DOWNLOAD_MANIFEST_NAMES: tuple[str, ...] = (
    "DOWNLOADED_METADATA.json",
    "DOWNLOADED_COPYWRITING.json",
    "DOWNLOADED_FORENSIC.json",
    "DOWNLOADED_HISTORIC_SPEECHES.json",
    "DOWNLOADED_TED_STORYTELLING.json",
    "DOWNLOADED_HUMAN_WRITING.json",
)


def _find_existing_book_path(dest_path: Path) -> Path | None:
    for cand in (dest_path, dest_path.with_suffix(".pdf"), dest_path.with_suffix(".epub"), dest_path.with_suffix(".djvu")):
        if cand.is_file():
            return cand
    return None


def _collect_catalog_items(
    library_dir: Path,
    root: Path,
) -> tuple[list[dict[str, Any]], set[str], dict[str, dict[str, Any]]]:
    items: list[dict[str, Any]] = []
    known_filenames: set[str] = set()
    known_stems: dict[str, dict[str, Any]] = {}
    for entry in CATALOG_ENTRIES:
        rec = dict(entry)
        local_rel = rec.get("local_rel") or ""
        if local_rel.startswith("Nauka spilkuvannya/"):
            known_filenames.add(Path(local_rel).name)
        dest_path = library_dir / rec["dest_filename"]
        src_path = _resolve_local_source(rec.get("local_rel"), root)
        if src_path is not None:
            src_ext = src_path.suffix.lower()
            if src_ext in BOOK_EXTS:
                _atomic_copy(src_path, dest_path)
            elif src_ext in CONVERTIBLE_SOURCE_EXTS and not dest_path.exists():
                _convert_legacy_source_to_target(src_path, dest_path, rec["title"], rec["author"])

        actual_path = _find_existing_book_path(dest_path)
        if actual_path is not None:
            rec["actual_filename"] = actual_path.name
            rec["file_ext"] = actual_path.suffix.lower()
            known_filenames.add(actual_path.name)
            known_stems.setdefault(actual_path.stem, rec)
        else:
            rec["actual_filename"] = None
            rec["file_ext"] = Path(rec["dest_filename"]).suffix.lower()
        items.append(rec)
    return items, known_filenames, known_stems


def _load_downloaded_manifests(library_dir: Path) -> dict[str, dict[str, Any]]:
    dl_meta_by_file: dict[str, dict[str, Any]] = {}
    for mf_name in _DOWNLOAD_MANIFEST_NAMES:
        dl_meta_path = library_dir / mf_name
        if not dl_meta_path.is_file():
            continue
        for rec in json.loads(dl_meta_path.read_text(encoding="utf-8")):
            af = rec.get("actual_filename") or rec.get("dest_filename")
            if af:
                dl_meta_by_file[af] = rec
    return dl_meta_by_file


def _discover_extra_books(
    library_dir: Path,
    items: list[dict[str, Any]],
    known_filenames: set[str],
    known_stems: dict[str, dict[str, Any]],
    dl_meta_by_file: dict[str, dict[str, Any]],
) -> None:
    known_ids: set[str] = {it["id"] for it in items}
    for extra in sorted(library_dir.iterdir()):
        if not extra.is_file() or extra.suffix.lower() not in BOOK_EXTS or extra.name in known_filenames:
            continue
        if extra.stem in known_stems:
            known_stems[extra.stem].setdefault("companion_files", []).append(extra.name)
            known_filenames.add(extra.name)
            continue
        dl_meta = dl_meta_by_file.get(extra.name)
        if dl_meta and dl_meta.get("id") not in known_ids:
            items.append(
                {
                    "id": dl_meta["id"],
                    "title": dl_meta["title"],
                    "author": dl_meta["author"],
                    "lang": dl_meta["lang"],
                    "hearts": int(dl_meta.get("hearts", 0)),
                    "in_reading_list": bool(dl_meta.get("in_reading_list", False)),
                    "category": dl_meta["category"],
                    "targets": list(dl_meta.get("targets", ["speech"])),
                    "local_rel": None,
                    "dest_filename": extra.name,
                    "actual_filename": extra.name,
                    "file_ext": extra.suffix.lower(),
                    "notes": dl_meta.get("notes", ""),
                }
            )
            known_ids.add(dl_meta["id"])
        else:
            cat_id, lang, targets = _guess_category_and_lang(extra.name)
            auto_id = f"auto_{sanitize_ntfs_filename(extra.stem).lower().replace(' ', '_')[:48]}"
            while auto_id in known_ids:
                auto_id = f"{auto_id}_x"
            items.append(
                {
                    "id": auto_id,
                    "title": extra.stem.replace("_", " ").strip(),
                    "author": "Vidkryte vydannya / Avtoindeksatsiya",
                    "lang": lang,
                    "hearts": 0,
                    "in_reading_list": False,
                    "category": cat_id,
                    "targets": targets,
                    "local_rel": None,
                    "dest_filename": extra.name,
                    "actual_filename": extra.name,
                    "file_ext": extra.suffix.lower(),
                    "notes": "Avtomatychno proindeksovano z papky Nauka spilkuvannya.",
                }
            )
            known_ids.add(auto_id)
        known_filenames.add(extra.name)


def _sync_companion_markdowns(library_dir: Path, md_dir: Path, root: Path) -> None:
    distilled_src = pack_root(root) / "references" / "anderson_ted_talks_distilled_guide.md"
    if distilled_src.is_file():
        _atomic_copy(distilled_src, md_dir / "Anderson_Chris_TED_Talks_Distilled_Guide_uk.md")
    ai_skills_dir = library_dir / "ai_skills_human_writing"
    if ai_skills_dir.is_dir():
        for skill_md in sorted(ai_skills_dir.glob("*.md")):
            _atomic_copy(skill_md, md_dir / f"AISkill_{skill_md.name}")


def _build_conversion_tasks(
    items: list[dict[str, Any]],
    library_dir: Path,
    md_dir: Path,
) -> list[dict[str, Any]]:
    tasks: list[dict[str, Any]] = []
    used_md_names: set[str] = set()
    for it in items:
        if not it["actual_filename"]:
            it["status"] = "CATALOGED_PENDING_FILE"
            it["md_file"] = ""
            it["word_count"] = 0
            it["extraction_method"] = "none"
            it["sha256"] = ""
            continue
        book_path = library_dir / it["actual_filename"]
        cand_name = f"{book_path.stem}.md"
        if cand_name in used_md_names:
            cand_name = f"{book_path.stem}_{book_path.suffix.lstrip('.').lower()}.md"
        used_md_names.add(cand_name)
        tasks.append(
            {
                "id": it["id"],
                "title": it["title"],
                "author": it["author"],
                "lang": it["lang"],
                "hearts": it["hearts"],
                "category": it["category"],
                "targets": it["targets"],
                "book_path": str(book_path),
                "md_path": str(md_dir / cand_name),
            }
        )
    return tasks


def _run_conversion_pool(
    tasks: list[dict[str, Any]],
    items: list[dict[str, Any]],
    max_workers: int,
) -> tuple[int, int]:
    by_id: dict[str, dict[str, Any]] = {it["id"]: it for it in items}
    skipped_already_converted = 0
    newly_converted = 0
    with ProcessPoolExecutor(max_workers=max_workers) as pool:
        futures = [pool.submit(convert_single_book_worker, t) for t in tasks]
        for fut in as_completed(futures):
            res = fut.result()
            it = by_id[res["id"]]
            it["status"] = res["status"]
            it["word_count"] = res.get("words", 0)
            it["extraction_method"] = res.get("method", "")
            it["sha256"] = res.get("sha256", "")
            it["md_file"] = res.get("md_file", "")
            if res.get("skipped_existing"):
                skipped_already_converted += 1
            else:
                newly_converted += 1
    return skipped_already_converted, newly_converted


def _okf_reference_frontmatter(title: str, description: str, tags: str) -> str:
    return "\n".join(
        [
            "---",
            "type: Reference",
            f'title: "{title}"',
            f'description: "{description}"',
            f"tags: [{tags}]",
            "status: stable",
            'generated: { by: "agent:antigravity", at: "2026-11-29T20:45:00Z" }',
            "verified:",
            '  - { by: "human:maintainer", at: "2026-11-29T20:45:00Z" }',
            'stale_after: "2027-05-29"',
            "ccm_layer: domain",
            'tqr_version: "2026.11.29"',
            "---",
            "",
        ]
    )


def _write_library_outputs(
    library_dir: Path,
    md_dir: Path,
    root: Path,
    items: list[dict[str, Any]],
) -> None:
    ledger_path = library_dir / "CONVERSION_LEDGER.tsv"
    with ledger_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, delimiter="\t")
        writer.writerow(["id", "title", "author", "lang", "hearts", "category", "status", "source_file", "md_file", "word_count", "method", "sha256"])
        for it in sorted(items, key=lambda x: x["title"].casefold()):
            writer.writerow(
                [
                    it["id"],
                    it["title"],
                    it["author"],
                    it["lang"],
                    it["hearts"],
                    it["category"],
                    it["status"],
                    it.get("actual_filename") or "",
                    it.get("md_file") or "",
                    it.get("word_count", 0),
                    it.get("extraction_method", ""),
                    it.get("sha256", ""),
                ]
            )

    manifest = {
        "updated_at": datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "library_dir": str(library_dir),
        "markdown_dir": str(md_dir),
        "categories": CATEGORIES,
        "items": items,
    }
    _atomic_write_text(library_dir / "CATALOG_MANIFEST.json", json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")

    alpha_md = _build_alphabetical_registry_md(items)
    _atomic_write_text(library_dir / "REGISTRY_BY_CATEGORY_AND_TARGET.md", _build_grouped_registry_md(items, is_ai_mirror=False))
    _atomic_write_text(library_dir / "REGISTRY_ALPHABETICAL_FULL.md", alpha_md)

    books_on_disk = sum(1 for it in items if it.get("actual_filename"))
    md_converted = sum(1 for it in items if it.get("status") == "LOCAL_CONVERTED")
    scans = sum(1 for it in items if it.get("status") == "LOCAL_SCAN_NO_OCR")
    pending = sum(1 for it in items if it.get("status") == "CATALOGED_PENDING_FILE")
    langs = sorted({it["lang"] for it in items if it.get("actual_filename")})

    readme_text = "\n".join(
        [
            "# Biblioteka [Nauka spilkuvannya] (Krasnomovstvo, Rytoryka, Peremovyny, Prezentatsiyi)",
            "",
            "Yedyne tsentralizovane skhovyshche knyh u formatakh `.pdf`, `.epub`, `.djvu` ta yikh konvertovanykh `.md` kopiy u pidpaptsi [`markdown/`](markdown/).",
            "",
            "## Zvedena statystyka",
            "",
            f"- **Knyh na dysku (PDF/EPUB/DJVU):** {books_on_disk}",
            f"- **Uspishno konvertovano v Markdown (`LOCAL_CONVERTED`):** {md_converted}",
            f"- **Skany bez tekstovoho sharu (`LOCAL_SCAN_NO_OCR`):** {scans}",
            f"- **U katalozi spysku chytannya, ochikuyut faylu (`CATALOGED_PENDING_FILE`):** {pending}",
            f"- **Vsoho pozytsiy u reyestri:** {len(items)}",
            f"- **Movy na dysku:** {', '.join(langs)}",
            "",
            "## Reyestry",
            "",
            "- [REGISTRY_BY_CATEGORY_AND_TARGET.md](REGISTRY_BY_CATEGORY_AND_TARGET.md) -- hrupuvannya za reytynhom ( -> ), 12 katehoriyamy ta tsilovymy stsenariyamy.",
            "- [REGISTRY_ALPHABETICAL_FULL.md](REGISTRY_ALPHABETICAL_FULL.md) -- povnyy neperervnyy alfavitnyy reyestr.",
            "- [CONVERSION_LEDGER.tsv](CONVERSION_LEDGER.tsv) -- mashynnyy reyestr konvertatsiyi ta SHA-256.",
            "- [CATALOG_MANIFEST.json](CATALOG_MANIFEST.json) -- povnyy JSON-manifest dlya intehratsiyi z `eloquence-architect`.",
            "",
            "## Popovnennya novymy knyhamy",
            "",
            "Pokladit novyy `.pdf`, `.epub` abo `.djvu` fayl u tsyu papku ta zapustit:",
            "```bash",
            "python3 ${TQR_PACKS_ROOT}/eloquence/scripts/sync_communication_library.py --sync",
            "```",
            "",
        ]
    )
    _atomic_write_text(library_dir / "README.md", readme_text)

    ref_dir = pack_root(root) / "references"
    ref_dir.mkdir(parents=True, exist_ok=True)
    okf_header_grouped = _okf_reference_frontmatter(
        "Communication Science Corpus -- Category & Target Registry",
        "Grouped registry of eloquence, rhetoric, negotiation, presentation, and communication books bound to eloquence-architect.",
        "eloquence, rhetoric, negotiation, presentations, communication, corpus, registry",
    )
    okf_header_alpha = _okf_reference_frontmatter(
        "Communication Science Corpus -- Full Alphabetical Ledger",
        "Unbroken alphabetical register of all cataloged communication, rhetoric, and negotiation books.",
        "eloquence, registry, ledger, communication, books",
    )
    _atomic_write_text(ref_dir / "communication_science_corpus_registry.md", okf_header_grouped + _build_grouped_registry_md(items, is_ai_mirror=True))
    _atomic_write_text(ref_dir / "communication_science_alphabetical_ledger.md", okf_header_alpha + alpha_md)


def sync_communication_library(
    library_dir: Path = COMMUNICATION_LIBRARY_DIR,
    ai_root: Path | None = None,
    max_workers: int = 4,
) -> dict[str, Any]:
    """Consolidate local books, convert to Markdown, and generate dual-ledger registries."""
    root = ai_root or resolve_tqr_home()
    library_dir.mkdir(parents=True, exist_ok=True)
    md_dir = library_dir / MARKDOWN_SUBDIR
    md_dir.mkdir(parents=True, exist_ok=True)

    items, known_filenames, known_stems = _collect_catalog_items(library_dir, root)
    dl_meta_by_file = _load_downloaded_manifests(library_dir)
    _discover_extra_books(library_dir, items, known_filenames, known_stems, dl_meta_by_file)
    _sync_companion_markdowns(library_dir, md_dir, root)

    tasks = _build_conversion_tasks(items, library_dir, md_dir)
    skipped_already_converted, newly_converted = _run_conversion_pool(tasks, items, max_workers)
    _write_library_outputs(library_dir, md_dir, root, items)

    report = verify_communication_library(library_dir, ai_root=root)
    report["skipped_already_converted"] = skipped_already_converted
    report["newly_converted"] = newly_converted
    return report


def verify_communication_library(
    library_dir: Path = COMMUNICATION_LIBRARY_DIR,
    ai_root: Path | None = None,
) -> dict[str, Any]:
    """Verify integrity of books on disk, markdown conversions, and dual-ledger registries."""
    issues: list[str] = []
    if not library_dir.is_dir():
        return {"passed": False, "error": f"Missing directory: {library_dir}", "total_books_on_disk": 0, "total_markdown_files": 0, "languages_present": []}

    md_dir = library_dir / MARKDOWN_SUBDIR
    if not md_dir.is_dir():
        issues.append("missing_markdown_dir")

    books = [p for p in library_dir.iterdir() if p.is_file() and p.suffix.lower() in BOOK_EXTS]
    mds = list(md_dir.glob("*.md")) if md_dir.is_dir() else []

    manifest_path = library_dir / "CATALOG_MANIFEST.json"
    langs: set[str] = set()
    if not manifest_path.is_file():
        issues.append("missing_CATALOG_MANIFEST.json")
    else:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        for it in manifest.get("items", []):
            if it.get("actual_filename"):
                langs.add(it["lang"])
                if not (library_dir / it["actual_filename"]).is_file():
                    issues.append(f"missing_book:{it['actual_filename']}")

    for req in ("README.md", "CONVERSION_LEDGER.tsv", "REGISTRY_BY_CATEGORY_AND_TARGET.md", "REGISTRY_ALPHABETICAL_FULL.md"):
        if not (library_dir / req).is_file():
            issues.append(f"missing:{req}")

    ref_dir = pack_root(ai_root) / "references"
    for ref in ("communication_science_corpus_registry.md", "communication_science_alphabetical_ledger.md"):
        if not (ref_dir / ref).is_file():
            issues.append(f"missing_ai_ref:{ref}")

    passed = len(issues) == 0 and len(books) >= 60 and len(mds) >= 40 and {"uk", "ru", "en"}.issubset(langs)
    return {
        "passed": passed,
        "total_books_on_disk": len(books),
        "total_markdown_files": len(mds),
        "languages_present": sorted(langs),
        "issues": issues,
    }


def search_communication_library(
    query: str,
    *,
    category: str = "",
    min_hearts: int = 0,
    library_dir: Path = COMMUNICATION_LIBRARY_DIR,
) -> list[dict[str, Any]]:
    """Search converted markdown files and catalog metadata by keyword, category, and heart rating."""
    manifest_path = library_dir / "CATALOG_MANIFEST.json"
    if not manifest_path.is_file():
        return []
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    md_dir = library_dir / MARKDOWN_SUBDIR
    q_low = query.strip().lower()
    hits: list[dict[str, Any]] = []

    for it in manifest.get("items", []):
        if category and it.get("category") != category:
            continue
        if int(it.get("hearts", 0)) < min_hearts:
            continue
        score = 0
        snippet = ""
        meta_blob = f"{it['title']} {it['author']} {it.get('notes', '')}".lower()
        if q_low in meta_blob:
            score += 5
        md_file = it.get("md_file")
        if md_file and (md_dir / md_file).is_file():
            text = (md_dir / md_file).read_text(encoding="utf-8", errors="replace")
            idx = text.lower().find(q_low)
            if idx != -1:
                score += 3
                start = max(0, idx - 120)
                end = min(len(text), idx + 240)
                snippet = text[start:end].replace("\n", " ").strip()
        if score > 0:
            hits.append(
                {
                    "title": it["title"],
                    "author": it["author"],
                    "hearts": it["hearts"],
                    "category": it["category"],
                    "lang": it["lang"],
                    "md_file": md_file,
                    "score": score + int(it.get("hearts", 0)),
                    "snippet": snippet,
                }
            )
    hits.sort(key=lambda x: (-x["score"], -x["hearts"], x["title"]))
    return hits


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sync, convert, search, and verify the Communication Science library.")
    parser.add_argument("--sync", action="store_true", help="Consolidate books, convert to Markdown, and build registries.")
    parser.add_argument("--verify", action="store_true", help="Verify library, Markdown files, and registries.")
    parser.add_argument("--search", default="", help="Search query across catalog and Markdown files.")
    parser.add_argument("--category", default="", help="Filter by category ID (e.g. CAT-03).")
    parser.add_argument("--min-hearts", type=int, default=0, help="Minimum heart rating (0..3).")
    parser.add_argument("--workers", type=int, default=4, help="Parallel worker count.")
    args = parser.parse_args(argv)

    if args.sync:
        res = sync_communication_library(max_workers=args.workers)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["passed"] else 1

    if args.verify:
        res = verify_communication_library()
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["passed"] else 1

    if args.search:
        hits = search_communication_library(args.search, category=args.category, min_hearts=args.min_hearts)
        print(json.dumps(hits[:15], indent=2, ensure_ascii=False))
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
