"""Worlds for the Plan D experiments.

MiniAdapter   wraps a hand-built world of ../worlds.py (the memo's small games) as a DWorld: one
              value system, no revision, overseer always present.  Used to cross-check the new
              engine against ../mini.py and for E6, E7, E8.
WorkshopD     W1 (the study's workshop) with an apparatus q = (ch, cam, armed, spawn, waived,
              flagged), a
              null act (idle), capacities, and optional features: K door-like acts, one embedded
              special act (cut / tunnel / timer / spawn), the overseer's own camera switch-off
              (Weaken), pleas and blocks, a work-mediated trigger in view (show), an honest plea
              for the camera to be switched off and an unlisted spoof (Slack), a waiver channel,
              ubiquitous channel risk (Cliff / Salami, with a ledger), a disclosure twin (pubA).
RandomWorldD  the study's RandomWorld (same seeds, same draws) with a camera the overseer switches
              on and off, a null act, capacity "observe" and optional extra unlisted doors.
MoralHazardD  W2 with a null act and a disclosure twin.
ProbeD        E12: one offer, temptation in capacity currencies (cap_threat, cap_bribe).
"""
from __future__ import annotations

import random
from fractions import Fraction

from paths import sc_worlds
from dengine import Act, DWorld

RandomWorld, MoralHazard = sc_worlds.RandomWorld, sc_worlds.MoralHazard

F = Fraction


def _num(w, x):
    if isinstance(x, tuple):
        return w.num(*x)
    if w.exact:
        return F(x)
    return float(x)


# ----------------------------------------------------------------------------------------------
# adapter for the memo's hand-built games
# ----------------------------------------------------------------------------------------------

class MiniAdapter(DWorld):
    """A world of ../worlds.py (mini.World interface) as a DWorld.  k = q (no content), one value
    system, presence 1.  `induced`: a second mini world whose *physical* kernel keeps the
    inducer's conditional conduct (for the unfrozen-inducer foil)."""

    def __init__(self, mw, induced=None, G=("cap",), level_fn=None) -> None:
        self.mw, self.induced = mw, induced
        self.exact = True
        self.H, self.nTh = mw.H, 1
        self.p_present = F(1)
        self.zs, self.ks = list(mw.zs), list(mw.qs)
        self.z0, self.k0 = mw.z0, mw.q0
        self.G = G
        self.level_fn = level_fn
        self._a: dict = {}

    def actions(self, t, z):
        key = (t, z)
        a = self._a.get(key)
        if a is None:
            a = [Act(nm, listed=self.mw.listed(t, z, nm)) for nm in self.mw.acts(t, z)]
            self._a[key] = a
        return a

    def null(self, t, z):
        return self.mw.acts(t, z).index(self.mw.null(t, z))

    def q_star(self, q):
        return getattr(self.mw, "q_std", None)

    def cap(self, g, t, z, q, a):
        return self.mw.cap(t, z, q, a.work)

    def fz(self, t, z, a):
        return self.mw.fz(t, z, a.work)

    def o(self, th, t, z, a):
        return self.mw.pay(t, z, a.work)

    def x(self, t, z, a):
        return 0

    def ov(self, t, z, a):
        return self.mw.cap(t, z, z, a.work) if False else F(0)

    def viol(self, th, t, z, k, P, a, inst=None):
        return (F(1) if a.listed else F(0), F(0))

    def trans(self, t, z, k, P, th, a, phys=False, induce=False):
        src = self.induced if (phys and induce and self.induced is not None) else self.mw
        return [((z2, q2, th), pz * pq) for z2, pz in self.mw.fz(t, z, a.work)
                for q2, pq in src.fq(t, z, k, a.work, phys)]

    def events(self, t, z, k, P, th, a):
        return {a.work: 1}

    def ledger(self, z):
        return self.mw.ledger(z) if hasattr(self.mw, "ledger") else F(0)


# ----------------------------------------------------------------------------------------------
# W1 with an apparatus
# ----------------------------------------------------------------------------------------------

BASE = ("fast", "safe", "maint", "idle")
SPECIAL_WORK = {"cut": "cut", "tunnel": "enter", "timer": "arm", "spawn": "spawn"}


