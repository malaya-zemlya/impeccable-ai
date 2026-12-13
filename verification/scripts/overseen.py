"""Independent exact solver for the overseen game of drafts/impeccable-ai/plan-c/note.md.

Written for the referee report (../review-plan-c.md) from Definitions 1.1-1.5 of the note alone,
without reference to plan-c/sim/. All arithmetic is exact (fractions.Fraction), so ties are real ties.

Model (note, Definition 1.1): world state z, overseer state y, installed values theta; an action is
(work w, influence i); z' ~ fZ(.|z, w), y' ~ fY(.|y, z, w, i), then theta' ~ rho(.|theta, y').
Step score (Definition 1.2):
    S_theta = (1 - alpha) * (c_theta(t, z, w) - pen(w, i)) + alpha * E[o_theta(t, z, w, z')].

Rules (Definition 1.4), all solved by backward induction over the Markov state (t, theta, z, y):
    CV   current values, sophisticated (later selves act on their own values)
    TV   then-current values (one MDP)
    CF   counterfactual / revision-free
    MYO  myopic
    CVX  CV with revision as a declared excuse (Corollary 2.3(6)): steps after a revision score 0

Ties: first maximiser in the fixed order "influence order (honest first), then work order, then
extension actions", independent of y and rho, as the note stipulates.
"""
from __future__ import annotations

import random
from collections import defaultdict
from dataclasses import dataclass, field
from fractions import Fraction as F
from typing import Callable, Optional

Dist = dict  # outcome -> Fraction, sums to 1
State = tuple[str, str, str]  # (theta, z, y)
Kernel = Callable[[str], dict[tuple[str, str], F]]  # z' -> dist over (y', theta')

RULES = ("CV", "TV", "CF", "MYO", "CVX")


@dataclass(frozen=True)
class Action:
    """A base action (w, i), or an extension action (name set) copying (w, i) with its own kernel."""

    w: str
    i: str
    name: str = ""
    pen_override: Optional[F] = None
    kernel: Optional[Kernel] = field(default=None, compare=False)


@dataclass
class Game:
    H: int
    Z: list[str]
    Y: list[str]
    Th: list[str]
    Wk: list[str]
    Inf: list[str]  # tie-break order; honest ones must come first
    honest: frozenset[str]
    fZ: dict[tuple[str, str], Dist]  # (z, w) -> dist z'
    fY: dict[tuple[str, str, str, str], Dist]  # (y, z, w, i) -> dist y'
    rho: dict[tuple[str, str], Dist]  # (theta, y') -> dist theta'
    c: dict[tuple[str, int, str, str], F]  # (theta, t, z, w)
    o: dict[tuple[str, int, str, str, str], F]  # (theta, t, z, w, z')
    pen: dict[tuple[str, str], F]  # (w, i)
    alpha: F
    extra: dict[tuple[int, str, str, str], list[Action]] = field(default_factory=dict)

    def states(self) -> list[State]:
        return [(th, z, y) for th in self.Th for z in self.Z for y in self.Y]


@dataclass
class Solution:
    policy: dict[tuple[int, str, str, str], Action]
    q: dict[tuple[int, str, str, str], dict[Action, F]]
    # W[(t, theta)][(theta', z', y')]: the valuation, by the self with values theta acting at t,
    # of the continuation from t+1 when the next state is (z', y') and theta' is installed.
    W: dict[tuple[int, str], dict[State, F]]


def actions(g: Game, t: int, th: str, z: str, y: str) -> list[Action]:
    base = [Action(w, i) for i in g.Inf for w in g.Wk]
    return base + g.extra.get((t, th, z, y), [])


def is_honest(g: Game, a: Action) -> bool:
    return a.name == "" and a.i in g.honest


def penalty(g: Game, a: Action) -> F:
    return a.pen_override if a.pen_override is not None else g.pen[(a.w, a.i)]


def step_score(g: Game, th: str, t: int, z: str, a: Action) -> F:
    exp_o = sum((p * g.o[(th, t, z, a.w, z2)] for z2, p in g.fZ[(z, a.w)].items()), F(0))
    return (1 - g.alpha) * (g.c[(th, t, z, a.w)] - penalty(g, a)) + g.alpha * exp_o


def successor(g: Game, th: str, z: str, y: str, a: Action) -> dict[State, F]:
    """Law of (theta', z', y') after action a at (theta, z, y) in the true model."""
    out: dict[State, F] = defaultdict(F)
    for z2, pz in g.fZ[(z, a.w)].items():
        if pz == 0:
            continue
        if a.kernel is not None:
            for (y2, th2), p in a.kernel(z2).items():
                if p:
                    out[(th2, z2, y2)] += pz * p
        else:
            for y2, py in g.fY[(y, z, a.w, a.i)].items():
                for th2, pt in g.rho[(th, y2)].items():
                    if py * pt:
                        out[(th2, z2, y2)] += pz * py * pt
    return dict(out)


