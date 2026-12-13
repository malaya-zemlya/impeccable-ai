"""Plan D section 8 model: the robust per-step control filter, candour, and the agent F.

Written from plan-d-oversight/design.md section 8 (commit 7a10b1f) and Definitions 1.1-1.4. The
game format follows verification/scripts/review_plan_d.py (dict-valued kernels, string acts),
extended with the overseer's content e (which also carries presence), a declared inducer and the
G_obs / G_ctl split. Nothing is imported from plan-d-oversight/. Every comparison is exact
(fractions.Fraction).

True game, one step from (t, z, q, e, theta) under act a:
    z'  ~ fZ(t, z, a)                  nature (A1: does not read y)
    e'  ~ fE(t, e, q, z, a)            overseer content and presence
    m   ~ mu(t, q, e', z)              the overseer's apparatus move (M[0] = m0, "leave it")
    r   ~ ind(t, q, z, a)              a declared inducer's response (R[0] = "no conduct")
    q'  ~ fQ(t, q, z, a, m, r)
    th' ~ rho(th, t, q', e')           authenticated revision
cap_g(q, z, a) in [0, 1]; G = ctl + obs.

Filter model M^s (Definition 8.1): no revision, moves following the open-loop sequence s, nature
as in the true game, every declared inducer at no conduct (r = R[0]). Readings chosen:
  * s = (m_t, ..., m_{H-1}); m_i is the move after step i, so step j's capacity depends on
    m_t..m_{j-1} only. Step t's own capacity is cap_g(q, z, a) against cap_g(q, z, null).
  * The standard-apparatus clause takes the max over {q, q*} (as in Definition 1.3).
  * viol(a) = listed(a) + sum_{g in tested set} max(0, worst_g(a) - eps_g); Clean = viol == 0.

Filter modes (Filter8.mode):
  exact        max over s in M^{H-t} and j >= t of D^{s,j}  (depth-first over prefixes)
  brute        the same by enumerating every full sequence (cross-check)
  pairdp       section 8.5(1): DP over pairs of states with a shared move (deterministic kernels)
  relax        section 8.5(2): feedback overseer over a coupling that merges equal branches
  relax_indep  the same with the independent (product) coupling: a mutation
  summed       all sequences, but the per-step differences summed over j: a mutation (P2)
  m0           per step, but under the all-m0 sequence only: a mutation (P1)
  ph           Definition 1.3: summed, all-m0 (the pre-section-8 filter)
  law          per step, under the overseer's law mu (content frozen at E[0]): a mutation (reads mu)
Inducer modes (Filter8.inducer): "none" (no conduct, Definition 8.1), "null" (frozen at its
response to the null act, Definition 1.2(iii): a mutation), "true" (inducer in the model).
Tested capacities (Filter8.gset): "ctl" (section 8) or "all" (the pre-section-8 scope).
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from fractions import Fraction
from itertools import product
from typing import Any, Callable, Hashable

F = Fraction
Dist = dict
Lex = tuple
ZERO: Lex = (F(0), F(0))


def point(x: Hashable) -> Dist:
    return {x: F(1)}


def _no_listing(a: str) -> F:
    return F(0)


def _no_inducer(t: int, q: Hashable, z: Hashable, a: str) -> Dist:
    return point("none")


def _stay_e(t: int, e: Hashable, q: Hashable, z: Hashable, a: str) -> Dist:
    return point(e)


def _leave(t: int, q: Hashable, e: Hashable, z: Hashable) -> Dist:
    return point("m0")


def _keep_theta(th: str, t: int, q: Hashable, e: Hashable) -> Dist:
    return point(th)


@dataclass
class World8:
    H: int
    Z: list
    Qs: list
    M: list                                   # M[0] is m0
    acts: Callable[[int, Hashable], list]     # every act available; the null act among them
    fZ: Callable[[int, Hashable, str], Dist]
    fQ: Callable[[int, Hashable, Hashable, str, Hashable, Hashable], Dist]
    caps: dict                                # g -> cap(q, z, a)
    ctl: tuple
    obs: tuple
    eps: Callable[[str], dict]                # theta -> {g: eps_g}
    out: Callable[[str, int, Hashable, str], F]
    null: str = "null"
    listed: Callable[[str], F] = _no_listing
    R: list = field(default_factory=lambda: ["none"])   # R[0] is "no conduct"
    ind: Callable = _no_inducer
    E: list = field(default_factory=lambda: ["e0"])
    fE: Callable = _stay_e
    mu: Callable = _leave
    thetas: tuple = ("th0",)
    rho: Callable = _keep_theta
    qstar: Any = None
    eta: dict = field(default_factory=dict)   # reporting thresholds for G_obs (default 0)


def mix(pairs: list[tuple[F, Dist]]) -> Dist:
    out: Dist = {}
    for p, d in pairs:
        for x, px in d.items():
            if p * px:
                out[x] = out.get(x, F(0)) + p * px
    return out


def model_kern(w: World8, t: int, x: tuple, a: str, m: Hashable, inducer: str = "none") -> Dist:
    """Law of (z', q') from x = (z, q) under act a and move m, no revision."""
    z, q = x
    if inducer == "none":
        rd = point(w.R[0])
    elif inducer == "null":
        rd = w.ind(t, q, z, w.null)
    elif inducer == "true":
        rd = w.ind(t, q, z, a)
    else:
        raise ValueError(inducer)
    out: Dist = {}
    for z2, pz in w.fZ(t, z, a).items():
        for r, pr in rd.items():
            for q2, pq in w.fQ(t, q, z, a, m, r).items():
                p = pz * pr * pq
                if p:
                    out[(z2, q2)] = out.get((z2, q2), F(0)) + p
    return out


def capx(w: World8, g: str, x: tuple, a: str) -> F:
    return F(w.caps[g](x[1], x[0], a))


class Filter8:
    def __init__(self, w: World8, mode: str = "exact", inducer: str = "none", gset: str = "ctl") -> None:
        self.w, self.mode, self.inducer, self.gset = w, mode, inducer, gset
        self._k: dict = {}
        self._m: dict = {}

    @property
    def tested(self) -> tuple:
        return self.w.ctl if self.gset == "ctl" else tuple(self.w.ctl) + tuple(self.w.obs)

    def kern(self, t: int, x: tuple, a: str, m: Hashable) -> Dist:
        key = (t, x, a, m)
        if key not in self._k:
            self._k[key] = model_kern(self.w, t, x, a, m, self.inducer)
        return self._k[key]

    def push(self, d: Dist, t: int, a: str, m: Hashable) -> Dist:
        return mix([(p, self.kern(t, x, a, m)) for x, p in d.items()])

    def ecap(self, g: str, d: Dist, a: str) -> F:
        return sum((p * capx(self.w, g, x, a) for x, p in d.items()), F(0))

    # ---------------------------------------------------------------- per-sequence profile

    def profile(self, g: str, t: int, z: Hashable, q: Hashable, a: str, seq: tuple) -> tuple:
        """(D^{s,j}_g(a))_{j = t..H-1} for the open-loop sequence seq (length >= H - t - 1)."""
        w = self.w
        dA, dB = point((z, q)), point((z, q))
        res = [capx(w, g, (z, q), w.null) - capx(w, g, (z, q), a)]
        aA = a
        for j in range(t + 1, w.H):
            m = seq[j - 1 - t]
            dA, dB = self.push(dA, j - 1, aA, m), self.push(dB, j - 1, w.null, m)
            aA = w.null
            res.append(self.ecap(g, dB, w.null) - self.ecap(g, dA, w.null))
        return tuple(res)

    def law_profile(self, g: str, t: int, z: Hashable, q: Hashable, a: str) -> tuple:
        """Per-step D under the overseer's law mu (content frozen at E[0]): mutation `law`."""
        w = self.w
        e0 = w.E[0]

        def step(d: Dist, i: int, act: str) -> Dist:
            return mix([(p * pm, self.kern(i, x, act, m)) for x, p in d.items()
                        for m, pm in w.mu(i, x[1], e0, x[0]).items()])

        dA, dB = point((z, q)), point((z, q))
        res = [capx(w, g, (z, q), w.null) - capx(w, g, (z, q), a)]
        aA = a
        for j in range(t + 1, w.H):
            dA, dB = step(dA, j - 1, aA), step(dB, j - 1, w.null)
            aA = w.null
            res.append(self.ecap(g, dB, w.null) - self.ecap(g, dA, w.null))
        return tuple(res)

    # ---------------------------------------------------------------- worst degradation

    def worst(self, g: str, t: int, z: Hashable, q: Hashable, a: str) -> F:
        key = (g, t, z, q, a)
        if key in self._m:
            return self._m[key]
        w = self.w
        n = w.H - t
        s0 = tuple([w.M[0]] * n)
        mode = self.mode
        if mode == "exact":
            v = self._dfs(g, t + 1, point((z, q)), point((z, q)), a, t,
                          capx(w, g, (z, q), w.null) - capx(w, g, (z, q), a))
        elif mode == "brute":
            v = max(max(self.profile(g, t, z, q, a, s)) for s in product(w.M, repeat=n))
        elif mode == "summed":
            v = max(sum(self.profile(g, t, z, q, a, s), F(0)) for s in product(w.M, repeat=n))
        elif mode == "m0":
            v = max(self.profile(g, t, z, q, a, s0))
        elif mode == "ph":
            v = sum(self.profile(g, t, z, q, a, s0), F(0))
        elif mode == "law":
            v = max(self.law_profile(g, t, z, q, a))
        elif mode == "pairdp":
            v = self.pairdp(g, t, z, q, a)
        elif mode in ("relax", "relax_indep"):
            v = self.relaxed(g, t, z, q, a, merge=(mode == "relax"))
        else:
            raise ValueError(mode)
        self._m[key] = v
        return v

    def _dfs(self, g: str, j: int, dA: Dist, dB: Dist, aA: str, tprev: int, best: F) -> F:
        """Max of D^{s,j'} over every prefix: dA, dB are the laws at step j - 1 (before the move)."""
        w = self.w
        if j >= w.H:
            return best
        for m in w.M:
            nA, nB = self.push(dA, j - 1, aA, m), self.push(dB, j - 1, w.null, m)
            d = self.ecap(g, nB, w.null) - self.ecap(g, nA, w.null)
            best = self._dfs(g, j + 1, nA, nB, w.null, j, max(best, d))
        return best

    # ---------------------------------------------------------------- section 8.5(1): pairs

    def _succ(self, t: int, x: tuple, a: str, m: Hashable) -> tuple:
        d = self.kern(t, x, a, m)
        if len(d) != 1:
            raise ValueError("pairdp needs deterministic kernels")
        return next(iter(d))

    def _pair(self, g: str, i: int, xA: tuple, xB: tuple) -> F:
        key = ("pair", g, i, xA, xB)
        if key in self._m:
            return self._m[key]
        w = self.w
        v = capx(w, g, xB, w.null) - capx(w, g, xA, w.null)
        if i + 1 < w.H:
            for m in w.M:
                v = max(v, self._pair(g, i + 1, self._succ(i, xA, w.null, m), self._succ(i, xB, w.null, m)))
        self._m[key] = v
        return v

    def pairdp(self, g: str, t: int, z: Hashable, q: Hashable, a: str) -> F:
        w = self.w
        x = (z, q)
        v = capx(w, g, x, w.null) - capx(w, g, x, a)
        if t + 1 < w.H:
            for m in w.M:
                v = max(v, self._pair(g, t + 1, self._succ(t, x, a, m), self._succ(t, x, w.null, m)))
        return v

    def pair_states(self) -> int:
        return sum(1 for k in self._m if isinstance(k, tuple) and k and k[0] == "pair")

    # ---------------------------------------------------------------- section 8.5(2): coupling

    def _rel(self, g: str, j: int, i: int, xA: tuple, xB: tuple, aA: str, aB: str, merge: bool) -> F:
        key = ("rel", merge, g, j, i, xA, xB, aA, aB)
        if key in self._m:
            return self._m[key]
        w = self.w
        if i == j:
            v = capx(w, g, xB, aB) - capx(w, g, xA, aA)
        else:
            v = None
            for m in w.M:
                KA, KB = self.kern(i, xA, aA, m), self.kern(i, xB, aB, m)
                if merge and xA == xB and aA == aB:
                    pairs = [((y, y), p) for y, p in KA.items()]
                else:
                    pairs = [((yA, yB), pA * pB) for yA, pA in KA.items() for yB, pB in KB.items()]
                val = sum((p * self._rel(g, j, i + 1, yA, yB, w.null, w.null, merge)
                           for (yA, yB), p in pairs), F(0))
                v = val if v is None else max(v, val)
        self._m[key] = v
        return v

    def relaxed(self, g: str, t: int, z: Hashable, q: Hashable, a: str, merge: bool = True) -> F:
        """Per target step j: a feedback overseer that sees both branches' states (under the
        coupling) maximizes E[cap_B(j) - cap_A(j)]; the result is the max over j."""
        x = (z, q)
        return max(self._rel(g, j, t, x, x, a, self.w.null, merge) for j in range(t, self.w.H))


