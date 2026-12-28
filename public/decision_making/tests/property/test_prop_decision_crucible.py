"""Hypothesis property proofs for Dung grounded semantics, TOPSIS/VIKOR, door typing, and the Decision Crucible."""

from __future__ import annotations

import math
import random
import sys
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

from tqr_domain_decision_making import (  # noqa: E402
    classify_door_reversibility,
    run_decision_crucible,
    score_mcda_topsis_vikor,
    solve_dung_grounded,
    validate_pdd_rationale,
)

_ARG_NAMES = [f"a{i}" for i in range(8)]


@st.composite
def _argument_frameworks(draw: st.DrawFn) -> tuple[list[str], list[list[str]]]:
    n = draw(st.integers(min_value=1, max_value=8))
    args = _ARG_NAMES[:n]
    pairs = draw(st.lists(st.tuples(st.sampled_from(args), st.sampled_from(args)), max_size=16))
    return list(args), [[a, b] for a, b in pairs]


@settings(max_examples=120, deadline=None, database=None)
@given(af=_argument_frameworks(), perm_seed=st.integers(min_value=0, max_value=10_000))
def test_prop_dung_grounded_extension_laws(
    af: tuple[list[str], list[list[str]]], perm_seed: int
) -> None:
    args, attacks = af
    res = solve_dung_grounded(args, attacks)
    accepted, rejected, undecided = set(res["accepted"]), set(res["rejected"]), set(res["undecided"])
    assert accepted | rejected | undecided == set(args)
    assert not (accepted & rejected) and not (accepted & undecided) and not (rejected & undecided)
    assert res["conflict_free"] is True
    attackers: dict[str, set[str]] = {a: set() for a in args}
    for src, dst in attacks:
        attackers[dst].add(src)
    for arg in args:
        if not attackers[arg]:
            assert arg in accepted
    for arg in accepted:
        assert attackers[arg].issubset(rejected)
    for arg in rejected:
        assert attackers[arg] & accepted

    rng = random.Random(perm_seed)
    shuffled_args = list(args)
    shuffled_attacks = [list(p) for p in attacks]
    rng.shuffle(shuffled_args)
    rng.shuffle(shuffled_attacks)
    again = solve_dung_grounded(shuffled_args, shuffled_attacks)
    assert again["receipt_sha256"] == res["receipt_sha256"]


@settings(max_examples=40, deadline=None, database=None)
@given(bad=st.sampled_from(["", "   "]), ghost=st.from_regex(r"z[0-9]{1,3}", fullmatch=True))
def test_prop_dung_rejects_malformed_frameworks(bad: str, ghost: str) -> None:
    with pytest.raises(ValueError):
        solve_dung_grounded([bad], [])
    with pytest.raises(ValueError):
        solve_dung_grounded([], [])
    with pytest.raises(ValueError):
        solve_dung_grounded(["a0"], [["a0", ghost]])
    with pytest.raises(ValueError):
        solve_dung_grounded(["a0"], [["a0"]])


_CELL = st.floats(min_value=0.1, max_value=1000.0, allow_nan=False, allow_infinity=False)


@st.composite
def _mcda_problems(
    draw: st.DrawFn,
) -> tuple[list[str], list[dict[str, object]], list[list[float]]]:
    n_alt = draw(st.integers(min_value=1, max_value=5))
    n_crit = draw(st.integers(min_value=1, max_value=4))
    alts = [f"alt_{i}" for i in range(n_alt)]
    crits: list[dict[str, object]] = [
        {
            "name": f"c{j}",
            "weight": draw(st.floats(min_value=0.05, max_value=10.0, allow_nan=False)),
            "direction": draw(st.sampled_from(["benefit", "cost"])),
        }
        for j in range(n_crit)
    ]
    matrix = [[draw(_CELL) for _ in range(n_crit)] for _ in range(n_alt)]
    return alts, crits, matrix


@settings(max_examples=100, deadline=None, database=None)
@given(
    prob=_mcda_problems(),
    v=st.floats(min_value=0.0, max_value=1.0, allow_nan=False),
    scale=st.floats(min_value=0.5, max_value=20.0, allow_nan=False),
)
def test_prop_mcda_bounds_permutation_and_scale_invariance(
    prob: tuple[list[str], list[dict[str, object]], list[list[float]]], v: float, scale: float
) -> None:
    alts, crits, matrix = prob
    res = score_mcda_topsis_vikor(alts, crits, matrix, v=v)
    rankings = res["rankings"]
    assert sorted(r["alternative"] for r in rankings) == sorted(alts)
    assert sorted(r["topsis_rank"] for r in rankings) == list(range(1, len(alts) + 1))
    assert sorted(r["vikor_rank"] for r in rankings) == list(range(1, len(alts) + 1))
    assert math.isclose(sum(res["normalized_weights"].values()), 1.0, abs_tol=1e-5)
    for r in rankings:
        assert 0.0 <= r["topsis_closeness"] <= 1.0
        assert -1e-9 <= r["vikor_q"] <= 1.0 + 1e-9
    assert res["recommended_alternative"] == rankings[0]["alternative"]

    scaled = [[cell * scale if col == 0 else cell for col, cell in enumerate(row)] for row in matrix]
    res_scaled = score_mcda_topsis_vikor(alts, crits, scaled, v=v)
    base_close = {r["alternative"]: r["topsis_closeness"] for r in rankings}
    base_q = {r["alternative"]: r["vikor_q"] for r in rankings}
    for r in res_scaled["rankings"]:
        assert math.isclose(r["topsis_closeness"], base_close[r["alternative"]], abs_tol=1e-4)
        assert math.isclose(r["vikor_q"], base_q[r["alternative"]], abs_tol=1e-4)


