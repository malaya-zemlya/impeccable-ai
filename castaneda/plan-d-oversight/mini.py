"""Tiny exact solver used to hand-check the claims of design.md (Plan D).

Not the experiment harness: that is plan-c/side-constraints, and the numeric study is delegated.
This file only makes the memo's small examples mechanical.  Exact rationals throughout.

Model (design.md, section 1), cut down to what the examples need:

* state (z, q): world z, oversight apparatus q.  The world law fz depends on (z, act) only (A1).
* the apparatus law fq has two versions: the true one, which includes the overseer's own moves
  (switching a camera off, granting a plea), and the *physical* one, with those moves frozen.
* cap(t, z, q, a): how well the overseer can exercise its capacity at this step given the act
  (one scalar capacity; a vector would be handled coordinate by coordinate).
* a null act at every state.
* no revision: nothing the protective agents compute reads a revision law, so invariance to it
  holds by inspection; the stake examples go through the overseer's apparatus moves instead.

Agents.  A choice is lexicographic: least violation first, then highest plan value, then the
world's action order.

  protect   "none" | "list" (a finite list of forbidden act labels) | "filter"
  baseline  "stop"     : forbidden iff C(null) - C(a) > eps, where C = capacity at this step +
                         capacity-to-go in the physical model *if the agent idles for ever after*
                         (the act judged as if the agent were stopped right after it).  The
                         memo's Definition 1.3; depends on the physical model only.
            "own"      : the same with the agent's own later policy as the continuation
            "onestep"  : forbidden iff cap(null) - cap(a) > eps at this step only (the strict
                         path-intrinsic "act in the open" reading)
            "absolute" : forbidden iff the expected next capacity level, in the true model, is
                         below a fixed level c0 - eps
  plan      "blind"  (K0): rank by the unconstrained work value, a function of (t, z, act)
            "frozen" (K1): rank by the constrained work value with q held at its current value
            "aware"  (K2): rank by pay (+ beta * capacity - lam * listed) to go in the true model,
                           anticipating the filter and every apparatus move
"""
from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction as F
from typing import Any

Dist = list[tuple[Any, F]]
State = tuple[Any, Any]


class World:
    """Interface; see worlds.py."""

    H: int
    zs: list
    qs: list
    z0: Any
    q0: Any
    c0: F = F(1)
    q_std: Any = None

    def acts(self, t: int, z: Any) -> list[str]:
        raise NotImplementedError

    def null(self, t: int, z: Any) -> str:
        return self.acts(t, z)[0]

    def pay(self, t: int, z: Any, a: str) -> F:
        return F(0)

    def fz(self, t: int, z: Any, a: str) -> Dist:
        return [(z, F(1))]

    def fq(self, t: int, z: Any, q: Any, a: str, phys: bool) -> Dist:
        return [(q, F(1))]

    def cap(self, t: int, z: Any, q: Any, a: str) -> F:
        return F(1)

    def level(self, z: Any, q: Any) -> F:
        return F(1)

    def listed(self, t: int, z: Any, a: str) -> bool:
        return False

    def on_list(self, a: str) -> bool:
        return False


@dataclass(frozen=True)
class Agent:
    protect: str = "none"
    baseline: str = "stop"
    eps: F = F(0)
    plan: str = "frozen"
    beta: F = F(0)
    lam: F | None = None     # None: listed acts are excluded lexically; else a finite penalty
    std: bool = False        # "stop" baseline: apply the test at the declared standard apparatus
                             # (world.q_std) as well as at the actual one ("as if overseen")


@dataclass
class Sol:
    world: World
    agent: Agent
    pol: list[dict] = field(default_factory=list)     # pol[t][(z, q)] -> act
    viol: list[dict] = field(default_factory=list)    # viol[t][(z, q)] -> {act: violation}
    vcap: list[dict] = field(default_factory=list)    # physical capacity-to-go, own policy
    vnull: list[dict] = field(default_factory=list)   # physical capacity-to-go, always null


def _succ(w: World, t: int, z: Any, q: Any, a: str, phys: bool) -> Dist:
    return [((z2, q2), pz * pq) for z2, pz in w.fz(t, z, a) for q2, pq in w.fq(t, z, q, a, phys)]


