"""Zero-mutation minimal fixture demonstrating battery-mcp-server diagnostics."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[1]
_SRC_DIR = _REPO_ROOT / "src"
if str(_SRC_DIR) not in sys.path:
    sys.path.insert(0, str(_SRC_DIR))
if importlib.util.find_spec("tqr") is None:
    _CORE_SRC = _REPO_ROOT.parents[2] / "tqr-core" / "src"
    if _CORE_SRC.is_dir() and str(_CORE_SRC) not in sys.path:
        sys.path.insert(0, str(_CORE_SRC))

from tqr_battery_mcp_server import McpServerBatteryPlugin, diagnose_mcp_toolpack  # noqa: E402


def main() -> int:
    plugin = McpServerBatteryPlugin()
    tools = plugin.register_mcp_tools()
    sample_envelopes = [
        {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
        {
            "jsonrpc": "2.0",
            "id": 2,
            "method": "tools/call",
            "params": {"name": "battery_mcp_diagnose", "arguments": {}},
        },
    ]
    report = diagnose_mcp_toolpack(tools, envelopes=sample_envelopes)
    assert report["passed"] is True
    assert report["tool_count"] == 1
    assert report["collisions"] == []
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
