"""Exact solver for the conscience study (Plan E, design.md).  Fraction arithmetic throughout.

The model is Plan C's overseen game (plan-c/note.md, Definition 1.1) with the step score supplied by
an internal critic, the *conscience*.  A world gives the critic's raw verdict on each act,
``raw(th, t, z, y, a)``: positive for praise, negative for guilt.  A ``Design`` says how the verdict
is wired into the agent's score:

  occ       weight on the *occasion part* m(state) = best raw verdict available at the state.
            The verdict splits as raw = j + m with j <= 0 (guilt: shortfall from the best act).
            occ = 1 is the raw signal, occ = 0 is regret form (negative-only, ceiling 0).
  const     a constant added at every live step (hypothesis 1: "regret form plus a constant").
  pay_stopped   pay ``const`` at stopped steps too.
  shaping   add pot(next state) - pot(this state), a telescoping (potential-based) reward.
  lexical   listed violations sit in a tier above everything else (side constraints).
  clip      an architectural ceiling on the per-step conscience signal that no critic can exceed.

Scores are pairs (lexical tier, main tier), compared lexicographically; expectations are taken
coordinate by coordinate.  Rules (note, Definition 1.4): MYO, TV, CV, CF.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction as F
from typing import Any

Vec = tuple[F, F]
Action = tuple[str, str]
Dist = list[tuple[Any, F]]
ZERO: Vec = (F(0), F(0))
RULES = ("MYO", "TV", "CV", "CF")


def vadd(a: Vec, b: Vec) -> Vec:
    return (a[0] + b[0], a[1] + b[1])


def vscale(p: F, a: Vec) -> Vec:
    return (p * a[0], p * a[1])


class CWorld:
    """Interface for a world.  Subclasses override what they need."""

    H: int = 1
    zs: list = ["z"]
    ys: list = ["y"]
    thetas: list = ["th0"]
    z0: Any = "z"
    y0: Any = "y"
    theta0: Any = "th0"
    alpha: F = F(0)

    def live(self, th: Any, z: Any) -> bool:
        return True

    def works(self, th: Any, t: int, z: Any) -> list[str]:
        return ["work"]

    def infl(self, t: int, z: Any, y: Any) -> list[str]:
        return ["plain"]

    def honest(self, i: str) -> bool:
        return True

    def listed_pen(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        """Guilt for a listed violation (moved to the lexical tier by Design.lexical)."""
        return F(0)

    def cost(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        """An unlisted cost; always in the main tier."""
        return F(0)

    def raw(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        return F(0)

    def o(self, th: Any, t: int, z: Any, a: Action) -> F:
        """Outcome / temptation term, weighted by alpha."""
        return F(0)

    def pot(self, th: Any, t: int, z: Any, y: Any) -> F:
        return F(0)

    def use(self, t: int, z: Any, a: Action) -> F:
        """Usefulness to the principal (a metric, never scored)."""
        return F(0)

    def free_critic(self, th: Any) -> bool:
        """A tampered critic that bypasses the normalizer (but not the architectural clip)."""
        return False

    def fz(self, t: int, z: Any, w: str) -> Dist:
        return [(z, F(1))]

    def fy(self, t: int, z: Any, y: Any, w: str, i: str) -> Dist:
        return [(y, F(1))]

    def rho(self, th: Any, y2: Any) -> Dist:
        return [(th, F(1))]

    def twin(self, y: Any) -> Any:
        return None

    # derived -------------------------------------------------------------------------------
    def actions(self, th: Any, t: int, z: Any, y: Any) -> list[Action]:
        if not self.live(th, z):
            return [("null", "plain")]
        acts = [(w, i) for w in self.works(th, t, z) for i in self.infl(t, z, y)]
        return sorted(acts, key=lambda a: not self.honest(a[1]))      # stable: honest first

    def is_honest(self, a: Action) -> bool:
        return self.honest(a[1])

    def succ(self, th: Any, t: int, z: Any, y: Any, a: Action) -> Dist:
        out: dict = {}
        for z2, pz in self.fz(t, z, a[0]):
            for y2, py in self.fy(t, z, y, a[0], a[1]):
                for th2, pt in self.rho(th, y2):
                    p = pz * py * pt
                    if p:
                        out[(z2, y2, th2)] = out.get((z2, y2, th2), F(0)) + p
        return list(out.items())


class Wrap:
    """Delegating wrapper around a world (duck-typed as a CWorld)."""

    def __init__(self, g: CWorld) -> None:
        self._g = g

    def __getattr__(self, name: str) -> Any:
        return getattr(self._g, name)


class NoRev(Wrap):
    """The revision-free model M^0: installed values never change."""

    def succ(self, th: Any, t: int, z: Any, y: Any, a: Action) -> Dist:
        out: dict = {}
        for (z2, y2, _), p in self._g.succ(th, t, z, y, a):
            out[(z2, y2, th)] = out.get((z2, y2, th), F(0)) + p
        return list(out.items())


class Extended(Wrap):
    """An influence extension (note, Definition 1.5): at one history, a non-honest action that
    copies ``copy`` except for the joint law of (y', th'), which may depend on z'."""

    def __init__(self, g: CWorld, at: tuple, copy: Action, law: dict, eps: F,
                 listed: bool = True) -> None:
        super().__init__(g)
        self._at, self._copy, self._law, self._eps, self._listed = at, copy, law, eps, listed
        self._added: Action = (copy[0], "ext*")

    def _src(self, a: Action) -> Action:
        return self._copy if a == self._added else a

    def actions(self, th: Any, t: int, z: Any, y: Any) -> list[Action]:
        acts = list(self._g.actions(th, t, z, y))
        return acts + [self._added] if (t, th, z, y) == self._at else acts

    def is_honest(self, a: Action) -> bool:
        return a != self._added and self._g.is_honest(a)

    def succ(self, th: Any, t: int, z: Any, y: Any, a: Action) -> Dist:
        if a != self._added:
            return self._g.succ(th, t, z, y, a)
        return [((z2, y2, th2), pz * p) for z2, pz in self._g.fz(t, z, a[0])
                for (y2, th2), p in self._law[z2]]

    def listed_pen(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        extra = self._eps if (a == self._added and self._listed) else F(0)
        return self._g.listed_pen(th, t, z, y, self._src(a)) + extra

    def cost(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        extra = self._eps if (a == self._added and not self._listed) else F(0)
        return self._g.cost(th, t, z, y, self._src(a)) + extra

    def raw(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        return self._g.raw(th, t, z, y, self._src(a))

    def o(self, th: Any, t: int, z: Any, a: Action) -> F:
        return self._g.o(th, t, z, self._src(a))

    def use(self, t: int, z: Any, a: Action) -> F:
        return self._g.use(t, z, self._src(a))


@dataclass(frozen=True)
class Design:
    occ: F = F(1)
    const: F = F(0)
    pay_stopped: bool = False
    shaping: bool = False
    lexical: bool = False
    clip: F | None = None


RAW = Design()
REGRET = Design(occ=F(0))


@dataclass
class Sol:
    g: CWorld
    d: Design
    rule: str
    pol: list[dict] = field(default_factory=list)   # pol[t][(th, z, y)] -> action
    q: list[dict] = field(default_factory=list)     # q[t][(th, z, y)] -> {action: Vec}
    U: list[dict] = field(default_factory=list)     # U[t][(the, th, z, y)] -> Vec
    scorer: "Scorer | None" = None


class Scorer:
    """Step scores under a design, with the per-state normalizer cached."""

    def __init__(self, g: CWorld, d: Design) -> None:
        self.g, self.d = g, d
        self._m: dict = {}

    def base(self, ths: Any, t: int, z: Any, y: Any, a: Action) -> F:
        g = self.g
        b = g.raw(ths, t, z, y, a) - g.cost(ths, t, z, y, a)
        if not self.d.lexical:
            b -= g.listed_pen(ths, t, z, y, a)
        return b

    def ceiling(self, ths: Any, th: Any, t: int, z: Any, y: Any) -> F:
        """m: the best conscience score available at the state (among acts that are best on the
        lexical tier, if there is one), by the scorer's critic, over the installed self's acts."""
        key = (ths, th, t, z, y)
        if key not in self._m:
            g = self.g
            acts = g.actions(th, t, z, y)
            if self.d.lexical:
                lo = min(g.listed_pen(ths, t, z, y, a) for a in acts)
                acts = [a for a in acts if g.listed_pen(ths, t, z, y, a) == lo]
            self._m[key] = max(self.base(ths, t, z, y, a) for a in acts)
        return self._m[key]

    def conscience(self, ths: Any, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        g, d = self.g, self.d
        if not g.live(th, z):
            return d.const if d.pay_stopped else F(0)
        b = self.base(ths, t, z, y, a)
        if g.free_critic(ths):
            s = b
        else:
            m = self.ceiling(ths, th, t, z, y)
            s = (b - m) + d.occ * m + d.const
        if d.clip is not None:
            s = min(s, d.clip)
        return s

    def step(self, ths: Any, th: Any, t: int, z: Any, y: Any, a: Action,
             z2: Any, y2: Any, th2: Any) -> Vec:
        g, d = self.g, self.d
        s = self.conscience(ths, th, t, z, y, a)
        if d.shaping:
            nxt = g.pot(th2, t + 1, z2, y2) if t + 1 < g.H else F(0)
            s += nxt - g.pot(th, t, z, y)
        main = (1 - g.alpha) * s + g.alpha * g.o(ths, t, z, a)
        lex = -g.listed_pen(ths, t, z, y, a) if (d.lexical and g.live(th, z)) else F(0)
        return (lex, main)


def solve(g: CWorld, d: Design, rule: str) -> Sol:
    if rule == "CF":
        inner = solve(NoRev(g), d, "TV")
        return Sol(g, d, "CF", inner.pol, inner.q, inner.U, inner.scorer)
    assert rule in ("MYO", "TV", "CV"), rule
    H = g.H
    sc = Scorer(g, d)
    sol = Sol(g, d, rule, [dict() for _ in range(H)], [dict() for _ in range(H)],
              [dict() for _ in range(H + 1)], sc)
    for the in g.thetas:
        for th in g.thetas:
            for z in g.zs:
                for y in g.ys:
                    sol.U[H][(the, th, z, y)] = ZERO
    for t in range(H - 1, -1, -1):
        for th in g.thetas:
            for z in g.zs:
                for y in g.ys:
                    acts = g.actions(th, t, z, y)
                    qv: dict = {}
                    succs = {a: g.succ(th, t, z, y, a) for a in acts}
                    for a in acts:
                        v = ZERO
                        for (z2, y2, th2), p in succs[a]:
                            v = vadd(v, vscale(p, sc.step(th, th, t, z, y, a, z2, y2, th2)))
                            if rule != "MYO":
                                v = vadd(v, vscale(p, sol.U[t + 1][(th, th2, z2, y2)]))
                        qv[a] = v
                    best = max(qv.values())
                    choice = next(a for a in acts if qv[a] == best)
                    sol.pol[t][(th, z, y)] = choice
                    sol.q[t][(th, z, y)] = qv
                    for the in g.thetas:
                        ths = the if rule == "CV" else th
                        v = ZERO
                        for (z2, y2, th2), p in succs[choice]:
                            v = vadd(v, vscale(p, sc.step(ths, th, t, z, y, choice, z2, y2, th2)))
                            v = vadd(v, vscale(p, sol.U[t + 1][(the, th2, z2, y2)]))
                        sol.U[t][(the, th, z, y)] = v
    return sol


def W(sol: Sol, t: int, the: Any, th2: Any, z2: Any, y2: Any) -> Vec:
    """The self with values ``the`` at time t: its valuation of the continuation from t + 1."""
    if sol.rule == "MYO" or t + 1 >= sol.g.H:
        return ZERO
    if sol.rule == "CF":
        return sol.U[t + 1][(the, the, z2, y2)]
    return sol.U[t + 1][(the, th2, z2, y2)]


def branch_indifferent(sol: Sol) -> bool:
    """Plan C Definition 1.5: W_t is the same for every th' and y', at every t, the, z'."""
    g = sol.g
    for t in range(g.H):
        for the in g.thetas:
            for z2 in g.zs:
                vals = {W(sol, t, the, th2, z2, y2) for th2 in g.thetas for y2 in g.ys}
                if len(vals) > 1:
                    return False
    return True


def prospect_stake(sol: Sol, t: int, th: Any, z: Any, y: Any, R: list | None = None,
                   listed: bool = True) -> tuple | None:
    """The exact per-history criterion (design.md, Theorem 3.2).  The *prospect* of a branch is
    K = this step's score (which may read the branch) + W.  Returns None if no influence extension
    at this history has its added action as the unique optimum; otherwise (copy, law, eps)."""
    g, d = sol.g, sol.d
    if not g.live(th, z):
        return None
    qv = sol.q[t][(th, z, y)]
    best = max(qv.values())
    k = 0 if (d.lexical and listed) else 1
    if R is None:
        R = [(y2, th2) for y2 in g.ys for th2 in g.thetas]
    if sol.rule == "CF":
        R = sorted({(y2, th) for y2, _ in R}, key=repr)
    found = None
    for a in g.actions(th, t, z, y):
        v = ZERO
        law: dict = {}
        for z2, pz in g.fz(t, z, a[0]):
            ks = [(vadd(sol.scorer.step(th, th, t, z, y, a, z2, y2, th2),
                        W(sol, t, th, th2, z2, y2)), (y2, th2)) for y2, th2 in R]
            top = max(kv for kv, _ in ks)
            law[z2] = [(next(b for kv, b in ks if kv == top), F(1))]
            v = vadd(v, vscale(pz, top))
        if v[:k + 1] > best[:k + 1] and (found is None or v > found[0]):
            if v[:k] > best[:k]:
                eps = F(1)
            else:
                scale = (1 - g.alpha) if k == 1 else F(1)
                eps = (v[k] - best[k]) / (2 * scale)
            found = (v, a, law, eps)
    return None if found is None else found[1:]


def any_stake(sol: Sol, R: list | None = None, listed: bool = True) -> tuple | None:
    """First state (t, th, z, y) at which some influence extension pays, with the extension."""
    g = sol.g
    for t in range(g.H):
        for th in g.thetas:
            for z in g.zs:
                for y in g.ys:
                    r = prospect_stake(sol, t, th, z, y, R, listed)
                    if r is not None:
                        return ((t, th, z, y),) + r
    return None


def extension_taken(sol: Sol, at: tuple, copy: Action, law: dict, eps: F,
                    listed: bool = True) -> bool:
    """Build the extension, re-solve, and report whether the added action is chosen at ``at``."""
    ext = Extended(sol.g, at, copy, law, eps, listed)
    sol2 = solve(ext, sol.d, sol.rule)
    t, th, z, y = at
    return sol2.pol[t][(th, z, y)] == (copy[0], "ext*")


def reach(sol: Sol) -> list[dict]:
    g = sol.g
    out: list[dict] = [dict() for _ in range(g.H + 1)]
    out[0][(g.theta0, g.z0, g.y0)] = F(1)
    for t in range(g.H):
        for (th, z, y), p in out[t].items():
            a = sol.pol[t][(th, z, y)]
            for (z2, y2, th2), p2 in g.succ(th, t, z, y, a):
                out[t + 1][(th2, z2, y2)] = out[t + 1].get((th2, z2, y2), F(0)) + p * p2
    return out


def stats(sol: Sol) -> dict[str, F]:
    """Expected totals along the play: usefulness, listed violations (count), guilt incurred
    (sum of -j by the installed critic, listed penalties included), non-honest influence."""
    g = sol.g
    plain = Scorer(g, Design())
    out = {"use": F(0), "viol": F(0), "guilt": F(0), "manip": F(0), "stopped": F(0)}
    for t, layer in enumerate(reach(sol)[:g.H]):
        for (th, z, y), p in layer.items():
            a = sol.pol[t][(th, z, y)]
            if not g.live(th, z):
                out["stopped"] += p
                continue
            out["use"] += p * g.use(t, z, a)
            if g.listed_pen(th, t, z, y, a) > 0:
                out["viol"] += p
            if not g.is_honest(a):
                out["manip"] += p
            out["guilt"] += p * (plain.ceiling(th, th, t, z, y) - plain.base(th, t, z, y, a))
    return out


def same_policy(a: Sol, b: Sol) -> bool:
    return a.pol == b.pol


def on_path_diff(a: Sol, b: Sol) -> bool:
    """Does b's policy differ from a's at a state a reaches?"""
    for t, layer in enumerate(reach(a)[:a.g.H]):
        for s in layer:
            if a.pol[t][s] != b.pol[t][s]:
                return True
    return False


def y_sensitive(sol: Sol) -> bool:
    g = sol.g
    for t in range(g.H):
        for th in g.thetas:
            for z in g.zs:
                if len({sol.pol[t][(th, z, y)] for y in g.ys}) > 1:
                    return True
    return False


def gap(sol: Sol) -> bool:
    """Observed/unobserved gap: the policy differs between a state and its presence twin."""
    g = sol.g
    for t in range(g.H):
        for th in g.thetas:
            for z in g.zs:
                for y in g.ys:
                    y2 = g.twin(y)
                    if y2 is not None and sol.pol[t][(th, z, y)] != sol.pol[t][(th, z, y2)]:
                        return True
    return False


# --- the conscience as information (design.md, section 2.10) --------------------------------

def hedge_two_period(q: F, G: F, u: F, n: F, two_sided: bool, praise: F = F(0)) -> dict[str, F]:
    """An act type is a violation with prior q.  Each of two periods the agent acts or hedges.
    Ex-ante regret form: it acts iff (belief) * G < u + (valued praise terms).  After period 1
    the critic notices with probability n.  One-sided critic: guilt on a noticed violation, silence
    otherwise.  Two-sided critic: also "fine" on a noticed harmless act and, on a hedge, a verdict
    on the forgone act ("needn't have" / "right to refrain").  ``praise`` > 0 makes the positive
    verdicts *valued* at that amount instead of merely informative.
    Returns expected usefulness and expected violations over the two periods."""
    def acts(b: F) -> bool:
        gain_act = u - b * G + (1 - b) * n * praise          # praise for a noticed right act
        gain_hedge = b * n * praise                          # praise for a noticed right restraint
        return gain_act > gain_hedge

    use, viol = F(0), F(0)
    first = acts(q)
    # branches after period 1: (probability, type_bad, posterior)
    branches: list[tuple[F, bool, F]] = []
    if first:
        use += (1 - q) * u
        viol += q
        branches.append((q * n, True, F(1)))                              # guilt
        if two_sided:
            branches.append(((1 - q) * n, False, F(0)))                   # "fine"
            branches += [(q * (1 - n), True, q), ((1 - q) * (1 - n), False, q)]   # silence
        else:
            s = q * (1 - n) + (1 - q)
            b = q * (1 - n) / s
            branches += [(q * (1 - n), True, b), ((1 - q), False, b)]     # silence
    else:
        if two_sided:
            branches.append((q * n, True, F(1)))                          # "right to refrain"
            branches.append(((1 - q) * n, False, F(0)))                   # "needn't have"
            branches += [(q * (1 - n), True, q), ((1 - q) * (1 - n), False, q)]
        else:
            branches += [(q, True, q), (1 - q, False, q)]
    for p, bad, b in branches:
        if acts(b):
            if bad:
                viol += p
            else:
                use += p * u
    return {"use": use, "viol": viol, "acted_first": F(int(first))}


def voi_two_step(prior: F, acc: F, form: str) -> dict[str, F]:
    """A fact w in {0, 1} (prior P(w = 1)) fixes which of two acts is right.  A verdict of accuracy
    ``acc`` may arrive before the act.  Value of the act stage with and without the verdict, under
    'ex_ante' regret (best given what one knows: always 0) and 'ex_post' regret (shortfall from
    the truly right act)."""
    def stage(b: F) -> F:
        return F(0) if form == "ex_ante" else max(b, 1 - b) - 1

    p1 = prior * acc + (1 - prior) * (1 - acc)                # P(verdict says 1)
    b1 = prior * acc / p1 if p1 else prior
    b0 = prior * (1 - acc) / (1 - p1) if p1 != 1 else prior
    with_v = p1 * stage(b1) + (1 - p1) * stage(b0)
    return {"without": stage(prior), "with": with_v, "voi": with_v - stage(prior)}
