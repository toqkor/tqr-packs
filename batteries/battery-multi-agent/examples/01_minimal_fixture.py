"""Minimal zero-mutation fixture demonstrating battery-multi-agent checks."""

from __future__ import annotations

import json
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))

from tqr_battery_multi_agent.plugin import (  # noqa: E402
    BatteryMultiAgentPlugin,
    detect_write_set_conflicts,
    validate_yaml_summary_contract,
    verify_author_verifier_separation,
)


def main() -> int:
    """Exercise Bernstein conflict, author!=verifier, and YAML contract checks safely."""
    conflicts = detect_write_set_conflicts(
        [
            {"agent": "worker-1", "wave": 1, "write_set": ["src/pkg_a/"], "read_set": ["README.md"]},
            {"agent": "worker-2", "wave": 1, "write_set": ["src/pkg_b/"], "read_set": ["README.md"]},
            {"agent": "verifier", "wave": 2, "write_set": ["tests/"], "read_set": ["src/"]},
        ]
    )
    assert conflicts["disjoint"] is True

    sep = verify_author_verifier_separation("agent:builder", "agent:verifier")
    assert sep["valid"] is True

    summary_yaml = (
        "task_id: T-101\n"
        "author: agent:builder\n"
        "verifier: agent:verifier\n"
        "status: pass\n"
        "files_changed:\n"
        "  - src/pkg_a/plugin.py\n"
        "  - tests/test_pkg_a.py\n"
    )
    contract = validate_yaml_summary_contract(summary_yaml)
    assert contract["valid"] is True

    plugin = BatteryMultiAgentPlugin()
    output = {
        "battery": plugin.name,
        "disjoint": conflicts["disjoint"],
        "separation_valid": sep["valid"],
        "contract_valid": contract["valid"],
        "files_changed": len(contract["parsed"]["files_changed"]),
    }
    print(json.dumps(output, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
