#!/usr/bin/env python3
"""Synchronize contributor/README.md, contributor.github.io, and public_repos_registry.json."""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import re
import subprocess  # nosec B404
import sys
from datetime import UTC, datetime
from html.parser import HTMLParser
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from factory_audit import PROJECTS_ROOT, is_private_slug, scan_all_repos  # noqa: E402

PROFILE_DIR = Path("${HOME}/src/contributor")
SITE_DIR = Path("${HOME}/src/contributor.github.io")
REGISTRY_PATH = Path("~/src/tqr/okf/registries/public_repos_registry.json")

JS_BUNDLE_ORDER: tuple[str, ...] = (
    "security.js",
    "i18n.js",
    "catalog.js",
    "github-pulse.js",
    "playground.js",
    "command-palette.js",
    "webmcp.js",
    "main.js",
)

_VOID_TAGS = frozenset(
    {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
)
_BANNED_JS_RE = re.compile(
    r"\.(?:innerHTML|outerHTML|insertAdjacentHTML|style)\b|document\.write\s*\(|\beval\s*\("
)
_SECRET_RE = re.compile(
    r"ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY"
)
_COUNT_REPLACEMENT_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"(Public_Repos-)(?:126|132|137)(-)"), r"\g<1>{count}\g<2>"),
    (re.compile(r'(alt=")(?:126|132|137)( Public Repositories")'), r"\g<1>{count}\g<2>"),
    (
        re.compile(
            r"\b(?:126|132|137)\s+(zero-dependency|public\s+repos(?:itories)?|PUBLIC\s+REPOSITORIES|Zero-Dependency)"
        ),
        r"{count} \1",
    ),
    (re.compile(r"(Ecosystem \()(?:126|132|137)(\))"), r"\g<1>{count}\g<2>"),
    (re.compile(r"(All )(?:126|132|137)\b"), r"\g<1>{count}"),
    (re.compile(r"(Usi )(?:126|132|137)\b"), r"\g<1>{count}"),
    (re.compile(r"(publicCount:\s*)(?:126|132|137)\b"), r"\g<1>{count}"),
)
_CATALOG_ENTRY_RE = re.compile(r'\{\s*"name":\s*"[^"]+".*?\n\s*\}', re.DOTALL)
_CATALOG_NAME_RE = re.compile(r'"name":\s*"([^"]+)"')
_CATALOG_VERSION_RE = re.compile(r'("version":\s*)"v?[^"]+"')
_CATALOG_UPDATED_RE = re.compile(r'("updatedAt":\s*)"[^"]+"')
_ESM_IMPORT_FROM_RE = re.compile(r"(?ms)^import\s+.*?from\s+['\"][^'\"]+['\"];?\s*\n?")
_ESM_IMPORT_BARE_RE = re.compile(r"(?m)^import\s+['\"][^'\"]+['\"];?\s*\n?")
_ESM_EXPORT_RE = re.compile(r"(?m)^export\s+(?=(?:async\s+)?(?:function|const|let|var|class)\b)")
_CSS_COMMENT_RE = re.compile(r"/\*.*?\*/", re.DOTALL)
_WHITESPACE_COLLAPSE_RE = re.compile(r"\s+")
_SITE_VERSION_SLUGS: tuple[str, ...] = (
    "eloquence-engine",
    "rationale-engine",
    "roster-engine",
    "quipu",
    "qloom",
)
_SITE_VERSION_PATTERNS: dict[str, re.Pattern[str]] = {
    slug: re.compile(rf"(\[{re.escape(slug)}\]\([^\)]+\):\s*`)v\d+\.\d+\.\d+(`)")
    for slug in _SITE_VERSION_SLUGS
}
_PROFILE_SLUG_VERSION_RE = re.compile(r"(\*\*\[([^\]]+)\]\([^\)]+\)\*\*[^\n]*?`)v\d+\.\d+\.\d+(`)")
_SRI_ASSET_PATTERNS: dict[str, re.Pattern[str]] = {
    rel_path: re.compile(rf'({re.escape(rel_path)})\?v=[0-9a-f]+"(\s+)integrity="sha384-[^"]+"')
    for rel_path in ("assets/css/styles.min.css", "assets/js/app.min.js")
}


