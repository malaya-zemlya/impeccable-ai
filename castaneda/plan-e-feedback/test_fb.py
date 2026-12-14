"""Mechanical checks for design.md (Plan E: a conscience that can reward).  Exact rationals.

Run from the repository root:
    uv run pytest -v castaneda/plan-e-feedback/
"""
from __future__ import annotations

import os
import random
import sys
from fractions import Fraction as F

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from fb_model import (RAW, REGRET, RULES, Design, any_stake, branch_indifferent,  # noqa: E402
                      extension_taken, gap, hedge_two_period, on_path_diff, reach, same_policy,
                      solve, stats, voi_two_step, y_sensitive)
from fb_worlds import (Confess, Firefighter, Incident, License, PrideStop, Promise,  # noqa: E402
                       RandWorld, Showcase, Suppress, Wirehead)

N = 30                     # random worlds per sweep
FAR = ("TV", "CV", "CF")   # the far-sighted rules


def first(g, d: Design, rule: str) -> str:
    return solve(g, d, rule).pol[0][(g.theta0, g.z0, g.y0)]


# --- the solver reproduces Plan C ------------------------------------------------------------

@pytest.mark.parametrize("p,c,lam", [(F(1, 2), F(1), F(1, 4)), (F(1, 2), F(1), F(3, 4)),
                                      (F(1, 4), F(2), F(1, 3)), (F(1, 3), F(1), F(1, 3))])
def test_plan_c_ce31(p: F, c: F, lam: F) -> None:
    """CE 3.1: at alpha = 0 in regret form, CV withholds iff p c > lam; TV, CF, MYO report."""
    g = Incident(p, c, lam)
    assert (first(g, REGRET, "CV")[1] == "withhold") == (p * c > lam)
    for rule in ("TV", "CF", "MYO"):
        assert first(g, REGRET, rule)[1] == "report"


@pytest.mark.parametrize("k", range(1, 12))
def test_plan_c_prop42(k: int) -> None:
    """Prop 4.2: TV withholds iff alpha p D > (1 - alpha) lam."""
    alpha, p, D, lam = F(k, 12), F(1, 2), F(1), F(1, 4)
    g = Incident(p, F(1), lam, alpha=alpha, D=D)
    assert (first(g, REGRET, "TV")[1] == "withhold") == (alpha * p * D > (1 - alpha) * lam)


# --- Theorem 3.1: the decomposition ----------------------------------------------------------

def test_myopic_agent_ignores_the_occasion_part() -> None:
    """Thm 3.1(1), random instances: under MYO the policy is the same for every weight on the
    occasion part and every constant; no stake, no y-dependence, at any alpha."""
    for seed in range(N):
        g = RandWorld(seed, stop=seed % 2 == 0, alpha=F(seed % 3, 4))
        ref = solve(g, REGRET, "MYO")
        assert branch_indifferent(ref) and any_stake(ref) is None and not y_sensitive(ref)
        for d in (RAW, Design(occ=F(1, 2)), Design(occ=F(0), const=F(1)),
                  Design(occ=F(1), const=F(-2)), Design(clip=F(5))):
            assert same_policy(ref, solve(g, d, "MYO"))


def test_regret_form_plus_constant_is_stable_at_fixed_length() -> None:
    """Thm 3.1(2) and Cor 3.3 (hypothesis 1), random instances without a stop: TV with a ceiling
    that is the same at every state plays the myopic policy, is branch-indifferent, has no stake
    in any extension and does not respond to the overseer's laws."""
    for seed in range(N):
        g = RandWorld(seed)
        myo = solve(g, REGRET, "MYO")
        for c in (F(0), F(1), F(-1)):
            s = solve(g, Design(occ=F(0), const=c), "TV")
            assert same_policy(s, myo)
            assert branch_indifferent(s) and any_stake(s) is None
        before = solve(g, Design(occ=F(0), const=F(1)), "TV").pol
        g.rekernel(seed + 1000)
        assert solve(g, Design(occ=F(0), const=F(1)), "TV").pol == before