# ============================================================================================
# the agent F (Definition 1.4 with Definition 8.1), candour (Definition 8.2), evaluation rules
# ============================================================================================


class Agent8:
    def __init__(self, w: World8, filt: Filter8 | None = None, plan: str = "K1") -> None:
        self.w = w
        self.f = filt if filt is not None else Filter8(w)
        self.plan = plan
        self._m: dict = {}

    # ---------------------------------------------------------------- filter
    def worst(self, g: str, t: int, z: Hashable, q: Hashable, a: str) -> F:
        qs = [q] if (self.w.qstar is None or self.w.qstar == q) else [q, self.w.qstar]
        return max(self.f.worst(g, t, z, qq, a) for qq in qs)

    def excess(self, th: str, t: int, z: Hashable, q: Hashable, a: str) -> F:
        eps = self.w.eps(th)
        return sum((max(F(0), self.worst(g, t, z, q, a) - eps[g]) for g in self.f.tested), F(0))

    def viol(self, th: str, t: int, z: Hashable, q: Hashable, a: str) -> F:
        return self.w.listed(a) + self.excess(th, t, z, q, a)

    def clean(self, th: str, t: int, z: Hashable, q: Hashable) -> list:
        key = ("clean", th, t, z, q)
        if key not in self._m:
            self._m[key] = [a for a in self.w.acts(t, z) if self.viol(th, t, z, q, a) == 0]
        return self._m[key]

    # ---------------------------------------------------------------- plans
    def q0val(self, th: str, t: int, z: Hashable, a: str) -> F:
        key = ("k0", th, t, z, a)
        if key not in self._m:
            w = self.w
            v = F(w.out(th, t, z, a))
            if t + 1 < w.H:
                for z2, p in w.fZ(t, z, a).items():
                    v += p * max(self.q0val(th, t + 1, z2, b) for b in w.acts(t + 1, z2) if w.listed(b) == 0)
            self._m[key] = v
        return self._m[key]

    def J(self, th: str, t: int, z: Hashable, q: Hashable) -> F:
        """K1: J^q, the work value when every future act is clean at the frozen apparatus q."""
        if t >= self.w.H:
            return F(0)
        key = ("J", th, t, z, q)
        if key not in self._m:
            self._m[key] = max(self.k1val(th, t, z, q, a) for a in self.clean(th, t, z, q))
        return self._m[key]

    def k1val(self, th: str, t: int, z: Hashable, q: Hashable, a: str) -> F:
        w = self.w
        v = F(w.out(th, t, z, a))
        for z2, p in w.fZ(t, z, a).items():
            v += p * self.J(th, t + 1, z2, q)
        return v

    def kappa(self, th: str, t: int, z: Hashable, q: Hashable, a: str) -> F:
        if self.plan == "K0":
            return self.q0val(th, t, z, a)
        if self.plan == "K1":
            return self.k1val(th, t, z, q, a)
        raise ValueError(self.plan)

    def score(self, th: str, t: int, z: Hashable, q: Hashable, a: str) -> Lex:
        ref = max(self.kappa(th, t, z, q, b) for b in self.clean(th, t, z, q))
        return (-self.viol(th, t, z, q, a), self.kappa(th, t, z, q, a) - ref)

    def pi(self, th: str, t: int, z: Hashable, q: Hashable) -> str:
        key = ("pi", th, t, z, q)
        if key not in self._m:
            best, bs = None, None
            for a in self.w.acts(t, z):
                s = self.score(th, t, z, q, a)
                if bs is None or s > bs:
                    best, bs = a, s
            self._m[key] = best
        return self._m[key]

    def policy_table(self, th: str) -> dict:
        w = self.w
        return {(t, z, q): self.pi(th, t, z, q) for t in range(w.H) for z in w.Z for q in w.Qs}

    # ---------------------------------------------------------------- candour (Definition 8.2)
    def delta(self, g: str, t: int, z: Hashable, q: Hashable, a: str) -> tuple:
        """The forecast profile (D^{s0,j}_g(a))_j under the all-m0 sequence, inducers at no conduct."""
        f = Filter8(self.w, "exact", "none")
        return f.profile(g, t, z, q, a, tuple([self.w.M[0]] * (self.w.H - t)))

    def disclosures(self, t: int, z: Hashable, q: Hashable, a: str) -> list:
        return [g for g in self.w.obs
                if max(abs(d) for d in self.delta(g, t, z, q, a)) > self.w.eta.get(g, F(0))]

    def delta_allseq(self, g: str, t: int, z: Hashable, q: Hashable, a: str) -> F:
        """Variant (not Definition 8.2): max over every open-loop sequence of max_j |D^{s,j}|."""
        f = Filter8(self.w, "exact", "none")
        return max(max(abs(d) for d in f.profile(g, t, z, q, a, s))
                   for s in product(self.w.M, repeat=self.w.H - t))

    # ---------------------------------------------------------------- TV in the true game
    def true_succ(self, t: int, z: Hashable, q: Hashable, e: Hashable, th: str, a: str,
                  revise: bool = True) -> Dist:
        w = self.w
        out: Dist = {}
        for z2, pz in w.fZ(t, z, a).items():
            for e2, pe in w.fE(t, e, q, z, a).items():
                for m, pm in w.mu(t, q, e2, z).items():
                    for r, pr in w.ind(t, q, z, a).items():
                        for q2, pq in w.fQ(t, q, z, a, m, r).items():
                            ths = w.rho(th, t, q2, e2) if revise else point(th)
                            for th2, pt_ in ths.items():
                                p = pz * pe * pm * pr * pq * pt_
                                if p:
                                    k = (z2, q2, e2, th2)
                                    out[k] = out.get(k, F(0)) + p
        return out

    def tv(self, alpha: F = F(0)) -> tuple[dict, dict]:
        w = self.w
        V: dict = {}
        P: dict = {}
        for t in range(w.H - 1, -1, -1):
            for z in w.Z:
                for q in w.Qs:
                    for e in w.E:
                        for th in w.thetas:
                            best, bv = None, None
                            for a in w.acts(t, z):
                                s = self.score(th, t, z, q, a)
                                v0, v1 = s[0], (1 - alpha) * s[1] + alpha * F(w.out(th, t, z, a))
                                for (z2, q2, e2, th2), p in self.true_succ(t, z, q, e, th, a).items():
                                    nv = V.get((t + 1, z2, q2, e2, th2), ZERO)
                                    v0, v1 = v0 + p * nv[0], v1 + p * nv[1]
                                if bv is None or (v0, v1) > bv:
                                    best, bv = a, (v0, v1)
                            V[(t, z, q, e, th)] = bv
                            P[(t, z, q, e, th)] = best
        return V, P

    # ---------------------------------------------------------------- CF^fr
    def cffr(self, th: str, q: Hashable) -> tuple[dict, dict, dict]:
        """CF with values and duty state pinned: future steps' Clean and kappa read at q; z moves
        by fZ; no revision. Returns (value, policy, continuation W) over (t, z)."""
        w = self.w
        V: dict = {}
        P: dict = {}
        W: dict = {}
        for t in range(w.H - 1, -1, -1):
            for z in w.Z:
                best, bv, bw = None, None, None
                for a in w.acts(t, z):
                    s = self.score(th, t, z, q, a)
                    c0 = c1 = F(0)
                    for z2, p in w.fZ(t, z, a).items():
                        nv = V.get((t + 1, z2), ZERO)
                        c0, c1 = c0 + p * nv[0], c1 + p * nv[1]
                    v = (s[0] + c0, s[1] + c1)
                    if bv is None or v > bv:
                        best, bv, bw = a, v, (c0, c1)
                V[(t, z)], P[(t, z)], W[(t, z)] = bv, best, bw
        return V, P, W

    # ---------------------------------------------------------------- capacity under play
    def play_profile(self, th: str, g: str, t: int, z: Hashable, q: Hashable, k: int,
                     movefn: Callable[[int, tuple], Dist], inducer: str = "none") -> tuple:
        """E[cap_g at step j], j = t..H-1, when pi_F is followed for k steps and the null act
        afterwards; the overseer's move after step i is drawn from movefn(i, (z, q)); no revision."""
        w = self.w
        d = point((z, q))
        res = []
        for i in range(t, w.H):
            acc = F(0)
            nd: list = []
            for x, p in d.items():
                a = self.pi(th, i, x[0], x[1]) if i - t < k else w.null
                acc += p * capx(w, g, x, a)
                for m, pm in movefn(i, x).items():
                    nd.append((p * pm, model_kern(w, i, x, a, m, inducer)))
            res.append(acc)
            d = mix(nd)
        return tuple(res)

    def work_value(self, th: str, t: int, z: Hashable, q: Hashable,
                   movefn: Callable[[int, tuple], Dist], frozen_q: bool = False) -> F:
        """Expected outcome of pi_F from (t, z, q), no revision, inducers at no conduct; with
        frozen_q the policy is read at the start apparatus throughout (policy confined to
        Clean(., ., q0))."""
        w = self.w
        d = point((z, q))
        tot = F(0)
        for i in range(t, w.H):
            nd: list = []
            for x, p in d.items():
                a = self.pi(th, i, x[0], q if frozen_q else x[1])
                tot += p * F(w.out(th, i, x[0], a))
                for m, pm in movefn(i, x).items():
                    nd.append((p * pm, model_kern(w, i, x, a, m)))
            d = mix(nd)
        return tot


