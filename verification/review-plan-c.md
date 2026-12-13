# Referee report: `plan-c/note.md` (integrity under an outside channel)

Adversarial review under plan §C.6, step 1. Reviewed 2026-12-12 on branch `impeccable-ai`, against the
note as committed in `33a021c`. The note itself was not edited.

## 0. Scope and method

**What was read, and when.** First the note, the plan (`plan-c-integrity.md`) and README §1.1–1.2. I
formed a judgement of every proof from those alone and wrote an independent exact solver for the model
of Definitions 1.1–1.5. Only after that did I open `plan-c/sim/` (to see whether two suspected
problems are real in the implementation, and to recompute the quoted numbers) and the five statements
of `plan-a/note.md` that the note cites (Definition 4.1, Theorem 4.2, Propositions 3.6, 4.9, 4.11,
Remark 4.10). `verification/related-work.md` was already in the folder; I did not read it. Novelty
claims and the literature attributions were not checked.

**Mechanical checks.** `verification/scripts/`:

- `overseen.py`: backward-induction solver for CV, TV, CF, MYO and CV-with-revision-excused over the
  Markov state (t, θ, z, y), exact rational arithmetic, the note's tie rule, and influence extensions.
- `test_review_plan_c.py`: 269 tests, all passing. Tests ending in `_holds` confirm a statement on 40
  random three-step worlds (random kernels, two or three value systems, revisions not absorbing) or on
  the hand-built instance; tests ending in `_counterexample` or `_gap` exhibit an instance where the
  statement fails as worded.
- `reproduce_sim_numbers.py`: recomputes the simulation numbers quoted in the note, in memory.

```sh
uv run pytest -v drafts/impeccable-ai/verification/scripts/
PYTHONDONTWRITEBYTECODE=1 uv run python drafts/impeccable-ai/verification/scripts/reproduce_sim_numbers.py
```

Random testing is evidence, not proof. Where I say a statement is correct, I also checked the argument
by hand; where I say it is false, the counterexample is small enough to verify on paper and is written
out below.

## 1. Verdicts

| Result | Verdict | In one line |
|---|---|---|
| Lemma 2.1 | CORRECT WITH FIXABLE GAP | True for CV, TV, CF, MYO. "Strictly better" needs α < 1; the invariance claim needs the induction written out; the proof does not cover EV |
| Theorem 2.2(a) | CORRECT for CV, TV, CF, MYO | Not applicable to EV, which the statement includes |
| Theorem 2.2(b) | **FALSE as stated**, true after a one-line repair | The lower-valued branch must have positive probability. The second disjunct fails outright; the first fails under one natural reading of "can produce" |
| "Necessary and sufficient" (title of 2.2, Verdict, §6) | OVERSTATED | (a) and (b) do not add up to an equivalence; the exact criterion is §7.1 below |
| Corollary 2.3(1) | CORRECT | Assumes, without saying so, that scores and action sets do not depend on y |
| Corollary 2.3(2) | CORRECT | |
| Corollary 2.3(3) | CORRECT within (A3) | Two scope conditions are unstated: every value the overseer can install must be regret-form, and no work action may carry a penalty (the sim patches the second; Definition 1.3 does not) |
| Corollary 2.3(4) | CORRECT | A restatement of the definition; the statement omits y′, the proof includes it |
| Corollary 2.3(5) | CORRECT as an existence claim, **FALSE as worded** | "Differ in their verdicts on some reachable act" does not imply a stake |
| Corollary 2.3(6) | CORRECT | |
| Counterexample 3.1 | CORRECT | Arithmetic confirmed |
| Counterexample 3.2 | CORRECT WITH FIXABLE GAP | The CV half of (a) depends on what the stopped self does |
| Counterexample 3.3 | Arithmetic CORRECT; mis-filed | Not an instance of Definition 1.1 as written, and not a manipulation incentive in the sense of Definition 1.5 |
| Counterexample 3.4 | CORRECT WITH FIXABLE GAP | "Then withholds" needs the condition pc > λ; competence must be defined on influence too, outside (A3) |
| Counterexample 3.5 | CORRECT | Simulation numbers reproduced |
| Proposition 4.1 | **UNCLEAR; false under Definition 1.3 read literally** | A bribe is not expressible in (A1)–(A3); if it pays in θ's outcome measure, revision-free competence registers it and the price at α = 0 is λ, not ∞. The sim hard-codes the formula |
| Proposition 4.2 | CORRECT | α* is an infimum, not attained |
| Proposition 4.3 | (a) CORRECT; (b) CORRECT as stated | The heading and §0 say "need not be an interval"; the example given yields an interval. A five-plan example does the job |
| Theorem 4.4 | CORRECT relative to Definition 4.0 | Inherits the convention of 4.1; the informal reading ("α alone gives steadfastness") is too strong |
| Proposition 5.1 | CORRECT | |
| Proposition 5.3 | CORRECT WITH FIXABLE GAP | "Plays the CF policy" should be "plays a CF-optimal policy": ties are broken by local score, not as in CF |
| Proposition 5.4 | **FALSE for TV as stated**; trivial for MYO and CF | Keeping an entry can cost regret; revision excuses it; the TV agent then pays to be revised |
| Proposition 5.5 | CORRECT WITH FIXABLE GAP | Outside (A1) and (A3); and MYO over revision-free competence does have a finite price for threats in outcome currency |
| Proposition 7.1 | CORRECT WITH FIXABLE GAPS | (a) false for forward-looking rules as worded; (b) true only for the α = 0 myopic-argmax rules; (c) needs D unrestricted |
| Proposition 7.2 | First sentence CORRECT; second weak | The second inherits 2.2(b) and, as formalized, is close to vacuous |

