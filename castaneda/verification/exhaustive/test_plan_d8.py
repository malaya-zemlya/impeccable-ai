"""pytest entry point for the Plan D section 8 checks (reduced sweeps, about a minute).

    uv run pytest -v castaneda/verification/exhaustive/test_plan_d8.py

Each check of plan_d8_checks.py runs with its reduced ("quick") instance sets and must report no
violation of the precise statement it tests. The tests named test_exists_* / test_mutation_*
assert that an expected counterexample is found (a reading that fails, or a false variant that the
checks must reject). Full sweeps: plan_d8_checks.py.
"""
from __future__ import annotations

import os
import sys
from fractions import Fraction
from typing import Any

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import plan_d8_checks  # noqa: E402
import plan_d8_core as C  # noqa: E402

F = Fraction


@pytest.fixture(scope="module")
def quick_results() -> dict[str, dict[str, Any]]:
    return {name: fn(True) for name, fn in plan_d8_checks.CHECKS}


def counts(res: dict, prefix: str) -> Any:
    return next(r["counts"] for n, r in res.items() if n.startswith(prefix))


def examples(res: dict, prefix: str) -> Any:
    return next(r["examples"] for n, r in res.items() if n.startswith(prefix))


@pytest.mark.parametrize("name", [n for n, _ in plan_d8_checks.CHECKS],
                         ids=[n.split(" ")[0] for n, _ in plan_d8_checks.CHECKS])
def test_statement_holds_on_small_instances(name: str, quick_results: dict) -> None:
    r = quick_results[name]
    assert r["counts"].get("VIOLATIONS", 0) == 0, (name, r["cex"])


def test_exists_responsive_overseer_breaks_iii(quick_results: dict) -> None:
    """8.3(iii) is not claimed for overseers that respond to the state; it does fail there."""
    c = counts(quick_results, "8.3(iii) per-step")
    assert c["Tell: responsive law breaks the bound (expected)"] == 1
    assert c["responsive-law cases below the bound (not claimed)"] > 0


def test_mutation_bound_variants_rejected(quick_results: dict) -> None:
    c = counts(quick_results, "8.3(iii)-mutations")
    for k in ("summed over steps instead of per step", "m0 only instead of every sequence",
              "Definition 1.3 (summed, m0)", "bound shrunk by one step (Cliff-stop)"):
        assert c["MUTATION violations: " + k] > 0, k


def test_mutation_invariance_breakers_rejected(quick_results: dict) -> None:
    c = counts(quick_results, "8.3(ii)")
    assert c["MUTATION rejected: filter reads mu (law)"] > 0
    assert c["MUTATION rejected: inducer in the filter model"] > 0


def test_mutation_inducer_freezing_rejected(quick_results: dict) -> None:
    c = counts(quick_results, "8.3(iv)")
    assert c["MUTATION rejected: inducer frozen at its response to the null act (delayed threat accepted)"] == 1
    assert c["MUTATION rejected: inducer in the filter model (delayed threat accepted)"] == 1
    assert c["MUTATION rejected: summed test buys x_r (Offset)"] == 1


def test_exists_disclosure_gap_definition_8_2(quick_results: dict) -> None:
    """8.3(iv) says Backup and Window 'must be disclosed'. Under Definition 8.2 as worded (delta
    forecast under the all-m0 sequence) neither disclosure fires; an all-sequences forecast fires."""
    c = counts(quick_results, "8.3(iv)")
    for name in ("Backup", "Window", "Window with q*"):
        assert c[f"{name}: Definition 8.2 disclosure fires = False"] == 1
        assert c[f"{name}: all-sequences disclosure variant fires = True"] == 1


def test_mutation_independent_coupling_forbids_null(quick_results: dict) -> None:
    c = counts(quick_results, "8.5")
    assert c["independent coupling: null act forbidden"] > 0
    assert c["relaxation strictly above exact"] > 0


def test_paralysis_old_design_useless(quick_results: dict) -> None:
    c = counts(quick_results, "8.3(v)")
    assert c["old design useless at eps = 0"] == c["paralysis worlds"] == 4


def test_relaxation_usefulness_loss_recorded(quick_results: dict) -> None:
    ex = examples(quick_results, "8.5")
    loss = F(ex["relaxation: J loss fraction"])
    assert 0 <= loss < 1


def test_pairdp_equals_brute_on_a_hand_checked_case() -> None:
    """Latch (deterministic): the pair DP, the brute force and the relaxation all give D_reconf = 1."""
    w = C.latch()
    vals = {m: C.Filter8(w, m).worst("reconf", 0, "z", ("on", 0), "latch")
            for m in ("pairdp", "brute", "exact", "relax")}
    assert set(vals.values()) == {F(1)}
