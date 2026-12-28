"""Pytest suite for battery-doc-publishing."""

from __future__ import annotations

import asyncio
import dataclasses
import importlib.util
import sys
import tempfile
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))
if importlib.util.find_spec("tqr") is None:
    CORE_SRC = REPO_ROOT.parents[2] / "tqr-core" / "src"
    if CORE_SRC.is_dir() and str(CORE_SRC) not in sys.path:
        sys.path.insert(0, str(CORE_SRC))

from tqr.config import load_config  # noqa: E402
from tqr.mcp.server import create_mcp_server  # noqa: E402
from tqr.protocols.okf import validate_okf_document  # noqa: E402
from tqr.sdk.bridges import collect_workflows  # noqa: E402
from tqr.sdk.pack_manifest import load_pack_manifest  # noqa: E402
from tqr.sdk.registry import PackRegistry  # noqa: E402

from tqr_battery_doc_publishing import (  # noqa: E402
    DocPublishingBatteryPlugin,
    check_adr_rubric,
    classify_diataxis_register,
    evaluate_doc_publication,
    lint_technical_prose,
)


def test_manifest_workflow_yaml_and_okf_skill() -> None:
    info = load_pack_manifest(REPO_ROOT / "pack.toml")
    assert info.name == "battery-doc-publishing"
    assert info.tier == "battery"
    assert info.protocol == "harness-pack/v1.1"
    assert info.allow_public_release is True
    assert info.max_hook_chars <= 8000

    wf = yaml.safe_load(
        (REPO_ROOT / "workflows/pack_doc_publication_flow.yaml").read_text(encoding="utf-8")
    )
    assert wf["id"] == "battery_doc_publication_flow"
    assert len(wf["waves"]) == 4

    for doc_rel in (
        "SKILL.md",
        "skills/battery-doc-publishing/SKILL.md",
        "rules/battery-doc-publishing.md",
        "ccm/README.md",
    ):
        okf = validate_okf_document((REPO_ROOT / doc_rel).read_text(encoding="utf-8"))
        assert okf.valid is True, f"{doc_rel}: {okf.errors}"
        assert okf.frontmatter.get("status") != "stable"

    rule_fm = validate_okf_document(
        (REPO_ROOT / "rules/battery-doc-publishing.md").read_text(encoding="utf-8")
    ).frontmatter
    assert rule_fm.get("trigger") == "model_decision"
    assert isinstance(rule_fm.get("globs"), str) and len(rule_fm["globs"].strip()) >= 1
    assert bool(rule_fm.get("description"))


def test_pack_registry_workflow_and_mcp_check() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        cfg_dir = Path(tmp) / "config"
        cfg = dataclasses.replace(
            load_config(config_dir=cfg_dir),
            packs_search_paths=[REPO_ROOT],
            enabled_batteries=["battery-doc-publishing"],
        )
        registry = PackRegistry.discover(cfg)
        assert registry.load_errors == []
        assert registry.get_pack("battery-doc-publishing") is not None

        workflows = collect_workflows(registry)
        wf_ids = {wf["id"] for wf in workflows}
        assert "battery_doc_publication_flow" in wf_ids

        server = create_mcp_server(config=cfg, registry=registry)
        assert "battery_doc_publish_check" in server.tool_names()

        sample_doc = (
            "# Troubleshooting Guide\n\n"
            "1. Run pytest to isolate the failing assertion.\n"
            "2. Fix the broken schema key and re-run the suite.\n"
        )
        resp = asyncio.run(
            server.handle_jsonrpc(
                {
                    "jsonrpc": "2.0",
                    "id": 41,
                    "method": "tools/call",
                    "params": {
                        "name": "battery_doc_publish_check",
                        "arguments": {"text": sample_doc, "expected_register": "howto"},
                    },
                }
            )
        )
        assert isinstance(resp, dict)
        assert resp["result"]["isError"] is False
        body = resp["result"]["structuredContent"]
        assert body["passed"] is True
        assert body["diataxis"]["register"] == "howto"


def test_diataxis_adr_and_prose_linter_rules() -> None:
    ref_doc = "# API Specification\n\n| Endpoint | Parameters |\n| :--- | :--- |\n| `/health` | none |\n"
    assert classify_diataxis_register(ref_doc)["register"] == "reference"

    bad_prose = "The artifact was generated \u2014 we seamlessly utilize it in order to delve deeper."
    lint = lint_technical_prose(bad_prose)
    rule_ids = {item["rule_id"] for item in lint["findings"]}
    assert lint["passed"] is False
    assert "DOC_EM_DASH" in rule_ids
    assert "STE100_PASSIVE_VOICE" in rule_ids
    assert "DOC_AI_SLOP" in rule_ids
    assert "STE100_UNAPPROVED_WORD" in rule_ids

    banner_lint = lint_technical_prose("# Title\n\n*Diataxis register: Reference.*\n\nClean text.\n")
    assert banner_lint["passed"] is False
    assert "DOC_META_BANNER" in {item["rule_id"] for item in banner_lint["findings"]}

    incomplete_adr = "# ADR-002\n\n## Context\n\nShort note.\n"
    adr_res = check_adr_rubric(incomplete_adr)
    assert adr_res["passed"] is False
    assert "decision" in adr_res["missing_sections"]

    eval_fail = evaluate_doc_publication(incomplete_adr, require_adr=True)
    assert eval_fail["passed"] is False


def test_host_assets_respect_8000_char_ceiling() -> None:
    plugin = DocPublishingBatteryPlugin()
    assets = plugin.register_host_assets()
    assert assets["pack"] == "battery-doc-publishing"
    assert "battery" not in assets
    for key in ("skills", "rules", "agents", "workflows", "hooks"):
        assert isinstance(assets[key], list)

    lines = plugin.register_factory_lines()
    assert lines[0]["line_id"] == "battery-doc-publishing-line"
    assert lines[0]["pack"] == "battery-doc-publishing"
    assert lines[0]["factory_spec"] == "factory.yaml"

    for rel in ("skills/battery-doc-publishing/SKILL.md", "rules/battery-doc-publishing.md"):
        content = (REPO_ROOT / rel).read_text(encoding="utf-8")
        assert 0 < len(content) <= 8000
