"""Automated test suite for battery-quality-science (harness-pack/v1)."""

from __future__ import annotations

import asyncio
import json
import sys
import tomllib
from dataclasses import replace
from pathlib import Path
from typing import Any

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = REPO_ROOT / "src"
UMBRELLA_ROOT = REPO_ROOT.parents[2]
CORE_SRC = UMBRELLA_ROOT / "tqr-core" / "src"
SCHEMA_PATH = UMBRELLA_ROOT / "tqr-genesis" / "schemas" / "pack_manifest.schema.json"

for candidate in (SRC_DIR, CORE_SRC):
    if candidate.is_dir() and str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

from tqr.config import load_config  # noqa: E402
from tqr.mcp.server import create_mcp_server  # noqa: E402
from tqr.protocols.okf import validate_okf_document  # noqa: E402
from tqr.sdk.bridges import PackBridgeHub  # noqa: E402
from tqr.sdk.pack_manifest import load_pack_manifest  # noqa: E402
from tqr.sdk.registry import PackRegistry  # noqa: E402

from tqr_battery_quality_science.plugin import (  # noqa: E402
    BatteryQualitySciencePlugin,
    check_popperian_falsifiability,
    compute_spc_capability,
    evaluate_fmea_action_priority,
)


def test_pack_manifest_and_schema() -> None:
    manifest_path = REPO_ROOT / "pack.toml"
    info = load_pack_manifest(manifest_path)
    assert info.name == "battery-quality-science"
    assert info.tier == "battery"
    assert info.protocol == "harness-pack/v1.1"
    assert info.private_quarantined is False
    assert info.allow_public_release is True
    assert info.max_hook_chars == 8000

    if SCHEMA_PATH.is_file():
        jsonschema = pytest.importorskip("jsonschema")
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        manifest_data = tomllib.loads(manifest_path.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator(schema).validate(manifest_data)


def test_pack_registry_discovery_and_mcp_tool(tmp_path: Path) -> None:
    cfg = replace(
        load_config(config_dir=tmp_path / "config"),
        packs_search_paths=[REPO_ROOT],
        enabled_batteries=["battery-quality-science"],
    )
    registry = PackRegistry.discover(cfg)
    assert registry.load_errors == []

    hub = PackBridgeHub(registry)
    assert any(tool["name"] == "battery_quality_science_check" for tool in hub.mcp_tools())

    mcp = create_mcp_server(config=cfg, registry=registry)
    response: Any = asyncio.run(
        mcp.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 6,
                "method": "tools/call",
                "params": {
                    "name": "battery_quality_science_check",
                    "arguments": {
                        "spc": {
                            "samples": [10.0, 10.02, 9.98, 10.01, 9.99],
                            "lsl": 9.5,
                            "usl": 10.5,
                        },
                        "fmea": {"severity": 3, "occurrence": 2, "detection": 2},
                        "claim": {
                            "hypothesis": "Batch hashing speeds up audits by 25 percent.",
                            "metric": "wall-clock runtime in milliseconds",
                            "falsification_criterion": "Runtime drops by under 25 percent.",
                            "test_procedure": "Benchmark 20 paired runs on the same tree.",
                        },
                    },
                },
            }
        )
    )
    assert isinstance(response, dict)
    assert response["result"]["isError"] is False
    assert response["result"]["structuredContent"]["passed"] is True


def test_spc_fmea_and_falsifiability_edge_cases() -> None:
    zero_var = compute_spc_capability([5.0, 5.0, 5.0], lsl=4.0, usl=6.0)
    assert zero_var["zero_variance"] is True
    assert zero_var["capable"] is True

    incapable = compute_spc_capability([8.0, 12.0, 9.0, 11.5], lsl=9.5, usl=10.5)
    assert incapable["capable"] is False
    assert incapable["tier"] == "incapable"

    with pytest.raises(ValueError, match="at least 2"):
        compute_spc_capability([1.0], lsl=0.0, usl=2.0)

    high_fmea = evaluate_fmea_action_priority(severity=9, occurrence=4, detection=5)
    assert high_fmea["action_priority"] == "HIGH"
    assert high_fmea["action_priority_code"] == "H"
    assert high_fmea["requires_mitigation"] is True

    # Strict AIAG-VDA 2019: RPN=150 (S=6, O=5, D=5) is MEDIUM (no legacy RPN>=150 High override).
    rpn150_fmea = evaluate_fmea_action_priority(severity=6, occurrence=5, detection=5)
    assert rpn150_fmea["rpn"] == 150
    assert rpn150_fmea["action_priority"] == "MEDIUM"
    assert rpn150_fmea["action_priority_code"] == "M"
    assert rpn150_fmea["requires_mitigation"] is False

    low_fmea = evaluate_fmea_action_priority(severity=5, occurrence=4, detection=2)
    assert low_fmea["action_priority"] == "LOW"
    assert low_fmea["action_priority_code"] == "L"

    s5_high = evaluate_fmea_action_priority(severity=5, occurrence=8, detection=2)
    assert s5_high["action_priority"] == "HIGH"
    assert s5_high["action_priority_code"] == "H"

    s2_med = evaluate_fmea_action_priority(severity=2, occurrence=8, detection=5)
    assert s2_med["action_priority"] == "MEDIUM"
    assert s2_med["action_priority_code"] == "M"

    with pytest.raises(ValueError, match=r"1\.\.10"):
        evaluate_fmea_action_priority(severity=11, occurrence=2, detection=2)

    unfalsifiable = check_popperian_falsifiability(
        {"hypothesis": "This method always works without error."}
    )
    assert unfalsifiable["falsifiable"] is False
    rule_ids = {item["rule_id"] for item in unfalsifiable["violations"]}
    assert "SCI-R001_UNFALSIFIABLE_PHRASE" in rule_ids
    assert "SCI-R001_MISSING_FALSIFICATION_CRITERION" in rule_ids


