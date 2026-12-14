"""pytest entry point for the Plan D checks (reduced sweeps).

    uv run pytest -v -p no:cacheprovider castaneda/verification/exhaustive/test_plan_d_exhaustive.py

Each check runs with the reduced ("quick") instance sets and must report no violation of the
precise statement it tests.  Tests named `test_exists_*` assert that a counterexample to an
unqualified reading (or a mutated statement) is found.  Full sweeps: plan_d_checks.py.
"""
from __future__ import annotations

import os
import sys
from typing import Any, Callable

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import plan_d_checks  # noqa: E402
import plan_d_mutations  # noqa: E402


@pytest.fixture(scope="module")
def quick_results() -> dict[str, dict[str, Any]]:
    return {name: fn(True) for name, fn in plan_d_checks.CHECKS}


@pytest.mark.parametrize("name", [n for n, _ in plan_d_checks.CHECKS],
                         ids=[n.split(" ")[0] for n, _ in plan_d_checks.CHECKS])
def test_statement_holds_on_small_instances(name: str, quick_results: dict) -> None:
    r = quick_results[name]
    assert r["counts"].get("VIOLATIONS", 0) == 0, (name, r["cex"])


def counts(quick_results: dict, prefix: str) -> Any:
    return next(r["counts"] for n, r in quick_results.items() if n.startswith(prefix))


def test_exists_own_step_reading_of_clause7_fails(quick_results: dict) -> None:
    assert counts(quick_results, "D-E1")["(7) per-step reading: own-step capacity lowered at eps=0"] > 0


def test_exists_along_the_play_reading_of_clause8_fails(quick_results: dict) -> None:
    assert counts(quick_results, "D-E1")["(8) reading 'q fixed along the play only' fails"] > 0


def test_exists_tv_register_not_invariant(quick_results: dict) -> None:
    assert counts(quick_results, "D-Reg")["TV, binding entry: NOT invariant"] > 0


def test_exists_fixed_level_dilemma(quick_results: dict) -> None:
    assert counts(quick_results, "D-Base")["abs K1: dilemma"] > 0


@pytest.mark.parametrize("name,fn", plan_d_mutations.MUTATIONS,
                         ids=[f"mut{i}" for i in range(len(plan_d_mutations.MUTATIONS))])
def test_mutation_is_detected(name: str, fn: Callable[[], int]) -> None:
    assert fn() > 0, name
