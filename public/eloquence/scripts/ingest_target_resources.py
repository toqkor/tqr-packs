"""Download, verify, and manifest starter pre-AI PDFs for domain:eloquence/targets/."""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import shutil
from collections.abc import Sequence
from pathlib import Path
from typing import Any

try:
    import fitz  # type: ignore[import-untyped]
except ImportError:  # optional dependency
    fitz = None
import requests

try:
    from ._tqr_compat import pack_root
except ImportError:
    from _tqr_compat import pack_root

MIN_PDF_BYTES = 15_000
MAX_PDF_BYTES = 26_214_400
MIN_PDF_PAGES = 2
REQUEST_TIMEOUT_S = 25

HEADERS: dict[str, str] = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/pdf,application/octet-stream,*/*;q=0.8",
    "Accept-Language": "uk-UA,uk;q=0.9,en-US;q=0.8,en;q=0.7",
}


def _targets_root(root: Path | None = None) -> Path:
    return pack_root(root) / "targets"


def validate_pdf_bytes(data: bytes) -> int:
    """Verify PDF magic header, size bounds, and PyMuPDF page count >= 2."""
    if data[:5] != b"%PDF-":
        raise ValueError("Payload does not start with %PDF- magic header")
    if len(data) < MIN_PDF_BYTES or len(data) > MAX_PDF_BYTES:
        raise ValueError(f"PDF size {len(data)} outside [{MIN_PDF_BYTES}, {MAX_PDF_BYTES}]")
    with fitz.open(stream=data, filetype="pdf") as doc:
        pages = len(doc)
    if pages < MIN_PDF_PAGES:
        raise ValueError(f"PDF page count {pages} < {MIN_PDF_PAGES}")
    return pages


def _load_manifest(manifest_path: Path, target: str) -> dict[str, Any]:
    if manifest_path.is_file():
        return json.loads(manifest_path.read_text(encoding="utf-8"))
    return {"target": target, "resources": []}


def _upsert_manifest_entry(manifest_path: Path, target: str, entry: dict[str, Any]) -> None:
    manifest = _load_manifest(manifest_path, target)
    resources = [r for r in manifest.get("resources", []) if r.get("filename") != entry["filename"]]
    resources.append(entry)
    resources.sort(key=lambda item: item["filename"])
    manifest["target"] = target
    manifest["updated_at"] = datetime.datetime.now(datetime.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    manifest["resources"] = resources

    tmp_path = manifest_path.with_suffix(".json.part")
    tmp_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp_path, manifest_path)


def ingest_pdf(
    *,
    target: str,
    url: str = "",
    local_src: Path | None = None,
    filename: str,
    title: str,
    author: str = "",
    year: int = 2022,
    notes: str = "",
    root: Path | None = None,
) -> dict[str, Any]:
    """Download or copy a PDF into targets/<target>/resources/ and update manifest.json."""
    if not filename.endswith(".pdf") or "/" in filename or "\\" in filename:
        raise ValueError(f"Invalid PDF filename: {filename!r}")

    res_dir = _targets_root(root) / target / "resources"
    res_dir.mkdir(parents=True, exist_ok=True)
    dest_path = res_dir / filename

    if local_src is not None:
        raw = local_src.read_bytes()
    elif url:
        resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT_S, allow_redirects=True)
        resp.raise_for_status()
        raw = resp.content
    elif dest_path.is_file():
        raw = dest_path.read_bytes()
    else:
        raise ValueError("Provide either url, local_src, or an existing file in resources/")

    pages = validate_pdf_bytes(raw)
    sha256 = hashlib.sha256(raw).hexdigest()

    if local_src is not None and local_src.resolve() != dest_path.resolve():
        part = dest_path.with_suffix(".pdf.part")
        shutil.copyfile(local_src, part)
        os.replace(part, dest_path)
    elif url:
        part = dest_path.with_suffix(".pdf.part")
        part.write_bytes(raw)
        os.replace(part, dest_path)

    entry: dict[str, Any] = {
        "filename": filename,
        "title": title,
        "author": author,
        "year": year,
        "source_url": url or str(local_src or ""),
        "pages": pages,
        "bytes": len(raw),
        "sha256": sha256,
        "notes": notes,
    }
    _upsert_manifest_entry(res_dir / "manifest.json", target, entry)
    return entry


def verify_target_resources(target: str, root: Path | None = None) -> dict[str, Any]:
    """Verify all PDFs listed in targets/<target>/resources/manifest.json."""
    res_dir = _targets_root(root) / target / "resources"
    manifest_path = res_dir / "manifest.json"
    if not manifest_path.is_file():
        return {"target": target, "passed": False, "error": "manifest.json missing", "count": 0}

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    entries = manifest.get("resources", [])
    issues: list[str] = []
    for entry in entries:
        pdf_path = res_dir / entry["filename"]
        if not pdf_path.is_file():
            issues.append(f"missing:{entry['filename']}")
            continue
        raw = pdf_path.read_bytes()
        try:
            pages = validate_pdf_bytes(raw)
        except Exception as exc:
            issues.append(f"invalid:{entry['filename']}:{exc}")
            continue
        sha = hashlib.sha256(raw).hexdigest()
        if sha != entry.get("sha256"):
            issues.append(f"sha_mismatch:{entry['filename']}")
        if pages != entry.get("pages"):
            issues.append(f"page_mismatch:{entry['filename']}")

    return {
        "target": target,
        "passed": len(issues) == 0 and len(entries) >= 2,
        "count": len(entries),
        "issues": issues,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Ingest and verify starter PDFs for domain:eloquence/targets/.")
    parser.add_argument("--target", required=True, help="Target slug (e.g. email, github_readme).")
    parser.add_argument("--url", default="", help="HTTPS URL of open-access PDF.")
    parser.add_argument("--local-src", type=Path, default=None, help="Local PDF file to copy into resources/.")
    parser.add_argument("--filename", default="", help="Destination filename ending in .pdf.")
    parser.add_argument("--title", default="", help="Document title.")
    parser.add_argument("--author", default="", help="Author or organization.")
    parser.add_argument("--year", type=int, default=2022, help="Publication year (<= 2022 preferred).")
    parser.add_argument("--notes", default="", help="Optional summary note.")
    parser.add_argument("--from-json", type=Path, default=None, help="Batch JSON spec path.")
    parser.add_argument("--verify", action="store_true", help="Verify manifest.json and PDFs for --target.")
    args = parser.parse_args(list(argv) if argv is not None else None)

    if args.verify:
        result = verify_target_resources(args.target)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0 if result["passed"] else 1

    if args.from_json is not None:
        specs = json.loads(args.from_json.read_text(encoding="utf-8"))
        entries = [
            ingest_pdf(
                target=args.target,
                url=item.get("url", ""),
                local_src=Path(item["local_src"]) if item.get("local_src") else None,
                filename=item["filename"],
                title=item["title"],
                author=item.get("author", ""),
                year=int(item.get("year", 2022)),
                notes=item.get("notes", ""),
            )
            for item in specs
        ]
        print(json.dumps({"target": args.target, "ingested": len(entries), "entries": entries}, indent=2))
        return 0

    if not args.filename or not args.title:
        parser.error("--filename and --title are required unless --verify or --from-json is passed")

    entry = ingest_pdf(
        target=args.target,
        url=args.url,
        local_src=args.local_src,
        filename=args.filename,
        title=args.title,
        author=args.author,
        year=args.year,
        notes=args.notes,
    )
    print(json.dumps(entry, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