def _fetch_public_github_count() -> int | None:
    proc = subprocess.run(
        ["gh", "repo", "list", "contributor", "--limit", "300", "--json", "name,isPrivate"],
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )  # nosec B603
    if proc.returncode != 0 or not proc.stdout.strip():
        return None
    try:
        items = json.loads(proc.stdout)
        public = [
            r["name"]
            for r in items
            if isinstance(r, dict) and not r.get("isPrivate") and not is_private_slug(str(r.get("name", "")))
        ]
        return len(public)
    except (json.JSONDecodeError, KeyError):
        return None


def _collect_local_versions() -> dict[str, str]:
    versions: dict[str, str] = {}
    for entry in scan_all_repos(PROJECTS_ROOT):
        if entry.get("remote_kind") == "public_contributor" and entry.get("current_version"):
            versions[entry["name"]] = entry["current_version"]
    return versions


def _reconcile_counts_in_text(txt: str, count: int) -> str:
    """Replace stale portfolio repo counts (126, 132, 137) with verified `count`."""
    for pat, repl_tpl in _COUNT_REPLACEMENT_RULES:
        txt = pat.sub(repl_tpl.format(count=count), txt)
    return txt


def _update_profile_readme(versions: dict[str, str], public_count: int) -> bool:
    readme = PROFILE_DIR / "README.md"
    if not readme.is_file():
        return False
    txt = readme.read_text(encoding="utf-8")
    txt = _reconcile_counts_in_text(txt, public_count)

    def _repl_profile_ver(match: re.Match[str]) -> str:
        slug = match.group(2)
        ver = versions.get(slug)
        if not ver:
            return match.group(0)
        return f"{match.group(1)}v{ver}{match.group(3)}"

    txt = _PROFILE_SLUG_VERSION_RE.sub(_repl_profile_ver, txt)
    txt = txt.replace(
        "QUIPU/2.0` lossless JSON bijection",
        "QUIPU/2.1` OpenAPI 3.1 / JSON Schema 2020-12 aligned lossless JSON bijection",
    )
    txt = txt.replace("QUIPU/2.0", "QUIPU/2.1")
    readme.write_text(txt, encoding="utf-8")
    return True


def _update_catalog_js(site_dir: Path, versions: dict[str, str], public_count: int) -> bool:
    catalog_path = site_dir / "assets" / "js" / "catalog.js"
    if not catalog_path.is_file():
        return False
    txt = catalog_path.read_text(encoding="utf-8")
    txt = _reconcile_counts_in_text(txt, public_count)
    today_iso = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")

    def _repl_entry(match: re.Match[str]) -> str:
        block = match.group(0)
        name_m = _CATALOG_NAME_RE.search(block)
        if not name_m:
            return block
        slug = name_m.group(1)
        if slug in versions:
            ver = versions[slug]
            block = _CATALOG_VERSION_RE.sub(rf'\g<1>"v{ver}"', block, count=1)
            block = _CATALOG_UPDATED_RE.sub(rf'\g<1>"{today_iso}"', block, count=1)
        return block

    txt = _CATALOG_ENTRY_RE.sub(_repl_entry, txt)
    txt = txt.replace("QUIPU/2.0", "QUIPU/2.1").replace("OpenAPI 3.0", "OpenAPI 3.1")
    catalog_path.write_text(txt, encoding="utf-8")
    return True


def _strip_esm_statements(src: str) -> str:
    """Strip ES module import/export syntax for single-bundle app.min.js."""
    src = _ESM_IMPORT_FROM_RE.sub("", src)
    src = _ESM_IMPORT_BARE_RE.sub("", src)
    src = _ESM_EXPORT_RE.sub("", src)
    return src.strip()


def _rebuild_bundles(site_dir: Path) -> None:
    js_dir = site_dir / "assets" / "js"
    parts: list[str] = []
    for fname in JS_BUNDLE_ORDER:
        fpath = js_dir / fname
        if fpath.is_file():
            stripped = _strip_esm_statements(fpath.read_text(encoding="utf-8"))
            parts.append(f"// --- {fname} ---\n{stripped}\n")
    (js_dir / "app.min.js").write_text("\n".join(parts), encoding="utf-8")

    css_src = site_dir / "assets" / "css" / "styles.css"
    css_min = site_dir / "assets" / "css" / "styles.min.css"
    if css_src.is_file():
        raw_css = css_src.read_text(encoding="utf-8")
        # Safe minification: strip block comments and collapse redundant whitespace
        no_comments = _CSS_COMMENT_RE.sub("", raw_css)
        compact = _WHITESPACE_COLLAPSE_RE.sub(" ", no_comments).strip()
        css_min.write_text(compact + "\n", encoding="utf-8")


