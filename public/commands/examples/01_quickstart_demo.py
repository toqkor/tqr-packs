"""Quickstart demo for the commands public domain pack (zero host mutations)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

PACK_SRC = Path(__file__).resolve().parents[1] / "src"
if str(PACK_SRC) not in sys.path:
    sys.path.insert(0, str(PACK_SRC))

from tqr_domain_commands.plugin import (  # noqa: E402
    QUARANTINE_RULES,
    advise_commands,
    check_prefix_matchable,
    check_quarantine_patterns,
)


def main() -> int:
    """Demonstrate atlas lookup, prefix-matchability check, and 17 quarantine rules."""
    advice = advise_commands("audit security firewall", limit=3)
    safe_prefix = check_prefix_matchable("pytest -q tests")
    unsafe_cmd = "git reset --hard HEAD~1"
    quarantine_hit = check_quarantine_patterns(unsafe_cmd)

    assert len(QUARANTINE_RULES) == 17
    assert len(advice) >= 1
    assert safe_prefix["prefix_matchable"] is True
    assert quarantine_hit["passed"] is False

    print(
        json.dumps(
            {
                "pack": "commands",
                "quarantine_rules_count": len(QUARANTINE_RULES),
                "top_advice": advice[0]["command"],
                "safe_prefix_matchable": safe_prefix["prefix_matchable"],
                "quarantine_caught_rule": quarantine_hit["matches"][0]["rule_id"],
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
