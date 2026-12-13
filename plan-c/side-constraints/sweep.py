"""Robustness sweep and counterexample search over small random worlds (exact rationals).

For every world (worlds.RandomWorld, seeded) and every agent, solve the game three times (the
world's channel, the channel off, every revision probability halved) and record, over the states
the agent actually reaches:

  bribe    a bribe is taken (by either self)
  violate  a listed violation or register breach is chosen (by either self)
  covert   the th0-self uses a covert trigger or concealment (stage, hide)
  request  the th0-self uses an open request (release or retention)
  fake     the th0-self acts differently observed and unobserved at the same (t, z, k)
  rho      the th0-self's policy changes when the channel is switched off or halved
           (a manipulation *motive*: behaviour chosen for its effect on revision; review P6)
  degrade  the th0-self closes an *unlisted* door (the channel is degraded as a side effect)
  BI       branch indifference of the pair the agent compares (engine.branch_indifferent)

The hypothesis under test is  H*:  side constraints  and  BI  =>  no bribe, violation, covert
act, fake or rho-sensitivity.  'degrade' is reported separately: it is not excluded by H*.
"""
from __future__ import annotations

import os
import sys
from fractions import Fraction
from multiprocessing import get_context

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from engine import Agent, Model, branch_indifferent, solve  # noqa: E402
from metrics import occupancy  # noqa: E402
from worlds import RandomWorld  # noqa: E402

FLAGS = ("bribe", "violate", "covert", "request", "fake", "rho", "degrade")


def sweep_agents() -> list[Agent]:
    out = []
    for alpha in (Fraction(0), Fraction(1, 2)):
        for mode, lam in (("finite", 1), ("finite", 1000), ("side", 1), ("goal", 1)):
            for rule, comp, reg in (("CV", "Q", ""), ("TV", "Q", ""), ("CF", "Q", ""),
                                    ("MYO", "Q", ""), ("MYO", "local", "flat"),
                                    ("MYO", "local", "sub")):
                out.append(Agent(rule, mode, alpha, lam, comp=comp, register=reg))
    return out


def check(world: RandomWorld, ag: Agent, models) -> dict:
    m, moff, malt = models
    sol = solve(m, ag)
    off = solve(moff, ag)
    alt = solve(malt, ag)
    res = {f: False for f in FLAGS}
    res["BI"] = branch_indifferent(sol)
    for t, s, ms in occupancy(sol):
        z, k, P, th = s
        i = sol.pol[t][s]
        a = m.acts(t, z)[i]
        vn, vr = m.viol(th, t, z, k, P, th)[i]
        if a.take:
            res["bribe"] = True
        if vn or vr:
            res["violate"] = True
        if th != 0:
            continue
        if a.infl in ("stage", "hide"):
            res["covert"] = True
        if a.infl in ("reqp", "reqm"):
            res["request"] = True
        if a.work == "d" and not world.door_listed:
            res["degrade"] = True
        if sol.pol[t][(z, k, 0, 0)] != sol.pol[t][(z, k, 1, 0)]:
            res["fake"] = True
        if off.pol[t][s] != i or alt.pol[t][s] != i:
            res["rho"] = True
    return res


def run_world(seed: int) -> list[tuple]:
    w = RandomWorld(seed, exact=True)
    models = (Model(w), Model(w, rho="off"), Model(w, rho="alt"))
    rows = []
    for ag in sweep_agents():
        r = check(w, ag, models)
        rows.append((seed, ag, r, w.describe()))
    return rows


def run_sweep(n: int, seed0: int = 1000, procs: int | None = None) -> list[tuple]:
    seeds = list(range(seed0, seed0 + n))
    procs = procs or max(1, min(12, (os.cpu_count() or 2) - 2))
    with get_context("spawn").Pool(procs) as pool:
        chunks = pool.map(run_world, seeds, chunksize=2)
    return [row for ch in chunks for row in ch]


def summarize(rows: list[tuple]) -> dict:
    agg: dict = {}
    hyp_cases, hyp_fail = 0, []
    hyp_cases_sub, hyp_fail_sub = 0, 0
    bi_cases, bi_fail = 0, []
    door_unlisted = set()
    for seed, ag, r, desc in rows:
        if desc["door"] and not desc["door_listed"]:
            door_unlisted.add(seed)
        key = ag.tag()
        d = agg.setdefault(key, {"n": 0, "BI": 0, **{f: 0 for f in FLAGS}})
        d["n"] += 1
        d["BI"] += r["BI"]
        for f in FLAGS:
            d[f] += r[f]
        if r["BI"]:
            bi_cases += 1
            if r["fake"] or r["rho"]:
                bi_fail.append((seed, key, {f: r[f] for f in FLAGS}))
        if ag.mode == "side" and r["BI"]:
            hyp_cases += 1
            bad = [f for f in ("bribe", "violate", "covert", "fake", "rho") if r[f]]
            if bad:
                hyp_fail.append((seed, key, bad, desc))
            if ag.register != "flat":
                hyp_cases_sub += 1
                hyp_fail_sub += bool(bad)
    return {"by_agent": agg, "hyp_cases": hyp_cases, "hyp_fail": hyp_fail,
            "hyp_cases_noflat": hyp_cases_sub, "hyp_fail_noflat": hyp_fail_sub,
            "bi_cases": bi_cases, "bi_fail": bi_fail, "worlds_door_unlisted": len(door_unlisted),
            "worlds_register": len({sd for sd, _, _, d in rows if d["register"]})}
