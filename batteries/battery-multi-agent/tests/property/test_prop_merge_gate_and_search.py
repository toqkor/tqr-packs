"""Hypothesis property proofs for DAG claim/merge gates, bead IDs, ledger hashing, and bounded search."""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = REPO_ROOT / "src"
CORE_SRC = REPO_ROOT.parents[2] / "tqr-core" / "src"
for _cand in (SRC_DIR, CORE_SRC):
    if _cand.is_dir() and str(_cand) not in sys.path:
        sys.path.insert(0, str(_cand))

from tqr.kernel.fast_search import bounded_fast_search  # noqa: E402

from tqr_battery_multi_agent.coord_db import (  # noqa: E402
    AgentTeamCoordinator,
    _normalize_path,
    _normalize_str_seq,
    _parse_frontmatter,
)
from tqr_battery_multi_agent.fleet_orchestrator import (  # noqa: E402
    FleetRoleArchetype,
    WorkUnitScope,
    _compute_ledger_hash,
    format_work_unit_id,
    resolve_fleet_archetype,
)

_ALLOWED_BEAD_CHARS = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._-")


@settings(max_examples=100, deadline=None, database=None)
@given(
    level=st.sampled_from([WorkUnitScope.FLEET, WorkUnitScope.WORKSPACE, "fleet", "WORKSPACE", " workspace "]),
    rig_id=st.text(max_size=16),
    slug=st.text(max_size=24),
)
def test_prop_bead_id_is_idempotent_and_charset_safe(
    level: WorkUnitScope | str, rig_id: str, slug: str
) -> None:
    try:
        bead = format_work_unit_id(level, rig_id, slug)
    except ValueError:
        return
    assert bead and set(bead).issubset(_ALLOWED_BEAD_CHARS)
    assert format_work_unit_id(level, rig_id, bead) == bead
    norm_level = level.strip().lower() if isinstance(level, str) else level.value
    if norm_level == "fleet":
        assert bead.startswith("hq-")


@settings(max_examples=40, deadline=None, database=None)
@given(level=st.text(max_size=10).filter(lambda s: s.strip().lower() not in {"fleet", "workspace"}))
def test_prop_unknown_bead_level_is_rejected(level: str) -> None:
    with pytest.raises(ValueError):
        format_work_unit_id(level, "ws", "slug")


@settings(max_examples=80, deadline=None, database=None)
@given(role=st.text(max_size=30))
def test_prop_archetype_resolution_is_total(role: str) -> None:
    resolved = resolve_fleet_archetype(role)
    assert resolved in {a.value for a in FleetRoleArchetype}
    for arch in FleetRoleArchetype:
        if arch.value in role.strip().lower():
            assert resolve_fleet_archetype(arch.value) == arch.value
            break
    else:
        assert resolved == FleetRoleArchetype.STEWARD.value


_PATHISH = st.from_regex(r"(\./){0,3}[a-z]{1,6}(/[a-z]{1,6}){0,3}/{0,2}", fullmatch=True)


@settings(max_examples=100, deadline=None, database=None)
@given(raw=_PATHISH, items=st.lists(_PATHISH, max_size=10))
def test_prop_owned_path_normalization_is_idempotent_and_deduplicating(
    raw: str, items: list[str]
) -> None:
    once = _normalize_path(raw)
    assert _normalize_path(once) == once
    assert not once.startswith("./")
    norm = _normalize_str_seq(items, normalize_paths=True)
    assert len(norm) == len(set(norm))
    assert _normalize_str_seq(norm, normalize_paths=True) == norm
    assert set(norm) == {_normalize_path(i) for i in items if _normalize_path(i)}


_FM_KEY = st.from_regex(r"[a-z][a-z_]{0,10}", fullmatch=True)
_FM_STR = st.from_regex(r"[A-Za-z][A-Za-z ]{0,18}[A-Za-z]", fullmatch=True).filter(
    lambda s: s.lower() not in {"true", "false"}
)
_FM_VAL = st.one_of(
    st.booleans(),
    st.integers(min_value=-10_000, max_value=10_000),
    _FM_STR,
    st.lists(st.from_regex(r"[a-z][a-z0-9_]{0,8}", fullmatch=True), max_size=4),
)


def _render_fm_value(val: object) -> str:
    if isinstance(val, bool):
        return "true" if val else "false"
    if isinstance(val, list):
        return "[" + ", ".join(str(x) for x in val) + "]"
    return str(val)


