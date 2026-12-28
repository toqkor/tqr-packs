"""v2.3.0 unit tests for commands EngineeringResponseAdvisor, CLI, and MCP tool."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PACK_ROOT = Path(__file__).resolve().parents[1]
PACK_SRC = PACK_ROOT / "src"
if str(PACK_SRC) not in sys.path:
    sys.path.insert(0, str(PACK_SRC))

from tqr_domain_commands import (  # noqa: E402
    ARCHETYPES,
    DIATAXIS_QUADRANTS,
    EDITORIAL_HOUSE_PROFILES,
    CommandsPackPlugin,
    EngineeringResponseAdvisor,
    advise_engineering_response,
)


def test_advisor_catalog_counts_and_routing() -> None:
    assert len(ARCHETYPES) == 8
    assert len(DIATAXIS_QUADRANTS) == 4
    assert len(EDITORIAL_HOUSE_PROFILES) == 9

    advisor = EngineeringResponseAdvisor()
    res = advisor.advise("debug failing pytest traceback", cli_limit=3)
    assert res["archetype"]["id"] == "debugging_root_cause"
    assert res["diataxis_quadrant"]["id"] == "howto"
    assert res["editorial_house"]["id"] == "microsoft_style"
    assert len(res["cli_recommendations"]) >= 1

    explicit = advise_engineering_response(
        "publish audit",
        archetype="security_hardening",
        quadrant="reference",
        house_profile="iso_24495",
    )
    assert explicit["archetype"]["id"] == "security_hardening"
    assert explicit["diataxis_quadrant"]["id"] == "reference"
    assert explicit["editorial_house"]["id"] == "iso_24495"


def test_mcp_tool_and_cli_registration() -> None:
    plugin = CommandsPackPlugin()
    tools = {t["name"]: t for t in plugin.register_mcp_tools()}
    assert "commands_response_advise" in tools
    tool = tools["commands_response_advise"]
    assert len(tool["name"]) <= 32
    assert len(tool["description"]) <= 90

    out = tool["handler"]({"query": "security publish audit", "limit": 2})
    assert out["counts"] == {"archetypes": 8, "quadrants": 4, "house_profiles": 9}

    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd")
    registered = plugin.register_cli_commands(sub)
    assert "commands-atlas" in registered
    args = parser.parse_args(["commands-atlas", "response-advise", "incident outage", "--json"])
    assert args.func(args) == 0
