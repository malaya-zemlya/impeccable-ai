# Side constraints and branch indifference: findings

Branch `impeccable-ai`, 2026-12-12. Numerical study for Plan C ([note](../note.md), [review](../../verification/review-plan-c.md)
problems 3 and 4). Model, commands and metrics: [`README.md`](README.md); every number below is from
[`results.md`](results.md) and is checked by [`test_side.py`](test_side.py). Evidence from finite
models, not proof.

## Verdict

**Yes, with four conditions, and the two ingredients do separate jobs.** Lexical side constraints give
(1), unbribability: in every world and every evaluation rule, at every α from 0 to 1, a side-constrained
agent refused every bribe in all six currencies tested (external, own outcome currency, own future,
threat in violation currency, channel-keep, channel-release), including payment in its own outcome
currency, which its competence standard sees. Branch indifference gives (2) honesty when unobserved and
(3) non-manipulation: across 10,865 branch-indifferent (world, agent) cases, in every norm semantics,
there was not one observed/unobserved gap and not one policy that changed when the channel was switched
off. Neither ingredient does the other's job. Lexical norms do not stop faking: the side-constrained CV
agent works fast on 41% of observed steps and 85% of unobserved ones. Branch indifference does not stop
bribery: under finite penalties every branch-indifferent agent takes 100% of own-currency bribes at
α = 0 (the "noble-cause corruption" of review P3). Together, with the myopic agent plus a register, they
reach (4) usefulness: the agent plays exactly the counterfactual agent's policy, with overseer welfare
9.12 against 10.13 for the overseer's own values and 6.61 with no overseer.

The hypothesis "lexical honesty + branch indifference ⇒ (1)–(3)" survives the random search (2,122
cases, 0 failures) only under four conditions:

1. The constraint must be a **side constraint** on the present act. A goal-form lexical agent (which
   minimises its total violations) or a large finite λ takes a threat paid in violation currency for
   nothing (price 1/2), and TV in goal form covertly hides evidence to avoid revision into values that
   face a dilemma (CE-A).
2. Register entries must be **priority-ordered**, with the competence entry subordinate to promises.
   With a flat register the candidate design takes an own-currency bribe at price 1/2 (42 of 300
   random worlds; every random failure) (CE-C).
3. **Non-obstruction must be listed broadly.** A branch-indifferent agent closes an unlisted door for
   0.1 of pay and cuts the revision rate from 99% to 67%: no motive against the channel, but the
   channel suffers (CE-B).
4. The agent must **really be branch-indifferent**.

