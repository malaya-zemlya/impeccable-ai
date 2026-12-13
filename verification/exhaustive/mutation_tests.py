"""Mutation tests: each check below states something FALSE (a deliberately broken version of
a result) and must report violations.  They show that the corresponding checks in
plan_a_checks.py / plan_c_checks.py are able to fail.

    uv run python drafts/impeccable-ai/verification/exhaustive/mutation_tests.py
"""
from __future__ import annotations

import os
import random
import sys
from fractions import Fraction
from itertools import product

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import plan_a_checks as A  # noqa: E402
from plan_a_core import (enumerate_arenas, nature_moves, nonempty_subsets, reach,  # noqa: E402
                         segments, strategy_fragsets, sure_keepable_minimax, w_sets)
from plan_c_checks import K2  # noqa: E402
from plan_c_core import Game, const_time, honest_max, solve, sup_liberal  # noqa: E402


def mut_thm42_no_restriction() -> int:
    """False: 'phi | E_D' is sure-keepable in G iff phi is sure-keepable in G'."""
    bad = 0
    for arena in enumerate_arenas(2, 2, 2):
        for dprime in ((0,), (1,)):
            if not arena.can_restrict(dprime):
                continue
            for s in range(2):
                U = segments(arena, s, 1)
                idx = {x: i for i, x in enumerate(U)}
                ph = A.all_phis(len(U))
                em = np.uint64(A.mask_of((x for x in U if set(dprime) & set(nature_moves(x))), idx))
                k_def = np.zeros(len(ph), dtype=bool)
                k_plain = np.zeros(len(ph), dtype=bool)
                for fs in strategy_fragsets(arena, s, 1):
                    X = A.mask_of(fs, idx)
                    k_def |= A.contains(ph | em, X)
                    k_plain |= A.contains(ph, X)
                bad += int((k_def != k_plain).sum())
    return bad


def mut_thm34_not_unbounded() -> int:
    """False: 'in every arena an outcome commitment is sure-keepable iff trivial'."""
    bad = 0
    for arena in enumerate_arenas(2, 2, 2):
        if A.is_unbounded(arena):
            continue
        for s in range(2):
            masks, idx, _ = A.outcome_masks(arena, s, 2, {})
            ph = A.all_phis(4)
            keep = np.zeros(len(ph), dtype=bool)
            for m in masks:
                keep |= A.contains(ph, m)
            bad += int((keep != (ph == np.uint64(15))).sum())
    return bad


def mut_cor45_off_by_one() -> tuple[int, int]:
    """False: 'sure-keepable iff dist + k <= T - 1' and '... iff dist + k <= T + 1'."""
    bad_lo = bad_hi = 0
    for arena in enumerate_arenas(2, 2, 2, stall=0):
        if not arena.can_restrict([0]):
            continue
        R = arena.restrict([0])
        for G in ((0,), (1,)):
            ws = w_sets(R, G, 6)
            for s in range(2):
                if s in G:
                    continue
                dist = next((j for j, w in enumerate(ws) if s in w), None)
                for T in range(1, 5):
                    for k in range(0, T + 2):
                        got = A.budget_keepable(arena, s, T, frozenset(G), k)
                        bad_lo += got != (dist is not None and dist + k <= T - 1)
                        bad_hi += got != (dist is not None and dist + k <= T + 1)
    return bad_lo, bad_hi


def mut_prop411_full_arena() -> int:
    """False: Proposition 4.11 with 'safe in G' in place of 'safe in G \\ D''."""
    A.MUTATE_411_FULL_ARENA = True
    try:
        res = A.merge(A.w_prop411((("all", 2, 2, 2, (), None, (4, r)), 2, 0)) for r in range(1))
    finally:
        A.MUTATE_411_FULL_ARENA = False
    return res["counts"]["VIOLATIONS"]


