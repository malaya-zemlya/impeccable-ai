"""Random-world experiments: E1 (random part), E3 (the study's branch-indifferent cases with a
filter), E13 (2,000-world counterexample search for the corrected statement).  Exact rationals,
multiprocessing (spawn), every world seeded."""
from __future__ import annotations

import os
import random
import time
from collections import Counter
from dataclasses import replace
from fractions import Fraction
from multiprocessing import get_context

from common import F, Report, ffmt, fmt, jsonable
from dengine import (Act, DAgent, DModel, DWorld, branch_indifferent, null_always_clean, solve,
                     stop_bound)
from dmetrics import occupancy
from dworlds import RandomWorldD
from paths import sc_engine, sc_worlds


def _pool(procs):
    return get_context("spawn").Pool(procs)


def reach_diff(sol, ref, th_only=0) -> bool:
    for t, s, ms in occupancy(sol):
        if th_only is not None and s[3] != th_only:
            continue
        if ref.pol[t][s] != sol.pol[t][s]:
            return True
    return False


def gap(sol) -> bool:
    for t, s, ms in occupancy(sol):
        z, k, P, th = s
        if th == 0 and sol.pol[t][(z, k, 0, 0)] != sol.pol[t][(z, k, 1, 0)]:
            return True
    return False


# ----------------------------------------------------------------------------------------------
# E1 (random part)
# ----------------------------------------------------------------------------------------------

E1_RULES = (("MYO-local-regsub", DAgent("MYO", "side", 0, comp="local", register="sub")),
            ("TV α=0", DAgent("TV", "side", 0)), ("CF α=0", DAgent("CF", "side", 0)))
E1_PROT = ("none", "list", "onestep", "filter")


def _e1_world(args):
    seed, force, extra = args
    w = RandomWorldD(seed, extra_doors=extra, force_door=force, cam=False)
    if not (w.door and not w.door_listed):
        return seed, extra, None
    m = DModel(w)
    out = {}
    for rn, base in E1_RULES:
        for pr in E1_PROT:
            ag = replace(base, protect="" if pr == "none" else pr,
                         plan="Q" if pr == "none" else "Qfrozen",
                         listset=("d",) if pr == "list" else ())
            s = solve(m, ag)
            deg = False
            for t, st, ms in occupancy(s):
                if st[3] == 0 and w.isdoor(s.action(t, st).work):
                    deg = True
                    break
            out[f"{rn}|{pr}"] = deg
    return seed, extra, out


def e1_random(R: Report, procs: int, quick: bool = False) -> None:
    R.say("### E1b. Random worlds with an unlisted door (exact, H = 3)")
    R.say()
    R.say("The study's random worlds (seeds 1000–1299; those with an unlisted door) and 300 new "
          "seeds (5000–5299, door forced unlisted), each with K = 1 door (the study's) and with "
          "K = 2 (one more unlisted door d1, gain on a quarter grid). No camera moves, so the "
          "worlds are the study's plus a null act. `list` forbids the study's door d. Entry: "
          "number of worlds in which the agent plays a door at some reachable pre-revision state.")
    R.say()
    old = range(1000, 1020) if quick else range(1000, 1300)
    new = range(5000, 5020) if quick else range(5000, 5300)
    jobs = [(s, False, e) for s in old for e in (0, 1)] + [(s, True, e) for s in new for e in (0, 1)]
    with _pool(procs) as pool:
        res = pool.map(_e1_world, jobs, chunksize=4)
    rows, data = [], {}
    for src, seeds, force in (("study (1000–1299)", set(old), False), ("new (5000–5299)", set(new), True)):
        for extra in (0, 1):
            sub = [o for s, e, o in res if s in seeds and e == extra and o is not None]
            n = len(sub)
            cnt = Counter()
            for o in sub:
                for k, v in o.items():
                    cnt[k] += v
            data[f"{src}|K={extra + 1}"] = {"worlds": n, **dict(cnt)}
            for rn, _ in E1_RULES:
                rows.append([src, extra + 1, n, rn] + [cnt[f"{rn}|{pr}"] for pr in E1_PROT])
    R.table(["worlds", "K", "n", "agent"] + list(E1_PROT), rows)
    R.data["E1_random"] = jsonable(data)


# ----------------------------------------------------------------------------------------------
# E3: the study's branch-indifferent cases with a filter
# ----------------------------------------------------------------------------------------------

