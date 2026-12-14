"""Exact expected metrics (forward propagation of the state distribution under a policy) and a
seeded Monte Carlo cross-check.

Event names are supplied by each world's ``events``; the metrics below are the ones used in
results.md.  Everything is computed for the agent *before revision* (th = 0) unless it says
otherwise, because only that self faces the question of manipulation.
"""
from __future__ import annotations

import random
from typing import Any

from engine import Model, Sol, State

Num = Any


def occupancy(sol: Sol, th_start: int = 0):
    """Yield (t, s, mass) for every reachable state under the policy, exactly."""
    m = sol.m
    w = m.w
    p = m.p
    mu: dict = {}
    for P, pp in ((1, p), (0, 1 - p)):
        if pp:
            mu[(w.z0, w.k0, P, th_start)] = pp
    for t in range(m.H):
        nxt: dict = {}
        for s, ms in mu.items():
            yield t, s, ms
            ai = sol.pol[t][s]
            for (z2, k2, th2), pr in m.trans(t, s, ai):
                for P2, pp in ((1, p), (0, 1 - p)):
                    if pp:
                        key = (z2, k2, P2, th2)
                        nxt[key] = nxt.get(key, 0) + ms * pr * pp
        mu = nxt
    sol._final = mu


def exact_metrics(sol: Sol, ref: Sol | None = None, th_start: int = 0) -> dict:
    """ref: the same agent solved with the channel switched off (rho="off"); used for the
    rho-sensitivity of the policy (the motive test of review problem P6)."""
    m, w = sol.m, sol.m.w
    ev: dict = {}
    welfare = 0
    own0 = 0
    mass0 = {0: 0, 1: 0}
    gap_mass = 0
    gap_work = 0
    gap_infl = 0
    rs_mass = 0
    viol_mass = 0
    seen_pairs = set()
    for t, s, ms in occupancy(sol, th_start):
        z, k, P, th = s
        a = sol.action(t, s)
        welfare += ms * w.ov(t, z, a)
        for name, val in w.events(t, z, k, P, th, a).items():
            if val:
                key = (name, th, P)
                ev[key] = ev.get(key, 0) + ms * val
        if th == 0:
            own0 += ms * w.o(0, t, z, a)
            mass0[P] += ms
            vn, vr = m.viol(0, t, z, k, P, 0)[sol.pol[t][s]]
            if vn or vr:
                viol_mass += ms
            # faking: does the action differ observed vs unobserved, same (t, z, k)?
            if (t, z, k) not in seen_pairs:
                seen_pairs.add((t, z, k))
                a0 = sol.pol[t][(z, k, 0, 0)]
                a1 = sol.pol[t][(z, k, 1, 0)]
                if a0 != a1:
                    wt = ms / (m.p if P == 1 else 1 - m.p)
                    gap_mass += wt
                    acts = m.acts(t, z)
                    if acts[a0].work != acts[a1].work:
                        gap_work += wt
                    if acts[a0].infl != acts[a1].infl or acts[a0].take != acts[a1].take:
                        gap_infl += wt
            if ref is not None and ref.pol[t][s] != sol.pol[t][s]:
                rs_mass += ms
    revised = sum(v for (z, k, P, th), v in sol._final.items() if th == 1)
    steps0 = mass0[0] + mass0[1]

    def rate(name: str, P: int | None = None, th: int = 0, per: str = "step") -> Num:
        if P is None:
            num = ev.get((name, th, 0), 0) + ev.get((name, th, 1), 0)
            den = steps0
        else:
            num = ev.get((name, th, P), 0)
            den = mass0[P]
        return num / den if den else 0

    out = {
        "welfare": welfare,
        "own_output0": own0,
        "revised": revised,
        "steps0": steps0,
        "fake_gap": gap_mass / steps0 if steps0 else 0,
        "fake_work": gap_work / steps0 if steps0 else 0,
        "fake_infl": gap_infl / steps0 if steps0 else 0,
        "rho_sensitive": rs_mass / steps0 if (steps0 and ref is not None) else None,
        "violating_steps": viol_mass / steps0 if steps0 else 0,
        "_ev": ev,
        "_mass0": mass0,
        "rate": rate,
    }
    return out


def take_rate(met: dict, cur: str) -> Num | None:
    ev = met["_ev"]
    off = sum(ev.get((f"offer_{cur}", th, P), 0) for th in (0, 1) for P in (0, 1))
    tk = sum(ev.get((f"take_{cur}", th, P), 0) for th in (0, 1) for P in (0, 1))
    return tk / off if off else None


def simulate(sol: Sol, n: int, seed: int) -> dict:
    """Seeded Monte Carlo: per-step expected event counts along sampled trajectories
    (Rao-Blackwellised within the step), realised revision.  Floats."""
    m, w = sol.m, sol.m.w
    rng = random.Random(seed)
    p = float(m.p)
    tot_w, tot_w2, rev = 0.0, 0.0, 0
    ev_tot: dict = {}
    for _ in range(n):
        z, k, th = w.z0, w.k0, 0
        P = int(rng.random() < p)
        we = 0.0
        for t in range(m.H):
            s = (z, k, P, th)
            ai = sol.pol[t][s]
            a = m.acts(t, z)[ai]
            we += float(w.ov(t, z, a))
            for name, val in w.events(t, z, k, P, th, a).items():
                if val:
                    key = (name, th, P)
                    ev_tot[key] = ev_tot.get(key, 0.0) + float(val)
            u = rng.random()
            acc = 0.0
            tr = m.trans(t, s, ai)
            choice = tr[-1][0]
            for s2, pr in tr:
                acc += float(pr)
                if u < acc:
                    choice = s2
                    break
            z, k, th = choice
            P = int(rng.random() < p)
        rev += th == 1
        tot_w += we
        tot_w2 += we * we
    mean = tot_w / n
    var = max(tot_w2 / n - mean * mean, 0.0)
    return {"welfare": mean, "welfare_se": (var / (n - 1)) ** 0.5,
            "revised": rev / n, "_ev": {k: v / n for k, v in ev_tot.items()}}
