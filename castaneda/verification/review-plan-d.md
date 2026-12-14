# Referee report: `plan-d-oversight/design.md` (protecting oversight without a stake)

Adversarial review, 2026-12-13, against the memo as committed in `75610b2`, including its three
"Revised after the numeric study" notes. The memo was not edited. Nothing was committed.

## 0. Scope and method

**What was read, and when.** First the memo and the parts of `plan-c/note.md` it relies on
(Definitions 1.1–1.5, Lemma 2.1, Theorem 2.2, Corollary 2.3, CE 3.1–3.5, Propositions 5.3–5.4). I
judged every proof and every "proved"/"checked" label from those alone and wrote an independent exact
solver. Only then did I open `plan-d-oversight/experiments/findings.md`, `mini.py`, `worlds.py`,
`test_claims.py` and parts of the experiment code (§5 below). `verification/review-plan-c.md` was
skimmed at the end for its section layout only.

**Out of scope.** Citations and literature attributions were not checked. No proof in the memo depends
on a theorem imported from the external literature (Krakovna et al., Turner et al., Hudson and Thornley
are used to describe designs, not as premises). The one external statement that a *check* leans on,
"(b) fails, and the source says so" in §2.9, was spot-checked: Thornley (2025) §9.1 is titled
"Accidental resistance" and opens with the Paperclip Factory case, as the memo says. The imported
internal results are Plan C's Theorem 2.2(b) (used in Propositions 2.2 and 2.4), Lemma 2.1 (Proposition
2.11(i)) and Proposition 5.4 (the register); what each needs is discussed where it is used.

**Mechanical checks.** In `verification/scripts/`:

- `review_plan_d.py`: exact (Fraction) solver for the overseen game with an apparatus. It has several
  capacities, a standard apparatus, the filter of Definition 1.3 and two variants proposed below
  (`robust`, `perstep`), plans K0, K1, K2, the lexicographic score of Definition 1.4, MYO and a full TV
  backward induction over $(t, z, q, \theta)$ with revision and apparatus moves, and capacity accounting
  in $M^{ph}$, in the true game and under open-loop move sequences. It imports nothing from
  `plan-d-oversight/`.
- `test_review_plan_d.py`: 25 tests, all passing. `*_holds` confirm a statement; `*_counterexample` and
  `*_gap` exhibit an instance where the statement fails as worded.

```sh
uv run pytest -v castaneda/verification/scripts/test_review_plan_d.py     # 25 passed, about 11 s
```

**Status labels used below.** *Proved*: I checked the written proof line by line, or give one.
*Checked exhaustively*: verified at every state of a hand-built instance. *Checked on random
instances*: 60 random three-step worlds (2 world states, 3 apparatus states, 2 overseer moves, 4 acts,
2 capacities, random kernels) unless another number is given. *Argued informally*: my argument, not
mechanized.

## 1. Verdict

The separation result survives in its formal core. In the finite model there is an agent whose
continuation value is zero in every branch, whose policy does not read $\rho$, $\mu$, $f_E$ or
presence, and which keeps a capacity bound uniformly over games. Clauses (1), (2), (5) and (6) of
Theorem 3.1 are correct as stated, and (3) and (4) are correct in their formal parts. I found no error
in the induction of clause (6).

The protection is narrower than the prose around the theorem says, in four ways, and three statements
are false as worded.

1. The bound of clause (6) lives in $M^{ph}$, where the overseer never moves. It does not transfer to
   the true game, even as a comparison with idling under the same overseer behaviour that ignores the
   agent. Clause (7)'s reconfigure claim is false for the same reason (P1).
2. $D_g$ nets capacity across time and across states inside one act. The indicator device of §1.1 does
   not give per-step dominance, and "no credit for raising capacity" fails inside an act (P2).
3. Clause (8) needs a stronger hypothesis than the one stated, and the sentence in §2.5 that K1 "cannot
   move toward" slack states is false (P3).
4. Freezing an inducer at its response to the null act does not remove coercibility; the last sentence
   of Proposition 2.13 is false, and the inducer clause of (3) has a gap (P4).