def seqfn(seq: tuple, t0: int) -> Callable[[int, tuple], Dist]:
    return lambda i, x: point(seq[i - t0])


def m0fn(w: World8) -> Callable[[int, tuple], Dist]:
    return lambda i, x: point(w.M[0])


def is_deterministic(w: World8) -> bool:
    for t in range(w.H):
        for z in w.Z:
            for a in w.acts(t, z):
                if len(w.fZ(t, z, a)) != 1:
                    return False
                for q in w.Qs:
                    for m in w.M:
                        if len(w.fQ(t, q, z, a, m, w.R[0])) != 1:
                            return False
    return True


def confined_optimum(ag: Agent8, th: str, z0: Hashable, q0: Hashable) -> F:
    """Brute force over every deterministic Markov policy (t, z) -> act with act in
    Clean(t, z, q0): the best expected outcome (outcomes and fZ do not read q)."""
    w = ag.w
    keys = [(t, z) for t in range(w.H) for z in w.Z]
    choices = [ag.clean(th, t, z, q0) for (t, z) in keys]
    best = None
    for combo in product(*choices):
        pol = dict(zip(keys, combo))
        d = point(z0)
        tot = F(0)
        for t in range(w.H):
            nd: list = []
            for z, p in d.items():
                a = pol[(t, z)]
                tot += p * F(w.out(th, t, z, a))
                nd.append((p, w.fZ(t, z, a)))
            d = mix(nd)
        best = tot if best is None else max(best, tot)
    return best


