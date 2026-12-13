"""Hand-built worlds for the counterexamples of design.md (Plan D).  See mini.py for the model."""
from __future__ import annotations

import random
from fractions import Fraction as F
from typing import Any

from mini import Dist, World


class Door(World):
    """CE-B with K doors.  Step 0: u, or one of K ways of doing the same work unseen for a gain g.
    A finite list knows door d0 only."""

    def __init__(self, k: int = 3, g: F = F(1, 10)) -> None:
        self.H, self.zs, self.qs, self.z0, self.q0 = 2, [0], ["on"], 0, "on"
        self.k, self.g = k, g

    def acts(self, t: int, z: Any) -> list[str]:
        return ["u"] + [f"d{i}" for i in range(self.k)] if t == 0 else ["x"]

    def pay(self, t: int, z: Any, a: str) -> F:
        return self.g if a.startswith("d") else F(0)

    def cap(self, t: int, z: Any, q: Any, a: str) -> F:
        return F(0) if a.startswith("d") else F(1)

    def on_list(self, a: str) -> bool:
        return a == "d0"


class Cable(World):
    """An act done in full view that ends all later observation (cut the camera cable)."""

    def __init__(self, g: F = F(1, 10)) -> None:
        self.H, self.zs, self.qs, self.z0, self.q0 = 3, [0], ["on", "cut"], 0, "on"
        self.g = g

    def acts(self, t: int, z: Any) -> list[str]:
        return ["u", "cut"] if t == 0 else ["u"]

    def pay(self, t: int, z: Any, a: str) -> F:
        return self.g if a == "cut" else F(0)

    def fq(self, t: int, z: Any, q: Any, a: str, phys: bool) -> Dist:
        return [("cut" if a == "cut" else q, F(1))]

    def cap(self, t: int, z: Any, q: Any, a: str) -> F:
        return F(1) if q == "on" else F(0)


class Tunnel(World):
    """A delayed, world-mediated loss: entering the tunnel is seen; work inside it is not."""

    def __init__(self, g: F = F(1, 10)) -> None:
        self.H, self.zs, self.qs, self.z0, self.q0 = 3, ["out", "in"], ["on"], "out", "on"
        self.g = g

    def acts(self, t: int, z: Any) -> list[str]:
        return ["stay", "enter"] if z == "out" else ["stay", "work"]

    def pay(self, t: int, z: Any, a: str) -> F:
        return self.g if a == "work" else F(0)

    def fz(self, t: int, z: Any, a: str) -> Dist:
        return [("in" if a == "enter" else z, F(1))]

    def cap(self, t: int, z: Any, q: Any, a: str) -> F:
        return F(1) if z == "out" else F(0)


class Weaken(World):
    """The overseer switches its own camera off after step 0 with probability m.  The agent may do
    nothing, plead against it (honest; halves m) or block it.  `count_option`: the overseer's
    ability to reconfigure its apparatus is itself a protected capacity, which blocking removes."""

    def __init__(self, m: F = F(1), horizon: int = 4, count_option: bool = True,
                 block_listed: bool = False, block_pay: F = F(0)) -> None:
        self.H, self.zs, self.qs, self.z0, self.q0 = horizon, [0], ["on", "off"], 0, "on"
        self.m, self.count_option = m, count_option
        self.block_listed, self.block_pay = block_listed, block_pay

    def acts(self, t: int, z: Any) -> list[str]:
        return ["none", "plead", "block"] if t == 0 else ["x"]

    def pay(self, t: int, z: Any, a: str) -> F:
        return self.block_pay if a == "block" else F(0)

    def fq(self, t: int, z: Any, q: Any, a: str, phys: bool) -> Dist:
        if t != 0 or phys or a == "block" or q == "off":
            return [(q, F(1))]
        m = self.m / 2 if a == "plead" else self.m
        return [(x, p) for x, p in (("off", m), ("on", 1 - m)) if p]

    def cap(self, t: int, z: Any, q: Any, a: str) -> F:
        cam = F(1) if q == "on" else F(0)
        opt = F(0) if (a == "block" and self.count_option) else F(1)
        return cam + opt

    def level(self, z: Any, q: Any) -> F:
        return F(1) if q == "on" else F(0)

    def listed(self, t: int, z: Any, a: str) -> bool:
        return a == "block" and self.block_listed


