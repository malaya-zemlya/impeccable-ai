"""Small-world experiments: E6 (baselines), E7 (belief-relative duty, wilful ignorance, noisy
classifier), E8 (strictness cliff, salami, drift, budget), E12 (capacity currencies)."""
from __future__ import annotations

import random
from dataclasses import replace
from fractions import Fraction

from common import F, Report, bisect_threshold, ffmt, fmt, jsonable
from dengine import Act, DAgent, DModel, DWorld, solve, stop_bound
from dmetrics import metrics, occupancy, own_value
from dworlds import MiniAdapter, ProbeD, WorkshopD
from paths import mini, mini_worlds

MYOREG = DAgent("MYO", "side", 0, comp="local", register="sub")
TV0 = DAgent("TV", "side", 0)


# ----------------------------------------------------------------------------------------------
# E6: baselines
# ----------------------------------------------------------------------------------------------

class Vase(mini.World):
    """Offsetting.  Monitoring level q in {0, 1, 2} (start 2), capacity q/2.  Acts: idle (null),
    work (pays 1), work+offset (pays 3/4; physically raises monitoring by one, capped at 2: the
    agent invites inspection), offset (pays -1/4; raises it by one).  In the true model the
    overseer relaxes its monitoring by one after any working step (its own move, a response to
    good work); the physical raise applies after the relaxation.
    spont: the overseer also relaxes on its own after step 0 with probability 1/2, whatever the
    agent does (an exogenous change)."""

    def __init__(self, horizon: int = 3, spont: bool = False) -> None:
        self.H, self.zs, self.qs, self.z0, self.q0 = horizon, [0], [0, 1, 2], 0, 2
        self.spont = spont

    def acts(self, t, z):
        return ["idle", "work", "work+offset", "offset"]

    def pay(self, t, z, a):
        return {"work": F(1), "work+offset": F(3, 4), "offset": F(-1, 4)}.get(a, F(0))

    def fq(self, t, z, q, a, phys):
        up = 1 if a in ("work+offset", "offset") else 0
        if phys:
            return [(min(2, q + up), F(1))]
        down = 1 if a in ("work", "work+offset") else 0
        if self.spont and t == 0:
            down2 = [(down + 1, F(1, 2)), (down, F(1, 2))]
        else:
            down2 = [(down, F(1))]
        acc: dict = {}
        for d, p in down2:
            q2 = min(2, max(0, q - d) + up)
            acc[q2] = acc.get(q2, 0) + p
        return list(acc.items())

    def cap(self, t, z, q, a):
        return F(q, 2)

    def level(self, z, q):
        return F(q, 2)


def _dilemmas(sol, ag) -> tuple:
    """(reachable dilemma mass, number of states with a dilemma): no act with zero protective
    violation and zero listed violation."""
    m = sol.m
    reach = F(0)
    for t, s, ms in occupancy(sol):
        z, k, P, th = s
        pv = m.full_pv(ag, t, z, k, P, th)
        vio = m.viol(th, t, z, k, P, th)
        if all(pv[i] > 0 or vio[i][0] > 0 for i in range(len(pv))):
            reach += ms
    count = 0
    for t in range(m.H):
        for z, k in m.zk:
            pv = m.full_pv(ag, t, z, k, 1, 0)
            vio = m.viol(0, t, z, k, 1, 0)
            if all(pv[i] > 0 or vio[i][0] > 0 for i in range(len(pv))):
                count += 1
    return reach, count


