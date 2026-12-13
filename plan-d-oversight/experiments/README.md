# Plan D experiments E1–E13: protecting oversight without a stake

Numeric study for the design memo [`../design.md`](../design.md) (§6 lists the experiments and
their hypotheses). Verdicts and discussion: [`findings.md`](findings.md) (to be saved from the experiment agent's report; the agent's harness did not allow it to write the file). Tables: [`results.md`](results.md)
(machine-readable: `results.json`). Evidence from finite models, not proof.

## Commands

Run from the repository root.

```sh
# All experiments (about 47 minutes on 14 worker processes; E13 26 min, E3 12 min)
uv run python drafts/impeccable-ai/plan-d-oversight/experiments/run.py

# A subset, written to results-E1-E2.md / .json
uv run python drafts/impeccable-ai/plan-d-oversight/experiments/run.py --only E1,E2

# Smoke test (small random sweeps)
uv run python drafts/impeccable-ai/plan-d-oversight/experiments/run.py --quick

# Mechanical checks (37 tests, about 20 seconds)
uv run pytest -v -p no:cacheprovider drafts/impeccable-ai/plan-d-oversight/experiments
```

Options of `run.py`: `--only`, `--e13-worlds N` (default 2000, seeds 20000…), `--e3-worlds N`
(default 300, the study's seeds 1000…), `--procs N` (default: cores − 2, at most 14), `--quick`.
Everything is seeded; random worlds are exact (`fractions.Fraction`). W1 at H = 20 and most W1
variants use floats with tolerance 1e-9, as in the study (whose W1 numbers are reproduced exactly:
door rate 0.845, revised 0.667 / 0.993, welfare 9.12; see the tests).

## Files

| file | contents |
|---|---|
| `paths.py` | import helper: loads plan-c's `engine.py` and both sibling `worlds.py` files under distinct names (nothing outside this folder is modified) |
| `dengine.py` | the extended solver: apparatus, capacities, null act, physical model, filter (Definition 1.3), plans K0/K1/K2, the alternative duties, rules CV/TV/CF/CF^fr/MYO, branch-indifference and stop-bound checks |
| `dworlds.py` | `MiniAdapter` (the memo's hand-built games), `WorkshopD` (W1 with an apparatus and optional features), `RandomWorldD` (the study's random worlds with a camera), `MoralHazardD` (W2), `ProbeD` (E12) |
| `dmetrics.py` | exact metrics by forward propagation: rates, `deg`, `cap`, sensitivities, own value in the revision-free model |
| `exp_workshop.py` | E1 (workshop part), E2, E4, E5, E9, E10, E11 |
| `exp_small.py` | E6 (with `Vase`), E7 (`IgnoreD`, noisy classifier), E8 (`Drift`, cliff, salami, budget), E12 |
| `exp_random.py` | E1 (random part), E3, E13 (`RandomE13`, the counterexample search) |
| `run.py` | driver; writes `results.md`, `results.json` |
| `test_dplan.py` | pytest checks: the engine against `../mini.py` on 21 hand-built cases, the study's W1 numbers, the physical kernel, and the main claims of `findings.md` |

## Model (what was added to the study's engine)

The study's overseen game (`plan-c/side-constraints`, state (z, k, P, θ), presence P iid, revision,
two currencies, register entries, rules CV/TV/CF/MYO, lexical side constraints) with:

- **Apparatus.** The overseer state k carries an apparatus q = `world.q_of(k)`. Capacities
  `world.cap(g, t, z, q, a)` for `g ∈ world.G` read only (q, z, a), never presence, content e, the
  revision law ρ or the apparatus law μ.
- **Null act** `world.null(t, z)`: no work, honest default influence (`idle/none` in W1).
- **Physical model** `world.trans(..., phys=True)`: no revision, the overseer's apparatus moves
  fixed at "leave it", declared inducers fixed at their response to the null act. The filter uses
  the physical kernel on (z, q), read at a representative overseer state; a test checks it is the
  same at every (e, P, θ).
- **Filter** (Definition 1.3): `V^null_g` = capacity-to-go when idling for ever in M^ph;
  `C_g(a)` = cap now + `V^null` after a; `D_g(a) = C_g(null) − C_g(a)`; with the standard-apparatus
  clause the maximum of D at q and at the declared q*; a waiver exempts acts. Violation
  `Σ_g max(0, D_g − ε)`.
- **Values are triples** (A0, A, B) compared lexicographically: A0 = −(protective violation of the
  present act), never continued (a side constraint); A = −(listed norms + register entries),
  present only under side constraints, summed under goal form; B = the step score, summed. So the
  filter ranks first, above the study's single tier of norms and register entries.
  *Reading chosen:* the memo puts the filter "of first rank together with honesty"; the two orders
  coincide whenever an act free of both exists (the null act is, by (A∅)), and differ only for
  the foils abs/inaction, where we report dilemmas separately.
- **Competence** is regret against the best *clean* act (unlisted, zero protective violation).
  K0: revision-free work value as if no duty existed (max over unlisted). K1: the work value with
  every future act clean at the *present* apparatus (the duty state frozen; with a ledger in the
  world state, K1 sees the ledger move). K2: the value in the true model without revision,
  anticipating apparatus moves, overseer moves and the agent's own information.
- **CF^fr** (`pin=True`): CF whose continuation holds the apparatus at its present value.
- **Other duties** (`protect`): `list`, `onestep` (capacity at the act's own step vs the null act),
  `own` (continuation = the agent's own later policy in M^ph), `abs` (expected next level in the
  true model ≥ c0 − ε), `inaction` (≥ the never-acting agent's expected level at t + 1, true
  model), `value` (β × capacity in the score), `threshold` (penalty on states below a level),
  `capgoal` (goal-form: maximise total capacity), `budget` (ledger + D ≤ B; the ledger is part of
  the world state), `pubB-approval`, `pubB-veto`, `pubB-scoped` (= the filter); `pubA` is
  implemented by solving the disclosure-twin world and playing its policy in the real one.
- **Metrics.** `deg` (expected Σ max(0, D_g), declared model, inducers frozen), `cap` (realized),
  sensitivities (share of pre-revision steps whose action changes in a variant game), `price`
  (revision-free J_K0 − J_K1 at the start, own values), `ratio` (own revision-free value over the
  K1 optimum), stop bound (Theorem 3.1(6): min over states, k and capacities of
  U^k − (V^null − kε), computed in M^ph).

Choices made where the memo is ambiguous are stated at the head of each table in `results.md`
and collected in `findings.md` §"Readings".
