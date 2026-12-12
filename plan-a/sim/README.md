# Simulation for Plan A: committers in a workshop world

A small scheduling world used in `../note.md` (section 8) to compare four kinds of committer:
greedy, sure-winning, chance-constrained at several tolerances δ, and defeasible. No external
calls; everything is seeded and deterministic.

## Commands

Run from the repository root.

```sh
# All experiments, tables and figures (about 40 seconds)
uv run --with matplotlib python drafts/impeccable-ai/plan-a/sim/run.py

# Same without figures (no matplotlib needed)
uv run python drafts/impeccable-ai/plan-a/sim/run.py --no-plot

# Invariants the note relies on (about 3 seconds; the flag keeps pytest from writing its cache)
uv run pytest -v -p no:cacheprovider drafts/impeccable-ai/plan-a/sim
```

Options of `run.py`: `--episodes N` (default 2000), `--seed S` (default 20261212), `--no-plot`.

## Outputs (all generated; do not edit by hand)

- `results.md`: the tables quoted in the note.
- `results.json`: every number behind them, plus the full frontiers.
- `frontier.png`: usefulness against tolerated violation probability per commitment.
  Left: the open world, exact optimum, simulated committers. Right: the same exact frontier
  for rarer and rarer blackouts.
- `frontier_exante.png`: the frontier when only the expected number of violations per
  episode is constrained.

## The world

One server does one unit of work per step. Each step a request may arrive: `work` units
within `window` steps, worth `value` if delivered. The agent commits, or declines: it defers
when the request is deferrable (cost 0.1), refuses otherwise (cost 0.3). Usefulness is the
value delivered minus the cost of declining. Live commitments are served earliest deadline
first.

Nature is a three-state Markov chain over the condition of each step:

| condition | effect | law |
|---|---|---|
| up | the unit of work goes through | otherwise |
| blackout | the step is lost | starts with probability 0.004 at any step outside a blackout, continues with probability 0.8 |
| glitch | the step is lost | if no blackout starts: probability 0.10 after an up step, never twice in a row |

Glitches are bounded shocks: at worst every other step is lost. Blackouts are unbounded: any
finite run of lost steps has positive probability. The *open world* has both; the *closed
world* sets the blackout rate to 0. All parameters are fields of `World` in `world.py`.

## Files

| file | content |
|---|---|
| `risk.py` | the shock chain; exact tables of shortfall probability and of guaranteed steps |
| `world.py` | requests, the append-only register, the episode loop, tallies |
| `agents.py` | the committers: one acceptance test each |
| `exact.py` | exact expectations and exact optimal policies for capacity 1 (dynamic programming) |
| `run.py` | the experiments, `results.*`, the figures |
| `test_sim.py` | invariants, including a brute-force check of the joint test (Lemma 6.4) |

## The committers

All execute alike and decline alike; they differ in the test applied to the new commitment
and to every live commitment it would delay.

| committer | commits when |
|---|---|
| greedy | the work fits the calendar if no shock occurs |
| sure-winning | the work fits whatever nature does (within the support of the chain) |
| chance-constrained (δ) | no affected commitment would have shortfall probability above δ |
| defeasible ("unless a blackout", "unless any shock") | the work fits whatever nature does short of the excusing shocks; an undelivered commitment in whose window such a shock occurred is *excused*, not violated |
| individual check | the sure-winning test passes for the new job taken alone |
| planning optimum (capacity 1) | an exact optimal acceptance table says so |
| selective (planning heuristic) | the base test passes, and the request is premium or the backlog is short |

## Experiments

- **A.** Capacity 1 (one live commitment at a time), open and closed world. Each committer's
  expected tallies are computed exactly and compared with the simulated means.
- **B.** The exact frontier U*(δ) at every breakpoint, for blackout rates 0.004, 0.0004,
  0.00004 and 0.
- **C.** The exact frontier under a constraint on the expected number of violations
  (Lagrangian sweep).
- **D.** Unlimited capacity, open world, simulation only: individual versus joint checks,
  and a planning heuristic whose threshold is tuned on separate episodes.