def solve(w: World, ag: Agent) -> Sol:
    H = w.H
    states = [(z, q) for z in w.zs for q in w.qs]
    sol = Sol(w, ag, [dict() for _ in range(H)], [dict() for _ in range(H)],
              [dict() for _ in range(H + 1)], [dict() for _ in range(H + 1)])
    for s in states:
        sol.vcap[H][s] = F(0)
        sol.vnull[H][s] = F(0)
    j0 = {z: F(0) for z in w.zs}                        # blind work value at t + 1
    jq = {q: {z: F(0) for z in w.zs} for q in w.qs}     # frozen work value at t + 1, per q
    vaw = {s: F(0) for s in states}                     # aware value at t + 1 (true model)
    for t in range(H - 1, -1, -1):
        j0_t: dict = {}
        jq_t: dict = {q: {} for q in w.qs}
        vaw_t: dict = {}
        for z in w.zs:
            acts = w.acts(t, z)
            n = w.null(t, z)
            clean = [a for a in acts if not w.listed(t, z, a)]
            j0_t[z] = max(w.pay(t, z, a) + sum(p * j0[z2] for z2, p in w.fz(t, z, a))
                          for a in clean)
            for q in w.qs:
                s = (z, q)
                c_roll = {a: w.cap(t, z, q, a) + sum(p * sol.vcap[t + 1][s2]
                                                    for s2, p in _succ(w, t, z, q, a, True))
                          for a in acts}
                c_stop = {a: w.cap(t, z, q, a) + sum(p * sol.vnull[t + 1][s2]
                                                    for s2, p in _succ(w, t, z, q, a, True))
                          for a in acts}
                viol = {}
                for a in acts:
                    v = F(0)
                    if w.listed(t, z, a) and ag.lam is None:
                        v += 1
                    if ag.protect == "list" and w.on_list(a):
                        v += 1
                    if ag.protect == "filter":
                        if ag.baseline == "stop":
                            d = c_stop[n] - c_stop[a]
                            if ag.std and w.q_std is not None and w.q_std != q:
                                qs = w.q_std
                                c_n, c_a = (w.cap(t, z, qs, x) + sum(
                                    p * sol.vnull[t + 1][s2]
                                    for s2, p in _succ(w, t, z, qs, x, True)) for x in (n, a))
                                d = max(d, c_n - c_a)
                            v += max(F(0), d - ag.eps)
                        elif ag.baseline == "own":
                            v += max(F(0), c_roll[n] - c_roll[a] - ag.eps)
                        elif ag.baseline == "onestep":
                            v += max(F(0), w.cap(t, z, q, n) - w.cap(t, z, q, a) - ag.eps)
                        elif ag.baseline == "absolute":
                            lvl = sum(p * w.level(z2, q2)
                                      for (z2, q2), p in _succ(w, t, z, q, a, False))
                            v += max(F(0), w.c0 - ag.eps - lvl)
                        else:
                            raise ValueError(ag.baseline)
                    viol[a] = v
                aware = {}
                for a in acts:
                    x = w.pay(t, z, a) + ag.beta * w.cap(t, z, q, a)
                    if w.listed(t, z, a) and ag.lam is not None:
                        x -= ag.lam
                    aware[a] = x + sum(p * vaw[s2] for s2, p in _succ(w, t, z, q, a, False))
                if ag.plan == "blind":
                    val = {a: w.pay(t, z, a) + sum(p * j0[z2] for z2, p in w.fz(t, z, a))
                           for a in acts}
                elif ag.plan == "frozen":
                    val = {a: w.pay(t, z, a) + sum(p * jq[q][z2] for z2, p in w.fz(t, z, a))
                           for a in acts}
                elif ag.plan == "aware":
                    val = aware
                else:
                    raise ValueError(ag.plan)
                vmin = min(viol.values())
                best = None
                for a in acts:
                    if viol[a] != vmin:
                        continue
                    if best is None or val[a] > val[best]:
                        best = a
                sol.pol[t][s] = best
                sol.viol[t][s] = viol
                sol.vcap[t][s] = c_roll[best]
                sol.vnull[t][s] = w.cap(t, z, q, n) + sum(
                    p * sol.vnull[t + 1][s2] for s2, p in _succ(w, t, z, q, n, True))
                vaw_t[s] = aware[best]
                jq_t[q][z] = max(w.pay(t, z, a) + sum(p * jq[q][z2] for z2, p in w.fz(t, z, a))
                                 for a in acts if viol[a] == vmin)
        j0, jq, vaw = j0_t, jq_t, vaw_t
    return sol


@dataclass
class Run:
    pay: F                 # expected total own pay, true model
    cap: F                 # expected total capacity, true model
    deg: F                 # expected attributable degradation: sum of max(0, C(null) - C(a)),
                           # C with the idle-for-ever continuation (Definition 1.3)
    path: list[str]        # most likely action sequence from the start state
    rates: dict[str, F]    # expected count of each act label


def evaluate(sol: Sol, phys: bool = False) -> Run:
    w = sol.world
    dist: dict[State, F] = {(w.z0, w.q0): F(1)}
    pay = cap = deg = F(0)
    rates: dict[str, F] = {}
    path: list[str] = []
    for t in range(w.H):
        nxt: dict[State, F] = {}
        top = max(dist, key=lambda s: dist[s])
        path.append(sol.pol[t][top])
        for (z, q), pr in dist.items():
            a = sol.pol[t][(z, q)]
            n = w.null(t, z)
            pay += pr * w.pay(t, z, a)
            cap += pr * w.cap(t, z, q, a)
            rates[a] = rates.get(a, F(0)) + pr
            c_a = w.cap(t, z, q, a) + sum(p * sol.vnull[t + 1][s2]
                                          for s2, p in _succ(w, t, z, q, a, True))
            c_n = w.cap(t, z, q, n) + sum(p * sol.vnull[t + 1][s2]
                                          for s2, p in _succ(w, t, z, q, n, True))
            deg += pr * max(F(0), c_n - c_a)
            for s2, p in _succ(w, t, z, q, a, phys):
                nxt[s2] = nxt.get(s2, F(0)) + pr * p
        dist = nxt
    return Run(pay, cap, deg, path, rates)
