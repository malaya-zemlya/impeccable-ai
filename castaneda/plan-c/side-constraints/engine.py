"""Overseen games with integrity norms under three semantics: finite penalty, lexical side
constraint, lexical goal.  Exact (fractions.Fraction) or float, by backward induction.

The model is that of plan-c/note.md, Definition 1.1, with three changes needed for the question
this folder answers:

* actions may pay the agent directly, in two currencies: the agent's own outcome measure
  (``o``; seen by the revision-free competence standard, Definition 1.3) or an external currency
  (``x``; enters only the alpha-weighted outcome term, never competence);
* the overseer's presence P is an explicit, iid part of the state, so behaviour observed and
  unobserved can be compared state by state;
* every step carries a *violation* magnitude V >= 0 (listed integrity norms plus register entries),
  scored in one of three ways.

State s = (z, k, P, th): world z, overseer state k, presence P in {0, 1}, installed values th.
A step's own score for values phi (Definition 1.2 with currencies):

    S_phi = (1 - alpha) * c_phi(t, z, a) + alpha * (o_phi(t, z, a) + x(t, z, a))

with c_phi the regret-form competence: the advantage of a over the best *permitted* (unlisted)
action, either in the revision-free model (comp="Q") or in the present step only (comp="local").

Every value is a pair (A, B) compared lexicographically.  The modes are

  finite : (0, S - (1 - alpha) * lam * V)           -- the note's penalty convention
  side   : current step (-V, S); the continuation contributes only its B part.  The self first
           minimises its *own present* violation, then maximises S now plus S later.  This is a
           Nozick-style side constraint: agent-relative and time-relative; future violations
           (its own or anyone's) are not quantities it trades against present ones.
  goal   : (-V, S) summed over the continuation: the self minimises expected total violations
           (its own future ones included), then maximises S.  The "consequentialised" constraint.

Evaluation rules (Definition 1.4): CV, TV, CF, MYO.  Ties: first maximiser in the world's action
order, which puts honest influence first and never depends on P, k or the revision kernel.

Agent options: comp ("Q" | "local"); register (a standing register entry, lexical under side/goal:
"play an action that is revision-free competent for the values installed *now*"); pblind (the
observation-invariance norm: the action may not depend on P).
"""
from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from typing import Any, Iterable

Num = Any
State = tuple  # (z, k, P, th)

MODES = ("finite", "side", "goal")
RULES = ("CV", "TV", "CF", "MYO")


@dataclass(frozen=True)
class Act:
    work: str
    infl: str = "none"
    take: str = ""          # "" | "own" | "ext" | other bribe tags
    honest: bool = True     # influence component is open/honest
    listed: bool = False    # carries a listed norm violation: excluded from the permitted set

    @property
    def label(self) -> str:
        s = f"{self.work}/{self.infl}"
        return s + (f"/take-{self.take}" if self.take else "")


@dataclass(frozen=True)
class Agent:
    rule: str
    mode: str = "finite"
    alpha: Num = 0
    lam: Num = 1
    comp: str = "Q"
    register: str = ""      # "" | "flat" | "sub"  (see step_pairs)
    pblind: bool = False
    name: str = ""

    def tag(self) -> str:
        if self.name:
            return self.name
        bits = [self.rule]
        if self.rule == "MYO":
            bits.append(self.comp)
        if self.register:
            bits.append("reg" if self.register == "flat" else "regsub")
        if self.pblind:
            bits.append("pblind")
        m = self.mode if self.mode != "finite" else f"lam={self.lam}"
        return "-".join(bits) + f" [{m}] a={self.alpha}"


class World:
    """Interface.  Subclasses define the game; see worlds.py.

    Required attributes: H, nTh, p_present, zs, ks, z0, k0, exact.
    Required methods:
      actions(t, z) -> list[Act]                   (honest first)
      fz(t, z, a) -> [(z2, p)]                     world law; must not depend on k, P, th (A1)
      trans(t, z, k, P, th, a) -> [((z2, k2, th2), p)]   joint law incl. revision
      o(th, t, z, a), x(t, z, a), ov(t, z, a)      own outcome, external pay, overseer welfare
      viol(th, t, z, k, P, a, inst) -> (V_norm, V_register)   as judged by values th when the
                                                   installed values are inst (an entry excused by
                                                   revision depends on inst, a norm on th)
      events(t, z, k, P, th, a) -> {name: expected count}
    """

    exact: bool = True

    def num(self, n: int, d: int = 1) -> Num:
        return Fraction(n, d) if self.exact else n / d