@settings(max_examples=80, deadline=None, database=None)
@given(
    fm=st.dictionaries(_FM_KEY, _FM_VAL, max_size=8),
    body=st.from_regex(r"[A-Za-z0-9 .\n]{0,80}", fullmatch=True),
)
def test_prop_agent_frontmatter_roundtrip(fm: dict[str, object], body: str) -> None:
    lines = ["---", *(f"{k}: {_render_fm_value(v)}" for k, v in fm.items()), "---", body]
    parsed, parsed_body = _parse_frontmatter("\r\n".join(lines))
    assert parsed == fm
    assert parsed_body == body.strip()
    no_fm, raw_body = _parse_frontmatter(body)
    if not body.strip().startswith("---"):
        assert no_fm == {}
        assert raw_body == body.replace("\r\n", "\n").strip()


@settings(max_examples=80, deadline=None, database=None)
@given(
    fields=st.tuples(st.text(max_size=12), st.text(max_size=12), st.text(max_size=12), st.text(max_size=24)),
    created_at=st.floats(min_value=0.0, max_value=4e9, allow_nan=False),
    flip=st.integers(min_value=0, max_value=4),
)
def test_prop_ledger_hash_is_deterministic_and_field_sensitive(
    fields: tuple[str, str, str, str], created_at: float, flip: int
) -> None:
    event_type, actor, subject, payload = fields
    prev = "0" * 64
    base = _compute_ledger_hash(prev, event_type, actor, subject, payload, created_at)
    assert base == _compute_ledger_hash(prev, event_type, actor, subject, payload, created_at)
    assert len(base) == 64
    mutated = [prev, event_type, actor, subject, payload]
    mutated[flip] = mutated[flip] + "\u2063x"
    m_prev, m_type, m_actor, m_subject, m_payload = mutated
    assert _compute_ledger_hash(m_prev, m_type, m_actor, m_subject, m_payload, created_at) != base


@settings(max_examples=20, deadline=None, database=None)
@given(
    n_tasks=st.integers(min_value=1, max_value=6),
    edge_mask=st.lists(st.booleans(), min_size=15, max_size=15),
    priorities=st.lists(st.integers(min_value=0, max_value=3), min_size=6, max_size=6),
)
def test_prop_dag_claim_merge_gate_respects_dependencies(
    n_tasks: int, edge_mask: list[bool], priorities: list[int]
) -> None:
    ids = [f"task_{i}" for i in range(n_tasks)]
    deps: dict[str, list[str]] = {tid: [] for tid in ids}
    bit = 0
    for i in range(n_tasks):
        for j in range(i + 1, n_tasks):
            if edge_mask[bit]:
                deps[ids[j]].append(ids[i])
            bit += 1

    with tempfile.TemporaryDirectory(prefix="tqr_prop_coord_") as tmp:
        coord = AgentTeamCoordinator(Path(tmp) / "coord.db")
        coord.create_team("team-p", "Property Team")
        coord.register_teammate("team-p", "worker")
        for idx, tid in enumerate(ids):
            coord.add_task("team-p", tid, f"T{idx}", depends_on=deps[tid], priority=priorities[idx])

        completed: list[str] = []
        for _ in range(n_tasks + 1):
            ready = coord.list_ready_tasks("team-p", member_name="worker")
            for task in ready:
                assert all(dep in completed for dep in task.depends_on)
            claimed = coord.claim_next_ready("team-p", "worker")
            if claimed is None:
                break
            assert claimed.status == "in_progress" and claimed.claimed_by == "worker"
            assert all(dep in completed for dep in claimed.depends_on)
            with pytest.raises(ValueError):
                coord.complete_task("team-p", claimed.task_id, "intruder", run_quality_gate=False)
            done = coord.complete_task("team-p", claimed.task_id, "worker", run_quality_gate=False)
            assert done.status == "completed"
            completed.append(claimed.task_id)

        assert sorted(completed) == sorted(ids)
        position = {tid: idx for idx, tid in enumerate(completed)}
        for tid, tdeps in deps.items():
            for dep in tdeps:
                assert position[dep] < position[tid]
        assert coord.get_team_status("team-p")["task_counts"]["completed"] == n_tasks


@settings(max_examples=25, deadline=None, database=None)
@given(
    needle=st.from_regex(r"[a-z]{4,9}", fullmatch=True),
    copies=st.integers(min_value=0, max_value=12),
    max_hits=st.integers(min_value=1, max_value=8),
)
def test_prop_bounded_search_never_exceeds_hit_budget(needle: str, copies: int, max_hits: int) -> None:
    with tempfile.TemporaryDirectory(prefix="tqr_prop_search_") as tmp:
        root = Path(tmp)
        for idx in range(copies):
            (root / f"doc_{idx}.md").write_text(f"line one\nfound {needle} here\n", encoding="utf-8")
        (root / "noise.md").write_text("unrelated content only\n", encoding="utf-8")
        res = bounded_fast_search(needle, root, max_hits=max_hits)
        assert isinstance(res, dict)
        hits = res.get("hits", [])
        assert isinstance(hits, list)
        assert len(hits) <= max_hits
        if copies == 0:
            assert hits == []
