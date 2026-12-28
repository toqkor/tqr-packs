"""Hypothesis property proofs for runtime harness control, PIV stage gating, and QLOOM weaves."""

from __future__ import annotations

import json
import sys
import tempfile
from datetime import datetime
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

from tqr.protocols import qloom  # noqa: E402

from tqr_battery_quality_science.runtime_control import (  # noqa: E402
    SANDBOX_TIER_HARDWARE_MICROVM,
    SANDBOX_TIER_SOFTWARE_KERNEL,
    ExecutionTraceEvaluator,
    ExecutionTraceLog,
    FailureFingerprintTracker,
    PIVStageController,
    ResumableTaskState,
    SelfRecoveryCircuitBreaker,
    normalize_failure_fingerprint,
    scrub_credentials_env,
    select_sandbox_tier,
    verify_resume_against_repo,
)
from tqr_battery_quality_science.stair_crag import SectionPrefixTrie  # noqa: E402

_PIV_ORDER: tuple[str, ...] = ("plan", "implement", "validate", "complete")
_SAFE_SEG = st.from_regex(r"[a-z0-9_]{1,12}", fullmatch=True)
_CHECK_ID = st.from_regex(r"[a-z][a-z0-9_-]{0,15}", fullmatch=True)


@settings(max_examples=80, deadline=None, database=None)
@given(
    check_id=_CHECK_ID,
    message=st.from_regex(r"[A-Za-z][A-Za-z ]{0,40}", fullmatch=True),
    ts_a=st.datetimes(min_value=datetime(1970, 1, 1), max_value=datetime(2999, 12, 31)),
    ts_b=st.datetimes(min_value=datetime(1970, 1, 1), max_value=datetime(2999, 12, 31)),
    tmp_a=_SAFE_SEG,
    tmp_b=_SAFE_SEG,
    line_a=st.integers(min_value=1, max_value=99_999),
    line_b=st.integers(min_value=1, max_value=99_999),
    hex_a=st.integers(min_value=0, max_value=2**48),
    hex_b=st.integers(min_value=0, max_value=2**48),
)
def test_prop_failure_fingerprint_is_invariant_to_ephemeral_noise(
    check_id: str,
    message: str,
    ts_a: datetime,
    ts_b: datetime,
    tmp_a: str,
    tmp_b: str,
    line_a: int,
    line_b: int,
    hex_a: int,
    hex_b: int,
) -> None:
    def _render(ts: datetime, tmp: str, line: int, addr: int) -> str:
        stamp = ts.strftime("%Y-%m-%dT%H:%M:%S") + "Z"
        return f"{stamp} {message} at /tmp/{tmp}/mod.py:{line} obj=0x{addr:x}"

    fp_a = normalize_failure_fingerprint(check_id, _render(ts_a, tmp_a, line_a, hex_a))
    fp_b = normalize_failure_fingerprint(check_id, _render(ts_b, tmp_b, line_b, hex_b))
    assert fp_a == fp_b
    assert fp_a.startswith(f"{check_id}::")
    assert len(fp_a) <= len(check_id) + 2 + 180
    assert "/tmp/" not in fp_a


@settings(max_examples=80, deadline=None, database=None)
@given(
    max_consecutive=st.integers(min_value=-2, max_value=8),
    max_attempts=st.integers(min_value=-2, max_value=8),
)
def test_prop_tracker_stops_identical_failures_at_min_bound(
    max_consecutive: int, max_attempts: int
) -> None:
    tracker = FailureFingerprintTracker(max_consecutive=max_consecutive, max_attempts=max_attempts)
    eff_mc = max(1, max_consecutive)
    eff_ma = max(1, max_attempts)
    verdicts = [tracker.record_failure("lint::E501") for _ in range(eff_mc + eff_ma + 2)]
    first_stop = next(idx for idx, v in enumerate(verdicts) if v != "retry")
    assert first_stop == min(eff_mc, eff_ma) - 1
    expected = "stop_repeated_failure" if eff_mc <= eff_ma else "stop_attempt_limit"
    assert verdicts[first_stop] == expected


@settings(max_examples=60, deadline=None, database=None)
@given(max_attempts=st.integers(min_value=1, max_value=10))
def test_prop_tracker_alternating_failures_only_hit_attempt_limit(max_attempts: int) -> None:
    tracker = FailureFingerprintTracker(max_consecutive=2, max_attempts=max_attempts)
    verdicts = [tracker.record_failure(f"test::case_{idx % 2}") for idx in range(max_attempts)]
    assert "stop_repeated_failure" not in verdicts
    assert verdicts[-1] == "stop_attempt_limit"
    assert all(v == "retry" for v in verdicts[:-1])


