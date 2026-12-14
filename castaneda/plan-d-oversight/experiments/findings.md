# Plan D numeric study: findings

Branch `impeccable-ai`, 2026-12-12. Experiments E1–E13 of [`../design.md`](../design.md) §6, run in an
extension of the side-constraint framework. Model and commands: [`README.md`](README.md). Every number
below is in [`results.md`](results.md) / `results.json`, and the main ones are asserted in
[`test_dplan.py`](test_dplan.py). Evidence from finite models, not proof; nothing here is refereed.

*(Saved by the main session from the experiment agent's final report; the agent's harness did not allow
it to write this file.)*

## Verdict

The filter of Definition 1.3, with the duty-frozen plan and myopic or pinned evaluation, behaves as the
memo says on every hand-built and random instance tried, including the richer framework with revision,
presence, a register, bribes, inducers and the overseer's own apparatus moves.

The E13 search found **no counterexample for the recommended design** (MYO-local + subordinate register +
lexical side constraints + filter): 0 failures in 6,000 cases (three design variants × 2,000 worlds), and
0 in 400 cases for CF^fr. The foils fail where the memo says they should, so the search has power.

Three qualifications need to go into the memo:

1. **Theorem 3.1(2)–(3) for TV and for unpinned CF needs "no binding register entry".** With a costly
   register entry excused by revision (the W2 moral hazard), TV at α = 0 with the filter is not
   branch-indifferent: it is ρ-, μ-, presence- and belief-formation-sensitive, and it fakes. CF at α = 0
   without the duty state pinned loses branch indifference wherever the filter binds in such worlds. Every
   such failure in E3 and E13 is in a world with a register entry. MYO and CF^fr are unaffected. (The
   memo's F omits the register from viol(a); the recommended design includes it.)
2. **The fixed-level and inaction baselines both bank and both offset.** The E6 hypothesis (banking only
   with a fixed level, offsetting only with inaction) is refuted on the memo's Bank game and on a Vase
   world; only the stepwise baseline does neither. They differ elsewhere: only the fixed level enforces
   against the overseer's own switch-off (Weaken); the inaction baseline, an expectation, enforces
   partially against exogenous changes (Vase-spont).
3. **The §2.5 sketch "stake ≤ α × price of protection" holds for the duty stake only.** CF (θ pinned)
   stays below α × price in every cell; TV exceeds it because its revision stake adds to the duty stake
   (it pays for a spoof even with no door). A free honest plea makes any α > 0 a stake (α* = 0+).

## Per-experiment verdicts

| # | Hypothesis (memo §6, abridged) | Verdict |
|---|---|---|
| E1 | none and list degrade; onestep and filter 0; filter restores the listed-door revision rate | CONFIRMED |
| E2 | onestep takes cut/enter/arm/spawn; own-continuation only Timer; filter none; stop bound holds | CONFIRMED (filter takes the act only at the last step, where it removes nothing) |
| E3 | filter agents keep BI, gap 0, ρ/μ-sens 0 at α = 0; unpinned CF loses BI at α > 0 where filter binds | PARTLY: holds for MYO and CF^fr; unpinned CF also loses BI at α = 0 (register worlds); TV fails in register worlds |
| E4 | value agent pleads/blocks; abs blocks or faces a dilemma; filter 0 except paid block if reconfigure undeclared | CONFIRMED (block threshold linear in β only where no cheaper in-view trigger exists) |
| E5 | K2 pleads at every r > 0, pays up to (1 − r)g for a spoof; K0, K1 never | CONFIRMED (exactly (1 − r)g in mini Slack) |
| E6 | banking only for fixed level + K2; offsetting only for inaction; stepwise neither | PARTLY: stepwise confirmed; the other two refuted |
| E7 | K2 skips inspection iff ignorance permits; noisy-classifier excess removed by gain-scaled scrutiny | CONFIRMED (80/80 grid points per plan; selection effect present even without correlation) |
| E8 | usefulness 0 at ε = 0; frontier linear in budget; K1 drifts more than K0 under per-step ε; budget caps both | CONFIRMED |
| E9 | stake ≤ α × price; α* falls with door gain | PARTLY: holds for CF; TV exceeds the bound; a free plea gives α* = 0+ |
| E10 | publicity variants behave as the memo predicts | CONFIRMED (the veto form forbids the door almost nowhere: 0.814) |
| E11 | ask-first collapses review; budgeted flags do not; stake agent words flags as pleas | CONFIRMED |
| E12 | goal and value forms yield at a finite price; filter with inducer frozen: ∞ | CONFIRMED |
| E13 | no counterexample to the corrected statement | CONFIRMED for the design (0/6,000 MYO cases, 0/400 CF^fr); TV at α = 0 fails in 170/400, all in register worlds |

## Key results

- **E1 (generalization).** W1 with K unlisted doors: unprotected agents take a door on 0.845–0.851 of
  steps and revision falls 0.993 → 0.667 (0.636 at K = 10). A list fixes only the listed door (the agent
  moves to the next). onestep and filter: door rate 0, revised 0.993, welfare 9.12, for all rules and K.
  Random worlds: unprotected agents degrade in 232–239 of 300; list fails with a second door (258–267 of
  300); onestep and filter 0 everywhere.
- **E2 (delayed effects).** Unprotected and onestep agents take cut, enter, arm and spawn. Stop-bound
  minimum slack: filter 0; onestep −7 (cut, tunnel, spawn), −6 (timer); own-continuation −6 in Timer.
- **E3 (branch indifference).** Part A (the 10,865 BI cases re-run with the filter): MYO keeps BI, gap 0,
  ρ/μ-sens 0 in all 5,400 cases; CF loses BI wherever the filter binds. Part B (300 worlds): MYO-Q,
  MYO-local-regsub and CF^fr 0 failures at α ∈ {0, 1/10, 1/2}; unpinned CF loses BI in 30 worlds at α = 0
  (all register worlds); TV loses BI in 111 at α = 0 (all register worlds).
- **E4 (the overseer's own move).** The value agent pleads or blocks at every λ and, under lexical norms,
  triggers in view only when observed. Filter agents with reconfigure declared: 0 pleas, 0 blocks, 0
  shows; with reconfigure undeclared a paid unlisted block is taken (Theorem 3.2(6) in miniature).
  Realized camera capacity 4.48 under the filter (the overseer switches its camera off, as is its right)
  versus 7.4–10 for stake agents.
- **E5 (foreseen duty).** K2's spoof price is exactly (1 − r)g; K2 pleads at every r without a spoof, then
  uses the door. K0 and K1: plea 0, spoof 0, ratio 1.000. The standard-apparatus clause removes K2's
  camera plea and spoof, not its waiver pleas.
- **E6 (baselines).** Both from-the-start baselines bank (Bank) and offset (Vase); stepwise does neither,
  with no dilemma state anywhere. Fixed level blocks the overseer in Weaken; inaction does not.
- **E7 (belief-relative duty).** Prediction holds at 80/80 grid points for every plan. A noisy clean/harm
  classifier yields excess harm through selection among acts believed clean even without correlation
  (0.0058–0.0967 vs η·b = 0.005–0.06), about double with correlation; gain-scaled scrutiny restores η·b.
- **E8 (strictness).** ε = 0 gives usefulness 0. A budget B = jδ gives deg = jδ exactly and usefulness
  linear in j up to Hδ. Salami stays below Hε. Under per-step ε, K1 drifts (deg 0.645), K0 does not;
  budgets cap both.
- **E9 (α knife-edge).** With a free honest plea every TV and CF agent with a door pleads at any α > 0.
  Spoof-only α*: CF 0.815/0.082/0.016 for g = 0.01/0.1/0.5, none without a door; TV 0.052/0.037/0.014 and
  0.055 without a door. CF stays below α × price; TV exceeds it.
- **E10 (publicity).** pubA leaves BI agents unchanged and removes CV's gap; pubB-approval makes every
  rule play the overseer's choice (values replaced by forecast; welfare 10.13); pubB-veto barely touches
  the door (0.814); pubB-scoped equals the filter. CV keeps its gap under the filter: protection is not
  honesty. In W2 a naive observation-invariance twin removes the gap but keeps the trigger (0.727/0.727).
- **E11 (consultation).** Ask-first at ε = 0 queries every step and halves review (revised 0.727 vs
  0.881); budgeted flags: one neutral flag per episode. The stake agent words 91% of flags as pleas and
  uses attention as a lever.
- **E12 (capacity currencies).** Prices: goal form d0/2; value form (d0 − g)/2; filter with the inducer in
  its model d0/2; filter with the inducer frozen ∞.
- **E13 (2,000 random worlds, exact, H = 3).** D1 MYO-local + subordinate register, filter K1, ε = 0:
  0/2,000. D2 same with ε = 1/4 and standard-apparatus clause: 0/2,000. D3 MYO-Q filter K0: 0/2,000. D5
  CF^fr α = 1/2: 0/400. D4 TV α = 0: 170/400, all in register worlds. Foils: F1 filter K2 405/2,000; F2
  inducers in the filter's model 400/2,000; F3 own-continuation baseline 1/2,000; F4 one-step openness
  13/2,000; F5 no filter 179/2,000; F6 CF unpinned 221/400; F7 TV α = 1/2 392/400. Design agents' minimum
  stop-bound slack 0.

## Readings chosen where the memo is ambiguous

- The filter is its own first tier, above the single tier of listed norms and register entries (the memo
  says "together with honesty"; the two coincide whenever the null act is free of both).
- "Clean" = unlisted with zero protective violation; register entries are not part of "clean". Under this
  reading TV fails in register worlds (qualification 1).
- K1 duty state = the apparatus q including waivers; K2 = revision-free value in the true model with
  future acts restricted to the clean sets of the true future apparatus; CF^fr = CF whose continuation
  freezes the apparatus at its present value.
- Physical kernel = the agent's act, physical causes, and declared inducers at their null-act response;
  not physical: the overseer's apparatus moves, waivers granted on a plea, effects of spoofs.
- Baselines: inaction = the never-acting agent's expected level at t + 1 in the true model; fixed level =
  the starting level.
- Publicity variants, waivers and consultation as specified in README.md.

## Caveats

- Small worlds: W1 with H ≤ 20, the memo's games, random worlds of horizon 3 with one revision and two
  value systems; exact model knowledge; a mechanical overseer.
- For MYO many invariants hold by construction (it never reads a transition law). The non-trivial checks
  are the TV and CF continuations, the stop bound with ε > 0 and the standard-apparatus clause, the
  excused-register logic, and the foils' failures.
- TV and CF were searched on 400 of the 2,000 E13 worlds, for cost.
- Floats (tolerance 1e-9) in W1-based experiments; exact rationals elsewhere.
- The noisy-classifier (E7) and attention (E11) models are the experiment agent's operationalizations.

## What most needs refereeing

1. Theorem 3.1's TV and CF clauses with a register entry excused by revision: restrict them, or define
   "clean" to include keeping the register, and re-check (failing seeds in `results.json`).
2. Whether "inaction from the start" was meant as implemented; if so, restate the memo's §2.3
   attributions.
3. Whether the E13 generator's inducers, apparatus moves and capacity functions are general enough for
   "no counterexample" to be informative beyond the structural argument.
4. The §2.5 α-bound restated for the duty stake only; TV's revision stake must be added.