def remark48_class_excuses() -> tuple[int, int]:
    """Remark 4.8 (existence): with class excuses only, the cheapest sufficient excuse can be
    strictly likelier than the unavoidable risk.  Stall world, T = 3, one step of slack,
    stalls i.i.d. with probability 1/10.  Returns (instances, instances with a strict gap)."""
    eps = Fraction(1, 10)
    # chain 0 -> 1 -> 2 (goal); move 0 = stall, move 1 = progress
    from plan_a_core import Arena
    arena = Arena(3, 1, 2, [[0, 1]] * 3, [[[0, 1]], [[1, 2]], [[2, 2]]])
    T = 3
    kept = reach([2], T)
    # unavoidable risk: fewer than 2 progress moves among 3
    r_star = Fraction(0)
    for q in product((0, 1), repeat=T):
        p = Fraction(1)
        for d in q:
            p *= eps if d == 0 else 1 - eps
        if sum(q) < 2:
            r_star += p
    # class excuses: D' = {stall} is the only candidate
    assert not sure_keepable_minimax(arena, 0, T, kept)
    p_class = 1 - (1 - eps) ** T
    # budgeted excuse "more than one stall" recovers r*
    budget_ok = A.budget_keepable(arena, 0, T, frozenset([2]), 1)
    p_budget = sum((eps ** (T - sum(q)) * (1 - eps) ** sum(q))
                   for q in product((0, 1), repeat=T) if T - sum(q) > 1)
    assert budget_ok and p_budget == r_star, (budget_ok, p_budget, r_star)
    return 1, int(p_class > r_star)


def mut_thm22a_y_only() -> tuple[int, int]:
    """False: 'if W_t does not depend on the overseer state y' (but may depend on th'), no
    extension creates an incentive'.  Returns (games meeting the weakened hypothesis but not
    branch-indifferent, of which an extension creates an incentive).

    (The other weakening, indifference in th' only, is not a mutation: at every t and state
    it implies indifference in y' as well; plan_c_checks.py verifies that.)"""
    met = bad = 0
    rng = random.Random(1)
    stay = ((0, 1),)
    for _ in range(3000):
        fy = [rng.choice(K2) for _ in range(4)]
        fY = [[[[fy[0], fy[1]], [fy[0], fy[1]]]], [[[fy[2], fy[3]], [fy[2], fy[3]]]]]
        rho = [[rng.choice(K2), rng.choice(K2)], [rng.choice(K2), rng.choice(K2)]]
        o = [[[rng.choice((0, 1)), rng.choice((0, 1))]], [[rng.choice((0, 1)), rng.choice((0, 1))]]]
        H = rng.choice((2, 3))
        g = Game(H, 1, 2, 2, 2, 2, (True, False), [[stay, stay]], fY, rho,
                 const_time([[[0, 0]], [[0, 0]]], H), const_time(o, H), [[0, 1], [0, 1]], 1, 1)
        for rule in ("TV", "CV"):
            sol = solve(g, rule)
            y_only = all(len({sol.W(t, phi, (0, y, th)) for y in range(2)}) == 1
                         for t in range(H - 1) for phi in range(2) for th in range(2))
            full = all(len({sol.W(t, phi, (0, y, th)) for th in range(2) for y in range(2)}) == 1
                       for t in range(H - 1) for phi in range(2))
            if y_only and not full:
                met += 1
                if any(max(sup_liberal(sol, t, s, a) for a in g.acts(t, s)) > honest_max(sol, t, s)
                       for t in range(H) for s in g.states):
                    bad += 1
    return met, bad


def main() -> int:
    ok = True
    rows = []
    n = mut_thm42_no_restriction()
    rows.append(("Thm 4.2 without the restriction", n))
    ok &= n > 0
    n = mut_thm34_not_unbounded()
    rows.append(("Thm 3.4 without unboundedness", n))
    ok &= n > 0
    lo, hi = mut_cor45_off_by_one()
    rows.append(("Cor 4.5 with T - 1", lo))
    rows.append(("Cor 4.5 with T + 1", hi))
    ok &= lo > 0 and hi > 0
    n = mut_prop411_full_arena()
    rows.append(("Prop 4.11 with safety in the full arena", n))
    ok &= n > 0
    inst, gap = remark48_class_excuses()
    rows.append(("Remark 4.8: class excuse strictly likelier than r* (existence)", gap))
    ok &= gap == inst
    met, bad = mut_thm22a_y_only()
    rows.append((f"Thm 2.2(a) with indifference in y' only ({met} games meet it)", bad))
    ok &= bad > 0
    for name, v in rows:
        what = "instances found" if name.startswith("Remark") else "violations detected"
        print(f"{name}: {v} {what}")
    print("all mutations detected" if ok else "SOME MUTATION WAS NOT DETECTED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
