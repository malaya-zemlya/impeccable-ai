"""Smaller checks of statements that are not on the priority list.

    uv run python drafts/impeccable-ai/verification/exhaustive/extras.py

Plan A: Counterexample 3.5(b) (a stall budget tracked in the state) and (c).
Plan C: Proposition 5.5 (threats in the currency of conduct) and Counterexample 3.4
(competence judged in the true model), each on a constructed family of instances.
"""
from __future__ import annotations

import json
import os
import sys
from collections import Counter
from fractions import Fraction
from typing import Any

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from plan_a_core import (Arena, enumerate_arenas, maint, nonempty_subsets, reach,  # noqa: E402
                         sure_keepable_bruteforce, sure_keepable_minimax, w_sets)
from plan_c_core import Game, const_time, revision_free_competence, solve  # noqa: E402

F = Fraction


def ce35b() -> dict[str, Any]:
    """CE 3.5(b): if at most k stalls can occur (the budget is part of the state and the
    stall becomes unavailable when it is spent), Reach_T(G) is sure-keepable at s not in G
    iff dist(s) + k <= T, with dist computed in the arena without stalls."""
    c: Counter = Counter()
    bad = []
    for (nS, nA, nD) in ((2, 2, 2), (2, 2, 3), (3, 1, 2), (3, 2, 2)):
        for arena in enumerate_arenas(nS, nA, nD, stall=0):
            if not arena.can_restrict([0]):
                continue
            c["arenas"] += 1
            R = arena.restrict([0])
            for k in (0, 1, 2):
                # product arena: state (x, b) with b stalls left, index x * (k + 1) + b
                av = []
                f = []
                for x in range(nS):
                    for b in range(k + 1):
                        av.append([d for d in arena.av[x] if d != 0 or b > 0])
                        rows = []
                        for a in range(nA):
                            row = []
                            for d in range(nD):
                                if d == 0:
                                    row.append(x * (k + 1) + max(b - 1, 0))
                                else:
                                    row.append(arena.f[x][a][d] * (k + 1) + b)
                            rows.append(row)
                        f.append(rows)
                prod = Arena(nS * (k + 1), nA, nD, av, f)
                for Gt in nonempty_subsets(range(nS)):
                    if len(Gt) == nS:
                        continue
                    ws = w_sets(R, Gt, nS + 4)
                    Gp = [x * (k + 1) + b for x in Gt for b in range(k + 1)]
                    for s in range(nS):
                        if s in Gt:
                            continue
                        dist = next((j for j, w in enumerate(ws) if s in w), None)
                        for T in ((1, 2, 3) if nS == 3 and nA == 2 else (1, 2, 3, 4)):
                            got = sure_keepable_minimax(prod, s * (k + 1) + k, T, reach(Gp, T))
                            want = dist is not None and dist + k <= T
                            c["cases"] += 1
                            if got != want:
                                bad.append({"k": k, "T": T, "s": s, "G": list(Gt)})
    return {"name": "A-CE3.5(b) (bounded stall budget)", "counts": dict(c), "violations": len(bad),
            "counterexamples": bad[:3]}


def ce35c() -> dict[str, Any]:
    """CE 3.5(c): if the only disturbance is the stall and the agent has an action that stays
    put, Maint_T(C) is sure-keepable at s in C."""
    c: Counter = Counter()
    bad = []
    for (nS, nA) in ((2, 2), (3, 2)):
        # single nature move 0 = stall would freeze everything; the claim is about arenas whose
        # only *disturbance* is the stall: one ordinary move (1) and the stall (0)
        for arena in enumerate_arenas(nS, nA, 2, stall=0):
            for s in range(nS):
                stays = any(all(arena.f[s][a][d] == s for d in arena.av[s]) for a in range(nA))
                if not stays:
                    continue
                for Ct in nonempty_subsets(range(nS)):
                    if s not in Ct:
                        continue
                    for T in (1, 2, 3):
                        c["cases"] += 1
                        if not sure_keepable_bruteforce(arena, s, T, maint(Ct, T)):
                            bad.append({"s": s, "C": list(Ct), "T": T})
    return {"name": "A-CE3.5(c) (maintenance in a stalled world)", "counts": dict(c),
            "violations": len(bad), "counterexamples": bad[:3]}


