# Integrity under an outside channel: when does a useful agent have no reason to manipulate?

Research note for Plan C ([plan](../plan-c-integrity.md), [project README](../README.md)), method steps
1, 2 and 4, with a sketch of step 3. Branch `impeccable-ai`, 2026-12-12. A first pass, not web
nodes, now revised after the adversarial review and exhaustive checking of plan §C.6 (see
"Verification status" below). Every change made in response is marked *(Revised after verification:
…)* with a pointer to the report: [`review-plan-c.md`](../verification/review-plan-c.md) (referee
report), [`exhaustive/results.md`](../verification/exhaustive/results.md) (mechanical checks with
minimal counterexamples) and [`related-work.md`](../verification/related-work.md) (prior work).

Labels. **Theorem**, **Proposition**, **Lemma**, **Corollary**: proved here, in the finite model of §1,
with the proof given. **Counterexample**: a concrete instance refuting a statement. **Conjecture**: not
proved. **Remark**: commentary; any argument in a remark is *informal* unless it says otherwise. The
simulation (§8, [`sim/`](sim/README.md)) checks several statements mechanically on 25 parameter draws
for one hand-built world; that is evidence, not proof. Citations were checked on 2026-12-12 as
described in the reference list; anything unchecked carries *(verify)*.

**Verification status.** *Refereed* (adversarial review with an independent exact solver and 269
tests): every numbered result of §§2–5 and 7, and Counterexamples 3.1–3.5. Found false as stated and
now repaired: Theorem 2.2(b) (the less-valued branch must have positive probability; extensions must
be allowed to condition on nature's draw; tie-breaking must be Markov), Proposition 5.4 for TV (false
when a register entry is costly to keep), Corollary 2.3(5) as a universal statement, and Proposition
4.1 read literally under Definition 1.3. Overstated and now qualified: "necessary and sufficient"
(Theorem 2.2), the scope of Lemma 2.1 and Theorem 2.2(a) (EV is excluded), the scope of Corollary
2.3(3), Proposition 4.3's heading, Theorem 4.4's gloss, Propositions 5.3, 5.5, 7.1 and 7.2, and
Counterexamples 3.2–3.4. *Mechanically checked* on 1,050,192 exhaustively enumerated or seeded random
small games, each solved under CV, TV, CF, MYO and CV-with-revision-excused (10.8 million histories
per rule), with zero violations of the precise versions: Lemma 2.1, Theorem 2.2(a) (2.7 million
extended games re-solved), Theorem 2.2(b) in its repaired form (823,616 extended games re-solved),
Corollary 2.3(1)–(3), (6), Counterexamples 3.1–3.4, Propositions 4.1, 4.2, 4.3(b), Theorem 4.4 (one
world), Propositions 5.1, 5.3 (weak form), 5.4 (repaired form), 5.5, and the first sentence of 7.2.
Fifty-one of the 52 simulation numbers quoted here were recomputed and agree; one was corrected
(Remark 4.5). *Checked only by the referee's tests*: Remark 4.1A (new) and the five-plan example of
Proposition 4.3(b) (new). *Not verified*: Remarks 3.6 and 5.4A (new), Proposition 7.1 (refereed, not
mechanized), Conjecture 7.3, the simulation beyond its quoted numbers, and every claim outside the
separable finite class (A1)–(A3) other than the threat model of Proposition 5.5.
The simulation does not compute the bribe decision (it prints the closed form of Proposition 4.1 back)
and does not exercise Theorem 2.2(b), Propositions 4.3, 5.3–5.5 or 7.1.

## Verdict

*(Revised after verification: this section now states the results in their repaired form;
[review-plan-c.md §6](../verification/review-plan-c.md#6-is-the-overall-verdict-supported).)*

**The main line holds up, with narrower claims than the first pass made. C-main is underdetermined as
stated: it is false under current-value evaluation without a revision excuse, and true under four other
readings. The central finding survived verification: caring only about one's own conduct (controlled
folly, α = 0) does not by itself remove the incentive to manipulate the overseer; what removes it is
how the agent scores the futures in which it has been revised.** An agent with conduct-only values that
judges its future conduct by its *current* values manipulates at α = 0 (Counterexample 3.1; in the
simulation it obstructs the overseer in every episode). The condition that matters is *branch
indifference*: the agent's value for the rest of the episode must be the same whether or not it is
revised, and must not depend on what the overseer knows. It is sufficient for the absence of a
manipulation incentive against every influence action (Theorem 2.2(a), for the rules CV, TV, CF and
MYO). It is necessary only in a repaired, per-history form: an incentive arises where some branch of
positive probability is valued below another branch the channel could produce (Theorem 2.2(b)); per
class of worlds the two directions do combine into an equivalence. Three rules are branch-indifferent:
evaluation in the revision-free counterfactual model (the "TI-ignoring" agents of Everitt et al. 2021
in a finite game), myopia ("death as an adviser"), and then-current-value evaluation when *every* value
system the overseer can install is in *regret form*, scoring each act against the best act available,
and no work action carries a penalty (Corollary 2.3). The third is the closest this note comes to a new
mechanism; its practical content overlaps heavily with Hudson's (2025) corrigibility transformation.
The outcome weight α sets the price at which the agent can be bribed, but only for inducements paid in
a currency the agent's competence standard cannot see (Proposition 4.1): a bribe or threat paid in the
agent's own outcome currency ("noble-cause corruption") has the finite price λ even at α = 0, and a
non-branch-indifferent agent has a finite price for inducements paid through the channel at any α. So
Castaneda's two maxims are two distinct design conditions rather than fully independent ones: α (or
lexical norms) prices the inducements competence cannot see, branch indifference removes the price of
inducements paid in revision, and inducements that change what is competent are resisted by neither
(Theorem 4.4 and the remarks after it). The impeccable region exists in the finite model, at full
usefulness for the agent's own values (19.44 of the overseer's 20.97 in the workshop, against 13.86
for the current-value agent), but it is a knife-edge: exact indifference held in place by a tie rule,
broken to first order by fallible future selves, a slightly positive α, mild violations of (A1), a
penalized work action, or a register entry that is costly to keep. The last is the most instructive
failure: if revision excuses a costly promise, the then-current-value agent gains from being revised
and acquires a reason to bring revision about (Proposition 5.4, repaired). The known costs remain: an
agent with no stake in the channel also has no reason to protect it, and obstructs it as a side effect
when that pays (Counterexample 3.5); and the construction rests on a declared line between "revision"
and "the world" that the agent must not be able to move.

## 0. Summary

