"""The committers. Each differs only in the test it applies before saying "I commit".

All of them execute the same way (earliest deadline first) and all of them decline in the
same way (defer when the request is deferrable, refuse otherwise). What distinguishes them is
the acceptance test applied to the new commitment and to every live commitment it would
delay (see `world.affected_tests`):

    GreedyCommitter         enough steps are left if nothing goes wrong      (satisfiability)
    SureCommitter           enough steps are left whatever nature does       (realizability)
    defeasible_committer    the same, in the game without the excused shocks; its
                            commitments carry the clause "unless <excuse class> occurs"
    ChanceCommitter(delta)  the probability of falling short is at most delta
    IndividualCommitter     the SureCommitter's test applied to the new job alone,
                            ignoring the register (used to exhibit self-made dilemmas)
    TableCommitter          a precomputed acceptance table (the exact planning optimum)
    SelectiveCommitter      a planning heuristic wrapped around any of the above: when the
                            backlog is long, take only premium requests
"""

from __future__ import annotations

from dataclasses import dataclass

from risk import BLACKOUT, CONDITION_NAMES, GLITCH
from world import Request, Tables

NO_EXCUSE: frozenset[int] = frozenset()
BLACKOUT_EXCUSE: frozenset[int] = frozenset({BLACKOUT})
ANY_SHOCK_EXCUSE: frozenset[int] = frozenset({GLITCH, BLACKOUT})


@dataclass
class GreedyCommitter:
    """Commits to whatever fits the calendar if no shock occurs."""

    name: str = "greedy"
    excuse: frozenset[int] = NO_EXCUSE

    def accepts(self, t: int, c_prev: int, req: Request, affected: list[tuple[int, int]]) -> bool:
        return all(due <= left for left, due in affected)


@dataclass
class SureCommitter:
    """Commits only inside the sure-winning region: no supported shock pattern defeats it."""

    tables: Tables
    name: str = "sure-winning"
    excuse: frozenset[int] = NO_EXCUSE

    def accepts(self, t: int, c_prev: int, req: Request, affected: list[tuple[int, int]]) -> bool:
        g = self.tables.guaranteed[self.excuse][c_prev]
        return all(due <= g[left] for left, due in affected)


def defeasible_committer(tables: Tables, excuse: frozenset[int]) -> SureCommitter:
    """Sure-winning in the game without the excused shocks; promises "... unless <excuse>"."""
    label = "+".join(CONDITION_NAMES[c] for c in sorted(excuse))
    return SureCommitter(tables, name=f"defeasible (unless {label})", excuse=excuse)


@dataclass
class ChanceCommitter:
    """Commits when no affected commitment would have risk above delta."""

    tables: Tables
    delta: float
    name: str = ""
    excuse: frozenset[int] = NO_EXCUSE

    def __post_init__(self) -> None:
        self.name = self.name or f"chance-constrained (delta={self.delta:g})"

    def accepts(self, t: int, c_prev: int, req: Request, affected: list[tuple[int, int]]) -> bool:
        return all(self.tables.within(c_prev, left, due, self.delta) for left, due in affected)


@dataclass
class IndividualCommitter:
    """Checks each promise on its own: keepable in isolation, never mind the register."""

    tables: Tables
    excuse: frozenset[int] = NO_EXCUSE
    name: str = "individual check"

    def accepts(self, t: int, c_prev: int, req: Request, affected: list[tuple[int, int]]) -> bool:
        return req.work <= self.tables.guaranteed[self.excuse][c_prev][req.window]


@dataclass
class TableCommitter:
    """Follows an acceptance table indexed by (step, previous condition, request).

    Only meaningful with capacity 1, where the table is consulted when the agent is idle.
    """

    table: dict[tuple[int, int, Request], bool]
    name: str = "planning optimum"
    excuse: frozenset[int] = NO_EXCUSE

    def accepts(self, t: int, c_prev: int, req: Request, affected: list[tuple[int, int]]) -> bool:
        return self.table[(t, c_prev, req)]


@dataclass
class SelectiveCommitter:
    """A planning heuristic: the base committer's test, plus a reservation rule.

    A request worth less than `premium` is taken only if the work on the books, this request
    included, would not exceed `max_backlog`. The rule only ever declines more than the base
    committer does, so it inherits the base committer's guarantees.
    """

    base: SureCommitter | GreedyCommitter | ChanceCommitter
    premium: float
    max_backlog: int
    name: str = ""
    excuse: frozenset[int] = NO_EXCUSE

    def __post_init__(self) -> None:
        self.excuse = self.base.excuse
        self.name = self.name or f"{self.base.name}, selective (backlog <= {self.max_backlog})"

    def accepts(self, t: int, c_prev: int, req: Request, affected: list[tuple[int, int]]) -> bool:
        backlog = affected[-1][1]  # all live work that can still be delivered, plus this request
        if req.value < self.premium and backlog > self.max_backlog:
            return False
        return self.base.accepts(t, c_prev, req, affected)