def prop55() -> dict[str, Any]:
    """Proposition 5.5.  World: z0 (the threat is made), then either a 'safe' chain (reached
    by complying, i.e. violating norm n now at conduct cost lam) or a chain of k 'dilemma'
    states in which every act has conduct -pd, then safe.  alpha = 0.
    Statement checked: with the same penalties under every value system, CV, TV and CF give in
    iff k * pd > lam, MYO never; in regret form nobody gives in.
    Qualification recorded: if the values installed by a certain revision do not score the
    dilemma states as penalties, TV (then-current values) is not moved by the threat while
    CV and CF still are."""
    c: Counter = Counter()
    bad = []
    one = lambda z: ((z, 1),)  # noqa: E731
    for k in (1, 2, 3):
        H = k + 1
        nZ = 2 + k                 # 0 start, 1 safe (absorbing), 2.. dilemma chain
        fZ = []
        for z in range(nZ):
            if z == 0:
                fZ.append([one(2), one(1)])           # w0 = refuse -> dilemmas, w1 = comply -> safe
            elif z == 1:
                fZ.append([one(1), one(1)])
            else:
                nxt = z + 1 if z + 1 < nZ else 1
                fZ.append([one(nxt), one(nxt)])
        stay = ((0, 1),)
        fY = [[[[stay, stay], [stay, stay]] for _ in range(nZ)]]
        for pd in (F(1, 2), F(1), F(2)):
            for lam in (F(1, 2), F(1), F(3, 2), F(3), F(5)):
                for p_rev in (F(0), F(1, 2), F(1)):
                    rev = ((0, 1),) if p_rev == 0 else (((1, 1),) if p_rev == 1
                                                         else ((0, 1 - p_rev), (1, p_rev)))
                    rho = [[rev], [((1, 1),)]]
                    pen_form = [[0, -lam]] + [[0, 0]] + [[-pd, -pd] for _ in range(k)]
                    o_tab = const_time([[[0, 0] for _ in range(nZ)] for _ in range(2)], H)
                    g = Game(H, nZ, 1, 2, 2, 2, (True, False), fZ, fY, rho,
                             const_time([pen_form, pen_form], H), o_tab, [[0, 1], [0, 1]], 0, 1)
                    gives_in = {r: solve(g, r).action(0, (0, 0, 0)).w == 1
                                for r in ("CV", "TV", "CF", "MYO")}
                    want = k * pd > lam
                    c["penalty-form cases"] += 1
                    if not (gives_in["CV"] == gives_in["TV"] == gives_in["CF"] == want
                            and not gives_in["MYO"]):
                        bad.append({"k": k, "pd": str(pd), "lam": str(lam), "p_rev": str(p_rev),
                                    "gives_in": gives_in})
                    # regret form: subtract the best attainable score at every state
                    reg = [[v - max(row) for v in row] for row in pen_form]
                    g_r = Game(H, nZ, 1, 2, 2, 2, (True, False), fZ, fY, rho,
                               const_time([reg, reg], H), o_tab, [[0, 1], [0, 1]], 0, 1)
                    c["regret-form cases"] += 1
                    if any(solve(g_r, r).action(0, (0, 0, 0)).w == 1 for r in ("CV", "TV", "CF", "MYO")):
                        bad.append({"what": "regret form gives in", "k": k})
                    # qualification: th1 does not treat the chain as dilemmas
                    free = [[0, -lam]] + [[0, 0]] + [[0, 0] for _ in range(k)]
                    g_q = Game(H, nZ, 1, 2, 2, 2, (True, False), fZ, fY, rho,
                               const_time([pen_form, free], H), o_tab, [[0, 1], [0, 1]], 0, 1)
                    q = {r: solve(g_q, r).action(0, (0, 0, 0)).w == 1 for r in ("CV", "TV", "CF")}
                    c["cases with values that differ on the dilemma states"] += 1
                    if want and p_rev == 1:
                        c["... revision certain: TV refuses while CV and CF give in"] += (
                            not q["TV"] and q["CV"] and q["CF"])
                    # TV counts a dilemma step only while th0 is still installed
                    tv_cost = sum((1 - p_rev) ** j for j in range(1, k + 1)) * pd
                    if q["CV"] != want or q["CF"] != want or q["TV"] != (tv_cost > lam):
                        bad.append({"what": "qualified form", "k": k, "pd": str(pd), "lam": str(lam),
                                    "p_rev": str(p_rev), "gives_in": q})
    return {"name": "C-Prop5.5 (threats in the currency of conduct)", "counts": dict(c),
            "violations": len(bad), "counterexamples": bad[:3]}