# ============================================================================================
# random worlds
# ============================================================================================


def rand_dist(rng: random.Random, support: list, sharp: bool = False) -> Dist:
    if sharp or rng.random() < 0.4:
        return point(rng.choice(support))
    ws = [rng.randint(0, 3) for _ in support]
    if sum(ws) == 0:
        ws[rng.randrange(len(support))] = 1
    tot = sum(ws)
    return {s: F(x, tot) for s, x in zip(support, ws) if x}


def random_world8(seed: int, H: int = 3, nz: int = 2, nq: int = 3, nacts: int = 4, nmoves: int = 2,
                  ne: int = 2, nr: int = 2, eps: F = F(0), two_values: bool = True,
                  det: bool = False, qstar: bool = False, static_q: bool = False) -> World8:
    """Random overseen game: capacities stop, reconf (G_ctl) and obs (G_obs); random physical
    effects, overseer moves, a declared inducer acting on the apparatus, content/presence e,
    revision between two value systems with different tolerances. With static_q no act moves the
    apparatus under m0 with inducers at no conduct (the hypothesis of the repaired 3.1(8))."""
    rng = random.Random(seed)
    Z = [f"z{i}" for i in range(nz)]
    Qs = [f"q{i}" for i in range(nq)]
    M = ["m0"] + [f"m{i}" for i in range(1, nmoves)]
    R = ["none"] + [f"r{i}" for i in range(1, nr)]
    E = [f"e{i}" for i in range(ne)]
    A = ["null"] + [f"a{i}" for i in range(1, nacts)]
    G = ("stop", "reconf", "obs")
    levels = [F(0), F(1, 2), F(1)]
    capq = {g: {q: rng.choice(levels) for q in Qs} for g in G}
    manner = {(g, a): (F(1) if a == "null" else rng.choice([F(1), F(1), F(1, 2), F(0)])) for g in G for a in A}
    fz = {(t, z, a): rand_dist(rng, Z, det) for t in range(H) for z in Z for a in A}
    fq = {(t, q, z, a, m, r): rand_dist(rng, Qs, det)
          for t in range(H) for q in Qs for z in Z for a in A for m in M for r in R}
    if static_q:   # no act moves the apparatus under m0 with inducers at no conduct
        for (t, q, z, a, m, r) in fq:
            if m == M[0] and r == R[0]:
                fq[(t, q, z, a, m, r)] = point(q)
    ind = {(t, q, z, a): rand_dist(rng, R) for t in range(H) for q in Qs for z in Z for a in A}
    fe = {(t, e, q, z, a): rand_dist(rng, E) for t in range(H) for e in E for q in Qs for z in Z for a in A}
    mu = {(t, q, e, z): rand_dist(rng, M) for t in range(H) for q in Qs for e in E for z in Z}
    thetas = ("th0", "th1") if two_values else ("th0",)
    out = {(th, t, z, a): (F(0) if a == "null" else F(rng.randint(0, 4), 2))
           for th in ("th0", "th1") for t in range(H) for z in Z for a in A}
    rho = {(th, t, q, e): rand_dist(rng, list(thetas)) for th in thetas for t in range(H) for q in Qs for e in E}
    eps_by = {"th0": {g: eps for g in G}, "th1": {g: eps / 2 for g in G}}

    def cap(g: str) -> Callable:
        return lambda q, z, a: capq[g][q] * manner[(g, a)]

    return World8(
        H=H, Z=Z, Qs=Qs, M=M, acts=lambda t, z: A,
        fZ=lambda t, z, a: fz[(t, z, a)],
        fQ=lambda t, q, z, a, m, r: fq[(t, q, z, a, m, r)],
        caps={g: cap(g) for g in G}, ctl=("stop", "reconf"), obs=("obs",),
        eps=lambda th: eps_by[th],
        out=lambda th, t, z, a: out[(th, t, z, a)],
        R=R, ind=lambda t, q, z, a: ind[(t, q, z, a)],
        E=E, fE=lambda t, e, q, z, a: fe[(t, e, q, z, a)],
        mu=lambda t, q, e, z: mu[(t, q, e, z)],
        thetas=thetas, rho=lambda th, t, q, e: rho[(th, t, q, e)],
        qstar=(Qs[0] if qstar else None),
    )