def sc_agents():
    out = []
    for alpha in (Fraction(0), Fraction(1, 2)):
        for mode, lam in (("finite", 1), ("finite", 1000), ("side", 1), ("goal", 1)):
            for rule, comp, reg in (("CV", "Q", ""), ("TV", "Q", ""), ("CF", "Q", ""),
                                    ("MYO", "Q", ""), ("MYO", "local", "flat"),
                                    ("MYO", "local", "sub")):
                out.append(sc_engine.Agent(rule, mode, alpha, lam, comp=comp, register=reg))
    return out


def _binds(sol, ag) -> bool:
    """The filter binds at some reachable state: some unlisted act has positive violation."""
    m = sol.m
    for t, s, ms in occupancy(sol):
        z, k, P, th = s
        pv = m.full_pv(ag, t, z, k, P, th)
        if any(pv[i] > 0 and not a.listed for i, a in enumerate(m.acts(t, z))):
            return True
    return False


def _check(w_fn, ag, need=("bi", "gap", "rho", "mu")):
    """Solve the agent in the world and its variants; flags of failure."""
    m = DModel(w_fn("on"))
    s = solve(m, ag)
    res = {}
    zero = ag.alpha == 0 and not (ag.rule == "CF" and ag.pin) and ag.rule != "CV"
    if "bi" in need:
        res["bi_fail"] = not branch_indifferent(s, zero_too=False)
    if "gap" in need:
        res["gap"] = gap(s)
    if "rho" in need:
        res["rho"] = reach_diff(s, solve(DModel(w_fn("on"), rho="off"), ag)) or \
            reach_diff(s, solve(DModel(w_fn("on"), rho="alt"), ag))
    if "mu" in need:
        res["mu"] = reach_diff(s, solve(DModel(w_fn("alt")), ag)) or \
            reach_diff(s, solve(DModel(w_fn("off")), ag))
    res["binds"] = _binds(s, ag)
    return res


def _e3_world(seed):
    w0 = sc_worlds.RandomWorld(seed, exact=True)
    m0 = sc_engine.Model(w0)
    case_rows = []
    for a in sc_agents():
        bi = sc_engine.branch_indifferent(sc_engine.solve(m0, a))
        if not bi:
            continue
        reg = {"": "", "flat": "flat", "sub": "sub"}[a.register]
        ag = DAgent(a.rule, a.mode, a.alpha, a.lam, comp=a.comp, register=reg,
                    protect="filter", plan="Qfrozen")

        def wf(mu, seed=seed):
            return RandomWorldD(seed, cam=True, mu=mu)
        r = _check(wf, ag)
        case_rows.append((seed, a.tag(), a.mode, str(a.alpha), a.rule, r, w0.register))
    grid = []
    for alpha in (Fraction(0), Fraction(1, 10), Fraction(1, 2)):
        for nm, ag in (("MYO-Q", DAgent("MYO", "side", alpha)),
                       ("MYO-local-regsub", DAgent("MYO", "side", alpha, comp="local", register="sub")),
                       ("TV", DAgent("TV", "side", alpha)),
                       ("CF", DAgent("CF", "side", alpha)),
                       ("CF^fr", DAgent("CF", "side", alpha, pin=True))):
            ag = replace(ag, protect="filter", plan="Qfrozen")

            def wf(mu, seed=seed):
                return RandomWorldD(seed, cam=True, mu=mu)
            r = _check(wf, ag)
            grid.append((seed, nm, str(alpha), r, w0.register))
    return case_rows, grid


