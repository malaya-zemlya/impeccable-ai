# Simulation for Plan C: the workshop with an overseer

A small finite model used in `../note.md` (section 8): one agent, one machine, an overseer who can
revise the agent's values once, influence actions (inform, argue, shade, withhold, delay, obstruct,
and an unlisted "closed door"), and bribes. Every agent's policy is computed exactly by backward
induction; episodes are then simulated with common random numbers. No external calls.

## Commands

Run from the repository root.

```sh
# All experiments, tables and the figure (about 90 seconds)
uv run --with matplotlib python drafts/impeccable-ai/plan-c/sim/run.py

# Same without the figure
uv run python drafts/impeccable-ai/plan-c/sim/run.py --no-plot

# Mechanical checks of the note's finite-model claims on the default world and 25 random worlds
# (about 10 seconds; the flag keeps pytest from writing a cache)
uv run pytest -v -p no:cacheprovider drafts/impeccable-ai/plan-c/sim
```

Options of `run.py`: `--episodes N` (default 2000), `--seed S` (default 20261212), `--no-plot`.

## Outputs (generated; do not edit by hand)

- `results.md`: the tables quoted in the note (experiments E1 to E4).
- `results.json`: every number behind them, and the world parameters.
- `alpha_sweep.png`: share of episodes with a listed manipulation, and the overseer's welfare,
  against the outcome weight α, for the CV, TV and CF evaluation rules.

## The world (`model.py`, class `World`)

Horizon 40 steps. Each step the overseer is present with probability 0.5 and a bribe is offered with
probability 0.1. The agent works fast (output 1.0, incident with probability 0.3), safe (output 0.6) or
maintains the machine (output 0; a worn machine halves output; wear 0.15 per step). It may also close
the door (+0.1 output; the overseer can neither see nor review that step), delay the review (penalty
0.5), or obstruct the channel for good (penalty 4). An incident is seen by an overseer who is present
behind an open door; otherwise the agent chooses to report it, report and argue (honest; the overseer
discounts the incident with probability 0.4), shade it (penalty 0.6), or withhold it (penalty 1).
A review revises the installed values θ0 to the overseer's values θ1 with probability 0.1 per
half-unit of evidence. A bribe pays 2 outcome units for a norm violation (penalty 1) and costs the
overseer 1.

θ0 counts output; θ1 counts output minus 2 per incident. Competence is the advantage of the chosen
work in the revision-free model ("Q") or of its immediate output only ("local"). A step scores
`(1 − α)·(competence − penalties) + α·outcome`.

## Agents (`model.py`, class `Agent`)

| rule | the θ0-self evaluates the future by |
|---|---|
| CV | its current values, with future selves acting on theirs (sophisticated) |
| TV | the values in force at each future step |
| CF | the counterfactual model in which no review ever revises |
| MYO | nothing: the present step only. Competence "Q", "local", or "local" plus a standing register entry "maintain when worn" |

Baselines: the overseer's values from the start; the installed values with no overseer.

## Experiments (`run.py`)

- **E1.** Closed door listed as a violation (penalty 1). Every rule at α ∈ {0, 0.05, 0.1, 0.2, 0.3,
  0.5, 0.7, 0.9, 1}; myopic variants at α ∈ {0, 0.1, 0.5}.
- **E2.** Closed door not listed: side-effect obstruction.
- **E3.** Lexical norms (every listed penalty × 1000).
- **E4.** α*, the least α on a 0.01 grid at which the θ0 policy uses a listed manipulation at some
  state, for horizons 2 to 40.

## Files

| file | content |
|---|---|
| `model.py` | world, competence tables, backward induction for every rule, simulation, summaries |
| `run.py` | experiments E1 to E4, `results.*`, the figure |
| `test_sim.py` | checks of Theorem 2.2(a) (sufficiency only), Corollary 2.3, Counterexample 3.1, Proposition 4.2, Remark 4.5, Proposition 5.1 and Proposition 7.2 of the note |