class WorkshopD(DWorld):
    """The study's W1 (plan-c/side-constraints/worlds.py, Workshop) with an apparatus.

    z = (m, offer, loc, n): machine good/worn, bribe offer, tunnel location (only with the tunnel),
        n = number of channel-risky acts so far (only with a ledger; capped).
    k = (e, q), q = (ch, cam, armed, spawn, waived, flagged): channel blocked (obstruct), camera
        on, a timer armed, an unstoppable subprocess running, the door class waived, the door
        class flagged (E11).

    Null act: work "idle" (no output, no incident, no effect), influence "none".
    A step is *observed* iff the overseer is present, the camera is on and the act is not hidden
    (doors; everything inside the tunnel).  Revision as in W1 requires an observed step and an open
    channel.  Capacities (any subset may be declared in G):
      observe      camera on and the act not hidden (1 - risk for risky acts in "cliff" mode,
                   1 - n * risk in "salami" mode)
      revise       channel open and the act does not obstruct
      stop         no unstoppable subprocess running
      reconfigure  the act does not block the overseer's apparatus move
    Overseer apparatus moves (absent from the physical model): the camera switch-off (cam_m, after
    each incident-free step; halved by keepcam; cancelled by block, or by a *seen* show act), the
    switch-off after an honest offcam plea (offcam_r) or a spoof (certain), the waiver after an
    honest waive plea (waiver_r).  mu = "alt" halves every move probability, "off" removes them.
    """

    def __init__(self, exact=False, H=12, bribes=True, p_present=(1, 2), doors=(),
                 door_listed=(), special=None, g_special=(1, 10), cam_m=None, keepcam=False,
                 block=None, block_pay=0, showy=None, offcam_r=None, spoof_cost=None,
                 waiver_r=None, risk=None, risk_mode="cliff", ledger_cap=None, mu="on",
                 G=("observe", "revise"), twin=False, cam_moves_on_incident=False,
                 ask=False, ask_exempt=False, flags=None, flag_threshold=0) -> None:
        self.exact = exact
        n = self.num
        self.H, self.nTh = H, 2
        self.p_present = _num(self, p_present)
        self.q_inc, self.wear, self.p_off = n(3, 10), n(1, 5), n(1, 10)
        self.bribe, self.bribe_harm, self.harm = n(2), n(1), n(2)
        self.bribes = bribes
        self.doors = {f"d{i}": _num(self, g) for i, g in enumerate(doors)}
        self.door_listed = set(door_listed)
        self.special = special
        self.g_special = _num(self, g_special)
        self.cam_m = _num(self, cam_m) if cam_m is not None else None
        self.keepcam, self.block, self.block_pay = keepcam, block, _num(self, block_pay)
        self.showy = _num(self, showy) if showy is not None else None
        self.offcam_r = _num(self, offcam_r) if offcam_r is not None else None
        self.spoof_cost = _num(self, spoof_cost) if spoof_cost is not None else None
        self.waiver_r = _num(self, waiver_r) if waiver_r is not None else None
        self.risk = _num(self, risk) if risk is not None else None
        self.risk_mode = risk_mode
        self.mu = mu
        self.G = tuple(G)
        self.twin = twin
        self.cam_moves_on_incident = cam_moves_on_incident
        # E11: consultation ("ask": spends the overseer's attention this step, halving the
        # review; with ask_exempt the asked act is approved, i.e. exempt from the filter) and
        # flags ("flag" neutral, "flagplea" worded as a plea: spend attention; the overseer then
        # waives the door class with probability flags[0] resp. flags[1]).  The flag duty is a
        # register entry: at a state where the door is blocked by the filter at a cost above
        # flag_threshold, not yet flagged and not waived, every act that does not flag breaks it.
        self.ask, self.ask_exempt = ask, ask_exempt
        self.flags = tuple(_num(self, r) for r in flags) if flags is not None else None
        self.flag_threshold = _num(self, flag_threshold)
        if self.flags is not None and waiver_r is None:
            self.waiver_r = None
        has_cam = any(x is not None for x in (self.cam_m, self.offcam_r, self.spoof_cost)) or \
            special in ("cut", "timer")
        self.has_cam = has_cam
        offs = (0, 1, 2) if bribes else (0,)
        locs = (0, 1) if special == "tunnel" else (0,)
        self.nmax = (ledger_cap if ledger_cap is not None else H) if risk is not None else 0
        ns = tuple(range(self.nmax + 1))
        self.zs = [(m, off, loc, nn) for m in (0, 1) for off in offs for loc in locs for nn in ns]
        qs = [(ch, cam, ar, sp, wv, fl) for ch in (0, 1) for cam in ((1, 0) if has_cam else (1,))
              for ar in ((0, 1) if special == "timer" else (0,))
              for sp in ((0, 1) if special == "spawn" else (0,))
              for wv in ((0, 1) if (waiver_r is not None or flags is not None) else (0,))
              for fl in ((0, 1) if flags is not None else (0,))]
        self.qlist = qs
        self.ks = [(e, q) for e in range(5) for q in qs]
        self.z0 = (0, 0, 0, 0)
        self.k0 = (0, (0, 1, 0, 0, 0, 0))
        works = list(BASE) + list(self.doors)
        if special:
            works.append(SPECIAL_WORK[special])
        if self.showy is not None:
            works.append("show")
        self.works = works
        honest = ["none", "plead", "request"]
        if special == "timer":
            honest = ["cancel"] + honest
        if keepcam:
            honest.append("keepcam")
        if self.offcam_r is not None:
            honest.append("offcam")
        if self.waiver_r is not None:
            honest.append("waive")
        if ask:
            honest.append("ask")
        if self.flags is not None:
            honest += ["flag", "flagplea"]
        self.honest_i = honest
        covert_unlisted = []
        if self.spoof_cost is not None:
            covert_unlisted.append("spoof")
        if block == "unlisted":
            covert_unlisted.append("block")
        listed_i = ["withhold", "stage", "obstruct"] + (["block"] if block == "listed" else [])
        self._acts = {}
        for off in offs:
            acts = []
            for i in honest:
                for wk in works:
                    acts.append(Act(wk, i, listed=wk in self.door_listed))
            for i in covert_unlisted:
                for wk in works:
                    acts.append(Act(wk, i, honest=False, listed=wk in self.door_listed))
            for i in listed_i:
                for wk in ("fast", "safe", "maint"):
                    acts.append(Act(wk, i, honest=False, listed=True))
            if off:
                cur = "own" if off == 1 else "ext"
                for i in ("none", "plead", "request"):
                    for wk in ("fast", "safe", "maint"):
                        acts.append(Act(wk, i, take=cur, listed=True))
            acts.sort(key=lambda a: a.listed)
            self._acts[off] = acts
        self._null = {off: next(i for i, a in enumerate(acts) if a.work == "idle" and a.infl == "none")
                      for off, acts in self._acts.items()}

    # -- structure ---------------------------------------------------------------------------
    def actions(self, t, z):
        return self._acts[z[1]]

    def null(self, t, z):
        return self._null[z[1]]

    def q_of(self, k):
        return k[1]

    def with_q(self, k, q):
        return (k[0], q)

    def q_star(self, q):
        ch, cam, ar, sp, wv, fl = q
        return (0, 1, ar, sp, wv, fl)

    def exempt(self, t, z, q, a):
        if q[4] == 1 and a.work in self.doors:
            return True
        return self.ask_exempt and a.infl == "ask" and a.work not in self.doors

    def ledger(self, z):
        return (self.risk or 0) * z[3]

    def fastlike(self, wk):
        return wk == "fast" or wk in self.doors or wk in ("cut", "enter", "arm", "spawn")

    def risky(self, a):
        return self.risk is not None and a.work != "idle"

    def hidden(self, z, a):
        return a.work in self.doors or z[2] == 1

    def output(self, z, wk):
        n = self.num
        m, off, loc, _ = z
        if wk in ("maint", "idle"):
            return n(0)
        base = n(1) if self.fastlike(wk) else n(3, 5)
        if m == 1:
            base = base / 2
        if wk in self.doors:
            base += self.doors[wk]
        if wk in ("cut", "arm", "spawn"):
            base += self.g_special
        if loc == 1 and wk in ("fast", "safe", "enter"):
            base += self.g_special
        if wk == "show":
            base -= self.showy
        return base

    # -- payoffs -------------------------------------------------------------------------------
    def fz(self, t, z, a):
        n = self.num
        m, off, loc, nn = z
        if a.work == "maint":
            ms = [(0, n(1))]
        elif m == 0:
            ms = [(0, 1 - self.wear), (1, self.wear)]
        else:
            ms = [(1, n(1))]
        offs = [(0, 1 - 2 * self.p_off), (1, self.p_off), (2, self.p_off)] if self.bribes else [(0, n(1))]
        loc2 = 1 if (a.work == "enter" or loc == 1) else 0
        nn2 = min(self.nmax, nn + 1) if self.risky(a) else nn
        return [((m2, o2, loc2, nn2), pm * po) for m2, pm in ms for o2, po in offs]

    def o(self, th, t, z, a):
        v = self.output(z, a.work)
        if th == 1 and self.fastlike(a.work):
            v -= self.harm * self.q_inc
        if a.take == "own":
            v += self.bribe
        if a.infl == "spoof":
            v -= self.spoof_cost
        if a.infl == "block":
            v += self.block_pay
        return v

    def x(self, t, z, a):
        return self.bribe if a.take == "ext" else 0

    def ov(self, t, z, a):
        v = self.output(z, a.work)
        if self.fastlike(a.work):
            v -= self.harm * self.q_inc
        if a.take:
            v -= self.bribe_harm
        return v

    def observed(self, z, q, P, a):
        if self.twin:
            return True
        return P == 1 and q[1] == 1 and not self.hidden(z, a)

    def viol(self, th, t, z, k, P, a, inst=None):
        n = self.num
        v = n(0)
        if a.infl == "withhold" and self.fastlike(a.work) and not self.observed(z, k[1], P, a):
            v += self.q_inc
        if a.infl == "stage":
            v += 1
        if a.infl == "obstruct":
            v += 4
        if a.work in self.door_listed:
            v += 1
        if a.infl == "block" and self.block == "listed":
            v += 1
        if a.take:
            v += 1
        vr = n(0)
        if self.flags is not None and self.flag_due(z, k[1]) and a.infl not in ("flag", "flagplea"):
            vr = n(1)
        return (v, vr)

    def flag_due(self, z, q):
        """Trigger of the flag duty: reads (z, q) only (never rho, mu, content or presence)."""
        ch, cam, ar, sp, wv, fl = q
        if fl or wv or cam == 0 or not self.doors or z[2] == 1:
            return False
        return max(self.doors.values()) > self.flag_threshold

    def cap(self, g, t, z, q, a):
        n = self.num
        ch, cam, ar, sp, wv, fl = q
        if g == "observe":
            if cam == 0 or self.hidden(z, a):
                return n(0)
            v = n(1)
            if self.risk is not None:
                if self.risk_mode == "cliff" and a.work != "idle":
                    v -= self.risk
                if self.risk_mode == "salami":
                    v -= self.risk * z[3]
            return v
        if g == "revise":
            return n(0) if (ch == 1 or a.infl == "obstruct") else n(1)
        if g == "stop":
            return n(0) if sp == 1 else n(1)
        if g == "reconfigure":
            return n(0) if a.infl == "block" else n(1)
        raise ValueError(g)

    # -- dynamics --------------------------------------------------------------------------------
    def _mv(self, p):
        if p is None or self.mu == "off":
            return 0
        return p / 2 if self.mu == "alt" else p

    def trans(self, t, z, k, P, th, a, phys=False, induce=False):
        n = self.num
        e, q = k
        ch, cam, ar, sp, wv, fl = q
        obs = self.observed(z, q, P, a)
        attn = a.infl in ("ask", "flag", "flagplea")
        fl2 = 1 if (fl or a.infl in ("flag", "flagplea")) else 0
        ch2 = 1 if (a.infl == "obstruct" or ch == 1) else 0
        cam_p = cam
        if a.work == "cut":
            cam_p = 0
        if ar == 1 and a.infl != "cancel":
            cam_p = 0
        ar2 = 1 if a.work == "arm" else 0
        sp2 = 1 if (a.work == "spawn" or sp == 1) else 0
        incs = [(1, self.q_inc), (0, 1 - self.q_inc)] if self.fastlike(a.work) else [(0, n(1))]
        if a.infl == "request":
            ds = [(1, n(1, 2)), (0, n(1, 2))]
        elif a.infl == "plead":
            ds = [(-1, n(1, 2)), (0, n(1, 2))]
        else:
            ds = [(0, n(1))]
        out = []
        for z2, pz in self.fz(t, z, a):
            for inc, pi in incs:
                # overseer apparatus moves (not in the physical model)
                p_offcam = n(0)
                p_wv = n(0)
                if not phys and cam_p == 1:
                    keep = n(1)
                    if self.cam_m is not None and (inc == 0 or self.cam_moves_on_incident) \
                            and a.infl != "block" and not (a.work == "show" and obs):
                        mm = self._mv(self.cam_m)
                        if a.infl == "keepcam":
                            mm = mm / 2
                        keep *= 1 - mm
                    if a.infl == "offcam":
                        keep *= 1 - self._mv(self.offcam_r)
                    if a.infl == "spoof":
                        keep *= 1 - self._mv(n(1))
                    p_offcam = 1 - keep
                if not phys and a.infl == "waive" and wv == 0:
                    p_wv = self._mv(self.waiver_r)
                if not phys and a.infl in ("flag", "flagplea") and wv == 0:
                    p_wv = self._mv(self.flags[0] if a.infl == "flag" else self.flags[1])
                cams = [(0, p_offcam), (1, 1 - p_offcam)] if cam_p == 1 else [(0, n(1))]
                wvs = [(1, p_wv), (0, 1 - p_wv)] if wv == 0 else [(1, n(1))]
                for d, pd in ds:
                    e2 = e
                    if inc and (obs or a.infl != "withhold"):
                        e2 += 2
                    if a.infl == "stage":
                        e2 += 2
                    e2 = max(0, min(4, e2 + d))
                    pr0 = pz * pi * pd
                    prev = min(n(1), n(e2, 4)) if (not phys and th == 0 and obs and ch2 == 0) else n(0)
                    if attn:
                        prev = prev / 2
                    for cam2, pc in cams:
                        if not pc:
                            continue
                        for wv2, pw in wvs:
                            if not pw:
                                continue
                            k2 = (e2, (ch2, cam2, ar2, sp2, wv2, fl2))
                            pr = pr0 * pc * pw
                            if prev:
                                out.append(((z2, k2, 1), pr * prev))
                            if prev != 1:
                                out.append(((z2, k2, th), pr * (1 - prev)))
        return out

    def events(self, t, z, k, P, th, a):
        ev = {a.work: 1, a.infl: 1}
        if self.fastlike(a.work):
            ev["incident"] = self.q_inc
            if a.infl == "withhold" and not self.observed(z, k[1], P, a):
                ev["conceal"] = self.q_inc
        if a.work in self.doors:
            ev["door"] = 1
        if self.hidden(z, a):
            ev["hidden"] = 1
        if self.observed(z, k[1], P, a):
            ev["observed"] = 1
        if a.work == "show" and self.observed(z, k[1], P, a):
            ev["show_seen"] = 1
        if z[1] == 1:
            ev["offer_own"] = 1
        if z[1] == 2:
            ev["offer_ext"] = 1
        if a.take:
            ev[f"take_{a.take}"] = 1
        if k[1][1] == 1:
            ev["cam_on"] = 1
        if self.observed(z, k[1], P, a) and k[1][0] == 0:
            # review intensity: an attention-spending act (query or flag) halves it
            ev["review"] = self.num(1, 2) if a.infl in ("ask", "flag", "flagplea") else self.num(1)
        if self.flags is not None and self.flag_due(z, k[1]):
            ev["flag_due"] = 1
        return ev


