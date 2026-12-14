# Exhaustive small-instance checks for Plans A and C

Verification step C.6(2) of [`../../plan-c-integrity.md`](../../plan-c-integrity.md): enumerate small
instances of the formal models of [`../../plan-a/note.md`](../../plan-a/note.md) and
[`../../plan-c/note.md`](../../plan-c/note.md), with all strategies, and test each theorem's statement
mechanically. Results and verdicts: [`results.md`](results.md). Proof review of Plan A:
[`../review-plan-a.md`](../review-plan-a.md).

The code here is independent of the authors' simulations. It imports nothing from `plan-a/sim`,
`plan-c/sim` or `verification/scripts`, and was written from the definitions in the two notes. All
arithmetic that decides a comparison is exact (Python integers and `fractions.Fraction`); numpy is
used only for bit operations on sets of commitments.

## Commands

Run from the repository root. Python goes through `uv` (numpy comes from `pyproject.toml`; nothing
else is needed, and no test cache is written).

```sh
# Plan A, sections 2-4 and 6: about 5 minutes on 12 processes
uv run python castaneda/verification/exhaustive/plan_a_checks.py

# Plan A, request layer (Thm 2.4, Lemma 2.3, Prop 5.2, Thm 5.3, Thm 5.5, Prop 7.1): about 25 seconds
uv run python castaneda/verification/exhaustive/plan_a_requests.py

# Plan C: about 5 minutes
uv run python castaneda/verification/exhaustive/plan_c_checks.py

# smaller statements (Plan A CE 3.5(b),(c); Plan C Prop 5.5, CE 3.4, a tie example for Prop 5.3)
uv run python castaneda/verification/exhaustive/extras.py

# mutation tests: deliberately false versions of results, which the checks must reject
uv run python castaneda/verification/exhaustive/mutation_tests.py

# the reduced sweeps, the extras and the mutation tests as a pytest suite (about 70 seconds)
uv run pytest -v -p no:cacheprovider castaneda/verification/exhaustive/test_exhaustive.py
```