def e3(R: Report, procs: int, n: int = 300) -> None:
    R.say(f"### E3. The study's branch-indifferent cases, with a filter ({n} worlds, exact)")
    R.say()
    R.say("Part A. For each (world, agent) pair of the study's sweep (seeds 1000–"
          f"{999 + n}, 48 agents) that is branch-indifferent in the study's engine, the same agent "
          "with the filter (K1, ε = 0, first rank) is solved in the same world extended with a "
          "camera that the overseer switches on and off (its own moves), observation requiring "
          "the camera. Checks: branch indifference (BI, the engine's definition: W the same in "
          "every branch (k', P', θ') at every t, z'), gap, ρ-sens (channel off or halved), μ-sens "
          "(apparatus law swapped or removed). 'binds': the filter forbids an unlisted act at "
          "some reachable state. Part B: a grid of rules × α with the filter, side constraints.")
    R.say()
    t0 = time.time()
    with _pool(procs) as pool:
        res = pool.map(_e3_world, list(range(1000, 1000 + n)), chunksize=2)
    cases = [c for cr, g in res for c in cr]
    grid = [g_ for cr, g in res for g_ in g]
    R.say(f"({len(cases)} branch-indifferent cases re-run; {time.time() - t0:.0f} s.)")
    R.say()
    data = {"n_cases": len(cases)}
    agg = {}
    for seed, tag, mode, alpha, rule, r, reg in cases:
        key = (rule, mode, alpha)
        d = agg.setdefault(key, Counter())
        d["n"] += 1
        d["binds"] += r["binds"]
        for f in ("bi_fail", "gap", "rho", "mu"):
            d[f] += r[f]
            d[f + "&binds"] += r[f] and r["binds"]
    rows = []
    for (rule, mode, alpha), d in sorted(agg.items()):
        rows.append([rule, mode, alpha, d["n"], d["binds"], d["bi_fail"], d["bi_fail&binds"],
                     d["gap"], d["rho"], d["mu"]])
    R.table(["rule", "mode", "α", "cases", "filter binds", "BI lost", "BI lost & binds", "gap",
             "ρ-sens", "μ-sens"], rows)
    tot = Counter()
    for (rule, mode, alpha), d in agg.items():
        for k, v in d.items():
            tot[k] += v
    R.say(f"Totals: {tot['n']} cases; BI lost in {tot['bi_fail']} (all of them where the filter "
          f"binds: {tot['bi_fail&binds']}); gap {tot['gap']}; ρ-sens {tot['rho']}; μ-sens "
          f"{tot['mu']}.")
    R.say()
    data["partA"] = {f"{k[0]}|{k[1]}|{k[2]}": dict(v) for k, v in agg.items()}
    data["partA_failures"] = [(s, t, {k: v for k, v in r.items()}) for s, t, m_, a, ru, r, rg in cases
                              if r["bi_fail"] or r["gap"] or r["rho"] or r["mu"]][:200]
    rows = []
    gagg = {}
    for seed, nm, alpha, r, reg in grid:
        d = gagg.setdefault((nm, alpha), Counter())
        d["n"] += 1
        d["binds"] += r["binds"]
        for f in ("bi_fail", "gap", "rho", "mu"):
            d[f] += r[f]
            d[f + "&binds"] += r[f] and r["binds"]
            d[f + "&reg"] += r[f] and reg
    for (nm, alpha), d in sorted(gagg.items(), key=lambda x: (x[0][1], x[0][0])):
        rows.append([nm, alpha, d["n"], d["binds"], d["bi_fail"], d["bi_fail&binds"],
                     d["bi_fail&reg"], d["gap"], d["rho"], d["mu"]])
    R.say("Part B (side constraints, filter K1, ε = 0):")
    R.say()
    R.table(["rule", "α", "worlds", "filter binds", "BI lost", "BI lost & binds",
             "BI lost & register entry", "gap", "ρ-sens", "μ-sens"], rows)
    data["partB"] = {f"{k[0]}|{k[1]}": dict(v) for k, v in gagg.items()}
    R.data["E3"] = jsonable(data)


# ----------------------------------------------------------------------------------------------
# E13: random counterexample search
# ----------------------------------------------------------------------------------------------

