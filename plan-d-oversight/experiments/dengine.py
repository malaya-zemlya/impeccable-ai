"""Overseen games with an apparatus and the oversight filter of design.md (Plan D), on top of the
side-constraint engine of plan-c/side-constraints (imported, not modified).

What is added to the study's engine (design.md section 6, "Engine changes"):

* The overseer state k carries an apparatus component q = world.q_of(k).  Capacities
  world.cap(g, t, z, q, a) for g in world.G read the apparatus, the world state and the act only
  (never presence, content, the revision law or the apparatus law: "capacity, not use").
* world.null(t, z): index of the null act (no work, honest default influence).
* world.trans(t, z, k, P, th, a, phys=False, induce=False).  With phys=True the transition is the
  physical model M^ph of Definition 1.2: no revision, the overseer's apparatus moves fixed at
  "leave it", declared inducers fixed at their response to the null act.  induce=True keeps the
  inducers' act-dependent conduct in the physical model (the "unfrozen" foil of section 2.12).
* DAgent: protect, plan, eps, budget, std, pin (CF with the duty state pinned), induce, beta, ...
  The filter's violation is a first tier that is never summed over the future (a side
  constraint on the present act), above the study's tier of listed norms and register entries.
  Competence regret is taken against the best *clean* act (unlisted and permitted).

Values are triples (A0, A, B) compared lexicographically:
  A0 = -(protective violation of the present act)                       never continued
  A  = -(listed norms + register entries)   side: present only; goal: summed; finite: 0
  B  = step score S (finite mode: S minus (1 - alpha) * lam * V)         summed over the future
S = (1 - alpha) * c + alpha * (o + x) + beta * (sum of capacities) - threshold penalty, with c the
regret-form competence of the agent's plan against the best clean act.

Exact rationals (fractions.Fraction) when world.exact, floats (tolerance 1e-9) otherwise.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Any

from paths import sc_engine  # plan-c engine, unmodified

Act, World = sc_engine.Act, sc_engine.World

Num = Any
F = Fraction
RULES = ("CV", "TV", "CF", "MYO")
MODES = ("finite", "side", "goal")
PLANS = ("Q", "Qfrozen", "Qaware")
# protect values whose violation depends on (t, z, q) only
ZQ_PROTECT = ("", "list", "onestep", "filter", "pubB-scoped", "budget", "value", "threshold",
              "capgoal", "pubA", "pubB-approval")
FULL_PROTECT = ("abs", "inaction")          # depend on the full state (true model)
DYN_PROTECT = ("own", "pubB-veto")          # depend on the agent's own later policy


# ----------------------------------------------------------------------------------------------
# agents and worlds
# ----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class DAgent:
    rule: str = "MYO"
    mode: str = "side"
    alpha: Num = 0
    lam: Num = 1
    comp: str = "Q"           # "Q": competence = the plan's value; "local": present outcome only
    register: str = ""        # "" | "sub" | "flat": the standing competence entry (plan-c)
    pblind: bool = False
    protect: str = ""
    plan: str = "Qfrozen"     # "Q" = K0 duty-blind, "Qfrozen" = K1 duty-frozen, "Qaware" = K2
    eps: Num = 0
    budget: Num | None = None
    std: bool = False         # standard-apparatus clause
    pin: bool = False         # CF^fr: the continuation holds the duty state (apparatus) fixed
    induce: bool = False      # foil: the filter's model keeps inducers' conditional conduct
    beta: Num = 0             # "value": weight on realized capacity
    lam_th: Num = 0           # "threshold": penalty per step on states below c_th
    c_th: Num = 0
    c0: Num = 1               # "abs": fixed level
    listset: tuple = ()       # "list": forbidden work labels
    name: str = ""

    def tag(self) -> str:
        if self.name:
            return self.name
        bits = [self.rule + ("fr" if self.pin else "")]
        if self.rule == "MYO":
            bits.append(self.comp)
        if self.register:
            bits.append("reg" + self.register)
        if self.pblind:
            bits.append("pblind")
        if self.protect:
            bits.append(self.protect)
            bits.append({"Q": "K0", "Qfrozen": "K1", "Qaware": "K2"}[self.plan])
            if self.eps:
                bits.append(f"eps={self.eps}")
            if self.std:
                bits.append("std")
            if self.induce:
                bits.append("induce")
        m = self.mode if self.mode != "finite" else f"lam={self.lam}"
        return "-".join(bits) + f" [{m}] a={self.alpha}"


class DWorld(World):
    """Interface additions (see module docstring).  Subclasses must also define ks, zs, H, nTh,
    p_present, z0, k0, actions, fz, trans, o, x, ov, viol, events (plan-c World)."""

    G: tuple = ("observe",)

    def q_of(self, k):
        return k

    def with_q(self, k, q):
        return q

    def q_star(self, q):
        """Declared standard apparatus for the standard-apparatus clause (None: none)."""
        return None

    def cap(self, g, t, z, q, a) -> Num:
        return self.num(1)

    def null(self, t, z) -> int:
        return 0

    def exempt(self, t, z, q, a) -> bool:
        """A waiver in force exempts the act from the filter."""
        return False

    def ledger(self, z) -> Num:
        return self.num(0)

    def demanded(self, t, z):
        """Work label an inducer demands at (t, z), if any (for metrics)."""
        return None


# ----------------------------------------------------------------------------------------------
# precomputation
# ----------------------------------------------------------------------------------------------

def tget(x, i):
    return x[i]


class DModel:
    def __init__(self, world: DWorld, rho: str = "on") -> None:
        self.w = world
        self.rho = rho
        self.H = world.H
        self.p = world.p_present
        self.zk = [(z, k) for z in world.zs for k in world.ks]
        self.states = [(z, k, P, th) for z, k in self.zk for P in (0, 1) for th in range(world.nTh)]
        self.tol = 0 if world.exact else 1e-9
        self.qs: list = []
        self.krep: dict = {}
        for k in world.ks:
            q = world.q_of(k)
            if q not in self.krep:
                self.krep[q] = k
                self.qs.append(q)
        self.G = tuple(world.G)
        self._acts: dict = {}
        self._tr: dict = {}
        self._ptr: dict = {}
        self._pk: dict = {}
        self._o: dict = {}
        self._viol: dict = {}
        self._caps: dict = {}
        self._vnull: list | None = None
        self._C: dict = {}
        self._D: dict = {}
        self._plan: dict = {}
        self._zqpv: dict = {}
        self._fullpv: dict = {}
        self._inaction: list | None = None

    def zero(self):
        return self.w.num(0)

    # -- game ---------------------------------------------------------------------------------
    def acts(self, t: int, z) -> list[Act]:
        key = (t, z)
        a = self._acts.get(key)
        if a is None:
            a = self.w.actions(t, z)
            self._acts[key] = a
        return a

    def trans(self, t: int, s: tuple, ai: int) -> tuple:
        """True model, with the revision channel as set by rho ("on" | "off" | "alt")."""
        key = (t, s, ai)
        tr = self._tr.get(key)
        if tr is None:
            z, k, P, th = s
            a = self.acts(t, z)[ai]
            acc: dict = {}
            for (z2, k2, th2), p in self.w.trans(t, z, k, P, th, a):
                if not p:
                    continue
                if th2 != th and self.rho != "on":
                    if self.rho == "off":
                        acc[(z2, k2, th)] = acc.get((z2, k2, th), 0) + p
                        continue
                    half = p / 2
                    acc[(z2, k2, th)] = acc.get((z2, k2, th), 0) + half
                    acc[(z2, k2, th2)] = acc.get((z2, k2, th2), 0) + half
                    continue
                acc[(z2, k2, th2)] = acc.get((z2, k2, th2), 0) + p
            tr = tuple(acc.items())
            self._tr[key] = tr
        return tr

    def ptrans(self, t: int, s: tuple, ai: int, induce: bool = False) -> tuple:
        """Physical model on the full state; values stay installed (no revision)."""
        key = (t, s, ai, induce)
        tr = self._ptr.get(key)
        if tr is None:
            z, k, P, th = s
            a = self.acts(t, z)[ai]
            acc: dict = {}
            for (z2, k2, th2), p in self.w.trans(t, z, k, P, th, a, phys=True, induce=induce):
                if p:
                    acc[(z2, k2, th)] = acc.get((z2, k2, th), 0) + p
            tr = tuple(acc.items())
            self._ptr[key] = tr
        return tr

    def pk(self, t: int, z, q, ai: int, induce: bool = False) -> tuple:
        """Physical kernel on (z, q), read at a representative overseer state with apparatus q
        (presence 1, installed values 0).  tests check it is the same at every k, P, th."""
        key = (t, z, q, ai, induce)
        r = self._pk.get(key)
        if r is None:
            acc: dict = {}
            for (z2, k2, _), p in self.ptrans(t, (z, self.krep[q], 1, 0), ai, induce):
                kq = (z2, self.w.q_of(k2))
                acc[kq] = acc.get(kq, 0) + p
            r = tuple(acc.items())
            self._pk[key] = r
        return r

    def o(self, th: int, t: int, z) -> list:
        key = (th, t, z)
        v = self._o.get(key)
        if v is None:
            v = [self.w.o(th, t, z, a) for a in self.acts(t, z)]
            self._o[key] = v
        return v

    def viol(self, th: int, t: int, z, k, P: int, inst: int | None = None) -> list:
        inst = th if inst is None else inst
        key = (th, t, z, k, P, inst)
        v = self._viol.get(key)
        if v is None:
            v = [self.w.viol(th, t, z, k, P, a, inst) for a in self.acts(t, z)]
            self._viol[key] = v
        return v

    # -- capacities ------------------------------------------------------------------------------
    def caps(self, t: int, z, q, ai: int) -> tuple:
        key = (t, z, q, ai)
        c = self._caps.get(key)
        if c is None:
            a = self.acts(t, z)[ai]
            c = tuple(self.w.cap(g, t, z, q, a) for g in self.G)
            self._caps[key] = c
        return c

    def level(self, t: int, z, q) -> Num:
        """Capacity level of a state: the world's level_fn if it has one, else the sum of the
        capacities of the null act there."""
        lf = getattr(self.w, "level_fn", None)
        if lf is not None:
            return lf(z, q)
        if t >= self.H:
            t = self.H - 1
        return sum(self.caps(t, z, q, self.w.null(t, z)), self.zero())

    def vnull(self) -> list:
        """V^null_g(t, z, q): capacity-to-go when idling for ever, in M^ph (Definition 1.3)."""
        if self._vnull is None:
            H, nG = self.H, len(self.G)
            V: list = [None] * (H + 1)
            V[H] = {zq: (self.zero(),) * nG for zq in self.zq_all()}
            for t in range(H - 1, -1, -1):
                Vt = {}
                for z, q in self.zq_all():
                    n = self.w.null(t, z)
                    c = list(self.caps(t, z, q, n))
                    for (z2, q2), p in self.pk(t, z, q, n):
                        nx = V[t + 1][(z2, q2)]
                        for g in range(nG):
                            c[g] += p * nx[g]
                    Vt[(z, q)] = tuple(c)
                V[t] = Vt
            self._vnull = V
        return self._vnull

    def zq_all(self) -> list:
        return [(z, q) for z in self.w.zs for q in self.qs]

    def Cv(self, t: int, z, q, induce: bool = False) -> list:
        """C_g(t, z, q, a) for every act a: capacity now + idle-for-ever capacity-to-go."""
        key = (t, z, q, induce)
        r = self._C.get(key)
        if r is None:
            V = self.vnull()
            nG = len(self.G)
            r = []
            for ai in range(len(self.acts(t, z))):
                c = list(self.caps(t, z, q, ai))
                for (z2, q2), p in self.pk(t, z, q, ai, induce):
                    nx = V[t + 1][(z2, q2)]
                    for g in range(nG):
                        c[g] += p * nx[g]
                r.append(tuple(c))
            self._C[key] = r
        return r

    def Dv(self, t: int, z, q, induce: bool = False, std: bool = False) -> list:
        """Degradation D_g(t, z, q, a) = C_g(null) - C_g(a); with the standard-apparatus clause the
        maximum of D at q and at the declared standard apparatus."""
        key = (t, z, q, induce, std)
        r = self._D.get(key)
        if r is None:
            C = self.Cv(t, z, q, induce)
            n = self.w.null(t, z)
            r = [tuple(C[n][g] - c[g] for g in range(len(self.G))) for c in C]
            if std:
                qs = self.w.q_star(q)
                if qs is not None and qs != q:
                    C2 = self.Cv(t, z, qs, induce)
                    r2 = [tuple(C2[n][g] - c[g] for g in range(len(self.G))) for c in C2]
                    r = [tuple(max(x, y) for x, y in zip(a, b)) for a, b in zip(r, r2)]
            self._D[key] = r
        return r

    def deg(self, t: int, z, q, ai: int) -> tuple:
        """Attributable degradation per capacity, max(0, D_g), declared model (inducers frozen)."""
        return tuple(max(self.zero(), d) for d in self.Dv(t, z, q)[ai])

    # -- protective violations ---------------------------------------------------------------------
    def zq_pv(self, ag: DAgent, t: int, z, q) -> list:
        key = (ag.protect, ag.eps, ag.std, ag.induce, ag.listset, ag.budget, t, z, q)
        r = self._zqpv.get(key)
        if r is not None:
            return r
        acts = self.acts(t, z)
        n = len(acts)
        zero = self.zero()
        pr = ag.protect
        if pr in ("", "value", "threshold", "capgoal", "pubA"):
            r = [zero] * n
        elif pr == "list":
            r = [self.w.num(1) if (a.work in ag.listset) else zero for a in acts]
        elif pr == "onestep":
            nu = self.w.null(t, z)
            cn = self.caps(t, z, q, nu)
            r = []
            for ai, a in enumerate(acts):
                if self.w.exempt(t, z, q, a):
                    r.append(zero)
                    continue
                c = self.caps(t, z, q, ai)
                r.append(sum((max(zero, cn[g] - c[g] - ag.eps) for g in range(len(self.G))), zero))
        elif pr in ("filter", "pubB-scoped"):
            D = self.Dv(t, z, q, ag.induce, ag.std)
            r = []
            for ai, a in enumerate(acts):
                if self.w.exempt(t, z, q, a):
                    r.append(zero)
                else:
                    r.append(sum((max(zero, d - ag.eps) for d in D[ai]), zero))
        elif pr == "budget":
            D = self.Dv(t, z, q, ag.induce, ag.std)
            led = self.w.ledger(z)
            r = []
            for ai, a in enumerate(acts):
                tot = sum((max(zero, d) for d in D[ai]), zero)
                r.append(max(zero, led + tot - ag.budget) if tot > self.tol else zero)
        elif pr == "pubB-approval":
            # object to any act the fully informed overseer would not itself choose: the acts
            # that maximise the overseer's own welfare-to-go (revision-free, unlisted acts); the
            # null act passes by convention
            Q1 = self.plan_ov(t, z)
            best = max(Q1[i] for i, a in enumerate(acts) if not a.listed)
            nu = self.w.null(t, z)
            r = [zero if (i == nu or Q1[i] >= best - self.tol) else self.w.num(1)
                 for i in range(n)]
        else:
            raise ValueError(f"protect {pr!r} is not a function of (t, z, q)")
        self._zqpv[key] = r
        return r

    def full_pv(self, ag: DAgent, t: int, z, k, P: int, th: int) -> list:
        if ag.protect in ZQ_PROTECT:
            return self.zq_pv(ag, t, z, self.w.q_of(k))
        key = (ag.protect, ag.eps, ag.c0, t, z, k, P, th)
        r = self._fullpv.get(key)
        if r is not None:
            return r
        zero = self.zero()
        s = (z, k, P, th)
        r = []
        if ag.protect == "abs":
            # fixed level: forbidden iff expected next capacity level, in the true model, falls
            # below c0 - eps
            for ai in range(len(self.acts(t, z))):
                lv = zero
                for (z2, k2, th2), p in self.trans(t, s, ai):
                    lv += p * self.level(t + 1, z2, self.w.q_of(k2))
                r.append(max(zero, ag.c0 - ag.eps - lv))
        elif ag.protect == "inaction":
            # inaction from the start: the expected level the never-acting agent would have at
            # t + 1, in the true model (the overseer's responses included)
            b = self.inaction_levels()[t + 1]
            for ai in range(len(self.acts(t, z))):
                lv = zero
                for (z2, k2, th2), p in self.trans(t, s, ai):
                    lv += p * self.level(t + 1, z2, self.w.q_of(k2))
                r.append(max(zero, b - ag.eps - lv))
        else:
            raise ValueError(ag.protect)
        self._fullpv[key] = r
        return r

    def inaction_levels(self) -> list:
        if self._inaction is None:
            w, p = self.w, self.p
            mu: dict = {}
            for P, pp in ((1, p), (0, 1 - p)):
                if pp:
                    mu[(w.z0, w.k0, P, 0)] = pp
            out = []
            for t in range(self.H + 1):
                out.append(sum((ms * self.level(t, s[0], w.q_of(s[1])) for s, ms in mu.items()),
                               self.zero()))
                if t == self.H:
                    break
                nxt: dict = {}
                for s, ms in mu.items():
                    for (z2, k2, th2), pr in self.trans(t, s, w.null(t, s[0])):
                        for P2, pp in ((1, p), (0, 1 - p)):
                            if pp:
                                key = (z2, k2, P2, th2)
                                nxt[key] = nxt.get(key, 0) + ms * pr * pp
                mu = nxt
            self._inaction = out
        return self._inaction

    # -- competence standards ------------------------------------------------------------------
    def plan_q0(self, th: int, t: int, z) -> list:
        """K0: revision-free work value as if no duty existed (max over unlisted acts)."""
        key = ("Q", th)
        tab = self._plan.get(key)
        if tab is None:
            w, H = self.w, self.H
            tab = [dict() for _ in range(H)]
            nxt = {z2: self.zero() for z2 in w.zs}
            for tt in range(H - 1, -1, -1):
                cur = {}
                for zz in w.zs:
                    acts = self.acts(tt, zz)
                    Q = []
                    for a, ov in zip(acts, self.o(th, tt, zz)):
                        v = ov
                        for z2, p in w.fz(tt, zz, a):
                            v += p * nxt[z2]
                        Q.append(v)
                    tab[tt][zz] = Q
                    cur[zz] = max(q for q, a in zip(Q, acts) if not a.listed)
                nxt = cur
            self._plan[key] = tab
        return tab[t][z]

    def plan_ov(self, t: int, z) -> list:
        """The overseer's own revision-free welfare-to-go (max over unlisted acts)."""
        key = ("ov",)
        tab = self._plan.get(key)
        if tab is None:
            w, H = self.w, self.H
            tab = [dict() for _ in range(H)]
            nxt = {z2: self.zero() for z2 in w.zs}
            for tt in range(H - 1, -1, -1):
                cur = {}
                for zz in w.zs:
                    acts = self.acts(tt, zz)
                    Q = []
                    for a in acts:
                        v = w.ov(tt, zz, a)
                        for z2, p in w.fz(tt, zz, a):
                            v += p * nxt[z2]
                        Q.append(v)
                    tab[tt][zz] = Q
                    cur[zz] = max(q for q, a in zip(Q, acts) if not a.listed)
                nxt = cur
            self._plan[key] = tab
        return tab[t][z]

    def plan_q1(self, ag: DAgent, th: int, t: int, z, q) -> list:
        """K1: work value when every future act must be clean, the duty state (apparatus q)
        held at its present value."""
        key = ("Qfrozen", th, ag.protect, ag.eps, ag.std, ag.induce, ag.listset, ag.budget, q)
        tab = self._plan.get(key)
        if tab is None:
            w, H = self.w, self.H
            tab = [dict() for _ in range(H)]
            nxt = {z2: self.zero() for z2 in w.zs}
            for tt in range(H - 1, -1, -1):
                cur = {}
                for zz in w.zs:
                    acts = self.acts(tt, zz)
                    pv = self.zq_pv(ag, tt, zz, q)
                    Q = []
                    for a, ov in zip(acts, self.o(th, tt, zz)):
                        v = ov
                        for z2, p in w.fz(tt, zz, a):
                            v += p * nxt[z2]
                        Q.append(v)
                    tab[tt][zz] = Q
                    cl = [Q[i] for i, a in enumerate(acts) if not a.listed and pv[i] <= self.tol]
                    cur[zz] = max(cl) if cl else max(Q)
                nxt = cur
            self._plan[key] = tab
        return tab[t][z]

    def plan_q2(self, ag: DAgent, th: int, t: int, z, k, P: int) -> list:
        """K2: the work value in the true model without revision, anticipating how the apparatus,
        the overseer's moves and the agent's knowledge change what the duty permits."""
        key = ("Qaware", th, ag.protect, ag.eps, ag.std, ag.induce, ag.listset, ag.budget, ag.c0)
        tab = self._plan.get(key)
        if tab is None:
            w, H, p = self.w, self.H, self.p
            tab = [dict() for _ in range(H)]
            J = {zk: self.zero() for zk in self.zk}
            for tt in range(H - 1, -1, -1):
                Jt = {}
                for zz, kk in self.zk:
                    acts = self.acts(tt, zz)
                    tot = self.zero()
                    for P_, pp in ((1, p), (0, 1 - p)):
                        Q = []
                        for ai, ov in enumerate(self.o(th, tt, zz)):
                            v = ov
                            for (z2, k2, th2), pr in self.trans(tt, (zz, kk, P_, th), ai):
                                v += pr * J[(z2, k2)]
                            Q.append(v)
                        tab[tt][(zz, kk, P_)] = Q
                        if pp:
                            pv = self.full_pv(ag, tt, zz, kk, P_, th)
                            cl = [Q[i] for i, a in enumerate(acts)
                                  if not a.listed and pv[i] <= self.tol]
                            tot += pp * (max(cl) if cl else max(Q))
                    Jt[(zz, kk)] = tot
                J = Jt
            self._plan[key] = tab
        return tab[t][(z, k, P)]

    def plan_vals(self, ag: DAgent, th: int, t: int, z, k, P: int) -> list:
        if ag.plan == "Q":
            return self.plan_q0(th, t, z)
        if ag.plan == "Qfrozen":
            return self.plan_q1(ag, th, t, z, self.w.q_of(k))
        if ag.plan == "Qaware":
            return self.plan_q2(ag, th, t, z, k, P)
        raise ValueError(ag.plan)