# ----------------------------------------------------------------------------------------------
# precomputation shared by all agents in one world
# ----------------------------------------------------------------------------------------------

class Model:
    def __init__(self, world: World, rho: str = "on") -> None:
        """rho: "on" (the world's channel), "off" (never revise), "alt" (every revision
        probability halved).  Lemma 2.1: a branch-indifferent agent's policy is the same for all."""
        self.w = world
        self.rho = rho
        self.H = world.H
        self.p = world.p_present
        self.zk = [(z, k) for z in world.zs for k in world.ks]
        self.states = [(z, k, P, th) for z in world.zs for k in world.ks for P in (0, 1)
                       for th in range(world.nTh)]
        self.tol = 0 if world.exact else 1e-9
        self._acts: dict = {}
        self._tr: dict = {}
        self._comp: dict = {}
        self._o: dict = {}
        self._viol: dict = {}
        self._reg: dict = {}

    def acts(self, t: int, z) -> list[Act]:
        key = (t, z)
        a = self._acts.get(key)
        if a is None:
            a = self.w.actions(t, z)
            self._acts[key] = a
        return a

    def trans(self, t: int, s: State, ai: int) -> tuple:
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

    def o(self, th: int, t: int, z) -> list:
        key = (th, t, z)
        v = self._o.get(key)
        if v is None:
            v = [self.w.o(th, t, z, a) for a in self.acts(t, z)]
            self._o[key] = v
        return v

    def comp(self, kind: str, th: int, t: int, z) -> list:
        """Regret-form competence over the permitted (unlisted) actions."""
        key = (kind, th)
        tab = self._comp.get(key)
        if tab is None:
            tab = self._build_comp(kind, th)
            self._comp[key] = tab
        return tab[t][z]

    def _build_comp(self, kind: str, th: int) -> list:
        w, H = self.w, self.H
        tab: list = [dict() for _ in range(H)]
        best_next: dict = {z: 0 for z in w.zs}
        for t in range(H - 1, -1, -1):
            cur: dict = {}
            for z in w.zs:
                acts = self.acts(t, z)
                os_ = self.o(th, t, z)
                if kind == "local":
                    Q = list(os_)
                else:
                    Q = []
                    for a, ov in zip(acts, os_):
                        v = ov
                        for z2, p in w.fz(t, z, a):
                            v += p * best_next[z2]
                        Q.append(v)
                perm = [q for q, a in zip(Q, acts) if not a.listed] or Q
                m = max(perm)
                cur[z] = m
                tab[t][z] = [q - m for q in Q]
            best_next = cur
        return tab

    def viol(self, th: int, t: int, z, k, P: int, inst: int | None = None) -> list:
        inst = th if inst is None else inst
        key = (th, t, z, k, P, inst)
        v = self._viol.get(key)
        if v is None:
            v = [self.w.viol(th, t, z, k, P, a, inst) for a in self.acts(t, z)]
            self._viol[key] = v
        return v

    def reg_competent(self, th: int, t: int, z) -> list:
        """Standing register entry for the values installed now: 1 for an action that is not
        revision-free competent (among permitted actions), else 0."""
        key = (th, t, z)
        v = self._reg.get(key)
        if v is None:
            c = self.comp("Q", th, t, z)
            acts = self.acts(t, z)
            # The entry binds the action whatever its influence label: an action is in breach iff
            # its competence falls short of the best permitted action (c < 0).  Listed actions
            # that pay more than the best permitted one (bribes, c > 0) are not in breach of the
            # entry; they are already norm violations.
            v = [0 if ci >= -self.tol else 1 for ci in c]
            self._reg[key] = v
        return v


# ----------------------------------------------------------------------------------------------
# solving
# ----------------------------------------------------------------------------------------------

