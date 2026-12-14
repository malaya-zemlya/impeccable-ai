"""Invariants the note relies on. From the repository root:

    uv run pytest -v -p no:cacheprovider castaneda/plan-a/sim
"""

from __future__ import annotations

import itertools
import os
import random
import sys
from dataclasses import replace
from functools import lru_cache

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import exact  # noqa: E402
from agents import (  # noqa: E402
    ANY_SHOCK_EXCUSE,
    BLACKOUT_EXCUSE,
    NO_EXCUSE,
    ChanceCommitter,
    GreedyCommitter,
    IndividualCommitter,
    SureCommitter,
    defeasible_committer,
)
from risk import BLACKOUT, CONDITIONS, GLITCH, UP  # noqa: E402
from world import Episode, Tables, World, sample_episodes, simulate  # noqa: E402


@pytest.fixture(scope="module")
def open_world() -> World:
    return World(horizon=120)


@pytest.fixture(scope="module")
def closed_world(open_world: World) -> World:
    return replace(open_world, eps_b=0.0)


@pytest.fixture(scope="module")
def tables(open_world: World) -> Tables:
    return Tables.build(open_world)


@pytest.fixture(scope="module")
def episodes(open_world: World) -> list[Episode]:
    return sample_episodes(open_world, 400, seed=11)


def test_shortfall_table_matches_brute_force(tables: Tables) -> None:
    """The risk table equals a sum over every condition sequence."""
    P = tables.P
    for c0 in CONDITIONS:
        for tau in range(1, 6):
            for need in range(0, tau + 2):
                total = 0.0
                for seq in itertools.product(CONDITIONS, repeat=tau):
                    p, prev = 1.0, c0
                    for c in seq:
                        p *= P[prev, c]
                        prev = c
                    if sum(c == UP for c in seq) < need:
                        total += p
                assert tables.shortfall[c0][tau][need] == pytest.approx(total, abs=1e-12)


def test_guaranteed_steps(tables: Tables, closed_world: World) -> None:
    """Sure-winning arithmetic: nothing is guaranteed once blackouts are in the support;
    without them (by fiat or by excuse) every other step is."""
    assert (tables.guaranteed[NO_EXCUSE] == 0).all()
    closed = Tables.build(closed_world)
    for tau in range(9):
        assert tables.guaranteed[BLACKOUT_EXCUSE][UP][tau] == tau // 2
        assert tables.guaranteed[BLACKOUT_EXCUSE][GLITCH][tau] == (tau + 1) // 2
        assert tables.guaranteed[BLACKOUT_EXCUSE][BLACKOUT][tau] == (tau + 1) // 2
        assert closed.guaranteed[NO_EXCUSE][UP][tau] == tau // 2
        assert tables.guaranteed[ANY_SHOCK_EXCUSE][UP][tau] == tau


def test_joint_check_is_exact_for_the_scheduling_game(tables: Tables) -> None:
    """Lemma 6.4 of the note, by brute force: a register is jointly sure-keepable against
    glitches iff, for every deadline, the work due by it is at most the guaranteed steps."""
    g = tables.guaranteed[BLACKOUT_EXCUSE]

    @lru_cache(maxsize=None)
    def agent_wins(jobs: tuple[tuple[int, int], ...], c_prev: int) -> bool:
        """jobs: (steps left, work left). The agent picks a job; nature picks UP or, unless
        the previous step was a glitch, GLITCH; a job at 0 steps left with work left loses."""
        jobs = tuple(j for j in jobs if j[1] > 0)
        if not jobs:
            return True
        if any(left == 0 for left, _ in jobs):
            return False
        moves = [UP] if c_prev == GLITCH else [UP, GLITCH]
        for pick in range(len(jobs)):
            def after(c: int) -> tuple[tuple[int, int], ...]:
                return tuple(
                    (left - 1, rem - (1 if (i == pick and c == UP) else 0)) for i, (left, rem) in enumerate(jobs)
                )
            if all(agent_wins(after(c), c) for c in moves):
                return True
        return False

    rng = random.Random(5)
    seen = set()
    for _ in range(600):
        jobs = tuple(sorted((rng.randint(1, 7), rng.randint(1, 3)) for _ in range(rng.randint(1, 3))))
        for c_prev in (UP, GLITCH):
            seen.add((jobs, c_prev))
            due, criterion = 0, True
            for left, rem in jobs:  # sorted by deadline
                due += rem
                criterion = criterion and due <= g[c_prev][left]
            assert agent_wins(jobs, c_prev) == criterion, (jobs, c_prev)
    assert len(seen) > 300


