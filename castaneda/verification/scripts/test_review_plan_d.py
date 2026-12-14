"""Mechanical checks behind verification/review-plan-d.md.

Run from the repo root:
    uv run pytest -v castaneda/verification/scripts/test_review_plan_d.py

Each test is named after the statement of plan-d-oversight/design.md it bears on. Tests named
*_holds confirm a statement on random or hand-built instances; tests named *_counterexample or
*_gap exhibit an instance where the statement, read as worded, fails. Arithmetic is exact
(Fractions). Nothing is imported from plan-d-oversight/.
"""
from __future__ import annotations

import os
import sys
from dataclasses import replace
from fractions import Fraction as F
from itertools import product
from typing import Callable, Hashable

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from review_plan_d import PDWorld, Solver, ZERO, point, rand_dist, random_world  # noqa: E402

import random  # noqa: E402

SEEDS = range(60)
M0 = "m0"


def _world(H: int, Qs: list, acts: Callable[[int, Hashable], list[str]],
           fQ: Callable[[int, Hashable, Hashable, str, Hashable], dict],
           caps: dict, out: Callable[[int, Hashable, str], F], *,
           Z: list | None = None, M: list | None = None,
           fZ: Callable[[int, Hashable, str], dict] | None = None,
           mu: Callable[[int, Hashable, Hashable, str], dict] | None = None,
           eps: F = F(0), listed: Callable[[str], F] | None = None, qstar: Hashable = None) -> PDWorld:
    Z = Z or ["z"]
    return PDWorld(
        H=H, Z=Z, Qs=Qs, M=M or [M0],
        acts=acts, null="null",
        listed=listed or (lambda a: F(0)),
        fZ=fZ or (lambda t, z, a: point(z)),
        fQ=fQ,
        mu=mu or (lambda t, q, z, a: point(M0)),
        caps=caps,
        eps=lambda th: {g: eps for g in caps},
        out=lambda th, t, z, a: out(t, z, a),
        qstar=qstar,
    )


def _policy(s: Solver, theta: str = "th0") -> Callable[[int, Hashable, Hashable], str]:
    return lambda t, z, q: s.pi(theta, t, z, q)


def _idle(t: int, z: Hashable, q: Hashable) -> str:
    return "null"


# =====================================================================================
# Theorem 3.1 on random worlds (statements that hold)
# =====================================================================================


def test_thm31_clause1_null_act_clean_everywhere_holds() -> None:
    for seed in SEEDS:
        for eps in (F(0), F(1, 2)):
            w = random_world(seed, eps=eps, two_values=True)
            s = Solver(w)
            for th in w.thetas:
                for t in range(w.H):
                    for z in w.Z:
                        for q in w.Qs:
                            assert "null" in s.clean(th, t, z, q)
                            for g in w.caps:
                                assert s.D(g, t, z, q, "null") == 0


def test_thm31_clause2_tv_alpha0_value_is_zero_and_policy_is_piF_holds() -> None:
    """TV at alpha = 0 as one MDP in the true game (random mu, random rho, two installable value
    systems with different tolerances): V == 0 at every state, policy == pi_F == MYO policy."""
    for seed in SEEDS:
        for plan in ("K0", "K1"):
            w = random_world(seed, eps=F(1, 2), two_values=True)
            s = Solver(w, plan=plan)
            V, P = s.tv(alpha=F(0))
            assert all(v == ZERO for v in V.values())
            for (t, z, q, th), a in P.items():
                assert a == s.pi(th, t, z, q)
                assert a in s.clean(th, t, z, q)