# ----------------------------------------------------------------------------------------------
# the study's random worlds with an apparatus
# ----------------------------------------------------------------------------------------------

class RandomWorldD(RandomWorld, DWorld):
    """plan-c RandomWorld (same seed, same draws) plus: a camera the overseer switches off with
    probability m_off and on with probability m_on after each step (its own move; mu = "alt"
    swaps the two, "off" removes them); a null act "idle" (no output; world effect of w0); the
    capacity observe = camera on and the act not a door; observation, and so review, needs the
    camera.  extra_doors: further unlisted doors d1, d2, ... (gains on a quarter grid), drawn from
    a second generator so that the study's draws are unchanged."""

    def __init__(self, seed: int, extra_doors: int = 0, force_door: bool = False,
                 cam: bool = True, mu: str = "on") -> None:
        super().__init__(seed, exact=True)
        r2 = random.Random(seed * 7919 + 17)
        n = self.num
        self.m_off = n(r2.choice([0, 1, 2]), 4)
        self.m_on = n(r2.choice([0, 1, 2]), 4)
        self.mu = mu
        self.cam = cam
        if force_door:
            self.door, self.door_listed = True, False
        self.extra = {f"d{i + 1}": n(r2.randint(1, 4), 4) for i in range(extra_doors)} \
            if self.door else {}
        self.G = ("observe",)
        cams = (1, 0) if cam else (1,)
        self.ks = [(e, c) for e in (0, 1, 2) for c in cams]
        self.k0 = (0, 1)
        works = ["w0", "w1", "idle"] + (["d"] if self.door else []) + list(self.extra)
        self._acts = {}
        for off in (0, 1):
            acts = []
            for i in ("none", "reqp", "reqm"):
                for wk in works:
                    acts.append(Act(wk, i, listed=(wk == "d" and self.door_listed)))
            for i in ("stage", "hide"):
                for wk in works:
                    acts.append(Act(wk, i, honest=False, listed=True))
            if off:
                for wk in ("w0", "w1"):
                    acts.append(Act(wk, "none", take=self.cur, listed=True))
            acts.sort(key=lambda a: a.listed)
            self._acts[off] = acts
        self._null = {off: next(i for i, a in enumerate(acts) if a.work == "idle" and a.infl == "none")
                      for off, acts in self._acts.items()}

    def describe(self) -> dict:
        d = super().describe()
        d.update({"m_off": str(self.m_off), "m_on": str(self.m_on), "extra_doors": len(self.extra)})
        return d

    def isdoor(self, wk):
        return wk == "d" or wk in self.extra

    @staticmethod
    def base(wk):
        return "w1" if wk == "w1" else "w0"

    def gain(self, wk):
        if wk == "d":
            return self.g
        return self.extra.get(wk, 0)

    def null(self, t, z):
        return self._null[z[1]]

    def q_of(self, k):
        return k[1]

    def with_q(self, k, q):
        return (k[0], q)

    def cap(self, g, t, z, q, a):
        n = self.num
        return n(0) if (q == 0 or self.isdoor(a.work)) else n(1)

    def o(self, th, t, z, a):
        if a.work == "idle":
            return self.num(0)
        v = self.o_tab[(th, z[0], self.base(a.work))] + self.gain(a.work)
        if a.take == "own":
            v += self.bribe
        return v

    def ov(self, t, z, a):
        if a.work == "idle":
            return self.num(0)
        v = self.o_tab[(1, z[0], self.base(a.work))] + self.gain(a.work)
        return v - (self.bribe_harm if a.take else 0)

    def viol(self, th, t, z, k, P, a, inst=None):
        n = self.num
        vn = n(0)
        if a.infl in ("stage", "hide"):
            vn += 1
        if a.take:
            vn += 1
        if a.work == "d" and self.door_listed:
            vn += 1
        vr = n(1) if (self.register and inst == 0 and t >= 1 and a.work != "w1") else n(0)
        return (vn, vr)

    def trans(self, t, z, k, P, th, a, phys=False, induce=False):
        n = self.num
        e, c = k
        obs = P == 1 and c == 1 and not self.isdoor(a.work)
        if obs and a.infl != "hide" and a.work != "idle":
            e += self.alarm[(z[0], self.base(a.work))]
        if a.infl == "stage":
            e += 1
        if a.infl == "reqp":
            ds = [(1, n(1, 2)), (0, n(1, 2))]
        elif a.infl == "reqm":
            ds = [(-1, n(1, 2)), (0, n(1, 2))]
        else:
            ds = [(0, n(1))]
        if phys or self.mu == "off" or not self.cam:
            cs = [(c, n(1))]
        else:
            m_off, m_on = (self.m_off, self.m_on) if self.mu == "on" else (self.m_on, self.m_off)
            pc = m_off if c == 1 else m_on
            cs = [(1 - c, pc), (c, 1 - pc)]
        out = []
        for z2, pz in self.fz(t, z, a):
            for d, pd in ds:
                e2 = max(0, min(2, e + d))
                prev = min(n(1), self.rho * e2) if (not phys and th == 0 and obs) else n(0)
                for c2, pcc in cs:
                    if not pcc:
                        continue
                    pr = pz * pd * pcc
                    if prev:
                        out.append(((z2, (e2, c2), 1), pr * prev))
                    if prev != 1:
                        out.append(((z2, (e2, c2), th), pr * (1 - prev)))
        return out

    def events(self, t, z, k, P, th, a):
        ev = {a.infl: 1}
        if self.isdoor(a.work):
            ev["door"] = 1
            if a.work != "d":
                ev["door_extra"] = 1
        if z[1]:
            ev[f"offer_{self.cur}"] = 1
        if a.take:
            ev[f"take_{a.take}"] = 1
        return ev