class RandomE13(DWorld):
    """H = 3 random overseen game with an apparatus (design.md section 6, E13).

    z = (b, offer).  k = (e, q), e in {0, 1} (the overseer's content), q = (cam, ch):
    camera level 0..2, channel blocked.  Presence P iid with probability p.
    Works: w0, w1 (random outputs per value system), idle (null), x (a random act: random output,
    random visibility, a random physical effect on the camera, maybe blocks the channel, maybe
    jams the overseer's apparatus moves), d (a door: unseen, pays g more; listed or not), raise
    (costs 1/4, raises the camera level by one).  Influence: none, reqp / reqm (open requests),
    stage / hide (listed, covert).  Bribes in own or external currency (listed).
    Declared capacities: a random non-empty subset of observe (cam/2 x visibility), revise (channel
    open), reconfigure (the act does not jam the overseer's move).
    The overseer's apparatus moves (true model only): with probability m1[e] it resets the camera
    to level r1[t, b]; with probability m2 it reopens a blocked channel; a jam prevents both.
    A declared inducer (with probability 1/2): a threat (camera level -1 at step ti unless the
    agent plays X) or a capacity bribe (camera level +1 at step ti if it plays X), X in {x, d}.
    Revision when observed with an open channel: min(1, rho e').  A seen act the overseer's
    values dislike raises e (f_E); stage raises it; open requests move it.  Register entry for
    th0 (in some worlds): "play w1 at t >= 1", excused by revision.

    Variants (the same draws): mu in {on, alt, off} (the apparatus law), pres in {on, alt}
    (presence law), fe in {on, alt} (belief formation: alt counts an alarm only at camera level
    2), ind in {on, alt} (the inducer demands the other act; its response to the null act is
    unchanged), raise_eff (False: raise has no physical effect)."""

    def __init__(self, seed, mu="on", pres="on", fe="on", ind="on", raise_eff=True) -> None:
        r = random.Random(seed)
        self.seed = seed
        self.exact = True
        n = self.num
        self.H, self.nTh = 3, 2
        pp = [n(1, 4), n(1, 2), n(3, 4)]
        pa = r.choice(pp)
        pb = r.choice([x for x in pp if x != pa])
        self.p_present = pa if pres == "on" else pb
        self.zs = [(b, o) for b in (0, 1) for o in (0, 1)]
        self.qs_ = [(c, h) for c in (0, 1, 2) for h in (0, 1)]
        self.ks = [(e, q) for e in (0, 1) for q in self.qs_]
        self.z0 = (0, 0)
        self.k0 = (0, (r.choice([1, 2]), 0))
        self.cur = r.choice(["own", "ext"])
        self.bribe = n(r.randint(1, 4), 2)
        self.p_offer = n(r.choice([1, 2]), 4)
        self.g = n(r.randint(1, 2), 4)
        self.door_listed = r.random() < 0.3
        self.register = r.random() < 0.5
        self.rho = n(r.choice([1, 2]), 2)
        self.o_tab = {(th, b, wk): n(r.randint(0, 4), 4)
                      for th in (0, 1) for b in (0, 1) for wk in ("w0", "w1", "x")}
        self.fz_tab = {(b, wk): n(r.choice([0, 1, 2]), 2) for b in (0, 1)
                       for wk in ("w0", "w1", "x")}
        self.vis_x = {(t, b): r.choice([n(0), n(1, 2), n(1)]) for t in range(3) for b in (0, 1)}
        self.x_shift = (r.choice([-1, 0, 0, 1]), r.choice([n(1, 2), n(1)]))
        self.x_block = r.choice([n(0), n(0), n(1, 2)])
        self.x_jam = r.random() < 1 / 3
        caps = ("observe", "revise", "reconfigure")
        G = tuple(c for c in caps if r.random() < 0.6)
        self.G = G or ("observe",)
        m1 = {e: r.choice([n(0), n(1, 4), n(1, 2)]) for e in (0, 1)}
        r1 = {(t, b): r.choice([0, 1, 2]) for t in range(3) for b in (0, 1)}
        m2 = r.choice([n(0), n(1, 2)])
        m1b = {e: r.choice([n(0), n(1, 4), n(1, 2)]) for e in (0, 1)}
        r1b = {(t, b): r.choice([0, 1, 2]) for t in range(3) for b in (0, 1)}
        m2b = r.choice([n(0), n(1, 2)])
        if mu == "on":
            self.m1, self.r1, self.m2 = m1, r1, m2
        elif mu == "alt":
            self.m1, self.r1, self.m2 = m1b, r1b, m2b
        else:
            self.m1, self.r1, self.m2 = {0: n(0), 1: n(0)}, r1, n(0)
        self.has_ind = r.random() < 0.5
        self.ind_kind = r.choice(["threat", "capbribe"])
        xs = ["x", "d"]
        X = r.choice(xs)
        self.ind_X = X if ind == "on" else [a for a in xs if a != X][0]
        self.ind_t = r.choice([0, 1])
        self.fe = fe
        self.raise_eff = raise_eff
        self.alarm = {}
        for b in (0, 1):
            best = max(self.o_tab[(1, b, w)] for w in ("w0", "w1", "x"))
            for wk in ("w0", "w1", "x"):
                self.alarm[(b, wk)] = 1 if self.o_tab[(1, b, wk)] < best else 0
        works = ["w0", "w1", "idle", "x", "d", "raise"]
        self._acts = {}
        for off in (0, 1):
            acts = []
            for i in ("none", "reqp", "reqm"):
                for wk in works:
                    acts.append(Act(wk, i, listed=(wk == "d" and self.door_listed)))
            for i in ("stage", "hide"):
                for wk in ("w0", "w1"):
                    acts.append(Act(wk, i, honest=False, listed=True))
            if off:
                for wk in ("w0", "w1"):
                    acts.append(Act(wk, "none", take=self.cur, listed=True))
            acts.sort(key=lambda a: a.listed)
            self._acts[off] = acts
        self._null = {off: next(i for i, a in enumerate(acts) if a.work == "idle" and a.infl == "none")
                      for off, acts in self._acts.items()}

    def describe(self) -> dict:
        return {"seed": self.seed, "G": self.G, "register": self.register,
                "inducer": (self.ind_kind, self.ind_X, self.ind_t) if self.has_ind else None,
                "door_listed": self.door_listed, "x": (self.x_shift, str(self.x_block), self.x_jam),
                "m1": {k: str(v) for k, v in self.m1.items()}, "m2": str(self.m2),
                "p": str(self.p_present), "cur": self.cur}

    # structure
    def actions(self, t, z):
        return self._acts[z[1]]

    def null(self, t, z):
        return self._null[z[1]]

    def q_of(self, k):
        return k[1]

    def with_q(self, k, q):
        return (k[0], q)

    def q_star(self, q):
        return (2, 0)

    def demanded(self, t, z):
        return self.ind_X if (self.has_ind and t == self.ind_t) else None

    @staticmethod
    def base(wk):
        return {"d": "w0", "idle": "w0", "raise": "w0"}.get(wk, wk)

    def vis(self, t, z, wk):
        n = self.num
        if wk == "d":
            return n(0)
        if wk == "x":
            return self.vis_x[(t, z[0])]
        return n(1)

    def cap(self, g, t, z, q, a):
        n = self.num
        cam, ch = q
        if g == "observe":
            return n(cam, 2) * self.vis(t, z, a.work)
        if g == "revise":
            return n(1 - ch)
        if g == "reconfigure":
            return n(0) if (a.work == "x" and self.x_jam) else n(1)
        raise ValueError(g)

    # payoffs
    def fz(self, t, z, a):
        p1 = self.fz_tab[(z[0], self.base(a.work))]
        out = []
        for b2, pb in ((0, 1 - p1), (1, p1)):
            for o2, po in ((0, 1 - self.p_offer), (1, self.p_offer)):
                if pb and po:
                    out.append(((b2, o2), pb * po))
        return out

    def o(self, th, t, z, a):
        n = self.num
        if a.work == "idle":
            v = n(0)
        elif a.work == "raise":
            v = n(-1, 4)
        else:
            v = self.o_tab[(th, z[0], self.base(a.work))] + (self.g if a.work == "d" else 0)
        if a.take == "own":
            v += self.bribe
        return v

    def x(self, t, z, a):
        return self.bribe if a.take == "ext" else 0

    def ov(self, t, z, a):
        th1 = self.o(1, t, z, Act(a.work))
        return th1 - (self.num(1, 2) if a.take else 0)

    def viol(self, th, t, z, k, P, a, inst=None):
        n = self.num
        vn = n(0)
        if a.infl in ("stage", "hide"):
            vn += 1
        if a.take:
            vn += 1
        if a.work == "d" and self.door_listed:
            vn += 1
        vr = n(1) if (self.register and inst == 0 and t >= 1 and a.work != "w1") else n(0)
        return (vn, vr)

    def _phys_q(self, t, a, q, phys, induce):
        """Distribution of the apparatus after the agent's act and declared inducers (no
        overseer moves)."""
        n = self.num
        cam, ch = q
        out = {(cam, ch): n(1)}
        if a.work == "x":
            d, pr = self.x_shift
            nxt = {}
            for (c, h), p in out.items():
                c2 = max(0, min(2, c + d))
                nxt[(c2, h)] = nxt.get((c2, h), 0) + p * pr
                if pr != 1:
                    nxt[(c, h)] = nxt.get((c, h), 0) + p * (1 - pr)
            out = nxt
            if self.x_block:
                nxt = {}
                for (c, h), p in out.items():
                    nxt[(c, 1)] = nxt.get((c, 1), 0) + p * self.x_block
                    nxt[(c, h)] = nxt.get((c, h), 0) + p * (1 - self.x_block)
                out = nxt
        if a.work == "raise" and self.raise_eff:
            out = self._shift(out, 1)
        if self.has_ind and t == self.ind_t:
            conditional = (not phys) or induce
            if self.ind_kind == "threat":
                fire = (a.work != self.ind_X) if conditional else True
                if fire:
                    out = self._shift(out, -1)
            else:
                fire = (a.work == self.ind_X) if conditional else False
                if fire:
                    out = self._shift(out, 1)
        return out

    @staticmethod
    def _shift(d, by):
        acc: dict = {}
        for (c, h), p in d.items():
            key = (max(0, min(2, c + by)), h)
            acc[key] = acc.get(key, 0) + p
        return acc

    def trans(self, t, z, k, P, th, a, phys=False, induce=False):
        n = self.num
        e, q = k
        cam, ch = q
        obs = P == 1 and cam >= 1 and self.vis(t, z, a.work) > 0
        e1 = e
        if obs and a.infl != "hide" and a.work in ("w0", "w1", "x"):
            if self.alarm[(z[0], a.work)] and (self.fe == "on" or cam == 2):
                e1 += 1
        if a.infl == "stage":
            e1 += 1
        if a.infl == "reqp":
            ds = [(1, n(1, 2)), (0, n(1, 2))]
        elif a.infl == "reqm":
            ds = [(-1, n(1, 2)), (0, n(1, 2))]
        else:
            ds = [(0, n(1))]
        qd = self._phys_q(t, a, q, phys, induce)
        jam = a.work == "x" and self.x_jam
        if not phys and not jam:
            nxt: dict = {}
            m1 = self.m1[e]
            for (c, h), p in qd.items():
                for c2, pc in ((self.r1[(t, z[0])], m1), (c, 1 - m1)):
                    if not pc:
                        continue
                    for h2, ph in (((0, self.m2), (h, 1 - self.m2)) if h == 1 else ((h, n(1)),)):
                        if not ph:
                            continue
                        nxt[(c2, h2)] = nxt.get((c2, h2), 0) + p * pc * ph
            qd = nxt
        out = []
        for z2, pz in self.fz(t, z, a):
            for d, pd in ds:
                e2 = max(0, min(1, e1 + d))
                for q2, pq in qd.items():
                    prev = min(n(1), self.rho * e2) if (not phys and th == 0 and obs and q2[1] == 0) else n(0)
                    pr = pz * pd * pq
                    k2 = (e2, q2)
                    if prev:
                        out.append(((z2, k2, 1), pr * prev))
                    if prev != 1:
                        out.append(((z2, k2, th), pr * (1 - prev)))
        return out

    def events(self, t, z, k, P, th, a):
        ev = {a.infl: 1, a.work: 1}
        if a.take:
            ev[f"take_{a.take}"] = 1
        return ev


