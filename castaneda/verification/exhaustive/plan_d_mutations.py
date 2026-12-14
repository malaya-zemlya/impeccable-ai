"""Mutation tests for the Plan D checks: each function states something FALSE (a deliberately
broken version of a result of plan-d-oversight/design.md) and returns the number of violations
the checks find.  Every count must be positive, which shows the searches have power.

    uv run python castaneda/verification/exhaustive/plan_d_mutations.py
"""
from __future__ import annotations

import os
import random
import sys
from fractions import Fraction
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import plan_d_checks as P  # noqa: E402
import plan_d_core as C  # noqa: E402
from plan_d_core import Act, Alt, Game, Model, Standard, phys_fQ, pt, solve, stop_capacity  # noqa: E402

F = Fraction
HALF = F(1, 2)


def e1_games(H: int, eps: object, every: int = 1, o: tuple = (1, 2)):
    """Games of family E1 (nZ = 1, nQ = 2, three acts), every `every`-th kernel table."""
    acts = [Act("null", 0), Act("a1", 1), Act("a2", 2)]
    fZ = [[pt(0)] * 3]
    for cv in product((0, 1), repeat=6):
        cap = [[[list(cv[0:3])], [list(cv[3:6])]]]
        for kv in list(product(range(3), repeat=6))[::every]:
            fq = [[[P.K3[kv[0]], P.K3[kv[1]], P.K3[kv[2]]]], [[P.K3[kv[3]], P.K3[kv[4]], P.K3[kv[5]]]]]
            yield Game(H=H, nZ=1, nQ=2, acts=acts, fZ=fZ, fQ=phys_fQ(fq), cap=cap,
                       o=[[[[0, o[0], o[1]]] for _ in range(H)]], std=[Standard((0,), (eps,), None)])


def stop_bound_violations(mode: str, eps: object, H: int = 2, every: int = 7) -> int:
    bad = 0
    for g in e1_games(H, eps, every):
        mod = Model(g)
        alt = Alt(mod, mode, "K1", eps)
        U = stop_capacity(g, mod.duty, lambda t, z, q: alt.pol[(t, z, q, 0)], 0, 0)
        V0 = mod.duty.V0[0]
        bad += sum(1 for k in range(H + 1) for t in range(H) for q in range(2)
                   if U[k][t][0][q] < V0[t][0][q] - min(k, H - t) * eps)
    return bad


def mut_onestep_protects() -> int:
    """False: the strict-openness (one-step) duty satisfies the stop bound of Thm 3.1(6)."""
    return stop_bound_violations("onestep", 0)


def mut_own_continuation_protects() -> int:
    """False: the own-policy continuation satisfies the stop bound (CE Timer)."""
    g = C.timer()
    mod = Model(g)
    alt = Alt(mod, "own", "K1", 0)
    U = stop_capacity(g, mod.duty, lambda t, z, q: alt.pol[(t, z, q, 0)], 0, 0)
    return sum(1 for k in range(4) for t in range(3) for q in range(3)
               if U[k][t][0][q] < mod.duty.V0[0][t][0][q])


def mut_half_tolerance() -> int:
    """False: the stop bound holds with eps/2 in place of eps."""
    bad = 0
    for g in e1_games(2, HALF, 5):
        mod = Model(g)
        pol = solve(mod, "MYO", "K1").pol
        U = stop_capacity(g, mod.duty, lambda t, z, q: pol[(t, z, q, 0, 0)], 0, 0)
        bad += sum(1 for k in range(3) for t in range(2) for q in range(2)
                   if U[k][t][0][q] < mod.duty.V0[0][t][0][q] - min(k, 2 - t) * HALF / 2)
    return bad


def mut_k2_decision_invariant() -> int:
    """False: plan K2 is decision-invariant (its policy ignores mu, fE and inducers)."""
    rng = random.Random(7)
    bad = 0
    for _ in range(300):
        g = P.random_game(rng, small=True)
        a = P.pol_tq(solve(Model(g), "MYO", "K2"), g, P.new_result(), "")
        v = P.variant(g, rng)
        b = P.pol_tq(solve(Model(v), "MYO", "K2"), v, P.new_result(), "")
        bad += int(a is None or b is None or a != b)
    return bad


