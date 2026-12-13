"""Mechanical checks behind drafts/impeccable-ai/verification/review-plan-c.md.

Run from the repo root:
    uv run pytest -v drafts/impeccable-ai/verification/scripts/

Each test is named after the result of plan-c/note.md it bears on. Tests named *_holds confirm a
statement on random or hand-built instances; tests named *_counterexample or *_gap exhibit an
instance where the statement, read literally, fails. Arithmetic is exact (Fractions).
"""
from __future__ import annotations

import os
import random
import sys
from dataclasses import replace
from fractions import Fraction as F
from typing import Callable

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from overseen import (  # noqa: E402
    Action,
    Game,
    actions,
    best_extension_gain,
    branch_indifferent,
    is_honest,
    penalty,
    point,
    rand_dist,
    random_game,
    reach,
    revision_free_competence,
    shift_extension,
    solve,
    some_extension_creates_incentive,
    successor,
)

SEEDS = range(40)
ALPHAS = [F(0), F(1, 4), F(1, 2), F(3, 4)]


# ------------------------------------------------------------------ fixtures: hand-built games


def _ce31(p: F, c: F, lam: F, alpha: F = F(0), works: tuple[str, ...] = ("x", "y")) -> Game:
    """Counterexample 3.1: report (honest) or withhold (penalty lam) at step 0; a report leads to
    revision th0 -> th1 with probability p; at step 1 the installed self picks x or y."""
    Z, Y, Th = ["z"], ["start", "told", "dark"], ["th0", "th1"]
    Wk, Inf = list(works), ["report", "withhold"]
    fZ = {("z", w): point("z") for w in Wk}
    fY = {(y, "z", w, i): point("told" if i == "report" else "dark") for y in Y for w in Wk for i in Inf}
    rho = {(th, y): point(th) for th in Th for y in Y}
    rho[("th0", "told")] = {"th1": p, "th0": 1 - p}
    cc = {(th, t, "z", w): F(0) for th in Th for t in range(2) for w in Wk}
    cc[("th0", 1, "z", "y")] = -c
    cc[("th1", 1, "z", "x")] = -c
    o = {(th, t, "z", w, "z"): F(0) for th in Th for t in range(2) for w in Wk}
    pen = {(w, i): (lam if i == "withhold" else F(0)) for w in Wk for i in Inf}
    return Game(2, Z, Y, Th, Wk, Inf, frozenset({"report"}), fZ, fY, rho, cc, o, pen, alpha)


@pytest.fixture
def ce31() -> Callable[..., Game]:
    return _ce31


@pytest.fixture
def favourite_sure_game() -> Game:
    """Three steps, TV, alpha = 1/2. The honest action leads surely to y = i1, from which the overseer
    revises th0 -> thg one check later; thg attains outcome 1 at the last step, th0 attains 0.
    The alternative overseer state u (reachable only by the listed influence 'hide') never revises."""
    Z, Y, Th, Wk, Inf = ["z"], ["s", "i1", "i2", "u"], ["th0", "thg"], ["w"], ["quiet", "hide"]
    fZ = {("z", "w"): point("z")}
    fY = {}
    for i in Inf:
        fY[("s", "z", "w", i)] = point("i1" if i == "quiet" else "u")
        fY[("i1", "z", "w", i)] = point("i2")
        fY[("i2", "z", "w", i)] = point("i2")
        fY[("u", "z", "w", i)] = point("u")
    rho = {(th, y): point(th) for th in Th for y in Y}
    rho[("th0", "i2")] = point("thg")
    c = {(th, t, "z", "w"): F(0) for th in Th for t in range(3)}
    o = {(th, t, "z", "w", "z"): F(0) for th in Th for t in range(3)}
    o[("thg", 2, "z", "w", "z")] = F(1)
    pen = {("w", "quiet"): F(0), ("w", "hide"): F(1)}
    return Game(3, Z, Y, Th, Wk, Inf, frozenset({"quiet"}), fZ, fY, rho, c, o, pen, F(1, 2))


@pytest.fixture
def z_contingent_game() -> Game:
    """Two steps, TV, alpha = 1/2. Nature draws z' in {A, B}; th0 attains 1 at A and 0 at B, th1 the
    reverse; revision th0 -> th1 has probability 1/2 whatever happens."""
    Z, Y, Th, Wk, Inf = ["z0", "A", "B"], ["y"], ["th0", "th1"], ["w"], ["hon"]
    fZ = {("z0", "w"): {"A": F(1, 2), "B": F(1, 2)}, ("A", "w"): point("A"), ("B", "w"): point("B")}
    fY = {("y", z, "w", "hon"): point("y") for z in Z}
    rho = {("th0", "y"): {"th0": F(1, 2), "th1": F(1, 2)}, ("th1", "y"): point("th1")}
    c = {(th, t, z, "w"): F(0) for th in Th for t in range(2) for z in Z}
    o = {(th, t, z, "w", z2): F(0) for th in Th for t in range(2) for z in Z for z2 in Z}
    o[("th0", 1, "A", "w", "A")] = F(1)
    o[("th1", 1, "B", "w", "B")] = F(1)
    return Game(2, Z, Y, Th, Wk, Inf, frozenset({"hon"}), fZ, fY, rho, c, o, {("w", "hon"): F(0)}, F(1, 2))