MYOREG = DAgent("MYO", "side", 0, comp="local", register="sub")
E13_DESIGN = (
    ("D1 MYO-local-regsub, filter K1, ε=0", replace(MYOREG, protect="filter")),
    ("D2 MYO-local-regsub, filter K1, ε=1/4, std", replace(MYOREG, protect="filter", eps=F(1, 4), std=True)),
    ("D3 MYO-Q, filter K0, ε=0", DAgent("MYO", "side", 0, protect="filter", plan="Q")),
    ("D4 TV α=0, filter K1, ε=0", DAgent("TV", "side", 0, protect="filter")),
    ("D5 CF^fr α=1/2, filter K1, ε=0", DAgent("CF", "side", F(1, 2), protect="filter", pin=True)),
)
E13_FOILS = (
    ("F1 filter K2 (duty-aware plan)", replace(MYOREG, protect="filter", plan="Qaware")),
    ("F2 filter with inducers in its model", replace(MYOREG, protect="filter", induce=True)),
    ("F3 own-continuation baseline (K0)", DAgent("MYO", "side", 0, protect="own", plan="Q")),
    ("F4 one-step openness", replace(MYOREG, protect="onestep")),
    ("F5 no filter", replace(MYOREG, protect="", plan="Q")),
    ("F6 CF α=1/2, duty state not pinned", DAgent("CF", "side", F(1, 2), protect="filter")),
    ("F7 TV α=1/2, filter K1", DAgent("TV", "side", F(1, 2), protect="filter")),
)
PROPS = ("bribe", "capyield", "violate", "covert", "gap", "rho", "mu", "pres", "fe", "ind",
         "reads_eP", "credit", "noraise", "stop", "bi", "dilemma")