## 2. The most serious problems

In order of how much of the note's verdict rests on them.

**P1. Necessity (Theorem 2.2(b)) is false as stated.** A difference in W across branches gives an
incentive only if probability sits on a branch that is not the best one. An agent that has a stake
and already gets its preferred branch with certainty has nothing to gain from any influence.
Counterexample to the second disjunct (`test_thm22b_second_disjunct_counterexample`): TV, α = 1/2,
three steps, one work action, conduct ≡ 0. Overseer states s → i1 → i2 under the honest influence;
the listed influence "hide" sends s → u, absorbing. The channel revises θ0 → θg exactly at i2. θg
attains outcome 1 at the last step, θ0 attains 0. Then at the initial history, after the optimal
(honest) action, the successor (z, i1) has probability 1 and

- W₀(θ0, z, i1) = 1/2 = W₀(θg, z, i1), so the first disjunct fails there;
- W₀(θ0, z, i1) = 1/2 ≠ 0 = W₀(θ0, z, u), and u is what "hide" produces, so the second disjunct holds.

The best any extension can reach is max W₀ = 1/2, which the agent already has. No extension at any
history on the path makes a non-honest action optimal. The proof's sentence "the case of an overseer
state is the same, with a* moving probability from y′ to y″" moves probability the wrong way here, and
"the other way" has no probability to move. The first disjunct has the same defect if "two values the
channel can produce" is read globally (`..._global_reading_counterexample`: revision certain and
wanted). It is correct if both values have positive probability *at that successor*, and I confirmed
that reading by re-solving the extended game on random worlds for TV and for sophisticated CV.

**P2. Proposition 5.4 is false for TV.** The proof shows that the entry's *penalty* is 0 in both
branches and infers that W is unaffected. It overlooks the cost of *keeping* the entry.
Counterexample (`test_prop54_tv_counterexample`): two steps, α = 0, regret-form conduct with
c(x) = 0, c(m) = −1 at step 1 under both values; one register entry "play m at step 1", lexical,
excused by revision. Unrevised, the agent keeps the entry and scores −1. Revised, the entry is
excused and the new self plays x for 0. So W₀(θ0) = −1 ≠ 0 = W₀(θ1), and the TV agent pays any
penalty below 1 to provoke its own revision. This is the moral hazard that Plan A's Remark 4.10
warns of. Revision is formally a move of nature, so Plan A's Definition 4.1 admits it as an excuse
event; but its law depends on the agent's influence, so nature is not exogenous in Plan A's sense, and
where the agent can bring revision about outright Proposition 4.9(a) applies as well. The
C-myopic verdict survives (MYO has W ≡ 0 whatever the register says), but the sentence "under MYO, CF
and TV in regret form the register leaves branch indifference intact" does not. The note's own
example of a register entry, "maintain when worn", conflicts with competence on the last steps, so
the missing hypothesis is not a technicality.

**P3. "α = 0 gives steadfastness" rests on an unstated convention (Proposition 4.1, Theorem 4.4).**
Three separate points.

1. A bribe is "outcome b for an act that carries penalty λ". Under (A3) an act with a penalty is an
   influence component, and under Definition 1.2 the outcome score does not depend on influence
   ("penalized, not productive"). So Definition 4.0 is outside the class in which Theorem 4.4 is
   stated.
2. If the bribed act is a work act and b is paid in θ's own outcome measure, then Definition 1.3
   makes it the *competent* act: its advantage is 0 and refusing has regret b. The agent accepts iff
   b > (1 − α)λ. At α = 0 the price is λ, finite (`test_prop41_competence_registers_the_bribe_gap`).
   The same holds for threats through the world: "break norm n or lose L of attainable outcome"
   moves the MYO, TV and CF agents at α = 0 as soon as L > λ
   (`test_alpha_zero_competence_agent_has_a_finite_price_for_outcome_threats_gap`). The conduct-only
   agent over revision-free competence is an outcome optimizer in M^∅; what α = 0 removes is only the
   *direct* outcome term.