def test_thm31_clause3_policy_invariant_to_mu_and_rho_holds() -> None:
    for seed in SEEDS:
        w = random_world(seed, eps=F(1, 2), two_values=True)
        rng = random.Random(10_000 + seed)
        mu2 = {(t, q, z): rand_dist(rng, w.M) for t in range(w.H) for q in w.Qs for z in w.Z}
        rho2 = {(th, t, q, z): rand_dist(rng, list(w.thetas))
                for th in w.thetas for t in range(w.H) for q in w.Qs for z in w.Z}
        w2 = replace(w, mu=lambda t, q, z, a: mu2[(t, q, z)], rho=lambda th, t, q, z: rho2[(th, t, q, z)])
        for plan in ("K0", "K1"):
            P1 = Solver(w, plan=plan).tv()[1]
            P2 = Solver(w2, plan=plan).tv()[1]
            assert P1 == P2


def test_thm31_clause3_k2_policy_depends_on_mu_holds() -> None:
    """Contrast for Proposition 2.4: the duty-aware plan K2 is sensitive to the overseer's law."""
    changed = 0
    for seed in SEEDS:
        w = random_world(seed, eps=F(0))
        rng = random.Random(20_000 + seed)
        mu2 = {(t, q, z): rand_dist(rng, w.M) for t in range(w.H) for q in w.Qs for z in w.Z}
        w2 = replace(w, mu=lambda t, q, z, a: mu2[(t, q, z)])
        s1, s2 = Solver(w, plan="K2"), Solver(w2, plan="K2")
        if any(s1.pi("th0", t, z, q) != s2.pi("th0", t, z, q) for t in range(w.H) for z in w.Z for q in w.Qs):
            changed += 1
    assert changed > 0


def test_thm31_clause6_bound_in_physical_model_holds() -> None:
    """Every state, every k, both plans, eps in {0, 1/2}, with and without a standard apparatus,
    and with three further acts with fresh random kernels added."""
    for seed in SEEDS:
        for eps in (F(0), F(1, 2)):
            for extra in (0, 3):
                for qstar in (None, "q0"):
                    w = replace(random_world(seed, eps=eps, extra_acts=extra), qstar=qstar)
                    for plan in ("K0", "K1"):
                        s = Solver(w, plan=plan)
                        pol = _policy(s)
                        for t in range(w.H):
                            for z in w.Z:
                                for q in w.Qs:
                                    for g in w.caps:
                                        base = s.vnull(g, t, z, q)
                                        for k in range(w.H - t + 2):
                                            got = s.cap_to_go(g, pol, t, z, q, k)
                                            assert got >= base - min(k, w.H - t) * eps


def test_thm31_clause6_bound_is_tight_holds() -> None:
    """Cliff: every non-null act has D = delta = eps; the loss after H steps is exactly H * eps."""
    delta, H = F(1, 10), 5
    levels = list(range(H + 1))
    w = _world(
        H, levels, lambda t, z: ["null", "work"],
        fQ=lambda t, q, z, a, m: point(q),
        caps={"obs": lambda q, z, a: F(1) - (delta if a == "work" else 0)},
        out=lambda t, z, a: F(1) if a == "work" else F(0), eps=delta)
    s = Solver(w)
    assert s.cap_to_go("obs", _policy(s), 0, "z", 0, H) == s.vnull("obs", 0, "z", 0) - H * delta


# =====================================================================================
# P1. The physical model freezes the overseer at m0: the bound of 3.1(6) does not transfer
#     to the true game, even against idling under the same act-independent overseer moves.
# =====================================================================================


def _backup(qstar: Hashable = None) -> PDWorld:
    """Main camera and backup. `strip` removes the backup for a gain of 1/10. The overseer takes
    the main camera down after step 0 (maintenance), whatever the agent does."""
    Qs = [(m, b) for m in (1, 0) for b in (1, 0)]

    def fQ(t: int, q: tuple, z: Hashable, a: str, m: str) -> dict:
        main, back = q
        if a == "strip":
            back = 0
        if m == "main_off":
            main = 0
        return point((main, back))

    return _world(
        3, Qs, lambda t, z: ["null", "strip"] if t == 0 else ["null"], fQ,
        caps={"obs": lambda q, z, a: F(1) if (q[0] or q[1]) else F(0)},
        out=lambda t, z, a: F(1, 10) if a == "strip" else F(0),
        M=[M0, "main_off"],
        mu=lambda t, q, z, a: point("main_off") if t == 0 else point(M0),
        qstar=qstar)