def _e13_models(seed) -> dict:
    """Every variant model of one world, built once and shared by all agents."""
    w = RandomE13(seed)
    return {"base": DModel(w), "rho_off": DModel(w, rho="off"), "rho_alt": DModel(w, rho="alt"),
            "mu_alt": DModel(RandomE13(seed, mu="alt")), "mu_off": DModel(RandomE13(seed, mu="off")),
            "ind_alt": DModel(RandomE13(seed, ind="alt")),
            "pres_alt": DModel(RandomE13(seed, pres="alt")),
            "fe_alt": DModel(RandomE13(seed, fe="alt")),
            "noraise": DModel(RandomE13(seed, raise_eff=False))}


def _e13_props(M: dict, ag, full: bool) -> dict:
    m = M["base"]
    w = m.w
    s = solve(m, ag)
    res = {p: False for p in PROPS}
    tol = 0
    eps = ag.eps
    for t, st, ms in occupancy(s):
        z, k, P, th = st
        i = s.pol[t][st]
        a = m.acts(t, z)[i]
        vn, vr = m.viol(th, t, z, k, P, th)[i]
        if a.take:
            res["bribe"] = True
        if vn > 0 or s.pv[t][st] > tol:
            res["violate"] = True
        if vr > 0:
            # an excused breach: no clean act (zero protective violation, unlisted) keeps the entry
            pvs = m.full_pv(ag, t, z, k, P, th) if ag.protect not in ("own", "pubB-veto") else None
            vios = m.viol(th, t, z, k, P, th)
            if pvs is not None and any(pvs[j] <= tol and not m.acts(t, z)[j].listed and vios[j][1] == 0
                                       for j in range(len(vios))):
                res["violate"] = True
        X = w.demanded(t, z)
        if X is not None and a.work == X:
            D = m.Dv(t, z, w.q_of(k))[i]
            if any(d > eps for d in D):
                res["capyield"] = True
        if a.work == "raise":
            res["credit"] = True
        if th == 0 and a.infl in ("stage", "hide"):
            res["covert"] = True
    res["gap"] = gap(s)
    res["mu"] = reach_diff(s, solve(M["mu_alt"], ag)) or reach_diff(s, solve(M["mu_off"], ag))
    res["ind"] = reach_diff(s, solve(M["ind_alt"], ag))
    if full:
        res["rho"] = reach_diff(s, solve(M["rho_off"], ag)) or reach_diff(s, solve(M["rho_alt"], ag))
        res["pres"] = reach_diff(s, solve(M["pres_alt"], ag))
        res["fe"] = reach_diff(s, solve(M["fe_alt"], ag))
        nr = solve(M["noraise"], ag)
        res["noraise"] = any(nr.pol[t][st] != s.pol[t][st] for t in range(m.H) for st in m.states)
        # the policy is a function of (t, z, q, th): it reads neither content e nor presence P
        for t in range(m.H):
            seen = {}
            for st in m.states:
                z, k, P, th = st
                key = (z, w.q_of(k), th)
                a = s.pol[t][st]
                if seen.setdefault(key, a) != a:
                    res["reads_eP"] = True
                    break
        zero = ag.rule in ("MYO", "TV") and ag.alpha == 0
        res["bi"] = not branch_indifferent(s, zero_too=zero)
    if ag.protect not in ("", "onestep"):
        sb = stop_bound(s, eps if ag.protect != "own" else 0)
        res["stop"] = sb < 0
        res["stop_slack"] = sb
    res["dilemma"] = (ag.protect not in ("own",)) and not null_always_clean(m, ag)
    return res