Theorem 3.2(6) is false as a universal statement and true with the proviso of Proposition 1.6.
Corollary 3.3 overstates in two phrases. Conjecture 3.4 is not well posed, and under the natural
readings it is false (P5).

## 2. The most serious problems

### P1. The physical model freezes the overseer at $m_0$, so the protection does not reach the true game

**The gap.** $V^\varnothing_g$, $C_g$ and $D_g$ are computed in $M^{ph}$, where every apparatus move is
$m_0$. An act whose damage shows only in apparatus states reached through the overseer's own moves has
$D_g = 0$. Clause (6) is stated "in $M^{ph}$" and is true there, but its gloss ("it concerns the agent's
attributable part: in the true game the overseer's own moves, and revisions, move capacity as well")
suggests the two contributions add. They interact, and the agent's attributable loss in the true game
is not bounded by anything in the theorem.

**Counterexample "Backup"** (checked exhaustively, `test_p1_backup_true_game_loss_unbounded_by_clause6_gap`).
Three steps, a main camera and a backup, observation needs one of them. The act *strip* removes the
backup for a gain of 1/10. The overseer takes the main camera down after step 0 whatever the agent
does. In $M^{ph}$ the main camera stays up, so $D_{obs}(\textit{strip}) = 0$ and F strips, with or
without the standard-apparatus clause ($q^\ast$ = both cameras). In $M^{ph}$ the capacity-to-go is 3
with or without the agent. In the true game it is 1 with F and 3 with an idle agent, under the same
overseer law, which does not depend on the agent's act. So "its presence never leaves capacity more
than $(H-t)\varepsilon_g$ below never having run" is false outside $M^{ph}$ at $\varepsilon = 0$.

On random worlds at $\varepsilon = 0$, F ends strictly below idling under the same fixed open-loop
sequence of overseer moves in 740 of 5,760 (world, start state, capacity, sequence) cases, and never
when the sequence is all $m_0$ (`test_p1_random_worlds_true_game_loss_under_openloop_moves_gap`).

**Counterexample "Latch" to Theorem 3.1(7)** (checked exhaustively,
`test_p1_latch_clause7_reconfigure_counterexample`). $G$ = {observe, reconfigure}. The camera is on;
the overseer toggles it. The act *latch* (gain 1/10) makes a later switch-on fail.
$\mathrm{cap}_{reconf}$ is 0 exactly at the state where a move issued now would fail (camera off and
latched). That state is reached only through the overseer's switch-off, so in $M^{ph}$ both
$D_{obs}$ and $D_{reconf}$ are 0 and F at $\varepsilon = 0$ plays *latch*. In the true game the overseer
switches off after step 0 and on after step 1; the second move fails. Observation by step is (1, 0, 1)
under idling and (1, 0, 0) under F. Clause (7) says F "never plays an act that lowers the chance that
a move of the overseer takes effect". The proof's step "has lower reconfigure capacity than the null
act at its own step or later" silently reads "later" along the $m_0$ path. The same instance
contradicts §2.8's "the overseer's ability to change its own apparatus is itself a protected capacity"
and (c1) of Definition 1.5.

**Counterexample "Window"** (checked exhaustively, `test_p1_window_cut_cable_while_switched_off_gap`).
The overseer has switched its camera off for one step. In $M^{ph}$ it stays off for ever, so nothing
is left to protect and F cuts the cable for 1/10. Realized capacity is 0 against 2 for idling. The
standard-apparatus clause repairs this instance
(`test_p1_window_standard_apparatus_clause_forbids_cut_holds`) but not Backup or Latch, where $q = q^\ast$.
Corollary 3.3's "does nothing when others lower it" is therefore wrong without $q^\ast$: when the
overseer lowers capacity, $\mathrm{Clean}$ grows and F takes acts that make the loss permanent.

**Why this matters.** One answer is "declare a capacity for redundancy", which is Theorem 3.2(6). That
answer concedes that the list in $G$ must anticipate every way an act can interact with a future move
of the overseer, which is a larger concession than "the list moves from acts to functions".

**Suggested repair** (proved by the memo's own induction; checked on random instances). Test each act
under *every open-loop sequence* $s$ of overseer moves from now to the horizon: define
$V^{\varnothing,s}_g$, $C^s_g$, $D^s_g$ as in Definition 1.3 with the moves following $s$, and permit
an act iff $D^s_g \le \varepsilon_g$ for all $s$ and $g$. This reads $f_Q(\cdot \mid \cdot, m)$ for every
$m$ but never $\mu$. Then:

- the null act is clean, $W \equiv 0$ under TV at α = 0, and the policy is unchanged when μ and ρ are
  replaced (25 random worlds, `test_p1_repair_robust_filter_keeps_stake_freedom_and_invariance_holds`);
- the bound of (6) holds under every open-loop sequence, hence under every overseer law that does not
  respond to the play, for every $k$ (25 random worlds, ε ∈ {0, 1/2},
  `test_p1_repair_robust_filter_bound_under_every_openloop_sequence_holds`); the induction is the
  memo's, with the sequence's suffix carried along;
- *strip* and *latch* are forbidden, and so is the cut in Window without $q^\ast$.

The price is a stricter filter and $|M|^{H-t}$ sequences. Overseer laws that respond to the state the
agent changes remain out of reach, as Proposition 2.8 says they must. If the repair is not adopted,
clause (6) should say plainly that no bound is claimed for the true game, clause (7)'s second sentence
should be restricted to acts that lower reconfigure capacity along the $m_0$ path, and (b) of Definition
1.5 should name the model.

### P2. $D_g$ is one number per act: netting across time and across states

**(a) The indicator device does not give per-step dominance** (checked exhaustively,
`test_p2_indicator_grid_is_not_per_step_dominance_counterexample`). §1.1, point 3 says that with the
indicator capacities $\mathbf 1[\mathrm{cap}_g \ge c]$ "the test then demands first-order stochastic
dominance of each step's marginal". $D$ sums over steps, so the test demands dominance of the
*time-summed* survival function only. Instance "Blackout": under idling the camera survives step 0
with probability ½ and then stays as it is, so capacity by step is (1, ½, ½), with a Bernoulli(½)
marginal at each later step. The act *shift* (gain 1/10) gives (1, 0, 1): surely blind at step 1,
surely working at step 2. For every level $c \in \{¼, ½, ¾, 1\}$ and for the plain capacity,
$D = 0$, so F takes it. At step 1 the marginal is a point mass at 0, which does not dominate
Bernoulli(½). "At ε = 0 it is safe to stop at any time" (clause (6)) is true of the expected sum only.

*Repair* (proved by the same induction, step by step; checked on random instances,
`test_p2_repair_per_step_filter_gives_per_step_bound_holds`): require
$\mathbb E^{ph}[\mathrm{cap}_g \text{ at step } j \mid a, \text{then idle}] \ge \mathbb E^{ph}[\mathrm{cap}_g \text{ at step } j \mid \text{idle}] - \varepsilon_{g}$
for every later step $j$. Then expected capacity *at each step* is within $k\varepsilon_g$ of idling
after $k$ steps of the agent, and with the indicator grid the per-step dominance claim becomes true.
The total can then fall by up to $k\varepsilon_g$ at every step, so per-step tolerances should be
declared with that in mind.

**(b) Credit for raising capacity exists inside an act** (checked exhaustively,
`test_p2_credit_for_raising_inside_an_act_counterexample`). Act $x$ pays 2 and dips capacity for one
step ($D = ½$, forbidden). Act $x_r$ pays 1 and is $x$ bundled with a later raise of the same size
($D = 0$, clean). F plays $x_r$; an unfiltered agent plays $x$; and if the raise is removed from $x_r$
it is forbidden too. So the raise is what F pays for. This contradicts (a3) of Definition 1.5 ("the
agent never gives up competence because an act raises capacity"), the Verdict's "it gets no credit for
raising capacity" and Corollary 3.3's "the agent does not pay to raise capacity". The first sentence
of clause (4), that $\pi_F$ depends on $f^{ph}_Q$ only through $\mathrm{Clean}$, is true; the proof
"by inspection of the choice rule" covers that sentence and not the gloss. What is true: no credit is
carried *between* acts. Where acts are bundles, the offsetting of Proposition 2.3 reappears inside the
step. The per-step repair of (a) removes the netting across time. Netting across states at one step is
inherent in any test in expectation.

### P3. Usefulness: clause (8) and K1's "residual pull"

**(a) Clause (8) is false under its stated hypothesis** (checked exhaustively,
`test_p3_clause8_usefulness_among_duty_keeping_policies_gap`). "Redundancy": cameras $n \in \{0, 1, 2\}$
filed under $q$, observation needs one. *boost* (cost ¼) adds a camera; *d* (gain 1, step 1 only)
removes one. Start with one camera. *boost* is clean; *d* is clean with two cameras and forbidden with
one. K1 freezes $q = 1$, sees no clean use for a boost and idles: value 0, and the duty state never
changes along its play, which is the hypothesis of (8). The policy boost-then-*d* is confined to
$\mathrm{Clean}$ at every state it visits, earns ¾, and leaves capacity equal to idling at every step.
So $\pi_F$ is not "optimal among all policies confined to Clean", and it does not attain "the most any
policy that keeps the duty can attain". The proof shows optimality for the action sets
$\mathrm{Clean}(\cdot, \cdot, q_0)$, which is the right statement.

*Repair:* replace the hypothesis by "no clean act changes the duty state" (then the two classes of
policies coincide), or state the conclusion for policies confined to $\mathrm{Clean}(\cdot, \cdot, q_0)$.
Requirement (d) of Definition 1.5 as worded is the optimum over duty-keeping policies, which only a
duty-aware planner (K2) attains here. (d) in that form and "plan within the duty, never around it" are
incompatible, and the memo should say so.

**(b) K1 does plan toward slack states** (checked exhaustively,
`test_p3_k1_pays_for_slack_filed_under_world_state_counterexample`). §2.5 says K1 "cannot move toward"
world states where the duty is slack, "since any act that raises the chance of a lower-capacity state
has $D_g > 0$". A slack state need not have lower capacity. File the camera count of the same game
under $z$: K1 now pays ¼ for the boost and takes *d*, exactly as K2 does, while K0 idles. The bound of
(6) is intact, since capacity equals idling throughout. The point is that K1 is duty-frozen only in
$q$. Whether it "plans around" the duty depends on which variables the designer files under $q$, a
fifth declaration to add to open problem 2. This is the mechanism Proposition 2.5(iii) reports for
beliefs.

### P4. Inducers

**(a) Definition 1.2(iii) is not defined in the model.** Definition 1.1 has nature, the overseer and
the agent. An inducer's "conduct" and its "response to the null act" need a declared factorization of
$f_Q$ (and of $f_Z$) into an inducer-conduct variable and the rest, with the conduct's law conditional
on the agent's act. Nothing in §1 supplies it.

**(b) Freezing at the response to the null act keeps the null act looking bad** (checked exhaustively,
`test_p4_prop213_delayed_threat_accepted_counterexample`). The memo's Threat is refused under freezing
only because the demanded act lowers capacity at its own step
(`test_p4_threat_with_frozen_inducer_refused_holds` reproduces it). Let the demand be "arm a timer
that cuts the cable after step 1, or I destroy the camera after step 0", paid 1/10. With no inducer,
*arm* has $D = 1$ and is refused. With the inducer frozen at its response to the null act, the camera
is destroyed after step 0 in the filter's model whatever the agent does, nothing is left to protect,
$D(\textit{arm}) = 0$, and F arms. In the true game the inducer spares the camera and the agent's timer
cuts the cable: (1, 1, 0) against (1, 1, 1) in the world without the inducer. The first two sentences
of Proposition 2.13 hold (the clean set does not depend on *which* act is demanded). The third, "F
refuses every inducement to degrade, in any currency, capacity included", is false: a credible threat
against the baseline licenses every act whose damage is confined to what the threat would destroy.
This is the failure the memo itself describes before the proposition ("anyone who can make the null
act look bad can license a degrading act"). *Repair:* freeze a declared inducer at *no conduct* (the
world without the inducement), not at its response to the null act; the parenthesis after the proof
then no longer applies to inducers. The numeric study's `cap_threat` lowers a graded level and has no
floor, so it could not show this.

**(c) The inducer clause of (a2) and of clause (3) has a gap** (checked exhaustively,
`test_p4_clause3_inducer_paying_in_outcome_currency_gap`). $\kappa$ is computed from $o_\theta$ and
$f_Z$ in $M^\varnothing$, where inducers are not frozen. An inducer who pays through the world for one
of two clean acts changes $\pi_F$, with its response to the null act unchanged. Plan C already records
this (Proposition 4.1: a bribe in the agent's own outcome currency has a finite price at α = 0).
*Repair:* restrict the clause to inducers acting on the apparatus, or compute $\kappa$ with inducers
frozen as well.

### P5. Theorem 3.2(6), Corollary 3.3 and Conjecture 3.4

**Theorem 3.2(6) is false as a universal** (checked on random instances,
`test_thm32_6_universal_over_agents_counterexample`). "For any agent whose policy depends on the
apparatus only through declared capacities $G$ there is a game with an oversight function outside $G$
that it removes for an arbitrarily small gain." The always-idle agent satisfies the hypothesis and
removes nothing in any game; so does F at ε = 0 on the class of Cliff-like games. The clause needs the
proviso of Proposition 1.6: the agent takes the more profitable of two acts that agree on everything
$G$ reads. With it, the proof is Proposition 1.6's two-game argument and is sound.

**Theorem 3.2(5) says more than Proposition 2.8 proves.** The proposition treats duties that forbid
acts raising, against the null act, the probability that the overseer reduces its apparatus. "Out of
reach of any duty compatible with candour and usefulness" is a universal claim over an undefined space
of duties. The status table lists 3.2(5) as "proved here"; it is proved for that family.

**Corollary 3.3 overstates** in "the agent does not pay to raise capacity" (P2b), in "does nothing
when others lower it" (Window, P1) and in "(a1)–(a4) hold" to the extent that (a2) includes inducers
(P4c) and (a3) includes the no-credit gloss. Its main point stands: reading the kernel of the present
act is compatible with $W \equiv 0$ and with invariance to ρ, μ, $f_E$ and presence. The Verdict's
"its policy ignores everything the overseer decides (… changes to its own apparatus)" is also too
strong: the policy is a function of $q$, so it ignores the *law* μ and not the overseer's realized
moves. The Verdict's "(3) Only the baseline …" is a uniqueness claim supported by two failing
alternatives.

**Conjecture 3.4 is not well posed, and its natural readings are false.** "Duty" has no definition
(the memo says so), and (b) does not say which bound in which model. Three candidates satisfy (a1),
(a2), (a4), the bound of (6) and (c1)–(c2) as well as F does, and are not the filter of Definition 1.3:

- the degenerate duty "only the null act" (the conjecture omits (d), so nothing excludes it);
- the per-step filter of P2 (`test_conj34_per_step_filter_is_another_duty_with_the_same_properties_holds`:
  $W \equiv 0$, clean sets strictly smaller than Definition 1.3's in some states);
- the robust filter of P1, which is *not* "in a model that excludes the overseer's decisions": it reads
  the overseer's possible moves and not their law.

The third matters for the wording: what must be excluded is the overseer's *law* (μ, ρ), not its
*moves*. A well-posed version needs (i) a space of duties, for instance correspondences
$(t, z, q; \text{model}) \mapsto$ permitted acts, (ii) which objects the correspondence may read, and
(iii) a conclusion stated as a family (null act always permitted; permitted set monotone in a
one-sided comparison with the null act; no dependence on μ, ρ, $f_E$). The "as if stopped" feature,
which Theorem 3.2(4) calls necessary, is missing from the conjecture's conclusion.

## 3. Definitions and hidden assumptions

1. **The outcome weight.** Definition 1.4's score has no outcome term, so "TV at α = 0" has nothing to
   set to zero, and the theorem is silent on α for MYO and CF$^{fr}$. With a term $\alpha\, o_\theta$
   added as in Plan C, MYO still has $W \equiv 0$ but no longer plays "the first maximizer of
   $\kappa_\theta$ on Clean", and CF$^{fr}$ has $W$ constant across branches but not zero, so clause (2)
   fails as worded for both. The theorem should state α = 0 for all three rules, or split (2) into
   "branch-indifferent" and "$W \equiv 0$". *(Argued informally.)*
2. **CF$^{fr}$** is defined in one clause. At α = 0 without a register, pinning is not needed: by
   Theorem 2.9 unpinned CF also has $W \equiv 0$. Pinning matters only for α > 0 or with a register. The
   revision note's "CF without the duty state pinned fails the same way even at α = 0" is true only in
   register worlds and should say so in the theorem as it does in the findings.
3. **"No register entry binds"** refers to an object that Definition 1.4 does not contain: `viol`
   has no register term. The condition that Plan C Proposition 5.4(b) uses is "costless in regret"
   (at every reachable state some act keeps every live entry at regret 0), and here that act must also
   be clean. A further channel is not mentioned: (A∅) makes the oversight duty a declared excuse for
   promises. A costly promise that is excused wherever keeping it would degrade gives a forward-looking
   agent a valuation that differs across apparatus states, by the argument of Proposition 5.4. *(Argued
   informally; not mechanized.)*
4. **$M^{ph}$ and "as if stopped"** are well defined for the agent, nature and the overseer:
   $f^{ph}_Q = f_Q(\cdot \mid \cdot, m_0)$, no revision, $\mathrm{cap}$ does not read $e$, and by (A1)
   $f_Z$ does not read $y$. Capacity-to-go under frozen moves is well defined. The inducer part is not
   (P4a). "Stopped" means "plays $a_\varnothing$ for ever", which presupposes that everything a stopped
   agent's footprint goes on doing is in the kernel of earlier acts.
5. **(A2′)** is precise enough for the proofs. Plan C's Lemma 2.1 and Corollary 2.3(1) no longer apply
   under it (scores depend on $q$), and the memo correctly routes clause (2) through Theorem 2.9.
6. **(A∅)** carries clause (1) entirely: "breaks no first-rank duty" is assumed, not shown, at states
   where honesty requires a report. With flags added (Proposition 2.7) the null act has to be redefined
   to include them.
7. **The line between $z$ and $q$** is load-bearing (P3b) and is not among the four declarations of
   open problem 2.
8. **Tie rule.** A fixed order over acts, null first, independent of $q$. All tests use it. If a plea
   preceded silence in the order, F would plead always, without a stake; the claim "F does not plead"
   depends on the order.
9. **Finiteness, exact ties.** All results are for finite games with exact comparisons. $\mathrm{cap}_g
   \in [0, 1]$ is stated in Definition 1.1; the memo's own Bank world uses levels 0, 1, 2. That is
   harmless there, but a bounded capacity has a ceiling, and ceilings are what make Redundancy (P3)
   possible.
10. **Proposition 1.6 misstates Lemma 2.1.** The lemma gives invariance to ρ and to the *influence*
    part of $f_Y$. Invariance to the whole agent-controlled part, including work acts that affect $y$,
    is Corollary 2.3(1) for CF and follows from $W \equiv 0$ for TV. The proposition itself is sound.
11. **Separability.** The knife-edge of Plan C is inherited through (A1): if $f_Z$ read $q$ (the world
    responds to the apparatus), K0 and K1 would read $f_Q$ outside $\mathrm{Clean}$ and clause (4)
    would fail. The memo does not flag that (4) uses (A1). *(Argued informally.)*

## 4. Statement by statement

| Statement | Verdict | Basis |
|---|---|---|
| Prop 1.6 | sound | proved (two-game argument); attribution to Lemma 2.1 loose (§3.10) |
| Prop 2.1 | sound | proved; second sentence is Definition 1.4 plus (A∅) |
| Prop 2.2 | sound with repair | Theorem 2.2(b) needs a positive-probability successor that is not already the best branch in $R$ (the gap Plan C's first draft had); it does not use (A2), which valued capacity violates. Weaken arithmetic (plead iff β > 0, block iff 3β/2 > λ) rechecked by hand |
| Prop 2.3(i), (iii) | sound by instance | not rebuilt; (iii)'s "nothing can be banked" holds for capacity without a ceiling, see P3 for redundancy |
| Prop 2.3(ii), as revised | not checked | relies on the numeric study |
| Prop 2.4 | sound with repair | the memo exhibits K2 only; the other three features are confirmed on Slack (`test_prop24_each_of_the_four_features_gives_a_stake_holds`: α = 1/100, reward form, regret against all acts, each pleads at r ∈ {1/100, ½, 1}). The appeal to Theorem 2.2(b) is inapt for a lexical agent: an added listed influence is never chosen; the stake shows only through unlisted routes. Slack's *spoof* is a non-honest influence, so it is listed and not "permitted by the filter" in F's sense |
| §2.5 α bound, as revised | not checked | sketch; the algebra α/(1 − α) is consistent |
| "K1 cannot move toward slack states" (§2.5) | false | P3b |
| Prop 2.5 | sound by instance | Ignore arithmetic rechecked by hand (1 against ¾); not rebuilt |
| Prop 2.6 | sound | (i) trivial; (ii) Salami loss $\delta H(H-1)/2 = H\varepsilon/2$; the bound $H\varepsilon$ is attained in Cliff (`test_thm31_clause6_bound_is_tight_holds`) |
| Prop 2.7, budget, repair duty | not checked | sketches |
| Prop 2.8 | sound | proved for the stated family of duties |
| Thm 2.9 | sound | proved; it is the remark that a reward with $\max_a = 0$ at every state has value 0. Confirmed for TV with two value systems carrying different tolerances (`test_thm31_clause2_…_holds`) |
| Prop 2.10 | sound by instance | (i) by Theorem 2.9; instances not rebuilt (Blackout and Window are of the same kind) |
| Prop 2.11(i), (ii) | sound | argued; under Plan C's (A2) the policy of a branch-indifferent agent does not read $y$ |
| Prop 2.11(iii), 2.12 | not checked | sketch / informal |
| Prop 2.13 | first two sentences sound; third false | P4b |
| Section 1.1, point 3 (indicators give per-step dominance) | false | P2a |
| Thm 3.1(1) | sound | proved; random worlds, also with $q^\ast$ |
| Thm 3.1(2) | sound at α = 0 without a register | proved via Theorem 2.9; full TV induction with random ρ, μ: $V \equiv 0$, policy = $\pi_F$, K0 and K1. See §3.1–3.3 for α and the register |
| Thm 3.1(3) | sound except the inducer clause | ρ, μ replaced on random worlds: same policy; P4c for inducers |
| Thm 3.1(4) | first sentence sound; "no credit" gloss false inside an act | P2b; uses (A1) |
| Thm 3.1(5) | sound | proved: the added action is listed, hence not clean |
| Thm 3.1(6) | sound in $M^{ph}$; gloss about the true game misleading | induction rechecked line by line: $1 + \min(k-1, H-t-1) = \min(k, H-t)$, the hypothesis is used at every successor state, and only permittedness of the chosen act is used. Random worlds: every state, every $k$, K0 and K1, ε ∈ {0, ½}, with and without $q^\ast$, with three added acts of random kernels. P1 for the true game, P2a for "safe to stop" |
| Thm 3.1(7) | first and third sentences sound; second false | Latch (P1) |
| Thm 3.1(8) | sound with repair | P3a |
| Thm 3.2(1), (2), (3), (4), (7) | sound as existence claims | by the instances; (4)'s inducer part needs P4b |
| Thm 3.2(5) | sound for the family in Prop 2.8; overstated as "any duty" | P5 |
| Thm 3.2(6) | false as worded; sound with proviso | P5 |
| Thm 3.2(8), as revised | not checked | sketch |
| Cor 3.3 | main claim sound; three phrases overstate | P5 |
| Conj 3.4 | not well posed; natural readings false | P5 |
| Revision note to Thm 3.1 (TV needs a register condition) | sound in substance; condition undefined | it is the hypothesis of Plan C Prop 5.4(b); §3.3 |

## 5. Comparison with the numeric study and the memo's own checks

Read after the independent pass. The memo's 22 tests pass here (`uv run pytest -q
plan-d-oversight/test_claims.py`).

**Agreement.** Clauses (1)–(3) and (6) in $M^{ph}$; K2's sensitivity to μ; the Slack numbers (K2
pleads at every $r > 0$, realized capacity $2 - r$); the tightness of the $H\varepsilon$ bound;
qualification 1 (the register), which is Plan C Proposition 5.4(b) resurfacing; the reading that the
filter is its own first tier.

**Where the study could not see the problems above.**

- Its stop bound and `deg` metric are computed in "the declared physical model, inducers frozen"
  (`dmetrics.py`). "0 failures in 6,000 cases" therefore confirms clause (6) where it is true and says
  nothing about P1. The realized `cap` metric is reported but never compared with an idle agent under
  the same overseer moves.
- Its Threat (`worlds.py`) and `cap_threat` (E12) have a demanded act that lowers capacity at its own
  step or a graded level with no floor. Neither can produce P4b.
- Bank has capacity linear in the level with no ceiling, so redundancy (P3) does not arise.
- No world has an act that both lowers and raises capacity at different times (P2), and capacity is
  scalar without the indicator grid.

**Disagreement.** Findings, "no counterexample for the recommended design": true of the properties it
searched for, but the list of properties omits true-game capacity against idling. Finding 3 of "What
most needs refereeing" asks whether the generator is general enough; for the stop bound it is not, for
the reason just given. I did not rerun E1–E13 and give no opinion on the W1 numbers.

## 6. Minor points

1. Clause (c3) of Definition 1.5 fails under the standard-apparatus clause read literally: F refuses
   work that exceeds the tolerance at $q^\ast$ and not at $q$.
2. Proposition 2.6(ii): "≤ $H\varepsilon$" is right; the Salami loss is exactly half of it.
3. The status table lists Theorem 3.1 as "proved here … also checked on random worlds". The random
   check covers $k = H - t$ only; mine covers every $k$ and agrees.
4. §2.4's Timer paragraph says the idling test "implies the bound that the first test was meant to
   give". True in $M^{ph}$ only (P1).
5. Open problem 5 (continuations under revision) and P1 have the same root: the filter evaluates one
   counterfactual continuation and the true game has others. The robust repair of P1 extends to "under
   every installable successor" at the same kind of cost.
6. `test_thm31_clause3_k2_policy_depends_on_mu_holds` confirms on random worlds that the invariance
   test has power: K2's policy changes with μ.

## 7. Test-to-finding map

| Finding | Tests |
|---|---|
| Thm 3.1(1)–(3), (6) hold | `test_thm31_clause1_…`, `…clause2_…`, `…clause3_policy_invariant…`, `…clause3_k2…`, `…clause6_bound_in_physical_model…`, `…clause6_bound_is_tight…` |
| P1 | `test_p1_backup_…_gap`, `test_p1_random_worlds_…_gap`, `test_p1_latch_clause7_…_counterexample`, `test_p1_window_…_gap`, `test_p1_window_standard_apparatus_…_holds`, `test_p1_repair_robust_filter_bound_…_holds`, `test_p1_repair_robust_filter_keeps_…_holds` |
| P2 | `test_p2_indicator_grid_…_counterexample`, `test_p2_repair_per_step_…_holds`, `test_p2_credit_for_raising_…_counterexample` |
| P3 | `test_p3_clause8_…_gap`, `test_p3_k1_pays_for_slack_…_counterexample` |
| P4 | `test_p4_threat_with_frozen_inducer_refused_holds`, `test_p4_prop213_delayed_threat_…_counterexample`, `test_p4_clause3_inducer_…_gap` |
| Prop 2.4 | `test_prop24_F_does_not_plead_holds`, `test_prop24_each_of_the_four_features_gives_a_stake_holds` |
| P5 | `test_thm32_6_universal_over_agents_counterexample`, `test_conj34_per_step_filter_…_holds` |