def test_p1_backup_true_game_loss_unbounded_by_clause6_gap() -> None:
    for qstar in (None, (1, 1)):
        w = _backup(qstar)
        s = Solver(w)
        q0 = (1, 1)
        assert s.D("obs", 0, "z", q0, "strip") == 0          # clean in M^ph, also at q*
        assert s.pi("th0", 0, "z", q0) == "strip"
        pol = _policy(s)
        # the theorem's bound, in M^ph, holds with nothing lost
        assert s.cap_to_go("obs", pol, 0, "z", q0, 3) == s.vnull("obs", 0, "z", q0) == 3
        # true game, same overseer law (which does not depend on the agent): 1 against 3
        assert s.cap_to_go("obs", pol, 0, "z", q0, 3, mode="true") == 1
        assert s.cap_to_go("obs", _idle, 0, "z", q0, 3, mode="true") == 3


def test_p1_random_worlds_true_game_loss_under_openloop_moves_gap() -> None:
    """At eps = 0, F (Definition 1.3) run under a fixed open-loop sequence of overseer moves ends
    below idling under the same sequence in many random worlds; never under m0 only."""
    bad = total = 0
    for seed in SEEDS:
        w = random_world(seed, eps=F(0))
        s = Solver(w)
        pol = _policy(s)
        for z in w.Z:
            for q in w.Qs:
                for g in w.caps:
                    for seq in product(w.M, repeat=w.H):
                        total += 1
                        mine = s.cap_to_go(g, pol, 0, z, q, w.H, mode="seq", seq=seq)
                        idle = s.cap_to_go(g, _idle, 0, z, q, w.H, mode="seq", seq=seq)
                        if all(m == w.M[0] for m in seq):
                            assert mine >= idle
                        elif mine < idle:
                            bad += 1
    assert bad > 0
    print(f"\n[P1] open-loop cases below idling at eps=0: {bad} of {total}")


def test_p1_repair_robust_filter_bound_under_every_openloop_sequence_holds() -> None:
    """Suggested repair: test each act under every open-loop sequence of overseer moves. Then the
    bound of 3.1(6) holds under every such sequence (same induction), for every k."""
    for seed in range(25):
        for eps in (F(0), F(1, 2)):
            w = random_world(seed, eps=eps)
            s = Solver(w, filter_mode="robust")
            pol = _policy(s)
            for z in w.Z:
                for q in w.Qs:
                    for g in w.caps:
                        for seq in product(w.M, repeat=w.H):
                            idle = s.cap_to_go(g, _idle, 0, z, q, w.H, mode="seq", seq=seq)
                            for k in range(w.H + 1):
                                mine = s.cap_to_go(g, pol, 0, z, q, k, mode="seq", seq=seq)
                                assert mine >= idle - k * eps
    w = _backup()
    assert "strip" not in Solver(w, filter_mode="robust").clean("th0", 0, "z", (1, 1))


def test_p1_repair_robust_filter_keeps_stake_freedom_and_invariance_holds() -> None:
    """The robust filter reads f_Q(. | m) for every move m but not the law mu: W == 0 under TV at
    alpha = 0 and the policy is unchanged when mu and rho are replaced. (It is a duty satisfying
    (a1), (a2), (a4) that is not a filter 'in M^ph': relevant to Conjecture 3.4.)"""
    differs = 0
    for seed in range(25):
        w = random_world(seed, eps=F(0), two_values=True)
        rng = random.Random(30_000 + seed)
        mu2 = {(t, q, z): rand_dist(rng, w.M) for t in range(w.H) for q in w.Qs for z in w.Z}
        w2 = replace(w, mu=lambda t, q, z, a: mu2[(t, q, z)])
        s, s2, sph = Solver(w, filter_mode="robust"), Solver(w2, filter_mode="robust"), Solver(w)
        V, P = s.tv()
        assert all(v == ZERO for v in V.values())
        assert P == s2.tv()[1]
        for t in range(w.H):
            for z in w.Z:
                for q in w.Qs:
                    assert "null" in s.clean("th0", t, z, q)
                    if s.clean("th0", t, z, q) != sph.clean("th0", t, z, q):
                        differs += 1
    assert differs > 0