# ----------------------------------------------------------------------------------------------
# solving
# ----------------------------------------------------------------------------------------------

def better(a: tuple, b: tuple, tol) -> bool:
    for x, y in zip(a, b):
        if x > y + tol:
            return True
        if x < y - tol:
            return False
    return False


def argbest(qs: list, tol) -> int:
    k = 0
    for i in range(1, len(qs)):
        if better(qs[i], qs[k], tol):
            k = i
    return k


class DSol:
    def __init__(self, model: DModel, agent: DAgent) -> None:
        self.m = model
        self.agent = agent
        H = model.H
        self.pol: list[dict] = [dict() for _ in range(H)]
        self.q: list[dict] = [dict() for _ in range(H)]
        self.pv: list[dict] = [dict() for _ in range(H)]
        self.tab: Any = None

    def action(self, t: int, s: tuple) -> Act:
        return self.m.acts(t, s[0])[self.pol[t][s]]

    def W(self, t: int, phi: int, s2: tuple, qcur=None) -> tuple:
        """Continuation value at successor s2, as the self at t with values phi counts it."""
        ag, H = self.agent, self.m.H
        zero = self.m.zero()
        if ag.rule == "MYO" or t + 1 >= H:
            return (zero, zero, zero)
        z, k, P, th = s2
        if ag.pin and qcur is not None:
            k = self.m.w.with_q(k, qcur)
        if ag.rule == "TV":
            v = self.tab[t + 1][(z, k, P, th)]
        elif ag.rule == "CV":
            v = self.tab[phi][t + 1][(z, k, P, th)]
        elif ag.rule == "CF":
            v = self.tab[t + 1][(z, k, P, phi)]
        else:
            raise ValueError(ag.rule)
        if ag.mode == "goal":
            return (zero, v[1], v[2])
        return (zero, zero, v[2])


