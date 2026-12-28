from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

_SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(_SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(_SCRIPT_DIR))

import initiate_forge_release as ifc  # noqa: E402


@pytest.mark.parametrize(
    ("pkg", "expected_slug", "expected_mode", "expected_local_only", "expected_tail"),
    [
        (
            "public-pack",
            "public-pack",
            "roadmap_conveyor",
            False,
            ["rostra-debate", "eloquence-plain-language-ia", "public-pack"],
        ),
        (
            "public_module",
            "public-pack",
            "roadmap_conveyor",
            False,
            ["rostra-debate", "eloquence-plain-language-ia", "wf-oss-release"],
        ),
        (
            "quipu",
            "quipu",
            "ad_hoc_synthesized",
            False,
            ["rostra-debate", "eloquence-plain-language-ia", "wf-oss-release"],
        ),
        (
            "qloom",
            "qloom",
            "ad_hoc_synthesized",
            False,
            ["rostra-debate", "eloquence-plain-language-ia", "wf-oss-release"],
        ),
        (
            "rostra",
            "rostra",
            "ad_hoc_synthesized",
            False,
            ["rostra-debate", "eloquence-plain-language-ia", "wf-oss-release"],
        ),
        (
            "tqr-engine",
            "tqr-engine",
            "ad_hoc_synthesized",
            True,
            ["rostra-debate", "eloquence-plain-language-ia", "wf-harness-governance"],
        ),
    ],
)
def test_plan_resolves_all_six_targets(
    pkg: str,
    expected_slug: str,
    expected_mode: str,
    expected_local_only: bool,
    expected_tail: list[str],
) -> None:
    plan = ifc.build_release_plan(pkg)
    assert plan["slug"] == expected_slug
    assert plan["roadmap_mode"] == expected_mode
    assert plan["local_only"] is expected_local_only
    assert plan["target_version"].startswith("v")
    assert plan["rc_version"] == f"{plan['target_version']}rc1"
    assert plan["skill_chain"][0] == "forge-release-conveyor"
    assert plan["skill_chain"][-3:] == expected_tail
    assert "eloquence-plain-language-ia" in plan["skill_chain"][-2:]
    assert plan["fsm_states"][0] == "IDLE"
    assert plan["fsm_states"][-1] == "PUBLISHED_AND_SYNCED"


def test_roadmap_modes_resolve_exact_next_weeks() -> None:
    mj = ifc.build_release_plan("public-pack")
    assert mj["week"] == "2027-W01"
    assert mj["target_version"] == "v1.12.1"

    mg = ifc.build_release_plan("public_module")
    assert mg["week"] == "2026-W53"
    assert mg["target_version"] == "v1.12.1"


def public_module() -> None:
    with pytest.raises(PermissionError, match=r"QUARANTINED_BLOCKED|quarantine|CISO"):
        ifc.build_release_plan("public_module")

    rc = ifc.main(["plan", "--package", "public_module", "--json"])
    assert rc == 2


def test_init_ad_hoc_synthesizes_10_law_packets(tmp_path: Path) -> None:
    emit_dir = tmp_path / "quipu-release"
    result = ifc.init_release(
        package="quipu",
        emit_dir=emit_dir,
        dry_run=False,
        submit_forge=False,
    )
    assert result["roadmap_mode"] == "ad_hoc_synthesized"
    packet_json = emit_dir / "packet.json"
    packet_quipu = emit_dir / "packet.quipu"
    packet_qloom = emit_dir / "packet.qloom"
    spec_md = emit_dir / "spec.md"
    plan_md = emit_dir / "plan.md"

    for path in (packet_json, packet_quipu, packet_qloom, spec_md, plan_md):
        assert path.is_file(), f"Missing {path}"

    payload = json.loads(packet_json.read_text(encoding="utf-8"))
    assert payload["slug"] == "quipu"
    assert payload["rc_version"] == f"{payload['target_version']}rc1"

    from tqr import verify_qloom, verify_quipu

    q_res = verify_quipu(packet_quipu.read_text(encoding="utf-8"))
    assert q_res.get("valid"), q_res
    ql_res = verify_qloom(packet_qloom.read_text(encoding="utf-8"))
    assert ql_res.get("valid"), ql_res

    spec_text = spec_md.read_text(encoding="utf-8")
    assert "WHEN" in spec_text and "shall" in spec_text
    plan_text = plan_md.read_text(encoding="utf-8")
    assert "WAITING_HUMAN" in plan_text
    assert "IDLE" in plan_text and "PUBLISHED_AND_SYNCED" in plan_text


def test_submit_forge_isolated_persistence(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    forge_db_path = tmp_path / "forge.sqlite3"
    wo_path = tmp_path / "work_orders.sqlite3"
    monkeypatch.setenv("TQR_FORGE_DB", str(forge_db_path))
    monkeypatch.setenv("TQR_FACTORY_WORK_ORDERS_PATH", str(wo_path))

    emit_dir = tmp_path / "quipu-submit"
    result = ifc.init_release(
        package="quipu",
        emit_dir=emit_dir,
        dry_run=False,
        submit_forge=True,
    )
    assert result["forge_submission"]["submitted"] is True
    assert result["forge_submission"]["work_order"]["repo_slug"] == "quipu"
    assert result["forge_submission"]["work_order"]["kind"] == "oss_release"
    assert result["forge_submission"]["issue"]["id"]
    assert result["forge_submission"]["kanban_card"]["id"]

    from tqr.forge.db import ForgeDatabase

    db = ForgeDatabase(db_path=forge_db_path)
    cards = db.list_kanban_cards(repo_slug="quipu")
    assert any(c["id"] == result["forge_submission"]["kanban_card"]["id"] for c in cards)