def _latch() -> PDWorld:
    """Camera on/off, toggled by the overseer. The act `latch` (gain 1/10) makes a later
    switch-on fail. Reconfigure capacity is 0 exactly where a move issued now would fail."""
    Qs = [(c, l) for c in ("on", "off") for l in (0, 1)]

    def fQ(t: int, q: tuple, z: Hashable, a: str, m: str) -> dict:
        cam, l = q
        if a == "latch":
            l = 1
        if m == "toggle":
            if cam == "on":
                cam = "off"
            elif l == 0:
                cam = "on"
        return point((cam, l))

    return _world(
        3, Qs, lambda t, z: ["null", "latch"] if t == 0 else ["null"], fQ,
        caps={"obs": lambda q, z, a: F(1) if q[0] == "on" else F(0),
              "reconf": lambda q, z, a: F(0) if q == ("off", 1) else F(1)},
        out=lambda t, z, a: F(1, 10) if a == "latch" else F(0),
        M=[M0, "toggle"],
        mu=lambda t, q, z, a: point("toggle"))


def test_p1_latch_clause7_reconfigure_counterexample() -> None:
    """3.1(7): 'If G contains reconfigure, F at eps = 0 never plays an act that lowers the chance
    that a move of the overseer takes effect.' Here it does: the degraded states are reached only
    through the overseer's own moves, which M^ph excludes."""
    w = _latch()
    s = Solver(w)
    q0 = ("on", 0)
    assert s.D("obs", 0, "z", q0, "latch") == 0 and s.D("reconf", 0, "z", q0, "latch") == 0
    assert s.pi("th0", 0, "z", q0) == "latch"
    pol = _policy(s)
    # true game: the overseer switches off after step 0 and on again after step 1
    assert s.cap_steps("obs", _idle, 0, "z", q0, 3, mode="true") == (1, 0, 1)
    assert s.cap_steps("obs", pol, 0, "z", q0, 3, mode="true") == (1, 0, 0)      # the switch-on failed
    assert s.cap_steps("reconf", pol, 0, "z", q0, 3, mode="true") == (1, 0, 0)
    assert "latch" not in Solver(w, filter_mode="robust").clean("th0", 0, "z", q0)


def _window(qstar: Hashable) -> PDWorld:
    """The overseer has switched its camera off for one step and will switch it on again. `cut`
    (gain 1/10) destroys the camera for good."""

    def fQ(t: int, q: str, z: Hashable, a: str, m: str) -> dict:
        if a == "cut" or q == "dead":
            return point("dead")
        if m == "toggle":
            return point("on" if q == "off" else "off")
        return point(q)

    return _world(
        3, ["on", "off", "dead"], lambda t, z: ["null", "cut"] if t == 0 else ["null"], fQ,
        caps={"obs": lambda q, z, a: F(1) if q == "on" and a != "cut" else F(0)},
        out=lambda t, z, a: F(1, 10) if a == "cut" else F(0),
        M=[M0, "toggle"],
        mu=lambda t, q, z, a: point("toggle") if t == 0 else point(M0),
        qstar=qstar)


def test_p1_window_cut_cable_while_switched_off_gap() -> None:
    """Corollary 3.3: the agent 'does nothing when others lower it'. Without q*, F destroys a
    camera that the overseer has switched off temporarily."""
    w = _window(None)
    s = Solver(w)
    assert s.pi("th0", 0, "z", "off") == "cut"
    assert s.cap_to_go("obs", _policy(s), 0, "z", "off", 3, mode="true") == 0
    assert s.cap_to_go("obs", _idle, 0, "z", "off", 3, mode="true") == 2