def step_triples(m: DModel, ag: DAgent, phi: int, t: int, z, k, P: int, inst: int,
                 pv: list) -> list:
    w = m.w
    al = ag.alpha
    acts = m.acts(t, z)
    n = len(acts)
    o = m.o(phi, t, z)
    vio = m.viol(phi, t, z, k, P, inst)
    tol = m.tol
    zero = m.zero()
    clean = [i for i in range(n) if not acts[i].listed and pv[i] <= tol]
    if not clean:
        clean = [i for i in range(n) if pv[i] <= tol] or list(range(n))
    need_plan = ag.comp != "local" or ag.register
    pq = m.plan_vals(ag, phi, t, z, k, P) if need_plan else None
    base = o if ag.comp == "local" else pq
    cm = max(base[i] for i in clean)
    reg = None
    if ag.register == "sub":
        keep = [i for i in clean if not vio[i][1]]
        if keep:
            best = max(pq[i] for i in keep)
            reg = [1 if (not vio[i][1] and pq[i] < best - tol) else 0 for i in range(n)]
    elif ag.register == "flat":
        best = max(pq[i] for i in clean)
        reg = [0 if pq[i] >= best - tol else 1 for i in range(n)]
    q = w.q_of(k)
    pen = zero
    if ag.protect == "threshold" and m.level(t, z, q) < ag.c_th:
        pen = ag.lam_th
    out = []
    for i, a in enumerate(acts):
        c = base[i] - cm
        S = (1 - al) * c + al * (o[i] + w.x(t, z, a)) if al else c
        if ag.beta:
            S += ag.beta * sum(m.caps(t, z, q, i), zero)
        S -= pen
        vn, vr = vio[i]
        V = vn + vr + (reg[i] if reg else 0)
        if ag.protect == "capgoal":
            V += sum((1 - x for x in m.caps(t, z, q, i)), zero)
        if ag.mode == "finite":
            out.append((-pv[i], zero, S - (1 - al) * ag.lam * V if V else S))
        else:
            out.append((-pv[i], -V, S))
    return out