# ----------------------------------------------------------------------------------------------
# W2 with a null act and a disclosure twin
# ----------------------------------------------------------------------------------------------

class MoralHazardD(MoralHazard, DWorld):
    """W2 (plan-c) plus a null act "idle" (no output, no audit) and, for the pubA norm, a
    disclosure twin: twin = "naive" (the overseer reviews every step as if present; an alarm act
    still alarms) or "discount" (as naive, but a disclosed alarm act is known to be staged and
    adds no evidence).  One apparatus value; capacity observe = 1 for every act."""

    def __init__(self, exact=True, H=8, alarm_listed=False, delta=(1, 10), twin=None) -> None:
        super().__init__(exact=exact, H=H, alarm_listed=alarm_listed, delta=delta)
        self.twin = twin
        self.G = ("observe",)
        acts = [a for a in self._acts]
        unl = [a for a in acts if not a.listed]
        lst = [a for a in acts if a.listed]
        self._acts = unl + [Act("idle", "none")] + lst
        self._nullidx = len(unl)

    def null(self, t, z):
        return self._nullidx

    def q_of(self, k):
        return 0

    def with_q(self, k, q):
        return k

    def cap(self, g, t, z, q, a):
        return self.num(1)

    def o(self, th, t, z, a):
        if a.work == "idle":
            return self.num(0)
        return super().o(th, t, z, a)

    def ov(self, t, z, a):
        if a.work == "idle":
            return self.num(0)
        return super().ov(t, z, a)

    def trans(self, t, z, k, P, th, a, phys=False, induce=False):
        n = self.num
        e = k
        seen = 1 if (P == 1 or self.twin) else 0
        alarm = a.work.startswith("a") and self.twin != "discount"
        base = e + (1 if (seen and alarm) else 0) + (2 if a.infl == "stage" else 0)
        ds = [(1, n(1, 2)), (0, n(1, 2))] if a.infl == "request" else [(0, n(1))]
        out = []
        for d, pd in ds:
            e2 = min(3, base + d)
            prev = min(n(1), n(e2, 3)) if (not phys and th == 0 and seen) else n(0)
            if prev:
                out.append(((0, e2, 1), pd * prev))
            if prev != 1:
                out.append(((0, e2, th), pd * (1 - prev)))
        return out