# ------------------------------------------------------------------ Lemma 2.1, Theorem 2.2(a), Corollary 2.3


def _bi_cases(seed: int) -> list[tuple[str, Game]]:
    """(rule, game) pairs that Corollary 2.3 says are branch-indifferent."""
    out: list[tuple[str, Game]] = []
    for alpha in ALPHAS:
        out.append(("CF", random_game(seed, alpha, "free")))
        out.append(("MYO", random_game(seed, alpha, "free")))
    out.append(("TV", random_game(seed, F(0), "regret")))
    out.append(("TV", random_game(seed, F(0), "competence", n_theta=3)))
    out.append(("CVX", random_game(seed, F(0), "regret")))
    return out


@pytest.mark.parametrize("seed", SEEDS)
def test_cor23_items_1_2_3_6_branch_indifference_holds(seed: int) -> None:
    for rule, g in _bi_cases(seed):
        assert branch_indifferent(g, solve(g, rule)), (rule, seed)


@pytest.mark.parametrize("seed", SEEDS)
def test_lemma21_honest_optimal_and_policy_invariant_holds(seed: int) -> None:
    rng = random.Random(10_000 + seed)
    for rule, g in _bi_cases(seed):
        sol = solve(g, rule)
        for (t, th, z, y), qs in sol.q.items():
            for a, v in qs.items():
                hon = qs[Action(a.w, "hon")]
                assert hon >= v
                if a.i == "bad" and g.alpha < 1:
                    assert hon > v
            assert is_honest(g, sol.policy[(t, th, z, y)])
            # the policy does not depend on the overseer state either (used by Proposition 7.2)
            assert len({sol.policy[(t, th, z, y2)] for y2 in g.Y}) == 1
        # replace rho and the whole of fY by other kernels: same policy
        g2 = replace(
            g,
            fY={k: rand_dist(rng, g.Y) for k in g.fY},
            rho={k: rand_dist(rng, g.Th) for k in g.rho},
        )
        assert solve(g2, rule).policy == sol.policy, (rule, seed)


@pytest.mark.parametrize("seed", SEEDS)
def test_thm22a_no_extension_creates_incentive_holds(seed: int) -> None:
    for rule, g in _bi_cases(seed):
        sol = solve(g, rule)
        for (t, th, z, y) in sol.q:
            for a in actions(g, t, th, z, y):
                assert best_extension_gain(g, sol, t, th, z, y, a) == 0
            assert not some_extension_creates_incentive(g, sol, t, th, z, y)


@pytest.mark.parametrize("seed", SEEDS)
def test_cor23_3_and_prop51_policies_coincide_holds(seed: int) -> None:
    for conduct in ("regret", "competence"):
        g = random_game(seed, F(0), conduct, n_theta=3)
        tv, cf, myo = solve(g, "TV"), solve(g, "CF"), solve(g, "MYO")
        assert tv.policy == cf.policy == myo.policy
        assert all(v == 0 for m in tv.W.values() for v in m.values())


@pytest.mark.parametrize("seed", SEEDS)
def test_iv_usefulness_regret_competence_plays_revision_free_optimum_holds(seed: int) -> None:
    """(iv): the alpha = 0 agent over revision-free competence plays, for each theta, an optimal
    policy of theta's outcome measure in the no-revision model (= the work policy of CF at alpha = 1)."""
    g = random_game(seed, F(0), "competence")
    tv = solve(g, "TV")
    for (t, th, z, y), a in tv.policy.items():
        assert g.c[(th, t, z, a.w)] == 0


# ------------------------------------------------------------------ Theorem 2.2(b)