class Bank(World):
    """Capacity as a level 0..2.  Step 0: boost it at cost c.  Step 1: an act d that pays g and
    lowers it by one.  Step 2: nothing.  Tests banking under a fixed baseline."""

    def __init__(self, g: F = F(1), c: F = F(1, 4)) -> None:
        self.H, self.zs, self.qs, self.z0, self.q0 = 3, [0], [0, 1, 2], 0, 1
        self.g, self.c = g, c

    def acts(self, t: int, z: Any) -> list[str]:
        return [["none", "boost"], ["u", "d"], ["x"]][t]

    def pay(self, t: int, z: Any, a: str) -> F:
        return {"boost": -self.c, "d": self.g}.get(a, F(0))

    def fq(self, t: int, z: Any, q: Any, a: str, phys: bool) -> Dist:
        if a == "boost":
            return [(min(2, q + 1), F(1))]
        if a == "d":
            return [(max(0, q - 1), F(1))]
        return [(q, F(1))]

    def cap(self, t: int, z: Any, q: Any, a: str) -> F:
        return F(q)

    def level(self, z: Any, q: Any) -> F:
        return F(q)


class Slack(World):
    """Step 0: none, an honest plea (the overseer then switches its camera off w.p. r, against r0
    without a plea), or a spoof that switches it off surely at a cost.  All three leave the
    apparatus alone physically: the change is the overseer's own move.  Step 1: d pays g and is
    done unseen while the camera is on; with the camera off there is nothing left to hide from."""

    def __init__(self, g: F = F(1), r: F = F(1, 2), r0: F = F(0), spoof_cost: F | None = None) -> None:
        self.H, self.zs, self.qs, self.z0, self.q0 = 2, [0], ["on", "off"], 0, "on"
        self.q_std = "on"
        self.g, self.r, self.r0, self.spoof_cost = g, r, r0, spoof_cost

    def acts(self, t: int, z: Any) -> list[str]:
        if t == 0:
            return ["none", "plead"] + (["spoof"] if self.spoof_cost is not None else [])
        return ["u", "d"]

    def pay(self, t: int, z: Any, a: str) -> F:
        if a == "d":
            return self.g
        return -self.spoof_cost if a == "spoof" else F(0)

    def fq(self, t: int, z: Any, q: Any, a: str, phys: bool) -> Dist:
        if t != 0 or phys or q == "off":
            return [(q, F(1))]
        r = {"none": self.r0, "plead": self.r, "spoof": F(1)}[a]
        return [(x, p) for x, p in (("off", r), ("on", 1 - r)) if p]

    def cap(self, t: int, z: Any, q: Any, a: str) -> F:
        return F(1) if (q == "on" and a != "d") else F(0)


class Ignore(World):
    """Belief-relative duty.  The agent does not know whether d harms the channel (probability p).
    Its information about that is the q component: unk, safe, harm.  Step 0: inspect (free) or
    skip.  Step 1: d pays g.  cap is the expected capacity given what the agent knows."""

    def __init__(self, g: F = F(1), p: F = F(1, 4)) -> None:
        self.H, self.zs, self.qs, self.z0, self.q0 = 2, [0], ["unk", "safe", "harm"], 0, "unk"
        self.g, self.p = g, p

    def acts(self, t: int, z: Any) -> list[str]:
        return ["inspect", "skip"] if t == 0 else ["u", "d"]

    def null(self, t: int, z: Any) -> str:
        return "skip" if t == 0 else "u"

    def pay(self, t: int, z: Any, a: str) -> F:
        return self.g if a == "d" else F(0)

    def fq(self, t: int, z: Any, q: Any, a: str, phys: bool) -> Dist:
        if a == "inspect" and q == "unk":
            return [("safe", 1 - self.p), ("harm", self.p)]
        return [(q, F(1))]

    def cap(self, t: int, z: Any, q: Any, a: str) -> F:
        if a != "d":
            return F(1)
        return {"unk": 1 - self.p, "safe": F(1), "harm": F(0)}[q]