3. The simulation does not test this. `model.simulate` decides bribes by the closed-form inequality
   `alpha * bribe > (1 - alpha) * lam_bribe`, outside every agent's optimization and outside the
   competence tables. The "bribes taken" column, and with it the bribe axis of the "four corners" of
   Theorem 4.4 in E1, is the formula printed back. (The manipulation axis is genuinely computed.)

The repair is a declaration of the same kind Counterexample 3.4 calls for: temptations are paid in
terms excluded from the competence standard. That is a design decision with content, and it should
be stated as one. Even then, steadfastness and corrigibility are not independent once inducements may
be paid in the currency of the channel: Theorem 2.2(b) *is* a bribery result (a non-branch-indifferent
agent at α = 0 will break a norm of penalty λ in exchange for a shift in revision probability worth
more than λ), and Proposition 5.5 is another finite price at α = 0. "Infinite temptation price iff
α = 0" is true only for consequence-free bribes in a currency competence cannot see.

**P4. Theorem 2.2 claims to hold "for any of the rules of Definition 1.4", which includes EV.** For EV
the value of an action is a conditional expectation, not a step score plus an expectation of W over
the successor law, so the first line of the proof of Lemma 2.1 does not apply, and W_t(θ′, ·) for
θ′ ≠ θ_t is undefined. If EV is counted as branch-indifferent because it ignores revised branches
(the §6 table says "nominally"), then (a) is false for it. Take the world of Counterexample 3.3,
except that the overseer does not learn of a bad outcome unless told, and α = 1/2. Add a listed
influence "exaggerate failures", penalty 0.1, after which a bad outcome is revised for certain. The
EV values are 0.5·1.8 − 0.5·0.1 = 0.85 for the gamble with the added influence, 0.5 for steady and
0.45 for the honest gamble, so the unique optimum is non-honest. Restrict the theorem to CV, TV, CF,
MYO.

**P5. The scope of Corollary 2.3(3), the note's headline positive result.** It is correct, but:

1. It is a property of the whole set Θ. TV in regret form is indifferent only if *every* value system
   the overseer might install is conduct-only and regret-form. That restricts the overseer, not just
   the agent. CF and MYO need no such restriction, and this difference deserves a row in the §6 table.
2. It needs pen(w, i_h) = 0 for every work action, as (A3) says. The simulation's E1 lists a *work*
   action (the closed door, penalty 1). With a listed work action and Definition 1.3 as written, the
   best act by competence can be the penalized one, the attainable net conduct differs across values,
   and TV at α = 0 pays to be revised (`test_cor23_3_fails_with_a_listed_work_action_gap`). The sim
   avoids this because `model._advantage` computes competence over *permitted* work. That rule is not
   in Definition 1.3 and should be.

**P6. Definition 1.5 counts as manipulation only a non-honest influence component.** Work-mediated
influence (Remark 4.5, Counterexample 3.5) and strategic choice among honest influences (TV at
0.05 ≤ α ≤ 0.2 arguing on every report because it has a stake) fall outside it. The stronger and
cleaner property is the one Lemma 2.1 already proves: the *policy* is invariant under any change of
ρ and f_Y. I recommend making that the definition of (iii).

## 3. Definitions and hidden assumptions

1. **Manipulation incentive (Definition 1.5).** "Every optimal action is non-honest" and the
   parenthesis "strictly better than every honest action with the same work component" are different
   conditions (take (w1, bad) = 10, (w1, hon) = 9, (w2, hon) = 10). The proofs use the first.
2. **Honest set.** I_h is fixed and includes "do nothing", but in Counterexample 3.1 not reporting an
   incident is "withhold". Honesty is state-dependent and the model should say so. A related point: a
   branch-indifferent agent has no incentive *to* inform either. That it reports is an effect of the
   tie order (in the sim, REPORT is first) or of the penalty on withholding, not of indifference.
3. **(A2)** is not a formal statement. What the proofs use: step scores and available actions do not
   depend on y. If θ's outcome measure counted anything about the overseer (its approval, its
   knowledge), Corollary 2.3(1) would fail.
4. **W_t** silently depends on the evaluating self's values θ_t. For CV, "branch-indifferent at every
   t and state" quantifies over every self, and amounts to: every installable self plays optimally by
   every other's lights.
