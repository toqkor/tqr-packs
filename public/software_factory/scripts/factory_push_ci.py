#!/usr/bin/env python3
"""Push verified Software Factory repos and tags to GitHub with OPSEC guardrails, pacing, and CI polling."""

from __future__ import annotations

import argparse
import json
import re
import subprocess  # nosec B404
import sys
import time
import tomllib
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from factory_audit import (  # noqa: E402
    DEFAULT_REPORT_PATH,
    PROJECTS_ROOT,
    _contributor_REMOTE_RE,
    audit_repo,
    is_private_slug,
    scan_all_repos,
)

LOGS_DIR = Path("~/.local/share/tqr/logs")
PACING_SECONDS = 1.3
BACKOFF_SCHEDULE: tuple[float, ...] = (5.0, 15.0, 30.0)
_TOPIC_SANITIZE_RE = re.compile(r"[^a-z0-9-]")


def _run(args: list[str], cwd: Path, *, timeout: int = 90) -> tuple[int, str]:
    proc = subprocess.run(
        args,
        cwd=str(cwd),
        stdin=subprocess.DEVNULL,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )  # nosec B603
    out = ((proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")).strip()
    return proc.returncode, out


def _run_with_backoff(args: list[str], cwd: Path, *, timeout: int = 90) -> tuple[int, str]:
    rc, out = _run(args, cwd, timeout=timeout)
    for delay in BACKOFF_SCHEDULE:
        if rc == 0:
            return rc, out
        low = out.lower()
        if not any(tok in low for tok in ("429", "403", "rate limit", "tls", "ssl", "reset by peer", "timed out")):
            return rc, out
        time.sleep(delay)
        rc, out = _run(args, cwd, timeout=timeout)
    return rc, out


def _verify_public_origin(repo: Path) -> tuple[bool, str, str]:
    """Return (ok, slug, reason)."""
    if is_private_slug(repo.name):
        return False, repo.name, "blocked_private_slug"
    rc, out = _run(["git", "--no-optional-locks", "remote", "get-url", "origin"], repo, timeout=15)
    if rc != 0 or not out.strip():
        return False, repo.name, "missing_origin_remote"
    m = _contributor_REMOTE_RE.search(out.strip())
    if not m:
        return False, repo.name, f"non_contributor_origin: {out.strip()}"
    slug = m.group(1)
    if is_private_slug(slug):
        return False, slug, "blocked_private_origin_slug"
    return True, slug, "ok"


def _sync_about(repo: Path, slug: str) -> str:
    pyproj = repo / "pyproject.toml"
    if not pyproj.is_file():
        return "skipped_no_pyproject"
    project = tomllib.loads(pyproj.read_text(encoding="utf-8")).get("project", {})
    desc = str(project.get("description", ""))[:350]
    raw_topics = project.get("keywords", [])
    topics = [
        _TOPIC_SANITIZE_RE.sub("-", str(t).strip().lower()).strip("-")
        for t in (raw_topics if isinstance(raw_topics, list) else [])
    ]
    topics = list(dict.fromkeys(t for t in topics if len(t) >= 2))[:20]

    cmd = ["gh", "repo", "edit", f"contributor/{slug}"]
    if desc:
        cmd.extend(["--description", desc])
    for t in topics:
        cmd.extend(["--add-topic", t])
    if len(cmd) <= 3:
        return "skipped_no_metadata"
    rc, out = _run_with_backoff(cmd, repo, timeout=45)
    return "ok" if rc == 0 else f"error: {out[-200:]}"


def _wait_ci(repo: Path, slug: str, *, max_wait_s: int = 360) -> dict[str, Any]:
    deadline = time.monotonic() + max_wait_s
    last_state: dict[str, Any] = {"status": "unknown", "conclusion": ""}
    time.sleep(5.0)
    while time.monotonic() < deadline:
        rc, out = _run(
            [
                "gh",
                "run",
                "list",
                "-R",
                f"contributor/{slug}",
                "-L",
                "1",
                "--json",
                "databaseId,status,conclusion,url",
            ],
            repo,
            timeout=30,
        )
        if rc == 0 and out.strip():
            try:
                runs = json.loads(out)
                if isinstance(runs, list) and runs:
                    last_state = dict(runs[0])
                    if str(last_state.get("status", "")).lower() == "completed":
                        return last_state
            except json.JSONDecodeError:
                pass
        time.sleep(10.0)
    last_state["timed_out"] = True
    return last_state


def push_repo(meta: dict[str, Any], *, wait_ci: bool = False, sync_about: bool = False) -> dict[str, Any]:
    """Push HEAD and tag v<version> for one verified public repository."""
    repo = Path(meta["path"])
    ok, slug, reason = _verify_public_origin(repo)
    if not ok:
        return {"name": meta["name"], "slug": slug, "status": "skipped", "reason": reason}

    version = ""
    pyproj = repo / "pyproject.toml"
    if pyproj.is_file():
        try:
            version = str(tomllib.loads(pyproj.read_text(encoding="utf-8")).get("project", {}).get("version", "")).strip()
        except (OSError, tomllib.TOMLDecodeError):
            version = ""

    rc_head, out_head = _run_with_backoff(["git", "push", "origin", "HEAD"], repo, timeout=90)
    tag_status = "skipped"
    if rc_head == 0 and version:
        tag_name = f"v{version}"
        rc_tl, out_tl = _run(["git", "tag", "--list", tag_name], repo, timeout=15)
        if rc_tl == 0 and tag_name in out_tl.splitlines():
            rc_tag, out_tag = _run_with_backoff(["git", "push", "origin", tag_name], repo, timeout=60)
            tag_status = "pushed" if rc_tag == 0 else f"error: {out_tag[-180:]}"

    about_status = _sync_about(repo, slug) if (rc_head == 0 and sync_about) else "skipped"
    ci_status = _wait_ci(repo, slug) if (rc_head == 0 and wait_ci) else None

    return {
        "name": meta["name"],
        "slug": slug,
        "version": version,
        "status": "pushed" if rc_head == 0 else "error",
        "head_output": out_head[-200:] if rc_head != 0 else "",
        "tag_status": tag_status,
        "about_status": about_status,
        "ci": ci_status,
    }


def _select_targets(args: argparse.Namespace) -> list[dict[str, Any]]:
    if DEFAULT_REPORT_PATH.is_file():
        all_repos: list[dict[str, Any]] = list(
            json.loads(DEFAULT_REPORT_PATH.read_text(encoding="utf-8")).get("repos", [])
        )
    else:
        all_repos = scan_all_repos(PROJECTS_ROOT)

    if args.repos:
        wanted = {r.strip() for r in args.repos.split(",") if r.strip()}
        selected = [r for r in all_repos if r["name"] in wanted]
        found = {r["name"] for r in selected}
        for missing in sorted(wanted - found):
            for tr in ("oss", "enterprise", "prototypes"):
                cand = PROJECTS_ROOT / tr / missing
                if cand.is_dir():
                    selected.append(audit_repo(cand, tr))
                    break
        return selected

    if args.track:
        return [r for r in all_repos if r["track"] == args.track]
    return [r for r in all_repos if r["track"] != "heritage"]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Push upgraded Software Factory repos to GitHub.")
    parser.add_argument("--repos", default="", help="Comma-separated repo names.")
    parser.add_argument("--track", choices=["oss", "enterprise", "prototypes"], default="", help="Track filter.")
    parser.add_argument("--wait-ci", action="store_true", help="Poll GitHub Actions until completion (max 360s).")
    parser.add_argument("--sync-about", action="store_true", help="Sync GitHub repo description and topics.")
    args = parser.parse_args(argv)

    targets = _select_targets(args)
    results: list[dict[str, Any]] = []
    for idx, meta in enumerate(targets):
        results.append(push_repo(meta, wait_ci=args.wait_ci, sync_about=args.sync_about))
        if idx + 1 < len(targets):
            time.sleep(PACING_SECONDS)

    label = args.track or ("custom" if args.repos else "all")
    out_path = LOGS_DIR / f"factory_push_{label}.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "generated_at": datetime.now(UTC).isoformat(),
        "total": len(results),
        "pushed": sum(1 for r in results if r["status"] == "pushed"),
        "skipped": sum(1 for r in results if r["status"] == "skipped"),
        "errors": sum(1 for r in results if r["status"] == "error"),
        "results": results,
    }
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Pushed {payload['pushed']}/{payload['total']} repos -> {out_path}")
    return 0 if payload["errors"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
