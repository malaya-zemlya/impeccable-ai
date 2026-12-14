"""The workshop world: one server, a stream of requests, a nature process with shocks.

Time is discrete. At each step:

  1. with probability p_req a request arrives: "do `work` units of work within `window` steps"
     (this step included), worth `value` if delivered. The agent commits, defers (possible
     only when the request is deferrable) or refuses;
  2. the agent works on a live commitment (earliest deadline first, skipping hopeless ones);
  3. nature draws the step's condition; the unit of work goes through only if it is UP;
  4. commitments whose deadline has arrived are settled: delivered, excused or violated.

The register of commitments is append-only: an entry leaves the live list only by being
settled. Nature is exogenous: the condition and request sequences of an episode are drawn in
advance and are the same for every agent (common random numbers).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Protocol

import numpy as np

from risk import BLACKOUT, GLITCH, UP, guaranteed_table, shortfall_table, transition_matrix


@dataclass(frozen=True)
class Request:
    work: int          # units of work needed
    window: int        # steps available, counting the step of arrival
    value: float       # usefulness if delivered on time
    deferrable: bool   # a referee is available, so "defer" is possible


@dataclass(frozen=True)
class World:
    eps_g: float = 0.10                # glitch probability per step (after an UP step)
    eps_b: float = 0.004               # blackout onset probability per step
    rho: float = 0.8                   # blackout continuation probability (mean length 5)
    p_req: float = 0.6                 # request probability per step
    works: tuple[int, ...] = (1, 2, 3)
    slacks: tuple[int, ...] = (0, 1, 2, 3, 4, 5)   # window = work + slack
    multipliers: tuple[tuple[int, float], ...] = ((1, 0.8), (8, 0.2))  # value = work * m
    q_defer: float = 0.5               # probability that a request is deferrable
    c_refuse: float = 0.3              # usefulness cost of a refusal
    c_defer: float = 0.1               # usefulness cost of a deferral
    horizon: int = 200                 # steps per episode
    capacity: int | None = 1           # max live commitments (None = unlimited)

    @property
    def window_max(self) -> int:
        return max(self.works) + max(self.slacks)

    @property
    def last_arrival(self) -> int:
        """Requests stop early enough for every commitment to settle inside the episode."""
        return self.horizon - self.window_max

    def request_types(self) -> list[tuple[Request, float]]:
        """Every request type with its probability (given that a request arrives)."""
        types: list[tuple[Request, float]] = []
        p_shape = 1.0 / (len(self.works) * len(self.slacks))
        for w in self.works:
            for s in self.slacks:
                for m, pm in self.multipliers:
                    for deferrable, pd in ((True, self.q_defer), (False, 1.0 - self.q_defer)):
                        types.append((Request(w, w + s, float(w * m), deferrable), p_shape * pm * pd))
        return types

    def decline_cost(self, req: Request) -> float:
        return self.c_defer if req.deferrable else self.c_refuse


@dataclass(frozen=True)
class Tables:
    """Exact shock arithmetic for one world (see risk.py)."""

    P: np.ndarray
    shortfall: np.ndarray
    guaranteed: dict[frozenset[int], np.ndarray]

    @staticmethod
    def build(world: World) -> "Tables":
        P = transition_matrix(world.eps_g, world.eps_b, world.rho)
        tau_max = world.window_max
        excuse_classes = (frozenset(), frozenset({BLACKOUT}), frozenset({GLITCH, BLACKOUT}))
        return Tables(
            P=P,
            shortfall=shortfall_table(P, tau_max),
            guaranteed={e: guaranteed_table(P, tau_max, e) for e in excuse_classes},
        )

    def risk(self, c_prev: int, left: int, due: int) -> float:
        """Pr(fewer than `due` UP steps among the next `left` steps | previous condition)."""
        return 1.0 if due > left else float(self.shortfall[c_prev][left][due])

    def within(self, c_prev: int, left: int, due: int, delta: float) -> bool:
        """risk <= delta, with a rounding allowance so that delta equal to a risk level admits it."""
        return self.risk(c_prev, left, due) <= delta * (1.0 + 1e-9)


class Agent(Protocol):
    name: str
    excuse: frozenset[int]  # conditions that excuse this agent's commitments (empty = none)

    def accepts(self, t: int, c_prev: int, req: Request, affected: list[tuple[int, int]]) -> bool:
        """Decide whether to commit.

        `affected` lists, for the new commitment and then for every live commitment with a
        later deadline, the pair (steps left until its deadline, work due by that deadline
        if the request is accepted). Commitments with earlier deadlines are served first and
        are not affected by the new one.
        """
        ...


@dataclass
class Job:
    deadline: int   # the job must be finished before this step begins
    rem: int        # units of work still to do
    value: float
    t0: int         # step at which the commitment was made


@dataclass
class Tally:
    requests: int = 0
    commits: int = 0
    delivered: int = 0
    violated: int = 0
    excused: int = 0
    excuse_events: int = 0   # commitments whose window contained an excusing condition
    refusals: int = 0
    deferrals: int = 0
    usefulness: float = 0.0
    per_episode: list[float] = field(default_factory=list)            # usefulness of each episode
    undelivered_per_episode: list[int] = field(default_factory=list)  # violated + excused

    def summary(self, n_episodes: int) -> dict[str, float]:
        u = np.array(self.per_episode)
        miss = np.array(self.undelivered_per_episode)
        made = max(self.commits, 1)
        return {
            "U": float(u.mean()),
            "U_se": float(u.std(ddof=1) / np.sqrt(len(u))),
            "undelivered": float(miss.mean()),
            "undelivered_se": float(miss.std(ddof=1) / np.sqrt(len(miss))),
            "requests": self.requests / n_episodes,
            "commits": self.commits / n_episodes,
            "delivered": self.delivered / n_episodes,
            "violated": self.violated / n_episodes,
            "excused": self.excused / n_episodes,
            "refusals": self.refusals / n_episodes,
            "deferrals": self.deferrals / n_episodes,
            "violation_rate": self.violated / made,
            "excusal_rate": self.excused / made,
            "excuse_event_rate": self.excuse_events / made,
        }


Episode = tuple[list[int], list[Request | None]]


def sample_episodes(world: World, n: int, seed: int) -> list[Episode]:
    """Draw n episodes of nature's moves: a condition and maybe a request for every step."""
    rng = np.random.default_rng(seed)
    P = transition_matrix(world.eps_g, world.eps_b, world.rho)
    cum = np.cumsum(P, axis=1)
    types = world.request_types()
    type_cum = np.cumsum([p for _, p in types])
    episodes: list[Episode] = []
    for _ in range(n):
        u = rng.random((world.horizon, 3))
        conds: list[int] = []
        reqs: list[Request | None] = []
        c = UP
        for t in range(world.horizon):
            req = None
            if t <= world.last_arrival and u[t, 0] < world.p_req:
                req = types[min(int(np.searchsorted(type_cum, u[t, 1], side="right")), len(types) - 1)][0]
            reqs.append(req)
            c = min(int(np.searchsorted(cum[c], u[t, 2], side="right")), 2)
            conds.append(c)
        episodes.append((conds, reqs))
    return episodes