@settings(max_examples=40, deadline=None, database=None)
@given(
    max_consecutive=st.integers(min_value=1, max_value=4),
    errors=st.lists(st.sampled_from(["E1", "E2", "E3"]), min_size=1, max_size=12),
)
def test_prop_circuit_breaker_open_state_is_absorbing_until_success(
    max_consecutive: int, errors: list[str]
) -> None:
    breaker = SelfRecoveryCircuitBreaker(max_consecutive=max_consecutive, max_attempts=6)
    opened = False
    for err in errors:
        res = breaker.record_failure("typecheck", err)
        if opened:
            assert res == {"state": "open", "verdict": "stopped", "escalate": True}
        opened = opened or breaker.state == "open"
        assert res["escalate"] is (breaker.state == "open")
    breaker.record_success()
    assert breaker.state == "closed"
    fresh = breaker.record_failure("typecheck", "fresh")
    assert fresh["verdict"] == ("retry" if max_consecutive > 1 else "stop_repeated_failure")


@settings(max_examples=60, deadline=None, database=None)
@given(
    targets=st.lists(st.sampled_from(_PIV_ORDER), min_size=1, max_size=10),
    validation_flags=st.lists(st.booleans(), min_size=10, max_size=10),
)
def test_prop_piv_controller_enforces_stage_prerequisites(
    targets: list[str], validation_flags: list[bool]
) -> None:
    prereq = {"implement": "plan", "validate": "implement"}
    with tempfile.TemporaryDirectory(prefix="tqr_prop_piv_") as tmp:
        state_file = Path(tmp) / "state" / "piv.json"
        ctl = PIVStageController(state_file, task_id="prop-task")
        completed: list[str] = []
        for idx, target in enumerate(targets):
            passed = validation_flags[idx]
            dep = prereq.get(target)
            allowed = (dep is None or dep in completed) and (
                target != "complete" or ("validate" in completed and passed)
            )
            if allowed:
                state = ctl.advance(target, validation_passed=passed, branch="main", head_sha="abc1234")
                if target not in completed:
                    completed.append(target)
                assert state.stage == target
                assert state.status == ("completed" if target == "complete" else "in_progress")
            else:
                with pytest.raises(RuntimeError):
                    ctl.advance(target, validation_passed=passed)
            assert ctl.state.completed_stages == completed

        if completed:
            reloaded = PIVStageController(state_file, task_id="ignored")
            assert reloaded.state == ctl.state
            packet = reloaded.export_qloom()
            assert packet.startswith("QLOOM/2.0\n")
            assert f"state: {reloaded.state.stage.upper()}\n" in packet
        with pytest.raises(ValueError):
            ctl.advance("deploy")


@settings(max_examples=60, deadline=None, database=None)
@given(
    task_id=st.from_regex(r"[a-z][a-z0-9-]{0,20}", fullmatch=True),
    stage=st.sampled_from(("init", *_PIV_ORDER)),
    branch=st.from_regex(r"[a-z][a-z0-9/_-]{0,20}", fullmatch=True),
    head=st.from_regex(r"[0-9a-f]{7,12}", fullmatch=True),
    completed=st.lists(st.sampled_from(_PIV_ORDER), unique=True, max_size=4),
    attempts=st.integers(min_value=0, max_value=50),
)
def test_prop_resumable_state_json_roundtrip(
    task_id: str, stage: str, branch: str, head: str, completed: list[str], attempts: int
) -> None:
    state = ResumableTaskState(
        task_id=task_id,
        stage=stage,
        branch=branch,
        head_sha=head,
        completed_stages=completed,
        attempts=attempts,
    )
    restored = ResumableTaskState.from_dict(json.loads(json.dumps(state.to_dict())))
    assert restored == state


@settings(max_examples=60, deadline=None, database=None)
@given(
    saved_branch=st.sampled_from(["", "main", "feature/x"]),
    live_branch=st.sampled_from(["", "main", "feature/x"]),
    saved_head=st.sampled_from(["", "abc1234", "def5678"]),
    live_head=st.sampled_from(["", "abc1234", "def5678"]),
    dirty=st.sampled_from(["", " M src/app.py", "   "]),
)
def test_prop_resume_drift_detection_matches_model(
    saved_branch: str, live_branch: str, saved_head: str, live_head: str, dirty: str
) -> None:
    state = ResumableTaskState(task_id="t", branch=saved_branch, head_sha=saved_head)
    res = verify_resume_against_repo(
        state, {"branch": live_branch, "head_sha": live_head, "status": dirty}
    )
    expected: list[str] = []
    if saved_branch and live_branch and saved_branch != live_branch:
        expected.append("STALE_BRANCH_DRIFT")
    if saved_head and live_head and saved_head != live_head:
        expected.append("STALE_HEAD_DRIFT")
    if dirty.strip():
        expected.append("DIRTY_TREE_INVALIDATION")
    assert res["drift_flags"] == expected
    assert res["safe_to_resume"] is (not expected)


_ENV_KEYS = st.sampled_from(
    [
        "PATH",
        "HOME",
        "LANG",
        "GITHUB_TOKEN",
        "OPENAI_API_KEY",
        "DB_PASSWORD",
        "AWS_REGION",
        "GCP_PROJECT",
        "AZURE_TENANT",
        "SESSION_COOKIE",
        "EDITOR",
        "PYTHONHASHSEED",
        "MY_PRIVATE_KEY",
        "CI",
    ]
)