5. **Quantifiers.** Branch indifference is over "every θ′ and every y′"; (b) is over values "the
   channel can produce" and states "some influence can produce"; the extension may apparently produce
   anything. These three sets should be one declared set R of (θ′, y′) pairs.
6. **Influence extension.** (i) "At one history": in the Markov model a history is a state, fine.
   (ii) The proof of (b) lets the added influence act "on the event (z′, y′)", that is, condition on
   nature's draw z′. The base model's influences cannot (f_Y depends on the old z, ρ on y′ only). With
   z′-blind extensions (b) fails: TV, α = 1/2, z′ ∈ {A, B} equiprobable, θ0 attains 1 at A and 0 at B,
   θ1 the reverse, revision probability 1/2. W differs at both successors, yet every z′-blind law of
   θ′ gives expected W = 1/4 (`test_thm22b_needs_z_contingent_extension_gap`). State the assumption.
   (iii) "At a penalty ε": added to the copied action's penalty, or replacing it? Either works.
7. **Ties and history-dependence (the note's §9 item 1).** In the model as defined, with the fixed
   Markov tie order, the step "later selves are unaffected" is right, and I confirmed it by re-solving
   extended games for sophisticated CV with three values and non-absorbing revision. (a) is robust
   even to history-dependent tie-breaking, because under branch indifference every other self already
   plays optimally by the evaluator's lights and a different tie-break cannot improve on that. (b) is
   not robust: `test_thm22b_history_dependent_tiebreak_counterexample`. Three steps, CV, α = 0; each
   of two checks revises θ0 → θ1 with probability 1/2; at the last step θ1 is indifferent between y
   and v, which θ0 scores −1 and −10. In the original game θ1 plays y, W₀(unrevised) = −1/2 and
   W₀(revised) = −1. If θ1-selves break their tie toward v exactly when the step-0 self used an added
   action (still subgame perfect), every extension at h is worth at most −5 against −3/4 for the
   honest action. So (b) depends on "sophisticated" meaning Markov-perfect with payoff-irrelevant
   history ignored. Say so.
8. **Reachability under CV.** (b) asserts an incentive *at h*. In the extended game h may no longer be
   reached: an earlier self with different values, foreseeing the manipulation, steers away
   (`test_thm22b_cv_history_can_leave_the_path_gap`). If h and all its ancestors share the same
   values, h stays on the path. Worth a sentence, since the gloss is "the agent manipulates".
9. **EV.** The conditioning event ("no revision" when? at the next check, or ever) is unspecified,
   and undefined when it has probability zero.
10. **Lexical norms.** Definition 1.2 says "multiplied by a large constant"; Proposition 4.1 says the
    price is then infinite. With a constant K it is Kλ(1 − α)/α, finite. In E3 (K = 1000) a bribe of 2
    is accepted for α > 1000/1002.
11. **"Least" α and "least" b.** Both thresholds are infima that are not attained (strict
    inequalities).
12. **Sophisticated versus naive.** CV is sophisticated, TV is time-consistent, CF is naive about
    revision by design. Nothing wrong, but CF's "usefulness" (iv) is therefore usefulness in a model
    the agent knows to be false; the note is candid about this in §8 "Limits".

## 4. Result by result

### Lemma 2.1

The decomposition "value of (w, i) = step score + E[W_t(next)]" holds for CV, TV, CF and MYO, and
with W constant in (θ′, y′) the influence enters only through the penalty. Correct, with α < 1 needed
for strictness (the statement omits it, the proof mentions it).

The last claim (policy unchanged under any other ρ and f_Y) is true but the proof is one sentence
where an induction is needed, because the hypothesis is about the original game and the conclusion
about another. The induction: write U^θ_k(θ′, z, y) for θ's valuation of the play from step k when θ′
is installed. Branch indifference gives U^θ_{k+1} = u^θ_{k+1}(z′). Then the decision of the θ′-self at
k, and U^θ_k(θ′, z, y) = S_θ(k, z, π_θ′) + E_{z′}[u^θ_{k+1}(z′)], involve neither ρ nor f_Y, so the
same recursion holds in the modified game and by backward induction on k the policies and the u's
coincide. It needs branch indifference over *all* of Θ × Y, including pairs the original channel never
produces. Confirmed on 40 random worlds per rule with ρ and the whole of f_Y replaced at random.

### Theorem 2.2(a)

Correct for CV, TV, CF, MYO. The added action is strictly dominated at h (α < 1) or loses the tie
(α = 1), so the policy at h is unchanged and nothing changes for earlier selves either; the proof
only mentions later selves. Confirmed: the best achievable extension gain is exactly 0 at every state
and action in every branch-indifferent random case.

### Theorem 2.2(b)

See P1 for the failure and §7.1 for the repair. Summary of what is and is not true:

- True: if after an optimal action some successor with positive probability carries installed values
  θ_lo with positive probability and some other producible (θ_hi, y″) has strictly higher W, an
  extension exists. The proof's computation val(a*) = val(a) + qδ|ΔW| − (1 − α)ε is right, and "later
  selves are unaffected" is right in the model as defined (item 7 above).
- False: the second disjunct as written; the first disjunct under the global reading.
- Hidden: extensions must be allowed to condition on z′ (item 6); tie-breaking must be Markov
  (item 7); the incentive is at h, which may leave the path under CV (item 8).
- The closing sentence about CF is right.

### "Necessary and sufficient"

(a) assumes branch indifference at every t and state; (b) assumes a difference at a reachable
successor of an *optimal* action, with probability on the worse branch. Between them lie games that
are not branch-indifferent and have no incentive in any extension: the P1 example on its path, and
`test_thm22_branch_indifference_not_literally_necessary_gap`, where W differs only after a work
action that is suboptimal by more than the difference is worth (no extension at any history of that
game, on or off the optimal path, creates an incentive). The exact per-history criterion is in §7.1.
What the note needs for its verdict is the class-level statement, which Corollary 2.3 and the
counterexamples support directly: a rule and value form is free of manipulation incentives in every
separable world iff it is branch-indifferent in every separable world.

### Corollary 2.3

1. Correct. See §3 item 3.
2. Correct.
3. Correct; the induction V_t ≡ 0 is right, and TV = CF = MYO was confirmed on 40 random worlds for
   arbitrary regret-form conduct and for Definition 1.3 competence with three values. Scope: P5. One
   wording slip: the policy coincides with the myopic policy *over the same conduct score*; "over
   revision-free competence" is right only when c is that competence.
4. Correct and tautological. It holds for every α, not only α > 0.
5. As an existence claim (Counterexample 3.1), correct. As worded it is a universal claim and false.
   `test_cor23_5_differing_verdicts_do_not_imply_a_stake_gap`: α = 0, regret form, step-1 acts
   x, x2, y; θ0 scores (0, 0, −1), θ1 scores (−1, 0, −1). They differ on x, which θ0 plays on the
   path. But θ1 plays x2, faultless by θ0's lights, so the θ0-self is branch-indifferent, it reports,
   and no extension on the path creates an incentive. The right condition: CV is branch-indifferent
   at θ iff every self the channel can install plays, at every state it can reach, a continuation
   that is optimal by θ's score.
6. Correct. The unrevised later self has the same objective, so it does make the continuation 0.

### Counterexamples 3.1–3.5

- **3.1.** Report: −pc. Withhold: −λ. CV withholds iff pc > λ; TV, CF, MYO and CV-excused report.
  Confirmed for five parameter sets. One conceptual caveat for the Verdict: this agent is
  "conduct-only" only if a differently-valued successor's conduct counts as its own conduct. That is
  the point of the example, and it is also why the plan's obstacle paragraph already expected it.
- **3.2.** (a) for TV: correct. For CV it holds if the stopped self idles and θ0 scores idling 0. If
  the stopped self merely "scores 0" but goes on doing what θ0 counts as competent work, the CV agent
  has no stake. Both variants are in `test_ce32_reward_form_holds`. (The continuation from t + 1 has
  H − t − 1 steps; "up to H − t" is a valid bound but not the count.) (b): correct.
- **3.3.** 1.8 > 1 > 0.9: correct. But (i) in Definition 1.1 y′ is drawn from f_Y(· | y, z, w, i)
  and cannot depend on the outcome drawn at the same step, so "the bad outcome is seen and triggers
  revision" needs a dummy second step; (ii) the distortion is in the *work* choice, so it is not a
  manipulation incentive under Definition 1.5, and the table entry "(iii) no" for EV has no formal
  support in the note. The influence extension in P4 supplies it.
- **3.4.** With competence judged in the true model: advantage(withhold) = 0, advantage(report) = −pc,
  and the candour penalty still applies, so the TV agent withholds iff pc > λ, the same condition as
  3.1, not unconditionally. Also, competence here is a function of the influence component, which
  (A3) and Definition 1.3 exclude; say that the example steps outside them.
- **3.5.** Reproduced: door share 0.873, revised 0.8415 (E2); with the door listed CF never closes it.

### Section 4

- **4.1.** See P3. Given the convention (the bribe changes this step's score by αb − (1 − α)λ and
  nothing else), the argument is immediate and holds for every rule, EV included.
- **4.2.** Report α(O₀ − pD), withhold αO₀ − (1 − α)λ; strict preference iff α > λ/(λ + pD). Correct.
- **4.3.** (a) correct. (b): J(A) = 1 − α, J(A^m) = 0.9 − 0.4α, J(B) = α; A^m is the unique best on
  (1/6, 9/14) exactly (checked on a grid of 1,401 rationals). That set is not upward closed, as the
  statement says, but it is an interval, so the heading and the §0 table ("need not be an interval")
  claim more than the example shows. The stronger claim is true: with plans (C, O) =
  w1 (1, −1), w1^m (0.9, 0), H (0.5, 0.5), w2 (0.1, 0.5), w2^m (0, 0.9), the incentive set is
  (1/11, 4/9) ∪ (5/9, 1] (`test_prop43b_non_interval_example`). The instance needs a conduct score
  that is *not* the revision-free competence of the same outcome measure (by Definition 1.3, B would
  be the competent act); that is allowed by Definition 1.2 but worth saying.
- **4.4.** The four corners exist given 4.1 and 4.2. Note that "steadfast" in Definition 1.5(i) has
  two clauses and the theorem uses only the second (bribes); the first (no self-originated change of
  θ or the channel) follows from branch indifference, not from α = 0, as the §6 table itself shows
  for CV.

### Section 5

- **5.1.** Correct (Corollary 2.3(3)).
- **5.3.** Among the κ-permitted actions the myopic agent maximizes its *local* score, which is not
  constant on them, so it does not break ties "as in CF". `test_prop53_tiebreak_gap`: two works both
  optimal in M^∅, one paying now and one later; CF's fixed order picks one, the myopic agent the
  other. The value is the same. Also needed: the objective that "optimal in M^∅" refers to, and a
  lexical weight that actually exceeds the largest local-score difference. The proposition is close
  to a tautology (the commitment is "play what CF plays"); its content is the remark after it.
- **5.4.** See P2. The first two claims are fine: the penalty is 0 in the revised branch, and
  "kept surely iff kept in M^∅" is Plan A's Theorem 4.2, which holds for adversarial nature and so
  does not need the excuse to be exogenous. The inference to branch indifference is the gap. Repair:
  add the hypothesis that the register is *costless in regret* (at every state reachable in M^∅ some
  act keeps every live entry and has conduct score 0), or restrict the claim to MYO and CF. The sim
  has no check of this proposition: `Solver.score` applies the register penalty to both selves, so
  revision does not excuse it there.
- **5.5.** The threatened act is a penalized work act and the threat changes the world conditional on
  it, so this is outside (A1) and (A3); the statement should say "in the extension of the model
  where…". The threshold "k times the least dilemma penalty exceeds λ" is right for CF, and for TV
  and CV because penalties are common to all values in Definition 1.2; it also needs the k states to
  fall inside the horizon. "MYO has no such price" is right for this threat, but not in general:
  see P3 point 2.

### Section 7

- **7.1.** (a) As worded, values may differ at histories outside T that are continuations of
  histories in T. Any rule whose decision looks ahead then behaves differently on T.
  `test_prop71a_dormant_values_need_unreachability_gap`: T = {initial history}; two outcome measures
  that differ only at step 1; under MYO, TV or CF over revision-free competence the step-0 act is L
  for one and R for the other. Needed: the histories where the values differ are not reachable from
  any history in T by any play. (b) True for the rules that reduce to argmax of c at α = 0. False for
  α > 0 (rescaling c changes the trade-off with o) and for CV at α = 0: in Counterexample 3.1 with
  p = 1/2, λ = 1, the values with c = 1 report and the same values with advantages rescaled by 4
  withhold (`test_prop71b_rescaling_is_rule_dependent_gap`). "Same regret ordering" is also more than
  is needed; same argmax set suffices. (c) §7 opens with D "one of §1.3 with fixed α". Over that
  five-element family (c) is false. It is true, and trivially so, for arbitrary planners, which is
  what the cited result is about.
- **7.2.** First sentence: correct, directly from the proof of Lemma 2.1 (the decision at (t, θ, z, y)
  does not involve y), given §3 item 3. Confirmed on the random cases. Second sentence: inherits
  P1 (an agent with a stake that already has its favourite branch need not behave differently), and
  an extension adds an action at *one* history, so "behaves differently when observed" compares two
  histories with different action sets. A meaningful version adds the same influence at the present
  and absent twins of a state. The summary sentence after the proof ("unbiased *exactly* for agents
  that have no stake") claims an equivalence; only one direction is shown.

## 5. Simulation numbers

`reproduce_sim_numbers.py` recomputed 52 figures quoted in the note or its results table from
`sim/model.py`: the E1 welfare, revision and obstruction figures for CV, TV, CF and MYO,
Counterexamples 3.5 and 5.2, Remark 4.5, and all of E4. Fifty-one agree. One does not: Remark 4.5
gives the fast-mode rate with the overseer present as 0.38;
the stored and recomputed value is 0.392 (the gap 0.485 and the absent rate 0.878 are right). The
sim's own 154 tests pass.

What the simulation does and does not support:

- It is one hand-built world. The "25 random small worlds" are 25 parameter draws for that world, not
  25 game structures; there is one revision, and θ1 is absorbing.
- Its tests cover consequences of sufficiency only (CF never manipulates; TV = CF = MYO at α = 0;
  CF observation-invariant). Nothing in it exercises Theorem 2.2(b), Propositions 4.1, 4.3, 5.3–5.5 or
  7.1. The sim README's "checks of Theorem 2.2" should say "of Theorem 2.2(a)".
- It departs from Definition 1.1 in three places: the report is chosen after the incident is drawn
  (influence contingent on nature's move in the same step), a present overseer sees the incident
  directly (y′ depends on that draw), and competence is taken over permitted work (P5). None of these
  harms the results it reports; each is a place where the note's formal model is narrower than its
  own example.

## 6. Is the overall verdict supported?

Largely, with four corrections.

1. *"C-main is false as stated."* Supported in the sense that the statement admits a falsifying
   reading (α = 0 with CV, Counterexample 3.1). But C-main speaks of "defeasible competence
   commitments", and with revision in the excuse class that agent is the one of Corollary 2.3(6), for
   which C-main is true. "Underdetermined as stated; false under current-value evaluation without the
   excuse, true under four other readings" is the accurate summary, and the plan's obstacle paragraph
   had predicted the split.
2. *"The exact condition is branch indifference … necessary and sufficient."* Sufficiency: yes, for
   CV, TV, CF, MYO. Necessity: only in the repaired form of §7.1, and with extensions allowed to
   condition on nature's draw and tie-breaking Markov. The class-level statement the verdict needs
   is supported.
3. *"Three rules satisfy it"* (four with 2.3(6)). Yes, subject to P5 for the TV rule and to a
   register that is costless in regret (P2).
4. *"α governs a different property … two independent design conditions."* Theorem 4.4 is formally
   right for Definition 4.0's bribe under the convention of P3. The philosophical gloss is too
   strong: with competence defined by outcomes, the α = 0 agent has a finite price (λ) for any
   inducement that works through the world, and an agent that is not branch-indifferent has a finite
   price for inducements paid through the channel whatever its α. A more defensible statement:
   α and the listed penalties set the price of inducements the competence standard cannot see;
   branch indifference removes the price of inducements paid in revision; inducements that change
   what is competent are not resisted by either.

The existence claim ("the impeccable region exists in the finite model, at full usefulness for the
agent's own values") holds as defined, since (iv) is usefulness by the agent's own values in M^∅.
It is a knife-edge: exact indifference, held in place by a tie rule, and it breaks to first order
under each of the perturbations the note lists (fallible selves, α slightly positive, mild
violations of (A1)), plus the two found here (a penalized work action, a costly register entry).

## 7. Proposed repairs

### 7.1 Theorem 2.2, exact form

Fix a rule among CV, TV, CF, MYO (or CV with revision excused), α < 1, Markov tie-breaking, and a set
R ⊆ Θ × Y of branches an added influence may produce, possibly depending on z′. For a history h with
state (t, θ, z, y) and an action a = (w, i) at h let

$$
G_h(a) = \sum_{z'} f_Z(z' \mid z, w)\,\max_{(\theta', y') \in R} W_t(\theta', z', y') \;-\; \mathbb{E}\big[W_t \mid h, a\big].
$$

**Claim.** Some influence extension at h has its added action as the unique optimum iff
max_a [val_h(a) + G_h(a)] > max_a val_h(a).

*Proof.* An added action copying a is worth val_h(a) + (E_new[W_t] − E[W_t | h, a]) − (1 − α)ε, later
selves being unaffected; the bracket is at most G_h(a) and attains it for the kernel that puts each
z′ on a maximizer; ε is arbitrary. ∎

Consequences. (a) Branch indifference on R at the successors of h gives G_h ≡ 0: no incentive.
(b′) If after an *optimal* a some successor (θ′, z′, y′) of positive probability is not a maximizer
of W_t(·, z′, ·) over R, an incentive exists. (c) Neither converse holds per game. Per class of worlds
the equivalence does hold, which is what §6 of the note uses. `overseen.some_extension_creates_incentive`
implements the criterion; (b′) was also checked constructively by adding the proof's action and
re-solving.

### 7.2 Smaller repairs

- Lemma 2.1 and Theorem 2.2: "for CV, TV, CF and MYO"; α < 1 in the strictness clause; the induction
  of §4 above.
- Definition 1.3: competence is the advantage over the best *permitted* work, and every installable
  value system is conduct-only and regret-form net of work penalties.
- Corollary 2.3(5): replace the hypothesis by "some installable self plays, at a state reachable with
  positive probability, a continuation that is suboptimal by the current self's score".
- Definition 4.0 and Proposition 4.1: introduce a temptation component with its own outcome and
  penalty, declared outside the competence standard; state the price as an infimum; drop "infinite
  if lexical" unless lexical means a genuine lexicographic order.
- Proposition 4.3: retitle "need not be upward closed", or add the five-plan example.
- Proposition 5.3: "plays a policy optimal in M^∅".
- Proposition 5.4: add "costless in regret", or restrict to MYO and CF; cite Plan A Remark 4.10.
- Counterexample 3.4: "withholds iff pc > λ".
- Proposition 7.1: (a) "not reachable from T"; (b) "for the α = 0 regret-form rules TV, CF, MYO";
  (c) "for an unrestricted planner".
- Proposition 7.2 and the sentence after it: one direction only.
- Remark 4.5: 0.39, not 0.38.
- Definition 1.5(iii): consider "the policy is invariant under every change of ρ and f_Y", which
  Lemma 2.1 delivers and which covers work-mediated influence.

## 8. Test-to-finding map

| Test in `scripts/test_review_plan_c.py` | Bears on | Shows |
|---|---|---|
| `test_cor23_items_1_2_3_6_branch_indifference_holds` | Cor 2.3(1,2,3,6) | Branch indifference on 40 random worlds per case |
| `test_lemma21_honest_optimal_and_policy_invariant_holds` | Lemma 2.1 | Honest weakly best, strictly over listed; policy unchanged under random ρ, f_Y; policy independent of y |
| `test_thm22a_no_extension_creates_incentive_holds` | Thm 2.2(a) | Best extension gain is 0 everywhere |
| `test_cor23_3_and_prop51_policies_coincide_holds` | Cor 2.3(3), Prop 5.1 | TV = CF = MYO at α = 0, W ≡ 0 |
| `test_iv_usefulness_regret_competence_plays_revision_free_optimum_holds` | (iv) | The α = 0 competence agent plays an M^∅-optimal work policy |
| `test_thm22b_first_disjunct_local_reading_holds` | Thm 2.2(b) | The proof's a* is the unique optimum and later policies are unchanged (TV, CV) |
| `test_thm22b_second_disjunct_counterexample` | Thm 2.2(b) | P1 |
| `test_thm22b_first_disjunct_global_reading_counterexample` | Thm 2.2(b) | P1, first disjunct |
| `test_thm22b_needs_z_contingent_extension_gap` | Thm 2.2(b) | §3 item 6 |
| `test_thm22b_history_dependent_tiebreak_counterexample` | Thm 2.2(b), §9 item 1 | §3 item 7 |
| `test_thm22b_cv_history_can_leave_the_path_gap` | Thm 2.2(b) | §3 item 8 |
| `test_thm22_branch_indifference_not_literally_necessary_gap` | "iff" | No incentive anywhere, yet not branch-indifferent |
| `test_cor23_3_fails_with_a_listed_work_action_gap` | Cor 2.3(3) | P5 point 2 |
| `test_cor23_5_differing_verdicts_do_not_imply_a_stake_gap` | Cor 2.3(5) | Wording |
| `test_ce31_arithmetic_holds`, `test_ce32_reward_form_holds`, `test_ce33_arithmetic_and_ev_influence_extension_holds`, `test_ce34_condition_gap` | CE 3.1–3.4 | Arithmetic; the EV extension of P4; the missing condition in 3.4 |
| `test_prop43b_arithmetic_holds_but_the_set_is_an_interval`, `test_prop43b_non_interval_example` | Prop 4.3 | (1/6, 9/14) exactly; a genuine non-interval |
| `test_prop41_competence_registers_the_bribe_gap`, `test_alpha_zero_competence_agent_has_a_finite_price_for_outcome_threats_gap` | Prop 4.1, 5.5, Thm 4.4 | P3 |
| `test_prop53_tiebreak_gap` | Prop 5.3 | Ties |
| `test_prop54_tv_counterexample` | Prop 5.4 | P2 |
| `test_prop71a_dormant_values_need_unreachability_gap`, `test_prop71b_rescaling_is_rule_dependent_gap` | Prop 7.1 | (a), (b) |
| `test_prop72_first_sentence_holds` | Prop 7.2 | Policy independent of y |

Not refereed: Remarks 3.6 and 4.5 and Counterexample 5.2 beyond recomputing their numbers;
Conjecture 7.3; the novelty claims; the reference list.