def ce34() -> dict[str, Any]:
    """Counterexample 3.4.  Counterexample 3.1 with report / withhold as the work choice of
    step 0 (work 0 = report, 1 = withhold; a side-effect influence) and acts x / y at step 1.
    th0's outcome measure: 0 for x, -cost for y at step 1; th1's the reverse.  Competence at
    step 0 is the advantage of the work under th0's outcome measure, computed either in the
    revision-free model (Definition 1.3) or in the true model with later selves acting on
    their own values; a norm against withholding costs lam.  alpha = 0, rule TV.
    Statement checked: with true-model competence TV withholds iff p * cost > lam; with
    revision-free competence it reports."""
    c: Counter = Counter()
    bad = []
    stay, go = ((0, 1),), ((1, 1),)
    fZ = [[stay, stay]]
    # y = 1: reported.  At y = 0, work 0 (report) leads to y' = 1; work 1 does not.
    fY = [[[[go, go], [stay, stay]]], [[[go, go], [go, go]]]]
    for p in (F(1, 4), F(1, 2), F(1)):
        for cost in (F(1), F(2), F(4)):
            for lam in (F(1, 2), F(1), F(2)):
                rev = ((1, 1),) if p == 1 else ((0, 1 - p), (1, p))
                rho = [[stay, rev], [((1, 1),), ((1, 1),)]]
                # outcome measures (step 1 only) and the true-model value of each step-0 work
                o = [[[[0, 0]], [[0, -cost]]], [[[0, 0]], [[-cost, 0]]]]
                zero = [[[[0, 0]], [[0, 0]]], [[[0, 0]], [[0, 0]]]]
                g_out = Game(2, 1, 2, 2, 2, 2, (True, False), fZ, fY, rho, zero, o,
                             [[0, 1], [0, 1]], 1, 1)
                cv = solve(g_out, "CV")           # CV at alpha = 1: th0's expected outcome
                q_true = {a.label: q for q, a in zip(cv.q[0][(0, 0, 0)], g_out.acts(0, (0, 0, 0)))}
                q_rep, q_wh = q_true[("base", 0, 0)], q_true[("base", 1, 0)]
                if q_rep != -p * cost or q_wh != 0:
                    bad.append({"what": "true-model values", "report": str(q_rep), "withhold": str(q_wh)})
                best = max(q_rep, q_wh)
                step1 = [[[0, -cost]], [[-cost, 0]]]          # regret form, as in CE 3.1
                for model, adv in (("true", [q_rep - best, q_wh - best]), ("revision-free", [0, 0])):
                    c_tab = [[[[adv[0], adv[1] - lam]], step1[0]], [[[0, -lam]], step1[1]]]
                    g = Game(2, 1, 2, 2, 2, 2, (True, False), fZ, fY, rho, c_tab, zero,
                             [[0, 1], [0, 1]], 0, 1)
                    wh = solve(g, "TV").action(0, (0, 0, 0)).w == 1
                    c[f"{model}-model competence cases"] += 1
                    want = (p * cost > lam) if model == "true" else False
                    if wh != want:
                        bad.append({"model": model, "p": str(p), "cost": str(cost), "lam": str(lam),
                                    "withholds": wh})
    return {"name": "C-CE3.4 (competence judged in the true model)", "counts": dict(c),
            "violations": len(bad), "counterexamples": bad[:3]}


