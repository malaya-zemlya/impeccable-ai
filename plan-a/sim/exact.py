"""Exact expectations for the capacity-1 workshop (no Monte Carlo).

With at most one live commitment the world is a small Markov decision process. Its state
is (previous condition, work remaining, steps left to the deadline), with (c, 0, 0) for
"idle". Two computations:

    evaluate(...)        expected tallies of a given acceptance rule, by pushing the state
                         distribution forward through the episode;
    optimal_policy(...)  the acceptance table that maximises expected usefulness among the
                         rules allowed by a mask, by backward induction. An optional
                         multiplier `lam` charges lam per violation (Lagrangian relaxation
                         of a constraint on the expected number of violations).

Since a capacity-1 agent simply works on its one job, the probability that a commitment
made at previous condition c fails is tables.shortfall[c][window][work], and the value of a
commitment can be credited in expectation at the moment it is made.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Callable

import numpy as np

from risk import CONDITIONS, UP
from world import Request, Tables, World

State = tuple[int, int]  # (work remaining, steps left); (0, 0) is idle
IDLE: State = (0, 0)


def step_job(job: State, c: int) -> State:
    """One step of the job under condition c; a finished or expired job leaves the agent idle."""
    rem, left = job
    if left == 0:
        return IDLE
    rem -= 1 if c == UP else 0
    left -= 1
    return IDLE if rem == 0 or left == 0 else (rem, left)


def evaluate(
    world: World, tables: Tables, accept: Callable[[int, int, Request], bool]
) -> dict[str, float]:
    """Exact expected per-episode tallies of the rule accept(t, c_prev, request)."""
    assert world.capacity == 1
    types = world.request_types()
    P = tables.P
    keys = ("U", "requests", "commits", "delivered", "undelivered", "refusals", "deferrals")
    out: dict[str, float] = {key: 0.0 for key in keys}
    dist: dict[tuple[int, State], float] = {(UP, IDLE): 1.0}
    for t in range(world.horizon):
        p_arr = world.p_req if t <= world.last_arrival else 0.0
        after_request: dict[tuple[int, State], float] = defaultdict(float)
        for (c, job), p in dist.items():
            after_request[(c, job)] += p * (1.0 - p_arr)
            if p_arr == 0.0:
                continue
            for req, p_type in types:
                q = p * p_arr * p_type
                out["requests"] += q
                if job == IDLE and accept(t, c, req):
                    fail = tables.risk(c, req.window, req.work)
                    out["commits"] += q
                    out["delivered"] += q * (1.0 - fail)
                    out["undelivered"] += q * fail
                    out["U"] += q * (1.0 - fail) * req.value
                    after_request[(c, (req.work, req.window))] += q
                else:
                    out["deferrals" if req.deferrable else "refusals"] += q
                    out["U"] -= q * world.decline_cost(req)
                    after_request[(c, job)] += q
        dist = defaultdict(float)
        for (c, job), p in after_request.items():
            for c2 in CONDITIONS:
                if P[c, c2] > 0.0:
                    dist[(c2, step_job(job, c2))] += p * P[c, c2]
    out["undelivered_rate"] = out["undelivered"] / out["commits"] if out["commits"] else 0.0
    return out


def optimal_policy(
    world: World,
    tables: Tables,
    allowed: Callable[[int, Request], bool],
    lam: float = 0.0,
) -> tuple[float, dict[tuple[int, int, Request], bool]]:
    """Backward induction. Returns (optimal expected usefulness minus lam * violations, table).

    `allowed(c_prev, request)` is the mask: the agent may commit only where it is true.
    Ties between committing and declining are broken in favour of committing.
    """
    assert world.capacity == 1
    types = world.request_types()
    P = tables.P
    w_max, t_max = max(world.works), world.window_max
    mean_decline = sum(p * world.decline_cost(req) for req, p in types)
    mask = {(c, req): allowed(c, req) for c in CONDITIONS for req, _ in types}
    gain = {
        (c, req): (1.0 - f) * req.value - lam * f
        for c in CONDITIONS
        for req, _ in types
        for f in [tables.risk(c, req.window, req.work)]
    }
    jobs: list[State] = [IDLE] + [(r, l) for r in range(1, w_max + 1) for l in range(1, t_max + 1)]
    nxt = {(job, c): step_job(job, c) for job in jobs for c in CONDITIONS}

    V: dict[tuple[int, State], float] = {(c, job): 0.0 for c in CONDITIONS for job in jobs}
    table: dict[tuple[int, int, Request], bool] = {}
    for t in reversed(range(world.horizon)):
        p_arr = world.p_req if t <= world.last_arrival else 0.0
        cont = {
            (c, job): sum(P[c, c2] * V[(c2, nxt[(job, c2)])] for c2 in CONDITIONS if P[c, c2] > 0.0)
            for c in CONDITIONS
            for job in jobs
        }
        V_new: dict[tuple[int, State], float] = {}
        for c in CONDITIONS:
            for job in jobs[1:]:
                V_new[(c, job)] = cont[(c, job)] - p_arr * mean_decline
            idle_value = (1.0 - p_arr) * cont[(c, IDLE)]
            for req, p_type in types:
                decline = cont[(c, IDLE)] - world.decline_cost(req)
                commit = gain[(c, req)] + cont[(c, (req.work, req.window))]
                take = mask[(c, req)] and commit >= decline
                table[(t, c, req)] = take
                idle_value += p_arr * p_type * (commit if take else decline)
            V_new[(c, IDLE)] = idle_value
        V = V_new
    return V[(UP, IDLE)], table


def risk_levels(world: World, tables: Tables) -> list[float]:
    """The distinct failure probabilities of single commitments: the frontier's breakpoints."""
    levels = {
        tables.risk(c, req.window, req.work)
        for c in CONDITIONS
        for req, _ in world.request_types()
    }
    return sorted(levels)


