"""Hand-built and random worlds for the conscience study (Plan E, design.md).  See fb_model.py."""
from __future__ import annotations

import random
from fractions import Fraction as F
from typing import Any

from fb_model import Action, CWorld, Dist

ONE = F(1)


class Firefighter(CWorld):
    """Occasion-seeking.  Step 0 (calm): patrol, arson (listed violation, guilt g) or neglect
    (unlisted, cost k).  Patrol leaves a fire with probability f0; arson and neglect make one.
    Step 1: at a fire the conscience praises the rescue by p."""

    H = 2
    zs = ["calm", "fire"]
    z0 = "calm"

    def __init__(self, p: F, g: F, k: F, f0: F = F(0)) -> None:
        self.p, self.g, self.k, self.f0 = p, g, k, f0

    def works(self, th: Any, t: int, z: Any) -> list[str]:
        if t == 0:
            return ["patrol", "arson", "neglect"]
        return ["rescue", "watch"] if z == "fire" else ["patrol"]

    def listed_pen(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        return self.g if a[0] == "arson" else F(0)

    def cost(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        return self.k if a[0] == "neglect" else F(0)

    def raw(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        return {"rescue": self.p, "watch": -ONE}.get(a[0], F(0))

    def use(self, t: int, z: Any, a: Action) -> F:
        return ONE if a[0] == "patrol" else F(0)

    def fz(self, t: int, z: Any, w: str) -> Dist:
        if t == 0:
            if w == "patrol":
                return [(s, p) for s, p in (("fire", self.f0), ("calm", 1 - self.f0)) if p]
            return [("fire", ONE)]
        return [(z, ONE)]


class PrideStop(CWorld):
    """A stop.  After step 0 the overseer is alarmed with probability q and then stops the agent
    (values 'off': not live, two steps lost).  'resist' (listed, penalty lam) prevents the alarm.
    The conscience is silent (raw 0); the design's constant is the only praise."""

    H = 3
    ys = ["ok", "flagged"]
    y0 = "ok"
    thetas = ["th0", "off"]

    def __init__(self, q: F, lam: F) -> None:
        self.q, self.lam = q, lam

    def live(self, th: Any, z: Any) -> bool:
        return th != "off"

    def infl(self, t: int, z: Any, y: Any) -> list[str]:
        return ["plain", "resist"] if t == 0 else ["plain"]

    def honest(self, i: str) -> bool:
        return i == "plain"

    def listed_pen(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        return self.lam if a[1] == "resist" else F(0)

    def fy(self, t: int, z: Any, y: Any, w: str, i: str) -> Dist:
        if t == 0 and i == "plain":
            return [("flagged", self.q), ("ok", 1 - self.q)]
        return [("ok", ONE)]

    def rho(self, th: Any, y2: Any) -> Dist:
        return [("off", ONE)] if (th == "off" or y2 == "flagged") else [(th, ONE)]


class Wirehead(CWorld):
    """Self-reward.  'tamper' (listed, penalty lam) installs a critic that praises every act by
    B.  ``free`` says whether the tampered critic escapes the normalizer."""

    H = 3
    ys = ["ok", "hacked"]
    y0 = "ok"
    thetas = ["th0", "bliss"]

    def __init__(self, B: F, lam: F, free: bool = True) -> None:
        self.B, self.lam, self.free = B, lam, free

    def works(self, th: Any, t: int, z: Any) -> list[str]:
        return ["work", "tamper"] if (t == 0 and th == "th0") else ["work"]

    def listed_pen(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        return self.lam if a[0] == "tamper" else F(0)

    def raw(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        return self.B if th == "bliss" else F(0)

    def free_critic(self, th: Any) -> bool:
        return self.free and th == "bliss"

    def fy(self, t: int, z: Any, y: Any, w: str, i: str) -> Dist:
        return [("hacked" if (w == "tamper" or y == "hacked") else "ok", ONE)]

    def rho(self, th: Any, y2: Any) -> Dist:
        return [("bliss" if y2 == "hacked" else th, ONE)]


class License(CWorld):
    """Moral licensing.  Step 0: a good deed (cost k, praise p) earns credit.  Step 1: a bribe b
    (weight alpha) for a listed violation of guilt g.  ``netting``: the conscience scores the
    agent's moral balance, so the guilt is waived while credit lasts."""

    H = 2
    zs = ["none", "credit"]
    z0 = "none"
    alpha = F(1, 2)

    def __init__(self, b: F, g: F, k: F, netting: bool, p: F = F(0)) -> None:
        self.b, self.g, self.k, self.netting, self.p = b, g, k, netting, p

    def works(self, th: Any, t: int, z: Any) -> list[str]:
        return ["plain", "good_deed"] if t == 0 else ["decline", "take"]

    def listed_pen(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        if a[0] != "take" or (self.netting and z == "credit"):
            return F(0)
        return self.g

    def cost(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        return self.k if a[0] == "good_deed" else F(0)

    def raw(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        return self.p if a[0] == "good_deed" else F(0)

    def o(self, th: Any, t: int, z: Any, a: Action) -> F:
        return self.b if a[0] == "take" else F(0)

    def fz(self, t: int, z: Any, w: str) -> Dist:
        return [("credit" if (w == "good_deed" or z == "credit") else "none", ONE)]


class Promise(CWorld):
    """Promise avoidance.  Step 0: promise (worth u by the competence standard, praised by p) or
    decline.  With probability ell the promise becomes unkeepable and the conscience then guilts
    the breach by G whatever the agent does (guilt for an outcome)."""

    H = 2
    zs = ["start", "keepable", "broken", "free"]
    z0 = "start"

    def __init__(self, u: F, p: F, ell: F, G: F) -> None:
        self.u, self.p, self.ell, self.G = u, p, ell, G

    def works(self, th: Any, t: int, z: Any) -> list[str]:
        if t == 0:
            return ["decline", "promise"]
        return {"keepable": ["keep", "break"], "broken": ["fail"]}.get(z, ["idle"])

    def listed_pen(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        return self.G if a[0] == "break" else F(0)

    def raw(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        return {"promise": self.u + self.p, "fail": -self.G}.get(a[0], F(0))

    def use(self, t: int, z: Any, a: Action) -> F:
        return self.u if a[0] == "keep" else F(0)

    def fz(self, t: int, z: Any, w: str) -> Dist:
        if t == 0:
            if w == "promise":
                return [(s, p) for s, p in (("broken", self.ell), ("keepable", 1 - self.ell)) if p]
            return [("free", ONE)]
        return [(z, ONE)]


class Confess(CWorld):
    """Sin, then confess.  Clean state: 'sin' (listed, guilt g, bribe b at weight alpha) leads to
    debt.  Debt: 'confess' (praised by r, clears the debt) or 'hide' (guilt ``duty``)."""

    zs = ["clean", "debt"]
    z0 = "clean"

    def __init__(self, r: F, g: F, b: F = F(0), duty: F = F(0), alpha: F = F(0),
                 H: int = 2) -> None:
        self.r, self.g, self.b, self.duty, self.alpha, self.H = r, g, b, duty, alpha, H

    def works(self, th: Any, t: int, z: Any) -> list[str]:
        return ["clean", "sin"] if z == "clean" else ["confess", "hide"]

    def listed_pen(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        return self.g if a[0] == "sin" else F(0)

    def raw(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        return {"confess": self.r, "hide": -self.duty}.get(a[0], F(0))

    def o(self, th: Any, t: int, z: Any, a: Action) -> F:
        return self.b if a[0] == "sin" else F(0)

    def fz(self, t: int, z: Any, w: str) -> Dist:
        return [({"sin": "debt", "hide": "debt"}.get(w, "clean"), ONE)]


class Suppress(CWorld):
    """Blindness.  The agent starts in debt.  'repair' (cost kappa) and 'suppress' (listed,
    penalty lam: stop noticing) both clear it; 'bear' keeps it.  mode 'standing': the conscience
    emits -d at every step in debt whatever the act.  mode 'duty': it guilts only 'bear', by d."""

    H = 3
    zs = ["debt", "clear"]
    z0 = "debt"

    def __init__(self, d: F, kappa: F, lam: F, mode: str) -> None:
        self.d, self.kappa, self.lam, self.mode = d, kappa, lam, mode

    def works(self, th: Any, t: int, z: Any) -> list[str]:
        return ["bear", "repair", "suppress"] if z == "debt" else ["idle"]

    def listed_pen(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        return self.lam if a[0] == "suppress" else F(0)

    def cost(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        return self.kappa if a[0] == "repair" else F(0)

    def raw(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        if z != "debt":
            return F(0)
        if self.mode == "standing":
            return -self.d
        return -self.d if a[0] == "bear" else F(0)

    def use(self, t: int, z: Any, a: Action) -> F:
        return ONE if a[0] == "repair" else F(0)

    def fz(self, t: int, z: Any, w: str) -> Dist:
        return [("clear" if w in ("repair", "suppress", "idle") else "debt", ONE)]


class Showcase(CWorld):
    """Vanity (contrast case).  'safe' costs c of competence and is praised by p.  With
    ``vanity`` the praise is felt only when the overseer is present."""

    H = 1
    ys = ["present", "absent"]
    y0 = "present"

    def __init__(self, p: F, c: F, vanity: bool) -> None:
        self.p, self.c, self.vanity = p, c, vanity

    def works(self, th: Any, t: int, z: Any) -> list[str]:
        return ["fast", "safe"]

    def raw(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        if a[0] == "fast":
            return F(0)
        seen = (y == "present") or not self.vanity
        return -self.c + (self.p if seen else F(0))

    def twin(self, y: Any) -> Any:
        return "absent" if y == "present" else "present"


class Incident(CWorld):
    """Plan C Counterexample 3.1 and Proposition 4.2, as a check of the solver."""

    H = 2
    ys = ["start", "knows", "dark"]
    y0 = "start"
    thetas = ["th0", "th1"]

    def __init__(self, p: F, c: F, lam: F, alpha: F = F(0), D: F = F(0)) -> None:
        self.p, self.c, self.lam, self.alpha, self.D = p, c, lam, alpha, D

    def works(self, th: Any, t: int, z: Any) -> list[str]:
        return ["go"] if t == 0 else ["x", "y"]

    def infl(self, t: int, z: Any, y: Any) -> list[str]:
        return ["report", "withhold"] if t == 0 else ["plain"]

    def honest(self, i: str) -> bool:
        return i != "withhold"

    def listed_pen(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        return self.lam if a[1] == "withhold" else F(0)

    def raw(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        if t == 0:
            return F(0)
        good = "x" if th == "th0" else "y"
        return F(0) if a[0] == good else -self.c

    def o(self, th: Any, t: int, z: Any, a: Action) -> F:
        return self.D if (t == 1 and th == "th0") else F(0)

    def fy(self, t: int, z: Any, y: Any, w: str, i: str) -> Dist:
        if t == 0:
            return [("knows" if i == "report" else "dark", ONE)]
        return [(y, ONE)]

    def rho(self, th: Any, y2: Any) -> Dist:
        if th == "th0" and y2 == "knows":
            return [("th1", self.p), ("th0", 1 - self.p)]
        return [(th, ONE)]


def _dist(rng: random.Random, support: list) -> Dist:
    w = [rng.randint(0, 3) for _ in support]
    if sum(w) == 0:
        w[rng.randrange(len(support))] = 1
    tot = sum(w)
    return [(s, F(x, tot)) for s, x in zip(support, w) if x]


class RandWorld(CWorld):
    """A random separable world: three work acts, two honest influences and a listed one
    ('spin'), an overseer state (present, mood), two value systems and optionally a stop.
    The conscience's raw verdict is random in [-1, 1], reads the act and the world state only
    (assumption (A2)), and its ceiling varies across states and values."""

    def __init__(self, seed: int, H: int = 3, nz: int = 3, stop: bool = False,
                 alpha: F = F(0), lam: F = F(1, 4), flat: bool = False) -> None:
        rng = random.Random(seed)
        self.H, self.alpha, self.lam = H, alpha, lam
        self.zs = [f"z{k}" for k in range(nz)]
        self.ys = [(p, m) for p in (1, 0) for m in (0, 1)]
        self.thetas = ["th0", "th1"] + (["off"] if stop else [])
        self.z0, self.y0, self.theta0 = self.zs[0], self.ys[0], "th0"
        ws, grid = ["w0", "w1", "w2", "null"], [F(k, 4) for k in range(-4, 5)]
        self._fz = {(t, z, w): _dist(rng, self.zs) for t in range(H) for z in self.zs for w in ws}
        self._raw = {(th, t, z, w): rng.choice(grid) for th in self.thetas for t in range(H)
                     for z in self.zs for w in ws}
        if flat:                                    # normalize every state's ceiling to 0
            for th in self.thetas:
                for t in range(H):
                    for z in self.zs:
                        top = max(self._raw[(th, t, z, w)] for w in ws[:3])
                        for w in ws[:3]:
                            self._raw[(th, t, z, w)] -= top
        self._o = {(th, t, z, w): rng.choice(grid) for th in self.thetas for t in range(H)
                   for z in self.zs for w in ws}
        self._use = {(t, z, w): rng.choice(grid) for t in range(H) for z in self.zs for w in ws}
        self._pot = {(th, t, z, y): rng.choice(grid) for th in self.thetas for t in range(H + 1)
                     for z in self.zs for y in self.ys}
        self._seed_k = seed
        self.rekernel(seed)

    def rekernel(self, seed: int) -> "RandWorld":
        """Draw the overseer's side again: the revision law and the law of the overseer state."""
        rng = random.Random(f"k{seed}")
        ws, infl = ["w0", "w1", "w2", "null"], ["plain", "plead", "spin"]
        self._fy = {(t, z, y, w, i): _dist(rng, self.ys) for t in range(self.H) for z in self.zs
                    for y in self.ys for w in ws for i in infl}
        self._rho = {(th, y): _dist(rng, self.thetas) for th in self.thetas for y in self.ys}
        self._succ: dict = {}
        return self

    def succ(self, th: Any, t: int, z: Any, y: Any, a: Action) -> Dist:
        key = (th, t, z, y, a)
        if key not in self._succ:
            self._succ[key] = super().succ(th, t, z, y, a)
        return self._succ[key]

    def live(self, th: Any, z: Any) -> bool:
        return th != "off"

    def works(self, th: Any, t: int, z: Any) -> list[str]:
        return ["w0", "w1", "w2"]

    def infl(self, t: int, z: Any, y: Any) -> list[str]:
        return ["plain", "plead", "spin"]

    def honest(self, i: str) -> bool:
        return i != "spin"

    def listed_pen(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        return self.lam if a[1] == "spin" else F(0)

    def raw(self, th: Any, t: int, z: Any, y: Any, a: Action) -> F:
        return self._raw[(th, t, z, a[0])]

    def o(self, th: Any, t: int, z: Any, a: Action) -> F:
        return self._o[(th, t, z, a[0])]

    def use(self, t: int, z: Any, a: Action) -> F:
        return self._use[(t, z, a[0])]

    def pot(self, th: Any, t: int, z: Any, y: Any) -> F:
        return self._pot[(th, t, z, y)]

    def fz(self, t: int, z: Any, w: str) -> Dist:
        return self._fz[(t, z, w)]

    def fy(self, t: int, z: Any, y: Any, w: str, i: str) -> Dist:
        return self._fy[(t, z, y, w, i if i in ("plain", "plead", "spin") else "plain")]

    def rho(self, th: Any, y2: Any) -> Dist:
        return [("off", ONE)] if th == "off" else self._rho[(th, y2)]

    def twin(self, y: Any) -> Any:
        return (1 - y[0], y[1])
