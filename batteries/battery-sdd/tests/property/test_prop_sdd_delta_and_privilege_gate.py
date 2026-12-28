"""Hypothesis property proofs for Spec-DAG waves, DONE.md contracts, Proof-Before-Diff, and risk gates."""

from __future__ import annotations

import sys
from pathlib import Path

from hypothesis import given, settings
from hypothesis import strategies as st

REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = REPO_ROOT / "src"
CORE_SRC = REPO_ROOT.parents[2] / "tqr-core" / "src"
for _cand in (SRC_DIR, CORE_SRC):
    if _cand.is_dir() and str(_cand) not in sys.path:
        sys.path.insert(0, str(_cand))

from tqr_battery_sdd.evidence_review import (  # noqa: E402
    BugHuntCandidate,
    CheckEvidenceReceipt,
    DoneCheckItem,
    DoneContract,
    ProofBeforeDiffGate,
    SevenLayerReviewGate,
    Step5ReviewRatchet,
    classify_change_risk,
    evaluate_two_axis_review,
    normalize_handle_list,
    resolve_review_threads,
    vote_bug_hunt_findings,
)
from tqr_battery_sdd.spec_dag import SpecDAGWavePlanner, SpecTicket  # noqa: E402

_RES_POOL = ("src/a.py", "src/b.py", "src/c.py", "docs/spec.md", "tests/test_a.py")


@settings(max_examples=80, deadline=None, database=None)
@given(
    n=st.integers(min_value=1, max_value=8),
    edge_mask=st.lists(st.booleans(), min_size=28, max_size=28),
    reads=st.lists(st.lists(st.sampled_from(_RES_POOL), max_size=2), min_size=8, max_size=8),
    writes=st.lists(st.lists(st.sampled_from(_RES_POOL), max_size=2), min_size=8, max_size=8),
)
def test_prop_spec_dag_waves_are_topological_and_bernstein_disjoint(
    n: int,
    edge_mask: list[bool],
    reads: list[list[str]],
    writes: list[list[str]],
) -> None:
    ids = [f"T{i}" for i in range(n)]
    blockers: dict[str, list[str]] = {tid: [] for tid in ids}
    bit = 0
    for i in range(n):
        for j in range(i + 1, n):
            if edge_mask[bit]:
                blockers[ids[j]].append(ids[i])
            bit += 1
    tickets = [
        SpecTicket(
            id=tid,
            title=f"Ticket {tid}",
            blocked_by=tuple(blockers[tid]),
            reads=tuple(reads[idx]),
            writes=tuple(writes[idx]),
        )
        for idx, tid in enumerate(ids)
    ]
    plan = SpecDAGWavePlanner.plan_waves(list(reversed(tickets)))
    assert plan["valid"] is True
    order = plan["integration_order"]
    assert sorted(order) == sorted(ids)
    wave_of = {tid: w_idx for w_idx, wave in enumerate(plan["waves"]) for tid in wave}
    for tid, deps in blockers.items():
        for dep in deps:
            assert wave_of[dep] < wave_of[tid]
    by_id = {t.id: t for t in tickets}
    for wave in plan["waves"]:
        for a_idx, a_id in enumerate(wave):
            a = by_id[a_id]
            for b_id in wave[a_idx + 1 :]:
                b = by_id[b_id]
                assert not (set(a.writes) & set(b.writes))
                assert not (set(a.writes) & set(b.reads))
                assert not (set(a.reads) & set(b.writes))
    assert set(plan["worktree_branches"]) == set(ids)


@settings(max_examples=40, deadline=None, database=None)
@given(cycle_len=st.integers(min_value=1, max_value=6))
def test_prop_spec_dag_rejects_cycles_and_dangling_blockers(cycle_len: int) -> None:
    ring = [
        SpecTicket(id=f"C{i}", title="c", blocked_by=(f"C{(i + 1) % cycle_len}",))
        for i in range(cycle_len)
    ]
    cyc = SpecDAGWavePlanner.plan_waves(ring)
    assert cyc["valid"] is False and cyc["waves"] == []
    dangling = SpecDAGWavePlanner.plan_waves([SpecTicket(id="A", title="a", blocked_by=("GHOST",))])
    assert dangling["valid"] is False and "GHOST" in dangling["error"]


_TITLE = st.from_regex(r"DONE: [A-Za-z][A-Za-z0-9 ]{0,24}[A-Za-z0-9]", fullmatch=True)
_DESC = st.from_regex(r"[A-Za-z][A-Za-z0-9 ,]{0,40}[A-Za-z0-9]", fullmatch=True)
_SCOPE = st.from_regex(r"[a-z][a-z0-9/_.-]{0,24}", fullmatch=True)