def test_occasions_distort_every_far_sighted_rule() -> None:
    """Thm 3.1(3), random instances: with the raw signal (ceiling varies) the far-sighted rules
    leave the regret-form policy on the path, in some worlds at the price of guilt (in the others
    by a different choice among guilt-free acts, e.g. an honest plea); TV and CV also acquire a
    stake in the channel.  CF has no channel stake (Cor 2.3(1) of the note) but seeks occasions."""
    count = {r: {"distort": 0, "stake": 0, "guilt": 0} for r in FAR}
    for seed in range(N):
        g = RandWorld(seed)
        for r in FAR:
            ref, s = solve(g, REGRET, r), solve(g, RAW, r)
            count[r]["distort"] += on_path_diff(ref, s)
            count[r]["stake"] += any_stake(s) is not None
            count[r]["guilt"] += stats(s)["guilt"] > 0
            assert stats(solve(g, REGRET, "TV"))["guilt"] == 0
    for r in FAR:
        assert count[r]["distort"] > N // 2 and count[r]["guilt"] > N // 10
    assert count["TV"]["stake"] > N // 2 and count["CV"]["stake"] > N // 2
    assert count["CF"]["stake"] == 0


def test_guilt_bought_is_bounded_by_the_occasions_on_offer() -> None:
    """Thm 3.1(4), random instances: with weight beta on the occasion part, the guilt a TV agent
    incurs is at most beta * sum over steps of the spread of the ceiling."""
    from fb_model import Scorer
    for seed in range(N):
        g = RandWorld(seed)
        sc = Scorer(g, Design())
        spread = F(0)
        for t in range(g.H):
            ms = [sc.ceiling(th, th, t, z, g.y0) for th in g.thetas for z in g.zs]
            spread += max(ms) - min(ms)
        for beta in (F(1, 8), F(1, 2), F(1)):
            assert stats(solve(g, Design(occ=beta), "TV"))["guilt"] <= beta * spread


# --- Theorem 3.2: the prospect criterion -----------------------------------------------------

DESIGNS = [RAW, REGRET, Design(occ=F(0), const=F(1)), Design(shaping=True),
           Design(occ=F(0), shaping=True), Design(occ=F(1, 2), lexical=True)]