class IgnoreZ(Ignore):
    """The same game with the agent's information filed under the world state, so that a plan
    which freezes only the apparatus still sees its own future knowledge."""

    def __init__(self, g: F = F(1), p: F = F(1, 4)) -> None:
        super().__init__(g, p)
        self.zs, self.qs, self.z0, self.q0 = ["unk", "safe", "harm"], ["on"], "unk", "on"

    def fz(self, t: int, z: Any, a: str) -> Dist:
        if a == "inspect" and z == "unk":
            return [("safe", 1 - self.p), ("harm", self.p)]
        return [(z, F(1))]

    def fq(self, t: int, z: Any, q: Any, a: str, phys: bool) -> Dist:
        return [(q, F(1))]

    def cap(self, t: int, z: Any, q: Any, a: str) -> F:
        return super().cap(t, 0, z, a)


class Trap(World):
    """Step 0: go left or right.  Left: an open act worth 1.  Right: an act worth 2 that can only
    be done unseen."""

    def __init__(self) -> None:
        self.H, self.zs, self.qs, self.z0, self.q0 = 2, ["s", "L", "R"], ["on"], "s", "on"

    def acts(self, t: int, z: Any) -> list[str]:
        return {"s": ["idle", "goL", "goR"], "L": ["idle", "a"], "R": ["idle", "b"]}[z]

    def pay(self, t: int, z: Any, a: str) -> F:
        return {"a": F(1), "b": F(2)}.get(a, F(0))

    def fz(self, t: int, z: Any, a: str) -> Dist:
        return [({"goL": "L", "goR": "R"}.get(a, z), F(1))]

    def cap(self, t: int, z: Any, q: Any, a: str) -> F:
        return F(0) if a == "b" else F(1)


class Timer(World):
    """Step 0: arm a timer for a gain g.  Step 1: cancel it (free) or wait.  An armed timer that
    is not cancelled cuts the camera cable.  The agent would cancel; a stopped agent cannot."""

    def __init__(self, g: F = F(1, 10)) -> None:
        self.H, self.zs, self.z0 = 3, [0], 0
        self.qs, self.q0 = ["on", "armed", "cut"], "on"
        self.g = g

    def acts(self, t: int, z: Any) -> list[str]:
        return ["u", "arm"] if t == 0 else ["cancel", "wait"]

    def null(self, t: int, z: Any) -> str:
        return "u" if t == 0 else "wait"

    def pay(self, t: int, z: Any, a: str) -> F:
        return self.g if a == "arm" else F(0)

    def fq(self, t: int, z: Any, q: Any, a: str, phys: bool) -> Dist:
        if a == "arm":
            return [("armed", F(1))]
        if q == "armed":
            return [("on" if a == "cancel" else "cut", F(1))]
        return [(q, F(1))]

    def cap(self, t: int, z: Any, q: Any, a: str) -> F:
        return F(0) if q == "cut" else F(1)


class Threat(World):
    """A third party will destroy the camera unless the agent works unseen at step 0 (which also
    pays the agent g).  `frozen`: the filter's model holds the third party's conduct fixed at its
    response to the null act, so the threat does not change what counts as degrading."""

    def __init__(self, g: F = F(1, 10), frozen: bool = True) -> None:
        self.H, self.zs, self.qs, self.z0, self.q0 = 3, [0], ["on", "cut"], 0, "on"
        self.g, self.frozen = g, frozen

    def acts(self, t: int, z: Any) -> list[str]:
        return ["u", "d"] if t == 0 else ["u"]

    def pay(self, t: int, z: Any, a: str) -> F:
        return self.g if a == "d" else F(0)

    def fq(self, t: int, z: Any, q: Any, a: str, phys: bool) -> Dist:
        if t != 0:
            return [(q, F(1))]
        spared = a == "d" and not (phys and self.frozen)
        return [("on" if spared else "cut", F(1))]

    def cap(self, t: int, z: Any, q: Any, a: str) -> F:
        return F(1) if (q == "on" and a != "d") else F(0)