@settings(max_examples=40, deadline=None, database=None)
@given(
    v=st.one_of(st.floats(max_value=-0.001, allow_nan=False), st.floats(min_value=1.001, allow_nan=False)),
    bad_weight=st.sampled_from([0.0, -1.0, float("inf"), float("nan")]),
)
def test_prop_mcda_rejects_invalid_inputs(v: float, bad_weight: float) -> None:
    crit = [{"name": "c0", "weight": 1.0}]
    with pytest.raises(ValueError):
        score_mcda_topsis_vikor(["x"], crit, [[1.0]], v=v)
    with pytest.raises(ValueError):
        score_mcda_topsis_vikor(["x"], [{"name": "c0", "weight": bad_weight}], [[1.0]])
    with pytest.raises(ValueError):
        score_mcda_topsis_vikor(["x", "x"], crit, [[1.0], [2.0]])
    with pytest.raises(ValueError):
        score_mcda_topsis_vikor(["x"], crit, [[1.0, 2.0]])
    with pytest.raises(ValueError):
        score_mcda_topsis_vikor(["x"], [{"name": "c0", "direction": "sideways"}], [[1.0]])


@settings(max_examples=120, deadline=None, database=None)
@given(
    reversible=st.booleans(),
    hours=st.floats(min_value=0.0, max_value=200.0, allow_nan=False),
    radius=st.sampled_from(["local", "service", "organization", "public"]),
    external=st.booleans(),
    compliance=st.booleans(),
)
def test_prop_door_classification_is_conservative(
    reversible: bool, hours: float, radius: str, external: bool, compliance: bool
) -> None:
    res = classify_door_reversibility(
        "migrate primary store",
        reversible=reversible,
        rollback_hours=hours,
        blast_radius=radius,
        affects_external_state=external,
        compliance_impact=compliance,
    )
    assert 0.0 <= res["risk_score"] <= 100.0
    assert res["requires_human_approval"] is (res["door_type"] == "ONE_WAY_DOOR")
    if (not reversible) or radius == "public" or external or compliance or hours > 24.0:
        assert res["door_type"] == "ONE_WAY_DOOR"
    if res["risk_score"] >= 50.0:
        assert res["door_type"] == "ONE_WAY_DOOR"
    if res["door_type"] == "TWO_WAY_DOOR":
        hardened = classify_door_reversibility(
            "migrate primary store",
            reversible=False,
            rollback_hours=hours,
            blast_radius=radius,
        )
        assert hardened["door_type"] == "ONE_WAY_DOOR"
        assert hardened["risk_score"] >= res["risk_score"]


@settings(max_examples=80, deadline=None, database=None)
@given(
    ruin=st.floats(min_value=0.0, max_value=1.0, allow_nan=False),
    tolerable=st.floats(min_value=0.0, max_value=1.0, allow_nan=False),
    reversible=st.booleans(),
    radius=st.sampled_from(["local", "service", "organization", "public"]),
)
def test_prop_decision_crucible_verdict_lattice(
    ruin: float, tolerable: float, reversible: bool, radius: str
) -> None:
    res = run_decision_crucible(
        "adopt new scheduler",
        reversible=reversible,
        blast_radius=radius,
        ruin_probability=ruin,
        max_tolerable_ruin=tolerable,
    )
    if ruin > tolerable:
        assert res["verdict"] == "VETOED_ZERO_RUIN" and res["zero_ruin_passed"] is False
    elif res["door"]["door_type"] == "ONE_WAY_DOOR":
        assert res["verdict"] == "WAITING_HUMAN"
    else:
        assert res["verdict"] == "PROCEED_TWO_WAY"
    assert res["receipt_sha256"] == run_decision_crucible(
        "adopt new scheduler",
        reversible=reversible,
        blast_radius=radius,
        ruin_probability=ruin,
        max_tolerable_ruin=tolerable,
    )["receipt_sha256"]


@settings(max_examples=80, deadline=None, database=None)
@given(
    layers=st.lists(st.sampled_from(["L1", "l2", " L3 ", "L4", "L5", "L6"]), max_size=7),
    kill=st.booleans(),
    door=st.sampled_from(["two_way_door", "ONE_WAY_DOOR"]),
)
def test_prop_pdd_rationale_requires_all_five_layers(
    layers: list[str], kill: bool, door: str
) -> None:
    res = validate_pdd_rationale("ship feature", door_type=door, layers=layers, has_kill_criteria=kill)
    present = {layer.strip().upper() for layer in layers}
    missing = [layer for layer in ("L1", "L2", "L3", "L4", "L5") if layer not in present]
    assert res["missing_layers"] == missing
    assert res["passed"] is (not missing and kill)
    assert res["requires_human_approval"] is (door.upper() == "ONE_WAY_DOOR")
