#!/usr/bin/env python3
"""CLI and battery entrypoint wrapper for `tqr.portfolio.manager` (v2.0)."""
from __future__ import annotations

import argparse
import json
import sys

from tqr.portfolio.manager import (
    PRIVATE_REPOS,
    PURE_PYTHON_REPOS,
    PortfolioManager,
    audit_single_repo,
    evaluate_oss_portfolio_upgrader,
    is_private_repo,
    plan_loc_weighted_waves,
    verify_repo_runtime,
)

__all__ = [
    "PRIVATE_REPOS",
    "PURE_PYTHON_REPOS",
    "PortfolioManager",
    "audit_single_repo",
    "evaluate_oss_portfolio_upgrader",
    "is_private_repo",
    "plan_loc_weighted_waves",
    "verify_repo_runtime",
]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Audit, plan waves, upgrade, verify, and publish multi-track Python+Rust portfolios."
    )
    parser.add_argument(
        "--action",
        default="audit",
        choices=[
            "audit",
            "plan-waves",
            "upgrade",
            "verify-repo",
            "publish-github",
            "sync-about",
            "sync-profile",
        ],
    )
    parser.add_argument("--track", default="oss", choices=["oss", "prototypes", "public_module", "all"])
    parser.add_argument("--root", default="")
    parser.add_argument("--repo", default="")
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--commit", action="store_true")
    parser.add_argument("--tag", default="")
    parser.add_argument("--private", action="store_true")
    parser.add_argument("--owner", default="public_module")
    parser.add_argument("--homepage-base", dest="homepage_base", default="")
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--sync-orbit", dest="sync_orbit", action="store_true")
    parser.add_argument("--strict-release", dest="strict_release", action="store_true")
    parser.add_argument("--run-mutmut", dest="run_mutmut", action="store_true")
    parser.add_argument("--max-workers", dest="max_workers", type=int, default=4)
    args = parser.parse_args()

    res = evaluate_oss_portfolio_upgrader(
        action=args.action,
        track=args.track,
        root=args.root,
        repo=args.repo,
        run_mutmut=args.run_mutmut,
        max_workers_per_wave=args.max_workers,
        strict_release=args.strict_release,
        dry_run=not args.execute,
        commit=args.commit,
        tag=args.tag,
        public=not args.private,
        owner=args.owner,
        homepage_base=args.homepage_base,
        offline=args.offline,
        sync_orbit=args.sync_orbit,
    )
    print(json.dumps(res, indent=2, ensure_ascii=False))
    if args.action in ("audit", "verify-repo", "sync-profile"):
        return 0 if res.get("all_passed", res.get("passed", True)) else 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