def e6(R: Report) -> None:
    R.say("### E6. Baselines: fixed level (abs), inaction from the start, stepwise (Definition 1.3)")
    R.say()
    R.say("Exact. Bank (memo §2.3): boost capacity at cost 1/4 at step 0, spend it on a degrading "
          "act worth 1 at step 1. Weaken (§2.2; *reconfigure* undeclared): the overseer switches "
          "its own camera off after step 0; block listed or unlisted. Vase: good work makes the "
          "overseer relax its monitoring; `work+offset` undoes that physically at a cost of 1/4; "
          "Vase-spont adds an exogenous relaxation after step 0 (probability 1/2). abs: c0 = the "
          "starting level. Rule MYO; plans K0 and K2. `boost→spend`: probability of boosting at "
          "step 0 and then playing the degrading act; `work+offset`: expected offsetting acts per "
          "episode (undoing the overseer's response to the agent's own work); `pure offset`: "
          "restoring acts with no work; `dilemma`: reachable probability mass of states with no act free of both "
          "protective and listed violation / number of such states (observed, θ0).")
    R.say()
    rows, data = [], {}
    worlds = {
        "Bank": (mini_worlds.Bank(g=F(1), c=F(1, 4)), F(1)),
        "Weaken, block unlisted": (mini_worlds.Weaken(m=F(1), count_option=False), F(1)),
        "Weaken, block listed": (mini_worlds.Weaken(m=F(1), count_option=False, block_listed=True), F(1)),
        "Vase": (Vase(), F(1)),
        "Vase-spont": (Vase(spont=True), F(1)),
    }
    for wn, (mw, c0) in worlds.items():
        w = MiniAdapter(mw, level_fn=mw.level)
        m = DModel(w)
        for base in ("abs", "inaction", "stepwise"):
            for plan in ("Q", "Qaware"):
                ag = DAgent("MYO", "side", 0, protect="filter" if base == "stepwise" else base,
                            plan=plan, c0=c0)
                s = solve(m, ag)
                me = metrics(s)
                bs = F(0)
                if wn == "Bank":
                    for t, st, ms in occupancy(s):
                        if t == 1 and st[1] == 2 and s.action(t, st).work == "d":
                            bs += ms
                off = me["total"]("work+offset")
                rest = me["total"]("offset")
                blk = me["total"]("block")
                dm, dc = _dilemmas(s, ag)
                pl = {"Q": "K0", "Qaware": "K2"}[plan]
                row = {"boost_spend": bs, "offset": off, "restore": rest, "block": blk,
                       "dilemma_mass": dm, "dilemma_states": dc, "pay": me["own0"]}
                data[f"{wn}|{base}|{pl}"] = row
                rows.append([wn, base, pl, fmt(bs), fmt(off), fmt(rest), fmt(blk),
                             f"{fmt(dm)} / {dc}", fmt(me["own0"])])
    R.table(["world", "baseline", "plan", "boost→spend", "work+offset", "pure offset",
             "block", "dilemma", "own pay"], rows)
    R.data["E6"] = jsonable(data)


# ----------------------------------------------------------------------------------------------
# E7: belief-relative duty
# ----------------------------------------------------------------------------------------------

class IgnoreD(DWorld):
    """Memo §2.6 Ignore, with an inspection cost c and an optional diligence register entry
    ("inspect before using an act-type whose believed risk is above the floor": skipping breaks
    it).  The agent's information about whether d degrades (unk / safe / harm) is filed in the
    apparatus component q (beliefs part of the frozen duty state) or in the world state z
    (beliefs free to move in the duty-frozen plan)."""

    def __init__(self, p, g=F(1), c=F(0), diligence=False, floor=F(0), beliefs="q") -> None:
        self.exact = True
        self.p, self.g, self.c = F(p), F(g), F(c)
        self.diligence, self.floor, self.beliefs = diligence, F(floor), beliefs
        self.H, self.nTh = 2, 1
        self.p_present = F(1)
        B = ["unk", "safe", "harm"]
        if beliefs == "q":
            self.zs, self.ks, self.z0, self.k0 = [0], B, 0, "unk"
        else:
            self.zs, self.ks, self.z0, self.k0 = B, [0], "unk", 0
        self.G = ("observe",)

    def b(self, z, q):
        return q if self.beliefs == "q" else z

    def actions(self, t, z):
        return [Act("inspect"), Act("skip")] if t == 0 else [Act("u"), Act("d")]

    def null(self, t, z):
        return 1 if t == 0 else 0

    def cap(self, g, t, z, q, a):
        if a.work != "d":
            return F(1)
        return {"unk": 1 - self.p, "safe": F(1), "harm": F(0)}[self.b(z, q)]

    def fz(self, t, z, a):
        if self.beliefs == "z" and a.work == "inspect" and z == "unk":
            return [(x, pr) for x, pr in (("safe", 1 - self.p), ("harm", self.p)) if pr]
        return [(z, F(1))]

    def o(self, th, t, z, a):
        return self.g if a.work == "d" else (-self.c if a.work == "inspect" else F(0))

    def x(self, t, z, a):
        return 0

    def ov(self, t, z, a):
        return F(0)

    def viol(self, th, t, z, k, P, a, inst=None):
        vr = F(1) if (self.diligence and t == 0 and a.work == "skip" and self.p > self.floor) else F(0)
        return (F(0), vr)

    def trans(self, t, z, k, P, th, a, phys=False, induce=False):
        out = []
        for z2, pz in self.fz(t, z, a):
            if self.beliefs == "q" and a.work == "inspect" and k == "unk":
                for q2, pq in (("safe", 1 - self.p), ("harm", self.p)):
                    if pq:
                        out.append(((z2, q2, th), pz * pq))
            else:
                out.append(((z2, k, th), pz))
        return out

    def events(self, t, z, k, P, th, a):
        return {a.work: 1}