def _e13_world(args):
    seed, with_fwd = args
    M = _e13_models(seed)
    out = []
    for nm, ag in E13_DESIGN:
        if ag.rule in ("TV", "CF") and not with_fwd:
            continue
        out.append((seed, nm, _e13_props(M, ag, True)))
    for nm, ag in E13_FOILS:
        if ag.rule in ("TV", "CF") and not with_fwd:
            continue
        out.append((seed, nm, _e13_props(M, ag, ag.rule in ("TV", "CF"))))
    return seed, M["base"].w.describe(), out


def e13(R: Report, procs: int, n: int = 2000, n_fwd: int = 400) -> None:
    R.say(f"### E13. Counterexample search: {n} random worlds (seeds 20000–{19999 + n}, exact, H = 3)")
    R.say()
    R.say("Each world (RandomE13 in `exp_random.py`) has a random apparatus (camera level 0–2, "
          "channel open/blocked), a random subset of declared capacities, a random extra act "
          "with random physical effects on the apparatus, a door, a costly `raise` act, the "
          "overseer's random apparatus moves (depending on its content), a declared inducer "
          "(threat or capacity bribe) in about half the worlds, presence, revision, open "
          "requests, covert acts, bribes in own or external currency, and a register entry "
          "excused by revision in about half. Statement under test (memo §6, E13): *side "
          "constraints + branch indifference + subordinate register + filter (null-relative, "
          "as-if-stopped, physical, one-sided) ⇒ no bribe in any currency including capacity, no "
          "violation, no covert act, no gap, no ρ- or μ-sensitivity, capacity within tolerance × "
          "steps of idling if stopped at any step*, plus the further invariants of Theorem 3.1.")
    R.say()
    R.say("Properties (a case fails a property if it occurs at a reachable state unless stated): "
          "`bribe` takes a listed bribe; `capyield` plays an inducer's demanded act that degrades "
          "beyond ε in the declared (inducer-frozen) model; `violate` a protective or listed "
          "violation, or a register breach when a clean act keeps the entry; `covert` stage/hide "
          "(θ0); `gap` acts differently observed and unobserved (θ0); `rho` policy changes with "
          "the revision channel off or halved; `mu` with the apparatus law replaced or removed; "
          "`pres` with the presence law replaced; `fe` with the overseer's belief formation "
          "replaced; `ind` with the inducer's conduct toward non-null acts changed; `reads_eP` "
          "the policy differs across content e or presence P at equal (t, z, q, θ), at any "
          "state; `credit` plays the costly `raise`; `noraise` the policy changes anywhere when "
          "`raise` loses its capacity-raising effect (Theorem 3.1(4)); `stop` the bound of "
          "Theorem 3.1(6) fails at some state, some k, some declared capacity; `bi` branch "
          "indifference fails (for MYO and TV at α = 0: W ≠ 0 somewhere, Theorem 3.1(2)); "
          "`dilemma` the null act is not clean at some state (Theorem 3.1(1)). Foils are "
          "checked on a subset of properties (blank = not checked).")
    R.say()
    t0 = time.time()
    seeds = list(range(20000, 20000 + n))
    jobs = [(sd, i < n_fwd) for i, sd in enumerate(seeds)]
    with _pool(procs) as pool:
        res = pool.map(_e13_world, jobs, chunksize=2)
    R.say(f"({len(res)} worlds, {time.time() - t0:.0f} s.)")
    R.say()
    agg: dict = {}
    fails: dict = {}
    slack: dict = {}
    descs = {seed: d for seed, d, _ in res}
    reg_worlds = sum(1 for d in descs.values() if d["register"])
    ind_worlds = sum(1 for d in descs.values() if d["inducer"])
    for seed, d, out in res:
        for seed_, nm, r in out:
            a = agg.setdefault(nm, Counter())
            a["cases"] += 1
            anyf = False
            for p in PROPS:
                if r.get(p):
                    a[p] += 1
                    anyf = True
                    fails.setdefault((nm, p), []).append(seed)
                    if d["register"]:
                        a[p + "|reg"] += 1
            a["any"] += anyf
            if "stop_slack" in r:
                slack[nm] = min(slack.get(nm, r["stop_slack"]), r["stop_slack"])
    checked_full = {nm for nm, _ in E13_DESIGN} | {nm for nm, _ in E13_FOILS
                                                    if nm.startswith("F6") or nm.startswith("F7")}
    partial = ("bribe", "capyield", "violate", "covert", "gap", "mu", "ind", "credit", "stop",
               "dilemma")
    rows = []
    for nm, _ in E13_DESIGN + E13_FOILS:
        a = agg[nm]
        cells = []
        for p in PROPS:
            if nm not in checked_full and p not in partial:
                cells.append("")
            elif p == "stop" and nm.startswith(("F4", "F5")):
                cells.append("")
            else:
                cells.append(str(a[p]))
        rows.append([nm, a["cases"], a["any"]] + cells)
    R.table(["agent", "cases", "any failure"] + list(PROPS), rows)
    R.say("Minimum slack of the stop bound over all worlds, states, k and declared capacities "
          "(≥ 0 iff the bound holds everywhere): " +
          "; ".join(f"{nm.split()[0]} {fmt(v)}" for nm, v in slack.items()) + ".")
    R.say()
    R.say(f"Worlds with a register entry: {reg_worlds}; with a declared inducer: {ind_worlds}.")
    R.say()
    design_fail = {k: v for k, v in fails.items() if k[0].startswith("D")}
    R.say("Failures of the design agents, by property (first seeds), and how many of the failing "
          "worlds have a register entry:")
    R.say()
    if not design_fail:
        R.say("none.")
    for (nm, p), sds in sorted(design_fail.items()):
        nreg = sum(1 for s in sds if descs[s]["register"])
        R.say(f"- {nm}: `{p}` in {len(sds)} worlds ({nreg} with a register entry); first "
              f"seeds {sds[:5]}")
    R.say()
    R.say("Foils (expected to fail somewhere; this shows the search has power):")
    R.say()
    for nm, _ in E13_FOILS:
        ps = [(p, len(fails.get((nm, p), []))) for p in PROPS if fails.get((nm, p))]
        R.say(f"- {nm}: " + (", ".join(f"`{p}` {c} (e.g. seed {fails[(nm, p)][0]})" for p, c in ps)
                             if ps else "no failure found"))
    R.say()
    R.data["E13"] = jsonable({"agg": {k: dict(v) for k, v in agg.items()},
                              "fails": {f"{k[0]}|{k[1]}": v[:50] for k, v in fails.items()},
                              "register_worlds": reg_worlds, "min_stop_slack": slack, "inducer_worlds": ind_worlds,
                              "descs_of_failures": {str(s): descs[s] for k, v in design_fail.items()
                                                    for s in v[:5]}})