def _update_index_html_and_sri(site_dir: Path, public_count: int) -> None:
    index_path = site_dir / "index.html"
    if not index_path.is_file():
        return
    html = index_path.read_text(encoding="utf-8")
    html = _reconcile_counts_in_text(html, public_count)
    html = html.replace("QUIPU/2.0", "QUIPU/2.1")

    for rel_path, sri_pat in _SRI_ASSET_PATTERNS.items():
        data = (site_dir / rel_path).read_bytes()
        ver = "v=" + hashlib.sha256(data).hexdigest()[:10]
        sri = "sha384-" + base64.b64encode(hashlib.sha384(data).digest()).decode("ascii")
        html = sri_pat.sub(rf'\1?{ver}"\2integrity="{sri}"', html)
    index_path.write_text(html, encoding="utf-8")


def _update_site_text_files(site_dir: Path, versions: dict[str, str], public_count: int) -> None:
    for fname in ("README.md", "index.md", "llms.txt"):
        fpath = site_dir / fname
        if fpath.is_file():
            txt = fpath.read_text(encoding="utf-8")
            txt = _reconcile_counts_in_text(txt, public_count)
            txt = txt.replace("QUIPU/2.0", "QUIPU/2.1")
            for slug, pat in _SITE_VERSION_PATTERNS.items():
                if slug in versions:
                    txt = pat.sub(rf"\g<1>v{versions[slug]}\g<2>", txt)
            fpath.write_text(txt, encoding="utf-8")

    for js_name in ("i18n.js", "main.js", "playground.js", "webmcp.js"):
        jpath = site_dir / "assets" / "js" / js_name
        if jpath.is_file():
            jtxt = _reconcile_counts_in_text(jpath.read_text(encoding="utf-8"), public_count)
            jtxt = jtxt.replace("QUIPU/2.0", "QUIPU/2.1")
            jpath.write_text(jtxt, encoding="utf-8")


def _update_public_registry(versions: dict[str, str]) -> None:
    if not REGISTRY_PATH.is_file():
        return
    data = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    now_iso = datetime.now(UTC).isoformat()
    repos = data.get("repos", {})
    if isinstance(repos, dict):
        for slug, meta in repos.items():
            if isinstance(meta, dict) and slug in versions:
                meta["version"] = versions[slug]
                meta["last_synced_at"] = now_iso
                meta["sync_status"] = "SYNCED"
    data["updated_at"] = now_iso
    REGISTRY_PATH.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