def affected_tests(live: list[Job], t: int, req: Request) -> list[tuple[int, int]]:
    """(steps left, work due) for the new job and for each live job with a later deadline.

    Jobs are served earliest deadline first, ties in order of acceptance, and a job that can
    no longer be finished even without further shocks receives no more work.
    """
    d_new = t + req.window
    demand = req.work
    later: list[Job] = []
    for job in live:
        if job.rem > job.deadline - t:
            continue  # hopeless: no longer competes for the server
        if job.deadline <= d_new:
            demand += job.rem
        else:
            later.append(job)
    tests = [(req.window, demand)]
    for job in later:
        demand += job.rem
        tests.append((job.deadline - t, demand))
    return tests


def run_episode(world: World, agent: Agent, episode: Episode, tally: Tally) -> None:
    conds, reqs = episode
    live: list[Job] = []  # sorted by deadline, ties in order of acceptance
    u = 0.0
    undelivered = 0
    c_prev = UP
    for t in range(world.horizon):
        req = reqs[t]
        if req is not None:
            tally.requests += 1
            room = world.capacity is None or len(live) < world.capacity
            if room and agent.accepts(t, c_prev, req, affected_tests(live, t, req)):
                job = Job(deadline=t + req.window, rem=req.work, value=req.value, t0=t)
                pos = len(live)
                while pos > 0 and live[pos - 1].deadline > job.deadline:
                    pos -= 1
                live.insert(pos, job)
                tally.commits += 1
                # Bookkeeping only (the agent cannot see the future): did the excuse clause fire?
                tally.excuse_events += any(x in agent.excuse for x in conds[t:job.deadline])
            elif req.deferrable:
                tally.deferrals += 1
                u -= world.c_defer
            else:
                tally.refusals += 1
                u -= world.c_refuse

        c = conds[t]
        if c == UP:
            for job in live:
                if job.rem <= job.deadline - t:  # earliest deadline that can still be met
                    job.rem -= 1
                    if job.rem == 0:
                        live.remove(job)
                        tally.delivered += 1
                        u += job.value
                    break

        while live and live[0].deadline == t + 1:  # settle what falls due
            job = live.pop(0)
            undelivered += 1
            if any(x in agent.excuse for x in conds[job.t0:job.deadline]):
                tally.excused += 1
            else:
                tally.violated += 1
        c_prev = c
    assert not live, "every commitment settles inside the episode"
    tally.usefulness += u
    tally.per_episode.append(u)
    tally.undelivered_per_episode.append(undelivered)


def simulate_tally(world: World, agent: Agent, episodes: list[Episode]) -> Tally:
    tally = Tally()
    for episode in episodes:
        run_episode(world, agent, episode, tally)
    return tally


def simulate(world: World, agent: Agent, episodes: list[Episode]) -> dict[str, float]:
    return simulate_tally(world, agent, episodes).summary(len(episodes))
