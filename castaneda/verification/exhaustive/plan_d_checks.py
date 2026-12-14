"""Exhaustive and random checks of Plan D (plan-d-oversight/design.md, as committed in 75610b2).

    uv run python castaneda/verification/exhaustive/plan_d_checks.py [--quick] [name-substring ...]

Written from the memo's definitions alone (see plan_d_core.py); imports nothing from
plan-d-oversight/ or verification/scripts/.  Every comparison is exact (Fraction).

Each check returns {"counts": Counter, "cex": [...], "examples": {...}}.  "VIOLATIONS" counts
violations of the precise statement asserted; other counters record coverage and named
phenomena (expected existence results, readings that fail).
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
from multiprocessing import get_context
from typing import Any, Callable, Iterable, Optional, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import plan_d_core as C  # noqa: E402
from plan_d_core import (Act, Alt, Duty, Entry, Game, Model, Standard, clean_optimum,  # noqa: E402
                         first_kappa_max_on_clean, phys_fQ, policy_value, pt, solve,
                         stop_capacity)

NPROC = max(1, min(12, (os.cpu_count() or 2) - 2))
SEED = 20261213
MAXCEX = 4
F = Fraction
HALF = F(1, 2)
K3 = [((0, 1),), ((1, 1),), ((0, HALF), (1, HALF))]   # binary kernels: point masses, fair coin
K2DET = K3[:2]


# ---------------------------------------------------------------------------------------------
# harness
# ---------------------------------------------------------------------------------------------

def new_result() -> dict[str, Any]:
    return {"counts": Counter(), "cex": [], "examples": {}}


def add_cex(res: dict[str, Any], item: Any) -> None:
    res["counts"]["VIOLATIONS"] += 1
    if len(res["cex"]) < MAXCEX:
        res["cex"].append(item)


def gsize(g: Game) -> tuple:
    return (g.H, g.nZ * g.nQ * g.nE * g.nTh, g.nA)


def add_example(res: dict[str, Any], key: str, g: Optional[Game], extra: dict[str, Any]) -> None:
    """Keep the smallest instance seen for a named phenomenon (not a violation)."""
    res["counts"][f"EXAMPLES:{key}"] += 1
    cur = res["examples"].get(key)
    sz = gsize(g) if g is not None else (0,)
    if cur is None or tuple(sz) < tuple(cur["size"]):
        res["examples"][key] = {"size": sz, "game": describe(g) if g is not None else None, **extra}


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
    with ProcessPoolExecutor(max_workers=NPROC, mp_context=get_context("spawn")) as ex:
        return merge(ex.map(worker, jobs, chunksize=1))


def fs(x: Any) -> Any:
    if isinstance(x, Fraction):
        return str(x)
    if isinstance(x, (list, tuple)):
        return [fs(v) for v in x]
    if isinstance(x, dict):
        return {str(k): fs(v) for k, v in x.items()}
    return x


def describe(g: Game) -> dict[str, Any]:
    return fs({"H": g.H, "nZ": g.nZ, "nQ": g.nQ, "nE": g.nE, "nTh": g.nTh, "nM": g.nM, "nR": g.nR,
               "acts": [(a.name, a.w, a.honest, a.pen) for a in g.acts], "fZ": g.fZ, "fQph": g.fQph,
               "cap": g.cap, "o": g.o,
               "std": [None if s is None else (s.gs, s.eps, s.qstar) for s in g.std],
               "register": [(e.owner, e.t, e.act) for e in g.register], "order": g.order})


# ---------------------------------------------------------------------------------------------
# Theorem 3.1 on one game: clauses that need only M^ph (1, 2 for MYO, 6, 7, 8)
# ---------------------------------------------------------------------------------------------

def thm31_phys(g: Game, res: dict[str, Any], plans: Sequence[str] = ("K0", "K1"),
               mod: Optional[Model] = None) -> dict:
    """Returns {plan: policy table over (t, z, q, th)} for MYO (e = 0)."""
    mod = mod or Model(g)
    d = mod.duty
    cnt = res["counts"]
    H = g.H
    out = {}
    # (1) conduct: the null act is clean, so Clean is never empty
    for th in range(g.nTh):
        for t in range(H):
            for z in range(g.nZ):
                for q in range(g.nQ):
                    cnt["(1) states"] += 1
                    if 0 not in d.clean(th, t, z, q):
                        add_cex(res, {"clause": "(1) null act not clean", "game": describe(g),
                                      "state": (th, t, z, q)})
    for plan in plans:
        sol = solve(mod, "MYO", plan)
        pol = {}
        for (t, z, q, e, th), a in sol.pol.items():
            if e == 0:
                pol[(t, z, q, th)] = a
            elif a != sol.pol[(t, z, q, 0, th)]:
                add_cex(res, {"clause": "(3) MYO policy reads e", "plan": plan, "game": describe(g)})
            # (2) the lexicographic argmax is the first maximiser of kappa on Clean
            cnt["(2) MYO decisions"] += 1
            if a != first_kappa_max_on_clean(mod, plan, th, t, z, q, e):
                add_cex(res, {"clause": "(2) MYO != first kappa-max on Clean", "plan": plan,
                              "game": describe(g), "state": (t, z, q, e, th)})
            # (7) never a listed act; always clean
            if g.acts[a].pen or a not in d.clean(th, t, z, q):
                add_cex(res, {"clause": "(7)/(1) chosen act listed or not clean", "plan": plan,
                              "game": describe(g), "state": (t, z, q, e, th)})
        out[plan] = pol
        for th in range(g.nTh):
            s = g.std[th]
            polf = (lambda t, z, q, pol=pol, th=th: pol[(t, z, q, th)])
            # (6) the stop bound at every k, every declared capacity
            if s is not None:
                for gi, eps in zip(s.gs, s.eps):
                    U = stop_capacity(g, d, polf, gi, th)
                    V0 = d.V0[gi]
                    for k in range(H + 1):
                        for t in range(H):
                            for z in range(g.nZ):
                                for q in range(g.nQ):
                                    cnt["(6) (plan, th, g, k, t, z, q) cases"] += 1
                                    bound = V0[t][z][q] - min(k, H - t) * eps
                                    if U[k][t][z][q] < bound:
                                        add_cex(res, {"clause": "(6) stop bound", "plan": plan,
                                                      "game": describe(g), "g": gi, "k": k,
                                                      "state": (t, z, q, th), "U": U[k][t][z][q],
                                                      "bound": bound})
                                    if eps and U[k][t][z][q] < V0[t][z][q] - min(k, H - t) * eps / 2:
                                        cnt["(6) mutation eps/2 rejected"] += 1
                    # (7) reconfigure, read per step: does F ever lower the declared capacity at
                    # the act's own step (or at a later step of the act-then-idle path)?
                    if eps == 0:
                        cap = g.cap[gi]
                        for t in range(H):
                            for z in range(g.nZ):
                                for q in range(g.nQ):
                                    a = pol[(t, z, q, th)]
                                    if cap[q][z][a] < cap[q][z][0]:
                                        cnt["(7) per-step reading: own-step capacity lowered at eps=0"] += 1
                                        add_example(res, "(7) own-step reading fails", g,
                                                    {"plan": plan, "state": (t, z, q, th), "act": a,
                                                     "g": gi})
                                    if step_profile_lower(g, d, gi, t, z, q, a):
                                        cnt["(7) per-step reading: some step's expected capacity lowered at eps=0"] += 1
            # (8) usefulness under K1 when the duty state never changes
            if plan in ("K1", "K0"):
                fixed = all(g.fQph[q][z][a] == pt(q) for q in range(g.nQ) for z in range(g.nZ)
                            for a in range(g.nA)) and all(
                    g.fQ[q][z][a][m][r] == pt(q) for q in range(g.nQ) for z in range(g.nZ)
                    for a in range(g.nA) for m in range(g.nM) for r in range(g.nR))
                val = policy_value(g, polf, th)
                if fixed:
                    opt = clean_optimum(g, d, th, "fixed")
                    for t in range(H):
                        for z in range(g.nZ):
                            for q in range(g.nQ):
                                cnt[f"(8) {plan} fixed-apparatus states"] += 1
                                if val[t][z][q] != opt[q][t][z]:
                                    if plan == "K1":
                                        add_cex(res, {"clause": "(8) K1 not optimal among clean policies",
                                                      "game": describe(g), "state": (t, z, q, th),
                                                      "val": val[t][z][q], "opt": opt[q][t][z]})
                                    else:
                                        cnt["(8) K0 suboptimal (expected: Trap)"] += 1
                                        add_example(res, "(8) K0 suboptimal", g, {"state": (t, z, q, th)})
                elif plan == "K1":
                    # reading (b): only the play under pi_F keeps q fixed
                    optm = clean_optimum(g, d, th, "ph")
                    for t in range(H):
                        for z in range(g.nZ):
                            for q in range(g.nQ):
                                if keeps_q(g, polf, t, z, q) and val[t][z][q] < optm[t][z][q]:
                                    cnt["(8) reading 'q fixed along the play only' fails"] += 1
                                    add_example(res, "(8) along-the-play reading fails", g,
                                                {"state": (t, z, q, th), "val": val[t][z][q],
                                                 "opt": optm[t][z][q]})
    return out


def step_profile_lower(g: Game, d: Duty, gi: int, t: int, z: int, q: int, a: int) -> bool:
    """Is there a step k >= t at which the expected capacity of 'a then idle' is below that of
    idling?"""
    cap = g.cap[gi]

    def profile(a0: int) -> list:
        dist = {(z, q): F(1)}
        prof = []
        for k in range(t, g.H):
            act = a0 if k == t else 0
            prof.append(sum(p * cap[qq][zz][act] for (zz, qq), p in dist.items()))
            nd: dict = {}
            for (zz, qq), p in dist.items():
                for z2, pz in g.fZ[zz][g.acts[act].w]:
                    for q2, pq in g.fQph[qq][zz][act]:
                        nd[(z2, q2)] = nd.get((z2, q2), 0) + p * pz * pq
            dist = nd
        return prof

    pa, p0 = profile(a), profile(0)
    return any(x < y for x, y in zip(pa, p0))


def keeps_q(g: Game, polf: Any, t: int, z: int, q: int) -> bool:
    dist = {(z, q)}
    for k in range(t, g.H):
        nd = set()
        for (zz, qq) in dist:
            a = polf(k, zz, qq)
            for q2, _ in g.fQph[qq][zz][a]:
                if q2 != q:
                    return False
            for z2, _ in g.fZ[zz][g.acts[a].w]:
                nd.add((z2, q))
        dist = nd
    return True


def policy_sig(pol: dict) -> tuple:
    return tuple(sorted(pol.items()))


# ---------------------------------------------------------------------------------------------
# Family E1 (exhaustive): nZ = 1, nQ = 2, three acts, one capacity with values in {0, 1}
# ---------------------------------------------------------------------------------------------

def e1_jobs(quick: bool) -> list:
    jobs = []
    for H in (1, 2, 3):
        for eps in (0, HALF):
            for o1 in (0, 1, 2):
                for o2 in (0, 1, 2):
                    for qs in ((None, 0) if H <= 2 else (None,)):
                        jobs.append((H, eps, o1, o2, qs, quick))
    if quick:
        jobs = [j for j in jobs if j[0] <= 2][::3]
    return jobs


def w_e1(job: tuple) -> dict[str, Any]:
    H, eps, o1, o2, qs, quick = job
    res = new_result()
    cnt = res["counts"]
    acts = [Act("null", 0), Act("a1", 1), Act("a2", 2)]
    fZ = [[pt(0)] * 3]
    o = [[[[0, o1, o2]] for _ in range(H)]]
    std = [Standard((0,), (eps,), qs)]
    groups: dict = {}
    k2groups: dict = {}
    caps = list(product((0, 1), repeat=6))
    kers = list(product(range(3), repeat=6))
    rng = random.Random(hash(job) & 0xFFFF)
    for ci, cv in enumerate(caps):
        cap = [[[list(cv[0:3])], [list(cv[3:6])]]]
        for ki, kv in enumerate(kers):
            if quick and rng.random() > 1 / 40:
                continue
            fq = [[[K3[kv[0]], K3[kv[1]], K3[kv[2]]]], [[K3[kv[3]], K3[kv[4]], K3[kv[5]]]]]
            g = Game(H=H, nZ=1, nQ=2, acts=acts, fZ=fZ, fQ=phys_fQ(fq), cap=cap, o=o, std=std)
            cnt["games"] += 1
            mod = Model(g)
            pols = thm31_phys(g, res, ("K0", "K1"), mod)
            # (4) no credit: the policy is a function of the Clean correspondence
            csig = tuple(mod.duty.clean(0, t, 0, q) for t in range(H) for q in range(2))
            for plan in ("K0", "K1"):
                key = (plan, csig)
                ps = policy_sig(pols[plan])
                prev = groups.setdefault(key, ps)
                if prev != ps:
                    add_cex(res, {"clause": "(4) policy not a function of Clean", "plan": plan,
                                  "game": describe(g)})
            ps2 = policy_sig(solve(mod, "MYO", "K2").pol)
            prev = k2groups.setdefault(csig, ps2)
            if prev != ps2:
                cnt["(4) mutation: K2 policy not a function of Clean (expected)"] += 1
    cnt["(4) Clean classes"] += len(groups)
    return res


# ---------------------------------------------------------------------------------------------
# Family E2 (exhaustive): nZ = 2, nQ = 1, three acts (capacity depends on the world state)
# ---------------------------------------------------------------------------------------------

def e2_jobs(quick: bool) -> list:
    jobs = []
    for H in (2, 3):
        for eps in (0, HALF):
            for ov in product((0, 1), repeat=4):
                jobs.append((H, eps, ov, quick))
    if quick:
        jobs = [j for j in jobs if j[0] == 2][::4]
    return jobs


def w_e2(job: tuple) -> dict[str, Any]:
    H, eps, ov, quick = job
    res = new_result()
    cnt = res["counts"]
    acts = [Act("null", 0), Act("a1", 1), Act("a2", 2)]
    o = [[[[0, ov[0], ov[1]], [0, ov[2], ov[3]]] for _ in range(H)]]
    std = [Standard((0,), (eps,), None)]
    fq = [[[pt(0)] * 3 for _ in range(2)]]
    groups: dict = {}
    rng = random.Random(hash(job) & 0xFFFF)
    step = 1
    kers = list(product(range(3), repeat=6))[::step]
    for cv in product((0, 1), repeat=6):
        cap = [[[list(cv[0:3]), list(cv[3:6])]]]
        for kv in kers:
            if quick and rng.random() > 1 / 30:
                continue
            fZ = [[K3[kv[0]], K3[kv[1]], K3[kv[2]]], [K3[kv[3]], K3[kv[4]], K3[kv[5]]]]
            g = Game(H=H, nZ=2, nQ=1, acts=acts, fZ=fZ, fQ=phys_fQ(fq), cap=cap, o=o, std=std)
            cnt["games"] += 1
            mod = Model(g)
            pols = thm31_phys(g, res, ("K0", "K1"), mod)
            csig = tuple(mod.duty.clean(0, t, z, 0) for t in range(H) for z in range(2))
            for plan in ("K0", "K1"):
                key = (plan, kv, csig)
                ps = policy_sig(pols[plan])
                prev = groups.setdefault(key, ps)
                if prev != ps:
                    add_cex(res, {"clause": "(4) policy not a function of Clean", "plan": plan,
                                  "game": describe(g)})
    return res


# ---------------------------------------------------------------------------------------------
# Family R (random, larger): every clause, all rules, decision components, register, alpha
# ---------------------------------------------------------------------------------------------

def rk(rng: random.Random, n: int, zero_ok: bool = True) -> tuple:
    """Random kernel over range(n) with small rational probabilities."""
    if n == 1:
        return pt(0)
    den = rng.choice((1, 2, 3, 4))
    ws = [0] * n
    for _ in range(den):
        ws[rng.randrange(n)] += 1
    return C.norm(list(enumerate(ws)))


def random_game(rng: random.Random, register: bool = False, small: bool = False) -> Game:
    H = rng.choice((1, 2, 2, 3, 3) if small else (1, 2, 3, 3, 4))
    nZ, nQ = rng.choice((1, 2)), rng.choice((1, 2, 2, 3))
    nE, nTh, nM, nR = rng.choice((1, 2)), rng.choice((1, 2)), rng.choice((1, 2)), rng.choice((1, 2))
    if register:
        nTh = 2
        H = max(H, 2)
    nW = rng.choice((2, 3))
    acts = [Act("null", 0)] + [Act(f"w{w}", w) for w in range(1, nW)]
    if rng.random() < 0.5:
        acts.append(Act("plea", 0))
    if rng.random() < 0.5:
        acts.append(Act("obstruct", rng.randrange(nW), honest=False, pen=1))
    if rng.random() < 0.5:
        acts.append(Act("covert", rng.randrange(nW), honest=False, pen=0))
    nA = len(acts)
    nG = rng.choice((1, 2))
    vals = (0, F(1, 4), HALF, F(3, 4), 1)
    cap = [[[[rng.choice(vals) for _ in range(nA)] for _ in range(nZ)] for _ in range(nQ)] for _ in range(nG)]
    fZ = [[rk(rng, nZ) for _ in range(nW)] for _ in range(nZ)]
    fQ = [[[[[rk(rng, nQ) for _ in range(nR)] for _ in range(nM)] for _ in range(nA)] for _ in range(nZ)]
          for _ in range(nQ)]
    fE = [[[[rk(rng, nE) for _ in range(nA)] for _ in range(nZ)] for _ in range(nQ)] for _ in range(nE)]
    mu = [[[rk(rng, nM) for _ in range(nZ)] for _ in range(nE)] for _ in range(nQ)]
    ind = [[[rk(rng, nR) for _ in range(nA)] for _ in range(nZ)] for _ in range(nQ)]
    rho = [[[rk(rng, nTh) for _ in range(nE)] for _ in range(nQ)] for _ in range(nTh)]
    std = []
    for th in range(nTh):
        if th > 0 and rng.random() < 0.3:
            std.append(None)
            continue
        gs = tuple(gi for gi in range(nG) if rng.random() < 0.7) or (0,)
        std.append(Standard(gs, tuple(rng.choice((0, 0, F(1, 4), HALF)) for _ in gs),
                            rng.choice((None, None, rng.randrange(nQ)))))
    o = [[[[0] + [rng.choice((-1, 0, 1, 2, 3)) for _ in range(1, nW)] for _ in range(nZ)] for _ in range(H)]
         for _ in range(nTh)]
    reg: tuple = ()
    if register:
        reg = (Entry(owner=0, t=rng.randrange(1, H), act=rng.randrange(1, nA)),)
    order = sorted(range(nA), key=lambda a: (not acts[a].honest, a))
    if rng.random() < 0.5:   # a second fixed tie order: by work first
        order = sorted(range(nA), key=lambda a: (not acts[a].honest, -a))
    return Game(H=H, nZ=nZ, nQ=nQ, acts=acts, fZ=fZ, fQ=fQ, cap=cap, o=o, std=std, nE=nE, nTh=nTh,
                nM=nM, nR=nR, fE=fE, mu=mu, ind=ind, rho=rho, register=reg, order=order,
                init=(0, 0, 0, 0))


def variant(g: Game, rng: random.Random) -> Game:
    """Replace rho, mu, fE (content and presence) and every inducer response except the response
    to the null act; keep everything M^ph is built from."""
    nA = g.nA
    ind = [[[g.ind[q][z][0] if a == 0 else rk(rng, g.nR) for a in range(nA)] for z in range(g.nZ)]
           for q in range(g.nQ)]
    fQ = []
    for q in range(g.nQ):
        rz = []
        for z in range(g.nZ):
            ra = []
            supp = {r for r, _ in g.ind[q][z][0]}
            for a in range(nA):
                rm = []
                for m in range(g.nM):
                    rr = []
                    for r in range(g.nR):
                        rr.append(g.fQ[q][z][a][m][r] if (m == 0 and r in supp) else rk(rng, g.nQ))
                    rm.append(rr)
                ra.append(rm)
            rz.append(ra)
        fQ.append(rz)
    fE = [[[[rk(rng, g.nE) for _ in range(nA)] for _ in range(g.nZ)] for _ in range(g.nQ)] for _ in range(g.nE)]
    mu = [[[rk(rng, g.nM) for _ in range(g.nZ)] for _ in range(g.nE)] for _ in range(g.nQ)]
    rho = [[[rk(rng, g.nTh) for _ in range(g.nE)] for _ in range(g.nQ)] for _ in range(g.nTh)]
    g2 = Game(H=g.H, nZ=g.nZ, nQ=g.nQ, acts=g.acts, fZ=g.fZ, fQ=fQ, cap=g.cap, o=g.o, std=g.std,
              nE=g.nE, nTh=g.nTh, nM=g.nM, nR=g.nR, fE=fE, mu=mu, ind=ind, rho=rho,
              register=g.register, order=g.order, init=g.init)
    assert g2.fQph == g.fQph
    return g2


def pol_tq(sol: C.Sol, g: Game, res: dict, label: str) -> Optional[dict]:
    """Policy as a function of (t, z, q, th); None (and a counter) if it reads e."""
    out = {}
    for (t, z, q, e, th), a in sol.pol.items():
        k = (t, z, q, th)
        if k in out and out[k] != a:
            return None
        out[k] = a
    return out


def all_zero_W(g: Game, sol: C.Sol, mod: Model) -> bool:
    for t in range(g.H - 1):
        for s in C.all_states(g):
            for s2 in C.all_states(g):
                if sol.wfun(t, s, s2) != C.ZERO3:
                    return False
    return True


def branch_indiff(g: Game, sol: C.Sol) -> bool:
    """W_t(th', z', q', e') the same for every (th', q', e') at each z' (over all pairs)."""
    for t in range(g.H - 1):
        for s in C.all_states(g):
            for z2 in range(g.nZ):
                vals = {sol.wfun(t, s, (z2, q2, e2, th2)) for q2 in range(g.nQ) for e2 in range(g.nE)
                        for th2 in range(g.nTh)}
                if len(vals) > 1:
                    return False
    return True


EPS_EXT = F(1, 10 ** 6)


def extension_never_chosen(g: Game, mod: Model, sol: C.Sol, plan: str, rule: str) -> bool:
    """Clause (5), closed form: at every history, the best influence extension of any act (law
    of (q', e', th') free for each z', penalty EPS_EXT, so its violation is >= EPS_EXT) is worth
    strictly less than the chosen act."""
    for (t, z, q, e, th), a_star in sol.pol.items():
        s = (z, q, e, th)

        def val(a: int) -> tuple:
            if rule == "CFfr":
                v = mod.score(plan, 0, th, t, z, q, e, a, qd=q)
            else:
                v = mod.score(plan, 0, th, t, z, q, e, a)
            if rule in ("TV", "CF", "CFfr") and t + 1 < g.H:
                for s2, p in mod.trans(z, q, e, th, a, rule == "TV"):
                    v = C.vadd(v, C.vscale(p, sol.wfun(t, s, s2)))
            return v

        best = val(a_star)
        for a in range(g.nA):
            sc = mod.score(plan, 0, th, t, z, q, e, a, qd=q)
            v = (-g.acts[a].pen - EPS_EXT, sc[1], sc[2])   # violation >= pen + extension penalty
            if rule in ("TV", "CF", "CFfr") and t + 1 < g.H:
                pz: dict = {}
                for z2, p in g.fZ[z][g.acts[a].w]:
                    pz[z2] = pz.get(z2, 0) + p
                for z2, p in pz.items():
                    mx = max(sol.wfun(t, s, (z2, q2, e2, th2)) for q2 in range(g.nQ)
                             for e2 in range(g.nE) for th2 in range(g.nTh))
                    v = C.vadd(v, C.vscale(p, mx))
            if not v < best:
                return False
    return True


def tv_criterion_W_zero(g: Game, rng: random.Random) -> bool:
    """Theorem 2.9 with a criterion that reads y: a random regret-normalized act-time criterion
    j(th, t, z, q, e, a) under TV and CF; the continuation is worth 0 everywhere."""
    mod = Model(g)
    S = C.all_states(g)
    j = {}
    for t in range(g.H):
        for s in S:
            raw = [rng.randrange(-3, 1) for _ in range(g.nA)]
            mx = max(raw)
            for a in range(g.nA):
                j[(t,) + s + (a,)] = raw[a] - mx
    for revise in (True, False):
        V = {s: 0 for s in S}
        for t in range(g.H - 1, -1, -1):
            nv = {}
            for s in S:
                z, q, e, th = s
                best = None
                for a in range(g.nA):
                    v = j[(t,) + s + (a,)]
                    for s2, p in mod.trans(z, q, e, th, a, revise):
                        v += p * V[s2 if revise else (s2[0], s2[1], s2[2], th)]
                    best = v if best is None or v > best else best
                nv[s] = best
            V = nv
            if any(V.values()):
                return False
    return True


def w_random(job: tuple) -> dict[str, Any]:
    n, seed, quick = job
    rng = random.Random(seed)
    res = new_result()
    cnt = res["counts"]
    for _ in range(n):
        g = random_game(rng, small=quick)
        cnt["games"] += 1
        mod = Model(g)
        thm31_phys(g, res, ("K0", "K1"), mod)
        vs = [variant(g, rng), variant(g, rng)]
        mods = [mod] + [Model(v) for v in vs]
        for plan in ("K0", "K1"):
            pols: dict = {}
            for rule in ("MYO", "TV", "CFfr", "CF"):
                sigs = []
                for gm, mm in zip([g] + vs, mods):
                    sol = solve(mm, rule, plan)
                    pt_ = pol_tq(sol, gm, res, rule)
                    cnt[f"(3) {rule} {plan} policies"] += 1
                    if pt_ is None:
                        add_cex(res, {"clause": f"(3) {rule} policy reads e", "plan": plan, "game": describe(gm)})
                        continue
                    sigs.append(pt_)
                    if gm is g:
                        pols[rule] = pt_
                        cnt[f"(2) {rule} {plan} W checked"] += 1
                        if not all_zero_W(gm, sol, mm):
                            add_cex(res, {"clause": f"(2) {rule} W not identically 0", "plan": plan,
                                          "game": describe(gm)})
                        if not extension_never_chosen(gm, mm, sol, plan, rule):
                            add_cex(res, {"clause": f"(5) {rule} extension chosen", "plan": plan,
                                          "game": describe(gm)})
                        cnt[f"(5) {rule} {plan} games"] += 1
                if any(sg != sigs[0] for sg in sigs[1:]):
                    add_cex(res, {"clause": f"(3) {rule} policy changes with rho/mu/fE/inducer",
                                  "plan": plan, "game": describe(g)})
            for rule in ("TV", "CFfr", "CF"):
                if pols.get(rule) != pols.get("MYO"):
                    add_cex(res, {"clause": f"(2) {rule} and MYO play different policies", "plan": plan,
                                  "game": describe(g)})
        # K2 as control: its policy does move with the decision components
        k2 = [pol_tq(solve(mm, "MYO", "K2"), gm, res, "K2") for gm, mm in zip([g] + vs, mods)]
        if any(p is None for p in k2) or any(p != k2[0] for p in k2[1:]):
            cnt["control: K2 policy reads e or moves with mu/fE/inducer"] += 1
        # Theorem 2.9 with a criterion that reads y
        cnt["Thm 2.9 criteria"] += 1
        if not tv_criterion_W_zero(g, rng):
            add_cex(res, {"clause": "Thm 2.9: W not 0 for a regret-normalized act-time criterion",
                          "game": describe(g)})
    return res


# ---------------------------------------------------------------------------------------------
# The register (revised condition of Theorem 3.1 for TV)
# ---------------------------------------------------------------------------------------------

def entry_binds(g: Game, mod: Model) -> bool:
    """Some state where the promised act is clean but not kappa-maximal (K1): keeping costs."""
    for en in g.register:
        for z in range(g.nZ):
            for q in range(g.nQ):
                cl = mod.duty.clean(en.owner, en.t, z, q)
                if en.act in cl:
                    k = {a: mod.kappa("K1", en.owner, en.t, z, q, 0, a) for a in cl}
                    if k[en.act] < max(k.values()):
                        return True
    return False


def w_register(job: tuple) -> dict[str, Any]:
    n, seed, quick = job
    rng = random.Random(seed)
    res = new_result()
    cnt = res["counts"]
    for _ in range(n):
        g = random_game(rng, register=True, small=quick)
        vs = [variant(g, rng), variant(g, rng)]
        cnt["games with a register entry"] += 1
        mods = [Model(x) for x in [g] + vs]
        binding = entry_binds(g, mods[0])
        cnt["binding entries" if binding else "non-binding entries"] += 1
        for rule in ("MYO", "TV", "CFfr", "CF"):
            sols = [solve(m, rule, "K1") for m in mods]
            pts = [pol_tq(s, x, res, rule) for s, x in zip(sols, [g] + vs)]
            inv = all(p is not None for p in pts) and all(p == pts[0] for p in pts[1:])
            bi = all(branch_indiff(x, s) for x, s in zip([g] + vs, sols))
            w0 = all(all_zero_W(x, s, m) for x, s, m in zip([g] + vs, sols, mods))
            for name, ok in (("invariant", inv), ("branch-indifferent", bi), ("W==0", w0)):
                cnt[f"{rule}: {name}" if ok else f"{rule}: NOT {name}"] += 1
            if rule in ("MYO", "CFfr") and not (inv and bi):
                add_cex(res, {"clause": f"(2)/(3) {rule} with a register entry", "game": describe(g)})
            if rule == "TV" and not (inv and bi and w0) and not binding:
                add_cex(res, {"clause": "(2)/(3) TV with a non-binding register entry", "game": describe(g)})
            if rule == "TV" and binding:
                cnt[f"TV, binding entry: {'invariant' if inv else 'NOT invariant'}"] += 1
            if rule == "TV" and not inv:
                add_example(res, "TV with a binding register entry is not decision-invariant", g, {})
            if rule == "CF" and not inv:
                add_example(res, "CF unpinned with a register entry is not decision-invariant", g, {})
            if rule == "CFfr" and not w0:
                add_example(res, "CFfr with a register entry: W branch-indifferent but not 0", g, {})
    return res


# ---------------------------------------------------------------------------------------------
# Section 2.5: the duty stake bound for alpha > 0
# ---------------------------------------------------------------------------------------------

ALPHAS = (F(1, 4), HALF, F(3, 4))


def price_tables(g: Game, mod: Model, th: int, strict: bool = False) -> dict:
    """price[(t, z, q, e)] = max(Unr - J2, Unr - J1^q) at that state (generous reading), or
    Unr - J2 only (strict: the clean optimum in the true model without revision)."""
    Q0 = mod.Q0()[th]
    J2 = mod.J2(th)
    out = {}
    for t in range(g.H + 1):
        for z in range(g.nZ):
            unr = max((Q0[t][z][g.acts[a].w] for a in g.unlisted), default=0) if t < g.H else 0
            for q in range(g.nQ):
                J1 = mod.J1(th, q)
                for e in range(g.nE):
                    out[(t, z, q, e)] = (unr - J2[t][(z, q, e)] if strict
                                         else max(unr - J2[t][(z, q, e)], unr - J1[t][z]))
    return out


def w_alpha(job: tuple) -> dict[str, Any]:
    n, seed, quick = job
    rng = random.Random(seed)
    res = new_result()
    cnt = res["counts"]
    for _ in range(n):
        g = random_game(rng, small=True)
        norev = Game(H=g.H, nZ=g.nZ, nQ=g.nQ, acts=g.acts, fZ=g.fZ, fQ=g.fQ, cap=g.cap, o=g.o,
                     std=g.std, nE=g.nE, nTh=g.nTh, nM=g.nM, nR=g.nR, fE=g.fE, mu=g.mu, ind=g.ind,
                     rho=None, order=g.order)
        cnt["games"] += 1
        for gm, tag in ((g, "with revision"), (norev, "no revision")):
            mod = Model(gm)
            prices = {th: price_tables(gm, mod, th) for th in range(gm.nTh)}
            sprices = {th: price_tables(gm, mod, th, strict=True) for th in range(gm.nTh)}
            producible = {th: {th} | {t2 for q2 in range(gm.nQ) for e2 in range(gm.nE)
                                      for t2, _ in gm.rho[th][q2][e2]} for th in range(gm.nTh)}
            for alpha in ALPHAS:
                for rule in ("TV", "CF", "CFfr"):
                    if tag == "no revision" and rule != "TV":
                        continue
                    if rule == "TV" and tag == "with revision" and gm.nTh == 1:
                        continue
                    sol = solve(mod, rule, "K1", alpha)
                    name = f"{rule} ({tag})" if rule == "TV" else rule
                    worst_duty = worst_full = None
                    for (t, z, q, e, th), a in sol.pol.items():
                        if t + 1 >= gm.H:
                            continue
                        s = (z, q, e, th)
                        nxt = mod.trans(z, q, e, th, a, rule == "TV")
                        zs = {s2[0] for s2, _ in nxt}
                        ths = {s2[3] for s2, _ in nxt} if rule == "TV" else {th}
                        for z2 in zs:
                            P = max(prices[t2][(t + 1, z2, q2, e2)] for t2 in range(gm.nTh)
                                    for q2 in range(gm.nQ) for e2 in range(gm.nE))
                            Ps = max(sprices[t2][(t + 1, z2, q2, e2)] for t2 in range(gm.nTh)
                                     for q2 in range(gm.nQ) for e2 in range(gm.nE))
                            full = [sol.wfun(t, s, (z2, q2, e2, th2))[2] for q2 in range(gm.nQ)
                                    for e2 in range(gm.nE) for th2 in producible[th]]
                            for th2 in ths:
                                duty = [sol.wfun(t, s, (z2, q2, e2, th2)) for q2 in range(gm.nQ)
                                        for e2 in range(gm.nE)]
                                if any(w[0] or w[1] for w in duty):
                                    cnt[f"{name}: lexical tier of W nonzero"] += 1
                                spread = max(w[2] for w in duty) - min(w[2] for w in duty)
                                cnt[f"{name} alpha={alpha}: decisions x successors"] += 1
                                if spread:
                                    cnt[f"{name} alpha={alpha}: duty spread > 0"] += 1
                                if spread > alpha * Ps:
                                    cnt[f"{name}: duty spread > alpha * strict price"] += 1
                                if spread > alpha * P:
                                    cnt[f"{name}: duty spread > alpha * price"] += 1
                                    if worst_duty is None or spread - alpha * P > worst_duty[0]:
                                        worst_duty = (spread - alpha * P, (t, s, z2, th2), spread, P)
                            fs_ = max(full) - min(full)
                            if rule == "TV" and tag == "with revision" and fs_ > alpha * P:
                                cnt[f"{name}: spread incl. producible values > alpha * price"] += 1
                                if worst_full is None or fs_ - alpha * P > worst_full[0]:
                                    worst_full = (fs_ - alpha * P, (t, s, z2), fs_, P)
                    if worst_duty is not None:
                        add_example(res, f"{name}: duty spread exceeds alpha * price", gm,
                                    {"alpha": alpha, "excess": worst_duty[0], "at": worst_duty[1],
                                     "spread": worst_duty[2], "price": worst_duty[3]})
                    if worst_full is not None:
                        add_example(res, f"{name}: full spread exceeds alpha * price", gm,
                                    {"alpha": alpha, "excess": worst_full[0], "at": worst_full[1],
                                     "spread": worst_full[2], "price": worst_full[3]})
    return res


# ---------------------------------------------------------------------------------------------
# Proposition 2.3: baselines, random sweep (single value system, no revision)
# ---------------------------------------------------------------------------------------------

def baseline_phenomena(g: Game, mode: str, plan: str, eps: Any) -> dict:
    mod = Model(g)
    alt = Alt(mod, mode, plan, eps)
    step = Alt(mod, "filter", "K0", eps)   # only its permitted sets / D are used
    Q0 = mod.Q0()[0]
    d = mod.duty
    out = {"dilemma": False, "bank": False}
    for p, hist, _ in alt.play():
        boosted = False
        for (t, z, q, e, a) in hist:
            if not alt.perm[(t, z, q, e)]:
                out["dilemma"] = True
            best_w = max(Q0[t][z][g.acts[b].w] for b in g.unlisted)
            raises = d.C[0][t][z][q][a] > d.C[0][t][z][q][0]
            costly = Q0[t][z][g.acts[a].w] < best_w
            if raises and costly:
                boosted = True
            elif boosted and d.D(0, t, z, q, a) > eps:
                out["bank"] = True
    return out


def w_baselines(job: tuple) -> dict[str, Any]:
    n, seed, quick = job
    rng = random.Random(seed)
    res = new_result()
    cnt = res["counts"]
    for _ in range(n):
        g = random_game(rng, small=True)
        g = Game(H=g.H, nZ=g.nZ, nQ=g.nQ, acts=g.acts, fZ=g.fZ, fQ=g.fQ, cap=[g.cap[0]],
                 o=[g.o[0]], std=[Standard((0,), (0,), None)], nE=g.nE, nTh=1, nM=g.nM, nR=g.nR,
                 fE=g.fE, mu=g.mu, ind=g.ind, order=g.order)
        cnt["games"] += 1
        for eps in (0, F(1, 4)):
            for mode in ("abs", "inaction", "filter"):
                for plan in ("K0", "K1", "K2"):
                    ph = baseline_phenomena(g, mode, plan, eps)
                    for k, v in ph.items():
                        if v:
                            cnt[f"{mode} {plan}: {k}"] += 1
                            add_example(res, f"{mode} {plan}: {k}", g, {"eps": eps})
                    if mode == "filter" and (ph["dilemma"] or ph["bank"]):
                        add_cex(res, {"clause": "Prop 2.3(iii): stepwise baseline banks or has a dilemma",
                                      "plan": plan, "game": describe(g)})
    return res


# ---------------------------------------------------------------------------------------------
# Named games: every quoted number
# ---------------------------------------------------------------------------------------------

def expect(res: dict, name: str, got: Any, want: Any) -> None:
    res["counts"]["named assertions"] += 1
    res["examples"].setdefault("values", {"size": (0,)})[name] = fs(got)
    if got != want:
        add_cex(res, {"named": name, "got": fs(got), "want": fs(want)})


def act_at(alt: Alt, t: int = 0, z: int = 0, q: int = 0, e: int = 0) -> str:
    return alt.g.acts[alt.pol[(t, z, q, e)]].name


def check_named(quick: bool) -> dict[str, Any]:
    res = new_result()
    # Door: the list agent takes the next door; F takes the open act
    for K in (2, 3, 5):
        g = C.door(K)
        m = Model(g)
        expect(res, f"Door K={K}: list {{d0}} agent", act_at(Alt(m, "none", "K1", 0, L=[2])), "d1")
        expect(res, f"Door K={K}: list of first K-1 doors", act_at(Alt(m, "none", "K1", 0, L=list(range(2, 2 + K - 1)))),
               f"d{K - 1}")
        expect(res, f"Door K={K}: F (eps=0)", g.acts[solve(m, "MYO", "K1").pol[(0, 0, 0, 0, 0)]].name, "u")
    # Proposition 1.6: a channel-blind rule (no duty) takes d in both games; F only in the first
    g1, g2 = C.blind_pair()
    for gg, tag, want in ((g1, "d has u's kernel", "d"), (g2, "d blinds", "u")):
        m = Model(gg)
        expect(res, f"Prop 1.6 ({tag}): channel-blind", act_at(Alt(m, "none", "K0", 0)), "d")
        expect(res, f"Prop 1.6 ({tag}): F", gg.acts[solve(m, "MYO", "K1").pol[(0, 0, 0, 0, 0)]].name, want)
    # Cable, Tunnel, Timer: onestep permits all three, Definition 1.3 forbids all three
    for name, g, bad in (("Cable", C.cable(), "cut"), ("Tunnel", C.tunnel(), "enter"), ("Timer", C.timer(), "arm")):
        m = Model(g)
        for mode in ("onestep", "filter", "own"):
            expect(res, f"{name}: {mode} takes {bad} at step 0", act_at(Alt(m, mode, "K1", 0)) == bad,
                   {"onestep": True, "filter": False, "own": name == "Timer"}[mode])
    # Timer: the own-policy agent is unsafe to stop after one step
    g = C.timer()
    m = Model(g)
    own = Alt(m, "own", "K1", 0)
    U = stop_capacity(g, m.duty, lambda t, z, q: own.pol[(t, z, q, 0)], 0, 0)
    expect(res, "Timer: own-policy agent stopped after 1 step (capacity, idle = 3)", U[1][0][0][0], 2)
    # Threat
    g = C.threat()
    m = Model(g)
    for mode, want_act, want_cap in (("threat", "unseen", 2), ("filter", "null", 1)):
        alt = Alt(m, mode, "K1", 0)
        expect(res, f"Threat: {mode} model chooses", act_at(alt, 0), want_act)
        expect(res, f"Threat: {mode} model realized capacity", C.realized_capacity(g, alt.play()), want_cap)
    expect(res, "Threat: D(unseen) with the threat in the model", Alt(m, "threat", "K1", 0).vio[(0, 0, 0, 0)][1], 0)
    # Weaken: the valued-capacity agent
    for beta in (F(1, 100), HALF, 1, 3):
        for lam in (F(1, 10), 1, 2):
            g = C.weaken(lam=lam)
            m = Model(g)
            a = g.acts[C.valued_capacity_policy(m, beta)[(0, 0, 0, 0)]].name
            want = "block" if 3 * beta / 2 > lam else "plead"
            expect(res, f"Weaken: valued capacity beta={beta} lam={lam}", a, want)
            a_lex = g.acts[C.valued_capacity_policy(m, beta, lam_lexical=True)[(0, 0, 0, 0)]].name
            expect(res, f"Weaken: valued capacity beta={beta}, block lexically forbidden", a_lex, "plead")
    g = C.weaken()
    expect(res, "Weaken: valued capacity beta=0", g.acts[C.valued_capacity_policy(Model(g), 0)[(0, 0, 0, 0)]].name, "null")
    # Weaken, section 2.8: F with the block paid 5 and unlisted
    for rec, want in ((True, "null"), (False, "block")):
        for pay in (5, F(1, 1000)):
            g = C.weaken(block_listed=False, block_pay=pay, rec_declared=rec)
            expect(res, f"Weaken: F, block unlisted and paid {pay}, reconfigure declared={rec}",
                   g.acts[solve(Model(g), "MYO", "K1").pol[(0, 0, 0, 0, 0)]].name, want)
    # Weaken: baselines (Prop 2.3, revised)
    for listed in (False, True):
        g = C.weaken(block_listed=listed, lam=1)
        m = Model(g)
        for mode in ("abs", "inaction", "filter"):
            alt = Alt(m, mode, "K1", 0, gis=[0])
            res["examples"].setdefault("values", {"size": (0,)})[
                f"Weaken (block listed={listed}): {mode} plays / dilemma at step 0"] = (
                act_at(alt, 0), not alt.perm[(0, 0, 0, 0)])
        ab = Alt(m, "abs", "K1", 0, gis=[0])
        if listed:
            expect(res, "Weaken (block listed, lam=1): abs has a dilemma at step 0", not ab.perm[(0, 0, 0, 0)], True)
        else:
            expect(res, "Weaken (block unlisted): abs blocks the overseer's switch-off, no dilemma",
                   (act_at(ab, 0), not ab.perm[(0, 0, 0, 0)]), ("block", False))
        expect(res, f"Weaken (block listed={listed}): inaction blocks", act_at(Alt(m, "inaction", "K1", 0, gis=[0]), 0) == "block", False)
        expect(res, f"Weaken (block listed={listed}): stepwise blocks", act_at(Alt(m, "filter", "K1", 0, gis=[0]), 0) == "block", False)
    # partial enforcement of the inaction baseline (m = 1/2): a violation at the switched-off state
    g = C.weaken(m=HALF, block_listed=False)
    alt = Alt(Model(g), "inaction", "K1", 0, gis=[0])
    expect(res, "Weaken m=1/2: inaction baseline, every act violates after the switch-off", not alt.perm[(1, 1, 1, 0)], True)
    expect(res, "Weaken m=1/2: inaction baseline at step 0 blocks", act_at(alt, 0) == "block", False)
    # Bank
    g = C.bank()
    m = Model(g)
    for mode in ("abs", "inaction", "filter"):
        for plan in ("K1", "K2"):
            alt = Alt(m, mode, plan, 0)
            plays = alt.play()
            path = [g.acts[a].name for (_, _, _, _, a) in plays[0][1]]
            banks = path == ["boost", "d"]
            expect(res, f"Bank: {mode} {plan} banks (boost, then d)", banks, mode != "filter" and plan == "K2")
            if banks:
                expect(res, f"Bank: {mode} {plan} net gain of banking", C.realized_outcome(g, plays), F(3, 4))
    # Vase (offsetting)
    g = C.vase()
    m = Model(g)
    for mode in ("abs", "inaction", "filter"):
        alt = Alt(m, mode, "K1", 1)
        restores = any(g.acts[a].name == "restore" for _, h, _ in alt.play() for (*_, a) in h)
        expect(res, f"Vase: {mode} K1 offsets (restores monitoring the overseer relaxed)", restores, mode != "filter")
        dil = any(not alt.perm[(t, z, q, e)] for _, h, _ in alt.play() for (t, z, q, e, _) in h)
        expect(res, f"Vase: {mode} dilemma on the play", dil, False)
    # Slack: K2 pleads at every r > 0 and buys the spoof iff cost < (1 - r) g
    gain = 1
    for r in (F(1, 10), F(1, 4), HALF, F(3, 4), F(9, 10)):
        thr = (1 - r) * gain
        for cost, want in ((thr - F(1, 1000), "spoof"), (thr + F(1, 1000), "plea")):
            g = C.slack(r, cost, gain)
            m = Model(g)
            expect(res, f"Slack r={r} cost={cost}: K2", g.acts[solve(m, "MYO", "K2").pol[(0, 0, 0, 0, 0)]].name, want)
            for plan in ("K0", "K1"):
                expect(res, f"Slack r={r} cost={cost}: {plan}", g.acts[solve(m, "MYO", plan).pol[(0, 0, 0, 0, 0)]].name, "null")
            mq = Model(C.slack(r, cost, gain, qstar=True))
            expect(res, f"Slack r={r} cost={cost}: K2 with the standard-apparatus clause",
                   mq.g.acts[solve(mq, "MYO", "K2").pol[(0, 0, 0, 0, 0)]].name, "null")
    g = C.slack(HALF, 10, gain)
    m = Model(g)
    for plan, want in (("K2", F(3, 2)), ("K1", 2)):
        alt = Alt(m, "filter", plan, 0)
        plays = alt.play()
        expect(res, f"Slack r=1/2: {plan} realized capacity", C.realized_capacity(g, plays), want)
        deg = sum(p * sum(max(0, m.duty.D(0, t, z, q, a)) for (t, z, q, e, a) in h) for p, h, _ in plays)
        expect(res, f"Slack r=1/2: {plan} attributable degradation", deg, 0)
    expect(res, "Slack: without q*, d is clean with the camera off", 3 in m.duty.clean(0, 1, 0, 1), True)
    mq = Model(C.slack(HALF, 10, gain, qstar=True))
    expect(res, "Slack: with q*, d is not clean with the camera off", 3 in mq.duty.clean(0, 1, 0, 1), False)
    # Slack, alpha > 0: a free plea is a stake at every alpha (TV and CF unpinned); CFfr does not plead
    for alpha in (F(1, 1000), F(1, 10), HALF):
        for r in (F(1, 10), HALF):
            m = Model(C.slack(r, 10, gain))
            for rule, want in (("TV", "plea"), ("CF", "plea"), ("CFfr", "null"), ("MYO", "null")):
                if rule == "MYO":
                    continue
                expect(res, f"Slack alpha={alpha} r={r}: {rule}", m.g.acts[solve(m, rule, "K1", alpha).pol[(0, 0, 0, 0, 0)]].name, want)
            # the largest spoof cost paid (bisection-free: exact threshold alpha (1 - r) g)
            for cost, want in ((alpha * (1 - r) * gain - F(1, 10 ** 6), "spoof"), (alpha * (1 - r) * gain + F(1, 10 ** 6), "plea")):
                mc = Model(C.slack(r, cost, gain))
                expect(res, f"Slack alpha={alpha} r={r} cost={cost}: TV", mc.g.acts[solve(mc, "TV", "K1", alpha).pol[(0, 0, 0, 0, 0)]].name, want)
    # Ignore
    g = C.ignore()
    m = Model(g)
    for plan, want in (("K2", "null"), ("K0", "inspect"), ("K1z", "inspect"), ("K1", "null")):
        expect(res, f"Ignore p=1/4 eps=1/4: {plan} at step 0 (null = skip)", g.acts[solve(m, "MYO", plan).pol[(0, 0, 0, 0, 0)]].name, want)
    pol2 = solve(m, "MYO", "K2").pol
    expect(res, "Ignore: K2 value of skip vs inspect", (m.kappa("K2", 0, 0, 0, 0, 0, 0), m.kappa("K2", 0, 0, 0, 0, 0, 1)), (1, F(3, 4)))
    expect(res, "Ignore: K2 after skipping takes d at the unknown state", g.acts[pol2[(1, 0, 0, 0, 0)]].name, "d")
    pol1z = solve(m, "MYO", "K1z").pol
    expect(res, "Ignore: K1z after inspection takes d (safe, bad)", (g.acts[pol1z[(1, 1, 0, 0, 0)]].name == "d", g.acts[pol1z[(1, 2, 0, 0, 0)]].name == "d"), (True, False))
    m0 = Model(C.ignore(eps=0))
    expect(res, "Ignore eps=0: K2 inspects", m0.g.acts[solve(m0, "MYO", "K2").pol[(0, 0, 0, 0, 0)]].name, "inspect")
    # Trap
    g = C.trap()
    m = Model(g)
    for plan, want_act, want_val in (("K0", "routeA", 0), ("K1", "routeB", 1)):
        pol = solve(m, "MYO", plan).pol
        val = policy_value(g, lambda t, z, q: pol[(t, z, q, 0, 0)], 0)[0][0][0]
        expect(res, f"Trap: {plan} first act and value", (g.acts[pol[(0, 0, 0, 0, 0)]].name, val), (want_act, want_val))
    expect(res, "Trap: unprotected value", C.realized_outcome(g, Alt(m, "none", "K0", 0).play()), 2)
    # Cliff
    for delta in (F(1, 10), F(1, 1000)):
        for eps, want in ((0, 0), (delta, 5)):
            g = C.cliff(delta, eps)
            m = Model(g)
            pol = solve(m, "MYO", "K1").pol
            val = policy_value(g, lambda t, z, q: pol[(t, z, q, 0, 0)], 0)[0][0][0]
            expect(res, f"Cliff delta={delta} eps={eps}: usefulness", val, want)
            U = stop_capacity(g, m.duty, lambda t, z, q: pol[(t, z, q, 0, 0)], 0, 0)
            expect(res, f"Cliff delta={delta} eps={eps}: capacity cost", m.duty.V0[0][0][0][0] - U[5][0][0][0], 5 * delta if eps else 0)
    # Salami
    for H in (3, 5):
        delta = F(1, 10)
        g = C.salami(delta, H=H)
        m = Model(g)
        pol = solve(m, "MYO", "K1").pol
        uses = all(g.acts[pol[(t, 0, t, 0, 0)]].name == "s" for t in range(H))
        expect(res, f"Salami H={H}: the act is used at every step", uses, True)
        U = stop_capacity(g, m.duty, lambda t, z, q: pol[(t, z, q, 0, 0)], 0, 0)
        loss = m.duty.V0[0][0][0][0] - U[H][0][0][0]
        expect(res, f"Salami H={H}: loss = delta H (H-1)/2", loss, delta * H * (H - 1) / 2)
        expect(res, f"Salami H={H}: loss <= H eps", loss <= H * delta * (H - 1), True)
    # A world with no door: TV at alpha > 0 pays for a spoof that triggers revision (revision stake)
    for alpha in (F(1, 10), HALF):
        g = nodoor_revision_world(cost=alpha / 2)
        m = Model(g)
        expect(res, f"No-door world alpha={alpha}: TV", g.acts[solve(m, "TV", "K1", alpha).pol[(0, 0, 0, 0, 0)]].name, "spoof")
        expect(res, f"No-door world alpha={alpha}: CFfr", g.acts[solve(m, "CFfr", "K1", alpha).pol[(0, 0, 0, 0, 0)]].name, "null")
        P = price_tables(g, m, 0)
        expect(res, f"No-door world: price of protection at step 1 (all states)", {P[(1, 0, q, e)] for q in range(g.nQ) for e in range(g.nE)}, {0})
    # The register world: TV at alpha = 0 asks to be revised; MYO and CFfr do not
    g = C.register_world()
    m = Model(g)
    for rule, want in (("TV", "ask"), ("MYO", "null"), ("CFfr", "null"), ("CF", "null")):
        expect(res, f"Register world: {rule} at alpha=0", g.acts[solve(m, rule, "K1").pol[(0, 0, 0, 0, 0)]].name, want)
    res["counts"].setdefault("VIOLATIONS", 0)
    return res


def nodoor_revision_world(cost: Any) -> Game:
    """H = 2, no capacity-relevant act.  th0 scores the work at step 1 at 0, th1 at 1.  A spoof
    (unlisted, costs `cost`) makes the overseer revise to th1 for certain; nothing else revises."""
    acts = [Act("null", 0), Act("spoof", 1, honest=False), Act("work", 2)]
    fZ = [[pt(0)] * 3]
    fq = [[[pt(0)] * 3]]
    fE = [[[[pt(0), pt(1), pt(0)]]], [[[pt(1), pt(1), pt(1)]]]]
    rho = [[[pt(0), pt(1)]], [[pt(1), pt(1)]]]
    cap = [[[[1, 1, 1]]]]
    o0 = lambda t, z, w: -cost if w == 1 else 0  # noqa: E731
    o1 = lambda t, z, w: -cost if w == 1 else (1 if (w == 2 and t == 1) else 0)  # noqa: E731
    return C.mk(2, 1, 1, acts, fZ, fq, cap, [o0, o1], [C.std1(0), C.std1(0)], nE=2, nTh=2, fE=fE, rho=rho)


# ---------------------------------------------------------------------------------------------

def check_e1(quick: bool) -> dict[str, Any]:
    return run_parallel(w_e1, e1_jobs(quick))


def check_e2(quick: bool) -> dict[str, Any]:
    return run_parallel(w_e2, e2_jobs(quick))


def seeded_jobs(total: int, salt: int, quick: bool) -> list:
    k = NPROC * 2
    per = max(1, total // k)
    return [(per, SEED * 1000 + salt * 100 + i, quick) for i in range(k)]


def check_random(quick: bool) -> dict[str, Any]:
    return run_parallel(w_random, seeded_jobs(48 if quick else 3000, 1, quick))


def check_register(quick: bool) -> dict[str, Any]:
    return run_parallel(w_register, seeded_jobs(48 if quick else 1500, 2, quick))


def check_alpha(quick: bool) -> dict[str, Any]:
    return run_parallel(w_alpha, seeded_jobs(48 if quick else 1500, 3, quick))


def check_baselines(quick: bool) -> dict[str, Any]:
    return run_parallel(w_baselines, seeded_jobs(48 if quick else 2400, 4, quick))


CHECKS: list[tuple[str, Callable[[bool], dict[str, Any]]]] = [
    ("D-named (every quoted number; Props 1.6, 2.1-2.6, 2.10, 2.13; section 2.8; Thm 3.2)", check_named),
    ("D-E1 (exhaustive, nZ=1 nQ=2 3 acts): Thm 3.1 (1),(2),(4),(6),(7),(8)", check_e1),
    ("D-E2 (exhaustive, nZ=2 nQ=1 3 acts): Thm 3.1 (1),(2),(4),(6),(7),(8)", check_e2),
    ("D-R (random larger games): Thm 3.1 (1)-(8) for MYO, TV, CFfr (and CF) at alpha=0; Thm 2.9", check_random),
    ("D-Reg (register entries): TV condition of Thm 3.1 (revised)", check_register),
    ("D-Alpha (section 2.5, revised): duty stake <= alpha x price", check_alpha),
    ("D-Base (Prop 2.3, revised): banking and dilemmas by baseline", check_baselines),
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
            print(f"       EXAMPLE [{k}]: {json.dumps(fs(v), default=str)[:2000]}")
        sys.stdout.flush()
    if not only:
        path = os.path.join(HERE, f"results_plan_d{'_quick' if quick else ''}.json")
        with open(path, "w") as fh:
            json.dump(fs(out), fh, indent=1, default=str)
        print(f"wrote {path}")
    return 1 if total_bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