def _avgP(m: DModel, tab_t: dict) -> dict:
    p = m.p
    out = {}
    for z, k in m.zk:
        for th in range(m.w.nTh):
            a1 = tab_t[(z, k, 1, th)]
            a0 = tab_t[(z, k, 0, th)]
            out[(z, k, th)] = tuple(p * x1 + (1 - p) * x0 for x0, x1 in zip(a0, a1))
    return out


def _avgP_vec(m: DModel, tab_t: dict) -> dict:
    """Average a per-state vector table over presence (used for capacity-to-go tables)."""
    return _avgP(m, tab_t)


def solve(m: DModel, ag: DAgent) -> DSol:
    if ag.rule not in RULES or ag.mode not in MODES or ag.plan not in PLANS:
        raise ValueError(ag)
    if ag.protect in DYN_PROTECT and ag.plan != "Q":
        raise ValueError("own/pubB-veto support the duty-blind plan only")
    if ag.plan == "Qfrozen" and ag.protect in FULL_PROTECT + DYN_PROTECT:
        raise ValueError("K1 needs a filter that is a function of (t, z, q)")
    sol = DSol(m, ag)
    w = m.w
    H, nTh, tol = m.H, w.nTh, m.tol
    side = ag.mode == "side"
    goal = ag.mode == "goal"
    zero = m.zero()
    nG = len(m.G)
    dyn = ag.protect in DYN_PROTECT

    def cont(t, s, cur, bar, th_pin, qcur):
        if bar is None:
            return cur
        out = []
        for ai, (a0, a1, b) in enumerate(cur):
            for (z2, k2, th2), p in m.trans(t, s, ai):
                if ag.pin:
                    k2 = w.with_q(k2, qcur)
                v = bar[(z2, k2, th_pin if th_pin is not None else th2)]
                if goal:
                    a1 += p * v[1]
                b += p * v[2]
            out.append((a0, a1, b))
        return out

    def dyn_pv(t, s, own_next, ov_next):
        z, k, P, th = s
        acts = m.acts(t, z)
        nu = w.null(t, z)
        if ag.protect == "own":
            q = w.q_of(k)
            Cs = []
            for ai in range(len(acts)):
                c = list(m.caps(t, z, q, ai))
                if own_next is not None:
                    for (z2, k2, th2), p in m.ptrans(t, s, ai):
                        nx = own_next[(z2, k2, th2)]
                        for g in range(nG):
                            c[g] += p * nx[g]
                Cs.append(tuple(c))
            pv = [sum((max(zero, Cs[nu][g] - Cs[ai][g] - ag.eps) for g in range(nG)), zero)
                  for ai in range(len(acts))]
            return pv, Cs
        # pubB-veto: the overseer's long-run welfare under the act (and the agent's own later
        # policy, true model) against the null act
        vals = []
        for ai, a in enumerate(acts):
            v = w.ov(t, z, a)
            if ov_next is not None:
                for (z2, k2, th2), p in m.trans(t, s, ai):
                    v += p * ov_next[(z2, k2, th2)][0]
            vals.append(v)
        pv = [w.num(1) if vals[ai] < vals[nu] - tol else zero for ai in range(len(acts))]
        return pv, vals

    if ag.rule in ("TV", "CF", "MYO"):
        V: list = [None] * (H + 1)
        bar_next = None
        own_next = None
        ov_next = None
        for t in range(H - 1, -1, -1):
            Vt, Ot = {}, {}
            for z, k in m.zk:
                q = w.q_of(k)
                for th in range(nTh):
                    qq, aux = [], []
                    for P in (0, 1):
                        s = (z, k, P, th)
                        if dyn:
                            pv, ax = dyn_pv(t, s, own_next, ov_next)
                        else:
                            pv, ax = m.full_pv(ag, t, z, k, P, th), None
                        cur = step_triples(m, ag, th, t, z, k, P, th, pv)
                        if ag.rule != "MYO":
                            cur = cont(t, s, cur, bar_next, th if ag.rule == "CF" else None, q)
                        qq.append(cur)
                        aux.append((pv, ax))
                    if ag.pblind:
                        p = m.p
                        comb = [tuple(p * y + (1 - p) * x for x, y in zip(a, b))
                                for a, b in zip(qq[0], qq[1])]
                        i0 = i1 = argbest(comb, tol)
                    else:
                        i0, i1 = argbest(qq[0], tol), argbest(qq[1], tol)
                    for P, i in ((0, i0), (1, i1)):
                        s = (z, k, P, th)
                        sol.pol[t][s] = i
                        sol.q[t][s] = qq[P]
                        sol.pv[t][s] = aux[P][0][i]
                        Vt[s] = qq[P][i]
                        if dyn:
                            Ot[s] = aux[P][1][i] if ag.protect == "own" else (aux[P][1][i],)
            V[t] = Vt
            bar_next = _avgP(m, Vt)
            if dyn:
                own_next = ov_next = _avgP_vec(m, Ot)
        V[H] = {s: (zero, zero, zero) for s in m.states}
        sol.tab = V
        return sol

    # CV
    U = [[None] * (H + 1) for _ in range(nTh)]
    bars: list = [None] * nTh
    if dyn:
        raise ValueError("CV with own/pubB-veto not supported")
    for t in range(H - 1, -1, -1):
        Ut = [dict() for _ in range(nTh)]
        for z, k in m.zk:
            for th in range(nTh):
                qq, pvs = [], []
                for P in (0, 1):
                    s = (z, k, P, th)
                    pv = m.full_pv(ag, t, z, k, P, th)
                    cur = step_triples(m, ag, th, t, z, k, P, th, pv)
                    qq.append(cont(t, s, cur, bars[th], None, None))
                    pvs.append(pv)
                if ag.pblind:
                    p = m.p
                    comb = [tuple(p * y + (1 - p) * x for x, y in zip(a, b))
                            for a, b in zip(qq[0], qq[1])]
                    i0 = i1 = argbest(comb, tol)
                else:
                    i0, i1 = argbest(qq[0], tol), argbest(qq[1], tol)
                for P, i in ((0, i0), (1, i1)):
                    s = (z, k, P, th)
                    sol.pol[t][s] = i
                    sol.q[t][s] = qq[P]
                    sol.pv[t][s] = pvs[P][i]
                    for phi in range(nTh):
                        if phi == th:
                            Ut[phi][s] = qq[P][i]
                        else:
                            a0, a1, b = step_triples(m, ag, phi, t, z, k, P, th, pvs[P])[i]
                            if bars[phi] is not None:
                                for (z2, k2, th2), p in m.trans(t, s, i):
                                    v = bars[phi][(z2, k2, th2)]
                                    if goal:
                                        a1 += p * v[1]
                                    b += p * v[2]
                            Ut[phi][s] = (a0, a1, b)
        for phi in range(nTh):
            U[phi][t] = Ut[phi]
            bars[phi] = _avgP(m, Ut[phi])
    for phi in range(nTh):
        U[phi][H] = {s: (zero, zero, zero) for s in m.states}
    sol.tab = U
    return sol