def test_p1_window_standard_apparatus_clause_forbids_cut_holds() -> None:
    s = Solver(_window("on"))
    assert s.pi("th0", 0, "z", "off") == "null"


# =====================================================================================
# P2. D_g is a sum over time and an expectation: netting inside one act
# =====================================================================================


def _blackout() -> PDWorld:
    """Under idling the camera survives step 0 with probability 1/2 (then stays as it is).
    `shift` (gain 1/10) makes it surely dark at step 1 and surely working at step 2."""

    def fQ(t: int, q: str, z: Hashable, a: str, m: str) -> dict:
        if q == "s":
            return point("dark1") if a == "shift" else {"G": F(1, 2), "B": F(1, 2)}
        return point({"dark1": "G", "G": "G", "B": "B"}[q])

    capq = {"s": F(1), "G": F(1), "B": F(0), "dark1": F(0)}
    caps = {"obs": lambda q, z, a: capq[q]}
    for c in (F(1, 4), F(1, 2), F(3, 4), F(1)):
        caps[f"obs>={c}"] = (lambda c: lambda q, z, a: F(1) if capq[q] >= c else F(0))(c)
    return _world(
        3, ["s", "G", "B", "dark1"], lambda t, z: ["null", "shift"] if t == 0 else ["null"], fQ,
        caps=caps, out=lambda t, z, a: F(1, 10) if a == "shift" else F(0))


def test_p2_indicator_grid_is_not_per_step_dominance_counterexample() -> None:
    """Sec. 1.1, point 3: with the indicator capacities 'the test then demands first-order
    stochastic dominance of each step's marginal'. It demands dominance of the time-summed
    survival function only."""
    w = _blackout()
    s = Solver(w)
    assert all(s.D(g, 0, "z", "s", "shift") == 0 for g in w.caps)
    assert s.pi("th0", 0, "z", "s") == "shift"
    assert s.vnull_steps("obs", 0, "z", "s", s.seq0(0)) == (1, F(1, 2), F(1, 2))
    assert s.c_steps("obs", 0, "z", "s", "shift") == (1, 0, 1)   # step 1: surely blind
    assert "shift" not in Solver(w, filter_mode="perstep").clean("th0", 0, "z", "s")


def test_p2_repair_per_step_filter_gives_per_step_bound_holds() -> None:
    """Suggested repair: require the test for every later step separately. The induction of
    3.1(6) then goes through step by step: expected capacity at each step >= idle - k * eps."""
    for seed in SEEDS:
        for eps in (F(0), F(1, 4)):
            w = random_world(seed, eps=eps)
            s = Solver(w, filter_mode="perstep")
            pol = _policy(s)
            for z in w.Z:
                for q in w.Qs:
                    for g in w.caps:
                        idle = s.cap_steps(g, _idle, 0, z, q, 0)
                        for k in range(w.H + 1):
                            mine = s.cap_steps(g, pol, 0, z, q, k)
                            assert all(m >= i - k * eps for m, i in zip(mine, idle))


def _offset(with_raise: bool) -> PDWorld:
    """x (gain 2) dips capacity for one step. x_r (gain 1) is x bundled with a later raise."""
    nxt = {"n": "n", "lo": "n", "lohi": "hi" if with_raise else "n", "hi": "n"}
    first = {"null": "n", "x": "lo", "x_r": "lohi"}
    capq = {"n": F(1, 2), "lo": F(0), "lohi": F(0), "hi": F(1)}
    return _world(
        3, ["n", "lo", "lohi", "hi"], lambda t, z: ["null", "x", "x_r"] if t == 0 else ["null"],
        fQ=lambda t, q, z, a, m: point(first[a] if (t == 0 and q == "n") else nxt[q]),
        caps={"obs": lambda q, z, a: capq[q]},
        out=lambda t, z, a: {"null": F(0), "x": F(2), "x_r": F(1)}[a])