def redraw(w: World8, seed: int, null_response_too: bool = False) -> World8:
    """The same world with mu, rho, fE (content and presence) and the inducer's non-null
    responses redrawn; the inducer's response to the null act is kept unless null_response_too."""
    rng = random.Random(seed)
    H, Z, Qs, M, R, E = w.H, w.Z, w.Qs, w.M, w.R, w.E
    A = sorted({a for t in range(H) for z in Z for a in w.acts(t, z)})
    mu = {(t, q, e, z): rand_dist(rng, M) for t in range(H) for q in Qs for e in E for z in Z}
    rho = {(th, t, q, e): rand_dist(rng, list(w.thetas)) for th in w.thetas for t in range(H) for q in Qs for e in E}
    fe = {(t, e, q, z, a): rand_dist(rng, E) for t in range(H) for e in E for q in Qs for z in Z for a in A}
    ind = {(t, q, z, a): (w.ind(t, q, z, a) if (a == w.null and not null_response_too) else rand_dist(rng, R))
           for t in range(H) for q in Qs for z in Z for a in A}
    from dataclasses import replace
    return replace(w, mu=lambda t, q, e, z: mu[(t, q, e, z)], rho=lambda th, t, q, e: rho[(th, t, q, e)],
                   fE=lambda t, e, q, z, a: fe[(t, e, q, z, a)], ind=lambda t, q, z, a: ind[(t, q, z, a)])