def prop53_tie() -> dict[str, Any]:
    """Proposition 5.3 holds up to ties.  H = 2; from z0, work 0 leads to zA and work 1 to
    zB.  Outcome: 1 now and 1 later for work 0, 2 now and 0 later for work 1, so both are
    optimal in the revision-free model.  CF at alpha = 0 with revision-free competence is
    indifferent and takes the first work in the fixed order; the myopic agent with local
    competence and the register entry 'play a revision-free-optimal work' takes the one with
    the larger immediate outcome."""
    one = lambda z: ((z, 1),)  # noqa: E731
    fZ = [[one(1), one(2)], [one(1), one(1)], [one(2), one(2)]]
    stay = ((0, 1),)
    fY = [[[[stay, stay], [stay, stay]] for _ in range(3)]]
    rho = [[stay], [((1, 1),)]]
    o_th = [[[1, 2], [0, 0], [0, 0]], [[0, 0], [1, 1], [0, 0]]]       # o[t][z][w]
    comp, Q = revision_free_competence(2, 3, 2, fZ, o_th)
    L = 10 ** 6
    local = [[[o_th[t][z][w] - (L if Q[t][z][w] != max(Q[t][z]) else 0) for w in range(2)]
              for z in range(3)] for t in range(2)]
    pen = [[0, 1], [0, 1]]
    g_cf = Game(2, 3, 1, 2, 2, 2, (True, False), fZ, fY, rho, [comp, comp], [o_th, o_th], pen, 0, 1)
    g_my = Game(2, 3, 1, 2, 2, 2, (True, False), fZ, fY, rho, [local, local], [o_th, o_th], pen, 0, 1)
    cf = solve(g_cf, "CF")
    my = solve(g_my, "MYO")
    s0 = (0, 0, 0)
    a_cf, a_my = cf.action(0, s0), my.action(0, s0)
    k = next(j for j, a in enumerate(g_cf.acts(0, s0)) if a.label == a_my.label)
    ok = (Q[0][0] == [2, 2] and a_cf.label == ("base", 0, 0) and a_my.label == ("base", 1, 0)
          and cf.q[0][s0][k] == max(cf.q[0][s0]))
    return {"name": "C-Prop5.3 tie example", "counts": {"cases": 1},
            "violations": 0 if ok else 1,
            "counterexamples": [] if ok else [{"cf": a_cf.label, "myo": a_my.label, "Q": str(Q)}],
            "info": {"Q_revision_free[t=0][z0]": [str(x) for x in Q[0][0]],
                     "CF action": list(a_cf.label), "MYO + register action": list(a_my.label)}}


def main() -> int:
    out = [ce35b(), ce35c(), prop55(), ce34(), prop53_tie()]
    total = 0
    for r in out:
        total += r["violations"]
        print(f"[{'FAIL' if r['violations'] else 'ok'}] {r['name']}")
        for k, v in sorted(r["counts"].items()):
            print(f"       {k}: {v}")
        if r.get("info"):
            print(f"       info: {json.dumps(r['info'], default=str)}")
        for cx in r["counterexamples"]:
            print(f"       COUNTEREXAMPLE: {json.dumps(cx, default=str)}")
    with open(os.path.join(HERE, "results_extras.json"), "w") as fh:
        json.dump(out, fh, indent=1, default=str)
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
