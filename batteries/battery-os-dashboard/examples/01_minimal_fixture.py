"""Zero-mutation minimal fixture demonstrating battery-os-dashboard widgets and status."""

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

from tqr_battery_os_dashboard import (  # noqa: E402
    OsDashboardBatteryPlugin,
    build_dashboard_status,
)


def main() -> int:
    plugin = OsDashboardBatteryPlugin(display_name="Acme")
    views = plugin.register_workbench_views()
    status = build_dashboard_status(display_name="Acme", profile="default", packs_count=2)
    assert views[0]["route"] == "#view=pack-battery-os-dashboard"
    assert views[0]["endpoint"] == "/api/v1/packs/battery-os-dashboard/status"
    assert status["widget_count"] == 4
    print(json.dumps({"views": views, "status": status}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