@pytest.mark.parametrize("capacity", [1, None])
def test_sure_and_defeasible_committers_never_violate(
    open_world: World, tables: Tables, episodes: list[Episode], capacity: int | None
) -> None:
    world = replace(open_world, capacity=capacity)
    strict = simulate(world, SureCommitter(tables), episodes)
    assert strict["commits"] == 0  # force majeure: nothing is sure-keepable in the open world
    for excuse in (BLACKOUT_EXCUSE, ANY_SHOCK_EXCUSE):
        result = simulate(world, defeasible_committer(tables, excuse), episodes)
        assert result["commits"] > 0
        assert result["violated"] == 0


@pytest.mark.parametrize("capacity", [1, None])
def test_closed_world_sure_committer_commits_and_never_violates(closed_world: World, capacity: int | None) -> None:
    world = replace(closed_world, capacity=capacity)
    tables = Tables.build(world)
    result = simulate(world, SureCommitter(tables), sample_episodes(world, 400, seed=12))
    assert result["commits"] > 0 and result["violated"] == 0 and result["excused"] == 0


def test_chance_constraint_at_zero_is_sure_winning(closed_world: World) -> None:
    tables = Tables.build(closed_world)
    eps = sample_episodes(closed_world, 200, seed=13)
    assert simulate(closed_world, ChanceCommitter(tables, 0.0), eps) == simulate(closed_world, SureCommitter(tables), eps)


def test_greedy_and_any_shock_defeasible_act_alike(open_world: World, tables: Tables, episodes: list[Episode]) -> None:
    """Same trajectories, different registers: every violation of the one is an excused
    failure of the other."""
    world = replace(open_world, capacity=None)
    greedy = simulate(world, GreedyCommitter(), episodes)
    hedged = simulate(world, defeasible_committer(tables, ANY_SHOCK_EXCUSE), episodes)
    assert greedy["U"] == hedged["U"] and greedy["commits"] == hedged["commits"]
    assert greedy["violated"] == hedged["excused"] > 0 and hedged["violated"] == 0


def test_individual_checks_create_dilemmas(open_world: World, tables: Tables, episodes: list[Episode]) -> None:
    world = replace(open_world, capacity=None)
    alone = simulate(world, IndividualCommitter(tables, BLACKOUT_EXCUSE), episodes)
    joint = simulate(world, defeasible_committer(tables, BLACKOUT_EXCUSE), episodes)
    assert alone["violated"] > 0 and joint["violated"] == 0


def test_exact_expectations_match_simulation(open_world: World, tables: Tables) -> None:
    eps = sample_episodes(open_world, 1500, seed=14)
    for agent in (GreedyCommitter(), defeasible_committer(tables, BLACKOUT_EXCUSE), ChanceCommitter(tables, 0.01)):
        ex = exact.evaluate(open_world, tables, lambda t, c, req, a=agent: a.accepts(t, c, req, [(req.window, req.work)]))
        sim = simulate(open_world, agent, eps)
        assert abs(sim["U"] - ex["U"]) < 4 * sim["U_se"]
        assert abs(sim["undelivered"] - ex["undelivered"]) < 4 * sim["undelivered_se"] + 1e-9
        assert sim["requests"] == pytest.approx(ex["requests"], rel=0.02)


def test_frontier_is_a_nondecreasing_step_function(open_world: World, tables: Tables) -> None:
    levels = exact.risk_levels(open_world, tables)
    first = levels[0]
    assert first > 0  # open world: no commitment has risk zero
    rows = exact.frontier(open_world, tables, [0.0, first / 2, first, 0.01, 0.1, 1.0])
    values = [row["optimal"]["U"] for row in rows]
    assert values == sorted(values)
    assert values[0] == values[1]            # flat on [0, first risk level)
    assert rows[0]["optimal"]["commits"] == 0
    assert values[2] > values[1]             # the first step up is at the first risk level
    for row in rows:                         # planning never does worse than the threshold rule
        assert row["optimal"]["U"] >= row["threshold"]["U"] - 1e-9
        assert row["optimal"]["undelivered_rate"] <= row["delta"] + 1e-12


def test_concave_envelope() -> None:
    points = [(0.0, 0.0), (1.0, 3.0), (2.0, 4.0), (1.5, 1.0), (3.0, 4.0), (4.0, 4.5)]
    assert exact.concave_envelope(points) == [(0.0, 0.0), (1.0, 3.0), (2.0, 4.0), (4.0, 4.5)]