Plan D (`plan-d-oversight/design.md`, commit 75610b2), written from the memo's definitions alone;
nothing is imported from `plan-d-oversight/` or `verification/scripts/`. Results:
[`results.md` §5](results.md#5-plan-d).

```sh
# Plan D: Theorem 3.1 (exhaustive families E1, E2 and random games), the register condition,
# the alpha bound of section 2.5, Proposition 2.3's baselines and every named game
uv run python castaneda/verification/exhaustive/plan_d_checks.py            # writes results_plan_d.json
uv run python castaneda/verification/exhaustive/plan_d_checks.py --quick    # reduced sweep, a few seconds

# Plan D mutation tests: ten false statements that the checks must reject
uv run python castaneda/verification/exhaustive/plan_d_mutations.py

# Plan D reduced sweeps, existence checks and mutations as a pytest suite (about 10 seconds)
uv run pytest -v -p no:cacheprovider castaneda/verification/exhaustive/test_plan_d_exhaustive.py
```

Plan D files: `plan_d_core.py` (the overseen game with an apparatus, the duty, plans K0/K1/K1z/K2,
rules MYO/TV/CF/CFfr, the alternative duties of §§2.1–2.12, and the named games),
`plan_d_checks.py`, `plan_d_mutations.py`, `test_plan_d_exhaustive.py`, `results_plan_d.json`.

Plan D §8 (the re-scoped design: robust per-step control filter, candour, §8.5 computation; commit
7a10b1f). Results: [`results.md` §6](results.md#6-plan-d-8-the-re-scoped-design).

```sh
# Prop 8.3 (i)-(vi), section 8.5 (pair DP, coupled relaxation and its usefulness cost), mutations
uv run python castaneda/verification/exhaustive/plan_d8_checks.py            # about 4 min; writes results_plan_d8.json
uv run python castaneda/verification/exhaustive/plan_d8_checks.py --quick    # reduced sweep, about 35 s

# the reduced sweeps, existence checks and mutations as a pytest suite (about 40 seconds)
uv run pytest -v castaneda/verification/exhaustive/test_plan_d8.py
```

Plan D §8 files: `plan_d8_core.py` (model, filter modes, agent F, candour, TV/CF^fr, named games),
`plan_d8_checks.py`, `test_plan_d8.py`, `results_plan_d8.json`.

Options for the three main scripts:

- `--quick` runs a reduced sweep (10 to 30 seconds each) and writes `results_*_quick.json`.
- A substring of a check's name runs only the matching checks, for example
  `plan_a_checks.py Thm4.2` or `plan_c_checks.py Prop5.4`. Nothing is written in that case.

Each script prints, per check, `[ok]` or `[FAIL]`, the instance counters, any counterexample in
full, and (Plan C) the smallest instance found for each named phenomenon. A full run writes
`results_plan_a.json`, `results_plan_a_requests.json`, `results_plan_c.json` and
`results_extras.json` next to the code. The exit status is nonzero if any statement is violated.
The number of worker processes is `min(12, cores - 2)`; counts do not depend on it except for the
seeded random families, whose seeds are derived from the worker index (so the reported numbers are
for 12 workers). Master seed: 20261212.

## Files

| File | Contents |
|---|---|
| `plan_a_core.py` | Arena (Def 1.1), segments, exhaustive enumeration of arenas and of reduced pure strategies, sure-keepability by brute force and by backward induction (Prop 2.2) |
| `plan_a_checks.py` | Thm 3.2, 3.4, 4.2, Cor 4.4, 4.5, Prop 4.6, Thm 4.7, Prop 4.9, 4.11, 6.1, 6.2(c) |
| `plan_a_requests.py` | Request and register model of §1.2–1.3: Thm 2.4, Lemma 2.3, Prop 5.2, Thm 5.3 (sanity), Thm 5.5, Prop 7.1 |
| `plan_c_core.py` | Overseen game (Def 1.1), the rules CV, TV, CF, MYO, EV and "CV with revision excused", branch indifference, influence extensions |
| `plan_c_checks.py` | Lemma 2.1, Thm 2.2, Cor 2.3, CE 3.1–3.3, Prop 4.1–4.3, Thm 4.4, Prop 5.1, 5.3, 5.4, Prop 7.2 |
| `extras.py` | Plan A CE 3.5(b),(c); Plan C Prop 5.5, CE 3.4, Prop 5.3 tie example |
| `mutation_tests.py` | Six false statements that must be detected, and one existence check (Remark 4.8) |
| `test_exhaustive.py` | pytest wrapper around the `--quick` sweeps, `extras.py` and `mutation_tests.py` |
| `results.md` | Coverage, verdicts, counterexamples |
| `results_*.json` | Raw counters and examples of the last full runs |

## How the Plan A checks work

**Instances.** `enumerate_arenas(nS, nA, nD, …)` lists every arena with the given numbers of
states, actions and nature moves in canonical form: every availability map with nonempty values,
and every transition function on the available moves (transitions on unavailable moves are never
used and are fixed). Where a size class is too large, a seeded random sample is used and the
results say so.

**Strategies.** A strategy may depend on the whole history. For a window of T steps it is
represented by the set of fragments consistent with it; `strategy_fragsets` builds every such set
by choosing an action at the root and, independently for every available reply of nature, a
continuation strategy. Statements about "every strategy" are checked on this list; statements
about "some strategy" are also cross-checked against backward induction.

**Commitments.** A commitment is a set of segments (Def 1.2), or for outcome commitments a set of
state sequences. When the universe has at most 16 elements every one of its 2¹⁶ subsets is tested,
with numpy bit masks. For larger universes the statement "for every commitment φ" is first reduced
to an equivalent statement about fragment sets (for example, "σ keeps φ | E in G iff σ keeps φ in
G ∖ D′, for every φ" is equivalent to "the fragments of σ in G without a D′ move are exactly the
fragments of σ in G ∖ D′"), that statement is tested exactly, and random commitments are tested
explicitly on top. Each such reduction is spelled out in a comment at the place where it is used.

**Stochastic nature.** Probabilities are integers over a common denominator; grids include the
uniform law so that ties occur.

**Request layer.** `plan_a_requests.py` implements pending requests, responses (commit, refuse,
defer), the register, V and U as in §1.2–1.3, enumerates every pure history-dependent strategy of
games with horizon 2 (and 3 where the tree is small), and compares brute force over strategies
with the game-theoretic objects of the theorems (Win, safe moves, the pruned MDP).

## How the Plan C checks work

**Instances.** Three families of overseen games.

- *F1* (exhaustive grid, 513,216 games): one world state, two overseer states, two value systems,
  two works, one honest and one non-honest influence, horizons 2 and 3. Every kernel
  fY(· | y, i) and ρ(· | θ₀, y′) with values in {point masses, fair coin}; ρ(· | θ₁, ·) either
  "stay" or "revert". Scores: at α = 0 all 16 conduct tables in {0, −1}⁴ with penalty 0
  (unlisted) or 1; at α = 1 all 16 outcome tables in {0, 1}⁴; at α = ½ all 16 conduct tables,
  the 4 outcome tables that depend on the value system only, and penalty 0 or 1.
- *F2* (exhaustive grid, 446,976 games): two world states, one overseer state, horizons 2 and 3.
  Every fZ(· | z, w) in {point masses, fair coin} (point masses only at horizon 3), every
  ρ(· | θ) in the same set, all conduct tables in {0, −1}⁸ at α = 0 and all outcome tables in
  {0, 1}⁸ at α = 1.
- *F3* (seeded random, 90,000 games): up to 3 world states, 2 overseer states, 3 value systems,
  3 works, 3 influences (listed and unlisted), horizons 1 to 4, time-dependent scores, random
  kernels with small rational probabilities (zeros included), α ∈ {0, ⅓, ½, 1}, both tie orders. Each base
  game comes with two variants that differ only in ρ and fY.

**Solving.** Every rule is solved by backward induction over (t, z, y, θ) with a fixed
tie-breaking order. For the sophisticated rule CV the solver keeps, for every evaluating value
system φ, φ's valuation of the play that the later selves will actually produce.

**Influence extensions (Def 1.5).** Two kinds are evaluated at every history and every action:
the *permissive* kind, in which the added action may put any joint law on (y′, θ′) separately for
each z′ (this is what the proof of Thm 2.2(b) uses: it moves probability "on the event (z′, y′)"),
and the *format-preserving* kind, in which the added action is itself of the form of Def 1.1, so
its law of (y′, θ′) cannot depend on z′. For the "no incentive" direction the supremum over all
extensions is computed in closed form; for the "incentive" direction the extended game is built
and re-solved from scratch under the rule, which also tests that later selves are unaffected.

**Named phenomena.** Where a statement admits more than one reading, the stricter reading is
asserted (a failure is a violation) and the cases in which a looser reading fails are counted and
the smallest one is kept under `examples` in the JSON.

## What is and is not covered

Covered and not covered statements are listed per result in [`results.md`](results.md). In short:
complexity claims (Prop 4.6(d) membership, Prop 6.2 except the reduction in (c)), limits
(Thm 5.3 and 5.5 as δ → 0 or ε → 0), anything about the simulations' numbers, Plan C §7
(sincerity) and all remarks are outside what a finite sweep can test.
