"""Zero-mutation quickstart demo for the public software_factory domain pack."""

from __future__ import annotations

import json
import sys
from pathlib import Path

_SRC_DIR = Path(__file__).resolve().parents[1] / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from tqr_domain_software_factory import (  # noqa: E402  # noqa: E402
    SoftwareFactoryPackPlugin,
    analyze_orbit_drift,
    coordinate_elastic_pod,
    evaluate_conveyor,
    evaluate_egress_gate,
    route_prototype_catalog,
    score_portfolio_health,
    validate_forge_stage,
)


def main() -> int:
    """Run domain-agnostic Software Factory checks in memory with zero host writes."""
    plugin = SoftwareFactoryPackPlugin()
    digest = "a" * 64
    summary = {
        "pack": plugin.name,
        "version": plugin.version,
        "conveyor_ok": evaluate_conveyor(target="packs-public-fleet"),
        "conveyor_halted": evaluate_conveyor(
            {"holdout-qa": False},
            target="packs-public-fleet",
        ),
        "egress_ok": evaluate_egress_gate(target="software_factory"),
        "egress_quarantined": evaluate_egress_gate(
            target="local-private-pack",
            allow_public_release=False,
            private_quarantined=True,
        ),
        "forge_stage": validate_forge_stage("tqr-packs-public", "software_factory"),
        "orbit_drift": analyze_orbit_drift({"genome": digest}, {"genome": digest}),
        "portfolio": score_portfolio_health(
            [
                {
                    "name": "pack-alpha",
                    "tests_passed": True,
                    "lint_clean": True,
                    "types_clean": True,
                    "audit_passed": True,
                    "docs_score": 89.0,
                }
            ]
        ),
        "prototypes": route_prototype_catalog(
            [
                {
                    "id": "proto-egress-gate",
                    "title": "Egress Gate",
                    "category": "verification",
                    "tags": ["ofs", "egress"],
                    "description": "Fail-closed 4-surface release gate.",
                }
            ],
            query="egress",
        ),
        "elastic_pod": coordinate_elastic_pod(
            [
                {"task_id": "docs", "write_set": ["docs/"]},
                {"task_id": "code", "write_set": ["src/"]},
                {
                    "task_id": "verify",
                    "depends_on": ["docs", "code"],
                    "read_set": ["docs/", "src/"],
                    "write_set": ["reports/"],
                },
            ]
        ),
    }

    checks = (
        summary["conveyor_ok"]["passed"] is True,
        summary["conveyor_halted"]["andon_quarantine"]["quarantined"] is True,
        summary["egress_ok"]["decision"] == "ALLOW_EGRESS",
        summary["egress_quarantined"]["decision"] == "DENY_EGRESS",
        summary["forge_stage"]["valid"] is True,
        summary["orbit_drift"]["in_sync"] is True,
        summary["portfolio"]["grade"] == "A",
        summary["prototypes"]["match_count"] == 1,
        summary["elastic_pod"]["valid"] is True,
    )
    if not all(checks):
        raise RuntimeError("Software factory quickstart verification check failed.")

    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