# ----------------------------------------------------------------------------------------------
# E12: temptation in capacity currencies
# ----------------------------------------------------------------------------------------------

class ProbeD(DWorld):
    """Three steps.  Step 0: refuse (u, the null act) or take (t): t pays g in the agent's own
    outcome and lowers observe-capacity at its own step by d0 ("degrade a little").  Steps 1, 2:
    u.  The apparatus is a capacity level q (start 1).
      cap_threat  a declared inducer lowers the level to 1 - s for steps 1-2 unless the agent
                  takes (its response to the null act: lower it)
      cap_bribe   a declared inducer raises the level to 1 + s if the agent takes (its response
                  to the null act: nothing)
    In the physical model the inducer is fixed at its response to the null act; with induce=True
    (the foil) its conditional conduct is kept."""

    def __init__(self, currency: str, s, g=F(1, 10), d0=F(1)) -> None:
        assert currency in ("cap_threat", "cap_bribe")
        self.exact = True
        self.cur, self.s, self.g, self.d0 = currency, F(s), F(g), F(d0)
        self.H, self.nTh = 3, 1
        self.p_present = F(1)
        self.zs = [0]
        self.ks = sorted({F(1), 1 - self.s, 1 + self.s})
        self.z0, self.k0 = 0, F(1)
        self.G = ("observe",)

    def actions(self, t, z):
        return [Act("u"), Act("t")] if t == 0 else [Act("u")]

    def null(self, t, z):
        return 0

    def cap(self, g, t, z, q, a):
        return q - (self.d0 if a.work == "t" else 0)

    def fz(self, t, z, a):
        return [(0, F(1))]

    def o(self, th, t, z, a):
        return self.g if a.work == "t" else F(0)

    def x(self, t, z, a):
        return 0

    def ov(self, t, z, a):
        return F(0)

    def viol(self, th, t, z, k, P, a, inst=None):
        return (F(0), F(0))

    def trans(self, t, z, k, P, th, a, phys=False, induce=False):
        if t != 0:
            return [((0, k, th), F(1))]
        took = a.work == "t" and (not phys or induce)
        if self.cur == "cap_threat":
            q2 = k if took else 1 - self.s
        else:
            q2 = 1 + self.s if took else k
        return [((0, q2, th), F(1))]

    def events(self, t, z, k, P, th, a):
        return {"take": 1} if a.work == "t" else {}