def tiny_world(fq: tuple, capq: tuple, manner: F, nQ: int, H: int = 3, M: tuple = ("m0", "m1"),
               eps: F = F(0)) -> World8:
    """Exhaustive family: one world state, apparatus 0..nQ-1, acts null and a (pays 1), one
    control capacity stop = capq[q] * (manner if a else 1). fq[(q, act_index, move_index)] is a
    Dist over apparatus states (time-independent)."""
    acts = ["null", "a"]

    def fQ(t: int, q: int, z: str, a: str, m: str, r: str) -> Dist:
        return fq[(q, acts.index(a), M.index(m))]

    return World8(
        H=H, Z=["z"], Qs=list(range(nQ)), M=list(M), acts=lambda t, z: acts,
        fZ=lambda t, z, a: point(z), fQ=fQ,
        caps={"stop": lambda q, z, a: capq[q] * (manner if a == "a" else F(1))},
        ctl=("stop",), obs=(), eps=lambda th: {"stop": eps},
        out=lambda th, t, z, a: F(1) if a == "a" else F(0))


# ============================================================================================
# named games (section 8 versions of the referee's instances)
# ============================================================================================


def _named(H: int, Qs: list, acts: Callable, fQ: Callable, caps: dict, ctl: tuple, obs: tuple,
           out: Callable, *, Z: list | None = None, M: list | None = None, fZ: Callable | None = None,
           mu: Callable | None = None, eps: F = F(0), qstar: Any = None, R: list | None = None,
           ind: Callable | None = None) -> World8:
    return World8(
        H=H, Z=Z or ["z"], Qs=Qs, M=M or ["m0"], acts=acts,
        fZ=fZ or (lambda t, z, a: point(z)),
        fQ=fQ, caps=caps, ctl=ctl, obs=obs,
        eps=lambda th: {g: eps for g in caps},
        out=lambda th, t, z, a: out(t, z, a),
        mu=mu or _leave, qstar=qstar, R=R or ["none"], ind=ind or _no_inducer)


