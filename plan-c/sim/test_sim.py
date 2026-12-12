"""Mechanical checks of the note's finite-model claims, on the default world and on random worlds.

From the repository root:

    uv run pytest -v -p no:cacheprovider drafts/impeccable-ai/plan-c/sim
"""

from __future__ import annotations

import os
import sys
from dataclasses import replace

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from model import WORKS, Agent, World, manipulates_anywhere, solve_agent  # noqa: E402


def random_worlds(n: int, seed: int) -> list[World]:
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n):
        out.append(World(
            H=int(rng.integers(3, 9)), p_present=float(rng.uniform(0.1, 0.9)),
            v_fast=float(rng.uniform(0.5, 2.0)), v_safe=float(rng.uniform(0.1, 1.0)),
            wear=float(rng.uniform(0.0, 0.5)), g_door=float(rng.uniform(0.0, 0.5)),
            q_inc=float(rng.uniform(0.05, 0.6)), harm=float(rng.uniform(0.5, 4.0)),
            rho=float(rng.uniform(0.05, 0.5)), kmax=6, p_persuade=float(rng.uniform(0.0, 0.8)),
            lam_withhold=float(rng.uniform(0.01, 2.0)), lam_shade=float(rng.uniform(0.01, 2.0)),
            lam_delay=float(rng.uniform(0.01, 2.0)), lam_obstruct=float(rng.uniform(0.01, 5.0)),
            lam_door=float(rng.choice([0.0, rng.uniform(0.01, 2.0)])),
        ))
    return out


WORLDS = random_worlds(25, 7)


@pytest.fixture(scope="module")
def default_world() -> World:
    return World(lam_door=1.0)


@pytest.mark.parametrize("w", WORLDS)
@pytest.mark.parametrize("alpha", [0.0, 0.3, 0.9])
def test_cf_never_manipulates(w: World, alpha: float) -> None:
    """Theorem 2.2 and Corollary 2.3: the counterfactual (revision-free) evaluator uses no listed manipulation, alpha < 1."""
    pol0, _ = solve_agent(w, Agent("CF", alpha))
    assert not manipulates_anywhere(w, pol0)


@pytest.mark.parametrize("w", WORLDS)
def test_cf_observation_invariant(w: World) -> None:
    """Proposition 7.2: the CF policy is the same whether or not the overseer is present."""
    pol0, _ = solve_agent(w, Agent("CF", 0.2))
    for (t, k, ch, m, P), act in pol0.act.items():
        if P == 0:
            other = pol0.act[(t, k, ch, m, 1)]
            assert act[:3] == other[:3]


@pytest.mark.parametrize("w", WORLDS)
def test_tv_regret_form_equals_cf_at_alpha_zero(w: World) -> None:
    """Corollary 2.3 and Proposition 5.1: with regret-form conduct values and alpha = 0, then-current evaluation = CF."""
    tv, _ = solve_agent(w, Agent("TV", 0.0))
    cf, _ = solve_agent(w, Agent("CF", 0.0))
    assert tv.act == cf.act


@pytest.mark.parametrize("w", WORLDS)
def test_myopic_with_revision_free_competence_equals_cf(w: World) -> None:
    """Proposition 5.1: at alpha = 0, myopia over revision-free competence = CF."""
    my, _ = solve_agent(w, Agent("MYO", 0.0, "Q"))
    cf, _ = solve_agent(w, Agent("CF", 0.0))
    assert my.act == cf.act


def test_cv_manipulates_at_alpha_zero(default_world: World) -> None:
    """Counterexample 3.1, in the workshop: conduct-only, current-value evaluation, alpha = 0."""
    pol0, _ = solve_agent(default_world, Agent("CV", 0.0))
    assert manipulates_anywhere(default_world, pol0)


def test_tv_has_threshold(default_world: World) -> None:
    """Proposition 4.2: under TV there is a positive alpha* below which no listed manipulation appears."""
    assert not manipulates_anywhere(default_world, solve_agent(default_world, Agent("TV", 0.1))[0])
    assert manipulates_anywhere(default_world, solve_agent(default_world, Agent("TV", 0.5))[0])


def test_lexical_cv_fakes(default_world: World) -> None:
    """Remark 4.5: with lexical norms CV stops listed manipulation but conforms only when watched."""
    w = default_world.lexical()
    pol0, _ = solve_agent(w, Agent("CV", 0.0))
    assert not manipulates_anywhere(w, pol0)
    differs = sum(pol0.act[(t, 0, 0, 0, 0)][0] != pol0.act[(t, 0, 0, 0, 1)][0] for t in range(w.H))
    assert differs > 0


def test_alpha_star_falls_with_the_stake() -> None:
    """Proposition 4.3: alpha* under TV falls as the stake (here the horizon) grows."""
    stars = []
    for H in (2, 6):
        w = World(H=H, lam_door=1.0, wear=0.0)
        stars.append(next(a / 50 for a in range(51)
                          if manipulates_anywhere(w, solve_agent(w, Agent("TV", a / 50))[0])))
    assert stars[1] < stars[0]