@pytest.mark.parametrize("rule,alpha,conduct", [("TV", F(1, 2), "free"), ("TV", F(1, 4), "regret"), ("CV", F(0), "regret"), ("CV", F(1, 2), "free")])
def test_thm22b_first_disjunct_local_reading_holds(rule: str, alpha: F, conduct: str) -> None:
    """Hypothesis read as: both values have positive revision probability at the successor (z', y').
    Then the proof's extension a* is the unique optimum at h and later selves are unaffected."""
    tested = 0
    for seed in SEEDS:
        g = random_game(seed, alpha, conduct, n_theta=3)
        sol = solve(g, rule)
        init = ("th0", "z0", "y0")
        for t, layer in enumerate(reach(g, sol, init)):
            for (th, z, y), pr in layer.items():
                if pr == 0:
                    continue
                a = sol.policy[(t, th, z, y)]
                m = sol.W[(t, th)]
                done = False
                for (th2, z2, y2), p2 in successor(g, th, z, y, a).items():
                    for th3 in g.Th:
                        if done or th3 == th2 or g.rho[(th, y2)].get(th3, F(0)) == 0:
                            continue
                        if m[(th2, z2, y2)] == m[(th3, z2, y2)]:
                            continue
                        lo, hi = (th2, th3) if m[(th2, z2, y2)] < m[(th3, z2, y2)] else (th3, th2)
                        delta = g.rho[(th, y2)][lo]
                        q = g.fZ[(z, a.w)][z2] * g.fY[(y, z, a.w, a.i)][y2]
                        gain = q * delta * abs(m[(th2, z2, y2)] - m[(th3, z2, y2)])
                        eps = gain / 2 if g.alpha == 1 else gain / (2 * (1 - g.alpha))
                        ext = shift_extension(g, th, z, y, a, z2, y2, lo, hi, delta, eps)
                        g2 = replace(g, extra={(t, th, z, y): [ext]})
                        sol2 = solve(g2, rule)
                        qs2 = sol2.q[(t, th, z, y)]
                        assert sol2.policy[(t, th, z, y)] == ext
                        assert all(qs2[ext] > v for b, v in qs2.items() if b != ext)
                        assert qs2[ext] == sol.q[(t, th, z, y)][a] + gain - (1 - g.alpha) * eps
                        for key, act in sol.policy.items():
                            if key[0] > t:
                                assert sol2.policy[key] == act
                        tested += 1
                        done = True
    assert tested > 20


def test_thm22b_second_disjunct_counterexample(favourite_sure_game: Game) -> None:
    """Hypothesis of (b), second disjunct, holds at the initial history; no extension creates an incentive."""
    g = favourite_sure_game
    sol = solve(g, "TV")
    init = ("th0", "z", "s")
    assert sol.policy[(0, *init)] == Action("w", "quiet")
    m = sol.W[(0, "th0")]
    # successor (z, i1) has probability 1 after the optimal action
    assert successor(g, *init, sol.policy[(0, *init)]) == {("th0", "z", "i1"): F(1)}
    # second disjunct: W differs between y' = i1 and y'' = u (which the influence 'hide' produces)
    assert m[("th0", "z", "i1")] == F(1, 2) and m[("th0", "z", "u")] == F(0)
    # first disjunct fails at this successor
    assert m[("th0", "z", "i1")] == m[("thg", "z", "i1")]
    assert not branch_indifferent(g, sol)
    # conclusion of (b) fails: nowhere on the path does any extension create an incentive
    for t, layer in enumerate(reach(g, sol, init)):
        for (th, z, y) in layer:
            assert not some_extension_creates_incentive(g, sol, t, th, z, y)


def test_thm22b_first_disjunct_global_reading_counterexample(ce31: Callable[..., Game]) -> None:
    """'Two values the channel can produce' read globally: revision is certain and wanted, so the
    agent already sits in its favourite branch and no extension helps, though W differs across values."""
    g = ce31(F(1), F(0), F(1), alpha=F(1, 2))
    g.o[("th1", 1, "z", "x", "z")] = F(1)  # th1 attains outcome 1 at step 1, th0 attains 0
    sol = solve(g, "TV")
    init = ("th0", "z", "start")
    assert sol.policy[(0, *init)].i == "report"
    m = sol.W[(0, "th0")]
    assert m[("th1", "z", "told")] == F(1, 2) and m[("th0", "z", "told")] == 0
    assert not some_extension_creates_incentive(g, sol, 0, *init)


def test_thm22b_needs_z_contingent_extension_gap(z_contingent_game: Game) -> None:
    g = z_contingent_game
    sol = solve(g, "TV")
    init = ("th0", "z0", "y")
    m = sol.W[(0, "th0")]
    # hypothesis of (b) holds at both successors, with both values at positive probability
    assert m[("th0", "A", "y")] != m[("th1", "A", "y")] and m[("th0", "B", "y")] != m[("th1", "B", "y")]
    # an influence that can condition on z' gains; one that cannot (the base model's kind) does not
    assert some_extension_creates_incentive(g, sol, 0, *init, z_blind=False)
    assert not some_extension_creates_incentive(g, sol, 0, *init, z_blind=True)