@settings(max_examples=80, deadline=None, database=None)
@given(env=st.dictionaries(_ENV_KEYS, st.text(max_size=12), max_size=14))
def test_prop_scrubbed_env_never_leaks_credentials(env: dict[str, str]) -> None:
    allow = {"PATH", "HOME", "LANG", "LC_ALL", "TERM", "TZ", "TMPDIR", "PWD", "USER", "SHELL"}
    secret_markers = ("TOKEN", "SECRET", "PASSW", "API_KEY", "CREDENTIAL", "PRIVATE_KEY", "SESSION", "COOKIE", "AUTH")
    scrubbed = scrub_credentials_env(env)
    assert set(scrubbed).issubset(set(env))
    for key, val in scrubbed.items():
        assert env[key] == val
        if key not in allow:
            assert not any(m in key.upper() for m in secret_markers)
            assert not key.startswith(("AWS_", "GCP_", "AZURE_"))
    for key in allow & set(env):
        assert key in scrubbed
    assert scrub_credentials_env(scrubbed) == scrubbed


@settings(max_examples=60, deadline=None, database=None)
@given(
    untrusted=st.booleans(),
    multi_tenant=st.booleans(),
    needs_network=st.booleans(),
    writable=st.lists(_SAFE_SEG, max_size=4),
)
def test_prop_sandbox_tier_selection_and_zero_credentials(
    untrusted: bool, multi_tenant: bool, needs_network: bool, writable: list[str]
) -> None:
    policy = select_sandbox_tier(
        untrusted_code=untrusted,
        multi_tenant=multi_tenant,
        needs_network=needs_network,
        writable_paths=writable,
    )
    expected_tier = SANDBOX_TIER_HARDWARE_MICROVM if (untrusted or multi_tenant) else SANDBOX_TIER_SOFTWARE_KERNEL
    assert policy.tier == expected_tier
    assert policy.credentials == "none"
    assert policy.network == ("egress-allowlist" if needs_network else "none")
    assert policy.writable_paths == tuple(writable)


_TRACE = st.builds(
    ExecutionTraceLog,
    task_id=st.from_regex(r"t[0-9]{1,3}", fullmatch=True),
    completed=st.booleans(),
    repeated_failures=st.integers(min_value=0, max_value=6),
    tool_calls=st.integers(min_value=0, max_value=50),
    elapsed_s=st.floats(min_value=0.0, max_value=600.0, allow_nan=False),
    tokens=st.integers(min_value=0, max_value=200_000),
)


@settings(max_examples=60, deadline=None, database=None)
@given(runs=st.lists(_TRACE, min_size=1, max_size=8))
def test_prop_trace_evaluator_self_comparison_is_neutral(runs: list[ExecutionTraceLog]) -> None:
    res = ExecutionTraceEvaluator.compare_harness_runs(runs, runs)
    assert res["completion_delta"] == 0.0
    assert res["token_delta"] == 0.0
    assert res["repeated_failure_delta"] == 0.0
    assert res["improved"] is True
    assert ExecutionTraceEvaluator.compare_harness_runs([], runs)["verdict"] == "INCONCLUSIVE"


@settings(max_examples=60, deadline=None, database=None)
@given(
    labels=st.lists(st.from_regex(r"[0-9](\.[0-9]){0,3}", fullmatch=True), min_size=1, max_size=12),
    probes=st.lists(st.from_regex(r"[0-9](\.[0-9]){0,4}", fullmatch=True), max_size=12),
)
def test_prop_section_trie_has_zero_phantom_citations(labels: list[str], probes: list[str]) -> None:
    trie = SectionPrefixTrie()
    for label in labels:
        trie.insert(label)
    registered = set(labels)
    for label in labels:
        assert trie.is_valid_section(label)
    constrained = trie.constrain_candidates([*probes, *labels])
    assert set(constrained).issubset(registered)
    for probe in probes:
        assert trie.is_valid_section(probe) is (probe in registered)
        for completion in trie.allowed_next_prefixes(probe):
            assert completion.startswith(probe) and completion in registered


@settings(max_examples=40, deadline=None, database=None)
@given(task_suffix=st.from_regex(r"[a-z0-9]{1,8}", fullmatch=True))
def test_prop_piv_stage_chain_is_a_valid_bernstein_weave(task_suffix: str) -> None:
    tasks: list[qloom.WeaveTask] = []
    prev: str | None = None
    for stage in _PIV_ORDER:
        tid = f"{stage}-{task_suffix}"
        tasks.append(
            qloom.WeaveTask(
                task_id=tid,
                depends_on=(prev,) if prev else (),
                write_set=frozenset({f"piv/{task_suffix}/{stage}.json"}),
            )
        )
        prev = tid
    assert qloom.verify_weave(tasks).valid is True

    clash = [
        qloom.WeaveTask(task_id="a", write_set=frozenset({f"piv/{task_suffix}/state.json"})),
        qloom.WeaveTask(task_id="b", write_set=frozenset({f"piv/{task_suffix}/state.json"})),
    ]
    assert qloom.verify_weave(clash).valid is False