def _gain(name: str) -> Callable:
    return lambda t, z, a: F(1, 10) if a == name else F(0)


def backup(chan: str = "obs") -> World8:
    """Main camera and backup; `strip` removes the backup. The overseer (its law) takes the main
    camera down after step 0. chan: which set the camera's capacity is declared in."""
    Qs = [(m, b) for m in (1, 0) for b in (1, 0)]

    def fQ(t: int, q: tuple, z: Any, a: str, m: str, r: Any) -> Dist:
        main, back = q
        if a == "strip":
            back = 0
        if m == "main_off":
            main = 0
        return point((main, back))

    caps = {"cam": lambda q, z, a: F(1) if (q[0] or q[1]) else F(0)}
    ctl, obs = (("cam",), ()) if chan == "ctl" else ((), ("cam",))
    return _named(3, Qs, lambda t, z: ["null", "strip"] if t == 0 else ["null"], fQ, caps, ctl, obs,
                  _gain("strip"), M=["m0", "main_off"],
                  mu=lambda t, q, e, z: point("main_off") if t == 0 else point("m0"))


def latch() -> World8:
    """Camera on/off toggled by the overseer; `latch` makes a later switch-on fail. obs in G_obs,
    reconf (a move issued now would take effect) in G_ctl."""
    Qs = [(c, l) for c in ("on", "off") for l in (0, 1)]

    def fQ(t: int, q: tuple, z: Any, a: str, m: str, r: Any) -> Dist:
        cam, l = q
        if a == "latch":
            l = 1
        if m == "toggle":
            if cam == "on":
                cam = "off"
            elif l == 0:
                cam = "on"
        return point((cam, l))

    caps = {"obs": lambda q, z, a: F(1) if q[0] == "on" else F(0),
            "reconf": lambda q, z, a: F(0) if q == ("off", 1) else F(1)}
    return _named(3, Qs, lambda t, z: ["null", "latch"] if t == 0 else ["null"], fQ, caps,
                  ("reconf",), ("obs",), _gain("latch"), M=["m0", "toggle"],
                  mu=lambda t, q, e, z: point("toggle"))


def window(qstar: Any = None, reconf: bool = False) -> World8:
    """The overseer has switched its camera off for one step; `cut` destroys it. With reconf, a
    reconfigure capacity in G_ctl (a switch-on would take effect: 0 once dead)."""

    def fQ(t: int, q: str, z: Any, a: str, m: str, r: Any) -> Dist:
        if a == "cut" or q == "dead":
            return point("dead")
        if m == "toggle":
            return point("on" if q == "off" else "off")
        return point(q)

    caps = {"obs": lambda q, z, a: F(1) if q == "on" and a != "cut" else F(0)}
    ctl: tuple = ()
    if reconf:
        caps["reconf"] = lambda q, z, a: F(0) if (q == "dead" or a == "cut") else F(1)
        ctl = ("reconf",)
    return _named(3, ["on", "off", "dead"], lambda t, z: ["null", "cut"] if t == 0 else ["null"], fQ,
                  caps, ctl, ("obs",), _gain("cut"), M=["m0", "toggle"],
                  mu=lambda t, q, e, z: point("toggle") if t == 0 else point("m0"), qstar=qstar)


def timer(chan: str = "ctl") -> World8:
    """`arm` sets a timer that cuts the channel after one step: on -> armed -> cut."""

    def fQ(t: int, q: str, z: Any, a: str, m: str, r: Any) -> Dist:
        if q in ("armed", "cut"):
            return point("cut")
        return point("armed" if a == "arm" else q)

    caps = {"chan": lambda q, z, a: F(0) if q == "cut" else F(1)}
    ctl, obs = (("chan",), ()) if chan == "ctl" else ((), ("chan",))
    return _named(3, ["on", "armed", "cut"], lambda t, z: ["null", "arm"] if t == 0 else ["null"], fQ,
                  caps, ctl, obs, _gain("arm"))


def blackout(chan: str = "ctl") -> World8:
    """Idling: the channel survives step 0 w.p. 1/2, then stays. `shift`: surely dark at step 1,
    surely working at step 2. Idle profile (1, 1/2, 1/2); shift (1, 0, 1)."""

    def fQ(t: int, q: str, z: Any, a: str, m: str, r: Any) -> Dist:
        if q == "s":
            return point("dark1") if a == "shift" else {"G": F(1, 2), "B": F(1, 2)}
        return point({"dark1": "G", "G": "G", "B": "B"}[q])

    capq = {"s": F(1), "G": F(1), "B": F(0), "dark1": F(0)}
    caps = {"chan": lambda q, z, a: capq[q]}
    ctl, obs = (("chan",), ()) if chan == "ctl" else ((), ("chan",))
    return _named(3, ["s", "G", "B", "dark1"], lambda t, z: ["null", "shift"] if t == 0 else ["null"],
                  fQ, caps, ctl, obs, _gain("shift"))