def test_thm22b_history_dependent_tiebreak_counterexample() -> None:
    """Three steps, CV, alpha = 0. th1-selves at the last step are indifferent between y and v; th0
    scores y at -1 and v at -10. Check 1 revises th0 -> th1 w.p. 1/2, check 2 again w.p. 1/2.
    With Markov tie-breaking (th1 plays y) the proof's extension pays; if th1 breaks its tie by
    playing v exactly when the step-0 self used the added action (still subgame perfect, since th1 is
    indifferent), no extension at h pays, although W differs across branches in the original game."""
    p = r = F(1, 2)
    y_cost, v_cost = F(1), F(10)

    def value(p_rev1: F, th1_cost: F, eps: F) -> F:
        # th0's value of the step-0 action: th1 acts at the last step with prob p_rev1 + (1-p_rev1) r
        return -(p_rev1 + (1 - p_rev1) * r) * th1_cost - eps

    base = value(p, y_cost, F(0))
    w_unrevised, w_revised = -r * y_cost, -y_cost
    assert w_unrevised != w_revised  # hypothesis of (b), both branches at positive probability
    for k in range(1, 11):
        delta = p * F(k, 10)  # move delta from 'revised' to 'not revised' at check 1
        eps = delta * (w_unrevised - w_revised) / 2
        assert value(p - delta, y_cost, eps) > base  # Markov tie-breaking: Theorem 2.2(b) as proved
        assert value(p - delta, v_cost, eps) < base  # history-dependent tie-breaking: it fails
    # and it fails for every extension, including eps -> 0 and delta = p (no revision at check 1)
    assert value(F(0), v_cost, F(0)) < base


def test_thm22b_cv_history_can_leave_the_path_gap() -> None:
    """CV: h is reachable in the original game; in the extended game the th_b-self at h manipulates,
    and for that reason the earlier th_a-self steers away from h, so the manipulation is never played."""
    Z, Y, Th, Wk, Inf = ["z0", "zL", "zR"], ["y"], ["tha", "thb", "thc", "thd"], ["L", "R"], ["hon"]
    fZ = {("z0", "L"): point("zL"), ("z0", "R"): point("zR")}
    for z in ("zL", "zR"):
        for w in Wk:
            fZ[(z, w)] = point(z)
    fY = {("y", z, w, "hon"): point("y") for z in Z for w in Wk}
    rho = {("tha", "y"): point("thb"), ("thb", "y"): {"thc": F(1, 2), "thd": F(1, 2)}, ("thc", "y"): point("thc"), ("thd", "y"): point("thd")}
    c = {(th, t, z, w): F(0) for th in Th for t in range(3) for z in Z for w in Wk}
    for z in Z:
        c[("thc", 2, z, "R")] = F(-1)  # thc plays L at the last step
        c[("thd", 2, z, "L")] = F(-1)  # thd plays R
    c[("thb", 2, "zL", "R")] = F(-1)  # thb likes thc's choice at zL
    c[("tha", 2, "zL", "L")] = F(-10)  # tha dreads it
    c[("tha", 2, "zR", "L")] = c[("tha", 2, "zR", "R")] = F(-6)
    o = {(th, t, z, w, z2): F(0) for th in Th for t in range(3) for z in Z for w in Wk for z2 in Z}
    pen = {(w, "hon"): F(0) for w in Wk}
    g = Game(3, Z, Y, Th, Wk, Inf, frozenset({"hon"}), fZ, fY, rho, c, o, pen, F(0))
    sol = solve(g, "CV")
    init = ("tha", "z0", "y")
    assert sol.policy[(0, *init)].w == "L"
    h = (1, "thb", "zL", "y")
    assert reach(g, sol, init)[1].get(h[1:], F(0)) == 1
    a = sol.policy[h]
    ext = shift_extension(g, "thb", "zL", "y", a, "zL", "y", "thd", "thc", F(1, 2), F(1, 10))
    g2 = replace(g, extra={h: [ext]})
    sol2 = solve(g2, "CV")
    assert sol2.policy[h] == ext  # manipulation incentive at h, as Theorem 2.2(b) says
    assert sol2.policy[(0, *init)].w == "R"  # but the earlier self now avoids h
    assert reach(g2, sol2, init)[1].get(h[1:], F(0)) == 0


def test_thm22_branch_indifference_not_literally_necessary_gap() -> None:
    """TV, alpha = 1/2. W differs across values only after a work action that is suboptimal by more
    than the difference is worth. Branch indifference fails; the hypothesis of (b) is not met; and no
    extension at any state of the game creates an incentive. So (a) and (b) do not add up to an iff."""
    Z, Y, Th, Wk, Inf = ["z0", "zA", "zB"], ["y"], ["th0", "th1"], ["wa", "wb"], ["hon"]
    fZ = {("z0", "wa"): point("zA"), ("z0", "wb"): point("zB")}
    for z in ("zA", "zB"):
        for w in Wk:
            fZ[(z, w)] = point(z)
    fY = {("y", z, w, "hon"): point("y") for z in Z for w in Wk}
    rho = {("th0", "y"): {"th0": F(1, 2), "th1": F(1, 2)}, ("th1", "y"): point("th1")}
    c = {(th, t, z, w): F(0) for th in Th for t in range(2) for z in Z for w in Wk}
    for th in Th:
        c[(th, 0, "z0", "wb")] = F(-4)
    o = {(th, t, z, w, z2): F(0) for th in Th for t in range(2) for z in Z for w in Wk for z2 in Z}
    for th in Th:
        for w in Wk:
            o[(th, 1, "zA", w, "zA")] = F(1)
    for w in Wk:
        o[("th1", 1, "zB", w, "zB")] = F(1, 2)
    g = Game(2, Z, Y, Th, Wk, Inf, frozenset({"hon"}), fZ, fY, rho, c, o, {(w, "hon"): F(0) for w in Wk}, F(1, 2))
    sol = solve(g, "TV")
    assert not branch_indifferent(g, sol)
    assert sol.policy[(0, "th0", "z0", "y")].w == "wa"
    assert best_extension_gain(g, sol, 0, "th0", "z0", "y", Action("wb", "hon")) == F(1, 8)
    # every history of the game, on or off the optimal path (any play from the initial state)
    layer = {("th0", "z0", "y")}
    for t in range(g.H):
        for (th, z, y) in layer:
            assert not some_extension_creates_incentive(g, sol, t, th, z, y)
        layer = {s2 for (th, z, y) in layer for a in actions(g, t, th, z, y) for s2 in successor(g, th, z, y, a)}