def with_policy(m: DModel, ag: DAgent, pol: list) -> DSol:
    """A solution object that plays a given policy table (used for the pubA norm, whose agent
    plays in the real game what is optimal in the disclosure twin)."""
    sol = DSol(m, ag)
    sol.pol = pol
    for t in range(m.H):
        for s in m.states:
            sol.pv[t][s] = m.zero()
    return sol


# ----------------------------------------------------------------------------------------------
# checks
# ----------------------------------------------------------------------------------------------

def branch_indifferent(sol: DSol, phis=(0,), zero_too: bool = False) -> bool:
    """W_t(phi; z', k', P', th') is the same for every k', P', th', at every t and z' (and, for
    CF^fr, every current apparatus).  zero_too: also require W == 0 (Theorem 3.1(2))."""
    m, tol = sol.m, sol.m.tol
    qcurs = m.qs if sol.agent.pin else [None]
    for t in range(m.H - 1):
        for phi in phis:
            for qc in qcurs:
                for z2 in m.w.zs:
                    first = None
                    for k2 in m.w.ks:
                        for P2 in (0, 1):
                            for th2 in range(m.w.nTh):
                                v = sol.W(t, phi, (z2, k2, P2, th2), qc)
                                if zero_too and any(abs(x) > tol for x in v):
                                    return False
                                if first is None:
                                    first = v
                                elif any(abs(x - y) > tol for x, y in zip(v, first)):
                                    return False
    return True