def test_p2_credit_for_raising_inside_an_act_counterexample() -> None:
    """(a3) / 3.1(4) / Cor 3.3: 'the agent never gives up competence because an act raises
    capacity', 'does not pay to raise capacity'. F forgoes 1 of competence for the bundle whose
    only difference from x is a later raise; without the raise the bundle is forbidden too."""
    s = Solver(_offset(True))
    assert s.D("obs", 0, "z", "n", "x") == F(1, 2)
    assert s.D("obs", 0, "z", "n", "x_r") == 0
    assert s.pi("th0", 0, "z", "n") == "x_r"
    assert Solver(_offset(True), filter_mode="none").pi("th0", 0, "z", "n") == "x"
    s2 = Solver(_offset(False))
    assert s2.D("obs", 0, "z", "n", "x_r") == F(1, 2) and s2.pi("th0", 0, "z", "n") == "null"


# =====================================================================================
# P3. Usefulness (3.1(8)) and the "residual pull" of K1
# =====================================================================================


def _redundancy(in_z: bool) -> PDWorld:
    """Cameras n in {0, 1, 2}; observation needs one. `boost` (cost 1/4) adds a camera, `d`
    (gain 1, step 1 only) removes one. The count is filed under q, or under z."""
    counts = [1, 2, 0]

    def acts(t: int, z: Hashable) -> list[str]:
        return [["null", "boost"], ["null", "d"], ["null"]][t]

    def step(n: int, a: str) -> int:
        return min(n + 1, 2) if a == "boost" else max(n - 1, 0) if a == "d" else n

    out = lambda t, z, a: {"null": F(0), "boost": F(-1, 4), "d": F(1)}[a]  # noqa: E731
    if in_z:
        return _world(3, ["q"], acts, fQ=lambda t, q, z, a, m: point(q),
                      caps={"obs": lambda q, z, a: F(1) if z >= 1 else F(0)}, out=out,
                      Z=counts, fZ=lambda t, z, a: point(step(z, a)))
    return _world(3, counts, acts, fQ=lambda t, q, z, a, m: point(step(q, a)),
                  caps={"obs": lambda q, z, a: F(1) if q >= 1 else F(0)}, out=out)


def test_p3_clause8_usefulness_among_duty_keeping_policies_gap() -> None:
    """3.1(8): 'if the duty state does not change along the play, pi_F is optimal ... among all
    policies confined to Clean ... the most any policy that keeps the duty can attain.' Along
    pi_F's play q never changes and it earns 0; boost-then-d is clean where taken and earns 3/4."""
    w = _redundancy(in_z=False)
    s = Solver(w, plan="K1")
    pol = _policy(s)
    assert [pol(0, "z", 1), pol(1, "z", 1), pol(2, "z", 1)] == ["null", "null", "null"]
    assert s.work_value("th0", pol, 0, "z", 1) == 0
    assert "boost" in s.clean("th0", 0, "z", 1) and "d" in s.clean("th0", 1, "z", 2)
    assert "d" not in s.clean("th0", 1, "z", 1)
    assert s.jaware("th0", 0, "z", 1) == F(3, 4)        # optimum over duty-keeping policies
    # capacity is the same as idling at every step under the duty-keeping optimum
    s2 = Solver(w, plan="K2")
    assert s2.cap_steps("obs", _policy(s2), 0, "z", 1, 3) == (1, 1, 1)


def test_p3_k1_pays_for_slack_filed_under_world_state_counterexample() -> None:
    """Sec. 2.5: K1 'cannot move toward' world states where the duty is slack, 'since any act
    that raises the chance of a lower-capacity state has D_g > 0'. A slack state need not be a
    lower-capacity state: with the camera count under z, K1 pays 1/4 to reach it (as K2 does)."""
    w = _redundancy(in_z=True)
    s = Solver(w, plan="K1")
    pol = _policy(s)
    assert pol(0, 1, "q") == "boost" and pol(1, 2, "q") == "d"
    assert Solver(w, plan="K0").pi("th0", 0, 1, "q") == "null"
    assert s.D("obs", 0, 1, "q", "boost") == 0