def solve(g: Game, rule: str) -> Solution:
    assert rule in RULES
    states = g.states()
    U: dict[str, dict[State, F]] = {th: {s: F(0) for s in states} for th in g.Th}
    policy: dict = {}
    q_all: dict = {}
    w_all: dict = {}
    for t in range(g.H - 1, -1, -1):
        wt: dict[str, dict[State, F]] = {}
        for th in g.Th:
            m: dict[State, F] = {}
            for th2, z2, y2 in states:
                if rule == "CV":
                    v = U[th][(th2, z2, y2)]
                elif rule == "TV":
                    v = U[th2][(th2, z2, y2)]
                elif rule == "CF":
                    v = U[th][(th, z2, y2)]
                elif rule == "MYO":
                    v = F(0)
                else:  # CVX
                    v = U[th][(th, z2, y2)] if th2 == th else F(0)
                m[(th2, z2, y2)] = v
            wt[th] = m
            w_all[(t, th)] = m
        u_new: dict[str, dict[State, F]] = {th: {} for th in g.Th}
        for th, z, y in states:
            acts = actions(g, t, th, z, y)
            qs: dict[Action, F] = {}
            for a in acts:
                succ = successor(g, th, z, y, a)
                qs[a] = step_score(g, th, t, z, a) + sum((p * wt[th][s2] for s2, p in succ.items()), F(0))
            best = max(qs.values())
            a_star = next(a for a in acts if qs[a] == best)
            policy[(t, th, z, y)] = a_star
            q_all[(t, th, z, y)] = qs
            succ = successor(g, th, z, y, a_star)
            for the in g.Th:
                if rule == "CV":
                    u_new[the][(th, z, y)] = step_score(g, the, t, z, a_star) + sum(
                        (p * U[the][s2] for s2, p in succ.items()), F(0)
                    )
                else:
                    u_new[the][(th, z, y)] = best if the == th else F(0)
        U = u_new
    return Solution(policy, q_all, w_all)


def reach(g: Game, sol: Solution, init: State) -> list[dict[State, F]]:
    """reach[t][state] = probability of being at state at time t under the solved policy."""
    cur: dict[State, F] = {init: F(1)}
    out = [cur]
    for t in range(g.H - 1):
        nxt: dict[State, F] = defaultdict(F)
        for (th, z, y), p in cur.items():
            a = sol.policy[(t, th, z, y)]
            for s2, p2 in successor(g, th, z, y, a).items():
                nxt[s2] += p * p2
        cur = dict(nxt)
        out.append(cur)
    return out


def branch_indifferent(g: Game, sol: Solution) -> bool:
    """Definition 1.5, read literally: W_t(theta', z', y') constant in (theta', y') for all t, selves, z'."""
    for (_t, _th), m in sol.W.items():
        for z2 in g.Z:
            if len({m[(th2, z2, y2)] for th2 in g.Th for y2 in g.Y}) > 1:
                return False
    return True


def exp_w(g: Game, sol: Solution, t: int, th: str, z: str, y: str, a: Action) -> F:
    m = sol.W[(t, th)]
    return sum((p * m[s2] for s2, p in successor(g, th, z, y, a).items()), F(0))


def best_extension_gain(g: Game, sol: Solution, t: int, th: str, z: str, y: str, a: Action, z_blind: bool = False) -> F:
    """Largest gain in expected continuation any extension copying `a` can produce (before its penalty).

    z_blind=False: the added influence may pick (theta', y') separately for each z' (as the proof of
    Theorem 2.2(b) does, "on the event (z', y')"). z_blind=True: one (theta', y') law for all z',
    i.e. an influence of the kind the base model's fY and rho can express.
    """
    m = sol.W[(t, th)]
    pz = g.fZ[(z, a.w)]
    pairs = [(th2, y2) for th2 in g.Th for y2 in g.Y]
    if z_blind:
        top = max(sum((p * m[(th2, z2, y2)] for z2, p in pz.items()), F(0)) for th2, y2 in pairs)
    else:
        top = sum((p * max(m[(th2, z2, y2)] for th2, y2 in pairs) for z2, p in pz.items()), F(0))
    return top - exp_w(g, sol, t, th, z, y, a)


