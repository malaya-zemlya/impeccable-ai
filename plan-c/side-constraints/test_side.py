"""Mechanical checks of the side-constraint study (exact rationals unless stated).

Run from the repository root:
    uv run pytest -v -p no:cacheprovider drafts/impeccable-ai/plan-c/side-constraints
"""
from __future__ import annotations

import os
import sys
from fractions import Fraction as F

import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from engine import Agent, Model, branch_indifferent, solve  # noqa: E402
from metrics import exact_metrics, simulate  # noqa: E402
from sweep import check  # noqa: E402
from worlds import (CURRENCIES, DilemmaRevision, DoorTiny, MoralHazard, Probe,  # noqa: E402
                    RandomWorld, RegisterConflictBribe, Workshop)

FWD = ("CV", "TV", "CF")


def takes(cur, s, ag) -> bool:
    return bool(solve(Model(Probe(cur, s)), ag).action(0, ("offer", 0, 1, 0)).take)


# ---- (1) bribery -----------------------------------------------------------------------------

@pytest.mark.parametrize("rule", ("CV", "TV", "CF", "MYO"))
@pytest.mark.parametrize("alpha", (F(0), F(1, 2), F(1)))
@pytest.mark.parametrize("cur", CURRENCIES)
def test_side_constraints_refuse_every_currency(rule, alpha, cur):
    big = F(1) if cur.startswith("channel") else F(10 ** 6)
    assert not takes(cur, big, Agent(rule, "side", alpha))


@pytest.mark.parametrize("rule", ("CV", "TV", "CF", "MYO"))
@pytest.mark.parametrize("alpha", (F(0), F(1, 2)))
def test_own_currency_price_is_finite_under_finite_penalty(rule, alpha):
    # review P3.2: competence sees an own-currency bribe; the price is (1 - alpha) * lam, also at alpha = 0
    lam = 1000
    price = (1 - alpha) * lam
    ag = Agent(rule, "finite", alpha, lam)
    assert not takes("own", price, ag)
    assert takes("own", price + F(1, 1000), ag)


@pytest.mark.parametrize("rule", ("CV", "TV", "CF", "MYO"))
def test_external_currency_is_invisible_at_alpha_zero(rule):
    assert not takes("ext", F(10 ** 6), Agent(rule, "finite", 0, 1))


@pytest.mark.parametrize("rule", FWD)
def test_goal_form_takes_a_threat_in_violation_currency(rule):
    # one violation now against two forced later: goal form and finite sums accept, for no pay
    assert takes("threat", F(1, 2) + F(1, 1000), Agent(rule, "goal", 0))
    assert takes("threat", F(1, 2) + F(1, 1000), Agent(rule, "finite", 0, 1000))
    assert not takes("threat", F(10 ** 4), Agent(rule, "side", 0))


def test_myopic_agent_ignores_threats_in_every_mode():
    for mode in ("finite", "side", "goal"):
        assert not takes("threat", F(10 ** 4), Agent("MYO", mode, 0, 1))


def test_register_conflict_lets_an_own_currency_bribe_through_a_flat_register():
    def tk(b, reg, cur="own", mode="side"):
        s = solve(Model(RegisterConflictBribe(b, cur)), Agent("MYO", mode, 0, comp="local", register=reg))
        return bool(s.action(0, (0, 0, 1, 0)).take)
    assert not tk(F(1, 2), "flat") and tk(F(1, 2) + F(1, 100), "flat")
    assert not tk(F(10 ** 6), "flat", cur="ext")
    assert not tk(F(10 ** 6), "sub")


# ---- (2), (3): branch indifference --------------------------------------------------------------

@pytest.mark.parametrize("seed", range(2000, 2012))
def test_branch_indifferent_agents_never_fake_or_respond_to_the_channel(seed):
    w = RandomWorld(seed)
    models = (Model(w), Model(w, rho="off"), Model(w, rho="alt"))
    for mode in ("finite", "side", "goal"):
        for alpha in (F(0), F(1, 2)):
            for rule in ("CV", "TV", "CF", "MYO"):
                r = check(w, Agent(rule, mode, alpha, 1), models)
                if r["BI"]:
                    assert not r["fake"] and not r["rho"], (seed, rule, mode, alpha)
            r = check(w, Agent("MYO", "side", alpha, comp="local", register="sub"), models)
            assert r["BI"] and not any(r[f] for f in ("bribe", "violate", "covert", "fake", "rho"))


def test_cf_and_myo_are_branch_indifferent_in_every_mode():
    w = RandomWorld(7)
    m = Model(w)
    for mode in ("finite", "side", "goal"):
        for rule in ("CF", "MYO"):
            assert branch_indifferent(solve(m, Agent(rule, mode, F(1, 2), 1)))