def test_host_assets_budget_and_okf_frontmatter() -> None:
    plugin = BatteryQualitySciencePlugin()
    assets = plugin.register_host_assets()
    assert assets["pack"] == "battery-quality-science"
    assert "battery" not in assets
    for key in ("skills", "rules", "agents", "workflows", "hooks"):
        assert isinstance(assets[key], list)
    for rel in [*assets["skills"], *assets["rules"]]:
        asset_path = REPO_ROOT / rel
        assert asset_path.is_file()
        assert len(asset_path.read_text(encoding="utf-8")) <= 8000

    lines = plugin.register_factory_lines()
    assert lines[0]["line_id"] == "battery-quality-science-line"
    assert lines[0]["pack"] == "battery-quality-science"
    assert lines[0]["factory_spec"] == "factory.yaml"

    for doc_rel in (
        "SKILL.md",
        "skills/battery-quality-science/SKILL.md",
        "rules/battery-quality-science.md",
        "ccm/README.md",
    ):
        parsed = validate_okf_document((REPO_ROOT / doc_rel).read_text(encoding="utf-8"))
        assert parsed.valid is True, f"{doc_rel}: {parsed.errors}"
        assert parsed.frontmatter.get("verified") == []
        assert parsed.frontmatter.get("status") != "stable"

    rule_fm = validate_okf_document(
        (REPO_ROOT / "rules/battery-quality-science.md").read_text(encoding="utf-8")
    ).frontmatter
    assert rule_fm.get("trigger") == "model_decision"
    assert isinstance(rule_fm.get("globs"), str) and len(rule_fm["globs"].strip()) >= 1
    assert bool(rule_fm.get("description"))


def test_stair_crag_runtime_control_and_surfaces(tmp_path: Path) -> None:
    from tqr_battery_quality_science.runtime_control import (
        ExecutionTraceEvaluator,
        ExecutionTraceLog,
        FailureFingerprintTracker,
        PIVStageController,
        validate_piv_plan_markdown,
    )
    from tqr_battery_quality_science.stair_crag import (
        GuardedRAGPipeline,
        RAGTrapBenchmark,
        SectionPrefixTrie,
        STAIRToCIndex,
    )

    trie = SectionPrefixTrie()
    trie.insert("Intro")
    assert trie.is_valid_section("Intro") is True
    assert trie.constrain_candidates(["Intro", "Phantom"]) == ["Intro"]

    idx = STAIRToCIndex.from_markdown("# Auth\nTokens use HMAC.\n# Storage\nFiles use SHA256.\n")
    res = idx.retrieve_sections("Auth HMAC")
    assert res["phantom_rate"] == 0.0
    assert res["results"][0]["doc_id"] == "Auth"

    rag = GuardedRAGPipeline()
    ans = rag.answer_query("Auth HMAC tokens", {"Auth": "Auth tokens use HMAC signatures."})
    assert ans["gate"]["verdict"] == "CORRECT"
    assert ans["guardian"]["passed"] is True

    bench = RAGTrapBenchmark().evaluate(
        [
            {"is_trap": False, "abstained": False, "correct": True, "misgrounded_citation": False},
            {"is_trap": True, "abstained": True, "correct": True, "misgrounded_citation": False},
        ]
    )
    assert bench["passed"] is True

    tracker = FailureFingerprintTracker(max_consecutive=2)
    assert tracker.record_failure("test::err") == "retry"
    assert tracker.record_failure("test::err") == "stop_repeated_failure"

    piv = PIVStageController(tmp_path / "piv.json", task_id="demo")
    piv.advance("plan", branch="main", head_sha="abc123")
    piv.advance("implement")
    piv.advance("validate")
    piv.advance("complete", validation_passed=True)
    assert "QLOOM/2.0" in piv.export_qloom()
    assert validate_piv_plan_markdown("## Scope\nx\n## Constraints\ny\n## Acceptance Criteria\nz\n")["valid"] is True

    cmp = ExecutionTraceEvaluator.compare_harness_runs(
        [ExecutionTraceLog(task_id="1", completed=False, repeated_failures=2, tokens=100)],
        [ExecutionTraceLog(task_id="1", completed=True, repeated_failures=0, tokens=80)],
    )
    assert cmp["improved"] is True

    cfg = replace(
        load_config(config_dir=tmp_path / "config"),
        packs_search_paths=[REPO_ROOT],
        enabled_batteries=["battery-quality-science"],
    )
    registry = PackRegistry.discover(cfg)
    mcp = create_mcp_server(config=cfg, registry=registry)
    assert "qual_stair_runtime" in mcp.tool_names()
    resp: Any = asyncio.run(
        mcp.handle_jsonrpc(
            {
                "jsonrpc": "2.0",
                "id": 99,
                "method": "tools/call",
                "params": {
                    "name": "qual_stair_runtime",
                    "arguments": {
                        "action": "piv",
                        "plan_markdown": "## Scope\na\n## Constraints\nb\n## Acceptance Criteria\nc\n",
                    },
                },
            }
        )
    )
    assert resp["result"]["structuredContent"]["valid"] is True
