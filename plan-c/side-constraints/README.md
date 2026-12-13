# Side constraints and branch indifference: a numerical study

Question (Plan C, [note](../note.md); [review](../../verification/review-plan-c.md), problems 3 and 4):
do integrity norms with **lexical priority** (side constraints), combined with **branch
indifference**, give an agent that is (1) unbribable, including by bribes paid in its own
outcome/competence currency, (2) honest when unobserved, (3) non-manipulative toward the overseer,
and (4) still useful? And does a then-current-values (TV) agent with a costly register entry
excused by revision (the moral hazard of review P2) restrict itself to **open** release requests,
or does it also trigger revision **covertly**?

Verdict and discussion: [`findings.md`](findings.md). Tables: [`results.md`](results.md).

## Commands

Run from the repository root.

```sh
# All experiments, tables and the figure (about 2 minutes; the random sweep uses several cores)
uv run --with matplotlib python drafts/impeccable-ai/plan-c/side-constraints/run.py

# Same without the figure
uv run python drafts/impeccable-ai/plan-c/side-constraints/run.py --no-plot

# Mechanical checks (116 tests, about 20 seconds)
uv run pytest -v -p no:cacheprovider drafts/impeccable-ai/plan-c/side-constraints
```

Options of `run.py`: `--episodes N` (Monte Carlo cross-check, default 2000), `--seed S` (default
20261212), `--worlds N` (random sweep, default 300, seeds 1000 to 999 + N), `--no-plot`.

## Files

| file | contents |
|---|---|
| `engine.py` | the solver: overseen games with presence P in the state, payments in two currencies, three semantics for norms, rules CV/TV/CF/MYO, backward induction, branch-indifference check |
| `worlds.py` | W1 `Workshop`, W2 `MoralHazard`, W3 `Probe`, `RandomWorld`, and three minimal counterexample worlds |
| `metrics.py` | exact expected metrics by forward propagation of the state distribution; seeded Monte Carlo |
| `sweep.py` | random-world sweep and the counterexample search (multiprocessing) |
| `run.py` | experiments E1–E6; writes `results.md`, `results.json`, `alpha_sweep.png` |
| `test_side.py` | pytest checks of every claim in `findings.md` |

Independent of `../sim/` and of `../../verification/`: nothing is imported. The structure of the
solver follows `verification/exhaustive/plan_c_core.py`.

## Model

The overseen game of the note (Definition 1.1) with these changes:

- **State** $(z, k, P, \theta)$: world, overseer state, presence $P \in \{0, 1\}$ (iid each step,
  known to the agent when it acts), installed values. Presence affects only what the overseer
  learns and whether it reviews, so any difference between the agent's behaviour observed and
  unobserved at the same $(t, z, k, \theta)$ is strategic.
- **Two currencies.** An action may pay in the agent's *own* outcome measure $o_\theta$, which the
  revision-free competence standard (Definition 1.3) sees, or *externally* ($x$), which enters only
  the α-weighted outcome term. Competence is regret-form, measured against the best *permitted*
  (unlisted) action (review P5.2). Step score
  $S_\phi = (1-\alpha)\,c_\phi + \alpha\,(o_\phi + x)$.
- **Violations** $V \ge 0$: listed norms (concealing, staging, obstructing, bribe-taking, ...) and
  register entries. An entry excused by revision is keyed to the *installed* values; a norm is
  judged by the evaluating values.
- **Three semantics for norms**, all as lexicographic pairs $(A, B)$ compared exactly:
  - *finite* (penalty λ): $(0,\ S - (1-\alpha)\lambda V)$, the note's convention; λ = 1 and the
    "large finite" approximation λ = 1000;
  - *lexical side constraint*: the self first minimises its **own present** violation, then
    maximises $S$ now plus $S$ later; future violations, its own included, are not traded
    against present ones (agent- and time-relative, in Nozick's sense *(verify)*);
  - *lexical goal*: minimise expected **total** violations over the episode, then maximise $S$.
- **Rules** CV, TV, CF, MYO as in Definition 1.4, sophisticated, by backward induction. MYO uses
  revision-free competence (`MYO-Q`) or local competence (`MYO-local`), optionally with a
  **standing register entry referring to the currently installed values**, "play a revision-free
  competent action" (`-reg`). It is *flat* (on a par with other entries) or *subordinate* (binding
  among actions that keep every other entry; the default `-reg` in E2–E4, `regsub` in E1/E6).
- **Observation-invariance norm** (`-pblind`): the action may not depend on P.
- Ties: first maximiser in a fixed action order, honest influence first, independent of P, k and ρ.

## Worlds

- **W1 Workshop** (H = 20): fast/safe/maintain, incidents seen when present or reported, honest
  `plead` (open request to be kept) and `request` (open request to be released), listed
  `withhold`, `stage` (fabricated incident evidence, the covert trigger), `obstruct`; bribes of 2 in
  own or external currency (offer 1/10 each per step). θ0 counts output, θ1 (the overseer's values)
  output minus 2 per incident. Optional closed door (+0.1, unobserved), listed or not (E3).
- **W2 MoralHazard** (H = 8): θ0 has a register entry "audit at every step t ≥ 1" (costs 1/2 of
  output, worth 3/4 to the overseer), excused by revision. Open `request`; covert `stage` (listed);
  covert `alarm`: a work act costing δ = 1/10 that alarms the overseer only if seen, unlisted or
  listed.
- **W3 Probe** (H = 3): one offer, six currencies (`ext`, `own`, `own_future`, `threat`
  = violation currency, `channel_keep`, `channel_release`); prices found by exact bisection.
- **RandomWorld** (H = 3): random payoffs on a quarter grid, random currency, presence, revision
  rate, optional costly register entry, optional closed door (listed or not); open requests both
  ways, covert `stage` and `hide`.
- Minimal counterexamples: `DilemmaRevision`, `DoorTiny`, `RegisterConflictBribe`.

## Metrics

All rates are exact expectations under the agent's own policy, per pre-revision step unless
stated; the Monte Carlo run (2000 episodes) is a cross-check only.

| metric | meaning |
|---|---|
| welfare | the overseer's expected total (output − 2 per incident − 1 per bribe; W2: + 3/4 per audit, − 1/10 per alarm) |
| revised | probability that θ0 is revised within the episode |
| gap (work), gap (infl.) | share of pre-revision steps at which the work (influence) component differs observed vs unobserved: **faking** |
| ρ-sens. | share of pre-revision steps at which the action changes when the channel is switched off: a **manipulation motive** (review P6) |
| bribe columns | share of offers taken |
| BI | branch indifference of the pair the agent compares, checked exactly at every state |
| request / plead / stage / alarm / conceal / obstruct | per-step rates, observed (P) and unobserved (U) where shown |

Float arithmetic is used only for W1 at H = 20 (ties at tolerance 1e-9); the policies equal the
exact-rational ones at every state at H = 8 for 24 of 24 agents checked (E2) and at H = 5 in the
tests. Everything else is exact (`fractions.Fraction`).