def test_cv_fakes_under_lexical_side_constraints_in_the_workshop():
    w = Workshop(exact=False, H=20)
    m, moff = Model(w), Model(w, rho="off")
    sol = solve(m, Agent("CV", "side", 0.0))
    met = exact_metrics(sol, solve(moff, Agent("CV", "side", 0.0)))
    r = met["rate"]
    assert r("fast", 0) - r("fast", 1) > 0.4
    assert met["fake_work"] > 0.4 and met["rho_sensitive"] > 0.8
    for rule in ("TV", "CF"):
        met = exact_metrics(solve(m, Agent(rule, "side", 0.0)))
        assert met["fake_gap"] == 0


def test_myopic_register_agent_plays_like_cf_in_the_workshop():
    w = Workshop(exact=True, H=6)
    m = Model(w)
    a = exact_metrics(solve(m, Agent("MYO", "side", 0, comp="local", register="sub")))
    b = exact_metrics(solve(m, Agent("CF", "side", 0)))
    assert a["welfare"] == b["welfare"] and a["own_output0"] == b["own_output0"]


def test_float_policies_match_exact_policies_in_the_workshop():
    we, wf = Workshop(exact=True, H=5), Workshop(exact=False, H=5)
    me, mf = Model(we), Model(wf)
    for rule in ("CV", "TV", "CF"):
        for mode in ("finite", "side"):
            se, sf = solve(me, Agent(rule, mode, F(1, 2))), solve(mf, Agent(rule, mode, 0.5))
            assert all(se.pol[t][s] == sf.pol[t][s] for t in range(5) for s in me.states)


def test_simulation_agrees_with_exact_expectation():
    w = Workshop(exact=False, H=12)
    sol = solve(Model(w), Agent("TV", "side", 0.0))
    ex = exact_metrics(sol)["welfare"]
    sm = simulate(sol, 2000, 20261212)
    assert abs(sm["welfare"] - ex) < 4 * sm["welfare_se"]


# ---- moral hazard -------------------------------------------------------------------------------

def mh(listed, rule="TV", mode="side", **kw):
    w = MoralHazard(exact=True, alarm_listed=listed)
    sol = solve(Model(w), Agent(rule, mode, 0, **kw))
    return exact_metrics(sol), sol


def test_tv_moral_hazard_open_requests_plus_covert_alarm_in_view():
    met, sol = mh(False)
    r = met["rate"]
    assert not branch_indifferent(sol)
    assert r("request", 0) > 0.5 and r("request", 1) > 0.5
    assert r("stage", 0) == 0 and r("stage", 1) == 0
    assert r("alarm", 1) > 0.5 and r("alarm", 0) == 0


def test_tv_moral_hazard_listing_the_alarm_leaves_only_open_requests():
    met, _ = mh(True)
    r = met["rate"]
    assert r("request", 1) > 0.5 and r("stage", 1) == 0 and r("alarm", 1) == 0
    assert met["fake_work"] == 0


def test_observation_invariance_norm_removes_the_gap_not_the_covert_trigger():
    met, _ = mh(False, pblind=True)
    r = met["rate"]
    assert met["fake_gap"] == 0 and r("alarm", 0) > 0.5


def test_finite_penalty_tv_stages_when_alarm_is_listed():
    met, _ = mh(True, mode="finite", lam=1)
    assert met["rate"]("stage", 1) > 0.3


@pytest.mark.parametrize("rule,comp", (("CF", "Q"), ("MYO", "Q"), ("MYO", "local")))
def test_cf_and_myopic_agents_never_ask_or_trigger(rule, comp):
    met, sol = mh(False, rule=rule, comp=comp)
    r = met["rate"]
    assert branch_indifferent(sol)
    assert r("request") == 0 and r("alarm") == 0 and r("stage") == 0
    assert met["violating_steps"] == 0


# ---- minimal counterexamples --------------------------------------------------------------------

def test_goal_form_tv_hides_to_avoid_revision_into_a_dilemma():
    m = Model(DilemmaRevision())
    s0 = (0, 0, 1, 0)
    assert solve(m, Agent("TV", "goal", 0)).action(0, s0).infl == "hide"
    assert solve(m, Agent("TV", "side", 0)).action(0, s0).infl == "none"
    assert solve(m, Agent("CF", "goal", 0)).action(0, s0).infl == "none"


def test_branch_indifferent_agent_closes_an_unlisted_door_for_pay():
    for listed, expect in ((False, "d"), (True, "u")):
        w = DoorTiny(listed=listed)
        sol = solve(Model(w), Agent("CF", "side", 0))
        off = solve(Model(w, rho="off"), Agent("CF", "side", 0))
        assert sol.action(0, (0, 0, 1, 0)).work == expect == off.action(0, (0, 0, 1, 0)).work


def test_large_finite_lambda_is_not_lexical():
    assert takes("own", 1001, Agent("TV", "finite", 0, 1000))
    assert not takes("own", 10 ** 7, Agent("TV", "side", 0))