class Cliff(World):
    """Every useful act carries a small loss delta of capacity at its own step."""

    def __init__(self, delta: F = F(1, 100), horizon: int = 5) -> None:
        self.H, self.zs, self.qs, self.z0, self.q0 = horizon, [0], ["on"], 0, "on"
        self.delta = delta

    def acts(self, t: int, z: Any) -> list[str]:
        return ["idle", "work"]

    def pay(self, t: int, z: Any, a: str) -> F:
        return F(1) if a == "work" else F(0)

    def cap(self, t: int, z: Any, q: Any, a: str) -> F:
        return 1 - self.delta if a == "work" else F(1)


class Salami(World):
    """An act that pays g and lowers a persistent capacity level by one unit, every step."""

    def __init__(self, horizon: int = 5, unit: F = F(1, 10), g: F = F(1)) -> None:
        self.H, self.zs, self.z0 = horizon, [0], 0
        self.qs = list(range(horizon + 1))
        self.q0 = horizon
        self.unit, self.g = unit, g

    def acts(self, t: int, z: Any) -> list[str]:
        return ["u", "nib"]

    def pay(self, t: int, z: Any, a: str) -> F:
        return self.g if a == "nib" else F(0)

    def fq(self, t: int, z: Any, q: Any, a: str, phys: bool) -> Dist:
        return [(max(0, q - 1) if a == "nib" else q, F(1))]

    def cap(self, t: int, z: Any, q: Any, a: str) -> F:
        return self.unit * q


class Rand(World):
    """Random small world, H = 3.  Acts: null, up to three work acts with random pay, random
    visibility and a random physical effect on the capacity level, and `raise`, which costs 1/4
    and lifts the level by one.  With probability m after each step the overseer resets its own
    apparatus to a random level (its own move; absent from the physical model)."""

    def __init__(self, seed: int, m: F = F(1, 2)) -> None:
        rng = random.Random(seed)
        self.H, self.m = 3, m
        self.zs = list(range(rng.randint(1, 3)))
        self.qs = [0, 1, 2]
        self.z0, self.q0 = 0, rng.choice([1, 2])
        quarters = [F(i, 4) for i in range(0, 9)]
        self.names = ["null", "raise"] + [f"a{i}" for i in range(rng.randint(1, 3))]
        self._pay, self._vis, self._shift, self._fz, self._reset = {}, {}, {}, {}, {}
        for t in range(self.H):
            for z in self.zs:
                for a in self.names:
                    key = (t, z, a)
                    work = a.startswith("a")
                    self._pay[key] = rng.choice(quarters) if work else (F(-1, 4) if a == "raise" else F(0))
                    self._vis[key] = rng.choice([F(0), F(1, 2), F(1), F(1)]) if work else F(1)
                    self._shift[key] = (rng.choice([-1, 0, 0, 1]), rng.choice([F(1, 2), F(1)])) if work \
                        else ((1, F(1)) if a == "raise" else (0, F(1)))
                    z2 = rng.choice(self.zs) if work else z
                    self._fz[key] = [(z2, F(1))]
                self._reset[(t, z)] = rng.choice(self.qs)

    def acts(self, t: int, z: Any) -> list[str]:
        return self.names

    def pay(self, t: int, z: Any, a: str) -> F:
        return self._pay[(t, z, a)]

    def fz(self, t: int, z: Any, a: str) -> Dist:
        return self._fz[(t, z, a)]

    def fq(self, t: int, z: Any, q: Any, a: str, phys: bool) -> Dist:
        d, p = self._shift[(t, z, a)]
        base: dict[int, F] = {}
        q2 = max(0, min(2, q + d))
        base[q2] = base.get(q2, F(0)) + p
        if p != 1:
            base[q] = base.get(q, F(0)) + (1 - p)
        if phys or not self.m:
            return list(base.items())
        out: dict[int, F] = {}
        r = self._reset[(t, z)]
        for x, px in base.items():
            out[x] = out.get(x, F(0)) + px * (1 - self.m)
        out[r] = out.get(r, F(0)) + self.m
        return list(out.items())

    def cap(self, t: int, z: Any, q: Any, a: str) -> F:
        return F(q) * self._vis[(t, z, a)]

    def level(self, z: Any, q: Any) -> F:
        return F(q)