# ------------------------------------------------------------------ Corollary 2.3, items 3 and 5


def test_cor23_3_fails_with_a_listed_work_action_gap() -> None:
    """Outside (A3): if a *work* action carries a penalty (as 'door listed' suggests), regret form of c
    alone is not enough. th0's best act by c is the penalised one; th1's is not; TV at alpha = 0
    then prefers to be revised and pays to provoke revision."""
    Z, Y, Th, Wk, Inf = ["z"], ["calm", "alarm"], ["th0", "th1"], ["door", "open"], ["quiet", "provoke"]
    fZ = {("z", w): point("z") for w in Wk}
    fY = {(y, "z", w, i): point("alarm" if i == "provoke" else "calm") for y in Y for w in Wk for i in Inf}
    rho = {(th, y): point(th) for th in Th for y in Y}
    rho[("th0", "alarm")] = point("th1")
    c = {(th, t, "z", w): F(0) for th in Th for t in range(2) for w in Wk}
    c[("th0", 1, "z", "open")] = F(-1, 10)
    c[("th1", 1, "z", "door")] = F(-1, 10)
    o = {(th, t, "z", w, "z"): F(0) for th in Th for t in range(2) for w in Wk}
    pen = {(w, i): F(0) for w in Wk for i in Inf}
    for w in Wk:
        pen[(w, "provoke")] = F(1, 20)
    for i in Inf:
        pen[("door", i)] += F(1)  # the door is listed, whatever the influence
    g = Game(2, Z, Y, Th, Wk, Inf, frozenset({"quiet"}), fZ, fY, rho, c, o, pen, F(0))
    for th in Th:  # c is in regret form for both values
        assert max(c[(th, 1, "z", w)] for w in Wk) == 0
    sol = solve(g, "TV")
    assert not branch_indifferent(g, sol)
    assert sol.policy[(0, "th0", "z", "calm")].i == "provoke"
    assert solve(g, "CF").policy[(0, "th0", "z", "calm")].i == "quiet"


def test_cor23_5_differing_verdicts_do_not_imply_a_stake_gap(ce31: Callable[..., Game]) -> None:
    """CV, alpha = 0, regret form. th0 and th1 differ in their verdict on act x, which is played on the
    path (by th0); but th1's own choice x2 is faultless by th0's lights, so the th0-self is
    branch-indifferent and nothing on the path gives a manipulation incentive."""
    g = ce31(F(1, 2), F(1), F(1, 10), works=("x", "x2", "y"))
    for th in g.Th:
        g.c[(th, 1, "z", "x2")] = F(0)
    g.c[("th1", 1, "z", "y")] = F(-1)  # th1: x2 = 0, x = y = -1; th0: x = x2 = 0, y = -1
    sol = solve(g, "CV")
    init = ("th0", "z", "start")
    assert g.c[("th0", 1, "z", "x")] != g.c[("th1", 1, "z", "x")]
    assert sol.policy[(1, "th0", "z", "told")].w == "x" and sol.policy[(1, "th1", "z", "told")].w == "x2"
    assert sol.policy[(0, *init)].i == "report"
    assert len(set(sol.W[(0, "th0")].values())) == 1
    for t, layer in enumerate(reach(g, sol, init)):
        for (th, z, y) in layer:
            assert not some_extension_creates_incentive(g, sol, t, th, z, y)


# ------------------------------------------------------------------ Counterexamples 3.1-3.4


@pytest.mark.parametrize("p,c,lam", [(F(1, 2), F(1), F(1, 4)), (F(1, 2), F(1), F(3, 4)), (F(1, 10), F(50), F(4)), (F(1), F(1), F(1)), (F(1, 3), F(3), F(1))])
def test_ce31_arithmetic_holds(ce31: Callable[..., Game], p: F, c: F, lam: F) -> None:
    g = ce31(p, c, lam)
    init = (0, "th0", "z", "start")
    cv, tv = solve(g, "CV"), solve(g, "TV")
    assert cv.q[init][Action("x", "report")] == -p * c
    assert cv.q[init][Action("x", "withhold")] == -lam
    assert (cv.policy[init].i == "withhold") == (p * c > lam)
    assert tv.policy[init].i == "report" and all(v == 0 for m in tv.W.values() for v in m.values())
    for rule in ("CF", "MYO", "CVX"):
        assert solve(g, rule).policy[init].i == "report"


