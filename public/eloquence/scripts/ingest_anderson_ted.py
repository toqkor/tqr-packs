"""Download and inspect Chris Anderson's TED Talks book PDF into domain:eloquence."""

from __future__ import annotations

import hashlib
from pathlib import Path

try:
    import fitz  # type: ignore[import-untyped]
except ImportError:  # optional dependency
    fitz = None
import requests

try:
    from ._tqr_compat import pack_root
except ImportError:
    from _tqr_compat import pack_root

BOOK_URL = "https://socio.karazin.ua/resources/54587a8e7482031726f5933bf0c4454d.pdf"
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/pdf,*/*;q=0.8",
    "Accept-Language": "uk-UA,uk;q=0.9,en-US;q=0.8,en;q=0.7",
}


def download_book_if_needed(target_path: Path) -> Path:
    """Download the Karazin PDF once with realistic headers and timeout=30."""
    target_path.parent.mkdir(parents=True, exist_ok=True)
    if target_path.is_file() and target_path.read_bytes()[:5] == b"%PDF-":
        return target_path

    resp = requests.get(BOOK_URL, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    if resp.content[:5] != b"%PDF-":
        raise ValueError("Downloaded payload is not a valid PDF document.")
    target_path.write_bytes(resp.content)
    return target_path


def summarize_pdf(pdf_path: Path) -> str:
    """Extract metadata, SHA-256, and Table of Contents / chapter headings."""
    digest = hashlib.sha256(pdf_path.read_bytes()).hexdigest()
    lines: list[str] = [
        f"PDF: {pdf_path.name}",
        f"Bytes: {pdf_path.stat().st_size}",
        f"SHA256: {digest}",
    ]
    with fitz.open(pdf_path) as doc:
        lines.append(f"Pages: {len(doc)}")
        toc = doc.get_toc()
        if toc:
            lines.append("TOC:")
            for level, title, page in toc[:60]:
                indent = "  " * max(0, level - 1)
                lines.append(f"{indent}- p.{page}: {title.strip()}")
        else:
            lines.append("TOC empty; sampling first 8 pages:")
            for idx in range(min(8, len(doc))):
                snippet = " ".join(doc[idx].get_text("text").split())[:220]
                lines.append(f"  p.{idx + 1}: {snippet}")
    output = "\n".join(lines)
    return output[:3800]


def main() -> int:
    pdf_path = (
        pack_root()
        / "references"
        / "resources"
        / "anderson_chris_uspishni_vystupy_na_ted_2017.pdf"
    )
    download_book_if_needed(pdf_path)
    print(summarize_pdf(pdf_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