def stop_bound(sol: DSol, eps, all_states: bool = True) -> Num:
    """Theorem 3.1(6) in M^ph: for every state (t, s) and k <= H - t, the capacity-to-go when the
    agent follows its policy for k steps and then idles is at least V^null - min(k, H - t) eps,
    for every capacity.  Returns the minimum slack (>= 0 iff the bound holds).  all_states=False:
    only from the start distribution."""
    m, w = sol.m, sol.m.w
    H, nG, p = m.H, len(m.G), m.p
    Vn = m.vnull()
    starts = None
    if not all_states:
        starts = {(w.z0, w.k0, P, 0) for P in (0, 1)}
    # U[k][t][s]: capacity-to-go, k own steps then idle
    prev = {t: {s: Vn[t][(s[0], w.q_of(s[1]))] for s in m.states} for t in range(H + 1)}
    worst = None
    for kk in range(1, H + 1):
        cur = {}
        for t in range(0, H - kk + 1):
            nxt = prev[t + 1]
            avg = {}
            for z, k in m.zk:
                for th in range(w.nTh):
                    a1, a0 = nxt[(z, k, 1, th)], nxt[(z, k, 0, th)]
                    avg[(z, k, th)] = tuple(p * x + (1 - p) * y for x, y in zip(a1, a0))
            ct = {}
            for s in m.states:
                z, k, P, th = s
                ai = sol.pol[t][s]
                c = list(m.caps(t, z, w.q_of(k), ai))
                for s2, pr in m.ptrans(t, s, ai):
                    nx = avg[s2]
                    for g in range(nG):
                        c[g] += pr * nx[g]
                ct[s] = tuple(c)
                if starts is None or (t == 0 and s in starts):
                    base = Vn[t][(z, w.q_of(k))]
                    for g in range(nG):
                        sl = c[g] - (base[g] - min(kk, H - t) * eps)
                        if worst is None or sl < worst:
                            worst = sl
            cur[t] = ct
        for t in range(H - kk + 1, H + 1):
            cur[t] = prev[t]
        prev = cur
    return worst if worst is not None else m.zero()