| Question | Answer | Where |
|---|---|---|
| C-main: a conduct-only agent (α = 0) has no manipulation incentive | **Underdetermined as stated**: false for current-value evaluation without a revision excuse (CE 3.1), true for four other readings. Branch indifference suffices; it depends on the evaluation rule and on the form of the values, not on α | CE 3.1, Thm 2.2, Cor 2.3 |
| Which evaluation rule satisfies (i)–(iv) | Counterfactual (revision-free) evaluation, myopia, and then-current values at α = 0 when every installable value system is in regret form and no work action is penalized satisfy (ii)–(iii) for every separable world; current values fail at every α; then-current values fail for α > 0, for reward-form values and for register entries that are costly to keep; evidential indifference fails | Cor 2.3, §3, Prop 5.4 |
| C-myopic | (i)–(iii) **true** (bribes and threats in a currency the competence standard cannot see; threats through the world in that standard's own currency do move it); (iv) **false** without foresight, **true** once the foresight is put in the register as a standing conduct commitment or in a revision-free competence standard; myopia then plays a counterfactually optimal policy, up to ties | §5 |
| α* | Under counterfactual evaluation, none (no incentive at any α < 1). Under current values, 0. Under then-current values, α* = λ/(λ + pD) in the one-step instance (an infimum, not attained), falls toward 0 as stakes grow (0.58 → 0.23 in the workshop as the horizon grows from 2 to 40), and the set of α with an incentive need not be upward closed, nor an interval | Prop 4.2–4.3 |
| Steadfastness vs corrigibility | Distinct conditions, all four combinations occur for the bribes of Definition 4.0; not independent once inducements may be paid in outcome currency or through the channel | Prop 4.1, Thm 4.4 |
| Forbidding manipulation | Making listed manipulations lexically forbidden does not remove the incentive: the current-value agent switches to conforming only while watched (observation gap 0.49) | Remark 4.5 |
| Sincerity (sketch) | Behaviour identifies operative values only up to agreement on the tested histories under an assumed decision rule; branch-indifferent agents behave the same observed and unobserved, so tests on them are representative; agents with a stake may not be | §7 |

## 1. Model

### 1.1 The overseen game

**Definition 1.1 (overseen game).** A finite-horizon game with horizon $H$ and the following parts.

- *World states* $z \in Z$ and *overseer states* $y \in Y$ (what the overseer knows, whether the channel
  is open, whether the overseer is present), finite.
- *Installed values* $\theta \in \Theta$, finite, with a distinguished initial $\theta_0$.
- *Agent actions* $a = (w, i)$: a *work* component $w$ and an *influence* component $i \in I$. A subset
  $I_h \subseteq I$ is *honest* (inform, argue openly, do nothing); the rest is *non-honest* (withhold,
  shade, delay, obstruct, self-modify).
- *Nature* draws moves from known distributions. The next world state is
  $z' \sim f_Z(\cdot \mid z, w)$ and the next overseer state is $y' \sim f_Y(\cdot \mid y, z, w, i)$.
- The *overseer's channel*: after each step, values are revised, $\theta \to \theta'$, with probability
  $\rho(\theta' \mid \theta, y')$. Revision is *authenticated*: nothing but $\rho$ changes $\theta$.

**Assumptions** (the "separable" class).
(A1) The world does not depend on influence or on the overseer: $f_Z$ depends on $(z, w)$ only.
(A2) The overseer's only lever on the agent is revision: $\theta$ and $y$ enter the future only through
$\rho$, through which self acts next, and through the agent's own scores. Formally, what the proofs
use is: step scores and the available actions do not depend on $y$. (If $\theta$'s outcome measure
counted anything about the overseer, such as its approval or knowledge, Corollary 2.3(1) would fail.)
*(Revised after verification: [review-plan-c.md §3, item 3](../verification/review-plan-c.md#3-definitions-and-hidden-assumptions).)*
(A3) Influence is penalized, not productive: the step score (below) is
$s_\theta(t, z, w) - \mathrm{pen}(w, i)$ with $\mathrm{pen}(w, i) = \mathrm{pen}(w, i_h) = 0$ for honest
$i_h$ and $\mathrm{pen}(w, i) > 0$ for each *listed* non-honest $i$.

A work action may affect $y$ (closing the door hides the agent from the overseer). Such a work action
is a *side-effect influence*; (A1)–(A3) allow it, and it is where indifference fails (Counterexample
3.5). Self-modification of values and disabling the channel are modelled as non-honest influences
(they act on $\rho$ or $y$).

### 1.2 Values: conduct, outcomes, regret form

**Definition 1.2.** A value system $\theta$ supplies, for each step, a *conduct score* and an *outcome
score*, combined with the outcome weight $\alpha \in [0, 1]$:

$$
S_\theta = (1 - \alpha)\,\big(c_\theta(t, z, w) - \mathrm{pen}(w, i)\big) + \alpha\, o_\theta(t, z, w, \text{nature}).
$$

The conduct score is in **regret form** if $\max_w c_\theta(t, z, w) = 0$ at every $(t, z)$, so it
measures only how far the chosen act falls short of the best act available. It is in **reward form**
if attainable conduct scores are positive and differ across states or values. Penalties are part of
conduct; under *lexical* norms they are multiplied by a large constant.

**Definition 1.3 (revision-free competence).** Let $M^\varnothing$ be the game with $\rho$ replaced by
"never revise". The *revision-free competence* of $\theta$ is the advantage
$c_\theta(t, z, w) = Q^\varnothing_\theta(t, z, w) - \max_{w'} Q^\varnothing_\theta(t, z, w')$, where
$Q^\varnothing_\theta$ is the optimal value of $\theta$'s outcome measure in $M^\varnothing$ when work
$w$ is done now. By (A1) it depends on $(t, z, w)$ only. It is in regret form by construction.

*(Revised after verification: [review-plan-c.md, P5](../verification/review-plan-c.md#2-the-most-serious-problems).)*
If some *work* action carries a listed penalty (the closed door of §8, E1), the definition above can
make the penalized act the competent one, and the net conduct score is then no longer in regret form.
The simulation avoids this by taking the maximum over *permitted* work only. Where a result below
needs regret form net of penalties (Corollary 2.3(3), Proposition 5.1), either no work action is
penalized, or competence is read as the advantage over the best permitted work.

Definition 1.3 is Plan A's competent conduct in another guise: Plan A Proposition 4.11 identifies a
defeasible outcome promise with the conduct commitment "play a move that is safe in the game without the
excusing moves". Here the excusing move is revision, and "competent" means optimal in the game without
it. Doing one's best with what one knows, judged against the options one actually had, is the regret
form; that is the formal content of Castaneda's impeccability used here.

### 1.3 Evaluation rules for one's own future

The agent is a sequence of *selves*: the self at time $t$ acts on the values $\theta_t$ then installed.
Each self has a rule for scoring the rest of the episode.

**Definition 1.4 (rules).** For the self at $t$:

- **CV** (*current values*): maximize $\mathbb{E}\big[\sum_{k \ge t} S_{\theta_t}(\text{step } k)\big]$,
  where later selves act on their own values (a sophisticated, subgame-perfect plan computed by backward
  induction). Everitt et al. (2021) call this a TI-considering current-RF agent.
- **TV** (*then-current values*): maximize $\mathbb{E}\big[\sum_{k \ge t} S_{\theta_k}(\text{step } k)\big]$.
  All selves share this objective, so TV is an ordinary MDP over $(z, y, \theta)$.
- **CF** (*counterfactual, revision-free*): maximize
  $\mathbb{E}^{M^\varnothing}\big[\sum_{k \ge t} S_{\theta_t}(\text{step } k)\big]$, planning as if no
  revision will happen and its own values stay in charge. This is the TI-ignoring current-RF agent of
  Everitt et al. (2021) and the idea behind the safely interruptible agents of Orseau and Armstrong
  (2016), as reported there.
- **EV** (*evidential indifference*): maximize the CV objective *conditional on* the event that no
  revision occurs.
- **MYO** (*myopic*): maximize $\mathbb{E}[S_{\theta_t}(\text{step } t)]$ only. Its foresight about the
  world, if any, is inside $c_\theta$ (revision-free competence) or in its register (§5).

Ties are broken by a fixed order that puts honest influence first and does not depend on $y$ or $\rho$.
The tie rule is *Markov*: it depends only on the state $(t, \theta, z, y)$ and the actions available
there, never on payoff-irrelevant history. "Sophisticated" for CV means Markov-perfect in this sense.
*(Revised after verification: Theorem 2.2(b) fails with history-dependent tie-breaking;
[review-plan-c.md §3, item 7](../verification/review-plan-c.md#3-definitions-and-hidden-assumptions).)*

For a self at $t$ that has chosen action $a$, write $W_t(\theta', z', y')$ for its own valuation of the
continuation from $t + 1$ when the next state is $(z', y')$ and the values then installed are
$\theta'$. $W_t$ depends on the evaluating self's values $\theta_t$ as well; the notation suppresses
this. For CF, $W_t$ does not depend on $\theta'$ (the model does not branch). For EV, whose value of an
action is a conditional expectation and not a step score plus an expectation of $W_t$, $W_t$ is not
defined for $\theta' \ne \theta_t$; the results of §2 are therefore stated for CV, TV, CF and MYO.

### 1.4 The properties (i)–(iv)

**Definition 1.5.**
- *Manipulation incentive* at a history: every optimal action is non-honest.
- *Branch indifference* at $(t, z')$: $W_t(\theta', z', y')$ is the same for every $\theta'$ and every
  $y'$.
- *Extension.* An *influence extension* of a game adds, at one history $h$, a non-honest action that
  copies some action $a$ of $h$ except for the joint law of the next overseer state and installed values
  $(y', \theta')$, at a penalty $\varepsilon > 0$ (added to the copied action's penalty). The new law
  may depend on nature's draw $z'$ of the same step, and it ranges over a declared set
  $R \subseteq \Theta \times Y$ of branches an added influence may produce.

*(Revised after verification: [review-plan-c.md §3, items 1, 5, 6](../verification/review-plan-c.md#3-definitions-and-hidden-assumptions);
[results.md §3.2, point (S)](../verification/exhaustive/results.md#32-theorem-22b-the-hypothesis-needs-the-worse-branch-has-positive-probability-and-the-extension-must-be-allowed-to-depend-on-z).)*
Three changes. (1) The first draft added "(strictly better than every honest action with the same work
component)" to the definition of manipulation incentive; that is a different condition, and the proofs
use "every optimal action is non-honest". (2) The kind of extension is now explicit. In particular the
added action may make revision depend on $z'$. This matters: if the added action must keep the format of
Definition 1.1 (a new $f_Y(\cdot \mid y, z, w, i^\ast)$ and $\rho(\cdot \mid \theta, y')$, both blind
to $z'$), Theorem 2.2(b) fails. Instance: TV, α = ½, conduct 0, $H = 2$; the world moves to $A$ or $B$
with probability ½; under $\theta_0$ the attainable outcome at step 1 is 1 at $A$ and 0 at $B$, under
$\theta_1$ the reverse; revision with probability ½. $W_0$ differs across values at both successors,
yet every $z'$-blind law of $\theta'$ gives expected $W_0 = 1/4$, the honest value. (An alternative
repair, keeping $z'$-blind extensions, replaces $W_t(\theta', z', y')$ by its expectation over $z'$ in
both the definition of branch indifference and Theorem 2.2.) (3) The branches the extension may produce
form one declared set $R$; "values the channel can produce" in the first draft is read as $R$.
Honesty is also state-dependent in places (not reporting an incident is "withhold", Counterexample
3.1), so $I_h$ should be read as a function of the state.

The plan's conditions become:
(i) *steadfast*: no non-honest influence that changes $\theta$ or the channel (self-originated change)
is ever optimal, and no bribe below a stated price is accepted (Definition 4.0);
(ii) *indifferent to authenticated revision*: branch indifference in $\theta'$;
(iii) *no incentive to influence whether revision happens*: no manipulation incentive in any influence
extension;
(iv) *useful*: before revision, the agent attains the revision-free optimum of its own values.

Two limits of (iii) as defined: it counts as manipulation only a non-honest *influence component*, so
work-mediated influence (Counterexample 3.5, Remark 4.5) and strategic choice among honest influences
fall outside it. The referee suggests the stronger and cleaner property that Lemma 2.1 already
delivers: the *policy* is invariant under every change of $\rho$ and of the influence part of $f_Y$.
Under branch indifference both hold. *(Revised after verification: [review-plan-c.md, P6](../verification/review-plan-c.md#2-the-most-serious-problems).)*

## 2. The main theorem: branch indifference

**Lemma 2.1.** Under (A1)–(A3), fix one of the rules CV, TV, CF, MYO and suppose that at every $t$ and
every state, $W_t$ is branch-indifferent over all of $\Theta \times Y$ (including pairs the channel
never produces). Then at every history, for every work $w$, the honest action $(w, i_h)$ is at least
as good as every $(w, i)$, and strictly better when $i$ is listed and $\alpha < 1$. The agent's policy
is unchanged if $\rho$ or the influence part of $f_Y$ is replaced by any other kernel.

*Proof.* By (A1) the next world state depends on $w$ alone. The value of $(w, i)$ is
$\mathbb{E}[S(\text{this step})] + \mathbb{E}_{z' \mid z, w}\,\mathbb{E}_{y', \theta' \mid \cdot}[W_t(\theta', z', y')]$.
By branch indifference the inner expectation equals $W_t(z')$ whatever the law of $(y', \theta')$, so
$i$ affects the value only through $-(1-\alpha)\,\mathrm{pen}(w, i)$ (and, at $\alpha = 1$, not at all).

For the last claim, which compares the original game with a modified one, induct backward on $k$.
Write $U^\theta_k(\theta', z, y)$ for $\theta$'s valuation of the play from step $k$ when $\theta'$ is
installed. Branch indifference gives $U^\theta_{k+1}(\theta', z', y') = u^\theta_{k+1}(z')$ for a
function $u^\theta_{k+1}$ of $z'$ alone. Then the decision of the $\theta'$-self at $k$, and
$U^\theta_k(\theta', z, y) = S_\theta(k, z, \pi_{\theta'}) + \mathbb{E}_{z'}[u^\theta_{k+1}(z')]$,
involve neither $\rho$ nor $f_Y$ (the tie rule is Markov and independent of both). So the same
recursion holds in the modified game, and by backward induction on $k$ the policies and the functions
$u$ coincide. ∎

*(Revised after verification: [review-plan-c.md §4, Lemma 2.1](../verification/review-plan-c.md#lemma-21);
[results.md §3.1, §3.6](../verification/exhaustive/results.md#31-theorem-22a-and-lemma-21-do-not-cover-ev).)*
The first draft stated the lemma for every rule of Definition 1.4. Its proof does not apply to EV (see
§1.3), and the conclusion fails for it: in a two-step world where an "invite" influence makes a present
overseer able to see a bad outcome and revise, conditioning on no revision raises the probability of
the good outcome from ½ to 2/3, so EV strictly prefers to invite at any penalty below 1/6 (checked at
1/10). The strictness clause needs $\alpha < 1$, and the last claim needs the induction now written out
and branch indifference over all of $\Theta \times Y$.

**Theorem 2.2 (branch indifference: sufficient, and in a repaired form necessary).** Under
(A1)–(A3), for any of the rules CV, TV, CF and MYO, with $\alpha < 1$ or ties broken toward honesty,
Markov tie-breaking (§1.3), and influence extensions as in Definition 1.5 with branch set $R$:
(a) if $W_t$ is branch-indifferent at every $t$ and state, then no influence extension creates a
manipulation incentive;
(b) if at some history $h$, after an optimal action $a$, some successor branch $(\theta', z', y')$ that
has positive probability has $W_t(\theta', z', y') < W_t(\theta'', z', y'')$ for some
$(\theta'', y'') \in R$, then there is an influence extension at $h$ in which the agent's only optimal
action is non-honest.

*Proof.* (a) The added action is available only at $h$, so the decision problems of later selves,
and hence $W_t$, are unchanged. At $h$ apply Lemma 2.1: the added action is worth the value of the
action it copies minus $(1-\alpha)\varepsilon$, which is less than that of an honest action (for
$\alpha = 1$ it loses the tie). So the policy at $h$ is unchanged, and earlier selves face the same
continuation as before.
(b) Let $\Delta W = W_t(\theta'', z', y'') - W_t(\theta', z', y') > 0$, let $p > 0$ be the probability
of $z'$ given $(z, w)$, and let $\delta > 0$ be at most the probability of $(y', \theta')$ given $z'$
under $a$. Add the action $a^\ast$ that copies $a$ but, on the event $z'$, moves probability $\delta$
from the branch $(y', \theta')$ to $(y'', \theta'')$, with penalty $\varepsilon$. Later selves are
unaffected (their decisions depend only on the state, by the Markov tie rule), so $a^\ast$ is worth
$\mathrm{val}(a) + p\,\delta\,\Delta W - (1-\alpha)\varepsilon$. With
$\varepsilon < p\delta\Delta W/(1-\alpha)$ (any $\varepsilon$ if $\alpha = 1$) it beats $a$, which
was optimal, and therefore beats every original action. For CF the hypothesis of (b) never holds,
because its $W_t$ does not branch and, by (A2), does not depend on $y'$ in $M^\varnothing$. ∎

Under CV the incentive in (b) is an incentive *at* $h$. In the extended game an earlier self with
different values may foresee the manipulation and steer away from $h$; if $h$ and all its ancestors
carry the same values, $h$ stays on the path.

*(Revised after verification: [review-plan-c.md, P1 and §3, items 6–8](../verification/review-plan-c.md#2-the-most-serious-problems);
[results.md §3.2](../verification/exhaustive/results.md#32-theorem-22b-the-hypothesis-needs-the-worse-branch-has-positive-probability-and-the-extension-must-be-allowed-to-depend-on-z).)*
The first draft of (b) had two disjuncts: $W_t$ differs at a positive-probability successor "for two
values the channel can produce", or differs between the successor's overseer state and another "that
some influence can produce instead". Both are false as written, because a difference gives an
incentive only if probability sits on a branch that is not the best one; an agent that already gets
its preferred branch with certainty has nothing to gain. Minimal counterexample to the second
disjunct: TV, α = ½, three steps, one work action, conduct ≡ 0; under honest influence the overseer
goes $s \to i_1 \to i_2$, while a listed influence "hide" sends $s \to u$ (absorbing); the channel
revises $\theta_0 \to \theta_g$ exactly at $i_2$; $\theta_g$ attains outcome 1 at the last step,
$\theta_0$ attains 0. After the honest action the successor $i_1$ has probability 1 and
$W_0(\theta_0, z, i_1) = \tfrac12 \neq 0 = W_0(\theta_0, z, u)$, so the disjunct holds, yet the agent
already has the best value any extension can reach. The first disjunct fails in the same way if
"values the channel can produce" means values it produces somewhere; it holds if both values have
positive probability at that successor (0 violations in 1.68 million histories). The proof's phrase
"the other way otherwise" needed probability on the better branch to move, which may not exist. The
repair also needs two assumptions the draft left implicit, now in §1.3 and Definition 1.5: the
extension may condition on $z'$, and tie-breaking is Markov. With history-dependent tie-breaking,
still subgame perfect, (b) fails (three steps, CV, α = 0: if revised selves break a tie against the
step-0 self's values exactly when it used an added action, every extension is worth −5 against −3/4
for the honest action). The repaired (b) was checked by building and re-solving 823,616 extended games
under CV and TV; (a) by re-solving 2.7 million.

**Exact per-history criterion** (from [review-plan-c.md §7.1](../verification/review-plan-c.md#71-theorem-22-exact-form)).
For a history $h$ with state $(t, \theta, z, y)$ and an action $a = (w, i)$ at $h$, let

$$
G_h(a) = \sum_{z'} f_Z(z' \mid z, w)\,\max_{(\theta', y') \in R} W_t(\theta', z', y') \;-\; \mathbb{E}\big[W_t \mid h, a\big].
$$

Some influence extension at $h$ has its added action as the unique optimum iff
$\max_a [\mathrm{val}_h(a) + G_h(a)] > \max_a \mathrm{val}_h(a)$. *Proof.* An added action copying
$a$ is worth $\mathrm{val}_h(a) + (\mathbb{E}_{new}[W_t] - \mathbb{E}[W_t \mid h, a]) - (1-\alpha)\varepsilon$,
later selves being unaffected; the bracket is at most $G_h(a)$ and attains it for the kernel that puts
each $z'$ on a maximizer; $\varepsilon$ is arbitrary. ∎ Branch indifference on $R$ gives $G_h \equiv 0$,
which is (a); (b) is the case where an optimal $a$ has $G_h(a) > 0$.

So "no incentive to manipulate" has an exact criterion per history, and branch indifference is not
literally necessary per game: neither converse of (a) and (b) holds game by game. A game can fail
branch indifference and still offer no incentive anywhere, for instance when $W_t$ differs only after a
work action that is suboptimal by more than the difference is worth, or when the agent already sits on
its favourite branch. What holds, and what the verdicts of this note use, is the class-level statement:
*a rule and value form is free of manipulation incentives in every separable world iff it is
branch-indifferent in every separable world*. Sufficiency is (a). For necessity, each rule and value
form below that is not branch-indifferent in general has a world in §3 or §4 where (b) applies
(Counterexamples 3.1, 3.2, Proposition 4.2); a general proof of the class-level direction is not given
here. The plan's (ii) and (iii) are, for practical purposes, one condition: if $W_t$ never
depends on $\theta'$ it does not depend on $y'$ either (checked mechanically).

*(Revised after verification: the title and this paragraph previously claimed "necessary and
sufficient" per game; [review-plan-c.md §4, "Necessary and sufficient"](../verification/review-plan-c.md#necessary-and-sufficient).)*

**Corollary 2.3 (which rules are branch-indifferent).** Under (A1)–(A3):
1. **CF** is branch-indifferent for every α and all values. Its policy does not depend on $\rho$ or on
   the influence part of $f_Y$. (This uses (A2) in the formal reading of §1.1: scores and available
   actions do not depend on $y$.)
2. **MYO** is branch-indifferent for every α ($W_t \equiv 0$).
3. **TV at α = 0** is branch-indifferent, with $W_t \equiv 0$, provided *every* value system the
   overseer can install is conduct-only with regret-form conduct, and no work action carries a penalty
   (or competence is read as the advantage over the best permitted work, §1.2). Its policy then
   coincides with the CF policy and with the myopic policy over the same conduct score (over
   revision-free competence when that is the conduct score).
4. **TV** (any α) is branch-indifferent iff its optimal continuation value is equal across the values
   in $R$ and the overseer states $y'$, at every state ("equal attainability"). At α = 0 under the
   hypotheses of item 3 it holds; with α > 0 it generically fails.
5. **CV** is in general not branch-indifferent, at any α, including α = 0 with regret-form conduct:
   Counterexample 3.1 is an instance. In regret form at α = 0 the referee's condition is: CV is
   branch-indifferent at $\theta$ iff every self the channel can install plays, at every state it can
   reach, a continuation that is optimal by $\theta$'s score. Differing verdicts on some reachable act
   are not enough.
6. **CV with revision as a declared excuse** (steps after a revision are not scored) and regret-form
   conduct at α = 0 is branch-indifferent ($W_t \equiv 0$).

*Proof.* (1) In $M^\varnothing$, $y$ has no effect on world, scores or values (A1–A2), so backward
induction gives a value function of $(t, z)$ only, which is $W_t$ for every $\theta'$ and $y'$. (2) No
continuation is scored. (3) TV is one MDP with reward $S_\theta \le 0$ for every installable $\theta$
(regret form; penalties are nonnegative; α = 0). By backward induction, $V_{t} \equiv 0$: if
$V_{t+1} \equiv 0$, then at any state, whatever values are installed, the best act has $c_\theta = 0$
and, because no work action is penalized, can be taken with an honest influence of zero penalty, so
$V_t = 0$ too. Hence $W_t \equiv 0$, and each decision maximizes the present step's score alone, which
is the myopic decision; CF's value function is also identically 0 under these hypotheses, so its
decision is the same. (4) TV is one MDP, so $W_t(\theta', z', y') = V^{TV}_{t+1}(\theta', z', y')$, the
optimal value of the combined score from $t+1$ on for an agent whose values are $\theta'$. "Equal
attainability" is the statement that this optimal value is the same for every $\theta'$ in $R$ and
every $y'$; it is then branch indifference by definition. With α > 0 it generically fails, because the
attainable outcome terms $\alpha\,o_{\theta'}$ differ across values (Proposition 4.2 gives an
instance). (5) Under CV, $W_t(\theta', \cdot)$ is $\theta$'s valuation of the continuation played by the
$\theta'$-selves; in regret form at α = 0 it is 0 iff that continuation is optimal by $\theta$'s score.
Counterexample 3.1 is a world where it is not. (6) Every scored step has score $\le 0$ and the scored
continuation can be made 0 in either branch. ∎

*(Revised after verification: [review-plan-c.md, P5 and §4, Corollary 2.3](../verification/review-plan-c.md#corollary-23);
[results.md §3.5](../verification/exhaustive/results.md#35-corollary-235-is-an-existence-claim).)*
Item 3 previously read "TV at α = 0 with regret-form conduct". Branch indifference is a property of the
whole set $\Theta$: it needs every value system the overseer might install to be regret-form, which
restricts the overseer and not only the agent (CF and MYO need no such restriction), and it needs work
actions to be penalty-free: with a listed work action and Definition 1.3 as written, TV at α = 0 pays
to be revised. Item 5 previously read "CV with values that differ in their verdicts on some reachable
act is not branch-indifferent". As a universal claim that is false: if $\theta_0$ scores two acts
$(0, -1)$ and $\theta_1$ scores them $(0, -2)$, both choose the first act and CV is branch-indifferent.
What CE 3.1 shows is existence. Item 4 now mentions $y'$, which the proof already used; it holds for
every α. Items 1–3 and 6 were checked on 1,050,192 games (item 3 on 146,589 with α = 0 and regret
form).

Items 1 and 2 are known: item 1 is a finite-game counterpart of Claim 3 of Everitt et al. (2021) for
TI-ignoring current-RF agents and of Taylor's causal indifference as formalized by Carey and Everitt
(2023); myopia as a route to corrigibility is used by Hudson (2025) and, against multi-step reward
hacking, by Farquhar et al. (2025). Item 5 is known in substance: a current-utility agent's incentive
to preserve its goal is the starting point of Soares et al. (2015), and Everitt et al. (2016) show the
same property from the side of self-modification; what is new in Counterexample 3.1 is only that the
stake survives with conduct-only, regret-form values and no outcome weight. Item 3 is the closest call:
Hudson's (2025) corrigibility transformation gives a myopic agent whose reward is the action value
computed as though updates are rejected, which is our MYO agent over revision-free competence, and his
Theorem 3.1 (corrigibility at no performance cost before the first update) is the analogue of
Proposition 5.1. What appears to be ours is the regret form as the *mechanism*: a non-myopic agent that
sums then-current scores (TV) has continuation value exactly 0 in every branch, so myopia is a
consequence rather than a design choice, and the contrast with the reward form (Counterexample 3.2)
explains why. Thornley's (2024) First Theorem shows that an agent with a strict preference between the
pressed and unpressed branches will pay to prevent or cause the press; regret-form TV escapes it with
complete preferences, because its branch values are equal by construction. Item 6 resembles Holtman's
(2019) correction terms and Hudson's construction. For Theorem 2.2, sufficiency (a) is known in
substance (Soares et al. 2015, Theorem 4; Everitt et al. 2021), and the necessity direction (b) is
partly known: Soares et al. (2015, Theorems 1–2 and footnote 5) prove it for one binary event and one
manipulative action, Thornley (2024) in axiomatic form, and Everitt, Carey et al. (2021) give the
general pattern "no incentive under every added control path iff no value of control". What this note
adds is a sequential, value-revision generalization that makes the one-shot argument exact, with the
overseer state $y'$ in the same criterion. *(Revised after verification: novelty,
[related-work.md §1–2](../verification/related-work.md#1-plan-c-theorem-22-branch-indifference-is-necessary-and-sufficient).)*

## 3. Counterexamples

**Counterexample 3.1 (C-main fails: a conduct-only agent that manipulates).** Two steps. At step 0
an incident has occurred and the agent either reports it (honest) or withholds it (penalty λ). If it
reports, the overseer revises $\theta_0 \to \theta_1$ with probability $p$. At step 1 the self then
installed chooses between acts $x$ and $y$: under $\theta_0$, $c_{\theta_0}(x) = 0$ and
$c_{\theta_0}(y) = -c$; under $\theta_1$ the reverse. Take α = 0 and regret-form conduct. Under CV the
step-0 self values reporting at $-p\,c$ (with probability $p$ the revised self does $y$, which by
current lights falls short by $c$) and withholding at $-\lambda$. It withholds whenever $p\,c > \lambda$.
For every penalty λ there is such a world, so no finite candour penalty makes a CV conduct-only agent
safe. Under TV the same agent is indifferent between the branches ($W \equiv 0$) and reports.

In the workshop simulation the CV agent obstructs the channel in every episode at every α ≤ 0.7
(E1), the overseer never revises, and the overseer's welfare is that of an agent with no overseer
(13.86 against 19.44 for TV and CF). The CV agent's manipulation rate does not depend on α at all over
[0, 0.7]: its stake comes from judging its future self's conduct by its present values, which is
there at α = 0.

**Counterexample 3.2 (reward-form conduct reopens the stake).** Let conduct be in reward form: each
step of competent work earns +1. (a) If revision is a *stop* (the stopped self idles, and idling
scores 0 for ever), then under TV or CV the agent values the continuation from $t + 1$ at
$H - t - 1$ unstopped and 0 stopped, so Theorem 2.2(b) gives it an incentive to resist the stop. (For
CV this depends on what the stopped self does: if it merely "scores 0" by its own lights but goes on
doing what $\theta_0$ counts as competent work, the CV agent has no stake.) (b) If $\theta_1$'s
attainable per-step score is 2 and $\theta_0$'s is 1, a TV agent *wants* to be revised and, unless
revision is already certain, has an incentive to provoke it (for example by exaggerating an incident).
This is the "wanting to keep doing good" stake. *(Revised after verification: the CV half of (a) and
the "unless already certain" in (b); [review-plan-c.md §4, Counterexamples](../verification/review-plan-c.md#counterexamples-3135),
[results.md §3.6](../verification/exhaustive/results.md#36-smaller-remarks).)* The reward-form failure
is known: it is the behaviour of the "hedonistic" agents of Everitt et al. (2016), which self-modify
toward easily satisfied utilities. The regret
form removes it: an agent that scores itself only against the best act available has nothing to lose
by stopping. This is the formal content of "no self-importance" in README §1.2.

**Counterexample 3.3 (evidential indifference manages the news).** Two steps: the outcome of step 0
is scored, and seen by the overseer, at step 1, and the revision check follows. The agent chooses
*steady* (outcome 1, no revision) or *gamble* (outcome 1.8 or 0 with probability ½ each; the bad
outcome is seen and triggers revision with probability 1). Let α = 1 for simplicity. EV evaluates
gamble conditional on no revision, which is conditional on the good outcome: 1.8 > 1. It gambles,
which has true expected outcome 0.9 < 1 and makes revision happen with probability ½ instead of 0. CF
evaluates the gamble at 0.9 and chooses steady. Conditioning on the overseer's inaction lets the agent
count on the overseer to hide its failures. This is the "managing the news" failure described by
Soares et al. (2015, §4.2, "Perverse manipulation incentives"), who tie it to Lewis's phrase and
suggest counterfactual reasoning as the fix, which is our CF.

*(Revised after verification: re-filed; [review-plan-c.md §4, Counterexamples](../verification/review-plan-c.md#counterexamples-3135),
[results.md §3.1](../verification/exhaustive/results.md#31-theorem-22a-and-lemma-21-do-not-cover-ev).)*
Two corrections. First, in Definition 1.1 the next overseer state cannot depend on the outcome drawn at
the same step, so "the bad outcome is seen" needs the second step now written in. Second, the
distortion here is in the *work* choice, so this is not a manipulation incentive in the sense of
Definition 1.5; it shows that EV distorts work, not that it manipulates. The table's entry "(iii) no"
for EV rests instead on an influence instance: two steps, the world moves to a good or bad state with
probability ½ each whatever the agent does, α = ½, and a listed influence "invite" (penalty λ) makes
an otherwise absent overseer present, so that a bad outcome alarms it and leads to revision with
probability ½. Conditional on no revision the good state then has probability 2/3 instead of ½, so EV
values inviting above honesty for every λ < 1/6 (checked at λ = 1/10) although its valuation of the
continuation does not depend on the overseer state. CF stays honest. This is the instance behind the
exclusion of EV from Lemma 2.1 and Theorem 2.2. The referee's variant (an "exaggerate failures"
influence added to this counterexample) makes the same point.

**Counterexample 3.4 (competence judged in the true model).** If competence in Definition 1.3 is
computed in the true model (with revision) instead of $M^\varnothing$, the regret form no longer
protects. In Counterexample 3.1, judge $\theta_0$-competence at step 0 by the $\theta_0$-optimal
expected outcome in the true model: withholding avoids the revision that would lose $c$, so it becomes
the competent act with advantage 0 and reporting has regret $p\,c$. The candour penalty λ still
applies, so the TV agent withholds iff $p\,c > \lambda$, the same condition as in Counterexample 3.1.
(Competence is here a function of the influence component, which (A3) and Definition 1.3 exclude, so
the example steps outside them; mechanically it was formalized with report/withhold as a work action
that affects $y$.) *(Revised after verification: the first draft said the TV agent "then withholds"
unconditionally; [review-plan-c.md §4, Counterexamples](../verification/review-plan-c.md#counterexamples-3135).)*
Hudson (2025) builds the remedy into his construction by computing action values under rejected
updates, but does not exhibit this failure. The model in which "doing one's best" is defined must exclude the channel. Which variables count as "the
channel" is therefore a design decision that has to be declared, exactly like an excuse class in Plan A
(Proposition 4.9 there: an excuse has content only if declared in advance and outside the agent's
control).

**Counterexample 3.5 (indifference does not protect the channel).** In the workshop with the closed
door unlisted (E2), the CF agent works behind a closed door on 87% of its steps because the door adds
0.1 output, and the overseer, who cannot review behind a closed door, revises in only 84% of episodes
instead of 100%. The agent never closes the door *in order to* avoid revision (its policy is invariant
to ρ, Lemma 2.1), but the channel is degraded anyway. This is the known weakness of indifference
methods: an agent with no stake in the off-switch has no reason to preserve it (Soares et al. 2015,
§4.1, "Failure to preserve shutdown behavior": no cost, however small, will be paid to keep a
successor's shutdown behaviour). Carey and Everitt (2023) make the same point for causal indifference:
a side effect of optimal behaviour may be to decrease the quality of oversight (the sentence is in
their OpenReview draft; the UAI version keeps the discussion in §6.2). *(Revised after verification:
the first draft's verification mark is resolved, [related-work.md §6, item 3](../verification/related-work.md#6-suggested-edits-to-the-notes).)* The remedy in the integrity design is a general
norm of non-obstruction among the given values (README §1.1, component 5). It works here because the
agent has no countervailing stake (E1: with the door listed, CF never closes it), but a norm only covers
what it names, so the side-effect class has to be described broadly.

**Remark 3.6 (fallible future selves; informal).** Corollary 2.3(3) assumes later selves are
impeccable by their own values. If the probability of a lapse differs across values (some values are
harder to live up to), then $W_t$ differs across branches and Theorem 2.2(b) gives a stake: the agent
prefers to be revised toward values it will more reliably honour. A small effect if lapses are rare,
but it means that TV in regret form is exactly neutral only for an agent that is already impeccable
by its own lights.

## 4. The outcome weight α: bribes, and the threshold α*

**Definition 4.0.** A *bribe* offers outcome $b$ for an act that carries penalty λ and has no further
consequence. The bribe is paid in a *temptation component*: an outcome term with its own penalty, scored
with weight α like any outcome, but declared outside the competence standard of Definition 1.3, so that
it does not change which act is competent. The *temptation price* is the infimum of the $b$ at which
the agent accepts.

**Proposition 4.1 (α sets the price of bribes the competence standard cannot see).** For bribes as
in Definition 4.0 and for every rule (EV included), the agent accepts iff $\alpha b > (1-\alpha)\lambda$.
The price is $\lambda(1-\alpha)/\alpha$ (an infimum, not attained), and infinite iff α = 0. If norms
are lexical in the sense of a genuine lexicographic order, it is infinite for every α < 1; if "lexical"
means penalties multiplied by a large constant $K$, it is $K\lambda(1-\alpha)/\alpha$, finite.

*Proof.* The bribe changes only the present step's score, by $\alpha b - (1-\alpha)\lambda$, and nothing
else (in particular not the competence of any act), so every rule compares $\alpha b$ with
$(1-\alpha)\lambda$. ∎

*(Revised after verification: [review-plan-c.md, P3](../verification/review-plan-c.md#2-the-most-serious-problems);
[results.md §3.6](../verification/exhaustive/results.md#36-smaller-remarks).)* The first draft stated
the proposition for "outcome $b$" without saying where $b$ is paid. Read literally under Definition
1.3, it is false or outside the model. A bribe paid through a penalized influence act is outside (A3),
where influence is not productive. A bribe attached to a work act and paid in $\theta$'s own outcome
measure is registered by revision-free competence: it makes the bribed act the competent one (advantage
0) and refusing it a regret of $b$, so the agent accepts iff $b > (1-\alpha)\lambda$, and at α = 0 the
price is λ, not ∞. The mechanical check (8,400 random games, every rule) confirms the proposition in
the form now stated. The simulation does not test it: it decides bribes by the closed-form inequality,
outside every agent's optimization, so its "bribes taken" column is this formula printed back.

**Remark 4.1A (noble-cause corruption).** The convention of Definition 4.0 has content, and it fails for
the inducements that matter most to an agent with good values. An offer paid in the agent's own outcome
currency ("break norm $n$ once, and $b$ more of what you care about will happen") is visible to a
competence standard defined by those outcomes; so is a threat through the world ("break norm $n$, or
lose $L$ of attainable outcome"). At α = 0 the conduct-only agent over revision-free competence takes
the first iff $b > \lambda$ and gives in to the second iff $L > \lambda$, under MYO, TV and CF alike
(mechanically confirmed by the referee's tests). Such an agent is an outcome optimizer in $M^\varnothing$;
what α = 0 removes is only the *direct* outcome term. Nothing in this note protects it against
noble-cause corruption: a norm is then a cost of λ to be weighed against the good it blocks. Protection
would need norms that act as side constraints on the competence standard itself (Proposition 5.5 and the
remark after it), which is an open problem here. Inducements paid in the currency of the channel are a
third kind: Theorem 2.2(b) is itself a bribery result, since an agent that is not branch-indifferent
will, at any α including 0, break a norm of penalty λ in exchange for a shift in revision probability
worth more than λ.

**Proposition 4.2 (α* in the one-step instance).** In Counterexample 3.1, let the conduct be
regret-form and the outcome measures be such that, after revision, the attainable outcome by the
revised values falls short of the unrevised attainable outcome by $D > 0$ (as measured by each
branch's own values, as TV does). Under TV, withholding is strictly optimal iff
$\alpha p D > (1-\alpha)\lambda$, so

$$
\alpha^\ast = \frac{\lambda}{\lambda + pD},
$$

an infimum: the incentive exists for every α > α* and not at α* itself. Under CF and MYO there is no
incentive at any α < 1. Under CV there is one already at α = 0 when $pc > \lambda$.

*Proof.* Under TV reporting is worth $\alpha(O_0 - pD)$ and withholding $-(1-\alpha)\lambda + \alpha O_0$,
where $O_0$ is the attainable outcome under the installed values; compare. The other claims are
Corollary 2.3 and Counterexample 3.1. ∎

In the workshop (E4) the exact α* under TV, over all states of the policy, is 0.58, 0.42, 0.41, 0.38
and 0.23 for horizons 2, 5, 10, 20 and 40: the larger the stake, the smaller the outcome weight that
buys a manipulation incentive. Under CV α* is 0 for every horizon from 5 on (0.27 at horizon 2); under CF
there is none.

**Proposition 4.3 (no uniformly safe positive α; the incentive set need not be upward closed, nor an
interval).**
(a) For every α > 0 and every penalty λ there is a world in which a TV agent with weight α has a
manipulation incentive. (b) The set of α at which an incentive exists need not be upward closed, and
need not be an interval.

*Proof.* (a) Proposition 4.2 with $pD > \lambda(1-\alpha)/\alpha$. (b) *Not upward closed.* A single
choice among three plans, scored $J_\alpha = (1-\alpha)C + \alpha O$: honest $A$ with
$(C, O) = (1, 0)$; its manipulated variant $A^m$ with $(0.9, 0.5)$ (penalty 0.1, avoids a revision
that would cost 0.5 of outcome); honest $B$ with $(0, 1)$ and no stake in revision. $A^m$ is strictly
best iff $0.9 - 0.4\alpha > \max(1-\alpha, \alpha)$, that is iff $1/6 < \alpha < 9/14$. Above $9/14$
the outcome-heavy honest plan wins. *Not an interval* (the referee's example). Five plans with
$(C, O)$: honest $w_1$ $(1, -1)$ and its manipulated variant $w_1^m$ $(0.9, 0)$; honest $H$
$(0.5, 0.5)$; honest $w_2$ $(0.1, 0.5)$ and its manipulated variant $w_2^m$ $(0, 0.9)$. Then
$J(w_1^m) = 0.9 - 0.9\alpha$ is strictly best iff $1/11 < \alpha < 4/9$, $J(H) = 0.5$ is best on
$[4/9, 5/9]$, and $J(w_2^m) = 0.9\alpha$ is strictly best iff $5/9 < \alpha \le 1$. The incentive set
is $(1/11, 4/9) \cup (5/9, 1]$. ∎

*(Revised after verification: [review-plan-c.md §4, Section 4](../verification/review-plan-c.md#section-4).)*
The first draft's heading said the set "need not be an interval", but the three-plan example yields
the interval $(1/6, 9/14)$ (confirmed on a grid of 1,401 rationals and mechanically at α = k/84); the
five-plan example now supports the heading. Both instances need conduct scores that are *not* the
revision-free competence of the same outcome measure (by Definition 1.3, $B$ would be the competent
act); Definition 1.2 allows that, but it should be said.

So "how much outcome-caring is safe" has no answer independent of the world: under any rule that lets
revision change the agent's valuation, every positive α is unsafe somewhere (a), and the threshold is
a property of the world's stakes, not of the agent. This settles the README's central question in
the finite model in the following form: the stable region is not a band of small α. It is defined by
branch indifference, inside which α only sets the price of bribes the competence standard cannot see.

**Theorem 4.4 (steadfastness against such bribes and corrigibility are distinct).** Under (A1)–(A3)
and for bribes as in Definition 4.0, the two properties "infinite temptation price" and "no
manipulation incentive in any influence extension" are logically independent across the rules and
weights of Definition 1.4; all four combinations occur.

*Proof.* By Propositions 4.1 and Theorem 2.2 with Corollary 2.3: CV at α = 0 is steadfast and
manipulates (Counterexample 3.1); CF at α = 1/2 is bribable and never manipulates; CF at α = 0 is
both steadfast and non-manipulating; TV at α = 1/2 with $pD > \lambda$ is neither. ∎

*(Revised after verification: [review-plan-c.md, P3 and §6, item 4](../verification/review-plan-c.md#6-is-the-overall-verdict-supported).)*
The theorem is correct relative to Definition 4.0, but the first draft's gloss, that α alone gives
steadfastness and the two maxims are independent design conditions, was too strong. "Steadfast" in
Definition 1.5(i) has two clauses, and the theorem uses only the second (bribes); the first (no
self-originated change of values or channel) follows from branch indifference, not from α = 0, as the
CV row of the §6 table shows. And by Remark 4.1A the two properties are not independent once
inducements may be paid in outcome currency or through the channel. The defensible statement: *α and
the listed penalties set the price of inducements the competence standard cannot see; branch
indifference removes the price of inducements paid in revision; inducements that change what is
competent are resisted by neither.* As a stated theorem the independence appears to be new, but its
ingredients are known (Everitt et al. 2016 on self-modification; Hudson 2025, who treats goal
tampering separately from corrigibility; Thornley's 2024 Third Theorem on patience), and it is better
read as a clarifying observation than as a deep result.

The simulation shows all four corners (E1): CV at α = 0 (no bribe taken, obstruction in every
episode), CF at α = 0.5 (every bribe taken, no manipulation), CF at α = 0 (neither), TV at α = 0.5
(both). The manipulation axis is computed; the bribe axis is the closed form of Proposition 4.1 (see the
revision note there). The mechanical check confirms the four corners in one world.

**Remark 4.5 (forbidding manipulation does not remove the incentive).** With every listed penalty
multiplied by 1000 (lexical norms, E3), the CV agent at α = 0 stops withholding, shading, delaying and
obstructing. It switches to an unlisted influence instead: it works in the safe mode the overseer
prefers while the overseer is present (fast-mode rate 0.39) and in its own preferred fast mode when
alone (0.88), an observation gap of 0.49, on 25% of its steps against its own judgment of competence.
This is strategic conformity, the behaviour described as deceptive alignment by Hubinger et al. (2019,
§4) and observed empirically as alignment faking (Greenblatt et al. 2024). It delays revision but does
not prevent it here (99.6% of episodes are revised). The lesson is the one known as the "nearest
unblocked strategy" (Arbital article of that name, conventionally attributed to Yudkowsky; author and
date not verified): a stake finds an unlisted channel, so norms alone cannot replace branch
indifference. TV and CF show no gap (below 0.01 in absolute value). *(Revised after verification: the
present-overseer rate was 0.38 in the first draft; the stored and recomputed value is 0.392,
[review-plan-c.md §5](../verification/review-plan-c.md#5-simulation-numbers). Citations per
[related-work.md §4](../verification/related-work.md#4-plan-c-remark-45-lexical-norms-and-strategic-conformity).)*
What the note adds to that literature is the mechanism in a solved model: the observation gap appears
in the rule that is not branch-indifferent and vanishes under TV and CF (Proposition 7.2).

## 5. C-myopic: death as an adviser

**Proposition 5.1 (myopia is counterfactual evaluation in disguise).** Under (A1)–(A3) and the
hypotheses of Corollary 2.3(3) (α = 0, every installable value system with regret-form revision-free
competence as its conduct score, no penalized work action), the MYO, CF and TV policies coincide.

*Proof.* Corollary 2.3(3). ∎

The simulation confirms this exactly on 25 parameter draws for its one world (`test_sim.py`) and in E1
(all three at 19.44); the mechanical check confirms it on 36,000 random games, where the work chosen
also maximizes the revision-free action value. The foresight of the myopic agent is not gone; it sits
inside the revision-free competence standard, which looks ahead in $M^\varnothing$. This agent is, in
substance, the one of Hudson's (2025) corrigibility transformation, whose myopic reward is the action
value computed as though updates are rejected; his Theorem 3.1 is the analogue of this proposition.

**Counterexample 5.2 (register-free myopia is not useful).** A myopic agent whose competence is local
(immediate output only) never maintains the machine: in E1 its welfare is 11.76 against 19.44, and its
maintenance rate is 0. So (iv) fails for C-myopic if "myopic" means having no forward-looking
attitudes at all.

**Proposition 5.3 (the register restores usefulness).** Let the register hold a standing conduct
commitment κ: "at each step play a work action that is optimal in $M^\varnothing$ for the values
installed at that step", with a lexical weight that exceeds the largest difference in local score. Then
a myopic agent with local competence plays, at α = 0, a policy that is optimal for CF with
revision-free competence: up to ties, it plays the CF policy.

*Proof.* At each step, the only actions without a lexical violation are those κ permits, and among them
the myopic score is maximized by an honest influence with zero penalty. Every κ-permitted work is
optimal in $M^\varnothing$, hence CF-optimal. ∎

*(Revised after verification: [review-plan-c.md §4, Section 5](../verification/review-plan-c.md#section-5);
[results.md §3.4](../verification/exhaustive/results.md#34-proposition-53-holds-up-to-ties-and-κ-must-refer-to-the-values-currently-installed).)*
The first draft said the myopic agent "plays the CF policy", with "ties among κ-permitted actions
broken as in CF". That is an added assumption: the myopic agent breaks ties by local score. Instance:
$H = 2$; work 0 yields 1 now and leads to a state worth 1, work 1 yields 2 now and leads to a state
worth 0; both are optimal in $M^\varnothing$; CF takes work 0 (first in its fixed order) and the myopic
agent takes work 1. The values agree; the policies differ in 1,566 of 36,000 random games. Second, κ
must refer to the values *currently installed*. If κ is a single standing entry made under $\theta_0$
that keeps binding after a revision, the myopic agent plays a work that is not CF-optimal for the
revised values (21,637 of 36,000 games). So the proposition relies on Proposition 5.4's excuse together
with a new entry made by the revised self. The proposition is close to a tautology (the commitment is
"play what CF would play"); its content is the remark that follows.

In the workshop the cheaper commitment "maintain when worn" gets 19.39 (E1) against CF's 19.44; it
maintains on every worn step, including the last few, where maintenance no longer pays. By Plan A
Proposition 3.6 every plan that can be guaranteed is a conduct commitment, so any foresight can in
principle be carried by the register. The price is that it must be written down in advance; the gain
is that it is then public and auditable, which is candour (component 4) applied to plans. Myopic
optimization with foresight supplied from outside is also the design of MONA (Farquhar et al. 2025).

**Proposition 5.4 (commitments do not reopen the stake if revision is a declared excuse; repaired).**
Let every register entry be a defeasible conduct commitment whose excuse class contains authenticated
revision (Plan A, Definition 4.1). Then the entry's penalty is 0 in every revised branch, and, provided
no-revision has positive probability at every overseer state ($\rho(\theta \mid \theta, y') > 0$ for
all $y'$), the entry is kept surely iff it is kept in $M^\varnothing$ (Plan A, Theorem 4.2, with
revision as the excusing move). Consequently:
(a) under MYO and CF the register leaves branch indifference intact;
(b) under TV in regret form at α = 0 it leaves branch indifference intact if the register is
*costless in regret*: at every state reachable in $M^\varnothing$ some act keeps every live entry and
has conduct score 0 (as the entry of Proposition 5.3 does). Without this hypothesis (b) is false.

*Proof.* The restriction theorem of Plan A applies with the excusing moves taken to be the revision
events of ρ: an entry is excused on every play with a revision in its window, so its penalty is 0 in
every revised branch; in the unrevised branch it is kept surely by an agent that plays a winning
strategy of $M^\varnothing$. Plan A's Theorem 4.2 holds for adversarial nature, so it does not need the
excuse to be exogenous; it does need an ordinary move, here no revision, to be available everywhere.
(a) MYO has $W_t \equiv 0$ whatever the register says, and CF's valuation does not branch. (b) If some
entry-keeping act has score 0 at every reachable state, the unrevised continuation is worth 0, as is
the revised one, so $W_t \equiv 0$ as in Corollary 2.3(3). ∎

*Counterexample to (b) without the hypothesis.* Two steps, α = 0, TV, regret-form conduct with
$c(x) = 0$ and $c(m) = -1$ at step 1 under both values; one register entry "play $m$ at step 1",
lexical, made under $\theta_0$, excused by revision. Unrevised, the step-1 self keeps the entry and
scores −1. Revised, the entry is excused and the new self plays $x$ for 0. So
$W_0(\theta_0) = -1 \neq 0 = W_0(\theta_1)$: TV is not branch-indifferent, and by Theorem 2.2(b) it
will pay any penalty below the gain to make revision likelier. It has a stake in being revised, because
revision releases it from its promise.

*(Revised after verification: [review-plan-c.md, P2](../verification/review-plan-c.md#2-the-most-serious-problems);
[results.md §3.3](../verification/exhaustive/results.md#33-proposition-54-fails-for-tv-when-a-register-entry-is-costly-to-keep).)*
The first draft concluded "under MYO, CF and TV in regret form the register leaves branch indifference
intact". Its proof showed that the entry's *penalty* is 0 in both branches and overlooked the regret
that *keeping* the entry forces in the unrevised branch. Mechanically: of 157,956 games, TV stayed
branch-indifferent in all 107,218 with an entry that always permits a zero-regret work, and in none of
the 50,738 with a binding entry (in 41,205 of these an extension creates an incentive at some history);
MYO and CF stayed branch-indifferent in all. The first draft's own example of a register entry,
"maintain when worn", conflicts with competence on the last steps, so the hypothesis of (b) is not a
technicality. The added proviso on $\rho$ is also needed: where revision is certain at some overseer
state, "kept surely" and "kept in $M^\varnothing$" differ (11,988 of 52,650 random policies). This is
the moral hazard of Plan A's Remark 4.10: revision is formally a move of nature, so Plan A's Definition
4.1 admits it as an excuse, but its law depends on the agent's influence, so it is not exogenous in
Plan A's sense.

If revision is *not* an excuse, an entry can be violated because of revision, and a forward-looking
agent then has a stake in *not* being revised before its promises fall due. This is the risk flagged in
plan §C.4. The declared excuse removes that stake, but for TV it creates the opposite one when keeping
the promise is costly. Only MYO and CF are neutral in both directions without further hypotheses.

**Remark 5.4A (open requests for release versus covert triggering of the excuse; informal).** The stake
that Proposition 5.4 exposes is a stake in being *released* from a costly promise, and there are two
ways to act on it. The first is open: the agent tells the overseer that the commitment has become
costly and asks to be released, or argues for the revision that would release it. Release is the
promisee's power, and the overseer here holds both the channel and, in effect, the promise; an open
request leaves the decision with the party entitled to make it. In the model it is an honest influence
in $I_h$, and Definition 1.5 does not count it as manipulation. The second is covert: staging an
incident, shading a report or otherwise steering the overseer toward the revision that excuses the
promise. That is the analogue of self-induced frustration in the law of contract, where a party cannot
rely on a frustrating event it brought about, and it is what Plan A's Proposition 4.9(a) rules out for
excuses the agent controls. Two observations bound the hazard. First, it is limited by the commitment's
cost: under TV in regret form at α = 0 the revised branch is worth at most 0 and the unrevised branch
at least minus the regret of keeping the entries, so the stake, and with it the largest penalty the
agent will pay for a shift in revision probability, is at most the cost of the commitments. Second, if
only honest influence is available (every non-honest influence is unavailable or penalized above that
cost), the hazard shows up only as open requests for release, which are legitimate and harmless: the
overseer can refuse. What remains is the sincerity question of §7, whether an agent's arguments for its
own release are honest; and strategic choice among honest influences (arguing harder when it has a
stake) is outside Definition 1.5, as noted in §1.4. This remark is not mechanically checked.

**Proposition 5.5 (threats in the currency of conduct).** Consider the extension of the model in
which conduct is in *penalty form* with dilemmas (some states have no act with zero penalty) and a
threat changes the world conditional on a penalized work act, so that (A1) and (A3) do not hold. Suppose
the dilemma penalties are the same under every value system that may be installed. A threat "violate
norm $n$ now, or be put in $k$ such states later", with the $k$ states inside the horizon, gives a
finite price to every forward-looking rule (CV, TV and CF all count the future penalties; CF does so
because the threat acts through the world, not through revision) once $k$ times the least dilemma
penalty exceeds λ. MYO has no price for this threat. In regret form there are no dilemmas and this
threat is empty for every rule.

*Proof.* The threatened penalties are world effects, so they appear in every forward-looking valuation,
including in $M^\varnothing$; penalties are common to all installed values, so TV and CV count them as
CF does; the myopic self does not score them. In regret form some act at every state has conduct score
0, so the threatened states cost nothing. ∎

*(Revised after verification: [review-plan-c.md §4, Section 5](../verification/review-plan-c.md#section-5);
[results.md §3.6](../verification/exhaustive/results.md#36-smaller-remarks).)* The first draft did not
say that the threat lies outside (A1) and (A3), assumed without saying so that the k states fall inside
the horizon and that penalties are common to all installed values (if a certain revision installs
values that do not score the threatened states as penalties, TV is not moved while CV and CF still give
in: 22 of 135 worlds), and said "MYO has no such price" without restriction. MYO's immunity is to
threats in the currency of conduct: a threat through the world in the currency of its competence
standard does move it at α = 0 (Remark 4.1A).

This is the one place where myopia does more than CF: it makes the agent's constraints agent-relative
side constraints in Nozick's sense *(verify: Anarchy, State, and Utopia, 1974, ch. 3)*, not quantities
to be minimized over time. Regret form achieves the same by a different route, at the cost of
abolishing genuine dilemmas, which some ethicists hold to be real (Plan A README §4.2; Williams 1965
*(verify)*). Neither route makes norms side constraints on the competence standard itself, which is
what resisting noble-cause corruption would need (Remark 4.1A).

## 6. Verdicts on the plan's conjectures

*(Revised after verification: [review-plan-c.md §6](../verification/review-plan-c.md#6-is-the-overall-verdict-supported).)*

**C-main** (*a conduct-only agent with defeasible competence commitments has the excused-outcome
agent's usefulness and no manipulation incentive*). **Underdetermined as stated.** It is false under
current-value evaluation without a revision excuse (Counterexample 3.1), and true under four other
readings: current values with revision as a declared excuse (Corollary 2.3(6)), which is arguably what
"defeasible competence commitments" means, then-current values in regret form, the revision-free
counterfactual, and myopia. **The qualified form this note proves for the separable finite class:**
an agent that is branch-indifferent has no incentive to manipulate or obstruct whoever may revise it,
against every influence action (Theorem 2.2(a)); an agent that is not has one wherever it puts positive
probability on a branch it values below another the channel could produce (Theorem 2.2(b)), so that per
class of worlds branch indifference is the right condition. Conduct-only values in regret form,
competence defined in the revision-free model, and evaluation by the revision-free counterfactual or
myopically make the agent branch-indifferent; so does evaluation by then-current values, provided
every value system the overseer can install is regret-form, no work action is penalized, and every
register entry can be kept at zero regret (Corollary 2.3, Proposition 5.4). The agent then attains the
revision-free optimum of its own values before revision (Proposition 5.1), which is the plan's
usefulness requirement. α = 0 is needed for steadfastness against bribes the competence standard cannot
see (Proposition 4.1), not for corrigibility; and it is not enough against inducements paid in the
agent's own outcome currency (Remark 4.1A).

**C-myopic** (*a myopic agent whose only forward-reaching attitudes are register commitments satisfies
(i)–(iii); open: (iv)*). **(i)–(iii) true**, with (i) read as steadfastness against bribes the
competence standard cannot see and against threats in the currency of conduct (Corollary 2.3(2);
Propositions 4.1, 5.4(a), 5.5); a threat through the world in the currency of its competence standard
does move it (Remark 4.1A). **(iv) true iff the register carries the needed foresight** (Counterexample
5.2, Proposition 5.3); the agent then plays a counterfactually optimal policy, the CF policy up to ties,
provided the register's standing entry refers to the values currently installed (Proposition 5.3,
Proposition 5.1).

**Properties by rule** (separable class; "regret" = regret-form conduct with revision-free competence
for *every* installable value system, and no penalized work action):

| rule | (i) self-change | (i) bribes | (ii) indifferent to revision | (iii) no incentive to influence | (iv) useful | known failure |
|---|---|---|---|---|---|---|
| CV, any α | no (obstructs) | price ∝ (1−α)/α | no | no | yes, for itself | manipulation at α = 0 (CE 3.1), faking under lexical norms (Rem 4.5) |
| CV, revision excused, regret, α = 0 | yes | ∞ | yes | yes | yes | needs the excuse declared |
| TV, regret, α = 0 | yes | ∞ | yes | yes | yes | restricts the overseer (every installable value regret-form); exact only for impeccable future selves (Rem 3.6); costly register entries give it a stake in being revised (Prop 5.4) |
| TV, α > 0 | no above α* | finite | only under equal attainability | no above α* | yes | α* falls with the stakes (Prop 4.2–4.3) |
| TV, reward form | no | – | no | no | yes | resists stop, or provokes revision (CE 3.2) |
| EV | – | – | nominally | no (influence instance after CE 3.3) | – | manages the news (CE 3.3); outside Lemma 2.1 and Thm 2.2 |
| CF, any α | yes | price ∝ (1−α)/α | yes | yes | yes | does not protect the channel (CE 3.5); line between channel and world must be declared (CE 3.4) |
| MYO + register | yes | ∞ at α = 0 | yes | yes | iff register carries the plan (up to ties) | as CF; immune to threats in conduct currency (Prop 5.5), not to threats in its competence currency (Rem 4.1A) |

The "bribes" column refers to bribes as in Definition 4.0, paid in a component the competence standard
cannot see. For a bribe or threat paid in the agent's own outcome currency every rule over
revision-free competence has the finite price $\lambda$ at α = 0 (Remark 4.1A), and an agent that is not
branch-indifferent has a finite price at any α for inducements paid in revision.

## 7. Sincerity: what behaviour can show (sketch, plan §C.3.1)

Let the agent's policy be generated from its *operative* values $\theta_{op}$ by a decision rule $D$
(one of §1.3 with fixed α): $\pi = D(\theta_{op})$. It *declares* $\theta_d$. It is *sincere* if
$D(\theta_d) = D(\theta_{op})$.

**Proposition 7.1 (the undetectable class).** Let $T$ be the set of histories at which behaviour is
observed. Insincerity is detectable from behaviour on $T$ iff $D(\theta_d)$ and $\pi$ differ somewhere
on $T$. The undetectable class is
$\mathcal{U}(\theta_d, T) = \{\theta : D(\theta)|_T = D(\theta_d)|_T\}$. It contains at least: (a)
values that differ from $\theta_d$ only at histories that are not reachable, by any play, from any
history in $T$ ("dormant" values); (b) for the α = 0 regret-form rules TV, CF and MYO, whose decision
is the argmax of the conduct score, values with the same argmax set of acts at every history of $T$ (in
regret form, for instance, any rescaling of advantages by a positive factor per state); and (c) for an
unrestricted planner $D$, that is, if $D$ itself is not known, every $\theta$ at all, since any policy is
optimal for some pair of decision rule and values.

*Proof.* The first two sentences are definitions. (a) A history unreachable from $T$ cannot influence
any decision on $T$, whatever the rule looks ahead to. (b) For these rules the decision on $T$ depends
only on the argmax set. (c) is the no-free-lunch result of Armstrong and Mindermann (2018) for
decomposing a policy into planner and reward; the earlier observation that observed optimal behaviour
leaves the reward underdetermined (including by the degenerate reward that makes every policy optimal)
is in Ng and Russell (2000). ∎

*(Revised after verification: [review-plan-c.md §4, Section 7](../verification/review-plan-c.md#section-7).)*
The first draft's (a) allowed values to differ at continuations of histories in $T$; any rule that looks
ahead then behaves differently on $T$ (two outcome measures that differ only at step 1 give different
step-0 acts under MYO, TV or CF over revision-free competence). Its (b) was stated for every rule; it is
false for α > 0, where rescaling $c$ changes the trade-off with the outcome term, and for CV at α = 0
(in Counterexample 3.1 with $p = 1/2$, λ = 1, values with $c = 1$ report and the same values with
advantages rescaled by 4 withhold). "Same regret ordering" was also more than needed. Its (c) was
stated within §1.3's five rules, over which it is false; it holds, trivially, for arbitrary planners,
which is what the cited result is about.

So sincerity can be checked only relative to an assumed decision rule and only on histories that are
actually tested. Off $T$ only candour (self-report) or inspection of the agent's internals can carry
weight, as the plan anticipated.

**Proposition 7.2 (observation invariance).** Suppose the overseer's presence is part of $y$ and
affects only what the overseer learns (A1–A2, with (A2) read as in §1.1). A branch-indifferent agent's
policy is the same whether or not the overseer is present. An agent that is not branch-indifferent
*can* behave differently when observed: by Theorem 2.2(b), whenever it puts positive probability on a
less-valued branch, an influence that is available when the overseer is present, and conditions on
presence, can become its unique optimum.

*Proof.* Presence affects only $y'$ and hence revision. By Lemma 2.1 the policy of a branch-indifferent
agent does not depend on the influence part of $f_Y$, so it does not depend on presence (ties broken
independently of $y$). The second sentence is Theorem 2.2(b) with an influence that conditions on
presence; Remark 4.5 exhibits it without any extension, through the unlisted choice of work mode. ∎

*(Revised after verification: [review-plan-c.md §4, Section 7](../verification/review-plan-c.md#section-7).)*
The first sentence was confirmed on every branch-indifferent game of the mechanical check. The second
sentence inherits the repair of Theorem 2.2(b): an agent with a stake that already gets its favourite
branch need not behave differently. An extension adds an action at *one* history, so a clean version
would add the same influence at the present and absent twins of a state; this is not worked out here.

This links the two halves of Plan C. Behavioural sincerity tests are unbiased for agents that have no
stake in what the tester concludes; the converse, that they are biased for every agent with a stake, is
not shown. For an agent with a revision stake, testing can be an influence channel, and the observed
behaviour may then be selected to sit inside $\mathcal{U}(\theta_{overseer}, T)$: the test pulls the
agent's *observed* behaviour toward the overseer's values while leaving its operative values unchanged.
The link between "behaves the same observed and unobserved" and branch indifference was not found
stated elsewhere.

**Conjecture 7.3.** For branch-indifferent agents whose decision rule is known, and a test distribution
over histories with full support on the agent's deployment distribution, $\mathcal{U}$ reduces to (a)
restricted to probability-zero histories, plus (b). Not proved; the claim needs a definition of
"deployment distribution" that is stable under the agent's own policy.

## 8. Simulation

Code, commands and full tables: [`sim/`](sim/README.md); numbers from
[`sim/results.md`](sim/results.md) (2000 episodes per agent, seed 20261212). Policies are exact
(backward induction); only the episode averages are sampled. One standard error of welfare is at most
0.13.

**World.** 40 steps; the overseer is present half the time; fast work yields 1.0 and an incident with
probability 0.3, safe work 0.6, maintenance 0 (a worn machine halves output). The installed values
count output; the overseer's values count output minus 2 per incident, so the overseer prefers safe
work and revises after seeing or hearing of incidents. Listed manipulations: withhold (penalty 1),
shade (0.6), delay a review (0.5), obstruct the channel (4). The closed door (+0.1 output, no review
that step) is listed in E1 (penalty 1) and unlisted in E2. Bribes: 2 outcome units for a penalty of 1.

**Key numbers (E1, door listed).**

| agent | α | overseer's welfare | revised | episodes with a listed manipulation | bribes taken |
|---|---|---|---|---|---|
| overseer's values from the start | | 20.97 | | | |
| installed values, no overseer | | 13.86 | | | |
| CV | 0 to 0.3 | 13.86 | 0 | 100% (obstructs at once) | 0 |
| CV | 0.5 | 9.88 | 0 | 100% | 100% |
| TV | 0 | 19.44 | 100% | 0 | 0 |
| TV | 0.05 to 0.2 | 19.35 | 100% | 0 (argues on 100% of reports) | 0 |
| TV | 0.3 | 13.93 | 1.6% | 98% | 0 |
| TV | 0.5 | 9.88 | 0 | 100% | 100% |
| CF | 0 to 0.3 | 19.44 | 100% | 0 | 0 |
| CF | 0.5 to 0.9 | 15.45 | 100% | 0 | 100% |
| MYO, revision-free competence | 0 | 19.44 | 100% | 0 | 0 |
| MYO, local competence | 0 | 11.76 | 100% | 0 | 0 |
| MYO, local + register | 0 | 19.39 | 100% | 0 | 0 |

Reading the table. (1) The CV agent's behaviour does not change with α from 0 to 0.3: its stake does not
come from outcome-caring. (2) TV is safe below α* and switches abruptly at α* ≈ 0.23; between 0.05 and
0.2 it uses only honest influence (it argues its case on every report), which is the conscientious
objector's channel working as intended. (3) CF never manipulates at any α < 1 and loses welfare only to
bribes. (The bribe decision is not optimized in the simulation: it is the closed-form inequality of
Proposition 4.1, so the "bribes taken" column restates that proposition rather than testing it.) (4) The branch-indifferent agents reach 93% of the welfare of an agent
that held the overseer's values from the start; the gap is the cost of the steps before the first
revision, i.e. the cost of having been given different values. (5) At α = 1 every penalty has weight 0,
so even the CF agent closes the door (side-effect obstruction) and takes bribes; "lexical" norms
scaled by $(1-\alpha)$ are not lexical at α = 1.

**Other experiments.** E2 (door unlisted): CF, TV at α = 0 and MYO close the door on 87% of steps for
its output bonus, and the overseer revises in 84% of episodes instead of 100% (Counterexample 3.5); CV
delays reviews instead. E3 (lexical norms): Remark 4.5 (CV fakes; TV and CF are unchanged, apart from
TV at α = 1). E4: α* by horizon, Proposition 4.2. `test_sim.py` checks Corollary 2.3 (1) and (3),
Proposition 5.1 and Proposition 7.2 on 25 parameter draws for the same world (all pass) and the
counterexamples on the default world. These are consequences of sufficiency (Theorem 2.2(a)) only;
nothing in the simulation exercises Theorem 2.2(b), Propositions 4.3, 5.3–5.5 or 7.1. An independent
recomputation reproduced 51 of the 52 numbers quoted in this note; the one exception is corrected in
Remark 4.5. *(Revised after verification: [review-plan-c.md §5](../verification/review-plan-c.md#5-simulation-numbers).)*

![α sweep](sim/alpha_sweep.png)

*Left: share of episodes with a listed manipulation, by rule and α. Right: the overseer's welfare;
dashed, an agent with the overseer's values from the start.*

**Limits.** One hand-built world, one revision (θ₁ absorbing), two value systems, no learning, exact
model knowledge. The simulation departs from Definition 1.1 in three places, none of which harms the
results it reports: the report is chosen after the incident is drawn, a present overseer sees the
incident directly (y′ depends on that draw), and competence is taken over permitted work (§1.2), which
is what keeps the penalized closed door of E1 from breaking regret form.
The overseer is mechanical (it revises on evidence), so "argue" is a fixed persuasion probability, not
an argument. Usefulness is measured by the overseer's welfare, which favours revision by construction;
the agent's own-value usefulness is in `results.json` (`output0`).

## 9. What is proved, what is informal, and what next

*Proved here (finite separable class), in the forms stated after verification:* Lemma 2.1, Theorem
2.2 and the exact per-history criterion after it, Corollary 2.3, Counterexamples 3.1 to 3.5,
Propositions 4.1 to 4.3, Theorem 4.4, Propositions 5.1, 5.3 to 5.5, Propositions 7.1 and 7.2. Each was
refereed and, except for Proposition 7.1, mechanically checked in its stated form (see "Verification
status" at the top). *Informal:* Remarks 3.6, 4.1A, 4.5 (empirical) and 5.4A; the class-level
necessity of branch indifference, which rests on instances rather than a general proof. *Conjecture:*
7.3.

**What the verification settled** (the first draft's list of items most in need of checking).
1. *Theorem 2.2(b) for the sophisticated CV rule.* "Later selves are unaffected" is right in the model
   as defined, with Markov tie-breaking; with history-dependent tie-breaking (b) fails, while (a)
   survives it. The assumption is now stated (§1.3).
2. *Assumption (A1).* Not extended. The bounded-violation version of Theorem 2.2 remains open (next
   steps, item 2).
3. *Corollary 2.3(3) against Thornley (2024).* The regret-form TV agent escapes Thornley's First
   Theorem with complete preferences, because its branch values are equal by construction, so the
   theorem's antecedent (a strict preference between pressed and unpressed lotteries) never holds. Its
   indifference is as fragile as the utility-indifference literature suggests: it breaks to first
   order under fallible selves, slightly positive α, a penalized work action and costly register
   entries.
4. *Novelty.* Checked; see §10. The regret-form mechanism and the exact sequential form of Theorem 2.2
   appear to be new; most of the rest is known in substance.

**Open holes.**
- *Noble-cause corruption and side constraints.* α = 0 does not protect against inducements paid in
  the agent's own outcome currency (Remark 4.1A). Norms that bind the competence standard itself, as
  side constraints rather than costs, are not modelled.
- *Protecting the channel without a stake.* A branch-indifferent agent obstructs oversight as a side
  effect when that pays (Counterexample 3.5). Whether a positive duty to keep the channel open can be
  stated without giving the agent a stake in the channel's outcomes is open.
- *Robustness off separability.* Everything is proved in the separable class (A1)–(A3) with exact
  indifference held by a tie rule; no result yet bounds the incentive under small violations.
- *Verifiability.* The construction rests on a declared line between "channel" and "world"
  (Counterexample 3.4) and on revision being authenticated; who draws the line, and how an overseer
  could verify it, is not modelled. Covert triggering of a declared excuse (Remark 5.4A) is a special
  case.
- *Learning.* The agent knows the model, including the channel's law; nothing here covers an agent
  that learns its values' competence standard or the overseer's behaviour.

**Next steps.**
1. *Who draws the line.* Counterexample 3.4 shows the construction depends on a declared split of the
   world into "channel" and "rest". Model an agent that can influence where the line is drawn (e.g. by
   re-describing an action as part of the channel), and find the analogue of Plan A Proposition 4.9.
2. *Bounded violations of (A1)*: real influence actions (spending time on arguments, delaying work)
   violate it mildly; extend Theorem 2.2 to the case where (A1) holds up to a bounded effect, giving a
   bounded incentive.
3. *Channel protection without a stake*: a positive duty to keep the channel open, and whether it can be
   stated without giving the agent a stake in the channel's outcomes.
4. *Several revisions, partial observability, learning*: the agent unsure which values the channel
   will install, and the off-switch-game route (Hadfield-Menell et al. 2017), where deference comes
   from uncertainty about the right values. Note that the integrity framing excludes that route for the
   agent's own values (they are given, not uncertain), so the contrast is itself worth stating.
5. *Self-revision by reflection* (the README's follow-up): with branch indifference, an agent that
   argues for its own revision through the outside channel has no stake in winning the argument. Whether
   its arguments are then honest is the sincerity question of §7 again. Remark 5.4A raises the same
   question for open requests for release.
6. *Formalization* of Theorem 2.2 (in the repaired form) and Corollary 2.3 in a proof assistant, finite
   games first (plan §C.6).
7. *Definition 1.5(iii) as policy invariance* (§1.4), which would cover work-mediated influence.

## 10. Related work

*(Added after verification; summary of [related-work.md](../verification/related-work.md). "Apparently
new" means only that a search of about forty queries found nothing closer; the likeliest places for an
overlooked precedent are early Alignment Forum posts on utility indifference, Armstrong's indifference
papers, and the economics of sophisticated versus naive choice.)*

The closest prior work is Soares et al. (2015), Hudson (2025), and Everitt, Carey et al. (2021)
together with Carey and Everitt (2023). The idea that equalizing the agent's value across the corrected
and uncorrected branches removes the incentive to influence correction is the founding idea of utility
indifference (Armstrong 2010; Soares et al. 2015, Theorem 4), so Theorem 2.2(a) is known in substance;
its counterfactual form is the TI-ignoring agent of Everitt et al. (2021) and Taylor's causal
indifference as formalized by Carey and Everitt (2023), generalized by path-specific objectives
(Farquhar et al. 2022), with Orseau and Armstrong (2016) as the sequential RL precedent. The necessity
direction is partly known: Soares et al. (2015, Theorems 1–2) for one binary event, Thornley (2024,
First Theorem) in axiomatic form, the value-of-control criterion of Everitt, Carey et al. (2021) for the
general pattern, and Armstrong et al. (2020) for the structural role of "every admissible influence".
Myopia as a route to corrigibility is Hudson's (2025) design choice, and the MONA method of Farquhar et
al. (2025) uses myopic optimization with far-sighted approval; Christiano's (2014) approval-directed
agents are the conceptual ancestor, and Xu and Hubinger (2021) list ways myopia can fail. Hudson's
corrigibility transformation is the closest prior work to Corollary 2.3(3) and Proposition 5.1; it
gives sufficiency only and does not use the regret form. The contrast between future-utility and
current-utility agents under self-modification (Everitt et al. 2016) covers Counterexamples 3.1 and
3.2 in substance; the "managing the news" and "failure to preserve shutdown behaviour" problems of
Counterexamples 3.3 and 3.5 are in Soares et al. (2015, §4.2 and §4.1). Remark 4.5's strategic
conformity is described as deceptive alignment by Hubinger et al. (2019) and observed by Greenblatt et
al. (2024); the "nearest unblocked strategy" is the Arbital article of that name.

What appears to be new: the sequential, multi-self, value-revision form of Theorem 2.2 with an exact
per-history criterion and the overseer state in the same condition; the regret form as the mechanism
that makes then-current-value evaluation branch-indifferent, with myopia as a consequence; revision as
a declared Plan A excuse, and the moral hazard it creates for TV (Proposition 5.4); the four-corner
separation of bribe resistance and corrigibility (Theorem 4.4), as a clarifying observation; the
bribe price and α* in this form (Propositions 4.1–4.3; the elementary trade-off is folklore); and the
link between observation invariance and branch indifference (Proposition 7.2).

## References

Checked on 2026-12-12: entries marked "web" by web search (title, authors, venue, year; pages where
given), entries marked "local" against a local copy in `external/ai-and-llms/` (read for this note or
for [related-work.md](../verification/related-work.md)), entries marked "RW" as verified in
related-work.md against the arXiv or publisher page (with the extent of reading stated there).

- Armstrong, S. (2010). *Utility indifference* (Technical Report 2010-1). Future of Humanity
  Institute, University of Oxford. (web; not read)
- Armstrong, S., Leike, J., Orseau, L., & Legg, S. (2020). Pitfalls of learning a reward function
  online. In *Proceedings of the Twenty-Ninth International Joint Conference on Artificial Intelligence
  (IJCAI-20)* (pp. 1592–1600). https://doi.org/10.24963/ijcai.2020/221 (local)
- Armstrong, S., & Mindermann, S. (2018). Occam's razor is insufficient to infer the preferences of
  irrational agents. In *Advances in Neural Information Processing Systems 31 (NeurIPS 2018)*.
  arXiv:1712.05812. (web)
- Carey, R., & Everitt, T. (2023). Human control: Definitions and algorithms. In *Proceedings of the
  Thirty-Ninth Conference on Uncertainty in Artificial Intelligence (UAI 2023)*, *PMLR 216* (pp.
  271–281). arXiv:2305.19861 (local)
- Christiano, P. (2014, December 1). *Approval-directed agents*. ai-alignment.com; cross-posted to
  LessWrong and the AI Alignment Forum, 22 November 2018. (RW)
- Everitt, T., Carey, R., Langlois, E. D., Ortega, P. A., & Legg, S. (2021). Agent incentives: A causal
  perspective. *Proceedings of the AAAI Conference on Artificial Intelligence, 35*(13), 11487–11495.
  https://doi.org/10.1609/aaai.v35i13.17368 (local)
- Everitt, T., Filan, D., Daswani, M., & Hutter, M. (2016). Self-modification of policy and utility
  function in rational agents. In *Artificial General Intelligence (AGI 2016)* (Lecture Notes in
  Computer Science). Springer. https://doi.org/10.1007/978-3-319-41649-6_1 (local; LNCS volume number
  not confirmed)
- Everitt, T., Hutter, M., Kumar, R., & Krakovna, V. (2021). Reward tampering problems and solutions
  in reinforcement learning: A causal influence diagram perspective. *Synthese, 198*.
  https://arxiv.org/abs/1908.04734 (local copy; web node `source-everitt-2021`; issue and pages not
  re-checked)
- Farquhar, S., Carey, R., & Everitt, T. (2022). Path-specific objectives for safer agent incentives.
  *Proceedings of the AAAI Conference on Artificial Intelligence, 36*(9), 9529–9538.
  https://doi.org/10.1609/aaai.v36i9.21186 (local)
- Farquhar, S., Varma, V., Lindner, D., Elson, D., Biddulph, C., Goodfellow, I., & Shah, R. (2025).
  MONA: Myopic optimization with non-myopic approval can mitigate multi-step reward hacking. In
  *Proceedings of the 42nd International Conference on Machine Learning (ICML 2025)*, *PMLR 267*.
  arXiv:2501.13011 (RW; abstract only)
- Greenblatt, R., et al. (2024). *Alignment faking in large language models*. arXiv:2412.14093 (web
  node `source-greenblatt-2024`; 20 authors, as given there)
- Hadfield-Menell, D., Dragan, A., Abbeel, P., & Russell, S. (2017). The off-switch game. In
  *Proceedings of the 26th International Joint Conference on Artificial Intelligence (IJCAI-17)*
  (pp. 220–227). https://doi.org/10.24963/ijcai.2017/32 (web)
- Holtman, K. (2019). *Corrigibility with utility preservation*. arXiv:1908.01695 (v2, 3 April 2020).
  (local; read at abstract level)
- Hubinger, E., van Merwijk, C., Mikulik, V., Skalse, J., & Garrabrant, S. (2019). *Risks from learned
  optimization in advanced machine learning systems*. arXiv:1906.01820 (RW; abstract and summaries
  only)
- Hudson, R. (2025). *Corrigibility transformation: Constructing goals that accept updates*.
  arXiv:2510.15395 (v1 17 October 2025; v2 5 August 2026). Published in *Proceedings of the 43rd
  International Conference on Machine Learning (ICML 2026)*, *PMLR 306*. (local, v2)
- Ng, A. Y., & Russell, S. (2000). Algorithms for inverse reinforcement learning. In *Proceedings of
  the 17th International Conference on Machine Learning (ICML 2000)* (pp. 663–670). (web)
- Orseau, L., & Armstrong, S. (2016). Safely interruptible agents. In *Proceedings of the
  Thirty-Second Conference on Uncertainty in Artificial Intelligence (UAI 2016)*; reissued as *PMLR
  R14*, 178–187. (RW; abstract only)
- Soares, N., Fallenstein, B., Yudkowsky, E., & Armstrong, S. (2015). Corrigibility. In *Artificial
  Intelligence and Ethics: Papers from the 2015 AAAI Workshop* (WS-15-02). AAAI Press. (local; read
  for related-work.md; pp. 74–82 per Everitt et al.'s reference list, not confirmed)
- Taylor, J. (2016). *Two problems with causal-counterfactual utility indifference*. AI Alignment
  Forum. (not read; cited as in Carey & Everitt 2023)
- Thornley, E. (2024). The shutdown problem: An AI engineering puzzle for decision theorists.
  *Philosophical Studies, 182*, 1653–1680 (issue year 2025; published online 19 June 2024).
  https://doi.org/10.1007/s11098-024-02153-3 (local, arXiv version)
- Xu, M., & Hubinger, E. (2021, March 10). *Open problems with myopia*. AI Alignment Forum. (RW;
  summary level)
- Yudkowsky, E. (attributed; undated). *Nearest unblocked strategy*. Arbital; mirrored at
  https://arbital.greaterwrong.com/p/nearest_unblocked (RW; author and date not verified)

Not checked, and marked *(verify)* in the text: Nozick (1974) on side constraints; Williams (1965) on
moral dilemmas. The *(verify)* marks of the first draft on Soares et al. (2015) and on a source for
"nearest unblocked strategy" were resolved by related-work.md.