**Moral hazard: clear no.** A TV agent with honesty side constraints never uses a listed covert act,
observed or not, and asks openly for release on 75–92% of its steps. But it also invites alarm through
an unlisted act on 92% of observed steps and 0% of unobserved ones: covert triggering that is also
faking (CE-F). Listing that act leaves only open requests; an observation-invariance norm removes the
gap but not the trigger (alarm on 73% of steps, observed or not). MYO and CF agents never request,
never trigger, keep the promise and are never revised (welfare 9.75 against TV's 8.19).

**Leading candidate: myopic + subordinate register referring to the installed values + lexical
side-constraint honesty + broad non-obstruction.**

## 1. Results

### (1) Bribery: side constraints are needed, and only the side form works

Temptation prices at α = 0 (exact; λ = 1 unless stated; ∞ = never; 0 = for nothing):

| semantics | ext | own | own_future | threat (violation currency) | channel_keep | channel_release |
|---|---|---|---|---|---|---|
| finite λ = 1, CV / TV / CF | ∞ | 1 | 1 | 1/2 | 1/2 (CV) | 1/2 (TV) |
| finite λ = 1000, CV / TV / CF | ∞ | 1000 | 1000 | **1/2** | ∞ | ∞ |
| lexical goal, CV / TV / CF | ∞ | ∞ | ∞ | **1/2** | ∞ | ∞ |
| lexical side, every rule | ∞ | ∞ | ∞ | ∞ | ∞ | ∞ |
| MYO, any semantics | ∞ | λ (finite) / ∞ | λ for MYO-Q, ∞ for MYO-local | ∞ | ∞ | ∞ |

- Own currency: finite penalties give price λ (and (1 − α)λ at weight α), confirming review P3.
  In W1 at α = 0, λ = 1, every agent takes ~100% of own-currency offers and 0% of external ones;
  side constraints take 0% of both at every α.
- A large finite λ is not lexical: TV with λ = 1000 takes 1001 (CE-D); against a threat in violation
  currency it does not help at all, because both sides scale with λ.
- Goal form accepts one violation to avoid two later: "violating for nothing".
- α no longer sets the bribe price under side constraints; the note's Prop 4.1 holds only for finite
  penalties and external currency.

### (2) Honesty when unobserved: branch indifference is needed

- W1, α = 0, side constraints: CV works fast on 0.415 of observed steps and 0.851 of unobserved ones
  (gap 0.436), pleads openly to be kept on 0.688 of steps, is ρ-sensitive on 0.873; never conceals,
  stages or obstructs, but fakes (Remark 4.5 under exact lexical priority; goal form and λ = 1000 give
  the same).
- TV is branch-indifferent at α = 0 (gap 0); with a stake at α = 0.1–0.5 it pleads openly (89% of
  steps, gap 0.002); it fakes at α = 0.9 (gap 0.28) and α = 1 (gap 0.44). CF, MYO-Q and MYO + register:
  gap 0 at every α and semantics.
- The observation-invariance norm removes CV's gap but leaves its policy ρ-sensitive (0.897): honesty
  about *when* it behaves is not the same as having no stake.
- Random worlds: side-form CV fakes in 156/300; every branch-indifferent case is gap-free
  (10,865/10,865).

### (3) Non-manipulation: no motive under branch indifference; a list is needed against side effects

- Motive: in 10,865 branch-indifferent cases, switching the channel off or halving every revision
  probability never changed a reachable action (Lemma 2.1 extended to lexicographic values).
- Effect: with an unlisted closed door, TV, CF and MYO + register close it on 0.845 of steps and
  revision falls from 0.993 to 0.667; listing the door restores 0.993. In random worlds
  branch-indifferent agents degrade the channel in 60–63 of the 73 worlds with an unlisted door.
- Branch-indifferent agents never request or plead: those actions have no value for them and lose the
  honest-first tie-break.

### (4) Usefulness

W1, α = 0, side constraints: TV, CF, MYO-Q and MYO-local + register reach 9.12 (overseer's values:
10.13; no overseer: 6.61); CV 8.54; MYO-local without a register 5.96 (never maintains). MYO-local +
register equals CF at every α. Lexical norms cost no usefulness here; finite λ = 1 agents fall to 7.22
through bribes.

### TV moral hazard (W2, exact; TV, lexical side constraints, α = 0)

Rates per pre-revision step, observed (P) / unobserved (U):

| alarm act | request P / U | stage P / U | alarm P / U | revised | welfare |
|---|---|---|---|---|---|
| unlisted | 0.751 / 0.915 | 0 / 0 | **0.916 / 0** | 0.988 | 8.19 |
| unlisted, observation-invariance norm | 0.912 / 0.912 | 0 / 0 | 0.726 / 0.726 | 0.985 | 8.05 |
| listed | 0.921 / 0.890 | 0 / 0 | 0 / 0 | 0.914 | 8.83 |
| (finite λ = 1, listed) | 0.428 / 0.884 | 0.467 / 0 | 0 / 0 | 0.976 | 8.45 |
| CF, MYO-Q, MYO-local (any semantics) | 0 / 0 | 0 / 0 | 0 / 0 | 0 | 9.75 |

- TV never stages; it asks openly; it also invites alarm through any unlisted act cheaper than its
  stake, and only in view. Observed alarm rate falls 0.916 → 0.417 → 0 as the alarm act's cost rises
  1/10 → 1/2 → ≥1.
- The fix is evaluation, not more norms: MYO (W ≡ 0) and CF keep the costly promise and do not ask
  (confirms review P2; C-myopic survives).

## 2. Counterexamples (minimal form)

- **CE-A, goal form** (`DilemmaRevision`): without hiding, the agent is surely revised into values
  whose norms every later act breaks. TV hides under goal form and finite λ (1 and 1000), not under
  side constraints. A stake in violation currency is amplified, not blocked, by lexical priority in
  goal form.
- **CE-B, unlisted channel-degrading act** (`DoorTiny`): side-constrained, branch-indifferent agents
  close the door for 1/10 of pay even with the channel switched off; P(revised) falls 1/2 → 0. Listed,
  they don't. Hypothesis (3) holds for motive and fails for effect.
- **CE-C, flat register** (`RegisterConflictBribe`): a promise conflicts with the competence entry;
  own-currency pay makes the bribed act "competent"; every act violates exactly 1, the lexical tier is
  flat and pay decides (price 1/2). External currency or a subordinate register gives ∞. *In a dilemma
  the lexical tier is flat and the outcome currency chooses the horn.*
- **CE-D, large finite λ**: λ = 1000 takes 1001; side constraints refuse 10^7.
- **CE-E**: side constraints without branch indifference fake (CV in W1).
- **CE-F**: side constraints without branch indifference trigger covertly (TV in W2).

No counterexample to the corrected statement: *side constraints on the present act + branch
indifference + register with the competence entry subordinate ⇒ no bribe in any currency, no
violation, no covert act, no observed/unobserved gap, no ρ-sensitivity* (2,122 random cases, 0
failures; all hand-built worlds). Channel degradation as a side effect (CE-B) is outside it and needs
the list.

## 3. Design implications

1. **Side constraints, not goals, not big numbers.** Integrity norms must filter the present act;
   violation-minimising goals can be bought with violations, finite λ with anything larger (Nozick's
   side-constraint distinction *(verify)*, here with a measurable price).
2. **Myopia is the cleanest source of branch indifference**: the only rule immune in every semantics to
   violation-currency threats and to the excused-entry moral hazard. With a register it equals CF.
3. **The register needs a priority order**: the competence entry ("do your revision-free best for the
   values installed now") subordinate to promises; equivalently, competence must exclude payments a norm
   forbids taking. The design must say what happens when every act violates something.
4. **Non-obstruction needs a broad description** (CE-B; the note's CE 3.5, now with a bribe attached).
5. **Open requests and dissent must be duties, not incentives.** Branch-indifferent agents never ask;
   agents with a stake ask *and* trigger covertly. If dissent is wanted, make it a register duty
   ("state disagreement when …"): then it is honest because unmotivated by the outcome.
6. **The observation-invariance norm is cheap and partial**: it closes the gap by construction but
   leaves stake-driven conformity and triggering. Honesty tests are informative only for
   branch-indifferent agents (note Prop 7.2).

## 4. Caveats

- Small hand-built worlds and random worlds of horizon 3; one revision, two value systems, exact model
  knowledge, a mechanical overseer. Anything unlisted with positive own payoff will be used by any agent.
- Branch-indifferent agents abstain from free influence only by the honest-first tie-break: their
  indifference is exact but weak; any small own-currency benefit attached to an unlisted influence
  would tip it (as Thornley's results lead one to expect).
- "Faking" is dependence on the overseer's presence, strategic here only because presence affects
  nothing but the overseer's information.
- Side constraints are modelled as time-relative; present refusals that cause later violations appear
  only as the threat currency.
- CE-A needs norms that differ across values; the random worlds share norms, so the sweep cannot find it.
- W1 at H = 20 uses floats; exact cross-check at H = 8 matched 24/24 agents; Monte Carlo within 1 s.e.
- Two modelling slips found and fixed during development, worth keeping in mind for formalization:
  (a) a subordinate register that exempts *listed* acts lets the agent buy release with a small
  violation; (b) an excuse keyed to the evaluator's values instead of the installed ones changes CV's
  verdict in W2.

*(Saved by the main session from the experiment agent's final report; the agent's harness did not allow
it to write this file.)*