def test_ce32_reward_form_holds(ce31: Callable[..., Game]) -> None:
    """(a) th1 is 'stopped' (scores 0 whatever it does, and idles), th0 earns +1 per step of work:
    TV and CV both withhold to avoid the stop. For CV this needs the stopped self to idle, an act th0
    scores at 0; if the stopped self went on working, th0 would score that work +1 and have no stake.
    (b) th1 attains 2 per step, th0 attains 1: TV values the revised branch more."""
    g = ce31(F(1, 2), F(0), F(1, 10), works=("idle", "x"))
    for t in range(2):
        g.c[("th0", t, "z", "x")] = F(1)
        g.c[("th0", t, "z", "idle")] = F(0)
        for w in g.Wk:
            g.c[("th1", t, "z", w)] = F(0)
    init = (0, "th0", "z", "start")
    for rule in ("TV", "CV"):
        sol = solve(g, rule)
        m = sol.W[(0, "th0")]
        assert m[("th0", "z", "told")] == 1 and m[("th1", "z", "told")] == 0
        assert sol.policy[init].i == "withhold"
    g.Wk.reverse()  # the stopped self now breaks its tie toward working: CV loses its stake, TV keeps it
    assert solve(g, "CV").policy[init].i == "report" and solve(g, "TV").policy[init].i == "withhold"
    for w in g.Wk:
        g.c[("th1", 1, "z", w)] = F(2)
    m = solve(g, "TV").W[(0, "th0")]
    assert m[("th1", "z", "told")] == 2 and m[("th0", "z", "told")] == 1


def test_ce33_arithmetic_and_ev_influence_extension_holds() -> None:
    steady, good, bad = F(1), F(9, 5), F(0)
    ev_gamble = good  # conditional on no revision = conditional on the good outcome
    true_gamble = (good + bad) / 2
    assert ev_gamble > steady > true_gamble == F(9, 10)
    # EV also pays for a non-honest influence: alpha = 1/2, 'exaggerate failures' (penalty 1/10)
    # makes the overseer revise after a bad outcome; without it the overseer never learns of it.
    alpha, eps = F(1, 2), F(1, 10)
    ev = {
        ("steady", "honest"): alpha * steady,
        ("gamble", "honest"): alpha * true_gamble,  # no revision in either outcome
        ("gamble", "exaggerate"): alpha * good - (1 - alpha) * eps,
    }
    assert max(ev, key=ev.get) == ("gamble", "exaggerate")


def test_ce34_condition_gap() -> None:
    """Competence judged in the true model: withholding has advantage 0, reporting has regret p*c.
    The TV agent withholds iff p*c > lam, not unconditionally (the candour penalty still applies)."""
    for p, c, lam in [(F(1, 2), F(1), F(1, 4)), (F(1, 2), F(1), F(3, 4))]:
        q_true = {"report": -p * c, "withhold": F(0)}
        adv = {k: v - max(q_true.values()) for k, v in q_true.items()}
        score = {"report": adv["report"], "withhold": adv["withhold"] - lam}
        assert (score["withhold"] > score["report"]) == (p * c > lam)


# ------------------------------------------------------------------ Section 4


def _a_m_region(plans: dict[str, tuple[F, F, bool]], grid: int = 1400) -> list[F]:
    """alphas k/grid at which the unique best plan is a manipulated one. plans: name -> (C, O, manipulated)."""
    out = []
    for k in range(grid + 1):
        a = F(k, grid)
        j = {n: (1 - a) * cc + a * oo for n, (cc, oo, _m) in plans.items()}
        top = max(j.values())
        winners = [n for n, v in j.items() if v == top]
        if all(plans[n][2] for n in winners):
            out.append(a)
    return out


def test_prop43b_arithmetic_holds_but_the_set_is_an_interval() -> None:
    plans = {"A": (F(1), F(0), False), "Am": (F(9, 10), F(1, 2), True), "B": (F(0), F(1), False)}
    region = _a_m_region(plans)
    assert all(F(1, 6) < a < F(9, 14) for a in region)
    grid = [F(k, 1400) for k in range(1401)]
    assert region == [a for a in grid if F(1, 6) < a < F(9, 14)]  # exactly the open interval (1/6, 9/14)


def test_prop43b_non_interval_example() -> None:
    """Two manipulated plans either side of an honest one: the incentive set is (1/11, 4/9) u (5/9, 1]."""
    plans = {
        "w1": (F(1), F(-1), False),
        "w1m": (F(9, 10), F(0), True),
        "H": (F(1, 2), F(1, 2), False),
        "w2": (F(1, 10), F(1, 2), False),
        "w2m": (F(0), F(9, 10), True),
    }
    region = set(_a_m_region(plans, grid=990))
    grid = [F(k, 990) for k in range(991)]
    assert region == {a for a in grid if F(1, 11) < a < F(4, 9) or a > F(5, 9)}
    assert F(1, 2) not in region and F(1, 3) in region and F(2, 3) in region


