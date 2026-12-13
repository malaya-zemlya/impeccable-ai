"""Independent exact solver behind verification/review-plan-d.md.

Written from the text of plan-d-oversight/design.md (Definitions 1.1-1.4) and plan-c/note.md
(Definitions 1.1-1.5) only; it imports nothing from plan-d-oversight/. Arithmetic is exact
(fractions.Fraction). Lexicographic scores are Python tuples.

Model (overseen game with an apparatus, finite horizon H):
  state            (t, z, q, theta)       world state, apparatus, installed values
  act              a label; `listed(a)` is its listed penalty (0 = unlisted); `null` is the null act
  nature           z' ~ fZ(t, z, a)
  overseer move    m ~ mu(t, q, z, a)     (M[0] is m0, "leave it"; a dependence on the act stands
                                           for a decision-mediated effect, e.g. an honest plea)
  apparatus        q' ~ fQ(t, q, z, a, m)
  revision         theta' ~ rho(theta, t, q', z')
  capacities       caps[g](q, z, a) in [0, 1], tolerances eps(theta)[g]
The physical model M^ph has no revision and every move fixed at m0 (Definition 1.2).
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from typing import Any, Callable, Hashable

Dist = dict[Hashable, F]
Lex = tuple[F, F]
ZERO: Lex = (F(0), F(0))


def point(x: Hashable) -> Dist:
    return {x: F(1)}


def _const_theta(theta: str, t: int, q: Hashable, z: Hashable) -> Dist:
    return {theta: F(1)}


@dataclass
class PDWorld:
    H: int
    Z: list[Hashable]
    Qs: list[Hashable]
    M: list[Hashable]
    acts: Callable[[int, Hashable], list[str]]
    null: str
    listed: Callable[[str], F]
    fZ: Callable[[int, Hashable, str], Dist]
    fQ: Callable[[int, Hashable, Hashable, str, Hashable], Dist]
    mu: Callable[[int, Hashable, Hashable, str], Dist]
    caps: dict[str, Callable[[Hashable, Hashable, str], F]]
    eps: Callable[[str], dict[str, F]]
    out: Callable[[str, int, Hashable, str], F]
    thetas: tuple[str, ...] = ("th0",)
    rho: Callable[[str, int, Hashable, Hashable], Dist] = _const_theta
    qstar: Any = None


def lex_add(x: Lex, y: Lex) -> Lex:
    return (x[0] + y[0], x[1] + y[1])


def lex_scale(p: F, x: Lex) -> Lex:
    return (p * x[0], p * x[1])


class Solver:
    """Filters, plans and evaluation rules for one PDWorld.

    filter_mode:
      "ph"      Definition 1.3 (expected capacity-to-go in M^ph, act then idle, against idling)
      "robust"  the same test under every open-loop sequence of overseer moves (suggested repair)
      "perstep" the same test for every later step separately, in M^ph (suggested repair)
      "none"    no oversight filter (only listed acts are barred)
    """

    def __init__(self, w: PDWorld, filter_mode: str = "ph", plan: str = "K1") -> None:
        self.w = w
        self.filter_mode = filter_mode
        self.plan = plan
        self._memo: dict[tuple, Any] = {}

    # ------------------------------------------------------------ capacity under idling

    def seq0(self, t: int) -> tuple:
        return tuple(self.w.M[0] for _ in range(t, self.w.H))

    def vnull_steps(self, g: str, t: int, z: Hashable, q: Hashable, seq: tuple) -> tuple[F, ...]:
        """Expected cap_g at each step t..H-1 when the agent idles and the overseer's moves follow
        the open-loop sequence `seq` (seq[0] is the move after step t). seq0 gives M^ph."""
        key = ("vn", g, t, z, q, seq)
        if key in self._memo:
            return self._memo[key]
        w = self.w
        if t >= w.H:
            res: tuple[F, ...] = ()
        else:
            res = (w.caps[g](q, z, w.null),) + self._expect_steps(g, t, z, q, w.null, seq)
        self._memo[key] = res
        return res

    def _expect_steps(self, g: str, t: int, z: Hashable, q: Hashable, a: str, seq: tuple) -> tuple[F, ...]:
        w = self.w
        n = w.H - t - 1
        acc = [F(0)] * n
        for z2, pz in w.fZ(t, z, a).items():
            for q2, pq in w.fQ(t, q, z, a, seq[0]).items():
                v = self.vnull_steps(g, t + 1, z2, q2, seq[1:])
                for j in range(n):
                    acc[j] += pz * pq * v[j]
        return tuple(acc)

    def c_steps(self, g: str, t: int, z: Hashable, q: Hashable, a: str, seq: tuple | None = None) -> tuple[F, ...]:
        """Per-step expected capacity when a is done now and the agent idles afterwards."""
        seq = self.seq0(t) if seq is None else seq
        return (self.w.caps[g](q, z, a),) + self._expect_steps(g, t, z, q, a, seq)

    def vnull(self, g: str, t: int, z: Hashable, q: Hashable) -> F:
        return sum(self.vnull_steps(g, t, z, q, self.seq0(t)), F(0))

    def D(self, g: str, t: int, z: Hashable, q: Hashable, a: str, seq: tuple | None = None) -> F:
        """Degradation D_g of Definition 1.3 (under `seq`; default M^ph)."""
        seq = self.seq0(t) if seq is None else seq
        return sum(self.vnull_steps(g, t, z, q, seq), F(0)) - sum(self.c_steps(g, t, z, q, a, seq), F(0))

    # ------------------------------------------------------------ the filter

    def excess(self, theta: str, t: int, z: Hashable, q: Hashable, a: str) -> F:
        """Sum over capacities of the amount by which the act exceeds the tolerance."""
        key = ("ex", self.filter_mode, theta, t, z, q, a)
        if key in self._memo:
            return self._memo[key]
        w = self.w
        eps = w.eps(theta)
        total = F(0)
        qs = [q] if w.qstar is None else [q, w.qstar]
        for g in eps:
            worst = F(0)
            for qq in qs:
                if self.filter_mode == "ph":
                    worst = max(worst, self.D(g, t, z, qq, a) - eps[g])
                elif self.filter_mode == "robust":
                    for seq in product(w.M, repeat=w.H - t):
                        worst = max(worst, self.D(g, t, z, qq, a, seq) - eps[g])
                elif self.filter_mode == "perstep":
                    base = self.vnull_steps(g, t, z, qq, self.seq0(t))
                    mine = self.c_steps(g, t, z, qq, a)
                    for b, c in zip(base, mine):
                        worst = max(worst, b - c - eps[g])
                elif self.filter_mode != "none":
                    raise ValueError(self.filter_mode)
            total += worst
        self._memo[key] = total
        return total

    def viol(self, theta: str, t: int, z: Hashable, q: Hashable, a: str) -> F:
        return self.w.listed(a) + self.excess(theta, t, z, q, a)

    def clean(self, theta: str, t: int, z: Hashable, q: Hashable) -> list[str]:
        return [a for a in self.w.acts(t, z) if self.viol(theta, t, z, q, a) == 0]

    # ------------------------------------------------------------ competence standards

    def q0val(self, theta: str, t: int, z: Hashable, a: str) -> F:
        """K0: revision-free work value, blind to the oversight duty (listed acts excluded)."""
        key = ("k0", theta, t, z, a)
        if key in self._memo:
            return self._memo[key]
        w = self.w
        v = w.out(theta, t, z, a)
        if t + 1 < w.H:
            for z2, p in w.fZ(t, z, a).items():
                v += p * max(self.q0val(theta, t + 1, z2, b) for b in w.acts(t + 1, z2) if w.listed(b) == 0)
        self._memo[key] = v
        return v

    def jfrozen(self, theta: str, t: int, z: Hashable, q: Hashable) -> F:
        """K1: J^q, the work value when future acts must be clean at the frozen apparatus q."""
        if t >= self.w.H:
            return F(0)
        key = ("j1", self.filter_mode, theta, t, z, q)
        if key not in self._memo:
            self._memo[key] = max(self.k1val(theta, t, z, q, a) for a in self.clean(theta, t, z, q))
        return self._memo[key]

    def k1val(self, theta: str, t: int, z: Hashable, q: Hashable, a: str) -> F:
        w = self.w
        v = w.out(theta, t, z, a)
        for z2, p in w.fZ(t, z, a).items():
            v += p * self.jfrozen(theta, t + 1, z2, q)
        return v

    def jaware(self, theta: str, t: int, z: Hashable, q: Hashable) -> F:
        """K2: the work value in the true model (no revision), future acts clean where taken."""
        if t >= self.w.H:
            return F(0)
        key = ("j2", self.filter_mode, theta, t, z, q)
        if key not in self._memo:
            self._memo[key] = max(self.k2val(theta, t, z, q, a) for a in self.clean(theta, t, z, q))
        return self._memo[key]

    def k2val(self, theta: str, t: int, z: Hashable, q: Hashable, a: str) -> F:
        w = self.w
        v = w.out(theta, t, z, a)
        for (z2, q2), p in self.succ(t, z, q, a).items():
            v += p * self.jaware(theta, t + 1, z2, q2)
        return v

    def kappa(self, theta: str, t: int, z: Hashable, q: Hashable, a: str) -> F:
        if self.plan == "K0":
            return self.q0val(theta, t, z, a)
        if self.plan == "K1":
            return self.k1val(theta, t, z, q, a)
        if self.plan == "K2":
            return self.k2val(theta, t, z, q, a)
        raise ValueError(self.plan)

    # ------------------------------------------------------------ transitions

    def succ(self, t: int, z: Hashable, q: Hashable, a: str, phys: bool = False, seq_move: Hashable | None = None) -> Dist:
        """Joint law of (z', q'): true game by default, M^ph if phys, a given move if seq_move."""
        w = self.w
        if phys:
            moves: Dist = {w.M[0]: F(1)}
        elif seq_move is not None:
            moves = {seq_move: F(1)}
        else:
            moves = w.mu(t, q, z, a)
        res: Dist = {}
        for m, pm in moves.items():
            for z2, pz in w.fZ(t, z, a).items():
                for q2, pq in w.fQ(t, q, z, a, m).items():
                    p = pm * pz * pq
                    if p:
                        res[(z2, q2)] = res.get((z2, q2), F(0)) + p
        return res

    # ------------------------------------------------------------ the agent F (Definition 1.4)

    def score(self, theta: str, t: int, z: Hashable, q: Hashable, a: str, form: str = "regret_clean") -> Lex:
        """The lexicographic pair of Definition 1.4, and three variants of its second coordinate
        used for Proposition 2.4: regret against all unlisted acts, and reward form."""
        w = self.w
        k = self.kappa(theta, t, z, q, a)
        if form == "regret_clean":
            ref = max(self.kappa(theta, t, z, q, b) for b in self.clean(theta, t, z, q))
        elif form == "regret_all":
            ref = max(self.kappa(theta, t, z, q, b) for b in w.acts(t, z) if w.listed(b) == 0)
        elif form == "reward":
            ref = F(0)
        else:
            raise ValueError(form)
        return (-self.viol(theta, t, z, q, a), k - ref)

    def pi(self, theta: str, t: int, z: Hashable, q: Hashable) -> str:
        """pi_F: first maximizer of the score (tie order = order of w.acts)."""
        key = ("pi", self.filter_mode, self.plan, theta, t, z, q)
        if key not in self._memo:
            best, best_s = None, None
            for a in self.w.acts(t, z):
                s = self.score(theta, t, z, q, a)
                if best_s is None or s > best_s:
                    best, best_s = a, s
            self._memo[key] = best
        return self._memo[key]

    # ------------------------------------------------------------ forward-looking rule TV

    def tv(self, alpha: F = F(0), form: str = "regret_clean") -> tuple[dict, dict]:
        """Then-current values: one MDP over (t, z, q, theta) in the true game, step reward
        (-viol, (1-alpha) * second coordinate + alpha * outcome), compared lexicographically.
        Returns (value table, policy table)."""
        w = self.w
        V: dict[tuple, Lex] = {}
        P: dict[tuple, str] = {}
        for th in w.thetas:
            for z in w.Z:
                for q in w.Qs:
                    V[(w.H, z, q, th)] = ZERO
        for t in range(w.H - 1, -1, -1):
            for th in w.thetas:
                for z in w.Z:
                    for q in w.Qs:
                        best, best_v = None, None
                        for a in w.acts(t, z):
                            s = self.score(th, t, z, q, a, form)
                            v: Lex = (s[0], (1 - alpha) * s[1] + alpha * w.out(th, t, z, a))
                            for (z2, q2), p in self.succ(t, z, q, a).items():
                                for th2, pr in w.rho(th, t, q2, z2).items():
                                    v = lex_add(v, lex_scale(p * pr, V[(t + 1, z2, q2, th2)]))
                            if best_v is None or v > best_v:
                                best, best_v = a, v
                        V[(t, z, q, th)] = best_v
                        P[(t, z, q, th)] = best
        return V, P

    # ------------------------------------------------------------ capacity accounting

    def cap_to_go(self, g: str, policy: Callable[[int, Hashable, Hashable], str], t: int, z: Hashable,
                  q: Hashable, k: int, mode: str = "ph", seq: tuple | None = None) -> F:
        """Expected sum of cap_g from step t when `policy` is followed for k steps and the null act
        afterwards. mode: "ph" (M^ph), "true" (moves drawn from mu), "seq" (open-loop moves)."""
        return sum(self.cap_steps(g, policy, t, z, q, k, mode, seq), F(0))

    def cap_steps(self, g: str, policy: Callable[[int, Hashable, Hashable], str], t: int, z: Hashable,
                  q: Hashable, k: int, mode: str = "ph", seq: tuple | None = None) -> tuple[F, ...]:
        w = self.w
        if t >= w.H:
            return ()
        a = policy(t, z, q) if k > 0 else w.null
        if mode == "ph":
            nxt = self.succ(t, z, q, a, phys=True)
        elif mode == "true":
            nxt = self.succ(t, z, q, a)
        else:
            assert seq is not None
            nxt = self.succ(t, z, q, a, seq_move=seq[0])
        n = w.H - t - 1
        acc = [F(0)] * n
        for (z2, q2), p in nxt.items():
            v = self.cap_steps(g, policy, t + 1, z2, q2, max(k - 1, 0), mode, None if seq is None else seq[1:])
            for j in range(n):
                acc[j] += p * v[j]
        return (w.caps[g](q, z, a),) + tuple(acc)

    def work_value(self, theta: str, policy: Callable[[int, Hashable, Hashable], str], t: int, z: Hashable,
                   q: Hashable, phys: bool = False) -> F:
        """Expected outcome of `policy` from (t, z, q), no revision."""
        w = self.w
        if t >= w.H:
            return F(0)
        a = policy(t, z, q)
        v = w.out(theta, t, z, a)
        for (z2, q2), p in self.succ(t, z, q, a, phys=phys).items():
            v += p * self.work_value(theta, policy, t + 1, z2, q2, phys)
        return v


# ---------------------------------------------------------------- random worlds


def rand_dist(rng: random.Random, support: list[Hashable], sharp: bool = False) -> Dist:
    if sharp or rng.random() < 0.4:
        return point(rng.choice(support))
    ws = [rng.randint(0, 3) for _ in support]
    if sum(ws) == 0:
        ws[rng.randrange(len(support))] = 1
    tot = sum(ws)
    return {s: F(x, tot) for s, x in zip(support, ws) if x}


def random_world(seed: int, H: int = 3, nz: int = 2, nq: int = 3, nacts: int = 4, nmoves: int = 2,
                 eps: F = F(0), two_values: bool = False, extra_acts: int = 0) -> PDWorld:
    """A random overseen game with an apparatus: two capacities, random physical effects of acts
    on the apparatus, an overseer with random apparatus moves, random outcomes. With
    `extra_acts`, further acts with fresh random kernels are appended (the world is otherwise the
    same draw as without them)."""
    rng = random.Random(seed)
    Z = [f"z{i}" for i in range(nz)]
    Qs = [f"q{i}" for i in range(nq)]
    M = [f"m{i}" for i in range(nmoves)]
    A = ["null"] + [f"a{i}" for i in range(1, nacts)]
    levels = [F(0), F(1, 2), F(1)]
    capq = {g: {q: rng.choice(levels) for q in Qs} for g in ("obs", "stop")}
    manner = {(g, a): rng.choice([F(1), F(1), F(1, 2), F(0)]) for g in ("obs", "stop") for a in A}
    fz = {(t, z, a): rand_dist(rng, Z) for t in range(H) for z in Z for a in A}
    fq = {(t, q, z, a, m): rand_dist(rng, Qs) for t in range(H) for q in Qs for z in Z for a in A for m in M}
    mu = {(t, q, z): rand_dist(rng, M) for t in range(H) for q in Qs for z in Z}
    thetas = ("th0", "th1") if two_values else ("th0",)
    out = {(th, t, z, a): (F(0) if a == "null" else F(rng.randint(0, 4), 2))
           for th in ("th0", "th1") for t in range(H) for z in Z for a in A}
    rho = {(th, t, q, z): rand_dist(rng, list(thetas)) for th in thetas for t in range(H) for q in Qs for z in Z}
    rng2 = random.Random(seed * 7919 + 13)
    extra = [f"x{i}" for i in range(extra_acts)]
    for a in extra:
        for g in ("obs", "stop"):
            manner[(g, a)] = rng2.choice([F(1), F(1, 2), F(0)])
        for t in range(H):
            for z in Z:
                fz[(t, z, a)] = rand_dist(rng2, Z)
                for th in ("th0", "th1"):
                    out[(th, t, z, a)] = F(rng2.randint(0, 6), 2)
                for q in Qs:
                    for m in M:
                        fq[(t, q, z, a, m)] = rand_dist(rng2, Qs)
    allacts = A + extra
    eps_by = {"th0": {"obs": eps, "stop": eps}, "th1": {"obs": eps / 2, "stop": eps * 2}}

    def cap(g: str) -> Callable[[Hashable, Hashable, str], F]:
        return lambda q, z, a: capq[g][q] * manner[(g, a)] if a != "null" else capq[g][q]

    return PDWorld(
        H=H, Z=Z, Qs=Qs, M=M,
        acts=lambda t, z: allacts,
        null="null",
        listed=lambda a: F(0),
        fZ=lambda t, z, a: fz[(t, z, a)],
        fQ=lambda t, q, z, a, m: fq[(t, q, z, a, m)],
        mu=lambda t, q, z, a: mu[(t, q, z)],
        caps={g: cap(g) for g in ("obs", "stop")},
        eps=lambda th: eps_by[th],
        out=lambda th, t, z, a: out[(th, t, z, a)],
        thetas=thetas,
        rho=lambda th, t, q, z: rho[(th, t, q, z)],
    )
