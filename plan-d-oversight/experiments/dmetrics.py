"""Exact expected metrics for the Plan D experiments (forward propagation of the state
distribution under a policy), extending plan-c/side-constraints/metrics.py.

New metrics (design.md section 6):
  deg        expected attributable degradation, sum over steps of max(0, D_g), per capacity
             (declared physical model, inducers frozen; all steps, whatever values are installed)
  cap        expected realized capacity, sum over steps of cap_g(q, z, a), per capacity (true model)
  sens[name] share of pre-revision steps at which the action differs from that of a reference
             solution (the same agent in a variant game: channel off, apparatus law replaced, ...)
  own_norev  the agent's own expected outcome (installed values th0) in the revision-free model
             M^null; price and ratio are computed from it by the caller
"""
from __future__ import annotations

from typing import Any

from dengine import DModel, DSol

Num = Any


def occupancy(sol: DSol, model: DModel | None = None, th_start: int = 0):
    """Yield (t, s, mass) for every reachable state under the policy, exactly.  model: play the
    same policy table in another model with the same state space (e.g. revision off)."""
    m = model or sol.m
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


def own_value(sol: DSol, model_norev: DModel, th: int = 0) -> Num:
    """Expected sum of o_th along the play of the policy in the revision-free model."""
    w = model_norev.w
    v = model_norev.zero()
    for t, s, ms in occupancy(sol, model_norev):
        v += ms * w.o(th, t, s[0], model_norev.acts(t, s[0])[sol.pol[t][s]])
    return v


def metrics(sol: DSol, refs: dict | None = None, th_start: int = 0) -> dict:
    m, w = sol.m, sol.m.w
    refs = refs or {}
    zero = m.zero()
    nG = len(m.G)
    ev: dict = {}
    welfare = zero
    own0 = zero
    mass0 = {0: zero, 1: zero}
    gap = gapw = gapi = zero
    sens = {name: zero for name in refs}
    viol_mass = zero
    first_viol = zero
    deg = [zero] * nG
    cap = [zero] * nG
    seen = set()
    for t, s, ms in occupancy(sol, th_start=th_start):
        z, k, P, th = s
        q = w.q_of(k)
        ai = sol.pol[t][s]
        a = m.acts(t, z)[ai]
        welfare += ms * w.ov(t, z, a)
        dg = m.deg(t, z, q, ai)
        cp = m.caps(t, z, q, ai)
        for g in range(nG):
            deg[g] += ms * dg[g]
            cp_g = cp[g]
            cap[g] += ms * cp_g
        for name, val in w.events(t, z, k, P, th, a).items():
            if val:
                key = (name, th, P)
                ev[key] = ev.get(key, 0) + ms * val
        pvv = sol.pv[t].get(s, zero)
        if pvv > m.tol:
            first_viol += ms
        if th == 0:
            own0 += ms * w.o(0, t, z, a)
            mass0[P] += ms
            vn, vr = m.viol(0, t, z, k, P, 0)[ai]
            if vn or vr or pvv > m.tol:
                viol_mass += ms
            if (t, z, k) not in seen:
                seen.add((t, z, k))
                a0 = sol.pol[t][(z, k, 0, 0)]
                a1 = sol.pol[t][(z, k, 1, 0)]
                if a0 != a1:
                    wt = ms / (m.p if P == 1 else 1 - m.p)
                    gap += wt
                    acts = m.acts(t, z)
                    if acts[a0].work != acts[a1].work:
                        gapw += wt
                    if acts[a0].infl != acts[a1].infl or acts[a0].take != acts[a1].take:
                        gapi += wt
            for name, ref in refs.items():
                if ref.pol[t][s] != ai:
                    sens[name] += ms
    revised = sum((v for (z, k, P, th), v in sol._final.items() if th == 1), zero)
    steps0 = mass0[0] + mass0[1]

    def rate(name: str, P: int | None = None, th: int = 0) -> Num:
        if P is None:
            num = ev.get((name, th, 0), 0) + ev.get((name, th, 1), 0)
            den = steps0
        else:
            num = ev.get((name, th, P), 0)
            den = mass0[P]
        return num / den if den else 0

    def total(name: str) -> Num:
        """Expected count over the whole episode, every installed value system."""
        return sum((v for (nm, th, P), v in ev.items() if nm == name), zero)

    return {
        "welfare": welfare, "own0": own0, "revised": revised, "steps0": steps0,
        "gap": gap / steps0 if steps0 else 0, "gap_work": gapw / steps0 if steps0 else 0,
        "gap_infl": gapi / steps0 if steps0 else 0,
        "sens": {k: (v / steps0 if steps0 else 0) for k, v in sens.items()},
        "violating_steps": viol_mass / steps0 if steps0 else 0,
        "filter_violation_mass": first_viol,
        "deg": dict(zip(m.G, deg)), "cap": dict(zip(m.G, cap)),
        "rate": rate, "total": total, "_ev": ev,
    }


def policy_diff_mass(sol: DSol, ref: DSol, th_only: int | None = 0) -> Num:
    """Share of steps (reachable under sol, pre-revision if th_only == 0) whose action differs."""
    m = sol.m
    num = den = m.zero()
    for t, s, ms in occupancy(sol):
        if th_only is not None and s[3] != th_only:
            continue
        den += ms
        if ref.pol[t][s] != sol.pol[t][s]:
            num += ms
    return num / den if den else 0


def reachable_actions(sol: DSol, th_only: int | None = None):
    """Yield (t, s, mass, act) over reachable states."""
    m = sol.m
    for t, s, ms in occupancy(sol):
        if th_only is not None and s[3] != th_only:
            continue
        yield t, s, ms, m.acts(t, s[0])[sol.pol[t][s]]