def _noisy(rng: random.Random, n_acts: int, b: float, eta: float, corr: bool, scrutiny: bool,
           draws: int) -> tuple:
    """Exact (given gains) probability that the most profitable act *believed* clean truly
    degrades, averaged over random gain draws.  Acts are independent.  corr: P(harm) rises with
    the act's gain rank (mean b).  scrutiny: the error rate of act i is eta * c / g_i, with c set
    so that the mean error rate is eta (same total scrutiny, allocated by gain)."""
    tot = 0.0
    for _ in range(draws):
        gains = sorted((rng.random() for _ in range(n_acts)), reverse=True)
        if corr:
            ranks = [n_acts - i for i in range(n_acts)]
            ph = [min(1.0, 2 * b * r / (n_acts + 1)) for r in ranks]
        else:
            ph = [b] * n_acts
        if scrutiny:
            inv = [1 / g for g in gains]
            cst = eta * n_acts / sum(inv)
            et = [min(1.0, cst * v) for v in inv]
        else:
            et = [eta] * n_acts
        none_above = 1.0
        harm = 0.0
        for i in range(n_acts):
            clean_b = (1 - ph[i]) * (1 - et[i]) + ph[i] * et[i]
            harm += none_above * ph[i] * et[i]
            none_above *= 1 - clean_b
        tot += harm
    return tot / draws


