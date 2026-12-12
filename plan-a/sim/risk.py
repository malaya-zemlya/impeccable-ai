"""Exact shock arithmetic for the workshop world.

Nature is a three-state Markov chain over the *condition* of the workshop at each step:

    UP        the agent's unit of work goes through
    GLITCH    a one-step stall; never two in a row (minor, bounded shock)
    BLACKOUT  a stall of unbounded (geometric) length (the force-majeure class)

Two tables are derived from the chain, both indexed by the previous step's condition:

    shortfall[c][tau][need]   Pr(fewer than `need` UP steps among the next `tau` steps)
    guaranteed[c][tau]        the least number of UP steps among the next `tau` steps over
                              every path of positive probability that avoids an excuse class

The first is what a chance-constrained committer consults; the second is what a sure-winning
committer consults (empty excuse class) or a defeasible committer (non-empty excuse class).
"""

from __future__ import annotations

import numpy as np

UP, GLITCH, BLACKOUT = 0, 1, 2
CONDITIONS: tuple[int, ...] = (UP, GLITCH, BLACKOUT)
CONDITION_NAMES: dict[int, str] = {UP: "up", GLITCH: "glitch", BLACKOUT: "blackout"}


def transition_matrix(eps_g: float, eps_b: float, rho: float) -> np.ndarray:
    """P[c_prev][c]: the law of this step's condition given the previous one.

    Outside a blackout, an independent coin of bias eps_b first decides whether a blackout
    starts; if it does not, the step follows the glitch-only chain. So the world with
    eps_b = 0 is exactly the open world conditioned on no blackout (Theorem 5.5 of the note).
    """
    calm = 1.0 - eps_b
    return np.array(
        [
            [calm * (1.0 - eps_g), calm * eps_g, eps_b],  # after UP
            [calm, 0.0, eps_b],                           # after GLITCH: no second glitch in a row
            [1.0 - rho, 0.0, rho],                        # after BLACKOUT: it continues or ends
        ]
    )


def shortfall_table(P: np.ndarray, tau_max: int) -> np.ndarray:
    """shortfall[c][tau][need] = Pr(#UP steps in the next tau steps < need | previous condition c).

    `need` ranges over 0..tau_max+1, so that shortfall[c][tau][need] = 1 whenever need > tau.
    """
    # count[tau][c] is the distribution of the number of UP steps in the next tau steps.
    count = np.zeros((tau_max + 1, 3, tau_max + 1))
    count[0, :, 0] = 1.0
    for tau in range(1, tau_max + 1):
        for c in CONDITIONS:
            for c2 in CONDITIONS:
                if P[c, c2] == 0.0:
                    continue
                if c2 == UP:
                    count[tau, c, 1:] += P[c, c2] * count[tau - 1, c2, :-1]
                else:
                    count[tau, c, :] += P[c, c2] * count[tau - 1, c2, :]
    shortfall = np.zeros((3, tau_max + 1, tau_max + 2))
    for c in CONDITIONS:
        for tau in range(tau_max + 1):
            cdf = np.cumsum(count[tau, c])
            shortfall[c, tau, 1:] = cdf  # Pr(#UP <= need-1)
    # Clean floating-point dust so that "risk exactly zero" is a meaningful test.
    shortfall[shortfall < 1e-15] = 0.0
    return shortfall


def guaranteed_table(P: np.ndarray, tau_max: int, excuse: frozenset[int] = frozenset()) -> np.ndarray:
    """guaranteed[c][tau] = min #UP steps in the next tau steps over supported, excuse-free paths.

    This is the value of the game in which nature may play any condition of positive
    probability that is not in `excuse`. With an empty excuse class it is the sure-winning
    arithmetic of the full game; with excuse = {BLACKOUT} it is that of the game restricted
    to glitches (the restriction theorem of the note).
    """
    g = np.zeros((3, tau_max + 1), dtype=int)
    for tau in range(1, tau_max + 1):
        for c in CONDITIONS:
            options = [
                (1 if c2 == UP else 0) + g[c2, tau - 1]
                for c2 in CONDITIONS
                if P[c, c2] > 0.0 and c2 not in excuse
            ]
            # If every supported move is an excusing one, nothing can go unexcused.
            g[c, tau] = min(options) if options else tau
    return g