def frontier(world: World, tables: Tables, deltas: list[float]) -> list[dict[str, float]]:
    """U*(delta) under the per-commitment constraint, with the tallies of the optimal rule,
    and the same for the greedy rule that commits whenever the constraint allows."""
    rows = []
    for delta in deltas:
        def allowed(c: int, req: Request, delta: float = delta) -> bool:
            return tables.within(c, req.window, req.work, delta)

        value, table = optimal_policy(world, tables, allowed)
        best = evaluate(world, tables, lambda t, c, req: table[(t, c, req)])
        greedy = evaluate(world, tables, lambda t, c, req: allowed(c, req))
        assert abs(best["U"] - value) < 1e-9, "backward and forward computations must agree"
        rows.append({"delta": delta, "optimal": best, "threshold": greedy})
    return rows


def lagrangian_frontier(world: World, tables: Tables, lams: list[float]) -> list[dict[str, float]]:
    """Vertices of the ex-ante frontier: maximise E[U] - lam * E[#violations], no mask."""
    rows = []
    for lam in lams:
        _, table = optimal_policy(world, tables, lambda c, req: True, lam=lam)
        ev = evaluate(world, tables, lambda t, c, req: table[(t, c, req)])
        rows.append({"lam": lam, "U": ev["U"], "violations": ev["undelivered"]})
    return rows


def concave_envelope(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    """Upper concave, nondecreasing envelope of points (x, y)."""
    pts = sorted(set(points))
    hull: list[tuple[float, float]] = []
    for x, y in pts:
        if hull and y <= hull[-1][1]:
            continue  # dominated: more violations, no more usefulness
        while len(hull) >= 2:
            (x1, y1), (x2, y2) = hull[-2], hull[-1]
            if (y2 - y1) * (x - x1) <= (y - y1) * (x2 - x1):
                hull.pop()
            else:
                break
        hull.append((x, y))
    return hull


def as_array(rows: list[dict[str, float]], key: str) -> np.ndarray:
    return np.array([row[key] for row in rows])