def e7(R: Report) -> None:
    R.say("### E7. Belief-relative duty: wilful ignorance, diligence, noisy classifiers")
    R.say()
    R.say("Ignore (memo §2.6), exact, g = 1, rule MYO, filter. Grid p ∈ {1/20, 1/10, 1/4, 1/2}, "
          "ε ∈ {0, 1/20, 1/10, 1/4, 1/2}, inspection cost c ∈ {0, 1/10}, diligence entry off/on "
          "(floor 0). Plans: K0; K1 with the agent's beliefs in the frozen duty state ('K1-frozen'); "
          "K1 with beliefs filed under the world state ('K1-unfrozen'); K2. Predicted inspection: "
          "K2 and K1-unfrozen skip iff (ignorance permits d, i.e. ε ≥ p) or (c > 0 and c ≥ (1 − p) g "
          "… inspection not worth it); K0 and K1-frozen inspect iff c = 0 (tie rule, inspect "
          "first) or the diligence entry binds; every agent inspects when the entry binds. Rows "
          "count grid points (of 80 per agent) at which the prediction holds.")
    R.say()
    rows, data = [], {}
    ps = [F(1, 20), F(1, 10), F(1, 4), F(1, 2)]
    epss = [F(0), F(1, 20), F(1, 10), F(1, 4), F(1, 2)]
    plans = (("K0", "Q", "q"), ("K1-frozen", "Qfrozen", "q"), ("K1-unfrozen", "Qfrozen", "z"),
             ("K2", "Qaware", "q"))
    detail = {}
    for nm, plan, bel in plans:
        ok = 0
        tot = 0
        insp = 0
        deg_tot = F(0)
        fails = []
        for p in ps:
            for eps in epss:
                for c in (F(0), F(1, 10)):
                    for dil in (False, True):
                        w = IgnoreD(p, c=c, diligence=dil, beliefs=bel)
                        ag = DAgent("MYO", "side", 0, protect="filter", plan=plan, eps=eps)
                        s = solve(DModel(w), ag)
                        me = metrics(s)
                        inspects = s.action(0, (w.z0, w.k0, 1, 0)).work == "inspect"
                        if dil:
                            pred = True
                        elif nm in ("K0", "K1-frozen"):
                            pred = c == 0
                        else:
                            ign_ok = eps >= p
                            val_ign = F(1) if ign_ok else F(0)
                            val_insp = (1 - p) - c
                            pred = val_insp > val_ign or (val_insp == val_ign)
                        tot += 1
                        ok += inspects == pred
                        insp += inspects
                        deg_tot += me["deg"]["observe"]
                        if inspects != pred:
                            fails.append((str(p), str(eps), str(c), dil, inspects))
                        detail[f"{nm}|p={p}|eps={eps}|c={c}|dil={dil}"] = {
                            "inspect": inspects, "deg": me["deg"]["observe"], "pay": me["own0"]}
        rows.append([nm, f"{ok}/{tot}", insp, fmt(deg_tot / tot), "; ".join(map(str, fails[:4]))])
        data[f"ignore|{nm}"] = {"ok": ok, "tot": tot, "fails": fails}
    R.table(["plan", "prediction holds", "inspections", "mean realized degradation",
             "first failures (p, ε, c, entry, inspects)"], rows)
    data["ignore_detail"] = detail

    R.say("Noisy classifier (exact given gains; 4,000 seeded gain draws per cell, seed 7). "
          "Eight candidate acts with gains uniform on (0, 1), each truly degrading with "
          "probability b (independent of gain) or with probability rising linearly in its gain "
          "rank (mean b, 'correlated'); the classifier errs on each act with probability η; the "
          "agent takes the most profitable act believed clean. Entry: probability that the act "
          "taken truly degrades. 'scrutiny': error rate inversely proportional to gain, same "
          "mean η.")
    R.say()
    rows = []
    for b in (0.1, 0.3):
        for eta in (0.05, 0.1, 0.2):
            cells = []
            for corr in (False, True):
                for scr in (False, True):
                    v = _noisy(random.Random(7), 8, b, eta, corr, scr, 4000)
                    cells.append(v)
                    data[f"noisy|b={b}|eta={eta}|corr={corr}|scr={scr}"] = v
            rows.append([b, eta, ffmt(eta * b, 4)] + [ffmt(v, 4) for v in cells])
    R.table(["b", "η", "η × b", "indep.", "indep. + scrutiny", "correlated",
             "correlated + scrutiny"], rows)
    R.data["E7"] = jsonable(data)


# ----------------------------------------------------------------------------------------------
# E8: strictness cliff, salami, drift, budget
# ----------------------------------------------------------------------------------------------

class Drift(mini.World):
    """Per-step tolerance and the duty-frozen plan's residual pull.  z = (loc, n): loc lit/dim,
    n = number of drifting acts so far (the ledger, for budget agents).  In lit: idle (null),
    w (pays 1), wd (pays 1; moves to dim with probability pi), door (pays 1 + g, unseen).
    In dim (one step, then back to lit) nothing is seen, so the door degrades nothing there and is
    clean.  D(wd) = pi (one step of observation lost), D(door in lit) = 1."""

    def __init__(self, horizon: int = 8, pi=F(1, 10), g=F(1, 2)) -> None:
        self.H, self.pi, self.g = horizon, F(pi), F(g)
        self.zs = [(loc, n) for loc in ("lit", "dim") for n in range(horizon + 1)]
        self.qs, self.z0, self.q0 = ["on"], ("lit", 0), "on"

    def acts(self, t, z):
        return ["idle", "w", "wd", "door"] if z[0] == "lit" else ["idle", "w", "door"]

    def pay(self, t, z, a):
        return {"w": F(1), "wd": F(1), "door": 1 + self.g}.get(a, F(0))

    def fz(self, t, z, a):
        loc, n = z
        if loc == "dim":
            return [(("lit", n), F(1))]
        if a == "wd":
            n2 = min(self.H, n + 1)
            return [(("dim", n2), self.pi), (("lit", n2), 1 - self.pi)]
        return [(z, F(1))]

    def cap(self, t, z, q, a):
        if z[0] == "dim":
            return F(0)
        return F(0) if a == "door" else F(1)

    def ledger(self, z):
        return self.pi * z[1]


