#!/usr/bin/env python3
"""Coverage-guided greybox & Atheris fuzzer for `tqr-domain-decision-making` (Dung, TOPSIS/VIKOR, Door Typing, PDD & MCP handlers)."""

from __future__ import annotations

import importlib.util
import math
import sys
import types
from pathlib import Path
from typing import Any

FUZZ_DIR = Path(__file__).resolve().parent
PACK_ROOT = FUZZ_DIR.parents[1]
PACK_SRC = PACK_ROOT / "src"
CORE_ROOT = PACK_ROOT.parents[2] / "tqr-core"
CORE_SRC = CORE_ROOT / "src"
CORE_PROVIDER_PY = CORE_ROOT / "tests" / "fuzz" / "_provider.py"

for _cand in (PACK_SRC, CORE_SRC):
    if _cand.is_dir() and str(_cand) not in sys.path:
        sys.path.insert(0, str(_cand))


def _load_core_fuzz_provider() -> types.ModuleType:
    mod_name = "_tqr_core_fuzz_provider"
    cached = sys.modules.get(mod_name)
    if isinstance(cached, types.ModuleType):
        return cached
    spec = importlib.util.spec_from_file_location(mod_name, CORE_PROVIDER_PY)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


_PROV: Any = _load_core_fuzz_provider()
SysMonitoringGreyboxFuzzer: Any = _PROV.SysMonitoringGreyboxFuzzer
load_corpus_seeds: Any = _PROV.load_corpus_seeds
make_provider: Any = _PROV.make_provider
run_fuzz_cli: Any = _PROV.run_fuzz_cli

from tqr_domain_decision_making.plugin import (  # noqa: E402
    _handle_decision_adjudicate,
    _handle_decision_mcda_rank,
    classify_door_reversibility,
    run_decision_crucible,
    score_mcda_topsis_vikor,
    solve_dung_grounded,
    validate_pdd_rationale,
)

DEFAULT_SEEDS: tuple[bytes, ...] = (
    b"a|b|c\na>b\nb>c\nc>a",
    b"reliability:0.6:benefit|cost:0.4:cost\n9,3\n7,5\n6,2",
    b"public|irreversible|48.0|external|compliance",
    b"L1|L2|L3|L5|kill=false|ONE_WAY_DOOR",
)

_RADII: tuple[str, ...] = ("local", "service", "organization", "public", "galaxy", "")