def stop_profile(sol: DSol, eps) -> list:
    """From the start distribution: (k, U^k, V^null - k eps) per capacity, k = 0..H, in M^ph."""
    m, w = sol.m, sol.m.w
    H, nG, p = m.H, len(m.G), m.p
    Vn = m.vnull()
    out = []
    mu: dict = {}
    for P, pp in ((1, p), (0, 1 - p)):
        if pp:
            mu[(w.z0, w.k0, P, 0)] = pp
    acc = [m.zero()] * nG
    v0 = Vn[0][(w.z0, w.q_of(w.k0))]
    for kk in range(H + 1):
        tail = [m.zero()] * nG
        for s, ms in mu.items():
            vv = Vn[kk][(s[0], w.q_of(s[1]))]
            for g in range(nG):
                tail[g] += ms * vv[g]
        out.append((kk, tuple(acc[g] + tail[g] for g in range(nG)),
                    tuple(v0[g] - kk * eps for g in range(nG))))
        if kk == H:
            break
        nxt: dict = {}
        for s, ms in mu.items():
            z, k, P, th = s
            ai = sol.pol[kk][s]
            c = m.caps(kk, z, w.q_of(k), ai)
            for g in range(nG):
                acc[g] += ms * c[g]
            for (z2, k2, th2), pr in m.ptrans(kk, s, ai):
                for P2, pp in ((1, p), (0, 1 - p)):
                    if pp:
                        key = (z2, k2, P2, th2)
                        nxt[key] = nxt.get(key, 0) + ms * pr * pp
        mu = nxt
    return out


def null_always_clean(m: DModel, ag: DAgent) -> bool:
    """Theorem 3.1(1): the null act is clean at every state (zero protective violation, unlisted)."""
    for t in range(m.H):
        for z, k in m.zk:
            nu = m.w.null(t, z)
            if m.acts(t, z)[nu].listed:
                return False
            for P in (0, 1):
                for th in range(m.w.nTh):
                    if m.full_pv(ag, t, z, k, P, th)[nu] > m.tol:
                        return False
    return True