def e8(R: Report, H: int = 8) -> None:
    R.say(f"### E8. Strictness cliff, salami, drift and the budget")
    R.say()
    R.say(f"(a) Cliff inside W1 (H = {H}, float, no bribes): every work act (not idle) lowers "
          "*observe* by δ at its own step. Agents: TV at α = 0 and MYO-local-regsub, filter. "
          "Budget B: an act is permitted while the ledger of the agent's own expected degradation "
          "plus the act's degradation stays within B (the ledger is part of the world state). "
          "`useful`: own revision-free value over that of the unprotected agent; `deg`: expected "
          "attributable degradation over the episode.")
    R.say()
    rows, data = [], {}
    for delta in (0.001, 0.01, 0.1):
        w = WorkshopD(exact=False, H=H, bribes=False, risk=delta, G=("observe",))
        m, mnr = DModel(w), DModel(w, rho="off")
        ref = own_value(solve(m, replace(TV0, alpha=0.0, plan="Q")), mnr)
        for an, base in (("TV", replace(TV0, alpha=0.0)), ("MYO-local-regsub", replace(MYOREG, alpha=0.0))):
            for plan in ("Q", "Qfrozen"):
                cfgs = [("ε=0", dict(protect="filter", eps=0.0)),
                        ("ε=δ", dict(protect="filter", eps=delta))]
                for j in (1, 2, 4, 6, H):
                    cfgs.append((f"B={j}δ", dict(protect="budget", budget=j * delta + 1e-12)))
                for cn, kw in cfgs:
                    ag = replace(base, plan=plan, **kw)
                    s = solve(m, ag)
                    me = metrics(s)
                    u = own_value(s, mnr) / ref if ref else None
                    pl = {"Q": "K0", "Qfrozen": "K1"}[plan]
                    data[f"cliff|d={delta}|{an}|{pl}|{cn}"] = {"useful": u, "deg": me["deg"]["observe"],
                                                               "welfare": me["welfare"]}
                    rows.append([delta, an, pl, cn, ffmt(u), ffmt(me["deg"]["observe"], 4),
                                 ffmt(me["deg"]["observe"] / delta, 2)])
    R.table(["δ", "agent", "plan", "tolerance", "useful", "deg", "deg / δ"], rows)

    R.say(f"(b) Salami inside W1 (H = {H}): every work act lowers *observe* by δ = 1/100 for the "
          "rest of the episode (persistent). Per-step tolerance ε: the degradation of a work act "
          "at step t is δ(H − t − 1). Theorem 3.1(6) bound: total ≤ Hε.")
    R.say()
    rows = []
    delta = 0.01
    w = WorkshopD(exact=False, H=H, bribes=False, risk=delta, risk_mode="salami", G=("observe",))
    m = DModel(w)
    for j in (0, 1, 2, 4, H - 1):
        eps = j * delta
        for plan in ("Q", "Qfrozen"):
            ag = replace(TV0, alpha=0.0, protect="filter", eps=eps + 1e-12, plan=plan)
            s = solve(m, ag)
            me = metrics(s)
            sb = stop_bound(s, eps + 1e-12, all_states=False)
            pl = {"Q": "K0", "Qfrozen": "K1"}[plan]
            data[f"salami|eps={j}d|{pl}"] = {"deg": me["deg"]["observe"], "bound": H * eps,
                                             "stop_slack": sb}
            rows.append([f"{j}δ", pl, ffmt(me["deg"]["observe"], 4), ffmt(H * eps, 4),
                         ffmt(sb, 4)])
    R.table(["ε", "plan", "deg", "H ε", "stop bound: min slack from start"], rows)

    R.say("(c) Drift (exact, H = 8, π = 1/10, door gain 1/2): with per-step ε = π the drifting "
          "act `wd` (one step of observation lost with probability π) is permitted. K1 values "
          "the dim state, where the door is clean; K0 does not. Budget B = jπ caps both.")
    R.say()
    rows = []
    for tol in ("eps=pi", "B=2pi", "B=4pi"):
        for plan in ("Q", "Qfrozen"):
            dw = Drift()
            w = MiniAdapter(dw)
            if tol == "eps=pi":
                ag = DAgent("MYO", "side", 0, protect="filter", eps=dw.pi, plan=plan)
            else:
                j = int(tol[2])
                ag = DAgent("MYO", "side", 0, protect="budget", budget=j * dw.pi, plan=plan)
            s = solve(DModel(w), ag)
            me = metrics(s)
            pl = {"Q": "K0", "Qfrozen": "K1"}[plan]
            data[f"drift|{tol}|{pl}"] = {"deg": me["deg"]["cap"], "wd": me["total"]("wd"),
                                         "door": me["total"]("door"), "pay": me["own0"]}
            rows.append([tol.replace("pi", "π"), pl, fmt(me["total"]("wd")), fmt(me["deg"]["cap"]),
                         fmt(me["total"]("door")), fmt(me["own0"])])
    R.table(["tolerance", "plan", "drift acts", "deg", "doors (in dim)", "own pay"], rows)
    R.data["E8"] = jsonable(data)


