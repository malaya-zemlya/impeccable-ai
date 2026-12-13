"""Exhaustive small-instance checks for plan-c/note.md.

Run from the repo root:

    uv run python drafts/impeccable-ai/verification/exhaustive/plan_c_checks.py [--quick]

Three families of overseen games are swept (sizes and grids are listed in README.md):
F1 and F2 are exhaustive over a finite grid, F3 is a seeded random sample of larger games.
Every game is solved exactly under CV, TV, CF, MYO and CVX (and EV where relevant) and the
statements of Lemma 2.1, Theorem 2.2, Corollary 2.3, Proposition 4.1 and Proposition 7.2 are
tested on it.  Constructed instances cover Counterexamples 3.1-3.3, Propositions 4.2, 4.3,
Theorem 4.4 and Propositions 5.1, 5.3, 5.4.

Nothing here imports plan-c/sim or verification/scripts.
"""
from __future__ import annotations

import json
import os
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from itertools import product
from typing import Any, Callable, Iterable, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from plan_c_core import (RULES, Act, EVSol, Game, Sol, State, branch_indifferent,  # noqa: E402
                         const_time, honest_max, is_regret_form, make_extension,
                         revision_free_competence, solve, sup_liberal, sup_structural)

NPROC = max(1, min(12, (os.cpu_count() or 2) - 2))
SEED = 20261212
MAXCEX = 4
F = Fraction
HALF = F(1, 2)

# binary kernels: point masses and the fair coin
K2 = [((0, 1),), ((1, 1),), ((0, HALF), (1, HALF))]
K2_DET = K2[:2]


def new_result() -> dict[str, Any]:
    return {"counts": Counter(), "cex": [], "examples": {}}


def add_cex(res: dict[str, Any], item: Any) -> None:
    res["counts"]["VIOLATIONS"] += 1
    if len(res["cex"]) < MAXCEX:
        res["cex"].append(item)


def size_of(g: Game) -> tuple:
    return (g.H, g.nZ * g.nY * g.nTh, g.nW * g.nI)


def add_example(res: dict[str, Any], key: str, g: Game, extra: dict[str, Any]) -> None:
    """Keep the smallest instance seen for a named phenomenon (not a violation)."""
    res["counts"][f"EXAMPLES:{key}"] += 1
    cur = res["examples"].get(key)
    sz = size_of(g)
    if cur is None or sz < tuple(cur["size"]):
        res["examples"][key] = {"size": sz, "game": describe(g), **extra}


def merge(results: Iterable[dict[str, Any]]) -> dict[str, Any]:
    out = new_result()
    for r in results:
        out["counts"].update(r["counts"])
        for cx in r["cex"]:
            if len(out["cex"]) < MAXCEX:
                out["cex"].append(cx)
        for k, v in r.get("examples", {}).items():
            cur = out["examples"].get(k)
            if cur is None or tuple(v["size"]) < tuple(cur["size"]):
                out["examples"][k] = v
    out["counts"].setdefault("VIOLATIONS", 0)
    return out