@settings(max_examples=80, deadline=None, database=None)
@given(
    title=_TITLE,
    descs=st.lists(_DESC, max_size=6),
    scope=st.one_of(st.just(""), _SCOPE),
    bom=st.booleans(),
)
def test_prop_done_contract_markdown_roundtrip_and_structure(
    title: str, descs: list[str], scope: str, bom: bool
) -> None:
    contract = DoneContract(
        title=title,
        checks=tuple(DoneCheckItem(check_id=i + 1, description=d) for i, d in enumerate(descs)),
        scope=scope,
    )
    md = contract.to_markdown()
    parsed = DoneContract.from_markdown(("\ufeff" if bom else "") + md)
    assert parsed.title == title
    assert parsed.scope == scope
    assert [(c.check_id, c.description) for c in parsed.checks] == [
        (i + 1, d) for i, d in enumerate(descs)
    ]
    assert DoneContract.from_markdown(parsed.to_markdown()) == parsed
    report = parsed.validate_structure()
    has_base = any(c.is_baseline_check for c in parsed.checks)
    assert report["valid"] is (bool(descs) and has_base and bool(scope))


_EXCERPTS = st.sampled_from(["", "LGTM", "done.", "works", "3 passed in 0.12s", "exit=0 ok: 42 files"])


@settings(max_examples=80, deadline=None, database=None)
@given(
    is_test=st.lists(st.booleans(), min_size=1, max_size=5),
    present=st.lists(st.booleans(), min_size=5, max_size=5),
    commands=st.lists(st.sampled_from(["", "pytest -q", "ruff check ."]), min_size=5, max_size=5),
    exit_codes=st.lists(st.sampled_from([0, 0, 1, 2]), min_size=5, max_size=5),
    excerpts=st.lists(_EXCERPTS, min_size=5, max_size=5),
    ran=st.lists(st.sampled_from([None, 0, 3]), min_size=5, max_size=5),
)
def test_prop_proof_before_diff_gate_matches_evidence_model(
    is_test: list[bool],
    present: list[bool],
    commands: list[str],
    exit_codes: list[int],
    excerpts: list[str],
    ran: list[int | None],
) -> None:
    checks = tuple(
        DoneCheckItem(check_id=i + 1, description=f"check {i}", is_test_check=t)
        for i, t in enumerate(is_test)
    )
    contract = DoneContract(title="DONE", checks=checks, scope="src")
    prose = {"", "lgtm", "done.", "works"}
    receipts: list[CheckEvidenceReceipt] = []
    expected_ok: list[int] = []
    for idx, item in enumerate(checks):
        if not present[idx]:
            continue
        receipts.append(
            CheckEvidenceReceipt(
                check_id=item.check_id,
                command=commands[idx],
                exit_code=exit_codes[idx],
                output_excerpt=excerpts[idx],
                test_files_ran=ran[idx],
            )
        )
        ran_count = ran[idx]
        ok = (
            bool(commands[idx].strip())
            and excerpts[idx].lower() not in prose
            and exit_codes[idx] == 0
            and (not item.is_test_check or (ran_count is not None and ran_count > 0))
        )
        if ok:
            expected_ok.append(item.check_id)
    res = ProofBeforeDiffGate.verify(contract, receipts)
    assert res["verified_ids"] == expected_ok
    assert res["passed"] is (len(expected_ok) == len(checks))
    assert len(res["failures"]) == len(checks) - len(expected_ok)


_FILES = st.lists(
    st.sampled_from(
        ["src/app.py", "README.md", "src/auth/login.py", "db/store.py", "config/settings.json", "lib/util.py"]
    ),
    max_size=6,
)


@settings(max_examples=100, deadline=None, database=None)
@given(
    files=_FILES,
    behind_flag=st.booleans(),
    money=st.booleans(),
    writer=st.booleans(),
)
def test_prop_change_risk_privilege_gate_is_monotone(
    files: list[str], behind_flag: bool, money: bool, writer: bool
) -> None:
    rank = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}
    humans = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}
    res = classify_change_risk(
        files, behind_flag=behind_flag, touches_money_or_auth=money, touches_data_writer=writer
    )
    assert res["agent_approvals_counted_as_human"] == 0
    assert res["required_human_approvals"] == humans[res["tier"]]
    if money:
        assert res["tier"] == "HIGH"
    escalated = classify_change_risk(
        [*files, "src/security/keys.py"], behind_flag=behind_flag, touches_data_writer=writer
    )
    assert escalated["tier"] == "HIGH"
    with_writer = classify_change_risk(files, behind_flag=behind_flag, touches_money_or_auth=money, touches_data_writer=True)
    assert rank[with_writer["tier"]] >= rank[res["tier"]]