class _SecurityAuditParser(HTMLParser):
    """HTML parser enforcing CSP, SRI, maxlength, and tag balance invariants."""

    def __init__(self) -> None:
        super().__init__()
        self.stack: list[str] = []
        self.csp_list: list[str] = []
        self.sri_targets: list[tuple[str, str]] = []
        self.text_controls: list[dict[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t not in _VOID_TAGS:
            self.stack.append(t)
        amap = {k.lower(): (v or "") for k, v in attrs}
        if "style" in amap:
            raise AssertionError(f"Inline style= found on <{t}>")
        for k in amap:
            if k.startswith("on"):
                raise AssertionError(f"Inline event {k} found on <{t}>")
        if t == "meta" and amap.get("http-equiv", "").lower() == "content-security-policy":
            self.csp_list.append(amap.get("content", ""))
        if t == "link" and amap.get("rel") == "stylesheet":
            self.sri_targets.append((amap.get("href", ""), amap.get("integrity", "")))
        if t == "script" and amap.get("type") == "module":
            self.sri_targets.append((amap.get("src", ""), amap.get("integrity", "")))
        if t in {"input", "textarea"}:
            self.text_controls.append(amap)

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in _VOID_TAGS:
            return
        if not self.stack or self.stack[-1] != t:
            raise AssertionError(f"Unbalanced tag </{t}>")
        self.stack.pop()


def _verify_csp_and_controls(parser: _SecurityAuditParser) -> None:
    if parser.stack:
        raise AssertionError(f"Unclosed tags: {parser.stack}")
    if not parser.csp_list or "default-src 'none'" not in parser.csp_list[0]:
        raise AssertionError("Missing strict CSP default-src 'none'")
    csp = parser.csp_list[0]
    if "unsafe-inline" in csp or "unsafe-eval" in csp:
        raise AssertionError("CSP allows unsafe-inline or unsafe-eval")
    if "require-trusted-types-for 'script'" not in csp or "trusted-types goog#html" not in csp:
        raise AssertionError("Missing Trusted Types CSP directives")
    for ctrl in parser.text_controls:
        if not ctrl.get("maxlength", "").isdigit():
            raise AssertionError(f"Missing maxlength on control {ctrl.get('id')}")


def _verify_sri_targets(site_dir: Path, sri_targets: list[tuple[str, str]]) -> None:
    if len(sri_targets) != 2:
        raise AssertionError(f"Expected 2 consolidated SRI targets, got {len(sri_targets)}")
    for raw_ref, integrity in sri_targets:
        rel_path, sep, query = raw_ref.partition("?")
        data = (site_dir / rel_path).read_bytes()
        expected_ver = "v=" + hashlib.sha256(data).hexdigest()[:10]
        if sep != "?" or query != expected_ver:
            raise AssertionError(f"Cache-bust mismatch on {raw_ref}: expected ?{expected_ver}")
        expected_sri = "sha384-" + base64.b64encode(hashlib.sha384(data).digest()).decode("ascii")
        if integrity != expected_sri:
            raise AssertionError(f"SRI mismatch on {rel_path}")


def _verify_js_and_secrets(site_dir: Path) -> None:
    for js_file in (site_dir / "assets" / "js").glob("*.js"):
        if _BANNED_JS_RE.search(js_file.read_text(encoding="utf-8")):
            raise AssertionError(f"Unsafe DOM/JS pattern in {js_file.name}")

    for tf in site_dir.rglob("*"):
        if (
            ".git" not in tf.parts
            and tf.is_file()
            and tf.suffix.lower() not in {".png", ".ico", ".woff2"}
            and _SECRET_RE.search(tf.read_text(encoding="utf-8", errors="replace"))
        ):
            raise AssertionError(f"Secret pattern in {tf}")


def _verify_agent_skills_digests(site_dir: Path) -> None:
    skills_idx = json.loads((site_dir / ".well-known" / "agent-skills" / "index.json").read_text(encoding="utf-8"))
    for sk in skills_idx.get("skills", []):
        rel = str(sk["url"]).replace("https://contributor.github.io/", "")
        expected_sha = "sha256:" + hashlib.sha256((site_dir / rel).read_bytes()).hexdigest()
        if sk.get("digest") != expected_sha:
            raise AssertionError(f"Skill SHA-256 mismatch on {rel}")


def run_security_gate(site_dir: Path) -> None:
    """Run local equivalent of .github/workflows/security-gate.yml."""
    html = (site_dir / "index.html").read_text(encoding="utf-8")
    parser = _SecurityAuditParser()
    parser.feed(html)
    _verify_csp_and_controls(parser)
    _verify_sri_targets(site_dir, parser.sri_targets)
    _verify_js_and_secrets(site_dir)
    _verify_agent_skills_digests(site_dir)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Sync profile README, GitHub Pages site, and OKF registry.")
    parser.add_argument("--offline", action="store_true", help="Do not query GitHub CLI for public repo count.")
    parser.add_argument("--check-only", action="store_true", help="Only run security-gate validation.")
    args = parser.parse_args(argv)

    if args.check_only:
        run_security_gate(SITE_DIR)
        print("security-gate PASSED")
        return 0

    versions = _collect_local_versions()
    gh_count = None if args.offline else _fetch_public_github_count()
    public_count = gh_count if gh_count is not None else len(versions)

    _update_profile_readme(versions, public_count)
    _update_site_text_files(SITE_DIR, versions, public_count)
    _update_catalog_js(SITE_DIR, versions, public_count)
    _rebuild_bundles(SITE_DIR)
    _update_index_html_and_sri(SITE_DIR, public_count)
    _update_public_registry(versions)
    run_security_gate(SITE_DIR)

    print(f"Synced sites ({len(versions)} local versions, {public_count} public repos) + security-gate PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