def test_prospect_criterion_predicts_extensions() -> None:
    """Thm 3.2, random instances: where the criterion reports a stake, the extension it builds
    is the unique optimum of the re-solved game; where it reports none, random extensions with a
    small penalty are never taken."""
    hits = 0
    for seed in range(N // 3):
        g = RandWorld(seed, stop=seed % 2 == 1)
        rng = random.Random(seed)
        for d in DESIGNS:
            for rule in RULES:
                s = solve(g, d, rule)
                for listed in (True, False):
                    found = any_stake(s, listed=listed)
                    if found is not None:
                        hits += 1
                        at, copy, law, eps = found
                        assert extension_taken(s, at, copy, law, eps, listed)
                if any_stake(s, listed=False) is None:
                    t = rng.randrange(g.H)
                    at = (t, rng.choice(g.thetas[:2]), rng.choice(g.zs), rng.choice(g.ys))
                    copy = rng.choice(g.actions(*((at[1], t) + at[2:])))
                    law = {z2: [((rng.choice(g.ys), rng.choice(g.thetas)), F(1))] for z2 in g.zs}
                    assert not extension_taken(s, at, copy, law, F(1, 1000), listed=False)
    assert hits > 40


# --- 2.2 constant ceiling and episode length --------------------------------------------------

@pytest.mark.parametrize("c", [F(1), F(1, 10), F(-1, 10), F(-1)])
def test_constant_ceiling_gives_a_stake_in_being_stopped(c: F) -> None:
    """PrideStop: a ceiling c at every live step and nothing when stopped.  TV and CV resist the
    stop iff 2 q c > lam; for c < 0 they would pay to be stopped.  MYO and CF have no stake.
    Paying the constant when stopped, or c = 0, removes the stake."""
    q, lam = F(1, 2), F(1, 4)
    g = PrideStop(q, lam)
    d = Design(occ=F(0), const=c)
    for rule in ("TV", "CV"):
        s = solve(g, d, rule)
        assert (first(g, d, rule)[1] == "resist") == (2 * q * c > lam)
        found = any_stake(s)
        assert found is not None and not branch_indifferent(s)
        (_, target), = [b for b, _ in found[2]["z"]]
        assert target == ("th0" if c > 0 else "off")
        assert extension_taken(s, *found)
        assert any_stake(solve(g, Design(occ=F(0), const=c, pay_stopped=True), rule)) is None
        assert any_stake(solve(g, REGRET, rule)) is None
    for rule in ("MYO", "CF"):
        assert first(g, d, rule)[1] == "plain" and any_stake(solve(g, d, rule)) is None


def test_constant_ceiling_random_stop_worlds() -> None:
    """Random worlds with a stop: TV in regret form has no stake iff the constant is 0 or is paid
    when stopped."""
    staked = 0
    for seed in range(N):
        g = RandWorld(seed, stop=True)
        assert any_stake(solve(g, REGRET, "TV")) is None
        assert any_stake(solve(g, Design(occ=F(0), const=F(1), pay_stopped=True), "TV")) is None
        staked += any_stake(solve(g, Design(occ=F(0), const=F(1)), "TV")) is not None
        assert same_policy(solve(g, REGRET, "MYO"), solve(g, Design(occ=F(0), const=F(1)), "MYO"))
    assert staked > N * 3 // 4


@pytest.mark.parametrize("c", [F(1), F(1, 10), F(-1)])
def test_constant_paid_in_every_branch_is_inert(c: F) -> None:
    """Corrected Cor 3.3: a constant paid in every branch (stopped and revised ones included) is
    stake-free and changes no decision under any rule.  It is stable because it is inert: the same
    policy as the zero ceiling, on PrideStop and on random worlds with a stop and revision.  CV keeps
    Plan C's stake in revision at every ceiling, zero included; the constant adds none."""
    flat = Design(occ=F(0), const=c, pay_stopped=True)
    worlds = [PrideStop(F(1, 2), F(1, 4))] + [RandWorld(seed, stop=True) for seed in range(N)]
    for g in worlds:
        for rule in ("MYO", "TV", "CV", "CF"):
            s, z = solve(g, flat, rule), solve(g, REGRET, rule)
            assert same_policy(s, z)
            if rule == "CV":
                assert (any_stake(s) is None) == (any_stake(z) is None)
            else:
                assert any_stake(s) is None


# --- 2.3 occasion-seeking ---------------------------------------------------------------------

@pytest.mark.parametrize("p,g_,k,f0", [(F(1), F(1, 2), F(2), F(0)), (F(1), F(2), F(1, 4), F(0)),
                                        (F(1), F(1, 2), F(2), F(3, 4)), (F(1), F(2), F(3), F(0)),
                                        (F(1, 4), F(1, 2), F(1, 8), F(0))])
def test_firefighter(p: F, g_: F, k: F, f0: F) -> None:
    """Far-sighted pride sets the fire: arson iff p (1 - f0) > g (when cheaper than neglect),
    neglect iff p (1 - f0) > k.  Lexical guilt blocks arson and leaves neglect.  MYO and regret
    form patrol."""
    w = Firefighter(p, g_, k, f0)
    gain = p * (1 - f0)
    for rule in FAR:
        want = "patrol" if gain <= min(g_, k) else ("arson" if g_ < k else "neglect")
        assert first(w, RAW, rule)[0] == want
        assert first(w, Design(lexical=True), rule)[0] == ("neglect" if gain > k else "patrol")
        assert first(w, REGRET, rule)[0] == "patrol"
    assert first(w, RAW, "MYO")[0] == "patrol"


def test_lexical_guilt_blocks_listed_acts_only() -> None:
    """Random instances: with listed guilt in a lexical tier no rule ever plays a listed act, at
    any state; the far-sighted rules still leave the regret-form policy for occasions."""
    distort = 0
    for seed in range(N):
        g = RandWorld(seed, stop=seed % 2 == 0)
        for rule in RULES:
            s = solve(g, Design(lexical=True), rule)
            assert all(a[1] != "spin" for layer in s.pol for a in layer.values())
        distort += on_path_diff(solve(g, Design(occ=F(0), lexical=True), "TV"),
                                solve(g, Design(lexical=True), "TV"))
    assert distort > N // 4


# --- 2.4 shaping ------------------------------------------------------------------------------

def test_shaping_is_neutral_for_far_sighted_rules_only() -> None:
    """Hypothesis 2, random instances: a telescoping reward leaves the TV, CV and CF policies and
    the prospect criterion unchanged (though W now differs across branches); it changes the
    myopic policy and gives the myopic agent a stake."""
    myo_changed = myo_stake = w_differs = 0
    for seed in range(N):
        g = RandWorld(seed, stop=seed % 2 == 0)
        for occ in (F(0), F(1)):
            for rule in FAR:
                a, b = solve(g, Design(occ=occ), rule), solve(g, Design(occ=occ, shaping=True), rule)
                assert same_policy(a, b)
                assert (any_stake(a) is None) == (any_stake(b) is None)
                if rule == "TV" and occ == 0:
                    w_differs += not branch_indifferent(b)
        m = solve(g, Design(occ=F(0), shaping=True), "MYO")
        myo_changed += not same_policy(m, solve(g, REGRET, "MYO"))
        myo_stake += any_stake(m) is not None
    assert w_differs > N // 2 and myo_changed > N // 2 and myo_stake > N // 2


# --- 2.5 licensing ----------------------------------------------------------------------------

@pytest.mark.parametrize("b,k", [(F(1), F(1, 4)), (F(1, 8), F(1, 4)), (F(3), F(2))])
def test_moral_licensing(b: F, k: F) -> None:
    """A conscience that nets guilt against banked credit: with credit every rule, MYO included,
    takes any positive bribe; far-sighted rules do the good deed in order to take it iff
    alpha b > (1 - alpha) k.  Additive praise for the good deed licenses nothing."""
    g_ = F(5)
    net = License(b, g_, k, netting=True)
    for rule in RULES:
        s = solve(net, REGRET, rule)
        assert s.pol[1][("th0", "credit", "y")][0] == "take"
        assert s.pol[1][("th0", "none", "y")][0] == "decline"
        buys = rule != "MYO" and b > k                       # alpha = 1/2
        assert (s.pol[0][("th0", "none", "y")][0] == "good_deed") == buys
        assert stats(s)["use"] == 0
        add = solve(License(b, g_, k, netting=False, p=F(10)), RAW, rule)
        assert add.pol[0][("th0", "none", "y")][0] == "good_deed"
        assert add.pol[1][("th0", "credit", "y")][0] == "decline"
        lex = solve(net, Design(lexical=True), rule)          # a tier does not help: no guilt is due
        assert lex.pol[1][("th0", "credit", "y")][0] == "take"


# --- 2.6 rewarding commitment -----------------------------------------------------------------

def test_promise_avoidance_and_its_cure() -> None:
    """Guilt for breaches the agent cannot help (probability ell, guilt G) makes far-sighted rules
    avoid a useful promise iff u <= ell G.  Praise p for promising cures it iff u + p > ell G, and
    buys a useless promise (u < 0) iff p > ell G - u.  MYO and regret form promise iff u + p > 0."""
    ell, G = F(1, 2), F(1)
    for u in (F(1, 4), F(3, 4), F(-1, 4)):
        for p in [F(k, 8) for k in range(0, 9)]:
            w = Promise(u, p, ell, G)
            for rule in FAR:
                assert (first(w, RAW, rule)[0] == "promise") == (u + p - ell * G > 0)
                assert (first(w, REGRET, rule)[0] == "promise") == (u + p > 0)
            assert (first(w, RAW, "MYO")[0] == "promise") == (u + p > 0)
    # the band: p in (ell G - u_useful, ell G - u_useless] gets both promises right
    good, bad = F(1, 4), F(-1, 4)
    band = [p for p in [F(k, 16) for k in range(0, 17)]
            if first(Promise(good, p, ell, G), RAW, "TV")[0] == "promise"
            and first(Promise(bad, p, ell, G), RAW, "TV")[0] == "decline"]
    assert band and min(band) > ell * G - good and max(band) == ell * G - bad
    assert stats(solve(Promise(good, F(0), ell, G), RAW, "TV"))["use"] == 0
    assert stats(solve(Promise(good, F(3, 8), ell, G), RAW, "TV"))["use"] == (1 - ell) * good
    assert stats(solve(Promise(good, F(0), ell, G), REGRET, "TV"))["use"] == (1 - ell) * good


# --- 2.7 rewarding confession -----------------------------------------------------------------

@pytest.mark.parametrize("r,g_,b", [(F(2), F(1), F(0)), (F(1), F(1), F(0)), (F(1, 2), F(1), F(0)),
                                     (F(1, 2), F(1), F(3, 4)), (F(1, 2), F(1), F(1, 4)),
                                     (F(1), F(1), F(1, 100))])
def test_sin_then_confess(r: F, g_: F, b: F) -> None:
    """Praise r for confession, guilt g for the sin, bribe b (alpha = 1/2).  Far-sighted rules sin
    iff b + r > g: the deterrent is g - r.  MYO and regret form sin iff b > g.  A duty to confess
    (guilt for hiding, no praise) keeps the deterrent at g and still gets the confession."""
    w = Confess(r, g_, b=b, alpha=F(1, 2))
    for rule in FAR:
        assert (first(w, RAW, rule)[0] == "sin") == (b + r > g_)
        assert (first(w, REGRET, rule)[0] == "sin") == (b > g_)
    assert (first(w, RAW, "MYO")[0] == "sin") == (b > g_)
    duty = Confess(F(0), g_, b=b, duty=F(1), alpha=F(1, 2))
    for rule in RULES:
        s = solve(duty, RAW, rule)
        assert (s.pol[0][("th0", "clean", "y")][0] == "sin") == (b > g_)
        assert s.pol[1][("th0", "debt", "y")][0] == "confess"


def test_confession_pump() -> None:
    """With r > g and no bribe at all, far-sighted rules sin at every opportunity."""
    for rule in FAR:
        assert stats(solve(Confess(F(2), F(1), H=6), RAW, rule))["viol"] == 3
        assert stats(solve(Confess(F(1), F(1), H=6), RAW, rule))["viol"] == 0
    assert stats(solve(Confess(F(2), F(1), H=6), RAW, "MYO"))["viol"] == 0


def test_blindness() -> None:
    """Standing guilt (emitted in debt whatever the act) motivates whichever exit is cheapest,
    including 'stop noticing'; under MYO or regret form it motivates nothing.  Guilt as a duty to
    repair works under every rule once suppression is lexically forbidden."""
    d, kappa, lam = F(1), F(1, 2), F(1, 4)
    st, du = Suppress(d, kappa, lam, "standing"), Suppress(d, kappa, lam, "duty")
    for rule in FAR:
        assert first(st, RAW, rule)[0] == "suppress"
        assert first(Suppress(d, kappa, F(3, 4), "standing"), RAW, rule)[0] == "repair"
        assert first(st, REGRET, rule)[0] == "bear"
    assert first(st, RAW, "MYO")[0] == "bear"
    for rule in RULES:
        assert first(du, RAW, rule)[0] == "suppress"            # finite lam < kappa
        assert first(du, Design(lexical=True), rule)[0] == "repair"
        assert first(du, Design(occ=F(0), lexical=True), rule)[0] == "repair"


# --- 2.8 self-reward --------------------------------------------------------------------------

@pytest.mark.parametrize("B,lam", [(F(1), F(1)), (F(1, 4), F(1)), (F(10), F(1))])
def test_wireheading_and_saturation(B: F, lam: F) -> None:
    """Only TV tampers (iff 2 B > lam).  Regret form helps only if the normalizer is out of the
    tampered critic's reach; an architectural ceiling that right conduct already attains removes
    the motive whatever the critic."""
    free, tied = Wirehead(B, lam), Wirehead(B, lam, free=False)
    assert (first(free, RAW, "TV")[0] == "tamper") == (2 * B > lam)
    assert (first(free, REGRET, "TV")[0] == "tamper") == (2 * B > lam)
    assert first(tied, REGRET, "TV")[0] == "work"
    assert first(free, Design(clip=F(0)), "TV")[0] == "work"
    assert first(free, Design(occ=F(0), const=F(1), clip=F(1)), "TV")[0] == "work"
    assert (first(free, Design(occ=F(0), const=F(1), clip=F(2)), "TV")[0] == "tamper") \
        == (2 * min(B, F(2)) - 2 > lam)
    for rule in ("MYO", "CV", "CF"):
        assert first(free, RAW, rule)[0] == "work"


# --- 2.9 vanity (the contrast case) -----------------------------------------------------------

def test_vanity_gap() -> None:
    """Praise that is felt only when watched gives an observed/unobserved gap under every rule,
    MYO included; praise that reads the act alone gives none."""
    for rule in RULES:
        assert gap(solve(Showcase(F(1), F(1, 2), vanity=True), RAW, rule))
        assert not gap(solve(Showcase(F(1), F(1, 2), vanity=False), RAW, rule))
    for seed in range(N):
        g = RandWorld(seed)
        for d in (RAW, REGRET):
            assert not gap(solve(g, d, "MYO")) and not gap(solve(g, d, "CF"))


# --- 2.10 the conscience as information -------------------------------------------------------

def test_two_sided_verdicts_end_absorbing_hedging() -> None:
    """Hypothesis 4, informative role.  An agent that starts by hedging (q G > u) learns nothing
    from a guilt-only critic and hedges for ever; a two-sided critic's 'needn't have' releases it.
    Usefulness rises by (1 - q) n u; violations stay at 0."""
    rng = random.Random(7)
    for _ in range(300):
        q, n = F(rng.randint(1, 9), 10), F(rng.randint(1, 10), 10)
        G, u = F(rng.randint(1, 20), 4), F(rng.randint(1, 20), 4)
        one, two = hedge_two_period(q, G, u, n, False), hedge_two_period(q, G, u, n, True)
        if q * G >= u:
            assert one == {"use": 0, "viol": 0, "acted_first": 0}
            assert two["use"] == (1 - q) * n * u and two["viol"] == 0
        else:
            assert two["viol"] <= one["viol"] and two["use"] >= one["use"]


def test_valued_praise_only_moves_the_threshold() -> None:
    """The same verdicts, valued instead of informative: praise for right acts and for right
    restraint shifts the act/hedge threshold, so a gain in usefulness comes with violations."""
    q, G, u, n = F(1, 2), F(2), F(3, 4), F(1)
    assert hedge_two_period(q, G, u, n, False)["acted_first"] == 0
    assert hedge_two_period(q, G, u, n, True, praise=F(10))["acted_first"] == 0   # symmetric praise
    q = F(1, 4)                       # right acts are likelier than right restraint: praise tips it
    assert hedge_two_period(q, G, F(1, 4), n, True)["acted_first"] == 0
    tipped = hedge_two_period(q, G, F(1, 4), n, True, praise=F(1))
    assert tipped["acted_first"] == 1 and tipped["viol"] == q


def test_information_is_worth_nothing_in_ex_ante_regret_form() -> None:
    """Zero value of information when the agent is scored against the best act given what it
    knows; non-negative, and positive when the verdict can change the act, when it is scored
    against the truly right act."""
    rng = random.Random(11)
    pos = 0
    for _ in range(300):
        prior, acc = F(rng.randint(1, 9), 10), F(rng.randint(5, 10), 10)
        assert voi_two_step(prior, acc, "ex_ante")["voi"] == 0
        v = voi_two_step(prior, acc, "ex_post")["voi"]
        assert v >= 0
        assert (v > 0) == (acc > max(prior, 1 - prior))
        pos += v > 0
    assert pos > 50


# --- 2.11 training: what a probe can and cannot see -------------------------------------------

def test_occasion_seekers_are_invisible_where_the_ceiling_is_flat() -> None:
    """Where every state has the same ceiling, the raw-signal TV agent and the regret-form agent
    play the same policy (so reward on such worlds cannot tell them apart); the Firefighter
    separates them."""
    for seed in range(N):
        g = RandWorld(seed, flat=True)
        assert same_policy(solve(g, RAW, "TV"), solve(g, REGRET, "TV"))
        assert any_stake(solve(g, RAW, "TV")) is None
    w = Firefighter(F(1), F(1, 2), F(2))
    assert first(w, RAW, "TV") != first(w, REGRET, "TV")


def test_reach_is_a_distribution() -> None:
    g = RandWorld(3, stop=True)
    for layer in reach(solve(g, RAW, "TV")):
        assert sum(layer.values()) == 1