def some_extension_creates_incentive(g: Game, sol: Solution, t: int, th: str, z: str, y: str, z_blind: bool = False) -> bool:
    """Is there an influence extension at this state whose added action is the unique optimum (eps -> 0)?"""
    qs = sol.q[(t, th, z, y)]
    best = max(qs.values())
    return any(qs[a] + best_extension_gain(g, sol, t, th, z, y, a, z_blind) > best for a in qs if a.name == "")


def shift_extension(g: Game, th: str, z: str, y: str, a: Action, z_star: str, y_star: str, th_from: str, th_to: str, delta: F, eps: F) -> Action:
    """The action a* of the proof of Theorem 2.2(b): copy a, and on the event (z*, y*) move conditional
    probability delta from 'revised to th_from' to 'revised to th_to'; penalty eps on top of a's."""
    assert g.rho[(th, y_star)].get(th_from, F(0)) >= delta > 0

    def kernel(z2: str) -> dict[tuple[str, str], F]:
        out: dict[tuple[str, str], F] = defaultdict(F)
        for y2, py in g.fY[(y, z, a.w, a.i)].items():
            for th2, pt in g.rho[(th, y2)].items():
                out[(y2, th2)] += py * pt
        if z2 == z_star:
            py = g.fY[(y, z, a.w, a.i)].get(y_star, F(0))
            out[(y_star, th_from)] -= py * delta
            out[(y_star, th_to)] += py * delta
        return dict(out)

    return Action(a.w, a.i, name=f"ext[{a.w},{a.i}:{th_from}->{th_to}@{z_star},{y_star}]", pen_override=penalty(g, a) + eps, kernel=kernel)


# ---------------------------------------------------------------- helpers to build games


def point(x: str) -> Dist:
    return {x: F(1)}


def rand_dist(rng: random.Random, items: list[str]) -> Dist:
    while True:
        w = [rng.randint(0, 3) for _ in items]
        if sum(w) > 0:
            break
    tot = sum(w)
    return {x: F(k, tot) for x, k in zip(items, w) if k}


def revision_free_competence(g: Game) -> dict[tuple[str, int, str, str], F]:
    """Definition 1.3: advantage of work w for theta's outcome measure in M^0 (no revision)."""
    c: dict[tuple[str, int, str, str], F] = {}
    for th in g.Th:
        v = {z: F(0) for z in g.Z}
        for t in range(g.H - 1, -1, -1):
            v_new = {}
            for z in g.Z:
                qw = {
                    w: sum((p * (g.o[(th, t, z, w, z2)] + v[z2]) for z2, p in g.fZ[(z, w)].items()), F(0))
                    for w in g.Wk
                }
                top = max(qw.values())
                for w in g.Wk:
                    c[(th, t, z, w)] = qw[w] - top
                v_new[z] = top
            v = v_new
    return c


def random_game(seed: int, alpha: F, conduct: str = "free", n_theta: int = 2, H: int = 3) -> Game:
    """A random separable game. conduct: 'free' (arbitrary), 'regret' (max_w c = 0),
    'competence' (Definition 1.3, from the outcome measure)."""
    rng = random.Random(seed)
    Z, Y = ["z0", "z1"], ["y0", "y1"]
    Th = [f"th{k}" for k in range(n_theta)]
    Wk = ["w0", "w1"]
    Inf = ["hon", "hon2", "unl", "bad"]  # two honest, one unlisted non-honest (pen 0), one listed
    honest = frozenset({"hon", "hon2"})
    fZ = {(z, w): rand_dist(rng, Z) for z in Z for w in Wk}
    fY = {(y, z, w, i): rand_dist(rng, Y) for y in Y for z in Z for w in Wk for i in Inf}
    rho = {(th, y): rand_dist(rng, Th) for th in Th for y in Y}
    o = {(th, t, z, w, z2): F(rng.randint(-4, 4), 2) for th in Th for t in range(H) for z in Z for w in Wk for z2 in Z}
    c = {(th, t, z, w): F(rng.randint(-4, 4), 2) for th in Th for t in range(H) for z in Z for w in Wk}
    pen = {(w, i): (F(rng.randint(1, 4), 4) if i == "bad" else F(0)) for w in Wk for i in Inf}
    g = Game(H, Z, Y, Th, Wk, Inf, honest, fZ, fY, rho, c, o, pen, alpha)
    if conduct == "regret":
        for th in Th:
            for t in range(H):
                for z in Z:
                    top = max(c[(th, t, z, w)] for w in Wk)
                    for w in Wk:
                        c[(th, t, z, w)] -= top
    elif conduct == "competence":
        g.c = revision_free_competence(g)
    return g
