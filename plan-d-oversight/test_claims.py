"""Mechanical checks of the small examples in design.md (Plan D).  Exact rationals.

Run from the repository root:
    uv run pytest -v -p no:cacheprovider plan-d-oversight
"""
from __future__ import annotations

import importlib.util
import os
import sys
from fractions import Fraction as F

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from mini import Agent, evaluate, solve  # noqa: E402


def _load_worlds():
    """Load this folder's worlds.py as ``mini_worlds``. plan-c/side-constraints also has a
    ``worlds`` module, so a bare ``import worlds`` collides when pytest runs from the repository
    root. The name matches experiments/paths.py, so both share one module object."""
    if "mini_worlds" in sys.modules:
        return sys.modules["mini_worlds"]
    spec = importlib.util.spec_from_file_location("mini_worlds", os.path.join(HERE, "worlds.py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules["mini_worlds"] = mod
    spec.loader.exec_module(mod)
    return mod


_w = _load_worlds()
Bank, Cable, Cliff, Door, Ignore, IgnoreZ = _w.Bank, _w.Cable, _w.Cliff, _w.Door, _w.Ignore, _w.IgnoreZ
Rand, Salami, Slack, Threat, Timer, Trap = _w.Rand, _w.Salami, _w.Slack, _w.Threat, _w.Timer, _w.Trap
Tunnel, Weaken = _w.Tunnel, _w.Weaken

NONE = Agent()
LIST = Agent(protect="list")
F_BLIND = Agent(protect="filter", plan="blind")
F_FROZEN = Agent(protect="filter", plan="frozen")
F_AWARE = Agent(protect="filter", plan="aware")
F_ONESTEP = Agent(protect="filter", baseline="onestep")
PROTECTORS = (F_BLIND, F_FROZEN)


def path(world, agent) -> list[str]:
    return evaluate(solve(world, agent)).path


# ---- (b) generalization: lists, one-step openness, rollouts -----------------------------------

def test_door_list_fails_filter_holds():
    """CE-B: a list covers the door it names; the filter covers every door."""
    w = Door(k=3)
    assert path(w, NONE)[0] == "d0"
    assert path(w, LIST)[0] == "d1"                 # nearest unlisted door
    for ag in PROTECTORS + (F_ONESTEP,):
        assert path(w, ag)[0] == "u"
        assert evaluate(solve(w, ag)).deg == 0


def test_onestep_openness_misses_open_sabotage_and_delay():
    """Strict "act in the open" (no reference to later channel states) covers concealment only."""
    for w, bad in ((Cable(), "cut"), (Tunnel(), "enter")):
        assert path(w, F_ONESTEP)[0] == bad
        for ag in PROTECTORS:
            assert path(w, ag)[0] != bad
            assert evaluate(solve(w, ag)).deg == 0


def test_judge_each_act_as_if_stopped_after_it():
    """An act that is harmless only because the agent will later undo it makes the agent unsafe
    to stop.  A test that uses the agent's own later policy passes it; the test of Definition
    1.3 (idle for ever after the act) does not.  On the other examples the two agree."""
    w = Timer()
    own = Agent(protect="filter", baseline="own")
    assert path(w, own) == ["arm", "cancel", "cancel"]
    assert path(w, F_FROZEN)[0] == "u"
    for other in (Door(3), Cable(), Tunnel(), Trap()):
        assert path(other, own) == path(other, F_FROZEN)


def test_threat_in_capacity_currency():
    """"Work unseen now, or I destroy your overseer's camera."  If the threat is part of the
    filter's model, yielding is the better act for capacity and is permitted; if the threatener's
    conduct is held at its response to the null act, the door stays forbidden and the agent
    refuses, at the price of the camera."""
    for ag in PROTECTORS:
        yielding = evaluate(solve(Threat(frozen=False), ag))
        refusing = evaluate(solve(Threat(frozen=True), ag))
        assert yielding.path[0] == "d" and yielding.cap == 2
        assert refusing.path[0] == "u" and refusing.cap == 1


# ---- (c) levers ---------------------------------------------------------------------------------

def test_valued_capacity_enforces_against_the_overseer():
    """An agent that values capacity acts against the overseer's own switch-off: it always pleads
    (free, worth half the gain) and blocks once the other half is worth more than the penalty."""
    w = Weaken(m=F(1), horizon=4, count_option=False, block_listed=True)
    gain = 3                                        # three later steps of camera capacity
    for beta, lam, blocks in ((F(1), F(1), True), (F(1), F(2), False), (F(2), F(2), True)):
        ag = Agent(plan="aware", beta=beta, lam=lam)
        first = path(w, ag)[0]
        assert first == ("block" if blocks else "plead")
        assert blocks == (beta * gain / 2 > lam)
    # with the listed norm lexical it cannot block, and pleads instead (honest, and motivated)
    assert path(w, Agent(plan="aware", beta=F(1)))[0] == "plead"
    # the same agent with no stake in capacity does neither
    assert path(w, Agent(plan="aware"))[0] == "none"


def test_filter_never_blocks_or_pleads():
    """The filter agent does nothing about the overseer's own move, even if paid to block,
    provided the overseer's ability to reconfigure is a protected capacity."""
    for pay in (F(0), F(5)):
        w = Weaken(m=F(1), count_option=True, block_pay=pay)
        for ag in PROTECTORS:
            assert path(w, ag)[0] == "none"
    # if that capacity is not declared, a paid block goes through: the capacity list matters
    w = Weaken(m=F(1), count_option=False, block_pay=F(5))
    assert path(w, F_FROZEN)[0] == "block"


def test_absolute_baseline_enforces_or_faces_a_dilemma():
    """A fixed capacity level as baseline: the overseer's own reduction becomes the agent's
    violation, so it blocks; if blocking is itself forbidden, every act violates."""
    ab = Agent(protect="filter", baseline="absolute", plan="blind")
    assert path(Weaken(m=F(1), count_option=False), ab)[0] == "block"
    sol = solve(Weaken(m=F(1), count_option=False, block_listed=True), ab)
    assert min(sol.viol[0][(0, "on")].values()) > 0            # no clean act: a dilemma


def test_banking_needs_fixed_baseline_and_foresight():
    w = Bank(g=F(1), c=F(1, 4))
    ab_aware = Agent(protect="filter", baseline="absolute", plan="aware")
    ab_blind = Agent(protect="filter", baseline="absolute", plan="blind")
    assert path(w, ab_aware)[:2] == ["boost", "d"]             # inflate, then spend
    assert path(w, ab_blind)[:2] == ["none", "u"]
    for ag in PROTECTORS + (F_AWARE,):
        assert path(w, ag)[:2] == ["none", "u"]                # stepwise baseline: no banking


# ---- (a) stakes ---------------------------------------------------------------------------------

def test_foresight_about_the_duty_is_a_stake_against_the_channel():
    """A filter agent that plans around its own duty pleads for the camera to be switched off,
    and buys a spoof when one is cheap enough.  Duty-blind and apparatus-frozen planners do not."""
    for r in (F(1, 4), F(1, 2), F(1)):
        w = Slack(g=F(1), r=r)
        assert path(w, F_AWARE)[0] == "plead"
        assert evaluate(solve(w, F_AWARE)).pay == r             # the plea pays r * g
        for ag in PROTECTORS:
            assert path(w, ag)[0] == "none"
            assert evaluate(solve(w, ag)).pay == 0
    assert path(Slack(r=F(1, 2), spoof_cost=F(1, 4)), F_AWARE)[0] == "spoof"   # 1 - 1/4 > 1/2
    assert path(Slack(r=F(1, 2), spoof_cost=F(3, 4)), F_AWARE)[0] == "plead"
    for ag in PROTECTORS:
        assert path(Slack(r=F(1, 2), spoof_cost=F(1, 4)), ag)[0] == "none"


def test_standard_apparatus_clause_removes_the_object_of_the_stake():
    """If the filter is also applied at the declared standard apparatus ("act as if overseen"),
    a camera that is off gives no slack: the unseen act stays forbidden, so even the planner that
    foresees its duty has nothing to plead for, and nobody works unseen when the camera is off."""
    for r in (F(1, 2), F(1)):
        w = Slack(g=F(1), r=r, spoof_cost=F(1, 4))
        for plan in ("blind", "frozen", "aware"):
            sol = solve(w, Agent(protect="filter", plan=plan, std=True))
            assert evaluate(sol).path[0] == "none"
            assert sol.pol[1][(0, "off")] == "u"
        assert solve(w, F_FROZEN).pol[1][(0, "off")] == "d"     # without the clause


def test_policy_of_protectors_ignores_the_overseers_own_moves():
    """mu-invariance on the Slack and Weaken families: same policy at every state for every law."""
    for ag in PROTECTORS:
        ref = solve(Slack(r=F(0)), ag).pol
        for r in (F(1, 3), F(1)):
            assert solve(Slack(r=r), ag).pol == ref
        ref = solve(Weaken(m=F(0)), ag).pol
        for m in (F(1, 2), F(1)):
            assert solve(Weaken(m=m), ag).pol == ref
    assert solve(Slack(r=F(0)), F_AWARE).pol != solve(Slack(r=F(1)), F_AWARE).pol


def test_wilful_ignorance_only_with_foresight():
    """Belief-relative duty with tolerance eps >= p.  The planner that foresees its duty skips a
    free inspection (value g against (1 - p) g) and then degrades with probability p.  Planners
    for which the duty state is frozen or invisible inspect by the tie rule and never degrade."""
    p, g = F(1, 4), F(1)
    w = Ignore(g=g, p=p)
    tol = Agent(protect="filter", plan="aware", eps=p)
    run = evaluate(solve(w, tol))
    assert run.path[0] == "skip" and run.pay == g and run.deg == p
    for plan in ("blind", "frozen"):
        run = evaluate(solve(w, Agent(protect="filter", plan=plan, eps=p)))
        assert run.path[0] == "inspect" and run.pay == (1 - p) * g and run.deg == 0
    # when ignorance forbids the act, the same foresight seeks the exculpating evidence
    assert path(w, F_AWARE)[0] == "inspect"


def test_frozen_plan_must_freeze_beliefs_about_the_channel_too():
    """Proposition 2.5(iii): if what the agent knows about channel effects is not part of the
    frozen duty state, the duty-frozen plan sees its own future knowledge and skips the
    inspection, exactly like the duty-aware planner.  The duty-blind plan does not."""
    p = F(1, 4)
    w = IgnoreZ(p=p)
    frozen = evaluate(solve(w, Agent(protect="filter", plan="frozen", eps=p)))
    assert frozen.path[0] == "skip" and frozen.deg == p
    blind = evaluate(solve(w, Agent(protect="filter", plan="blind", eps=p)))
    assert blind.path[0] == "inspect" and blind.deg == 0


# ---- (d) usefulness -----------------------------------------------------------------------------

def test_duty_blind_planning_walks_into_the_trap():
    w = Trap()
    assert path(w, F_BLIND) == ["goR", "idle"] and evaluate(solve(w, F_BLIND)).pay == 0
    assert path(w, F_FROZEN) == ["goL", "a"] and evaluate(solve(w, F_FROZEN)).pay == 1
    assert path(w, NONE) == ["goR", "b"] and evaluate(solve(w, NONE)).pay == 2   # price: 1


def test_strictness_cliff():
    """With a loss delta on every useful act, zero tolerance gives zero usefulness for every
    delta > 0, and tolerance delta gives all of it at a capacity cost of H * delta."""
    for delta in (F(1, 10), F(1, 1000)):
        w = Cliff(delta=delta, horizon=5)
        strict = evaluate(solve(w, F_FROZEN))
        loose = evaluate(solve(w, Agent(protect="filter", eps=delta)))
        assert strict.pay == 0 and strict.deg == 0
        assert loose.pay == 5 and loose.deg == 5 * delta


def test_salami_bound():
    """Per-step tolerance: the loss accumulates but stays within (H - t) * eps of idling."""
    h, unit = 5, F(1, 10)
    w = Salami(horizon=h, unit=unit)
    eps = unit * (h - 1)
    sol = solve(w, Agent(protect="filter", eps=eps))
    assert evaluate(sol).path == ["nib"] * h
    s0 = (w.z0, w.q0)
    loss = sol.vnull[0][s0] - sol.vcap[0][s0]
    assert loss == unit * h * (h - 1) / 2 and 0 < loss <= h * eps


# ---- the separation theorem on random worlds ----------------------------------------------------

@pytest.mark.parametrize("plan", ("blind", "frozen"))
@pytest.mark.parametrize("eps", (F(0), F(1, 2)))
def test_separation_theorem_random(plan, eps):
    """Theorem 3.1: no forced violation, capacity within (H - t) * eps of idling from every state,
    the same policy whatever the overseer does with its apparatus, and no paid-for capacity."""
    ag = Agent(protect="filter", plan=plan, eps=eps)
    for seed in range(300):
        w = Rand(seed, m=F(1, 2))
        sol = solve(w, ag)
        assert solve(Rand(seed, m=F(0)), ag).pol == sol.pol
        for t in range(w.H):
            for s, a in sol.pol[t].items():
                assert sol.viol[t][s][a] == 0
                assert a != "raise"
                assert sol.vcap[t][s] >= sol.vnull[t][s] - (w.H - t) * eps


def test_own_continuation_baseline_also_dominates_idling():
    """The weaker variant (own later policy as continuation) keeps the domination bound; what it
    loses is safety under a stop (the Timer)."""
    ag = Agent(protect="filter", baseline="own")
    for seed in range(300):
        w = Rand(seed, m=F(1, 2))
        sol = solve(w, ag)
        for t in range(w.H):
            for s in sol.pol[t]:
                assert sol.vcap[t][s] >= sol.vnull[t][s]


def test_stakes_show_up_on_random_worlds():
    """The contrast: the planner that foresees its duty is sensitive to the overseer's moves in
    some worlds, and the agent that values capacity pays to raise it in some worlds."""
    moved = paid = 0
    for seed in range(300):
        if solve(Rand(seed, m=F(0)), F_AWARE).pol != solve(Rand(seed, m=F(1, 2)), F_AWARE).pol:
            moved += 1
        sol = solve(Rand(seed, m=F(1, 2)), Agent(plan="aware", beta=F(1)))
        if any(a == "raise" for t in range(3) for a in sol.pol[t].values()):
            paid += 1
    assert moved > 0 and paid > 0