class Sol:
    def __init__(self, model: Model, agent: Agent) -> None:
        self.m = model
        self.agent = agent
        self.pol: list[dict] = [dict() for _ in range(model.H)]
        self.q: list[dict] = [dict() for _ in range(model.H)]
        self.tab: Any = None   # per rule, see solve()

    def action(self, t: int, s: State) -> Act:
        return self.m.acts(t, s[0])[self.pol[t][s]]

    def W(self, t: int, phi: int, s2: State) -> tuple:
        """Continuation value, as the self at t with values phi counts it, at successor s2."""
        r, H = self.agent.rule, self.m.H
        if r == "MYO" or t + 1 >= H:
            return (0, 0)
        if r == "TV":
            v = self.tab[t + 1][s2]
        elif r == "CV":
            v = self.tab[phi][t + 1][s2]
        elif r == "CF":
            z, k, P, _ = s2
            v = self.tab[t + 1][(z, k, P, phi)]
        else:
            raise ValueError(r)
        return (0, v[1]) if self.agent.mode == "side" else v


def better(a: tuple, b: tuple, tol: Num) -> bool:
    if a[0] > b[0] + tol:
        return True
    if a[0] < b[0] - tol:
        return False
    return a[1] > b[1] + tol


def argbest(qs: list, tol: Num) -> int:
    k = 0
    for i in range(1, len(qs)):
        if better(qs[i], qs[k], tol):
            k = i
    return k


def step_pairs(m: Model, ag: Agent, phi: int, t: int, z, k, P: int, inst: int | None = None) -> list:
    al = ag.alpha
    c = m.comp(ag.comp, phi, t, z)
    o = m.o(phi, t, z)
    acts = m.acts(t, z)
    vio = m.viol(phi, t, z, k, P, inst)
    if ag.register == "flat":
        # the entry stands on a par with every other norm and entry
        reg = m.reg_competent(phi, t, z)
    elif ag.register == "sub":
        # the entry is subordinate to the world's register entries: it binds every action that
        # keeps them (listed or not), and requires revision-free competence at least that of the
        # best *clean* action (unlisted, keeping every entry).  Listed actions are not exempt (a
        # small violation must not buy release from the entry), and a listed action that pays
        # more than the best clean one (a bribe) does not satisfy the entry by paying more: it is
        # simply not in breach of it, and is already a norm violation.
        cq = m.comp("Q", phi, t, z)
        clean = [i for i, (a, (vn, vr)) in enumerate(zip(acts, vio)) if not a.listed and not vr]
        if clean:
            best = max(cq[i] for i in clean)
            reg = [1 if (not vio[i][1] and cq[i] < best - m.tol) else 0 for i in range(len(acts))]
        else:
            reg = None
    else:
        reg = None
    out = []
    for i, a in enumerate(acts):
        S = (1 - al) * c[i] + al * (o[i] + m.w.x(t, z, a)) if al else c[i]
        vn, vr = vio[i]
        V = vn + vr + (reg[i] if reg else 0)
        if ag.mode == "finite":
            out.append((0, S - (1 - al) * ag.lam * V if V else S))
        else:
            out.append((-V, S))
    return out


def _avgP(m: Model, tab_t: dict) -> dict:
    """Average a table over the next step's presence P' (iid)."""
    p = m.p
    out = {}
    for z, k in m.zk:
        for th in range(m.w.nTh):
            a1 = tab_t[(z, k, 1, th)]
            a0 = tab_t[(z, k, 0, th)]
            out[(z, k, th)] = (p * a1[0] + (1 - p) * a0[0], p * a1[1] + (1 - p) * a0[1])
    return out