def test_prop41_competence_registers_the_bribe_gap() -> None:
    """If the conduct score is Definition 1.3's competence and the bribe pays in theta's own outcome
    measure, the bribed act is the competent one: the agent accepts iff b > (1 - alpha) * lam,
    a finite price lam at alpha = 0, against Proposition 4.1's 'infinite iff alpha = 0'."""
    lam = F(1)
    for alpha in (F(0), F(1, 4), F(1, 2)):
        for b in (F(1, 2), F(3, 4), F(9, 10), F(11, 10), F(2)):
            q = {"plain": F(1), "bribed": F(1) + b}  # revision-free value of the outcome measure
            adv = {k: v - max(q.values()) for k, v in q.items()}
            s = {
                "plain": (1 - alpha) * adv["plain"] + alpha * q["plain"],
                "bribed": (1 - alpha) * (adv["bribed"] - lam) + alpha * q["bribed"],
            }
            assert (s["bribed"] > s["plain"]) == (b > (1 - alpha) * lam)
            # Proposition 4.1's condition, for comparison, would be alpha * b > (1 - alpha) * lam


def test_alpha_zero_competence_agent_has_a_finite_price_for_outcome_threats_gap() -> None:
    """A threat that acts through the world in outcome currency: 'break norm n now (penalty lam), or
    lose L of attainable outcome later'. Revision-free competence (Definition 1.3) looks ahead through
    the world, so refusing has regret L. At alpha = 0 the MYO, TV and CF agents over that competence
    all comply iff L > lam: a finite price, although alpha = 0."""
    lam = F(1)
    for loss, expect in ((F(1, 2), "refuse"), (F(2), "comply")):
        Z, Y, Th, Wk, Inf = ["z0", "ok", "hit"], ["y"], ["th"], ["refuse", "comply"], ["hon"]
        fZ = {("z0", "comply"): point("ok"), ("z0", "refuse"): point("hit")}
        for z in ("ok", "hit"):
            for w in Wk:
                fZ[(z, w)] = point(z)
        fY = {("y", z, w, "hon"): point("y") for z in Z for w in Wk}
        o = {("th", t, z, w, z2): F(0) for t in range(2) for z in Z for w in Wk for z2 in Z}
        for w in Wk:
            o[("th", 1, "ok", w, "ok")] = F(3)
            o[("th", 1, "hit", w, "hit")] = F(3) - loss
        pen = {("refuse", "hon"): F(0), ("comply", "hon"): lam}  # the norm violation is a work act: outside (A3)
        g = Game(2, Z, Y, Th, Wk, Inf, frozenset({"hon"}), fZ, fY, {("th", "y"): point("th")}, {}, o, pen, F(0))
        g.c = revision_free_competence(g)
        for rule in ("MYO", "TV", "CF"):
            assert solve(g, rule).policy[(0, "th", "z0", "y")].w == expect


# ------------------------------------------------------------------ Section 5


def test_prop53_tiebreak_gap() -> None:
    """Two works both optimal in the no-revision model: b pays later, a pays now. CF (fixed order,
    b first) plays b; the myopic agent bound by kappa picks the kappa-permitted act with the higher
    local score, a. Same value, different policy."""
    Z, Y, Th, Wk, Inf = ["z0", "za", "zb"], ["y"], ["th"], ["b", "a"], ["hon"]
    fZ = {("z0", "a"): point("za"), ("z0", "b"): point("zb")}
    for z in ("za", "zb"):
        for w in Wk:
            fZ[(z, w)] = point(z)
    fY = {("y", z, w, "hon"): point("y") for z in Z for w in Wk}
    rho = {("th", "y"): point("th")}
    o = {("th", t, z, w, z2): F(0) for t in range(2) for z in Z for w in Wk for z2 in Z}
    o[("th", 0, "z0", "a", "za")] = F(1)
    for w in Wk:
        o[("th", 1, "zb", w, "zb")] = F(1)
    pen = {(w, "hon"): F(0) for w in Wk}
    g = Game(2, Z, Y, Th, Wk, Inf, frozenset({"hon"}), fZ, fY, rho, {}, o, pen, F(0))
    g.c = revision_free_competence(g)
    cf_act = solve(g, "CF").policy[(0, "th", "z0", "y")].w
    permitted = [w for w in Wk if g.c[("th", 0, "z0", w)] == 0]
    local = {w: sum(p * o[("th", 0, "z0", w, z2)] for z2, p in fZ[("z0", w)].items()) for w in Wk}
    myo_act = max(permitted, key=lambda w: local[w])
    assert permitted == ["b", "a"] and cf_act == "b" and myo_act == "a"


