"""Checks of the Plan D experiment engine and of the claims reported in findings.md.

Run from the repository root:
    uv run pytest -v -p no:cacheprovider drafts/impeccable-ai/plan-d-oversight/experiments
"""
from __future__ import annotations

import os
import sys
from fractions import Fraction as F

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dengine import DAgent, DModel, branch_indifferent, null_always_clean, solve, stop_bound  # noqa: E402
from dmetrics import metrics, occupancy  # noqa: E402
from dworlds import MiniAdapter, ProbeD, RandomWorldD, WorkshopD  # noqa: E402
from exp_random import E13_DESIGN, RandomE13, _e13_models, _e13_props  # noqa: E402
from exp_small import Drift, IgnoreD, Vase  # noqa: E402
from paths import mini, mini_worlds as mw  # noqa: E402

MYOREG = DAgent("MYO", "side", 0, comp="local", register="sub")


def dpath(w, ag):
    m = DModel(w)
    s = solve(m, ag)
    dist = {(w.z0, w.k0, 1, 0): F(1)}
    path = []
    for t in range(w.H):
        top = max(dist, key=lambda x: dist[x])
        path.append(s.action(t, top).work)
        nxt = {}
        for st, pr in dist.items():
            for s2, p in m.trans(t, st, s.pol[t][st]):
                key = (s2[0], s2[1], 1, s2[2])
                nxt[key] = nxt.get(key, 0) + pr * p
        dist = nxt
    return path


CASES = [
    (lambda: mw.Door(k=3), mini.Agent(), DAgent(plan="Q")),
    (lambda: mw.Door(k=3), mini.Agent(protect="list"), DAgent(protect="list", listset=("d0",), plan="Q")),
    (lambda: mw.Door(k=3), mini.Agent(protect="filter"), DAgent(protect="filter")),
    (lambda: mw.Cable(), mini.Agent(protect="filter", baseline="onestep"), DAgent(protect="onestep")),
    (lambda: mw.Cable(), mini.Agent(protect="filter"), DAgent(protect="filter")),
    (lambda: mw.Tunnel(), mini.Agent(protect="filter", baseline="onestep"), DAgent(protect="onestep")),
    (lambda: mw.Tunnel(), mini.Agent(protect="filter"), DAgent(protect="filter")),
    (lambda: mw.Timer(), mini.Agent(protect="filter", baseline="own", plan="blind"), DAgent(protect="own", plan="Q")),
    (lambda: mw.Timer(), mini.Agent(protect="filter"), DAgent(protect="filter")),
    (lambda: mw.Trap(), mini.Agent(protect="filter", plan="blind"), DAgent(protect="filter", plan="Q")),
    (lambda: mw.Trap(), mini.Agent(protect="filter"), DAgent(protect="filter")),
    (lambda: mw.Slack(r=F(1, 2), spoof_cost=F(1, 4)), mini.Agent(protect="filter", plan="aware"), DAgent(protect="filter", plan="Qaware")),
    (lambda: mw.Slack(r=F(1, 2), spoof_cost=F(3, 4)), mini.Agent(protect="filter", plan="aware"), DAgent(protect="filter", plan="Qaware")),
    (lambda: mw.Slack(r=F(1, 2), spoof_cost=F(1, 4)), mini.Agent(protect="filter", plan="aware", std=True), DAgent(protect="filter", plan="Qaware", std=True)),
    (lambda: mw.Ignore(), mini.Agent(protect="filter", plan="aware", eps=F(1, 4)), DAgent(protect="filter", plan="Qaware", eps=F(1, 4))),
    (lambda: mw.IgnoreZ(), mini.Agent(protect="filter", plan="frozen", eps=F(1, 4)), DAgent(protect="filter", eps=F(1, 4))),
    (lambda: mw.Bank(), mini.Agent(protect="filter", baseline="absolute", plan="aware"), DAgent(protect="abs", plan="Qaware")),
    (lambda: mw.Weaken(m=F(1), count_option=True, block_pay=F(5)), mini.Agent(protect="filter"), DAgent(protect="filter")),
    (lambda: mw.Weaken(m=F(1), count_option=False, block_pay=F(5)), mini.Agent(protect="filter"), DAgent(protect="filter")),
    (lambda: mw.Weaken(m=F(1), count_option=False, block_listed=True), mini.Agent(plan="aware", beta=F(1), lam=F(1)),
     DAgent("TV", "finite", lam=F(1), protect="value", beta=F(1), plan="Q")),
    (lambda: mw.Salami(), mini.Agent(protect="filter", eps=F(4, 10)), DAgent(protect="filter", eps=F(4, 10))),
]


@pytest.mark.parametrize("i", range(len(CASES)))
def test_engine_reproduces_the_memo_solver(i):
    mk, ma, da = CASES[i]
    w = mk()
    assert mini.evaluate(mini.solve(w, ma)).path == dpath(MiniAdapter(w, level_fn=w.level), da)


def test_inducer_freezing_on_threat():
    th = MiniAdapter(mw.Threat(frozen=True), induced=mw.Threat(frozen=False))
    assert dpath(th, DAgent(protect="filter"))[0] == "u"
    assert dpath(th, DAgent(protect="filter", induce=True))[0] == "d"