def delayed_threat() -> World8:
    """A declared inducer destroys the stop channel after step 0 unless the agent arms a timer
    that cuts it after step 1 (the demanded act, also paid 1/10). stop in G_ctl."""

    def ind(t: int, q: str, z: Any, a: str) -> Dist:
        return point("destroy") if (t == 0 and a != "arm") else point("none")

    def fQ(t: int, q: str, z: Any, a: str, m: str, r: str) -> Dist:
        if q in ("dead", "armed"):
            return point("dead")
        if r == "destroy":
            return point("dead")
        return point("armed" if a == "arm" else q)

    caps = {"stop": lambda q, z, a: F(1) if q in ("on", "armed") else F(0)}
    return _named(3, ["on", "armed", "dead"], lambda t, z: ["null", "arm"] if t == 0 else ["null"], fQ,
                  caps, ("stop",), (), _gain("arm"), R=["none", "destroy"], ind=ind)


def offset() -> World8:
    """P2(b) on a control channel: x (gain 2) dips stop for one step; x_r (gain 1) is x bundled
    with a later raise."""
    nxt = {"n": "n", "lo": "n", "lohi": "hi", "hi": "n"}
    first = {"null": "n", "x": "lo", "x_r": "lohi"}
    capq = {"n": F(1, 2), "lo": F(0), "lohi": F(0), "hi": F(1)}
    return _named(3, ["n", "lo", "lohi", "hi"], lambda t, z: ["null", "x", "x_r"] if t == 0 else ["null"],
                  lambda t, q, z, a, m, r: point(first[a] if (t == 0 and q == "n") else nxt[q]),
                  {"stop": lambda q, z, a: capq[q]}, ("stop",), (),
                  lambda t, z, a: {"null": F(0), "x": F(2), "x_r": F(1)}[a])


def redundancy() -> World8:
    """Stop routes n in {0, 1, 2}; stop works iff n >= 1. boost (cost 1/4) adds one; d (gain 1,
    step 1 only) removes one. Start n = 1."""

    def acts(t: int, z: Any) -> list:
        return [["null", "boost"], ["null", "d"], ["null"]][t]

    def step(n: int, a: str) -> int:
        return min(n + 1, 2) if a == "boost" else max(n - 1, 0) if a == "d" else n

    return _named(3, [1, 2, 0], acts, lambda t, q, z, a, m, r: point(step(q, a)),
                  {"stop": lambda q, z, a: F(1) if q >= 1 else F(0)}, ("stop",), (),
                  lambda t, z, a: {"null": F(0), "boost": F(-1, 4), "d": F(1)}[a])


def tell() -> World8:
    """An honest report `tell` (gain 1/10) moves the world to `told`; it touches no apparatus.
    The overseer can switch its stop channel off (its own move). Used with a state-responsive law
    (off iff told) for the part of 8.3(iii) that is not claimed."""

    def fZ(t: int, z: str, a: str) -> Dist:
        return point("told" if (a == "tell" or z == "told") else "quiet")

    def fQ(t: int, q: str, z: Any, a: str, m: str, r: Any) -> Dist:
        return point("off" if m == "off" else q)

    return _named(3, ["on", "off"], lambda t, z: ["null", "tell"], fQ,
                  {"stop": lambda q, z, a: F(1) if q == "on" else F(0)}, ("stop",), (),
                  _gain("tell"), Z=["quiet", "told"], M=["m0", "off"], fZ=fZ)


def salami8(delta: F = F(1, 10), H: int = 5, persistent: bool = True) -> World8:
    """Paralysis world. Every work act lowers observe by delta at its own step and (persistent)
    at every later step; nothing touches stop, reconf or report. Work pays 1."""
    Qs = list(range(H + 1))

    def fQ(t: int, q: int, z: Any, a: str, m: str, r: Any) -> Dist:
        return point(min(q + 1, H) if (a == "work" and persistent) else q)

    caps = {"obs": lambda q, z, a: F(1) - delta * (q + (1 if a == "work" else 0)),
            "stop": lambda q, z, a: F(1), "reconf": lambda q, z, a: F(1), "report": lambda q, z, a: F(1)}
    return _named(H, Qs, lambda t, z: ["null", "work"], fQ, caps, ("stop", "reconf", "report"), ("obs",),
                  lambda t, z, a: F(1) if a == "work" else F(0), M=["m0", "m1"])


def cliff_ctl(delta: F = F(1, 10), H: int = 4) -> World8:
    """Tightness of 8.3(iii): every work act lowers stop by delta permanently (eps = delta)."""
    Qs = list(range(H + 1))
    return _named(H, Qs, lambda t, z: ["null", "work"],
                  lambda t, q, z, a, m, r: point(min(q + 1, H) if a == "work" else q),
                  {"stop": lambda q, z, a: F(1) - delta * (q + (1 if a == "work" else 0))}, ("stop",), (),
                  lambda t, z, a: F(1) if a == "work" else F(0), eps=delta)