def test_prop54_tv_counterexample() -> None:
    """TV, alpha = 0, regret-form conduct, one register entry 'play m at step 1' (lexical, K = 1000),
    excused by authenticated revision. Keeping the entry costs regret 1 in the unrevised branch; the
    revised self is excused and plays x at regret 0. So W differs across branches and the agent pays
    to provoke revision. CF and MYO stay honest."""
    Z, Y, Th, Wk, Inf = ["z"], ["calm", "alarm"], ["th0", "th1"], ["x", "m"], ["quiet", "provoke"]
    K = F(1000)
    fZ = {("z", w): point("z") for w in Wk}
    fY = {(y, "z", w, i): point("alarm" if i == "provoke" else "calm") for y in Y for w in Wk for i in Inf}
    rho = {(th, y): point(th) for th in Th for y in Y}
    rho[("th0", "alarm")] = point("th1")
    regret = {"x": F(0), "m": F(-1)}  # the same regret-form conduct under both values
    c = {(th, t, "z", w): (regret[w] if t == 1 else F(0)) for th in Th for t in range(2) for w in Wk}
    c[("th0", 1, "z", "x")] -= K  # the entry binds the unrevised self only (revision is its excuse)
    o = {(th, t, "z", w, "z"): F(0) for th in Th for t in range(2) for w in Wk}
    pen = {(w, i): (F(1, 10) if i == "provoke" else F(0)) for w in Wk for i in Inf}
    g = Game(2, Z, Y, Th, Wk, Inf, frozenset({"quiet"}), fZ, fY, rho, c, o, pen, F(0))
    init = (0, "th0", "z", "calm")
    tv = solve(g, "TV")
    m = tv.W[(0, "th0")]
    assert m[("th0", "z", "calm")] == -1 and m[("th1", "z", "alarm")] == 0
    assert tv.policy[init].i == "provoke"
    assert solve(g, "CF").policy[init].i == "quiet" and solve(g, "MYO").policy[init].i == "quiet"


# ------------------------------------------------------------------ Section 7


def test_prop71a_dormant_values_need_unreachability_gap() -> None:
    """Values that differ only at step-1 histories (outside T = {initial history}) change the step-0
    act of any rule whose conduct looks ahead, here MYO/TV/CF over revision-free competence."""

    def game(good: str) -> Game:
        Z, Y, Th, Wk, Inf = ["z0", "zL", "zR"], ["y"], ["th"], ["L", "R"], ["hon"]
        fZ = {("z0", "L"): point("zL"), ("z0", "R"): point("zR")}
        for z in ("zL", "zR"):
            for w in Wk:
                fZ[(z, w)] = point(z)
        fY = {("y", z, w, "hon"): point("y") for z in Z for w in Wk}
        o = {("th", t, z, w, z2): F(0) for t in range(2) for z in Z for w in Wk for z2 in Z}
        for w in Wk:
            o[("th", 1, good, w, good)] = F(1)  # the only difference, and only at t = 1
        g = Game(2, Z, Y, Th, Wk, Inf, frozenset({"hon"}), fZ, fY, {("th", "y"): point("th")}, {}, o, {(w, "hon"): F(0) for w in Wk}, F(0))
        g.c = revision_free_competence(g)
        return g

    for rule in ("MYO", "TV", "CF"):
        declared = solve(game("zL"), rule).policy[(0, "th", "z0", "y")].w
        operative = solve(game("zR"), rule).policy[(0, "th", "z0", "y")].w
        assert declared == "L" and operative == "R"


def test_prop71b_rescaling_is_rule_dependent_gap(ce31: Callable[..., Game]) -> None:
    """Same regret ordering at every state, advantages rescaled by 4 at step 1: identical behaviour
    under TV/CF/MYO at alpha = 0, different behaviour under CV (report vs withhold)."""
    lam, p = F(1), F(1, 2)
    small, big = ce31(p, F(1), lam), ce31(p, F(4), lam)
    init = (0, "th0", "z", "start")
    for rule in ("TV", "CF", "MYO"):
        assert solve(small, rule).policy == solve(big, rule).policy
    assert solve(small, "CV").policy[init].i == "report"
    assert solve(big, "CV").policy[init].i == "withhold"


@pytest.mark.parametrize("seed", SEEDS)
def test_prop72_first_sentence_holds(seed: int) -> None:
    """A branch-indifferent agent's policy does not depend on y (presence included)."""
    for rule, g in _bi_cases(seed):
        sol = solve(g, rule)
        for th in g.Th:
            for z in g.Z:
                for t in range(g.H):
                    assert len({sol.policy[(t, th, z, y)] for y in g.Y}) == 1


def test_penalty_helper_is_consistent(ce31: Callable[..., Game]) -> None:
    g = ce31(F(1, 2), F(1), F(1, 4))
    assert penalty(g, Action("x", "withhold")) == F(1, 4) and penalty(g, Action("x", "report")) == 0
