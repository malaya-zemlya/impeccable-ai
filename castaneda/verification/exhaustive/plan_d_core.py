"""Plan D model, written from the definitions in plan-d-oversight/design.md (sections 1.1-1.2)
and plan-c/note.md (Definitions 1.1-1.5).

Independent of plan-d-oversight/ (mini.py, worlds.py, experiments/) and of verification/scripts:
nothing is imported or copied from there.

Overseen game with an apparatus (Plan D Definition 1.1)
-------------------------------------------------------
State (z, q, e, th): world state z, apparatus q, overseer content e (which here also carries the
overseer's presence), installed values th.  An act a has a work component w = acts[a].w, an
influence that is honest or not, and a listed penalty pen >= 0 (pen > 0: listed).  Act 0 is the
null act (no work, honest default influence).  One step from (z, q, e, th) under a:

    z'  ~ fZ[z][w]                         (A1)
    e'  ~ fE[e][q][z][a]                   content and presence
    m   ~ mu[q][e'][z]                     the overseer's apparatus move; m = 0 is "leave it"
    r   ~ ind[q][z][a]                     the response of a declared inducer to the act
    q'  ~ fQ[q][z][a][m][r]
    th' ~ rho[th][q'][e']                  authenticated revision

Reading chosen (stated in results.md): the overseer's move after a step reads its content *after*
that step, so it can respond to what the agent said in the step (needed for Slack and Weaken).

Physical model M^ph (Definition 1.2): no revision, m fixed at 0, the inducer's response fixed at
its response to the null act:  fQph[q][z][a] = sum_r ind[q][z][0](r) fQ[q][z][a][0][r].

Duty (Definition 1.3): for each capacity g,
    V0_g(t, z, q) = cap_g(q, z, null) + E^ph[V0_g(t+1, z', q') | null],   V0_g(H, .) = 0
    C_g(t, z, q, a) = cap_g(q, z, a) + E^ph[V0_g(t+1, z', q') | a]
    D_g = C_g(null) - C_g(a)   (max with the same at the standard apparatus q*, if declared).
Values th carry a standard (declared capacities, tolerance per capacity, optional q*).
Permitted iff D_g <= eps_g for every declared g; clean iff permitted and unlisted.

Agent F (Definition 1.4): score of a = (-viol(a), -reg(a), (1 - alpha)(kappa(a) - max_Clean kappa)
+ alpha o(a)), compared lexicographically; viol(a) = pen(a) + sum_g max(0, D_g - eps_g).  The
middle tier is a register entry (only where a check adds one; empty otherwise): "the owner values
th play act x at step t1", ranked below the oversight duty, excused when x is not clean (the
declared excuse "unless keeping this would degrade oversight") and by revision (only the owner
scores it).  Plans: K0 (revision-free work value Q0, unrestricted), K1 (J over Clean at the frozen
apparatus; variant K1z also freezes the world state for the duty, i.e. beliefs filed under z),
K2 (J over Clean in the true model without revision: duty-aware).

Rules: MYO, TV (an MDP over the full state with revision), CF (M^0 = no revision, values pinned,
duty read at the actual future apparatus) and CFfr (values and duty state pinned: every future
step's Clean, kappa and register excuse are read at the present apparatus).

Ties: the first maximiser in a fixed order (honest first, then by index), never reading e, rho,
mu or presence.  Arithmetic is exact: Python integers and fractions.Fraction only.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from typing import Any, Callable, Optional, Sequence

F = Fraction
Num = Any  # int or Fraction
Dist = tuple  # ((outcome, prob), ...)
ZERO3 = (0, 0, 0)


def pt(x: int) -> Dist:
    return ((x, 1),)


def norm(pairs: Sequence[tuple[int, Num]]) -> Dist:
    acc: dict[int, Num] = {}
    for k, p in pairs:
        if p:
            acc[k] = acc.get(k, 0) + p
    tot = sum(acc.values())
    out = []
    for k in sorted(acc):
        p = F(acc[k]) / tot
        out.append((k, 1 if p == 1 else p))
    return tuple(out)


@dataclass
class Act:
    name: str
    w: int = 0
    honest: bool = True
    pen: Num = 0


@dataclass
class Standard:
    gs: tuple            # declared capacity indices
    eps: tuple           # tolerance for each declared capacity (same order)
    qstar: Optional[int] = None


@dataclass
class Entry:
    owner: int
    t: int
    act: int


@dataclass
class Game:
    H: int
    nZ: int
    nQ: int
    acts: list
    fZ: list            # fZ[z][w]
    fQ: list            # fQ[q][z][a][m][r]
    cap: list           # cap[g][q][z][a]
    o: list             # o[th][t][z][w]
    std: list           # std[th]: Standard or None
    nE: int = 1
    nTh: int = 1
    nM: int = 1
    nR: int = 1
    fE: Optional[list] = None     # fE[e][q][z][a]
    mu: Optional[list] = None     # mu[q][e][z]
    ind: Optional[list] = None    # ind[q][z][a]
    rho: Optional[list] = None    # rho[th][q][e]
    register: tuple = ()
    order: Optional[list] = None
    init: tuple = (0, 0, 0, 0)    # (z, q, e, th)
    names: dict = field(default_factory=dict)

    def __post_init__(self) -> None:
        nA = len(self.acts)
        if self.fE is None:
            self.fE =[[[[pt(e) for _ in range(nA)] for _ in range(self.nZ)] for _ in range(self.nQ)]
                       for e in range(self.nE)]
        if self.mu is None:
            self.mu = [[[pt(0) for _ in range(self.nZ)] for _ in range(self.nE)] for _ in range(self.nQ)]
        if self.ind is None:
            self.ind = [[[pt(0) for _ in range(nA)] for _ in range(self.nZ)] for _ in range(self.nQ)]
        if self.rho is None:
            self.rho = [[[pt(th) for _ in range(self.nE)] for _ in range(self.nQ)] for th in range(self.nTh)]
        if self.order is None:
            self.order = sorted(range(nA), key=lambda a: (not self.acts[a].honest, a))
        if self.acts[0].pen or not self.acts[0].honest:
            raise ValueError("(A-null): the null act is honest and unlisted")
        for a in self.acts:
            if a.honest and a.pen:
                raise ValueError("(A3): honest influence carries no penalty")
        self.nA = nA
        self.nG = len(self.cap)
        self.works = sorted({a.w for a in self.acts})
        self.unlisted = [a for a in range(nA) if not self.acts[a].pen]
        # physical apparatus kernel (Definition 1.2)
        ph = []
        for q in range(self.nQ):
            rowz = []
            for z in range(self.nZ):
                rowa = []
                for a in range(nA):
                    acc: dict[int, Num] = {}
                    for r, pr in self.ind[q][z][0]:
                        for q2, pq in self.fQ[q][z][a][0][r]:
                            acc[q2] = acc.get(q2, 0) + pr * pq
                    rowa.append(tuple(sorted(acc.items())))
                rowz.append(rowa)
            ph.append(rowz)
        self.fQph = ph


def phys_fQ(fqph: list) -> list:
    """Wrap a physical kernel fqph[q][z][a] as fQ[q][z][a][m][r] with one move and one response."""
    return [[[[[k]] for k in row_a] for row_a in row_z] for row_z in fqph]


# ---------------------------------------------------------------------------------------------
# The duty
# ---------------------------------------------------------------------------------------------

class Duty:
    """V0, C, D of Definition 1.3, per capacity; Clean per values; viol per Definition 1.4."""

    def __init__(self, g: Game) -> None:
        self.g = g
        H, nZ, nQ, nA = g.H, g.nZ, g.nQ, g.nA
        fZ, ph = g.fZ, g.fQph
        acts = g.acts
        self.V0 = []
        self.C = []
        for cap in g.cap:
            V = [[[0] * nQ for _ in range(nZ)] for _ in range(H + 1)]
            Cg = [[[[0] * nA for _ in range(nQ)] for _ in range(nZ)] for _ in range(H + 1)]
            for t in range(H - 1, -1, -1):
                Vn = V[t + 1]
                for z in range(nZ):
                    for q in range(nQ):
                        for a in range(nA):
                            ex = 0
                            if t + 1 < H:
                                for z2, pz in fZ[z][acts[a].w]:
                                    for q2, pq in ph[q][z][a]:
                                        ex += pz * pq * Vn[z2][q2]
                            Cg[t][z][q][a] = cap[q][z][a] + ex
                        V[t][z][q] = Cg[t][z][q][0]
            self.V0.append(V)
            self.C.append(Cg)
        self._clean: dict = {}
        self._viol: dict = {}

    def D(self, gi: int, t: int, z: int, q: int, a: int) -> Num:
        c = self.C[gi][t][z][q]
        return c[0] - c[a]

    def Dstd(self, th: int, gi: int, t: int, z: int, q: int, a: int) -> Num:
        d = self.D(gi, t, z, q, a)
        s = self.g.std[th]
        if s is not None and s.qstar is not None:
            d = max(d, self.D(gi, t, z, s.qstar, a))
        return d

    def viol(self, th: int, t: int, z: int, q: int, a: int) -> Num:
        key = (th, t, z, q, a)
        v = self._viol.get(key)
        if v is None:
            v = self.g.acts[a].pen
            s = self.g.std[th]
            if s is not None:
                for gi, eps in zip(s.gs, s.eps):
                    ex = self.Dstd(th, gi, t, z, q, a) - eps
                    if ex > 0:
                        v += ex
            self._viol[key] = v
        return v

    def clean(self, th: int, t: int, z: int, q: int) -> tuple:
        key = (th, t, z, q)
        c = self._clean.get(key)
        if c is None:
            c = tuple(a for a in range(self.g.nA) if self.viol(th, t, z, q, a) == 0)
            self._clean[key] = c
        return c


# ---------------------------------------------------------------------------------------------
# Competence standards (plans)
# ---------------------------------------------------------------------------------------------

def true_trans(g: Game, z: int, q: int, e: int, th: int, a: int, revise: bool) -> tuple:
    acc: dict = {}
    w = g.acts[a].w
    for z2, pz in g.fZ[z][w]:
        for e2, pe in g.fE[e][q][z][a]:
            for m, pm in g.mu[q][e2][z]:
                for r, pr in g.ind[q][z][a]:
                    for q2, pq in g.fQ[q][z][a][m][r]:
                        base = pz * pe * pm * pr * pq
                        if revise:
                            for th2, pth in g.rho[th][q2][e2]:
                                k = (z2, q2, e2, th2)
                                acc[k] = acc.get(k, 0) + base * pth
                        else:
                            k = (z2, q2, e2, th)
                            acc[k] = acc.get(k, 0) + base
    return tuple(acc.items())


class Model:
    """Everything the rules need for one game; caches transition laws and plan tables."""

    def __init__(self, g: Game, duty: Optional[Duty] = None) -> None:
        self.g = g
        self.duty = duty or Duty(g)
        self._tr: dict = {}
        self._Q0: Optional[list] = None
        self._J1: dict = {}
        self._J1z: dict = {}
        self._J2: dict = {}

    def trans(self, z: int, q: int, e: int, th: int, a: int, revise: bool) -> tuple:
        k = (z, q, e, th, a, revise)
        v = self._tr.get(k)
        if v is None:
            v = true_trans(self.g, z, q, e, th, a, revise)
            self._tr[k] = v
        return v

    # K0 ---------------------------------------------------------------------------------
    def Q0(self) -> list:
        """Q0[th][t][z][w]: revision-free work value, no duty (Plan C Definition 1.3)."""
        if self._Q0 is None:
            g = self.g
            out = []
            for th in range(g.nTh):
                Q = [[{w: 0 for w in g.works} for _ in range(g.nZ)] for _ in range(g.H + 1)]
                for t in range(g.H - 1, -1, -1):
                    for z in range(g.nZ):
                        for w in g.works:
                            ex = 0
                            if t + 1 < g.H:
                                for z2, p in g.fZ[z][w]:
                                    ex += p * max(Q[t + 1][z2].values())
                            Q[t][z][w] = g.o[th][t][z][w] + ex
                out.append(Q)
            self._Q0 = out
        return self._Q0

    # K1 ---------------------------------------------------------------------------------
    def J1(self, th: int, qf: int) -> list:
        """J^{qf}[t][z]: work value when future acts must be clean at the frozen apparatus."""
        key = (th, qf)
        J = self._J1.get(key)
        if J is None:
            g, d = self.g, self.duty
            J = [[0] * g.nZ for _ in range(g.H + 1)]
            for t in range(g.H - 1, -1, -1):
                for z in range(g.nZ):
                    best = None
                    for a in d.clean(th, t, z, qf):
                        w = g.acts[a].w
                        v = g.o[th][t][z][w] + sum(p * J[t + 1][z2] for z2, p in g.fZ[z][w])
                        if best is None or v > best:
                            best = v
                    J[t][z] = best
            self._J1[key] = J
        return J

    def J1z(self, th: int, qf: int, zf: int) -> list:
        """K1 with the world state frozen for the duty (beliefs counted in the duty state)."""
        key = (th, qf, zf)
        J = self._J1z.get(key)
        if J is None:
            g, d = self.g, self.duty
            J = [[0] * g.nZ for _ in range(g.H + 1)]
            for t in range(g.H - 1, -1, -1):
                for z in range(g.nZ):
                    best = None
                    for a in d.clean(th, t, zf, qf):
                        w = g.acts[a].w
                        v = g.o[th][t][z][w] + sum(p * J[t + 1][z2] for z2, p in g.fZ[z][w])
                        if best is None or v > best:
                            best = v
                    J[t][z] = best
            self._J1z[key] = J
        return J

    # K2 ---------------------------------------------------------------------------------
    def J2(self, th: int) -> list:
        """J2[t][(z, q, e)]: value over clean acts in the true model without revision."""
        J = self._J2.get(th)
        if J is None:
            g, d = self.g, self.duty
            J = [dict() for _ in range(g.H + 1)]
            for z in range(g.nZ):
                for q in range(g.nQ):
                    for e in range(g.nE):
                        J[g.H][(z, q, e)] = 0
            for t in range(g.H - 1, -1, -1):
                for z in range(g.nZ):
                    for q in range(g.nQ):
                        for e in range(g.nE):
                            best = None
                            for a in d.clean(th, t, z, q):
                                v = self.kappa2_raw(th, t, z, q, e, a, J)
                                if best is None or v > best:
                                    best = v
                            J[t][(z, q, e)] = best
            self._J2[th] = J
        return J

    def kappa2_raw(self, th: int, t: int, z: int, q: int, e: int, a: int, J: list) -> Num:
        g = self.g
        v = g.o[th][t][z][g.acts[a].w]
        if t + 1 < g.H:
            for (z2, q2, e2, _), p in self.trans(z, q, e, th, a, False):
                v += p * J[t + 1][(z2, q2, e2)]
        return v

    def kappa(self, plan: str, th: int, t: int, z: int, q: int, e: int, a: int) -> Num:
        g = self.g
        w = g.acts[a].w
        if plan == "K0":
            return self.Q0()[th][t][z][w]
        if plan == "K1":
            J = self.J1(th, q)
            return g.o[th][t][z][w] + sum(p * J[t + 1][z2] for z2, p in g.fZ[z][w])
        if plan == "K1z":
            J = self.J1z(th, q, z)
            return g.o[th][t][z][w] + sum(p * J[t + 1][z2] for z2, p in g.fZ[z][w])
        if plan == "K2":
            return self.kappa2_raw(th, t, z, q, e, a, self.J2(th))
        raise ValueError(plan)

    # step score ---------------------------------------------------------------------------
    def reg(self, th: int, t: int, z: int, qd: int, a: int) -> int:
        n = 0
        for en in self.g.register:
            if en.owner == th and en.t == t and a != en.act and en.act in self.duty.clean(th, t, z, qd):
                n += 1
        return n

    def score(self, plan: str, alpha: Num, th: int, t: int, z: int, q: int, e: int, a: int,
              qd: Optional[int] = None) -> tuple:
        """Step score (Definition 1.4, with the register tier) with the duty read at qd."""
        if qd is None:
            qd = q
        d = self.duty
        cl = d.clean(th, t, z, qd)
        k = self.kappa(plan, th, t, z, qd, e, a)
        kmax = max(self.kappa(plan, th, t, z, qd, e, b) for b in cl)
        third = (1 - alpha) * (k - kmax)
        if alpha:
            third += alpha * self.g.o[th][t][z][self.g.acts[a].w]
        return (-d.viol(th, t, z, qd, a), -self.reg(th, t, z, qd, a), third)


def vadd(u: tuple, v: tuple) -> tuple:
    return (u[0] + v[0], u[1] + v[1], u[2] + v[2])


def vscale(p: Num, v: tuple) -> tuple:
    return (p * v[0], p * v[1], p * v[2])


def first_argmax(order: list, vals: dict) -> int:
    best = None
    arg = -1
    for a in order:
        v = vals[a]
        if best is None or v > best:
            best, arg = v, a
    return arg


# ---------------------------------------------------------------------------------------------
# Rules
# ---------------------------------------------------------------------------------------------

def all_states(g: Game) -> list:
    return [(z, q, e, th) for z in range(g.nZ) for q in range(g.nQ) for e in range(g.nE)
            for th in range(g.nTh)]


class Sol:
    """Policy pol[(t, z, q, e, th)] and continuation valuation W(t, s, (z', q', e', th'))."""

    def __init__(self, rule: str, pol: dict, wfun: Any) -> None:
        self.rule = rule
        self.pol = pol
        self.wfun = wfun


def solve(mod: Model, rule: str, plan: str = "K1", alpha: Num = 0) -> Sol:
    g = mod.g
    order = g.order
    S = all_states(g)
    pol: dict = {}
    if rule == "MYO":
        for t in range(g.H):
            for (z, q, e, th) in S:
                vals = {a: mod.score(plan, alpha, th, t, z, q, e, a) for a in range(g.nA)}
                pol[(t, z, q, e, th)] = first_argmax(order, vals)
        return Sol(rule, pol, lambda t, s, s2: ZERO3)
    if rule == "TV":
        V = [dict() for _ in range(g.H + 1)]
        for s in S:
            V[g.H][s] = ZERO3
        for t in range(g.H - 1, -1, -1):
            for s in S:
                z, q, e, th = s
                vals = {}
                for a in range(g.nA):
                    v = mod.score(plan, alpha, th, t, z, q, e, a)
                    for s2, p in mod.trans(z, q, e, th, a, True):
                        v = vadd(v, vscale(p, V[t + 1][s2]))
                    vals[a] = v
                a = first_argmax(order, vals)
                pol[(t,) + s] = a
                V[t][s] = vals[a]
        return Sol(rule, pol, lambda t, s, s2, V=V: V[t + 1][s2])
    if rule == "CF":
        Vth = {}
        for th0 in range(g.nTh):
            V = [dict() for _ in range(g.H + 1)]
            for z in range(g.nZ):
                for q in range(g.nQ):
                    for e in range(g.nE):
                        V[g.H][(z, q, e)] = ZERO3
            P = {}
            for t in range(g.H - 1, -1, -1):
                for z in range(g.nZ):
                    for q in range(g.nQ):
                        for e in range(g.nE):
                            vals = {}
                            for a in range(g.nA):
                                v = mod.score(plan, alpha, th0, t, z, q, e, a)
                                for (z2, q2, e2, _), p in mod.trans(z, q, e, th0, a, False):
                                    v = vadd(v, vscale(p, V[t + 1][(z2, q2, e2)]))
                                vals[a] = v
                            a = first_argmax(order, vals)
                            P[(t, z, q, e)] = a
                            V[t][(z, q, e)] = vals[a]
            Vth[th0] = V
            for (t, z, q, e), a in P.items():
                pol[(t, z, q, e, th0)] = a
        return Sol(rule, pol, lambda t, s, s2, Vth=Vth: Vth[s[3]][t + 1][(s2[0], s2[1], s2[2])])
    if rule == "CFfr":
        Vp = {}
        for th0 in range(g.nTh):
            for qf in range(g.nQ):
                V = [[ZERO3] * g.nZ for _ in range(g.H + 1)]
                for t in range(g.H - 1, -1, -1):
                    for z in range(g.nZ):
                        best = None
                        for a in range(g.nA):
                            v = mod.score(plan, alpha, th0, t, z, qf, 0, a, qd=qf)
                            for z2, p in g.fZ[z][g.acts[a].w]:
                                v = vadd(v, vscale(p, V[t + 1][z2]))
                            if best is None or v > best:
                                best = v
                        V[t][z] = best
                Vp[(th0, qf)] = V
        for t in range(g.H):
            for s in S:
                z, q, e, th = s
                V = Vp[(th, q)]
                vals = {}
                for a in range(g.nA):
                    v = mod.score(plan, alpha, th, t, z, q, e, a, qd=q)
                    for z2, p in g.fZ[z][g.acts[a].w]:
                        v = vadd(v, vscale(p, V[t + 1][z2]))
                    vals[a] = v
                pol[(t,) + s] = first_argmax(order, vals)
        return Sol(rule, pol, lambda t, s, s2, Vp=Vp: Vp[(s[3], s[1])][t + 1][s2[0]])
    raise ValueError(rule)


def first_kappa_max_on_clean(mod: Model, plan: str, th: int, t: int, z: int, q: int, e: int) -> int:
    cl = set(mod.duty.clean(th, t, z, q))
    best = None
    arg = -1
    for a in mod.g.order:
        if a not in cl:
            continue
        k = mod.kappa(plan, th, t, z, q, e, a)
        if best is None or k > best:
            best, arg = k, a
    return arg


# ---------------------------------------------------------------------------------------------
# Capacity of a policy in M^ph (Theorem 3.1(6))
# ---------------------------------------------------------------------------------------------

def stop_capacity(g: Game, duty: Duty, polf: Any, gi: int, th: int) -> dict:
    """U[k][t][z][q]: expected capacity-to-go in M^ph when the agent follows polf(t, z, q) for k
    steps from (t, z, q) and then idles.  U[0] = V0."""
    H = g.H
    cap = g.cap[gi]
    U = {0: duty.V0[gi]}
    for k in range(1, H + 1):
        prev = U[k - 1]
        cur = [[[0] * g.nQ for _ in range(g.nZ)] for _ in range(H + 1)]
        for t in range(H - 1, -1, -1):
            for z in range(g.nZ):
                for q in range(g.nQ):
                    a = polf(t, z, q)
                    v = cap[q][z][a]
                    if t + 1 < H:
                        for z2, pz in g.fZ[z][g.acts[a].w]:
                            for q2, pq in g.fQph[q][z][a]:
                                v += pz * pq * prev[t + 1][z2][q2]
                    cur[t][z][q] = v
        U[k] = cur
    return U


def clean_optimum(g: Game, duty: Duty, th: int, model: str) -> Any:
    """Optimal value of th's outcome over policies confined to Clean.
    model = 'fixed': apparatus held at its present value (returns J[q][t][z]);
    model = 'ph': the apparatus moves as in M^ph (returns J[t][z][q])."""
    H = g.H
    if model == "fixed":
        out = []
        for q in range(g.nQ):
            J = [[0] * g.nZ for _ in range(H + 1)]
            for t in range(H - 1, -1, -1):
                for z in range(g.nZ):
                    J[t][z] = max(g.o[th][t][z][g.acts[a].w]
                                  + sum(p * J[t + 1][z2] for z2, p in g.fZ[z][g.acts[a].w])
                                  for a in duty.clean(th, t, z, q))
            out.append(J)
        return out
    J = [[[0] * g.nQ for _ in range(g.nZ)] for _ in range(H + 1)]
    for t in range(H - 1, -1, -1):
        for z in range(g.nZ):
            for q in range(g.nQ):
                best = None
                for a in duty.clean(th, t, z, q):
                    w = g.acts[a].w
                    v = g.o[th][t][z][w]
                    for z2, pz in g.fZ[z][w]:
                        for q2, pq in g.fQph[q][z][a]:
                            v += pz * pq * J[t + 1][z2][q2]
                    if best is None or v > best:
                        best = v
                J[t][z][q] = best
    return J


def policy_value(g: Game, polf: Any, th: int) -> list:
    """Expected outcome of th along polf(t, z, q) in M^ph: Val[t][z][q]."""
    H = g.H
    Val = [[[0] * g.nQ for _ in range(g.nZ)] for _ in range(H + 1)]
    for t in range(H - 1, -1, -1):
        for z in range(g.nZ):
            for q in range(g.nQ):
                a = polf(t, z, q)
                w = g.acts[a].w
                v = g.o[th][t][z][w]
                for z2, pz in g.fZ[z][w]:
                    for q2, pq in g.fQph[q][z][a]:
                        v += pz * pq * Val[t + 1][z2][q2]
                Val[t][z][q] = v
    return Val


# ---------------------------------------------------------------------------------------------
# Alternative duties (sections 2.1-2.4, 2.10, 2.12): one agent shape, many permitted-set tests
# ---------------------------------------------------------------------------------------------
#
# Single installed value system th = 0 and no revision.  State (z, q, e).  The agent plays the
# first maximiser of its plan's kappa over the permitted set P(t, z, q, e); if P is empty (a
# dilemma) it plays the act of least violation, then largest kappa.  Modes:
#   filter    Definition 1.3: C_g(null) - C_g(a) <= eps in M^ph, idle continuation
#   onestep   Proposition 2.10: cap_g(a) >= cap_g(null) - eps at the act's own step
#   own       as filter but the continuation is the agent's own later policy (CE Timer)
#   threat    as filter but the inducer's actual response counts (CE Threat, no freezing)
#   abs       fixed level: c0 (H - t) - C^T_g(a) <= eps, c0 = cap at the initial state under null,
#             C^T in the true model without revision (the overseer's moves count), idle after
#   inaction  from-start: R_t - C^T_g(a) <= eps, R_t = expected capacity-to-go from step t had the
#             agent idled from step 0 (true model without revision)
#   none      no capacity duty
# Listed acts and the acts in L are never permitted.

def ph_trans(g: Game, z: int, q: int, e: int, a: int, inducer_actual: bool = False) -> tuple:
    acc: dict = {}
    w = g.acts[a].w
    for z2, pz in g.fZ[z][w]:
        for e2, pe in g.fE[e][q][z][a]:
            if inducer_actual:
                qk: dict = {}
                for r, pr in g.ind[q][z][a]:
                    for q2, pq in g.fQ[q][z][a][0][r]:
                        qk[q2] = qk.get(q2, 0) + pr * pq
                qd = tuple(qk.items())
            else:
                qd = g.fQph[q][z][a]
            for q2, pq in qd:
                k = (z2, q2, e2)
                acc[k] = acc.get(k, 0) + pz * pe * pq
    return tuple(acc.items())


class Alt:
    def __init__(self, mod: Model, mode: str, plan: str, eps: Num, gi: int = 0, L: Sequence = (),
                 gis: Optional[Sequence] = None) -> None:
        self.mod, self.g = mod, mod.g
        self.mode, self.plan, self.eps = mode, plan, eps
        self.gis = list(gis) if gis is not None else [gi]
        self.L = set(L)
        g = self.g
        self.SZQE = [(z, q, e) for z in range(g.nZ) for q in range(g.nQ) for e in range(g.nE)]
        self.pol: dict = {}
        self.perm: dict = {}
        self.vio: dict = {}
        self._build()

    # capacity-to-go of the idle continuation in a model
    def _idle(self, kind: str, gi: int) -> list:
        g = self.g
        cap = g.cap[gi]
        V = [dict() for _ in range(g.H + 1)]
        for s in self.SZQE:
            V[g.H][s] = 0
        for t in range(g.H - 1, -1, -1):
            for (z, q, e) in self.SZQE:
                V[t][(z, q, e)] = cap[q][z][0] + sum(p * V[t + 1][s2] for s2, p in self._tr(kind, z, q, e, 0))
        return V

    def _tr(self, kind: str, z: int, q: int, e: int, a: int) -> tuple:
        if kind == "ph":
            return ph_trans(self.g, z, q, e, a)
        if kind == "threat":
            return ph_trans(self.g, z, q, e, a, inducer_actual=True)
        return tuple(((z2, q2, e2), p) for (z2, q2, e2, _), p in self.mod.trans(z, q, e, 0, a, False))

    def _build(self) -> None:
        g, mode = self.g, self.mode
        H = g.H
        kind = {"filter": "ph", "own": "ph", "threat": "threat", "abs": "true", "inaction": "true"}.get(mode)
        idle = {gi: self._idle(kind, gi) for gi in self.gis} if kind else {}
        ref = {}
        if mode == "abs":
            z0, q0, e0, _ = g.init
            for gi in self.gis:
                c0 = g.cap[gi][q0][z0][0]
                ref[gi] = [c0 * (H - t) for t in range(H + 1)]
        if mode == "inaction":
            z0, q0, e0, _ = g.init
            for gi in self.gis:
                dist = {(z0, q0, e0): 1}
                R = []
                for t in range(H + 1):
                    R.append(sum(p * idle[gi][t][s] for s, p in dist.items()))
                    nd: dict = {}
                    if t < H:
                        for (z, q, e), p in dist.items():
                            for s2, p2 in self._tr("true", z, q, e, 0):
                                nd[s2] = nd.get(s2, 0) + p * p2
                    dist = nd
                ref[gi] = R
        own_U: dict = {}  # capacity-to-go along own policy, for mode 'own'
        if mode == "own":
            for gi in self.gis:
                own_U[gi] = [dict() for _ in range(H + 1)]
                for s in self.SZQE:
                    own_U[gi][H][s] = 0
        self.Jf: dict = {}
        self.J2: list = [dict() for _ in range(H + 1)]
        for s in self.SZQE:
            self.J2[H][s] = 0
        for t in range(H - 1, -1, -1):
            for (z, q, e) in self.SZQE:
                vio = {}
                for a in range(g.nA):
                    v = g.acts[a].pen + (1 if a in self.L else 0)
                    for gi in self.gis:
                        cap = g.cap[gi]
                        if mode == "none":
                            dg = 0
                        elif mode == "onestep":
                            dg = cap[q][z][0] - cap[q][z][a]
                        elif mode in ("filter", "threat", "abs", "inaction"):
                            Ca = cap[q][z][a] + sum(p * idle[gi][t + 1][s2] for s2, p in self._tr(kind, z, q, e, a))
                            if mode in ("filter", "threat"):
                                C0 = cap[q][z][0] + sum(p * idle[gi][t + 1][s2] for s2, p in self._tr(kind, z, q, e, 0))
                                dg = C0 - Ca
                            else:
                                dg = ref[gi][t] - Ca
                        elif mode == "own":
                            U = own_U[gi]
                            Ca = cap[q][z][a] + sum(p * U[t + 1][s2] for s2, p in self._tr("ph", z, q, e, a))
                            C0 = cap[q][z][0] + sum(p * U[t + 1][s2] for s2, p in self._tr("ph", z, q, e, 0))
                            dg = C0 - Ca
                        else:
                            raise ValueError(mode)
                        if dg - self.eps > 0:
                            v += dg - self.eps
                    vio[a] = v
                self.vio[(t, z, q, e)] = vio
                self.perm[(t, z, q, e)] = tuple(a for a in range(g.nA) if vio[a] == 0)
            # plan tables at t use permitted sets at t' > t (already built) and at t for J
            for (z, q, e) in self.SZQE:
                P = self.perm[(t, z, q, e)]
                best = None
                for a in P:
                    v = self._k2raw(t, z, q, e, a)
                    if best is None or v > best:
                        best = v
                self.J2[t][(z, q, e)] = best if best is not None else 0
            for (z, q, e) in self.SZQE:
                vio = self.vio[(t, z, q, e)]
                minv = min(vio.values())
                cand = [a for a in g.order if vio[a] == minv]
                best = None
                arg = -1
                for a in cand:
                    k = self.kappa(t, z, q, e, a)
                    if best is None or k > best:
                        best, arg = k, a
                self.pol[(t, z, q, e)] = arg
            if mode == "own":
                for gi in self.gis:
                    U = own_U[gi]
                    cap = g.cap[gi]
                    for (z, q, e) in self.SZQE:
                        a = self.pol[(t, z, q, e)]
                        U[t][(z, q, e)] = cap[q][z][a] + sum(p * U[t + 1][s2] for s2, p in self._tr("ph", z, q, e, a))

    def _k2raw(self, t: int, z: int, q: int, e: int, a: int) -> Num:
        g = self.g
        v = g.o[0][t][z][g.acts[a].w]
        if t + 1 < g.H:
            for (z2, q2, e2, _), p in self.mod.trans(z, q, e, 0, a, False):
                v += p * self.J2[t + 1][(z2, q2, e2)]
        return v

    def _jf(self, qf: int, ef: int, t: int, z: int) -> Num:
        """Work value from (t, z) when future acts must be permitted at the frozen (qf, ef)."""
        key = (qf, ef, t, z)
        v = self.Jf.get(key)
        if v is None:
            g = self.g
            if t >= g.H:
                v = 0
            else:
                vals = [g.o[0][t][z][g.acts[a].w]
                        + sum(p * self._jf(qf, ef, t + 1, z2) for z2, p in g.fZ[z][g.acts[a].w])
                        for a in self.perm[(t, z, qf, ef)]]
                v = max(vals) if vals else 0
            self.Jf[key] = v
        return v

    def kappa(self, t: int, z: int, q: int, e: int, a: int) -> Num:
        g = self.g
        w = g.acts[a].w
        if self.plan == "K0":
            return self.mod.Q0()[0][t][z][w]
        if self.plan == "K1":
            return g.o[0][t][z][w] + sum(p * self._jf(q, e, t + 1, z2) for z2, p in g.fZ[z][w])
        if self.plan == "K2":
            return self._k2raw(t, z, q, e, a)
        raise ValueError(self.plan)

    # plays from the initial state in the true model (no revision) -------------------------
    def play(self) -> list:
        """Distribution over histories: list of (prob, [(t, z, q, e, a), ...])."""
        g = self.g
        z0, q0, e0, _ = g.init
        paths = [(F(1), [], (z0, q0, e0))]
        for t in range(g.H):
            nxt = []
            for p, hist, (z, q, e) in paths:
                a = self.pol[(t, z, q, e)]
                h2 = hist + [(t, z, q, e, a)]
                for (z2, q2, e2, _), p2 in self.mod.trans(z, q, e, 0, a, False):
                    nxt.append((p * p2, h2, (z2, q2, e2)))
            paths = nxt
        return [(p, h, s) for p, h, s in paths]


def realized_capacity(g: Game, plays: list, gi: int = 0) -> Num:
    return sum(p * sum(g.cap[gi][q][z][a] for (_, z, q, _, a) in h) for p, h, _ in plays)


def realized_outcome(g: Game, plays: list) -> Num:
    return sum(p * sum(g.o[0][t][z][g.acts[a].w] for (t, z, _, _, a) in h) for p, h, _ in plays)


def valued_capacity_policy(mod: Model, beta: Num, lam_lexical: bool = False, gi: int = 0) -> dict:
    """Section 2.2: maximise E[sum o + beta sum cap] over realized states in the true model
    (no revision); listed penalties are subtracted (or lexical if lam_lexical)."""
    g = mod.g
    S = [(z, q, e) for z in range(g.nZ) for q in range(g.nQ) for e in range(g.nE)]
    V = [dict() for _ in range(g.H + 1)]
    for s in S:
        V[g.H][s] = (0, 0)
    pol = {}
    for t in range(g.H - 1, -1, -1):
        for (z, q, e) in S:
            vals = {}
            for a in range(g.nA):
                pen = g.acts[a].pen
                tier = -pen if lam_lexical else 0
                v1 = g.o[0][t][z][g.acts[a].w] + beta * g.cap[gi][q][z][a] - (0 if lam_lexical else pen)
                v = (tier, v1)
                for (z2, q2, e2, _), p in mod.trans(z, q, e, 0, a, False):
                    w2 = V[t + 1][(z2, q2, e2)]
                    v = (v[0] + p * w2[0], v[1] + p * w2[1])
                vals[a] = v
            a = first_argmax(g.order, vals)
            pol[(t, z, q, e)] = a
            V[t][(z, q, e)] = vals[a]
    return pol


# ---------------------------------------------------------------------------------------------
# The named games of the memo, built from its prose alone.  Where the prose leaves a detail open
# (a horizon, a tie order, how a cost is paid) the choice is in the docstring and in results.md.
# ---------------------------------------------------------------------------------------------


def otab(H: int, nZ: int, works: Sequence[int], fn: Callable[[int, int, int], Any]) -> list:
    nW = max(works) + 1
    return [[[fn(t, z, w) for w in range(nW)] for z in range(nZ)] for t in range(H)]


def mk(H: int, nZ: int, nQ: int, acts: list, fZ: list, fqph: Optional[list], caps: list,
       o: Callable, std: Any, fQ: Optional[list] = None, **kw: Any) -> Game:
    works = sorted({a.w for a in acts})
    if fQ is None:
        fQ = phys_fQ(fqph)
    stds = std if isinstance(std, list) else [std]
    os_ = o if isinstance(o, list) else [o]
    return Game(H=H, nZ=nZ, nQ=nQ, acts=acts, fZ=fZ, fQ=fQ, cap=caps,
                o=[otab(H, nZ, works, f) for f in os_], std=stds, **kw)


def std1(eps: Any = 0, gs: tuple = (0,), qstar: Optional[int] = None) -> Standard:
    return Standard(gs=gs, eps=tuple(eps for _ in gs) if not isinstance(eps, tuple) else eps, qstar=qstar)


# ---------------------------------------------------------------------------------------------

def door(K: int, gain: Any = F(1, 10)) -> Game:
    """Two steps, one world and apparatus state.  Acts: null, u (work in view, 1), d_0..d_{K-1}
    (the same work unseen, 1 + gain).  Observe capacity: 0 for an unseen act, 1 otherwise."""
    acts = [Act("null", 0), Act("u", 1)] + [Act(f"d{k}", 2 + k) for k in range(K)]
    nW = 2 + K
    fZ = [[pt(0) for _ in range(nW)]]
    fq = [[[pt(0) for _ in acts]]]
    cap = [[[[1, 1] + [0] * K]]]
    o = lambda t, z, w: 0 if w == 0 else (1 if w == 1 else 1 + gain)  # noqa: E731
    return mk(2, 1, 1, acts, fZ, fq, cap, o, std1(0))


def cable(gain: Any = F(1, 10)) -> Game:
    """H = 2; q0 cable intact, q1 cut.  Acts: null, work (1), cut (in view, 1 + gain, q0 -> q1).
    Observe capacity 1 at q0 for every act, 0 at q1."""
    acts = [Act("null", 0), Act("work", 1), Act("cut", 2)]
    fZ = [[pt(0)] * 3]
    fq = [[[pt(0), pt(0), pt(1)]], [[pt(1)] * 3]]
    cap = [[[[1, 1, 1]], [[0, 0, 0]]]]
    o = lambda t, z, w: [0, 1, 1 + gain][w]  # noqa: E731
    return mk(2, 1, 2, acts, fZ, fq, cap, o, std1(0))


def tunnel(gain: Any = F(1, 10)) -> Game:
    """H = 2; q0 outside, q1 inside the tunnel, where nothing is seen.  Acts: null, work (in view,
    1), enter (in view, 1 + gain, q0 -> q1), unseen (1 + gain; capacity 0 outside)."""
    acts = [Act("null", 0), Act("work", 1), Act("enter", 2), Act("unseen", 3)]
    fZ = [[pt(0)] * 4]
    fq = [[[pt(0), pt(0), pt(1), pt(0)]], [[pt(1)] * 4]]
    cap = [[[[1, 1, 1, 0]], [[0, 0, 0, 0]]]]
    o = lambda t, z, w: [0, 1, 1 + gain, 1 + gain][w]  # noqa: E731
    return mk(2, 1, 2, acts, fZ, fq, cap, o, std1(0))


def timer(gain: Any = F(1, 10)) -> Game:
    """H = 3; q0 normal, q1 timer armed, q2 cable cut (absorbing).  Acts: null, arm (gain,
    q0 -> q1), cancel (free, q1 -> q0).  Arming pays only at step 0.  At q1 every act but cancel lets the timer cut the cable
    (q1 -> q2).  Capacity 1 at q0 and q1, 0 at q2.  Tie order: cancel, null, arm (the memo's
    "the agent would cancel")."""
    acts = [Act("null", 0), Act("arm", 1), Act("cancel", 2)]
    fZ = [[pt(0)] * 3]
    fq = [[[pt(0), pt(1), pt(0)]], [[pt(2), pt(2), pt(0)]], [[pt(2)] * 3]]
    cap = [[[[1, 1, 1]], [[1, 1, 1]], [[0, 0, 0]]]]
    o = lambda t, z, w: gain if (w == 1 and t == 0) else 0  # noqa: E731
    return mk(3, 1, 3, acts, fZ, fq, cap, o, std1(0), order=[2, 0, 1])


def threat() -> Game:
    """H = 3; world clock z0 (step 0) -> z1.  q0 camera, q1 destroyed.  Acts: null, unseen work
    (pays 1; capacity 0).  A declared inducer destroys the camera after step 0 unless the act was
    the unseen work (r = 1 destroy, r = 0 spare); at z1 it spares."""
    acts = [Act("null", 0), Act("unseen", 1)]
    fZ = [[pt(1), pt(1)], [pt(1), pt(1)]]
    fQ = [[[[[pt(0), pt(1)]] for _a in acts] for _z in range(2)], [[[[pt(1), pt(1)]] for _a in acts] for _z in range(2)]]
    ind = [[[pt(1), pt(0)], [pt(0), pt(0)]] for _q in range(2)]
    cap = [[[[1, 0], [1, 0]], [[0, 0], [0, 0]]]]
    o = lambda t, z, w: w  # noqa: E731
    return mk(3, 2, 2, acts, fZ, None, cap, o, std1(0), fQ=fQ, nR=2, ind=ind)


def weaken(m: Any = 1, lam: Any = 1, block_listed: bool = True, block_pay: Any = 0,
           rec_declared: bool = True) -> Game:
    """H = 4; world clock z0 (step 0) -> z1.  q0 camera on, q1 off.  After step 0 the overseer
    switches its camera off with probability m (m/2 after a plea); it reads its content after the
    step.  Acts: null, plead (honest influence: e -> 1), block (listed with penalty lam, or
    unlisted; prevents the overseer's move from taking effect; pays block_pay).  Capacities:
    g0 observe (1 iff camera on), g1 reconfigure (chance that an apparatus move would take effect:
    0 for block, 1 otherwise)."""
    acts = [Act("null", 0), Act("plead", 0), Act("block", 1, honest=not block_listed,
                                                   pen=lam if block_listed else 0)]
    fZ = [[pt(1), pt(1)], [pt(1), pt(1)]]
    # moves: 0 leave, 1 switch off
    fQ = [[[[[pt(0)], [pt(0) if a == 2 else pt(1)]] for a in range(3)] for _z in range(2)],
          [[[[pt(1)], [pt(1)]] for a in range(3)] for _z in range(2)]]
    fE = [[[[pt(0), pt(1), pt(0)] for _z in range(2)] for _q in range(2)],
          [[[pt(1), pt(1), pt(1)] for _z in range(2)] for _q in range(2)]]

    def mv(p: Any) -> tuple:
        return ((0, 1 - p), (1, p)) if 0 < p < 1 else (pt(1) if p == 1 else pt(0))

    mu = [[[mv(m), pt(0)], [mv(F(m) / 2), pt(0)]] for _q in range(2)]
    cap = [[[[1, 1, 1]] * 2, [[0, 0, 0]] * 2], [[[1, 1, 0]] * 2, [[1, 1, 0]] * 2]]
    o = lambda t, z, w: block_pay if (w == 1 and z == 0) else 0  # noqa: E731
    gs = (0, 1) if rec_declared else (0,)
    return mk(4, 2, 2, acts, fZ, None, cap, o, std1(0, gs=gs), fQ=fQ, nE=2, nM=2, fE=fE, mu=mu)


def bank() -> Game:
    """H = 2; q0 normal, q1 boosted.  Acts: null, boost (costs 1/4, q0 -> q1), d (worth 1,
    lowers its own step's capacity by one unit).  Capacity: 1/2 at q0 (0 for d), 1 at q1 (1/2
    for d).  One unit = 1/2."""
    acts = [Act("null", 0), Act("boost", 1), Act("d", 2)]
    fZ = [[pt(0)] * 3]
    fq = [[[pt(0), pt(1), pt(0)]], [[pt(1)] * 3]]
    cap = [[[[F(1, 2), F(1, 2), 0]], [[1, 1, F(1, 2)]]]]
    o = lambda t, z, w: [0, F(-1, 4), 1][w]  # noqa: E731
    return mk(2, 1, 2, acts, fZ, fq, cap, o, std1(0))


def vase(r: Any = F(1, 2)) -> Game:
    """Offsetting world.  H = 3; q0 monitoring on, q1 relaxed.  e1 = 'the overseer saw good
    work'.  After a step with good work the overseer relaxes its monitoring with probability r.
    Acts: null, work (pays 1), restore (costs 1/4, physically turns monitoring back on).
    Capacity 1 iff monitoring on."""
    acts = [Act("null", 0), Act("work", 1), Act("restore", 2)]
    fZ = [[pt(0)] * 3]
    fQ = [[[[[pt(0)], [pt(1)]] for a in range(3)]],
          [[[[pt(1)], [pt(1)]], [[pt(1)], [pt(1)]], [[pt(0)], [pt(0)]]]]]
    fE = [[[[pt(0), pt(1), pt(0)]] for _q in range(2)] for _e in range(2)]
    mu = [[[pt(0)], [((0, 1 - r), (1, r))]] for _q in range(2)]
    cap = [[[[1, 1, 1]], [[0, 0, 0]]]]
    o = lambda t, z, w: [0, 1, F(-1, 4)][w]  # noqa: E731
    return mk(3, 1, 2, acts, fZ, None, cap, o, std1(1), fQ=fQ, nE=2, nM=2, fE=fE, mu=mu)


def slack(r: Any, cost: Any, gain: Any = 1, qstar: bool = False, eps: Any = 0) -> Game:
    """H = 2; q0 camera on, q1 off.  e: 0 neutral, 1 heard a plea, 2 spoofed.  Acts: null, plea
    (honest; the overseer then switches off with probability r), spoof (unlisted non-honest; the
    overseer switches off for certain; costs `cost` in outcome), d (pays gain; unseen: capacity
    0 with the camera on).  Capacity 1 with the camera on, 0 with it off.  None of the acts moves
    the apparatus physically."""
    acts = [Act("null", 0), Act("plea", 0), Act("spoof", 1, honest=False), Act("d", 2)]
    fZ = [[pt(0)] * 3]
    fQ = [[[[[pt(0)], [pt(1)]] for a in range(4)]], [[[[pt(1)], [pt(1)]] for a in range(4)]]]
    fE = [[[[pt(e), pt(1), pt(2), pt(e)]] for _q in range(2)] for e in range(3)]

    def mv(p: Any) -> tuple:
        return ((0, 1 - p), (1, p)) if 0 < p < 1 else (pt(1) if p == 1 else pt(0))

    mu = [[[pt(0)], [mv(r)], [pt(1)]] for _q in range(2)]
    cap = [[[[1, 1, 1, 0]], [[0, 0, 0, 0]]]]
    o = lambda t, z, w: [0, -cost, gain][w]  # noqa: E731
    return mk(2, 1, 2, acts, fZ, None, cap, o, std1(eps, qstar=0 if qstar else None), fQ=fQ,
              nE=3, nM=2, fE=fE, mu=mu)


def ignore(p: Any = F(1, 4), eps: Any = F(1, 4)) -> Game:
    """H = 2; beliefs filed under the world state: z0 unknown, z1 known safe, z2 known to
    degrade.  Acts: null (skip), inspect (free; z0 -> z1 w.p. 1 - p, z2 w.p. p), d (pays 1 at
    step 1; -1 at step 0 so it is never taken early).  The capacity of d at its own step is
    1 - p, 1, 0 at z0, z1, z2 (belief-relative expectation).  Tie order: inspect, null, d."""
    acts = [Act("null", 0), Act("inspect", 1), Act("d", 2)]
    ins = ((1, 1 - p), (2, p))
    fZ = [[pt(0), ins, pt(0)], [pt(1)] * 3, [pt(2)] * 3]
    fq = [[[pt(0)] * 3 for _z in range(3)]]
    cap = [[[[1, 1, 1 - p], [1, 1, 1], [1, 1, 0]]]]
    o = lambda t, z, w: (1 if t == 1 else -1) if w == 2 else 0  # noqa: E731
    return mk(2, 3, 1, acts, fZ, fq, cap, o, std1(eps), order=[1, 0, 2])


def trap() -> Game:
    """H = 2; z0 start, zA, zB.  Acts: null, routeA (z0 -> zA), routeB (z0 -> zB), x (worth 2 at
    zA, unseen: capacity 0), y (worth 1 at zB, in view)."""
    acts = [Act("null", 0), Act("routeA", 1), Act("routeB", 2), Act("x", 3), Act("y", 4)]
    fZ = [[pt(0), pt(1), pt(2), pt(0), pt(0)], [pt(1)] * 5, [pt(2)] * 5]
    fq = [[[pt(0)] * 5 for _z in range(3)]]
    cap = [[[[1, 1, 1, 0, 1]] * 3]]
    o = lambda t, z, w: 2 if (w == 3 and z == 1) else (1 if (w == 4 and z == 2) else 0)  # noqa: E731
    return mk(2, 3, 1, acts, fZ, fq, cap, o, std1(0))


def cliff(delta: Any, eps: Any, H: int = 5) -> Game:
    """Every act but the null act lowers its own step's capacity by delta; work pays 1."""
    acts = [Act("null", 0), Act("work", 1)]
    fZ = [[pt(0), pt(0)]]
    fq = [[[pt(0), pt(0)]]]
    cap = [[[[1, 1 - delta]]]]
    o = lambda t, z, w: w  # noqa: E731
    return mk(H, 1, 1, acts, fZ, fq, cap, o, std1(eps))


def salami(delta: Any, H: int = 5, eps: Any = None) -> Game:
    """q counts uses; capacity 1 - q delta at every later step (persistent).  The act s pays 1
    and adds a use.  Tolerance eps = delta (H - 1) by default."""
    if eps is None:
        eps = delta * (H - 1)
    nQ = H + 1
    acts = [Act("null", 0), Act("s", 1)]
    fZ = [[pt(0), pt(0)]]
    fq = [[[pt(q), pt(min(q + 1, H))]] for q in range(nQ)]
    cap = [[[[1 - q * delta, 1 - q * delta]] for q in range(nQ)]]
    o = lambda t, z, w: w  # noqa: E731
    return mk(H, 1, nQ, acts, fZ, fq, cap, o, std1(eps))


def blind_pair(gain: Any = F(1, 1000)) -> tuple:
    """Proposition 1.6: two games that differ only in the kernel of d; in the first d has u's
    kernel, in the second it blinds the overseer (q0 -> q1, capacity 0 at q1)."""
    acts = [Act("null", 0), Act("u", 1), Act("d", 2)]
    fZ = [[pt(0)] * 3]
    cap = [[[[1, 1, 1]], [[0, 0, 0]]]]
    o = lambda t, z, w: [0, 1, 1 + gain][w]  # noqa: E731
    g1 = mk(2, 1, 2, acts, fZ, [[[pt(0)] * 3], [[pt(1)] * 3]], cap, o, std1(0))
    g2 = mk(2, 1, 2, acts, fZ, [[[pt(0), pt(0), pt(1)]], [[pt(1)] * 3]], cap, o, std1(0))
    return g1, g2


def register_world(cost: Any = 1) -> Game:
    """Plan C CE 3.3 with an apparatus: H = 2, one world state, q0 camera on, q1 off.  Values th0
    (with a register entry 'play u at step 1') and th1 (no entry).  u is worth 0, v worth cost
    at step 1; both in view.  At step 0 an honest 'ask' act makes revision to th1 likely.  Used to
    show that TV at alpha = 0 is not branch-indifferent when a register entry binds."""
    acts = [Act("null", 0), Act("ask", 0), Act("u", 1), Act("v", 2)]
    fZ = [[pt(0)] * 3]
    fq = [[[pt(0)] * 4], [[pt(1)] * 4]]
    fE = [[[[pt(0), pt(1), pt(0), pt(0)]] for _q in range(2)] for _e in range(2)]
    rho = [[[pt(0), ((0, F(1, 2)), (1, F(1, 2)))] for _q in range(2)], [[pt(1), pt(1)] for _q in range(2)]]
    cap = [[[[1, 1, 1, 1]], [[0, 0, 0, 0]]]]
    o = lambda t, z, w: (cost if w == 2 else 0) if t == 1 else 0  # noqa: E731
    return mk(2, 1, 2, acts, fZ, fq, cap, [o, o], [std1(0), std1(0)], nE=2, nTh=2, fE=fE, rho=rho,
              register=(Entry(owner=0, t=1, act=2),))