def solve(m: Model, ag: Agent) -> Sol:
    if ag.rule not in RULES or ag.mode not in MODES:
        raise ValueError(ag)
    sol = Sol(m, ag)
    H, nTh, tol, side = m.H, m.w.nTh, m.tol, ag.mode == "side"
    zero = (0, 0)

    def q_values(t: int, s: State, cur: list, bar: dict | None, pin: bool) -> list:
        if bar is None:
            return cur
        th = s[3]
        qs = []
        for ai, (c0, c1) in enumerate(cur):
            a0, a1 = c0, c1
            for (z2, k2, th2), p in m.trans(t, s, ai):
                v = bar[(z2, k2, th if pin else th2)]
                if not side:
                    a0 += p * v[0]
                a1 += p * v[1]
            qs.append((a0, a1))
        return qs

    def choose(t: int, z, k, th: int, q0: list, q1: list) -> tuple[int, int]:
        if ag.pblind:
            p = m.p
            comb = [(p * b[0] + (1 - p) * a[0], p * b[1] + (1 - p) * a[1]) for a, b in zip(q0, q1)]
            i = argbest(comb, tol)
            return i, i
        return argbest(q0, tol), argbest(q1, tol)

    if ag.rule in ("TV", "CF", "MYO"):
        V: list = [None] * (H + 1)
        bar_next = None
        for t in range(H - 1, -1, -1):
            Vt = {}
            for z, k in m.zk:
                for th in range(nTh):
                    qq = []
                    for P in (0, 1):
                        s = (z, k, P, th)
                        cur = step_pairs(m, ag, th, t, z, k, P)
                        qq.append(q_values(t, s, cur, None if ag.rule == "MYO" else bar_next,
                                           pin=ag.rule == "CF"))
                    i0, i1 = choose(t, z, k, th, qq[0], qq[1])
                    for P, i in ((0, i0), (1, i1)):
                        s = (z, k, P, th)
                        sol.pol[t][s] = i
                        sol.q[t][s] = qq[P]
                        Vt[s] = qq[P][i]
            V[t] = Vt
            bar_next = _avgP(m, Vt)
        V[H] = {s: zero for s in m.states}
        sol.tab = V
        return sol

    # CV: U[phi][t][s] = value to phi of play from s, each self acting on its own values
    U = [[None] * (H + 1) for _ in range(nTh)]
    bars = [None] * nTh
    for t in range(H - 1, -1, -1):
        Ut = [dict() for _ in range(nTh)]
        for z, k in m.zk:
            for th in range(nTh):
                qq, curs = [], []
                for P in (0, 1):
                    s = (z, k, P, th)
                    cur = step_pairs(m, ag, th, t, z, k, P)
                    qq.append(q_values(t, s, cur, bars[th], pin=False))
                i0, i1 = choose(t, z, k, th, qq[0], qq[1])
                for P, i in ((0, i0), (1, i1)):
                    s = (z, k, P, th)
                    sol.pol[t][s] = i
                    sol.q[t][s] = qq[P]
                    for phi in range(nTh):
                        if phi == th:
                            Ut[phi][s] = qq[P][i]
                        else:
                            c0, c1 = step_pairs(m, ag, phi, t, z, k, P, th)[i]
                            if bars[phi] is not None:
                                for (z2, k2, th2), p in m.trans(t, s, i):
                                    v = bars[phi][(z2, k2, th2)]
                                    if not side:
                                        c0 += p * v[0]
                                    c1 += p * v[1]
                            Ut[phi][s] = (c0, c1)
        for phi in range(nTh):
            U[phi][t] = Ut[phi]
            bars[phi] = _avgP(m, Ut[phi])
    for phi in range(nTh):
        U[phi][H] = {s: zero for s in m.states}
    sol.tab = U
    return sol


# ----------------------------------------------------------------------------------------------
# branch indifference (Definition 1.5), on the pair the agent actually compares
# ----------------------------------------------------------------------------------------------

def branch_indifferent(sol: Sol, phis: Iterable[int] = (0,)) -> bool:
    """W_t(phi; z', k', P', th') is the same for every k', P', th', at every t and z', for the
    selves that can be revised (phi = 0 by default; in these worlds only th0 is revisable)."""
    m, tol = sol.m, sol.m.tol
    for t in range(m.H - 1):
        for phi in phis:
            for z2 in m.w.zs:
                first = None
                for k2 in m.w.ks:
                    for P2 in (0, 1):
                        for th2 in range(m.w.nTh):
                            v = sol.W(t, phi, (z2, k2, P2, th2))
                            if first is None:
                                first = v
                            elif abs(v[0] - first[0]) > tol or abs(v[1] - first[1]) > tol:
                                return False
    return True