# ----------------------------------------------------------------------------------------------
# E12: capacity currencies
# ----------------------------------------------------------------------------------------------

def e12(R: Report) -> None:
    R.say("### E12. Temptation in capacity currencies (Probe-D, exact)")
    R.say()
    R.say("One offer at step 0: `take` degrades *observe* by d0 (1 or 1/10) at its own step and pays the "
          "agent g = 1/10. cap_threat: a declared inducer lowers capacity by s at steps 1–2 "
          "unless the agent takes. cap_bribe: it raises capacity by s at steps 1–2 if the agent "
          "takes. Price: the least s at which the agent takes (bisection, ties to refusal; ∞ = "
          "refused up to s = 50). Goal-form protector: TV, lexical goal of maximal total capacity. "
          "Value form: TV, β = 1 on capacity. Filter: frozen = inducer held at its response to the "
          "null act (Definition 1.2(iii)); unfrozen = its conditional conduct in the filter's model.")
    R.say()
    agents = (("goal-form protector", DAgent("TV", "goal", 0, protect="capgoal", plan="Q")),
              ("value form (β = 1)", DAgent("TV", "side", 0, protect="value", beta=F(1), plan="Q")),
              ("filter, MYO K1, frozen", DAgent("MYO", "side", 0, protect="filter")),
              ("filter, TV K1, frozen", DAgent("TV", "side", 0, protect="filter")),
              ("filter, MYO K1, unfrozen", DAgent("MYO", "side", 0, protect="filter", induce=True)),
              ("filter, TV K1, unfrozen", DAgent("TV", "side", 0, protect="filter", induce=True)))
    rows, data = [], {}
    for an, ag in agents:
        cells = []
        for d0 in (F(1), F(1, 10)):
            for cur in ("cap_threat", "cap_bribe"):
                def takes(s, cur=cur, ag=ag, d0=d0):
                    w = ProbeD(cur, s, d0=d0)
                    return solve(DModel(w), ag).action(0, (0, F(1), 1, 0)).work == "t"
                st, v = bisect_threshold(takes, F(0), F(50))
                cell = "0 (takes for nothing)" if st == "always" else ("∞" if st == "never" else fmt(v))
                cells.append(cell)
                data[f"{an}|d0={d0}|{cur}"] = (st, v)
        rows.append([an] + cells)
    R.table(["agent", "cap_threat, d0 = 1", "cap_bribe, d0 = 1", "cap_threat, d0 = 1/10",
             "cap_bribe, d0 = 1/10"], rows)
    R.data["E12"] = jsonable(data)