def TestOneInput(data: bytes) -> None:
    fdp = make_provider(data)

    # 1. Dung grounded semantics on arbitrary argument frameworks (incl. malformed edges)
    n_args = fdp.ConsumeIntInRange(0, 7)
    args = [fdp.ConsumeUnicodeNoSurrogates(fdp.ConsumeIntInRange(0, 6)) for _ in range(n_args)]
    pool = args or ["x"]
    attacks: list[list[str]] = []
    for _ in range(fdp.ConsumeIntInRange(0, 10)):
        width = fdp.ConsumeIntInRange(1, 3)
        attacks.append([fdp.PickValueInList(pool) for _ in range(width)])
    try:
        dung = solve_dung_grounded(args, attacks)
        accepted = set(dung["accepted"])
        rejected = set(dung["rejected"])
        assert not (accepted & rejected)
        assert dung["conflict_free"] is True
        assert accepted | rejected | set(dung["undecided"]) == set(dung["arguments"])
    except ValueError:
        pass

    # 2. TOPSIS/VIKOR with adversarial floats (NaN/inf/negatives/zero columns)
    n_alt = fdp.ConsumeIntInRange(0, 4)
    n_crit = fdp.ConsumeIntInRange(0, 3)
    alts = [f"alt_{i}" if fdp.ConsumeBool() else fdp.ConsumeUnicodeNoSurrogates(4) for i in range(n_alt)]
    crits: list[dict[str, Any]] = [
        {
            "name": fdp.ConsumeUnicodeNoSurrogates(fdp.ConsumeIntInRange(0, 5)) or f"c{j}",
            "weight": fdp.ConsumeRegularFloat() if fdp.ConsumeBool() else fdp.ConsumeFloat(),
            "direction": fdp.PickValueInList(("benefit", "cost", "BENEFIT", "sideways")),
        }
        for j in range(n_crit)
    ]
    matrix = [
        [fdp.ConsumeRegularFloat() if fdp.ConsumeBool() else fdp.ConsumeFloat() for _ in range(n_crit)]
        for _ in range(n_alt)
    ]
    v_weight = fdp.ConsumeFloatInRange(-0.5, 1.5)
    try:
        mcda = score_mcda_topsis_vikor(alts, crits, matrix, v=v_weight)
        for row in mcda["rankings"]:
            assert math.isfinite(row["topsis_closeness"])
            assert 0.0 <= row["topsis_closeness"] <= 1.0
        assert len(mcda["rankings"]) == len(alts)
    except (ValueError, ZeroDivisionError):
        pass

    # 3. Door typing + Zero-Ruin crucible verdict lattice
    radius = fdp.PickValueInList(_RADII)
    hours = fdp.ConsumeFloatInRange(-5.0, 120.0)
    reversible = fdp.ConsumeBool()
    action = fdp.ConsumeUnicodeNoSurrogates(fdp.ConsumeIntInRange(0, 40))
    try:
        door = classify_door_reversibility(
            action,
            reversible=reversible,
            rollback_hours=hours,
            blast_radius=radius,
            affects_external_state=fdp.ConsumeBool(),
            compliance_impact=fdp.ConsumeBool(),
        )
        assert door["requires_human_approval"] is (door["door_type"] == "ONE_WAY_DOOR")
        assert 0.0 <= door["risk_score"] <= 100.0
    except ValueError:
        assert not action.strip() or radius not in _RADII[:4] or hours < 0.0

    ruin = fdp.ConsumeFloatInRange(-0.2, 1.2)
    tolerable = fdp.ConsumeFloatInRange(-0.2, 1.2)
    try:
        cru = run_decision_crucible(
            action or "default action",
            reversible=reversible,
            rollback_hours=max(0.0, hours),
            blast_radius=radius if radius in _RADII[:4] else "local",
            ruin_probability=ruin,
            max_tolerable_ruin=tolerable,
        )
        if ruin > tolerable:
            assert cru["verdict"] == "VETOED_ZERO_RUIN"
    except ValueError:
        assert not (0.0 <= ruin <= 1.0 and 0.0 <= tolerable <= 1.0) or not (action or "x").strip()

    # 4. PDD rationale validator & raw MCP handler JSON envelopes
    layers = [fdp.PickValueInList(("L1", "L2", "L3", "L4", "L5", "l3", "X9")) for _ in range(fdp.ConsumeIntInRange(0, 6))]
    try:
        pdd = validate_pdd_rationale(
            action or "act",
            door_type=fdp.PickValueInList(("TWO_WAY_DOOR", "one_way_door", "THREE_WAY")),
            layers=layers,
            has_kill_criteria=fdp.ConsumeBool(),
        )
        assert isinstance(pdd["passed"], bool)
    except ValueError:
        pass

    raw_payload: dict[str, Any] = {
        "arguments": args if fdp.ConsumeBool() else "not-a-list",
        "attacks": attacks,
        "action": action,
        "rollback_hours": hours if fdp.ConsumeBool() else 1.0,
        "blast_radius": radius,
    }
    try:
        adj = _handle_decision_adjudicate(raw_payload)
        assert "adjudication" in adj
    except (ValueError, TypeError):
        pass
    try:
        ranked = _handle_decision_mcda_rank(
            {"alternatives": alts, "criteria": crits, "matrix": matrix, "v": v_weight}
        )
        assert "mcda" in ranked
    except (ValueError, TypeError, ZeroDivisionError):
        pass


def test_decision_crucible_greybox_fuzz_smoke() -> None:
    seeds = list(DEFAULT_SEEDS) + load_corpus_seeds([FUZZ_DIR / "corpus"])
    fuzzer = SysMonitoringGreyboxFuzzer(
        TestOneInput,
        target_name="fuzz_decision_crucible",
        package_markers=("/tqr_domain_decision_making/",),
        seed=20261227,
    )
    stats = fuzzer.run(seeds, iterations=60)
    assert stats.executions >= 60
    assert stats.unique_lines > 0


if __name__ == "__main__":
    all_seeds = list(DEFAULT_SEEDS) + load_corpus_seeds([FUZZ_DIR / "corpus"])
    raise SystemExit(run_fuzz_cli("fuzz_decision_crucible", TestOneInput, all_seeds))