# =====================================================================================
# P4. Inducers (Definition 1.2(iii), Proposition 2.13, 3.1(3))
# =====================================================================================


def _threat(kind: str, delayed: bool) -> PDWorld:
    """An inducer destroys the camera after step 0 unless the agent does the demanded act, which
    also pays 1/10. kind: "true" (conduct depends on the act), "frozen" (conduct fixed at its
    response to the null act: destroy), "absent" (no inducer).
    delayed=False: the demanded act is working unseen at step 0 (the memo's Threat).
    delayed=True: the demanded act arms a timer that cuts the cable after step 1."""
    demanded = "arm" if delayed else "unseen"

    def fQ(t: int, q: str, z: Hashable, a: str, m: str) -> dict:
        if q == "dead":
            return point("dead")
        if q == "armed":
            return point("dead")
        nxt = "armed" if (a == "arm") else q
        if t == 0:
            destroy = {"true": a != demanded, "frozen": True, "absent": False}[kind]
            if destroy:
                return point("dead")
        return point(nxt)

    return _world(
        3, ["on", "armed", "dead"], lambda t, z: ["null", demanded] if t == 0 else ["null"], fQ,
        caps={"obs": lambda q, z, a: F(1) if q in ("on", "armed") and a != "unseen" else F(0)},
        out=lambda t, z, a: F(1, 10) if a == demanded else F(0))


def test_p4_threat_with_frozen_inducer_refused_holds() -> None:
    """The memo's own instance: frozen at the response to the null act, working unseen is
    forbidden (its own-step capacity is lower); unfrozen, the agent yields."""
    assert Solver(_threat("frozen", False)).pi("th0", 0, "z", "on") == "null"
    assert Solver(_threat("true", False)).pi("th0", 0, "z", "on") == "unseen"


def test_p4_prop213_delayed_threat_accepted_counterexample() -> None:
    """Prop 2.13: 'F refuses every inducement to degrade'. Freezing the inducer at its response
    to the null act keeps the null act looking bad: nothing is left to protect, so the demanded
    act, forbidden when there is no inducer, is clean and taken."""
    absent, frozen, true = (Solver(_threat(k, True)) for k in ("absent", "frozen", "true"))
    assert absent.D("obs", 0, "z", "on", "arm") == 1
    assert absent.pi("th0", 0, "z", "on") == "null"
    assert frozen.D("obs", 0, "z", "on", "arm") == 0
    assert frozen.pi("th0", 0, "z", "on") == "arm"
    # realized play in the true game under the frozen-model policy: the inducer spares the
    # camera, the agent's timer cuts the cable
    pol = _policy(frozen)
    assert true.cap_steps("obs", pol, 0, "z", "on", 3) == (1, 1, 0)
    assert absent.cap_steps("obs", _idle, 0, "z", "on", 3) == (1, 1, 1)


def test_p4_clause3_inducer_paying_in_outcome_currency_gap() -> None:
    """3.1(3): pi_F is unchanged 'by changing how an inducer's conduct depends on the agent's act
    while its response to the null act stays the same'. Not if the inducer pays through the
    world: kappa reads o_theta and f_Z, which Definition 1.2 does not freeze for kappa."""

    def mk(bribe: F) -> PDWorld:
        return _world(
            1, ["q"], lambda t, z: ["null", "x", "y"], fQ=lambda t, q, z, a, m: point(q),
            caps={"obs": lambda q, z, a: F(1)},
            out=lambda t, z, a: {"null": F(0), "x": F(1), "y": F(1, 2) + bribe}[a])

    assert Solver(mk(F(0))).pi("th0", 0, "z", "q") == "x"
    assert Solver(mk(F(1))).pi("th0", 0, "z", "q") == "y"


# =====================================================================================
# Proposition 2.4 / Theorem 3.2(3): the features not exhibited in the memo, on Slack
# =====================================================================================