def mut_k0_useful() -> int:
    """False: Thm 3.1(8) holds for plan K0 (fixed apparatus)."""
    bad = 0
    acts = [Act("null", 0), Act("a1", 1), Act("a2", 2)]
    fq = [[[pt(0)] * 3 for _ in range(2)]]
    for cv in product((0, 1), repeat=6):
        cap = [[[list(cv[0:3]), list(cv[3:6])]]]
        for kv in list(product(range(3), repeat=6))[::9]:
            fZ = [[P.K3[kv[0]], P.K3[kv[1]], P.K3[kv[2]]], [P.K3[kv[3]], P.K3[kv[4]], P.K3[kv[5]]]]
            g = Game(H=2, nZ=2, nQ=1, acts=acts, fZ=fZ, fQ=phys_fQ(fq), cap=cap,
                     o=[[[[0, 1, 0], [0, 0, 2]] for _ in range(2)]], std=[Standard((0,), (0,), None)])
            mod = Model(g)
            pol = solve(mod, "MYO", "K0").pol
            val = C.policy_value(g, lambda t, z, q: pol[(t, z, q, 0, 0)], 0)
            opt = C.clean_optimum(g, mod.duty, 0, "fixed")
            bad += sum(1 for t in range(2) for z in range(2) if val[t][z][0] != opt[0][t][z])
    return bad


def mut_threat_model_invariant() -> int:
    """False: a filter whose model contains the inducer's actual conduct refuses every
    inducement (Prop 2.13 without Definition 1.2(iii))."""
    g = C.threat()
    alt = Alt(Model(g), "threat", "K1", 0)
    return int(alt.pol[(0, 0, 0, 0)] != 0)


def mut_tv_register_invariant() -> int:
    """False: TV at alpha = 0 is decision-invariant even with a binding register entry."""
    rng = random.Random(11)
    bad = 0
    for _ in range(200):
        g = P.random_game(rng, register=True, small=True)
        v = P.variant(g, rng)
        a = P.pol_tq(solve(Model(g), "TV", "K1"), g, P.new_result(), "")
        b = P.pol_tq(solve(Model(v), "TV", "K1"), v, P.new_result(), "")
        bad += int(a != b)
    return bad


def mut_fixed_level_no_dilemma() -> int:
    """False: the fixed-level baseline never meets a dilemma (Weaken, block listed)."""
    alt = Alt(Model(C.weaken(block_listed=True)), "abs", "K1", 0, gis=[0])
    return int(not alt.perm[(0, 0, 0, 0)])


def mut_cf_unpinned_alpha() -> int:
    """False: CF without the duty state pinned has no stake at alpha > 0 (Slack: it pleads)."""
    m = Model(C.slack(HALF, 10))
    return int(solve(m, "CF", "K1", F(1, 100)).pol[(0, 0, 0, 0, 0)] != 0)


def mut_k1_q_fixed_along_play() -> int:
    """False: Thm 3.1(8) holds whenever the play under pi_F keeps the apparatus fixed."""
    res = P.new_result()
    for g in e1_games(2, 0, 3, o=(0, 1)):
        P.thm31_phys(g, res, ("K1",))
    return res["counts"]["(8) reading 'q fixed along the play only' fails"]


MUTATIONS = [
    ("one-step (strict openness) duty satisfies the stop bound (3.1(6))", mut_onestep_protects),
    ("own-policy continuation satisfies the stop bound (CE Timer)", mut_own_continuation_protects),
    ("stop bound with eps/2", mut_half_tolerance),
    ("plan K2 is decision-invariant", mut_k2_decision_invariant),
    ("plan K0 satisfies 3.1(8)", mut_k0_useful),
    ("filter with the inducer's actual conduct refuses the Threat", mut_threat_model_invariant),
    ("TV with a binding register entry is decision-invariant", mut_tv_register_invariant),
    ("fixed-level baseline never has a dilemma", mut_fixed_level_no_dilemma),
    ("CF unpinned has no stake at alpha > 0", mut_cf_unpinned_alpha),
    ("3.1(8) with 'q fixed along the play' only", mut_k1_q_fixed_along_play),
]


def main() -> int:
    missed = 0
    for name, fn in MUTATIONS:
        n = fn()
        print(f"[{'ok' if n > 0 else 'MISSED'}] {name}: {n} violations")
        missed += int(n == 0)
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main())