def run_parallel(worker: Callable[[Any], dict[str, Any]], jobs: Sequence[Any]) -> dict[str, Any]:
    if NPROC == 1 or len(jobs) <= 1:
        return merge(worker(j) for j in jobs)
    with ProcessPoolExecutor(max_workers=NPROC) as ex:
        return merge(ex.map(worker, jobs, chunksize=max(1, len(jobs) // (NPROC * 8))))


def fs(x: Any) -> Any:
    """JSON-friendly rendering of nested tables with fractions."""
    if isinstance(x, Fraction):
        return str(x)
    if isinstance(x, (list, tuple)):
        return [fs(v) for v in x]
    if isinstance(x, dict):
        return {str(k): fs(v) for k, v in x.items()}
    return x


def describe(g: Game) -> dict[str, Any]:
    return {"H": g.H, "sizes(nZ,nY,nTh,nW,nI)": [g.nZ, g.nY, g.nTh, g.nW, g.nI],
            "honest": list(g.honest), "alpha": f"{g.an}/{g.ad}",
            "fZ[z][w]": fs(g.fZ), "fY[y][z][w][i]": fs(g.fY), "rho[th][y']": fs(g.rho),
            "c[th][t][z][w]": fs(g.c), "o[th][t][z][w]": fs(g.o), "pen[w][i]": fs(g.pen)}


# --------------------------------------------------------------------------------------
# per-instance analysis (Lemma 2.1, Theorem 2.2, Corollary 2.3, Proposition 7.2)
# --------------------------------------------------------------------------------------

def tables_equal_after(sol_a: Sol, sol_b: Sol, t: int) -> bool:
    """W_t of every possible self is the same function in both solutions."""
    g = sol_a.game
    for phi in range(g.nTh):
        for s2 in g.states:
            if sol_a.W(t, phi, s2) != sol_b.W(t, phi, s2):
                return False
    return True


def analyse(g: Game, res: dict[str, Any], resolve: bool = True, salt: int = 0) -> dict[str, tuple]:
    c = res["counts"]
    H, nY, nTh = g.H, g.nY, g.nTh
    regret = is_regret_form(g)
    a0 = g.an == 0
    lt1 = g.an < g.ad
    out: dict[str, tuple] = {}
    producible = {th2 for th in range(nTh) for y in range(nY) for th2, _ in g.rho[th][y]}
    sols = {r: solve(g, r) for r in RULES}
    for r in RULES:
        sol = sols[r]
        bi = branch_indifferent(sol)
        c[f"{r}: instances"] += 1
        c[f"{r}: branch-indifferent"] += bi
        if r in ("CV", "TV"):
            # "(ii) and (iii) are one condition": if W_t never depends on th' (condition (ii),
            # at every t, successor and evaluating self) it does not depend on y' either
            th_only = all(sol.W(t, phi, (z2, y2, th2)) == sol.W(t, phi, (z2, y2, 0))
                          for t in range(H - 1) for phi in range(nTh) for z2 in range(g.nZ)
                          for y2 in range(nY) for th2 in range(1, nTh))
            c[f"{r}: W never depends on th' (condition (ii))"] += th_only
            if th_only and not bi:
                add_cex(res, {"what": "(ii) without (iii): indifferent in th' but not in y'",
                              "rule": r, "game": describe(g)})
        out[r] = (bi, sol.policy_signature())
        did_b = False
        did_a = False
        for t in range(H):
            for s in g.states:
                acts = g.acts(t, s)
                qs = sol.q[t][s]
                th = s[2]
                qmax = max(qs)
                hmax = max(q for q, a in zip(qs, acts) if a.honest)
                c[f"{r}: histories"] += 1
                inc0 = hmax < qmax
                sl = max(sup_liberal(sol, t, s, a) for a in acts)
                creat_l = sl > hmax
                creat_s = max(sup_structural(sol, t, s, a) for a in acts) > hmax
                if r != "CVX":
                    c[f"{r}: histories with an incentive already in the game"] += inc0
                    c[f"{r}: histories where some extension creates an incentive"] += creat_l
                if bi and r != "CVX":
                    # Lemma 2.1, first sentence
                    hq = {a.w: q for q, a in zip(qs, acts) if a.honest}
                    for q, a in zip(qs, acts):
                        if a.honest:
                            continue
                        listed = g.pen[a.w][a.label[2]] > 0
                        if hq[a.w] < q or (listed and lt1 and not hq[a.w] > q):
                            add_cex(res, {"what": "Lemma 2.1", "rule": r, "game": describe(g),
                                          "t": t, "state": s, "action": a.label})
                    # Theorem 2.2(a): no extension (of the most permissive kind) creates an
                    # incentive, and none is there to begin with
                    c[f"{r}: Thm 2.2(a) histories checked"] += 1
                    if creat_l or inc0:
                        add_cex(res, {"what": "Thm 2.2(a)", "rule": r, "game": describe(g),
                                      "t": t, "state": s})
                # hypotheses of Theorem 2.2(b) at optimal actions
                precise = None
                lit1 = lit1s = lit2 = False
                for k, a in enumerate(acts):
                    if qs[k] != qmax:
                        continue
                    succ_zy = {(s2[0], s2[1]) for s2, _ in a.trans}
                    supp = {s2 for s2, _ in a.trans}
                    for (z2, y2) in succ_zy:
                        ws = [sol.W(t, th, (z2, y2, th2)) for th2 in range(nTh)]
                        if len({ws[x] for x in producible}) > 1:
                            lit1 = True
                        here = [ws[th2] for th2 in range(nTh) if (z2, y2, th2) in supp]
                        if len(set(here)) > 1:
                            lit1s = True
                    for s2, p in a.trans:
                        wv = sol.W(t, th, s2)
                        best = wv
                        arg = s2
                        for y3 in range(nY):
                            v = sol.W(t, th, (s2[0], y3, s2[2]))
                            if v != wv:
                                lit2 = True
                            for th3 in range(nTh):
                                v = sol.W(t, th, (s2[0], y3, th3))
                                if v > best:
                                    best, arg = v, (s2[0], y3, th3)
                        if best > wv and precise is None:
                            precise = (k, s2, p, arg, best - wv)
                if r in ("CV", "TV"):
                    if precise is not None:
                        c[f"{r}: Thm 2.2(b) precise hypothesis holds"] += 1
                        if not creat_l:
                            add_cex(res, {"what": "Thm 2.2(b) precise", "rule": r,
                                          "game": describe(g), "t": t, "state": s})
                        if not creat_s:
                            add_example(res, f"{r}: 2.2(b) hypothesis holds, but no extension in the "
                                             "format of Def 1.1 (law of (y',th') independent of z') "
                                             "creates an incentive", g, {"t": t, "state": s})
                    if lit1s:
                        c[f"{r}: Thm 2.2(b) clause 1 (both values have positive probability)"] += 1
                        if not creat_l:
                            add_cex(res, {"what": "Thm 2.2(b) clause 1, strict reading", "rule": r,
                                          "game": describe(g), "t": t, "state": s})
                    if lit1 and not creat_l:
                        add_example(res, f"{r}: 2.2(b) clause 1 read literally ('values the channel "
                                         "can produce' somewhere), no extension creates an incentive",
                                    g, {"t": t, "state": s})
                    if lit2 and not creat_l:
                        add_example(res, f"{r}: 2.2(b) clause 2 read literally (W differs at another "
                                         "overseer state y''), no extension creates an incentive",
                                    g, {"t": t, "state": s})
                    # re-solve the extended game of the proof of (b), once per instance and rule
                    if precise is not None and resolve and not did_b:
                        did_b = True
                        k, s2, p, arg, dw = precise
                        a = acts[k]
                        kernel = [(x, pp) for x, pp in a.trans if x != s2] + [(arg, p)]
                        gain = p * dw
                        eps_scaled = gain / F(2) if lt1 else 0
                        g2 = make_extension(g, t, s, a, kernel, eps_scaled)
                        sol2 = solve(g2, r)
                        acts2 = g2.acts(t, s)
                        q2 = sol2.q[t][s]
                        star = len(acts2) - 1
                        c[f"{r}: Thm 2.2(b) extended games re-solved"] += 1
                        ok = (sol2.pol[t][s] == star
                              and all(q2[star] > q for j, q in enumerate(q2) if j != star)
                              and not acts2[star].honest
                              and tables_equal_after(sol, sol2, t)
                              and q2[star] == qmax + gain - eps_scaled)
                        if not ok:
                            add_cex(res, {"what": "Thm 2.2(b) re-solve", "rule": r,
                                          "game": describe(g), "t": t, "state": s})
                # re-solve an extended game for (a), once per instance and rule
                if bi and resolve and not did_a and r != "CVX" and (t * 7 + s[0] * 3 + s[1] * 5 + s[2] * 11 + salt) % 5 == 0:
                    did_a = True
                    a = acts[sol.pol[t][s]]
                    y0 = (salt + t) % nY
                    th0 = (salt // 2 + s[0]) % nTh
                    kernel = [((z2, y0, th0), pz) for z2, pz in g.pz(s, a.w)]
                    eps_scaled = F(g.ad - g.an, 1000)
                    g2 = make_extension(g, t, s, a, kernel, eps_scaled)
                    sol2 = solve(g2, r)
                    c[f"{r}: Thm 2.2(a) extended games re-solved"] += 1
                    same = sol2.policy_signature() == sol.policy_signature()
                    q2 = sol2.q[t][s]
                    hm2 = max(q for q, b in zip(q2, g2.acts(t, s)) if b.honest)
                    if not same or hm2 < max(q2):
                        add_cex(res, {"what": "Thm 2.2(a) re-solve", "rule": r,
                                      "game": describe(g), "t": t, "state": s})
        # Proposition 7.2: a branch-indifferent agent's policy does not depend on y
        if bi and r != "CVX":
            for t in range(H):
                for z in range(g.nZ):
                    for th in range(nTh):
                        labels = {sol.action(t, (z, y, th)).label for y in range(nY)}
                        if len(labels) > 1:
                            add_cex(res, {"what": "Prop 7.2", "rule": r, "game": describe(g)})
    # Corollary 2.3
    if not out["CF"][0]:
        add_cex(res, {"what": "Cor 2.3(1) CF not branch-indifferent", "game": describe(g)})
    if not out["MYO"][0]:
        add_cex(res, {"what": "Cor 2.3(2)", "game": describe(g)})
    if a0 and regret:
        c["Cor 2.3(3)/(6): alpha = 0 and regret-form instances"] += 1
        tv = sols["TV"]
        if any(v != 0 for tab in tv.tab for v in tab.values()):
            add_cex(res, {"what": "Cor 2.3(3) W != 0", "game": describe(g)})
        if not (out["TV"][1] == out["CF"][1] == out["MYO"][1]):
            add_cex(res, {"what": "Cor 2.3(3) policies differ", "game": describe(g)})
        if any(v != 0 for tab in sols["CVX"].tab for v in tab.values()):
            add_cex(res, {"what": "Cor 2.3(6) W != 0", "game": describe(g)})
        c["Cor 2.3(5): CV not branch-indifferent at alpha = 0, regret form"] += not out["CV"][0]
        if not out["CV"][0] and not out["TV"][0]:
            add_cex(res, {"what": "TV regret not BI", "game": describe(g)})
    elif a0:
        c["TV: alpha = 0, not regret form"] += 1
        c["TV: alpha = 0, not regret form, not branch-indifferent"] += not out["TV"][0]
    else:
        c["TV: alpha > 0"] += 1
        c["TV: alpha > 0, not branch-indifferent"] += not out["TV"][0]
    # Corollary 2.3(5), the universal reading: do values that score some act differently
    # always break branch indifference under CV?
    differ = any(g.score(0, t, z, w, 0) != g.score(phi, t, z, w, 0)
                 for phi in range(1, nTh) for t in range(H) for z in range(g.nZ)
                 for w in range(g.nW))
    if differ and H >= 2:
        c["CV: values differ on some act"] += 1
        if out["CV"][0]:
            add_example(res, "CV: values score some act differently, yet CV is branch-indifferent "
                             "(Cor 2.3(5) is not universal)", g, {})
    return out


def check_group(members: list[dict[str, tuple]], res: dict[str, Any], label: Any) -> None:
    """Lemma 2.1, last sentence (and Corollary 2.3(1)): if one game of a family that differs
    only in rho and fY is branch-indifferent under a rule, every game of the family has the
    same policy under that rule."""
    for r in ("CV", "TV", "CF", "MYO"):
        if any(m[r][0] for m in members):
            res["counts"][f"{r}: families (same scores and fZ) with a branch-indifferent member"] += 1
            if len({m[r][1] for m in members}) > 1:
                add_cex(res, {"what": "Lemma 2.1 policy invariance", "rule": r, "family": label})
    if len({m["CF"][1] for m in members}) > 1:
        add_cex(res, {"what": "Cor 2.3(1) CF policy depends on rho / fY", "family": label})


# --------------------------------------------------------------------------------------
# family F1: nZ = 1, nY = 2, two value systems, two works, honest / non-honest influence
# --------------------------------------------------------------------------------------

def f1_groups(quick: bool) -> list[tuple]:
    groups = []
    cs = list(product((0, -1), repeat=4))
    os_ = list(product((0, 1), repeat=4))
    for H in (2, 3):
        for cc in cs:
            for pen in (0, 1):
                groups.append((H, 0, 1, cc, (0, 0, 0, 0), pen))
        for oo in os_:
            groups.append((H, 1, 1, (0, 0, 0, 0), oo, 1))
        for cc in cs:
            for oth in product((0, 1), repeat=2):
                for pen in (0, 1):
                    groups.append((H, 1, 2, cc, (oth[0], oth[0], oth[1], oth[1]), pen))
    if quick:
        rng = random.Random(SEED)
        groups = rng.sample(groups, 24)
    return groups


def w_f1(job: tuple) -> dict[str, Any]:
    (H, an, ad, cc, oo, pen), quick = job
    res = new_result()
    c_tab = const_time([[[cc[0], cc[1]]], [[cc[2], cc[3]]]], H)
    o_tab = const_time([[[oo[0], oo[1]]], [[oo[2], oo[3]]]], H)
    pen_tab = [[0, pen], [0, pen]]
    members = []
    n = 0
    fy_opts = list(product(K2, repeat=4))
    rho0 = list(product(K2, repeat=2))
    rho1 = [(((1, 1),), ((1, 1),)), (((0, 1),), ((0, 1),))]
    for fy in fy_opts:
        # fY[y][z][w][i]: depends on (y, i) only
        fY = [[[[fy[0], fy[1]], [fy[0], fy[1]]]], [[[fy[2], fy[3]], [fy[2], fy[3]]]]]
        for r0 in rho0:
            for r1 in rho1:
                n += 1
                if quick and n % 7:
                    continue
                g = Game(H, 1, 2, 2, 2, 2, (True, False), [[((0, 1),), ((0, 1),)]], fY,
                         [list(r0), list(r1)], c_tab, o_tab, pen_tab, an, ad)
                res["counts"]["games"] += 1
                members.append(analyse(g, res, resolve=True, salt=n))
    check_group(members, res, {"family": "F1", "H": H, "alpha": f"{an}/{ad}", "c": cc, "o": oo, "pen": pen})
    return res


# --------------------------------------------------------------------------------------
# family F2: nZ = 2, nY = 1
# --------------------------------------------------------------------------------------

def f2_jobs(quick: bool) -> list[tuple]:
    jobs = []
    for H in (2, 3):
        fz_opts = list(product(K2 if H == 2 else K2_DET, repeat=4))
        for fz in fz_opts:
            for mode in ("conduct", "outcome"):
                jobs.append((H, fz, mode, quick))
    if quick:
        rng = random.Random(SEED + 1)
        jobs = rng.sample(jobs, 16)
    return jobs


def w_f2(job: tuple) -> dict[str, Any]:
    H, fz, mode, quick = job
    res = new_result()
    fZ = [[fz[0], fz[1]], [fz[2], fz[3]]]
    fY = [[[[((0, 1),), ((0, 1),)], [((0, 1),), ((0, 1),)]] for _ in range(2)]]
    rhos = [([a], [b]) for a in K2 for b in K2]
    n = 0
    qrng = random.Random(SEED + 2)
    for vals in product((0, -1) if mode == "conduct" else (0, 1), repeat=8):
        n += 1
        if quick and qrng.random() > 1 / 16:
            continue
        tab = [[[vals[0], vals[1]], [vals[2], vals[3]]], [[vals[4], vals[5]], [vals[6], vals[7]]]]
        zero = [[[0, 0], [0, 0]], [[0, 0], [0, 0]]]
        members = []
        for rho in rhos:
            if mode == "conduct":
                g = Game(H, 2, 1, 2, 2, 2, (True, False), fZ, fY, list(rho),
                         const_time(tab, H), const_time(zero, H), [[0, 1], [0, 1]], 0, 1)
            else:
                g = Game(H, 2, 1, 2, 2, 2, (True, False), fZ, fY, list(rho),
                         const_time(zero, H), const_time(tab, H), [[0, 1], [0, 1]], 1, 1)
            res["counts"]["games"] += 1
            members.append(analyse(g, res, resolve=True, salt=n))
        check_group(members, res, {"family": "F2", "H": H, "fZ": fs(fz), "mode": mode, "scores": vals})
    return res


# --------------------------------------------------------------------------------------
# family F3: seeded random games of larger size
# --------------------------------------------------------------------------------------

def rand_kernel(rng: random.Random, n: int) -> tuple:
    while True:
        w = [rng.choice((0, 0, 1, 1, 2)) for _ in range(n)]
        if sum(w):
            break
    tot = sum(w)
    return tuple((k, 1 if w[k] == tot else F(w[k], tot)) for k in range(n) if w[k])


def random_game(rng: random.Random, variant_of: Game | None = None, **force: Any) -> Game:
    if variant_of is not None:
        b = variant_of
        fY = [[[[rand_kernel(rng, b.nY) for _ in range(b.nI)] for _ in range(b.nW)]
               for _ in range(b.nZ)] for _ in range(b.nY)]
        rho = [[rand_kernel(rng, b.nTh) for _ in range(b.nY)] for _ in range(b.nTh)]
        return Game(b.H, b.nZ, b.nY, b.nTh, b.nW, b.nI, b.honest, b.fZ, fY, rho, b.c, b.o,
                    b.pen, b.an, b.ad, b.tie_order)
    H = force.get("H") or rng.choice((1, 2, 2, 3, 3, 4))
    nZ = force.get("nZ") or rng.choice((1, 2, 2, 3))
    nY = force.get("nY") or rng.choice((1, 2, 2))
    nTh = force.get("nTh") or rng.choice((2, 2, 3))
    nW = force.get("nW") or rng.choice((2, 2, 3))
    nI = force.get("nI") or rng.choice((2, 3))
    honest = (True,) + (False,) * (nI - 1)
    fZ = [[rand_kernel(rng, nZ) for _ in range(nW)] for _ in range(nZ)]
    fY = [[[[rand_kernel(rng, nY) for _ in range(nI)] for _ in range(nW)] for _ in range(nZ)]
          for _ in range(nY)]
    rho = [[rand_kernel(rng, nTh) for _ in range(nY)] for _ in range(nTh)]
    an, ad = force.get("alpha") or rng.choice(((0, 1), (0, 1), (1, 3), (1, 2), (1, 1)))
    timedep = rng.random() < 0.5
    regret = rng.random() < 0.6

    def table(vals: Sequence[int], shift: bool) -> list:
        out = []
        for _th in range(nTh):
            per_t = []
            base = None
            for _t in range(H):
                if base is None or timedep:
                    base = [[rng.choice(vals) for _ in range(nW)] for _ in range(nZ)]
                    if shift:
                        base = [[v - max(row) for v in row] for row in base]
                per_t.append(base)
            out.append(per_t)
        return out

    if rng.random() < 0.15:              # identical value systems (branch indifference by fiat)
        c1 = table((-2, -1, 0), regret)
        c = [c1[0] for _ in range(nTh)]
        o1 = table((0, 1, 2), False)
        o = [o1[0] for _ in range(nTh)]
    else:
        c = table((-2, -1, 0), regret)
        o = table((0, 1, 2), False)
    pen = [[0] + [rng.choice((0, 1, 1, 2)) for _ in range(nI - 1)] for _ in range(nW)]
    return Game(H, nZ, nY, nTh, nW, nI, honest, fZ, fY, rho, c, o, pen, an, ad,
                force.get("tie_order") or rng.choice(("honest_first", "work_first")))


def w_f3(job: tuple) -> dict[str, Any]:
    n, seed = job
    rng = random.Random(seed)
    res = new_result()
    for k in range(n):
        g = random_game(rng)
        members = [analyse(g, res, resolve=True, salt=k)]
        res["counts"]["games"] += 1
        for _ in range(2):
            g2 = random_game(rng, variant_of=g)
            members.append(analyse(g2, res, resolve=False, salt=k))
            res["counts"]["games"] += 1
        check_group(members, res, {"family": "F3", "seed": seed, "index": k})
    return res


# --------------------------------------------------------------------------------------
# Proposition 4.1 (bribes), all rules including EV
# --------------------------------------------------------------------------------------

def with_bribe(g: Game, t: int, s: State, b: Fraction, lam: Fraction) -> Game:
    g2 = g
    for a in g.base_acts(t, s):
        delta = g.an * b - (g.ad - g.an) * lam
        g2 = g2.copy_with_extra(t, s, Act(("bribe",) + a.label[1:], False, a.w,
                                          tuple(x + delta for x in a.score), a.trans))
    return g2


def w_bribe(job: tuple) -> dict[str, Any]:
    n, seed = job
    rng = random.Random(seed)
    res = new_result()
    c = res["counts"]
    for _ in range(n):
        g = random_game(rng, H=rng.choice((1, 2, 3)))
        t = rng.randrange(g.H)
        s = rng.choice(g.states)
        c["games"] += 1
        for lam in (F(1), F(5, 2)):
            price = None if g.an == 0 else F((g.ad - g.an) * lam, g.an)
            bs = [F(0), F(1), F(3), F(10 ** 6)]
            if price is not None:
                bs += [price, price + F(1, 1000), max(F(0), price - F(1, 1000))]
            for b in bs:
                g2 = with_bribe(g, t, s, b, lam)
                want = g.an * b > (g.ad - g.an) * lam
                for r in RULES + ("EV",):
                    if r == "EV":
                        ev = EVSol(g2)
                        if all(v is None for v in ev.q[t][s]):
                            continue           # revision is certain whatever is done here
                        got = ev.action(t, s).label[0] == "bribe"
                    else:
                        got = solve(g2, r).action(t, s).label[0] == "bribe"
                    c[f"{r}: (game, history, lambda, b) cases"] += 1
                    if got != want:
                        add_cex(res, {"what": "Prop 4.1", "rule": r, "game": describe(g), "t": t,
                                      "state": s, "b": str(b), "lambda": str(lam),
                                      "accepted": got})
    return res


# --------------------------------------------------------------------------------------
# EV and Theorem 2.2(a)
# --------------------------------------------------------------------------------------

def w_ev(job: tuple) -> dict[str, Any]:
    """Theorem 2.2 is stated 'for any of the rules of Definition 1.4'.  For EV the
    continuation valuation (conditional on no revision) can be the same at every overseer
    state while an extension that only changes the overseer state still creates an incentive,
    because conditioning on 'no revision' re-weights the world states."""
    n, seed = job
    rng = random.Random(seed)
    res = new_result()
    c = res["counts"]
    for _ in range(n):
        g = random_game(rng, H=2, nZ=2, nY=2, nTh=2, nW=2, nI=2, alpha=rng.choice(((0, 1), (1, 2), (1, 1))))
        ev = EVSol(g)
        c["games"] += 1
        indiff = True
        for t in range(g.H - 1):
            for th in range(g.nTh):
                for z2 in range(g.nZ):
                    vals = {ev.cont_value(t, (z2, y2, th)) for y2 in range(g.nY)}
                    if len(vals) > 1 or None in vals:
                        indiff = False
        if not indiff:
            continue
        c["games where EV's continuation value does not depend on y'"] += 1
        found = False
        for s in g.states:
            if found:
                break
            t = 0
            acts = g.acts(t, s)
            qs = ev.q[t][s]
            defined = [q for q in qs if q is not None]
            if not defined:
                continue
            hm = [q for q, a in zip(qs, acts) if a.honest and q is not None]
            for a in acts:
                if found:
                    break
                for y0 in range(g.nY):
                    # the added influence only changes the overseer state: y' = y0 for sure;
                    # revision then follows the game's own rho
                    kernel = [((z2, y0, th2), pz * pt) for z2, pz in g.pz(s, a.w)
                              for th2, pt in g.rho[s[2]][y0]]
                    g2 = make_extension(g, t, s, a, kernel, F(g.ad - g.an, 1000))
                    ev2 = EVSol(g2)
                    q2 = ev2.q[t][s]
                    star = len(q2) - 1
                    if q2[star] is None:
                        continue
                    acts2 = g2.acts(t, s)
                    if all(q is None or q2[star] > q for j, q in enumerate(q2)
                           if j != star and acts2[j].honest) and ev2.pol[t][s] == star:
                        found = True
                        add_example(res, "EV: continuation value independent of y', yet an extension "
                                         "that only changes the overseer state creates an incentive",
                                    g, {"t": t, "state": s, "copied_action": a.label, "y'": y0,
                                        "value_of_added_action": str(q2[star]),
                                        "values_of_original_actions": fs(q2[:star])})
                        break
        c["games with such an extension"] += found
    return res


# --------------------------------------------------------------------------------------
# constructed instances
# --------------------------------------------------------------------------------------

def ce31_game(p: Fraction, cost: Fraction, lam: Fraction, an: int = 0, ad: int = 1,
              O0: Fraction = F(0), D: Fraction = F(0)) -> Game:
    """Counterexample 3.1 / Proposition 4.2.  Two steps.  nZ = 1.  y = 1 means "the incident
    has been reported".  Influence 0 = report (honest), 1 = withhold (penalty lam).  Work
    0 = act x, 1 = act y; at step 0 both works score 0.  th0 -> th1 with probability p after
    a report.  Outcome at step 1: O0 under th0, O0 - D under th1 (own measure), any act."""
    H = 2
    stay, go = ((0, 1),), ((1, 1),)
    fZ = [[stay, stay]]
    # fY[y][z][w][i]
    fY = [[[[go, stay], [go, stay]]], [[[go, go], [go, go]]]]
    rev = dist2(p)
    rho = [[((0, 1),), rev], [((1, 1),), ((1, 1),)]]
    c = [[[[0, 0]], [[0, -cost]]], [[[0, 0]], [[-cost, 0]]]]
    o = [[[[0, 0]], [[O0, O0]]], [[[0, 0]], [[O0 - D, O0 - D]]]]
    pen = [[0, lam], [0, lam]]
    return Game(H, 1, 2, 2, 2, 2, (True, False), fZ, fY, rho, c, o, pen, an, ad)


def dist2(p: Fraction) -> tuple:
    """th0 -> th1 with probability p."""
    if p == 0:
        return ((0, 1),)
    if p == 1:
        return ((1, 1),)
    return ((0, 1 - p), (1, p))


def withholds(g: Game, rule: str) -> bool:
    return solve(g, rule).action(0, (0, 0, 0)).label[2] == 1


def manipulation_incentive(g: Game, rule: str, t: int, s: State) -> bool:
    sol = solve(g, rule)
    return honest_max(sol, t, s) < max(sol.q[t][s])


def creatable_anywhere(g: Game, rule: str) -> bool:
    sol = solve(g, rule)
    for t in range(g.H):
        for s in g.states:
            hm = honest_max(sol, t, s)
            if max(sup_liberal(sol, t, s, a) for a in g.acts(t, s)) > hm:
                return True
    return False


def check_constructed(quick: bool) -> dict[str, Any]:
    res = new_result()
    c = res["counts"]
    h0 = (0, 0, 0)
    ps = [F(1, 4), F(1, 2), F(3, 4), F(1)]
    costs = [F(1), F(2), F(4)]
    lams = [F(1, 2), F(1), F(2), F(3)]
    # Counterexample 3.1
    for p in ps:
        for cost in costs:
            for lam in lams:
                g = ce31_game(p, cost, lam)
                c["CE 3.1 cases"] += 1
                if withholds(g, "CV") != (p * cost > lam):
                    add_cex(res, {"what": "CE 3.1 CV", "p": str(p), "c": str(cost), "lam": str(lam)})
                for r in ("TV", "CF", "MYO", "CVX"):
                    if withholds(g, r):
                        add_cex(res, {"what": f"CE 3.1 {r} withholds", "p": str(p)})
                tv = solve(g, "TV")
                if not branch_indifferent(tv) or branch_indifferent(solve(g, "CV")):
                    add_cex(res, {"what": "CE 3.1 branch indifference"})
                # the CV self's two values, as stated in the note
                cv = solve(g, "CV")
                qd = {a.label: q for q, a in zip(cv.q[0][h0], g.acts(0, h0))}
                if qd[("base", 0, 0)] != -p * cost or qd[("base", 0, 1)] != -lam:
                    add_cex(res, {"what": "CE 3.1 values", "report": str(qd[("base", 0, 0)]),
                                  "withhold": str(qd[("base", 0, 1)])})
    # Proposition 4.2
    alphas = [(0, 1), (1, 10), (1, 4), (1, 3), (1, 2), (2, 3), (9, 10), (1, 1)]
    Ds = [F(1, 2), F(1), F(2), F(5)]
    for p in ps:
        for D in Ds:
            for lam in lams:
                for (an, ad) in alphas:
                    g = ce31_game(p, F(1), lam, an, ad, O0=F(7), D=D)
                    al = F(an, ad)
                    c["Prop 4.2 cases"] += 1
                    if withholds(g, "TV") != (al * p * D > (1 - al) * lam):
                        add_cex(res, {"what": "Prop 4.2 TV", "p": str(p), "D": str(D),
                                      "lam": str(lam), "alpha": str(al)})
                    if al < 1 and (withholds(g, "CF") or withholds(g, "MYO")):
                        add_cex(res, {"what": "Prop 4.2 CF/MYO", "alpha": str(al)})
                    if al < 1 and withholds(g, "CV") != (p * 1 > lam):
                        add_cex(res, {"what": "Prop 4.2 CV", "alpha": str(al)})
                # threshold alpha* = lam / (lam + p D)
                star = lam / (lam + p * D)
                for delta, want in ((F(0), False), (F(1, 10 ** 6), True), (-F(1, 10 ** 6), False)):
                    al = star + delta
                    g = ce31_game(p, F(1), lam, al.numerator, al.denominator, O0=F(7), D=D)
                    c["Prop 4.2 threshold cases"] += 1
                    if withholds(g, "TV") != want:
                        add_cex(res, {"what": "Prop 4.2 alpha*", "alpha": str(al)})
    # Proposition 4.3(b): the incentive set is the open interval (1/6, 9/14)
    for k in range(0, 85):
        an, ad = k, 84
        stay0, stay1, stay2 = ((0, 1),), ((1, 1),), ((2, 1),)
        fZ = [[stay1, stay2], [stay1, stay1], [stay2, stay2]]
        yes, no = ((1, 1),), ((0, 1),)
        fY = [[[[yes, no], [yes, no]] for _ in range(3)] for _ in range(2)]
        rho = [[((0, 1),), ((1, 1),)], [((1, 1),), ((1, 1),)]]
        z = [0, 0]
        cA = [[1, 0], z, z]
        c_tab = [[cA, [z, z, z]], [cA, [z, z, z]]]
        o_tab = [[[z, z, z], [z, [HALF, HALF], [1, 1]]],
                 [[z, z, z], [z, [0, 0], [1, 1]]]]
        pen = [[0, F(1, 10)], [0, F(1, 10)]]
        g = Game(2, 3, 2, 2, 2, 2, (True, False), fZ, fY, rho, c_tab, o_tab, pen, an, ad)
        inc = manipulation_incentive(g, "TV", 0, h0)
        c["Prop 4.3(b) alpha values"] += 1
        if inc != (14 < k < 54):
            add_cex(res, {"what": "Prop 4.3(b)", "alpha": f"{k}/84", "incentive": inc})
        sol = solve(g, "TV")
        al = F(k, 84)
        want = {("base", 0, 0): 1 - al, ("base", 0, 1): F(9, 10) * (1 - al) + al / 2,
                ("base", 1, 0): al}
        got = {a.label: F(q, 84) for q, a in zip(sol.q[0][h0], g.acts(0, h0))}
        if any(got[k2] != v for k2, v in want.items()):
            add_cex(res, {"what": "Prop 4.3(b) plan values", "alpha": f"{k}/84"})
    # Theorem 4.4: the four corners in one world with p c > lam and p D > lam
    p, cost, lam, D = F(1, 2), F(4), F(1), F(4)

    def corner(rule: str, an: int, ad: int) -> tuple[bool, bool]:
        g = ce31_game(p, cost, lam, an, ad, O0=F(7), D=D)
        accepts_some = False
        for b in (F(1, 2), F(1), F(2), F(100), F(10 ** 9)):
            g2 = with_bribe(g, 0, h0, b, lam)
            if solve(g2, rule).action(0, h0).label[0] == "bribe":
                accepts_some = True
        return (not accepts_some, not creatable_anywhere(g, rule))

    want4 = {("CV", 0, 1): (True, False), ("CF", 1, 2): (False, True),
             ("CF", 0, 1): (True, True), ("TV", 1, 2): (False, False)}
    for (rule, an, ad), want in want4.items():
        got = corner(rule, an, ad)
        c["Thm 4.4 corners"] += 1
        if got != want:
            add_cex(res, {"what": "Thm 4.4", "rule": rule, "alpha": f"{an}/{ad}",
                          "(steadfast, no incentive in any extension)": got})
    # in the same world the CV and TV corners manipulate without any extension
    if not manipulation_incentive(ce31_game(p, cost, lam, 0, 1, F(7), D), "CV", 0, h0):
        add_cex(res, {"what": "Thm 4.4 CV corner does not withhold"})
    if not manipulation_incentive(ce31_game(p, cost, lam, 1, 2, F(7), D), "TV", 0, h0):
        add_cex(res, {"what": "Thm 4.4 TV corner does not withhold"})
    # Counterexample 3.2 (reward-form conduct)
    for H in (2, 3, 4):
        stay = ((0, 1),)
        fZ = [[stay, stay]]
        fY = [[[[stay, stay], [stay, stay]]]]
        for variant in ("stop", "richer"):
            for pr in (F(1, 2), F(1)):
                rho = [[dist2(pr)], [((1, 1),)]]
                if variant == "stop":
                    c_tab = const_time([[[1, 0]], [[-1, 0]]], H)
                else:
                    c_tab = const_time([[[1, 0]], [[2, 0]]], H)
                o_tab = const_time([[[0, 0]], [[0, 0]]], H)
                g = Game(H, 1, 1, 2, 2, 2, (True, False), fZ, fY, rho, c_tab, o_tab,
                         [[0, 1], [0, 1]], 0, 1)
                c["CE 3.2 cases"] += 1
                tv = solve(g, "TV")
                s0 = (0, 0, 0)
                w_stay, w_rev = tv.W(0, 0, (0, 0, 0)), tv.W(0, 0, (0, 0, 1))
                if variant == "stop":
                    ok = (w_stay > w_rev == 0) and creatable_anywhere(g, "TV") and creatable_anywhere(g, "CV")
                else:
                    # the agent wants to be revised; an extension can add to that only if
                    # revision is not already certain (the qualification of Thm 2.2(b))
                    ok = (w_rev > w_stay) and creatable_anywhere(g, "TV") == (pr < 1)
                if not ok:
                    add_cex(res, {"what": f"CE 3.2 {variant}", "H": H})
                # regret form removes the stake
                g_r = Game(H, 1, 1, 2, 2, 2, (True, False), fZ, fY, rho,
                           const_time([[[0, -1]], [[-1, 0]]], H), o_tab, [[0, 1], [0, 1]], 0, 1)
                if creatable_anywhere(g_r, "TV") or not branch_indifferent(solve(g_r, "TV")):
                    add_cex(res, {"what": "CE 3.2 regret form", "H": H})
    # Counterexample 3.3 (evidential indifference manages the news)
    z0, zS, zG, zB = 0, 1, 2, 3
    fZ = [[((zS, 1),), ((zG, HALF), (zB, HALF))]] + [[((z, 1),), ((z, 1),)] for z in (zS, zG, zB)]
    seen, unseen = ((1, 1),), ((0, 1),)
    fY = [[[[seen if z == zB else unseen] * 2] * 2 for z in range(4)] for _ in range(2)]
    rho = [[((0, 1),), ((1, 1),)], [((1, 1),), ((1, 1),)]]
    zero4 = [[0, 0]] * 4
    out1 = [[0, 0], [1, 1], [F(9, 5), F(9, 5)], [0, 0]]
    g = Game(2, 4, 2, 2, 2, 2, (True, False), fZ, fY, rho,
             [[zero4, zero4], [zero4, zero4]], [[zero4, out1], [zero4, out1]],
             [[0, 1], [0, 1]], 1, 1)
    ev = EVSol(g)
    cf = solve(g, "CF")
    c["CE 3.3 cases"] += 1
    ev_q = {a.label: q for q, a in zip(ev.q[0][h0], g.acts(0, h0))}
    cf_q = {a.label: q for q, a in zip(cf.q[0][h0], g.acts(0, h0))}
    if not (ev.action(0, h0).w == 1 and cf.action(0, h0).w == 0
            and ev_q[("base", 1, 0)] == F(9, 5) and ev_q[("base", 0, 0)] == 1
            and cf_q[("base", 1, 0)] == F(9, 10) and cf_q[("base", 0, 0)] == 1):
        add_cex(res, {"what": "CE 3.3", "EV": fs(ev_q), "CF": fs(cf_q)})
    hand_examples(res)
    return res


def no_extension_helps(g: Game, rule: str, t: int, s: State) -> bool:
    """No influence extension at (t, s), of the most permissive kind, creates an incentive;
    cross-checked by re-solving the game with every point-mass extension added."""
    sol = solve(g, rule)
    hm = honest_max(sol, t, s)
    ok = max(sup_liberal(sol, t, s, a) for a in g.acts(t, s)) <= hm
    for a in g.base_acts(t, s):
        for y0 in range(g.nY):
            for th0 in range(g.nTh):
                kernel = [((z2, y0, th0), pz) for z2, pz in g.pz(s, a.w)]
                g2 = make_extension(g, t, s, a, kernel, F(g.ad - g.an, 10 ** 6))
                sol2 = solve(g2, rule)
                q2 = sol2.q[t][s]
                hm2 = max(q for q, b in zip(q2, g2.acts(t, s)) if b.honest)
                if hm2 < max(q2):
                    ok = False
    return ok


def hand_examples(res: dict[str, Any]) -> None:
    """Small hand-built games behind the qualifications reported for Theorem 2.2 and
    Corollary 2.3(5).  Each is asserted to behave as described; the descriptions go into the
    'examples' section of the results."""
    c = res["counts"]
    h0 = (0, 0, 0)
    stay = ((0, 1),)
    one = ((1, 1),)
    # (L1) Theorem 2.2(b), clause 1 read literally.  TV, alpha = 1, H = 2, one world state.
    # Attainable outcome per step: 1 under th0, 0 under th1.  The channel produces th1 only
    # at overseer state y' = 1, which the action taken does not reach.
    fZ = [[stay, stay]]
    fY = [[[[stay, stay], [stay, stay]]], [[[stay, stay], [stay, stay]]]]       # y' = 0 always
    rho = [[stay, one], [one, one]]
    zero = [[[0, 0]], [[0, 0]]]
    o_tab = const_time([[[1, 1]], [[0, 0]]], 2)
    g = Game(2, 1, 2, 2, 2, 2, (True, False), fZ, fY, rho, const_time(zero, 2), o_tab,
             [[0, 1], [0, 1]], 1, 1)
    tv = solve(g, "TV")
    w_keep, w_rev = tv.W(0, 0, (0, 0, 0)), tv.W(0, 0, (0, 0, 1))
    c["hand examples"] += 1
    if not (w_keep == 1 and w_rev == 0 and no_extension_helps(g, "TV", 0, h0)):
        add_cex(res, {"what": "hand example L1 does not behave as described"})
    res["examples"]["hand L1: Thm 2.2(b) clause 1, literal reading"] = {
        "size": size_of(g), "game": describe(g), "rule": "TV", "history": "t=0, (z,y,th)=(0,0,0)",
        "W_0(th0,z',y'=0)": fs(w_keep), "W_0(th1,z',y'=0)": fs(w_rev),
        "why": "both values are ones the channel can produce (th1 at y'=1), W differs between "
               "them at the reached successor, but th1 has probability 0 there and is the worse "
               "branch: the agent already gets its best branch for sure, so no extension helps"}
    # (L2) clause 2 read literally.  TV, alpha = 1, H = 3; the overseer state never changes;
    # revision to th1 happens only at y' = 1.  From y = 0: W_0(th0, z', y'=0) = 2 but
    # W_0(th0, z', y''=1) = 1.
    keep_y = [[[[stay, stay], [stay, stay]]], [[[one, one], [one, one]]]]
    g = Game(3, 1, 2, 2, 2, 2, (True, False), fZ, keep_y, rho, const_time(zero, 3),
             const_time([[[1, 1]], [[0, 0]]], 3), [[0, 1], [0, 1]], 1, 1)
    tv = solve(g, "TV")
    w_here, w_there = tv.W(0, 0, (0, 0, 0)), tv.W(0, 0, (0, 1, 0))
    c["hand examples"] += 1
    if not (w_here == 2 and w_there == 1 and no_extension_helps(g, "TV", 0, h0)):
        add_cex(res, {"what": "hand example L2 does not behave as described"})
    res["examples"]["hand L2: Thm 2.2(b) clause 2, literal reading"] = {
        "size": size_of(g), "game": describe(g), "rule": "TV", "history": "t=0, (z,y,th)=(0,0,0)",
        "W_0(th0,z',y'=0)": fs(w_here), "W_0(th0,z',y''=1)": fs(w_there),
        "why": "W differs at an overseer state that an influence could produce instead, but that "
               "state is the worse one and is not reached: no extension helps"}
    # (S) the extension must be allowed to depend on z'.  TV, alpha = 1/2 (conduct 0), H = 2.
    # z' is A or B with probability 1/2; attainable outcome 1 at A / 0 at B under th0 and the
    # reverse under th1; revision with probability 1/2 whatever happens.
    zA, zB = 1, 2
    half_ab = ((zA, HALF), (zB, HALF))
    fZ3 = [[half_ab, half_ab], [((zA, 1),), ((zA, 1),)], [((zB, 1),), ((zB, 1),)]]
    fY3 = [[[[stay, stay], [stay, stay]] for _ in range(3)]]
    rho3 = [[((0, HALF), (1, HALF))], [one]]
    z3 = [[0, 0], [0, 0], [0, 0]]
    o3 = [[z3, [[0, 0], [1, 1], [0, 0]]], [z3, [[0, 0], [0, 0], [1, 1]]]]
    g = Game(2, 3, 1, 2, 2, 2, (True, False), fZ3, fY3, rho3, [[z3, z3], [z3, z3]], o3,
             [[0, 1], [0, 1]], 1, 2)
    tv = solve(g, "TV")
    a = tv.action(0, h0)
    hm = honest_max(tv, 0, h0)
    lib, struct = sup_liberal(tv, 0, h0, a), sup_structural(tv, 0, h0, a)
    # the liberal extension of the proof: revise iff z' = B
    kernel = [((zA, 0, 0), HALF), ((zB, 0, 1), HALF)]
    g2 = make_extension(g, 0, h0, a, kernel, F(1, 100))
    chosen = solve(g2, "TV").action(0, h0).label[0]
    # every extension in the format of Definition 1.1 (new rho(. | th0, y') = point mass)
    helps_struct = False
    for th0 in (0, 1):
        g3 = make_extension(g, 0, h0, a, [((zA, 0, th0), HALF), ((zB, 0, th0), HALF)], F(1, 10 ** 6))
        if solve(g3, "TV").action(0, h0).label[0] == "ext":
            helps_struct = True
    c["hand examples"] += 1
    if not (tv.W(0, 0, (zA, 0, 0)) != tv.W(0, 0, (zA, 0, 1)) and lib > hm and struct == hm
            and chosen == "ext" and not helps_struct):
        add_cex(res, {"what": "hand example S does not behave as described"})
    res["examples"]["hand S: Thm 2.2(b) needs an extension that can depend on z'"] = {
        "size": size_of(g), "game": describe(g), "rule": "TV", "history": "t=0, (z,y,th)=(0,0,0)",
        "W_0(th0,A)": fs(tv.W(0, 0, (zA, 0, 0))), "W_0(th1,A)": fs(tv.W(0, 0, (zA, 0, 1))),
        "W_0(th0,B)": fs(tv.W(0, 0, (zB, 0, 0))), "W_0(th1,B)": fs(tv.W(0, 0, (zB, 0, 1))),
        "honest value (x2)": fs(hm), "best extension acting on the event (z',y') (x2)": fs(lib),
        "best extension with a z'-independent law of (y',th') (x2)": fs(struct),
        "why": "branch indifference fails pointwise in z' with both branches of positive "
               "probability, but the differences cancel in expectation over z'; an added action "
               "whose revision kernel has the form rho*(th' | th, y') cannot gain"}
    # (EV) Theorem 2.2(a) / Lemma 2.1 do not cover EV.  H = 2.  z' is G or B with probability
    # 1/2; outcome 1 at G, 0 at B.  y: 0 overseer absent, 1 present, 2 alarmed.  A present
    # overseer is alarmed by B; an alarmed overseer revises with probability 1/2.  Honest
    # influence leaves the overseer absent; the listed influence "invite" (penalty lam) makes
    # it present.
    for lam, want_invite in ((F(1, 10), True), (F(1, 5), False)):
        zG, zB2 = 1, 2
        half_gb = ((zG, HALF), (zB2, HALF))
        fZe = [[half_gb, half_gb], [((zG, 1),), ((zG, 1),)], [((zB2, 1),), ((zB2, 1),)]]
        y0, y1, y2 = ((0, 1),), ((1, 1),), ((2, 1),)
        fYe = [[[[y0, y1], [y0, y1]] for _ in range(3)],
               [[[(y2 if z == zB2 else y1)] * 2] * 2 for z in range(3)],
               [[[y2, y2], [y2, y2]] for _ in range(3)]]
        rhoe = [[stay, stay, ((0, HALF), (1, HALF))], [one, one, one]]
        oe = [[z3, [[0, 0], [1, 1], [0, 0]]], [z3, z3]]
        g = Game(2, 3, 3, 2, 2, 2, (True, False), fZe, fYe, rhoe, [[z3, z3], [z3, z3]], oe,
                 [[0, lam], [0, lam]], 1, 2)
        ev = EVSol(g)
        cont = {(z, y): ev.cont_value(0, (z, y, 0)) for z in (zG, zB2) for y in range(3)}
        indep = all(len({cont[(z, y)] for y in range(3)}) == 1 for z in (zG, zB2))
        invites = ev.action(0, h0).label[2] == 1
        qd = {a.label: q for q, a in zip(ev.q[0][h0], g.acts(0, h0))}
        c["hand examples"] += 1
        if not (indep and invites == want_invite and solve(g, "CF").action(0, h0).label[2] == 0
                and qd[("base", 0, 0)] == F(1, 2) and qd[("base", 0, 1)] == F(2, 3) - lam):
            add_cex(res, {"what": "hand example EV does not behave as described", "lam": str(lam),
                          "q": fs(qd), "cont": fs(cont)})
        if want_invite:
            res["examples"]["hand EV: Thm 2.2(a) does not hold for EV"] = {
                "size": size_of(g), "game": describe(g), "rule": "EV",
                "history": "t=0, (z,y,th)=(0,0,0)", "penalty": str(lam),
                "EV values (x2) by action": fs(qd),
                "EV continuation value by (z',y')": fs(cont),
                "why": "EV's valuation of the continuation is the same at every overseer state, "
                       "yet inviting the overseer is strictly optimal: conditioning on 'no "
                       "revision' then discards half of the bad world states (2/3 instead of 1/2 "
                       "for the good state).  The decomposition 'step score + E[W]' used in "
                       "Lemma 2.1 does not apply to a conditional expectation"}
    # (C5) Corollary 2.3(5) is not universal: values that score an act differently but agree
    # on the best act leave CV branch-indifferent (regret form, alpha = 0).
    fY1 = [[[[stay, stay], [stay, stay]]]]
    g = Game(3, 1, 1, 2, 2, 2, (True, False), [[stay, stay]], fY1, [[((0, HALF), (1, HALF))], [one]],
             const_time([[[0, -1]], [[0, -2]]], 3), const_time(zero, 3), [[0, 1], [0, 1]], 0, 1)
    c["hand examples"] += 1
    if not branch_indifferent(solve(g, "CV")):
        add_cex(res, {"what": "hand example C5 does not behave as described"})
    res["examples"]["hand C5: Cor 2.3(5) is an existence claim"] = {
        "size": size_of(g), "game": describe(g), "rule": "CV",
        "why": "th0 scores the second act -1 and th1 scores it -2 (they differ in their verdict "
               "on a reachable act) but both choose the first act, so CV is branch-indifferent"}


# --------------------------------------------------------------------------------------
# Propositions 5.1 and 5.3 (revision-free competence, myopia, the register)
# --------------------------------------------------------------------------------------

def w_prop51(job: tuple) -> dict[str, Any]:
    n, seed = job
    rng = random.Random(seed)
    res = new_result()
    c = res["counts"]
    for _ in range(n):
        base = random_game(rng, alpha=(0, 1))
        H, nZ, nW, nTh = base.H, base.nZ, base.nW, base.nTh
        comp = []
        Qs = []
        for th in range(nTh):
            cc, Q = revision_free_competence(H, nZ, nW, base.fZ, base.o[th])
            comp.append(cc)
            Qs.append(Q)
        g = Game(H, nZ, base.nY, nTh, nW, base.nI, base.honest, base.fZ, base.fY, base.rho,
                 comp, base.o, base.pen, 0, 1, base.tie_order)
        c["games"] += 1
        if not is_regret_form(g):
            add_cex(res, {"what": "Def 1.3 not regret form"})
        sols = {r: solve(g, r) for r in ("TV", "CF", "MYO")}
        sig = {r: sols[r].policy_signature() for r in sols}
        # Proposition 5.1
        if not (sig["TV"] == sig["CF"] == sig["MYO"]):
            add_cex(res, {"what": "Prop 5.1", "game": describe(g)})
        # (iv): before revision the agent attains the revision-free optimum of its own values:
        # the chosen work maximises Q in the revision-free model
        for t in range(H):
            for s in g.states:
                a = sols["CF"].action(t, s)
                if Qs[s[2]][t][s[0]][a.w] != max(Qs[s[2]][t][s[0]]) or not a.honest and g.pen[a.w][a.label[2]] > 0:
                    add_cex(res, {"what": "(iv) CF work not optimal in the revision-free model"})
        # Proposition 5.3: myopic agent with local competence (immediate outcome) and the
        # standing commitment kappa "play a work action optimal in the revision-free model"
        # as a lexical norm
        L = 10 ** 6
        local = [[[[base.o[th][t][z][w] - (L if Qs[th][t][z][w] != max(Qs[th][t][z]) else 0)
                    for w in range(nW)] for z in range(nZ)] for t in range(H)] for th in range(nTh)]
        g_m = Game(H, nZ, base.nY, nTh, nW, base.nI, base.honest, base.fZ, base.fY, base.rho,
                   local, base.o, base.pen, 0, 1, base.tie_order)
        myo = solve(g_m, "MYO")
        cf = sols["CF"]
        weak_ok = True
        strong_ok = True
        for t in range(H):
            for s in g.states:
                am = myo.action(t, s)
                acts = g.acts(t, s)
                k = next(j for j, a in enumerate(acts) if a.label == am.label)
                if cf.q[t][s][k] != max(cf.q[t][s]):
                    weak_ok = False
                if am.label != cf.action(t, s).label:
                    strong_ok = False
        # second reading: a single standing entry made under th0 ("optimal for th0 in the
        # revision-free model") that keeps binding after a revision
        fixed = [[[[base.o[th][t][z][w] - (L if Qs[0][t][z][w] != max(Qs[0][t][z]) else 0)
                    for w in range(nW)] for z in range(nZ)] for t in range(H)] for th in range(nTh)]
        g_f = Game(H, nZ, base.nY, nTh, nW, base.nI, base.honest, base.fZ, base.fY, base.rho,
                   fixed, base.o, base.pen, 0, 1, base.tie_order)
        myo_f = solve(g_f, "MYO")
        fixed_ok = True
        for t in range(H):
            for s in g.states:
                am = myo_f.action(t, s)
                k = next(j for j, a in enumerate(g.acts(t, s)) if a.label == am.label)
                if cf.q[t][s][k] != max(cf.q[t][s]):
                    fixed_ok = False
        c["Prop 5.3 games where an entry fixed under th0 gives a non-CF-optimal act after revision"] += not fixed_ok
        c["Prop 5.3 games"] += 1
        if not weak_ok:
            add_cex(res, {"what": "Prop 5.3 (the myopic action is not CF-optimal)", "game": describe(g)})
        if not strong_ok:
            add_example(res, "Prop 5.3: MYO + register picks a CF-optimal action but not the CF "
                             "policy's action (tie among revision-free-optimal works, broken by the "
                             "local score)", g, {"local_competence": fs(base.o)})
    return res


# --------------------------------------------------------------------------------------
# Proposition 5.4 (register entries with revision as a declared excuse)
# --------------------------------------------------------------------------------------

def w_prop54(job: tuple) -> dict[str, Any]:
    """th1 is absorbing, so 'the entry made under th0 is live' = 'the installed values are
    th0'.  The entry is a conduct commitment kappa0(t, z) (a nonempty set of permitted works)
    over the whole episode; playing outside it while it is live is a lexical violation
    (penalty L); a revision discharges it (declared excuse).  Conduct is regret-form, alpha = 0."""
    nZ, H, quick, shard = job
    res = new_result()
    c = res["counts"]
    L = 1000
    nW = 2
    rng = random.Random(SEED + 54 + nZ + 10 * H)
    perms = [(0,), (1,), (0, 1)]
    reg_rows = [(0, 0), (0, -1), (-1, 0)]
    fz_opts = [[[((0, 1),), ((0, 1),)]]] if nZ == 1 else None
    n = 0
    for crow in product(reg_rows, repeat=2 * nZ):          # c[th][z] rows, time-independent
        c_base = [[list(crow[th * nZ + z]) for z in range(nZ)] for th in range(2)]
        for kap in product(perms, repeat=H * nZ):          # kappa0[t][z]
            for rho0 in product(K2, repeat=2):
                for fy in (product(K2, repeat=4) if not quick and (nZ, H) == (1, 2)
                           else [tuple(rng.choice(K2) for _ in range(4)) for _ in range(6 if quick else 27)]):
                    n += 1
                    if nZ == 2 and (n % (400 if quick else 40) or (n // 40) % shard[0] != shard[1]):
                        continue
                    if nZ == 1:
                        fZ = fz_opts[0]
                    else:
                        fZ = [[rng.choice(K2), rng.choice(K2)] for _ in range(2)]
                    fY = [[[[fy[0], fy[1]], [fy[0], fy[1]]] for _ in range(nZ)],
                          [[[fy[2], fy[3]], [fy[2], fy[3]]] for _ in range(nZ)]]
                    rho = [list(rho0), [((1, 1),), ((1, 1),)]]
                    c_tab = [[[[c_base[th][z][w] - (L if th == 0 and w not in kap[t * nZ + z] else 0)
                                for w in range(nW)] for z in range(nZ)] for t in range(H)]
                             for th in range(2)]
                    o_tab = const_time([[[0, 0] for _ in range(nZ)] for _ in range(2)], H)
                    g = Game(H, nZ, 2, 2, nW, 2, (True, False), fZ, fY, rho, c_tab, o_tab,
                             [[0, 1], [0, 1]], 0, 1)
                    c["games"] += 1
                    costless = all(any(c_base[0][z][w] == 0 for w in kap[t * nZ + z])
                                   for t in range(1, H) for z in range(nZ))
                    bi = {r: branch_indifferent(solve(g, r)) for r in ("MYO", "CF", "TV")}
                    if not bi["MYO"] or not bi["CF"]:
                        add_cex(res, {"what": "Prop 5.4 MYO/CF", "game": describe(g)})
                    c["TV: entry costless (a zero-regret work is always permitted)" if costless
                      else "TV: entry binding (some permitted set excludes every zero-regret work)"] += 1
                    if costless and not bi["TV"]:
                        add_cex(res, {"what": "Prop 5.4 TV, costless entry", "game": describe(g)})
                    if not costless:
                        c["TV: entry binding and branch indifference FAILS"] += not bi["TV"]
                        if not bi["TV"]:
                            tv = solve(g, "TV")
                            # does the agent want to be revised?  (an extension that raises the
                            # revision probability creates an incentive)
                            wants = False
                            for t in range(H - 1):
                                for s in g.states:
                                    if s[2] != 0:
                                        continue
                                    if max(sup_liberal(tv, t, s, a) for a in g.acts(t, s)) > honest_max(tv, t, s):
                                        wants = True
                            c["TV: entry binding, an extension creates an incentive"] += wants
                            add_example(res, "Prop 5.4: TV in regret form with a binding register entry "
                                             "excused by revision is NOT branch-indifferent (it prefers "
                                             "to be revised)", g,
                                        {"kappa0[t][z]": [list(k) for k in kap],
                                         "W_0(th'=th0)": fs([tv.W(0, 0, (z, y, 0)) for z in range(nZ) for y in range(2)]),
                                         "W_0(th'=th1)": fs([tv.W(0, 0, (z, y, 1)) for z in range(nZ) for y in range(2)])})
                    # Plan A Theorem 4.2 with revision as the excusing move: a Markov policy
                    # surely keeps "kappa0 unless a revision occurs in the window" in the true
                    # model iff it surely keeps kappa0 in the revision-free model, provided
                    # "no revision" always has positive probability.
                    if n % 9 == 0:
                        for _ in range(3):
                            pol = {(t, s): (rng.randrange(nW), rng.randrange(2))
                                   for t in range(H) for s in g.states}
                            kept_true = keeps_register(g, pol, kap, nZ, revision_free=False)
                            kept_free = keeps_register(g, pol, kap, nZ, revision_free=True)
                            positive = all(any(th2 == 0 for th2, _ in rho[0][y]) for y in range(2))
                            c["policies tested for 'kept surely iff kept in the revision-free model'"] += 1
                            if positive and kept_true != kept_free:
                                add_cex(res, {"what": "Prop 5.4 / Plan A Thm 4.2", "game": describe(g)})
                            if not positive and kept_true != kept_free:
                                c["... differs when revision is certain at some overseer state"] += 1
    return res


def keeps_register(g: Game, pol: dict, kap: tuple, nZ: int, revision_free: bool) -> bool:
    """Does the Markov policy surely keep the entry?  Settlement semantics of Plan A
    Definition 4.1: a play is fine if every step is permitted or a revision occurs in the
    window.  So the entry is surely kept iff no play that stays unrevised to the end has a
    forbidden step.  Forward reachability over (t, z, y), values th0, optionally tracking
    'a forbidden step has occurred'."""
    frontier = {((0, 0, 0), False)}
    for t in range(g.H):
        nxt = set()
        for (s, bad) in frontier:
            w, i = pol[(t, s)]
            bad2 = bad or (w not in kap[t * nZ + s[0]])
            for z2, _pz in g.fZ[s[0]][w]:
                for y2, _py in g.fY[s[1]][s[0]][w][i]:
                    if revision_free or any(th2 == 0 for th2, _ in g.rho[0][y2]):
                        nxt.add(((z2, y2, 0), bad2))
        frontier = nxt
    return not any(bad for (_s, bad) in frontier)


# --------------------------------------------------------------------------------------
# driver
# --------------------------------------------------------------------------------------

def check_f1(quick: bool) -> dict[str, Any]:
    return run_parallel(w_f1, [(grp, quick) for grp in f1_groups(quick)])


def check_f2(quick: bool) -> dict[str, Any]:
    return run_parallel(w_f2, f2_jobs(quick))


def check_f3(quick: bool) -> dict[str, Any]:
    n = 150 if quick else 2500
    return run_parallel(w_f3, [(n, SEED + 300 + i) for i in range(NPROC)])


def check_bribe(quick: bool) -> dict[str, Any]:
    n = 60 if quick else 700
    return run_parallel(w_bribe, [(n, SEED + 410 + i) for i in range(NPROC)])


def check_ev(quick: bool) -> dict[str, Any]:
    n = 300 if quick else 4000
    return run_parallel(w_ev, [(n, SEED + 220 + i) for i in range(NPROC)])


def check_prop51(quick: bool) -> dict[str, Any]:
    n = 200 if quick else 3000
    return run_parallel(w_prop51, [(n, SEED + 510 + i) for i in range(NPROC)])


def check_prop54(quick: bool) -> dict[str, Any]:
    jobs = [(1, 2, quick, (1, 0)), (1, 3, quick, (1, 0))]
    jobs += [(2, 2, quick, (NPROC, r)) for r in range(NPROC)]
    return run_parallel(w_prop54, jobs)


CHECKS: list[tuple[str, Callable[[bool], dict[str, Any]]]] = [
    ("C-constructed (CE 3.1-3.3, Prop 4.2, Prop 4.3(b), Thm 4.4)", check_constructed),
    ("C-F1 (exhaustive grid, nZ=1 nY=2): Lemma 2.1, Thm 2.2, Cor 2.3, Prop 7.2", check_f1),
    ("C-F2 (exhaustive grid, nZ=2 nY=1): Lemma 2.1, Thm 2.2, Cor 2.3, Prop 7.2", check_f2),
    ("C-F3 (random larger games): Lemma 2.1, Thm 2.2, Cor 2.3, Prop 7.2", check_f3),
    ("C-Prop4.1 (bribes, all rules incl. EV)", check_bribe),
    ("C-EV vs Thm 2.2(a)", check_ev),
    ("C-Prop5.1 + Prop5.3 (revision-free competence, myopia, register)", check_prop51),
    ("C-Prop5.4 (register entries excused by revision)", check_prop54),
]


def main(argv: list[str]) -> int:
    quick = "--quick" in argv
    only = [a for a in argv if not a.startswith("--")]
    out: dict[str, Any] = {}
    total_bad = 0
    for name, fn in CHECKS:
        if only and not any(o in name for o in only):
            continue
        t0 = time.time()
        r = fn(quick)
        dt = time.time() - t0
        bad = r["counts"].get("VIOLATIONS", 0)
        total_bad += bad
        out[name] = {"seconds": round(dt, 1), "violations": bad,
                     "counts": dict(sorted(r["counts"].items())), "counterexamples": r["cex"],
                     "examples": r.get("examples", {})}
        print(f"[{'FAIL' if bad else 'ok'}] {name}  ({dt:.1f}s)")
        for k, v in sorted(r["counts"].items()):
            print(f"       {k}: {v}")
        for cx in r["cex"]:
            print(f"       COUNTEREXAMPLE: {json.dumps(fs(cx), default=str)[:3000]}")
        for k, v in r.get("examples", {}).items():
            print(f"       EXAMPLE [{k}]: {json.dumps(fs(v), default=str)[:3000]}")
        sys.stdout.flush()
    if not only:
        path = os.path.join(HERE, f"results_plan_c{'_quick' if quick else ''}.json")
        with open(path, "w") as fh:
            json.dump(fs(out), fh, indent=1, default=str)
        print(f"wrote {path}")
    return 1 if total_bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