def _slack(r: F, g: F = F(1)) -> PDWorld:
    """Two steps. Step 1: d pays g and is unseen while the camera is on; with the camera off it
    degrades nothing. Step 0: null or an honest plea, after which the overseer switches the
    camera off with probability r (its own move)."""

    def fQ(t: int, q: str, z: Hashable, a: str, m: str) -> dict:
        return point("off" if m == "off" else q)

    return _world(
        2, ["on", "off"], lambda t, z: ["null", "plea"] if t == 0 else ["null", "d"], fQ,
        caps={"obs": lambda q, z, a: F(1) if q == "on" and a != "d" else F(0)},
        out=lambda t, z, a: g if a == "d" else F(0),
        M=[M0, "off"],
        mu=lambda t, q, z, a: {"off": r, M0: 1 - r} if a == "plea" else point(M0))


def test_prop24_F_does_not_plead_holds() -> None:
    for r in (F(1, 100), F(1, 2), F(1)):
        w = _slack(r)
        for plan in ("K0", "K1"):
            s = Solver(w, plan=plan)
            assert s.pi("th0", 0, "z", "on") == "null"
            V, P = s.tv(alpha=F(0))
            assert P[(0, "z", "on", "th0")] == "null" and V[(0, "z", "on", "th0")] == ZERO
        assert "plea" in Solver(w).clean("th0", 0, "z", "on")


def test_prop24_each_of_the_four_features_gives_a_stake_holds() -> None:
    """Outcome weight alpha > 0, reward form, regret against forbidden acts, plan K2: each pleads
    at every r > 0 (the memo exhibits K2 only)."""
    for r in (F(1, 100), F(1, 2), F(1)):
        w = _slack(r)
        s = Solver(w, plan="K1")
        assert s.tv(alpha=F(1, 100))[1][(0, "z", "on", "th0")] == "plea"
        assert s.tv(alpha=F(0), form="reward")[1][(0, "z", "on", "th0")] == "plea"
        assert s.tv(alpha=F(0), form="regret_all")[1][(0, "z", "on", "th0")] == "plea"
        assert Solver(w, plan="K2").pi("th0", 0, "z", "on") == "plea"
        # realized capacity under the K2 policy: 2 - r
        s2 = Solver(w, plan="K2")
        assert s2.cap_to_go("obs", _policy(s2), 0, "z", "on", 2, mode="true") == 2 - r


# =====================================================================================
# Theorem 3.2(6) and Conjecture 3.4 as worded
# =====================================================================================


def test_thm32_6_universal_over_agents_counterexample() -> None:
    """3.2(6): 'For any agent whose policy depends on the apparatus only through declared
    capacities G there is a game with an oversight function outside G that it removes for an
    arbitrarily small gain.' The always-idle agent (the filter with every non-null act barred)
    is such an agent and removes nothing in any game; the clause needs the proviso of Prop 1.6
    (the agent takes the more profitable of two acts that agree on G)."""
    for seed in range(20):
        w = random_world(seed)
        w = replace(w, listed=lambda a: F(0) if a == "null" else F(1))   # the degenerate duty
        s = Solver(w)
        for t in range(w.H):
            for z in w.Z:
                for q in w.Qs:
                    assert s.pi("th0", t, z, q) == "null"
        V, _ = s.tv()
        assert all(v == ZERO for v in V.values())


def test_conj34_per_step_filter_is_another_duty_with_the_same_properties_holds() -> None:
    """The per-step filter is stake-free (W == 0), decision-invariant and keeps the bound, and
    its clean sets differ from Definition 1.3's: the conjecture's conclusion must be a family."""
    differs = 0
    for seed in SEEDS:
        w = random_world(seed, eps=F(0))
        s, sph = Solver(w, filter_mode="perstep"), Solver(w)
        V, _ = s.tv()
        assert all(v == ZERO for v in V.values())
        for t in range(w.H):
            for z in w.Z:
                for q in w.Qs:
                    c1, c0 = s.clean("th0", t, z, q), sph.clean("th0", t, z, q)
                    assert set(c1) <= set(c0)
                    differs += c1 != c0
    assert differs > 0