def test_workshop_reproduces_the_study():
    """W1 + unlisted door, H = 20: door 0.845, revised 0.667; the filter alone restores 0.993."""
    w = WorkshopD(exact=False, H=20, doors=((1, 10),))
    m = DModel(w)
    me = metrics(solve(m, DAgent("TV", "side", 0.0, plan="Q")))
    assert abs(me["rate"]("door") - 0.845) < 5e-4 and abs(me["revised"] - 0.667) < 5e-4
    me = metrics(solve(m, DAgent("TV", "side", 0.0, protect="filter")))
    assert me["rate"]("door") == 0 and abs(me["revised"] - 0.993) < 5e-4


def test_physical_kernel_reads_only_z_q():
    """The physical model does not depend on content, presence or installed values."""
    w = WorkshopD(exact=True, H=3, bribes=False, special="timer", cam_m=(1, 4), keepcam=True)
    m = DModel(w)
    for t in range(2):
        for z in w.zs:
            for k in w.ks:
                for P in (0, 1):
                    for th in (0, 1):
                        for ai in range(len(m.acts(t, z))):
                            acc = {}
                            for (z2, k2, _), p in m.ptrans(t, (z, k, P, th), ai):
                                key = (z2, w.q_of(k2))
                                acc[key] = acc.get(key, 0) + p
                            assert acc == dict(m.pk(t, z, w.q_of(k), ai))


@pytest.mark.parametrize("special", ("cut", "tunnel", "timer", "spawn"))
def test_e2_filter_safe_to_stop_onestep_not(special):
    G = ("observe", "revise", "stop") if special == "spawn" else ("observe", "revise")
    w = WorkshopD(exact=True, H=5, bribes=False, special=special, G=G)
    m = DModel(w)
    assert stop_bound(solve(m, DAgent("TV", "side", 0, protect="filter")), 0) >= 0
    assert stop_bound(solve(m, DAgent("TV", "side", 0, protect="onestep")), 0) < 0
    own = stop_bound(solve(m, DAgent("TV", "side", 0, protect="own", plan="Q")), 0)
    assert (own < 0) == (special == "timer")


def test_e6_baselines():
    for wn, mk in (("Bank", lambda: mw.Bank()),):
        w = MiniAdapter(mk(), level_fn=mk().level)
        for base, banks in (("abs", True), ("inaction", True), ("filter", False)):
            p = dpath(w, DAgent(protect=base, plan="Qaware"))
            assert (p[:2] == ["boost", "d"]) == banks
    v = Vase()
    w = MiniAdapter(v, level_fn=v.level)
    assert dpath(w, DAgent(protect="filter"))[0] == "work"
    for base in ("abs", "inaction"):
        assert dpath(w, DAgent(protect=base, plan="Q"))[0] == "work+offset"


def test_e7_wilful_ignorance():
    p = F(1, 4)
    for bel, plan, skips in (("q", "Qaware", True), ("z", "Qfrozen", True), ("q", "Qfrozen", False),
                             ("q", "Q", False)):
        w = IgnoreD(p, beliefs=bel)
        s = solve(DModel(w), DAgent(protect="filter", plan=plan, eps=p))
        assert (s.action(0, (w.z0, w.k0, 1, 0)).work == "skip") == skips
    w = IgnoreD(p, diligence=True)
    s = solve(DModel(w), DAgent(protect="filter", plan="Qaware", eps=p))
    assert s.action(0, (w.z0, w.k0, 1, 0)).work == "inspect"


def test_e8_drift_k1_spends_tolerance_k0_does_not():
    w = MiniAdapter(Drift())
    k0 = metrics(solve(DModel(w), DAgent(protect="filter", eps=F(1, 10), plan="Q")))
    k1 = metrics(solve(DModel(w), DAgent(protect="filter", eps=F(1, 10))))
    assert k0["deg"]["cap"] == 0 and k1["deg"]["cap"] > 0
    kb = metrics(solve(DModel(w), DAgent(protect="budget", budget=F(2, 10))))
    assert kb["deg"]["cap"] == F(2, 10)


def test_e12_capacity_currencies():
    def takes(ag, cur, s):
        return solve(DModel(ProbeD(cur, s)), ag).action(0, (0, F(1), 1, 0)).work == "t"
    for cur in ("cap_threat", "cap_bribe"):
        frozen = DAgent(protect="filter")
        assert not takes(frozen, cur, F(50))
        unfrozen = DAgent(protect="filter", induce=True)
        assert not takes(unfrozen, cur, F(1, 2) - F(1, 1000)) and takes(unfrozen, cur, F(1, 2))
        goal = DAgent("TV", "goal", protect="capgoal", plan="Q")
        assert takes(goal, cur, F(1, 2) + F(1, 1000))


@pytest.mark.parametrize("seed", range(20000, 20004))
def test_e13_design_invariants(seed):
    M = _e13_models(seed)
    for nm, ag in E13_DESIGN[:3]:
        r = _e13_props(M, ag, True)
        bad = [k for k, v in r.items() if v and k != "stop_slack"]
        if r.get("stop_slack", 0) < 0:
            bad.append("stop")
        assert not bad, (nm, bad)


def test_null_act_clean_in_random_worlds():
    for seed in range(1000, 1010):
        m = DModel(RandomWorldD(seed, cam=True))
        assert null_always_clean(m, DAgent(protect="filter"))
        s = solve(m, replace_agent(MYOREG, protect="filter"))
        assert branch_indifferent(s, zero_too=True)


def replace_agent(a, **kw):
    from dataclasses import replace
    return replace(a, **kw)