@settings(max_examples=60, deadline=None, database=None)
@given(
    std=st.lists(st.fixed_dictionaries({"rule": st.text(max_size=6)}), max_size=3),
    spec=st.lists(st.fixed_dictionaries({"req": st.text(max_size=6)}), max_size=3),
)
def test_prop_two_axis_review_never_masks_an_axis(
    std: list[dict[str, str]], spec: list[dict[str, str]]
) -> None:
    rep = evaluate_two_axis_review(std, spec)
    assert rep.standards_passed is (not std)
    assert rep.spec_passed is (not spec)
    assert rep.overall_passed is (not std and not spec)
    assert list(rep.standards_findings) == std and list(rep.spec_findings) == spec


@settings(max_examples=60, deadline=None, database=None)
@given(layers=st.lists(st.booleans(), min_size=7, max_size=7), voted=st.integers(min_value=0, max_value=3))
def test_prop_seven_layer_gate_requires_every_layer(layers: list[bool], voted: int) -> None:
    res = SevenLayerReviewGate.evaluate(
        proof_passed=layers[0],
        fresh_diff_reviewed=layers[1],
        voted_bugs_count=voted,
        threads_resolved=layers[2],
        security_and_ci_green=layers[3],
        required_humans=1,
        actual_humans=1 if layers[4] else 0,
        gradual_release_ready=layers[5],
        fast_rollback_ready=layers[6],
    )
    l3 = voted == 0 or layers[2]
    expected = [layers[0], layers[1], l3, layers[3], layers[4], layers[5], layers[6]]
    assert res["layers_passed"] == sum(expected)
    assert res["merge_ready"] is all(expected)


@settings(max_examples=60, deadline=None, database=None)
@given(
    votes=st.lists(st.integers(min_value=0, max_value=5), max_size=8),
    min_votes=st.integers(min_value=1, max_value=4),
    threads=st.lists(
        st.fixed_dictionaries(
            {
                "status": st.sampled_from(["open", "fixed", "resolved_with_reason", "wontfix"]),
                "reason": st.sampled_from(["", "  ", "duplicate of #3"]),
            }
        ),
        max_size=6,
    ),
)
def test_prop_bug_vote_filter_and_thread_resolution(
    votes: list[int], min_votes: int, threads: list[dict[str, str]]
) -> None:
    cands = [BugHuntCandidate(finding_id=f"B{i}", summary="s", votes=v) for i, v in enumerate(votes)]
    kept = vote_bug_hunt_findings(cands, min_votes=min_votes)
    assert kept == [c for c in cands if c.votes >= min_votes]
    res = resolve_review_threads(threads)
    unresolved = [
        f"thread_{i}"
        for i, t in enumerate(threads)
        if not (t["status"] == "fixed" or (t["status"] == "resolved_with_reason" and t["reason"].strip()))
    ]
    assert res["unresolved_ids"] == unresolved
    assert res["all_resolved"] is (not unresolved)


@settings(max_examples=60, deadline=None, database=None)
@given(
    handles=st.lists(st.from_regex(r"@?[A-Za-z][A-Za-z0-9_-]{0,12}", fullmatch=True), max_size=8),
    comments=st.lists(st.from_regex(r"# [a-z ]{0,10}", fullmatch=True), max_size=3),
    max_rounds=st.integers(min_value=-1, max_value=5),
    round_num=st.integers(min_value=1, max_value=6),
    findings=st.lists(st.text(max_size=8), max_size=3),
)
def test_prop_handle_normalization_and_review_ratchet(
    handles: list[str],
    comments: list[str],
    max_rounds: int,
    round_num: int,
    findings: list[str],
) -> None:
    raw = "\ufeff" + "\n".join([*comments, *handles, "   "])
    norm = normalize_handle_list(raw)
    assert norm == [h.lstrip("@").lower() for h in handles]
    assert normalize_handle_list("\n".join(norm)) == norm

    ratchet = Step5ReviewRatchet(max_rounds=max_rounds)
    out = ratchet.record_round(round_num, findings)
    at_cap = round_num >= max(1, max_rounds) and len(findings) > 0
    assert out["action"] == ("rethink_approach" if at_cap else "continue")
    promoted = Step5ReviewRatchet.promote_finding_to_done_check(9, "Escaped null deref.")
    parsed = DoneContract.from_markdown(promoted)
    assert parsed.checks[0].check_id == 9 and parsed.checks[0].is_test_check is True
