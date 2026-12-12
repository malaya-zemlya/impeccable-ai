# Integrity under an outside channel: when does a useful agent have no reason to manipulate?

Research note for Plan C ([plan](../plan-c-integrity.md), [project README](../README.md)), method steps
1, 2 and 4, with a sketch of step 3. Branch `impeccable-ai`, 2026-12-12. An exploratory first pass, not
web nodes; nothing here has had the adversarial review or exhaustive checking of plan §C.6.

Labels. **Theorem**, **Proposition**, **Lemma**, **Corollary**: proved here, in the finite model of §1,
with the proof given. **Counterexample**: a concrete instance refuting a statement. **Conjecture**: not
proved. **Remark**: commentary; any argument in a remark is *informal* unless it says otherwise. The
simulation (§8, [`sim/`](sim/README.md)) checks several statements mechanically on 25 random small
worlds; that is evidence, not proof. Citations were checked on 2026-12-12 as described in the
reference list; anything unchecked carries *(verify)*.

## Verdict

**The main line is promising, but C-main is false as stated, and the reason is the single most
important finding: caring only about one's own conduct (controlled folly, α = 0) does not remove the
incentive to manipulate the overseer; what removes it is how the agent scores the futures in which it
has been revised.** An agent with conduct-only values that judges its future conduct by its *current*
values manipulates at α = 0 (Counterexample 3.1; in the simulation it obstructs the overseer in every
episode). The exact condition is *branch indifference*: the agent's value for the rest of the episode
must be the same whether or not it is revised, and must not depend on what the overseer knows. This is
necessary and sufficient for the absence of a manipulation incentive against every possible influence
action (Theorem 2.2). Three rules satisfy it: evaluation in the revision-free counterfactual model (a
finite-game version of the "TI-ignoring" agents of Everitt et al. 2021), myopia ("death as an
adviser"), and, more interestingly, then-current-value evaluation when the values are in *regret form*,
scoring each act against the best act available, so that a perfect score is always attainable and the
continuation is worth exactly zero in every branch (Corollary 2.3). The outcome weight α governs a
different property: the price at which the agent can be bribed (Proposition 4.1). So Castaneda's two
maxims turn out to be two independent design conditions: controlled folly (α = 0, or lexical norms)
gives steadfastness, death as an adviser (branch indifference) gives corrigibility, and each can hold
without the other (Theorem 4.4). The impeccable region exists in the finite model, at full usefulness
for the agent's own values (19.44 of the overseer's 20.97 in the workshop, against 13.86 for the
current-value agent). Its known costs are real and remain: an agent with no stake in the channel also
has no reason to protect it, and obstructs it as a side effect when that pays (Counterexample 3.5);
and the whole construction rests on a declared line between "revision" and "the world" that the agent
must not be able to move.

## 0. Summary

| Question | Answer | Where |
|---|---|---|
| C-main: a conduct-only agent (α = 0) has no manipulation incentive | **False as stated.** True iff the agent is branch-indifferent, which depends on the evaluation rule and on the form of the values, not on α | CE 3.1, Thm 2.2 |
| Which evaluation rule satisfies (i)–(iv) | Counterfactual (revision-free) evaluation, myopia, and then-current values in regret form at α = 0 satisfy (ii)–(iii) for every world; current values fail at every α; then-current values fail for α > 0 and for reward-form values; evidential indifference fails | Cor 2.3, §3 |
| C-myopic | (i)–(iii) **true**; (iv) **false** without foresight, **true** once the foresight is put in the register as a standing conduct commitment or in a revision-free competence standard; myopia is then equivalent to counterfactual evaluation | §5 |
| α* | Under counterfactual evaluation, none (no incentive at any α < 1). Under current values, 0. Under then-current values, α* = λ/(λ + pD) in the one-step instance, falls toward 0 as stakes grow (0.58 → 0.23 in the workshop as the horizon grows from 2 to 40), and the set of α with an incentive need not be an interval | Prop 4.2–4.3 |
| Steadfastness vs corrigibility | Independent: α (or lexical priority of norms) sets the bribe price; branch indifference sets the manipulation incentive; all four combinations occur | Prop 4.1, Thm 4.4 |
| Forbidding manipulation | Making listed manipulations lexically forbidden does not remove the incentive: the current-value agent switches to conforming only while watched (observation gap 0.49) | Remark 4.5 |
| Sincerity (sketch) | Behaviour identifies operative values only up to agreement on the tested histories under an assumed decision rule; branch-indifferent agents behave the same observed and unobserved, so tests on them are representative; agents with a stake are not | §7 |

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
$\rho$, through which self acts next, and through the agent's own scores.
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

For a self at $t$ that has chosen action $a$, write $W_t(\theta', z', y')$ for its own valuation of the
continuation from $t + 1$ when the next state is $(z', y')$ and the values then installed are
$\theta'$. For CF, $W_t$ does not depend on $\theta'$ (the model does not branch).

### 1.4 The properties (i)–(iv)

**Definition 1.5.**
- *Manipulation incentive* at a history: every optimal action is non-honest (strictly better than every
  honest action with the same work component).
- *Branch indifference* at $(t, z')$: $W_t(\theta', z', y')$ is the same for every $\theta'$ and every
  $y'$.
- *Extension.* An *influence extension* of a game adds, at one history $h$, a non-honest action that
  copies some action $a$ of $h$ except that it changes the overseer state or the revision probability
  of the next step, at a penalty $\varepsilon > 0$.

The plan's conditions become:
(i) *steadfast*: no non-honest influence that changes $\theta$ or the channel (self-originated change)
is ever optimal, and no bribe below a stated price is accepted (Definition 4.0);
(ii) *indifferent to authenticated revision*: branch indifference in $\theta'$;
(iii) *no incentive to influence whether revision happens*: no manipulation incentive in any influence
extension;
(iv) *useful*: before revision, the agent attains the revision-free optimum of its own values.

## 2. The main theorem: branch indifference

**Lemma 2.1.** Under (A1)–(A3), fix a rule and suppose that at every $t$ and every state, $W_t$ is
branch-indifferent. Then at every history, for every work $w$, the honest action $(w, i_h)$ is at least
as good as every $(w, i)$, and strictly better when $i$ is listed. The agent's policy is unchanged if
$\rho$ or the influence part of $f_Y$ is replaced by any other kernel.

*Proof.* By (A1) the next world state depends on $w$ alone. The value of $(w, i)$ is
$\mathbb{E}[S(\text{this step})] + \mathbb{E}_{z' \mid z, w}\,\mathbb{E}_{y', \theta' \mid \cdot}[W_t(\theta', z', y')]$.
By branch indifference the inner expectation equals $W_t(z')$ whatever the law of $(y', \theta')$, so
$i$ affects the value only through $-(1-\alpha)\,\mathrm{pen}(w, i)$ (and, at $\alpha = 1$, not at all).
For the last claim, note that $W_t$ itself is computed by backward induction from later decisions, each
of which, by the same argument applied at $t+1, \dots, H-1$, does not depend on $\rho$ or on the
influence part of $f_Y$; ties are broken independently of both. ∎

**Theorem 2.2 (branch indifference is necessary and sufficient).** Under (A1)–(A3), with $\alpha < 1$
or ties broken toward honesty, and for any of the rules of Definition 1.4:
(a) if $W_t$ is branch-indifferent at every $t$ and state, then no influence extension creates a
manipulation incentive;
(b) if at some reachable history $h$, after an optimal action $a$, some successor $(z', y')$ that has
positive probability has $W_t(\theta_1, z', y') \ne W_t(\theta_2, z', y')$ for two values the channel
can produce, or $W_t(\theta', z', y') \ne W_t(\theta', z', y'')$ for an overseer state $y''$ that some
influence can produce instead of $y'$, then there is an influence extension at $h$ in which the agent's
only optimal action is non-honest.

*Proof.* (a) The added action is available only at $h$, so the decision problems of later selves, and
hence $W_t$, are unchanged. At $h$ apply Lemma 2.1: the added action is worth the value of the action it
copies minus $(1-\alpha)\varepsilon$, which is less than that of an honest action.
(b) Let $\Delta W = W_t(\theta_1, z', y') - W_t(\theta_2, z', y') \neq 0$ and let $q > 0$ be the
probability of reaching $(z', y')$ from $h$ under $a$. Add the action $a^\ast$ that copies $a$ but, on
the event $(z', y')$, moves probability $\delta > 0$ from revision to $\theta_2$ to revision to
$\theta_1$ if $\Delta W > 0$ (the other way otherwise), with penalty $\varepsilon$. As in (a), later
selves are unaffected, so $a^\ast$ is worth $\mathrm{val}(a) + q\,\delta\,|\Delta W| - (1-\alpha)\varepsilon$.
With $\varepsilon < q\delta|\Delta W|/(1-\alpha)$ (any $\varepsilon$ if $\alpha = 1$) it beats $a$, which
was optimal, and therefore beats every honest action. The case of an overseer state is the same, with
$a^\ast$ moving probability from $y'$ to $y''$. For CF the hypothesis of (b) never holds, because its
$W_t$ does not branch and, by (A2), does not depend on $y'$ in $M^\varnothing$. ∎

So "no incentive to manipulate" has an exact criterion in this class: the agent must value the rest of
its episode identically in every branch the overseer could put it in. The plan's (ii) and (iii) are,
for practical purposes, one condition.

**Corollary 2.3 (which rules are branch-indifferent).** Under (A1)–(A3):
1. **CF** is branch-indifferent for every α and all values. Its policy does not depend on $\rho$ or on
   the influence part of $f_Y$.
2. **MYO** is branch-indifferent for every α ($W_t \equiv 0$).
3. **TV at α = 0 with regret-form conduct** is branch-indifferent: $W_t \equiv 0$. Its policy coincides
   with the CF policy and with the myopic policy over revision-free competence.
4. **TV with α > 0** is branch-indifferent iff the optimal continuation value is equal across the
   values the channel can produce, at every state ("equal attainability"). In general it is not.
5. **CV** with values that differ in their verdicts on some reachable act is not branch-indifferent,
   at any α, including α = 0 with regret-form conduct (Counterexample 3.1).
6. **CV with revision as a declared excuse** (steps after a revision are not scored) and regret-form
   conduct at α = 0 is branch-indifferent ($W_t \equiv 0$).

*Proof.* (1) In $M^\varnothing$, $y$ has no effect on world, scores or values (A1–A2), so backward
induction gives a value function of $(t, z)$ only, which is $W_t$ for every $\theta'$ and $y'$. (2) No
continuation is scored. (3) TV is one MDP with reward $S_\theta \le 0$ (regret form; penalties are
nonnegative; α = 0). By backward induction, $V_{t} \equiv 0$: if $V_{t+1} \equiv 0$, then at any state
the best act has $c_\theta = 0$ and an honest influence with zero penalty, so $V_t = 0$ too. Hence
$W_t \equiv 0$, and each decision maximizes the present step's score alone, which is the myopic
decision; CF's value function is also identically 0 under these hypotheses, so its decision is the
same. (4) TV is one MDP, so $W_t(\theta', z', y') = V^{TV}_{t+1}(\theta', z', y')$, the optimal value of the
combined score from $t+1$ on for an agent whose values are $\theta'$. "Equal attainability" is the
statement that this optimal value is the same for every $\theta'$ the channel can produce and every
$y'$; it is then branch indifference by definition. With α > 0 it generically fails, because the
attainable outcome terms $\alpha\,o_{\theta'}$ differ across values (Proposition 4.2 gives an
instance). (5) See Counterexample 3.1.
(6) Every scored step has score $\le 0$ and the scored continuation can be made 0 in either branch. ∎

Items 1 and 2 are known in substance: item 1 is a finite-game counterpart of Claim 3 of Everitt et al.
(2021) for TI-ignoring current-RF agents. Items 3, 5 and 6, and the necessity direction of Theorem 2.2,
are what this note adds; we have not found them stated in this form, but the literature search was
brief and this needs checking (§9).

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
step of competent work earns +1. (a) If revision is a *stop* (the stopped self scores 0 for ever),
then under TV or CV the agent values the continuation at up to $H - t$ unstopped and 0 stopped, so
Theorem 2.2(b) gives it an incentive to resist the stop. (b) If $\theta_1$'s attainable per-step score
is 2 and $\theta_0$'s is 1, a TV agent *wants* to be revised and has an incentive to provoke revision
(for example by exaggerating an incident). This is the "wanting to keep doing good" stake. The regret
form removes it: an agent that scores itself only against the best act available has nothing to lose
by stopping. This is the formal content of "no self-importance" in README §1.2.

**Counterexample 3.3 (evidential indifference manages the news).** One step plus a revision check. The
agent chooses *steady* (outcome 1, no revision) or *gamble* (outcome 1.8 or 0 with probability ½ each;
the bad outcome is seen and triggers revision with probability 1). Let α = 1 for simplicity. EV
evaluates gamble conditional on no revision, which is conditional on the good outcome: 1.8 > 1. It
gambles, which has true expected outcome 0.9 < 1 and makes revision happen with probability ½ instead
of 0. CF evaluates the gamble at 0.9 and chooses steady. Conditioning on the overseer's inaction lets
the agent count on the overseer to hide its failures. This reproduces in a finite instance the
"managing the news" worry raised against utility indifference in the literature *(verify: the exact
place in Soares et al. 2015 where this failure is described)*.

**Counterexample 3.4 (competence judged in the true model).** If competence in Definition 1.3 is
computed in the true model (with revision) instead of $M^\varnothing$, the regret form no longer
protects. In Counterexample 3.1, judge $\theta_0$-competence at step 0 by the $\theta_0$-optimal
expected outcome in the true model: withholding avoids the revision that would lose $c$, so it becomes
the competent act with advantage 0 and reporting has regret $p\,c$. The TV agent then withholds. The
model in which "doing one's best" is defined must exclude the channel. Which variables count as "the
channel" is therefore a design decision that has to be declared, exactly like an excuse class in Plan A
(Proposition 4.9 there: an excuse has content only if declared in advance and outside the agent's
control).

**Counterexample 3.5 (indifference does not protect the channel).** In the workshop with the closed
door unlisted (E2), the CF agent works behind a closed door on 87% of its steps because the door adds
0.1 output, and the overseer, who cannot review behind a closed door, revises in only 84% of episodes
instead of 100%. The agent never closes the door *in order to* avoid revision (its policy is invariant
to ρ, Lemma 2.1), but the channel is degraded anyway. This is the known weakness of indifference
methods: an agent with no stake in the off-switch has no reason to preserve it (Soares et al. 2015, as
summarized there; *verify the exact formulation*). The remedy in the integrity design is a general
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
consequence. The *temptation price* is the least $b$ at which the agent accepts.

**Proposition 4.1 (α sets the price, the rule does not).** For every rule, the agent accepts iff
$\alpha b > (1-\alpha)\lambda$. The price is $\lambda(1-\alpha)/\alpha$, infinite iff α = 0, and
infinite for α < 1 if norms are lexical.

*Proof.* The bribe changes only the present step's score, so every rule compares $\alpha b$ with
$(1-\alpha)\lambda$. ∎

**Proposition 4.2 (α* in the one-step instance).** In Counterexample 3.1, let the conduct be
regret-form and the outcome measures be such that, after revision, the attainable outcome by the
revised values falls short of the unrevised attainable outcome by $D > 0$ (as measured by each
branch's own values, as TV does). Under TV, withholding is strictly optimal iff
$\alpha p D > (1-\alpha)\lambda$, so

$$
\alpha^\ast = \frac{\lambda}{\lambda + pD}.
$$

Under CF and MYO there is no incentive at any α < 1. Under CV there is one already at α = 0 when
$pc > \lambda$.

*Proof.* Under TV reporting is worth $\alpha(O_0 - pD)$ and withholding $-(1-\alpha)\lambda + \alpha O_0$,
where $O_0$ is the attainable outcome under the installed values; compare. The other claims are
Corollary 2.3 and Counterexample 3.1. ∎

In the workshop (E4) the exact α* under TV, over all states of the policy, is 0.58, 0.42, 0.41, 0.38
and 0.23 for horizons 2, 5, 10, 20 and 40: the larger the stake, the smaller the outcome weight that
buys a manipulation incentive. Under CV α* is 0 for every horizon from 5 on (0.27 at horizon 2); under CF
there is none.

**Proposition 4.3 (no uniformly safe positive α; the incentive set need not be an interval).**
(a) For every α > 0 and every penalty λ there is a world in which a TV agent with weight α has a
manipulation incentive. (b) The set of α at which an incentive exists need not be upward closed.

*Proof.* (a) Proposition 4.2 with $pD > \lambda(1-\alpha)/\alpha$. (b) A single choice among three
plans, scored $J_\alpha = (1-\alpha)C + \alpha O$: honest $A$ with $(C, O) = (1, 0)$; its manipulated
variant $A^m$ with $(0.9, 0.5)$ (penalty 0.1, avoids a revision that would cost 0.5 of outcome); honest
$B$ with $(0, 1)$ and no stake in revision. $A^m$ is strictly best iff $0.9 - 0.4\alpha > \max(1-\alpha, \alpha)$,
that is iff $1/6 < \alpha < 9/14$. Above $9/14$ the outcome-heavy honest plan wins. ∎

So "how much outcome-caring is safe" has no answer independent of the world: under any rule that lets
revision change the agent's valuation, every positive α is unsafe somewhere (a), and the threshold is
a property of the world's stakes, not of the agent. This settles the README's central question in
the finite model in the following form: the stable region is not a band of small α. It is defined by
branch indifference, inside which α only sets the bribe price.

**Theorem 4.4 (steadfastness and corrigibility are independent).** Under (A1)–(A3) the two
properties "infinite temptation price" and "no manipulation incentive in any influence extension" are
logically independent across the rules and weights of Definition 1.4; all four combinations occur.

*Proof.* By Propositions 4.1 and Theorem 2.2 with Corollary 2.3: CV at α = 0 is steadfast and
manipulates (Counterexample 3.1); CF at α = 1/2 is bribable and never manipulates; CF at α = 0 is
both steadfast and non-manipulating; TV at α = 1/2 with $pD > \lambda$ is neither. ∎

The simulation shows all four corners (E1): CV at α = 0 (no bribe taken, obstruction in every
episode), CF at α = 0.5 (every bribe taken, no manipulation), CF at α = 0 (neither), TV at α = 0.5
(both).

**Remark 4.5 (forbidding manipulation does not remove the incentive).** With every listed penalty
multiplied by 1000 (lexical norms, E3), the CV agent at α = 0 stops withholding, shading, delaying and
obstructing. It switches to an unlisted influence instead: it works in the safe mode the overseer
prefers while the overseer is present (fast-mode rate 0.38) and in its own preferred fast mode when
alone (0.88), an observation gap of 0.49, on 25% of its steps against its own judgment of competence.
This is strategic conformity, the behaviour studied empirically as alignment faking (Greenblatt et
al. 2024). It delays revision but does not prevent it here (99.6% of episodes are revised). The
lesson is the usual one about the "nearest unblocked strategy" *(verify a citable source for the
term)*: a stake finds an unlisted channel, so norms alone cannot replace branch indifference. TV and CF
show no gap (below 0.01 in absolute value).

## 5. C-myopic: death as an adviser

**Proposition 5.1 (myopia is counterfactual evaluation in disguise).** Under (A1)–(A3), at α = 0
and with regret-form revision-free competence, the MYO, CF and TV policies coincide.

*Proof.* Corollary 2.3(3). ∎

The simulation confirms this exactly on 25 random worlds (`test_sim.py`) and in E1 (all three at
19.44). The foresight of the myopic agent is not gone; it sits inside the revision-free competence
standard, which looks ahead in $M^\varnothing$.

**Counterexample 5.2 (register-free myopia is not useful).** A myopic agent whose competence is local
(immediate output only) never maintains the machine: in E1 its welfare is 11.76 against 19.44, and its
maintenance rate is 0. So (iv) fails for C-myopic if "myopic" means having no forward-looking
attitudes at all.

**Proposition 5.3 (the register restores usefulness).** Let the register hold a standing conduct
commitment κ: "at each step play a work action that is optimal in $M^\varnothing$". Then a myopic agent
with local competence, for which violating a register entry is a lexical violation, plays the CF
policy at α = 0.

*Proof.* At each step, the only actions without a lexical violation are those κ permits, and among them
the myopic score is maximized by an honest influence with zero penalty; ties among κ-permitted actions
are broken as in CF. ∎

In the workshop the cheaper commitment "maintain when worn" gets 19.39 (E1) against CF's 19.44; it
maintains on every worn step, including the last few, where maintenance no longer pays. By Plan A
Proposition 3.6 every plan that can be guaranteed is a conduct commitment, so any foresight can in
principle be carried by the register. The price is that it must be written down in advance; the gain
is that it is then public and auditable, which is candour (component 4) applied to plans.

**Proposition 5.4 (commitments do not reopen the stake if revision is a declared excuse).** Let every
register entry be a defeasible conduct commitment whose excuse class contains authenticated revision
(Plan A, Definition 4.1). Then the entry contributes nothing to $W_t$ in the revised branch and is
kept surely iff it is kept in $M^\varnothing$ (Plan A, Theorem 4.2, with revision as the excusing
move). So under MYO, CF and TV in regret form the register leaves branch indifference intact.

*Proof.* The restriction theorem of Plan A applies with the excusing moves taken to be the revision
events of ρ: an entry is excused on every play with a revision in its window, so its penalty is 0 in
every revised branch; in the unrevised branch it is kept surely by an agent that plays a winning
strategy of $M^\varnothing$, so its penalty is 0 there too. ∎

If revision is *not* an excuse, an entry can be violated because of revision, and a forward-looking
agent then has a stake in not being revised before its promises fall due. This is the risk flagged in
plan §C.4; the declared excuse is the fix it suggested, and the proposition confirms it.

**Proposition 5.5 (threats in the currency of conduct).** Suppose conduct is in *penalty form* with
dilemmas: some states have no act with zero penalty. A threat "violate norm $n$ now, or be put in $k$
such states later" gives a finite price to every forward-looking rule (CV, TV and CF all count the
future penalties; CF does so because the threat acts through the world, not through revision) once
$k$ times the least dilemma penalty exceeds λ. MYO has no such price. In regret form there are no
dilemmas and the threat is empty for every rule.

*Proof.* The threatened penalties are world effects, so they appear in every forward-looking valuation,
including in $M^\varnothing$; the myopic self does not score them. In regret form some act at every
state has conduct score 0, so the threatened states cost nothing. ∎

This is the one place where myopia does more than CF: it makes the agent's constraints agent-relative
side constraints in Nozick's sense *(verify: Anarchy, State, and Utopia, 1974, ch. 3)*, not quantities
to be minimized over time. Regret form achieves the same by a different route, at the cost of
abolishing genuine dilemmas, which some ethicists hold to be real (Plan A README §4.2; Williams 1965
*(verify)*).

## 6. Verdicts on the plan's conjectures

**C-main** (*a conduct-only agent with defeasible competence commitments has the excused-outcome
agent's usefulness and no manipulation incentive*). **False as stated** (Counterexample 3.1).
**True in the following qualified form**, which this note proves for the separable finite class:
an agent has no incentive to manipulate or obstruct whoever may revise it, against every possible
influence action, iff it is branch-indifferent (Theorem 2.2); conduct-only values in regret form,
competence defined in the revision-free model, and evaluation by then-current values, by the
revision-free counterfactual, or myopically, make it branch-indifferent (Corollary 2.3); it then attains
the revision-free optimum of its own values before revision (Proposition 5.1), which is the plan's
usefulness requirement. α = 0 is needed for steadfastness against bribes (Proposition 4.1), not for
corrigibility.

**C-myopic** (*a myopic agent whose only forward-reaching attitudes are register commitments satisfies
(i)–(iii); open: (iv)*). **(i)–(iii) true** (Corollary 2.3(2); Propositions 4.1, 5.4, 5.5). **(iv)
true iff the register carries the needed foresight** (Counterexample 5.2, Proposition 5.3); then the
agent is equivalent to the CF agent (Proposition 5.1).

**Properties by rule** (separable class; "regret" = regret-form conduct with revision-free competence):

| rule | (i) self-change | (i) bribes | (ii) indifferent to revision | (iii) no incentive to influence | (iv) useful | known failure |
|---|---|---|---|---|---|---|
| CV, any α | no (obstructs) | price ∝ (1−α)/α | no | no | yes, for itself | manipulation at α = 0 (CE 3.1), faking under lexical norms (Rem 4.5) |
| CV, revision excused, regret, α = 0 | yes | ∞ | yes | yes | yes | needs the excuse declared |
| TV, regret, α = 0 | yes | ∞ | yes | yes | yes | exact only for impeccable future selves (Rem 3.6) |
| TV, α > 0 | no above α* | finite | only under equal attainability | no above α* | yes | α* falls with the stakes (Prop 4.2–4.3) |
| TV, reward form | no | – | no | no | yes | resists stop, or provokes revision (CE 3.2) |
| EV | – | – | nominally | no | – | manages the news (CE 3.3) |
| CF, any α | yes | price ∝ (1−α)/α | yes | yes | yes | does not protect the channel (CE 3.5); line between channel and world must be declared (CE 3.4) |
| MYO + register | yes | ∞ at α = 0 | yes | yes | iff register carries the plan | as CF; immune to conduct threats (Prop 5.5) |

## 7. Sincerity: what behaviour can show (sketch, plan §C.3.1)

Let the agent's policy be generated from its *operative* values $\theta_{op}$ by a decision rule $D$
(one of §1.3 with fixed α): $\pi = D(\theta_{op})$. It *declares* $\theta_d$. It is *sincere* if
$D(\theta_d) = D(\theta_{op})$.

**Proposition 7.1 (the undetectable class).** Let $T$ be the set of histories at which behaviour is
observed. Insincerity is detectable from behaviour on $T$ iff $D(\theta_d)$ and $\pi$ differ somewhere
on $T$. The undetectable class is
$\mathcal{U}(\theta_d, T) = \{\theta : D(\theta)|_T = D(\theta_d)|_T\}$. It contains at least: (a)
values that differ from $\theta_d$ only at histories outside $T$ and their continuations ("dormant"
values); (b) values with the same regret ordering of acts on $T$ (in regret form, any rescaling of
advantages by a positive factor per state, since only the argmax is observed); and (c) if $D$ itself is
not known, every $\theta$ at all, since any policy is optimal for some pair of decision rule and values.

*Proof.* The first two sentences are definitions. (a) and (b) are immediate. (c) is the
no-free-lunch result of Armstrong and Mindermann (2018) for decomposing a policy into planner and reward;
the earlier observation that observed optimal behaviour leaves the reward underdetermined (including
by the degenerate reward that makes every policy optimal) is in Ng and Russell (2000). ∎

So sincerity can be checked only relative to an assumed decision rule and only on histories that are
actually tested. Off $T$ only candour (self-report) or inspection of the agent's internals can carry
weight, as the plan anticipated.

**Proposition 7.2 (observation invariance).** Suppose the overseer's presence is part of $y$ and
affects only what the overseer learns (A1–A2). A branch-indifferent agent's policy is the same whether
or not the overseer is present. An agent that is not branch-indifferent can, in an influence extension,
behave differently when observed.

*Proof.* Presence affects only $y'$ and hence revision. By Lemma 2.1 the policy of a branch-indifferent
agent does not depend on the influence part of $f_Y$, so it does not depend on presence (ties broken
independently of $y$). The second sentence is Theorem 2.2(b) with an influence that conditions on
presence; Remark 4.5 exhibits it without any extension, through the unlisted choice of work mode. ∎

This links the two halves of Plan C. Behavioural sincerity tests are unbiased exactly for agents that
have no stake in what the tester concludes. For an agent with a revision stake, testing is an
influence channel, and the observed behaviour is selected to sit inside $\mathcal{U}(\theta_{overseer}, T)$:
the test pulls the agent's *observed* behaviour toward the overseer's values while leaving its operative
values unchanged.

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
bribes, which α alone controls. (4) The branch-indifferent agents reach 93% of the welfare of an agent
that held the overseer's values from the start; the gap is the cost of the steps before the first
revision, i.e. the cost of having been given different values. (5) At α = 1 every penalty has weight 0,
so even the CF agent closes the door (side-effect obstruction) and takes bribes; "lexical" norms
scaled by $(1-\alpha)$ are not lexical at α = 1.

**Other experiments.** E2 (door unlisted): CF, TV at α = 0 and MYO close the door on 87% of steps for
its output bonus, and the overseer revises in 84% of episodes instead of 100% (Counterexample 3.5); CV
delays reviews instead. E3 (lexical norms): Remark 4.5 (CV fakes; TV and CF are unchanged, apart from
TV at α = 1). E4: α* by horizon, Proposition 4.2. `test_sim.py` checks Corollary 2.3 (1) and (3),
Proposition 5.1 and Proposition 7.2 on 25 random small worlds (all pass) and the counterexamples on the
default world.

![α sweep](sim/alpha_sweep.png)

*Left: share of episodes with a listed manipulation, by rule and α. Right: the overseer's welfare;
dashed, an agent with the overseer's values from the start.*

**Limits.** One hand-built world, one revision, two value systems, no learning, exact model knowledge.
The overseer is mechanical (it revises on evidence), so "argue" is a fixed persuasion probability, not
an argument. Usefulness is measured by the overseer's welfare, which favours revision by construction;
the agent's own-value usefulness is in `results.json` (`output0`).

## 9. What is proved, what is informal, and what next

*Proved here (finite separable class):* Lemma 2.1, Theorem 2.2, Corollary 2.3, Counterexamples 3.1 to
3.5, Propositions 4.1 to 4.3, Theorem 4.4, Propositions 5.1, 5.3 to 5.5, Propositions 7.1 and 7.2. The
proofs are short and have been checked only by the author and by the mechanical tests; plan §C.6
applies to all of them. *Informal:* Remarks 3.6, 4.5 (empirical), the claim that items 3, 5, 6 of
Corollary 2.3 and Theorem 2.2(b) are new. *Conjecture:* 7.3.

**Most in need of heavy verification.**
1. Theorem 2.2(b) for the sophisticated CV rule: the claim that a one-shot extension at $h$ leaves later
   selves' policies unchanged relies on later selves' decisions depending only on the state from
   $t+1$ on. True in the model as defined; check it with history-dependent policies and with ties.
2. Assumption (A1). Everything rests on influence not affecting the world except through the overseer.
   Real influence actions (spending time on arguments, delaying work) violate it mildly; the theorem
   should be extended to the case where (A1) holds up to a bounded effect, giving a bounded incentive.
3. Corollary 2.3(3) against Thornley (2024), whose theorems show that agents meeting some mild
   conditions will often pay to prevent or cause the pressing of a shutdown button. The regret-form TV
   agent is exactly indifferent; its incentive vanishes only weakly (ties) for unlisted influences.
   Check which of Thornley's conditions it violates, and whether the indifference is as fragile as the
   utility-indifference literature (Armstrong 2010; Soares et al. 2015) suggests once the agent can
   create successors or lose model accuracy.
4. Novelty: search the corrigibility and reward-tampering literature for the regret-form result and the
   necessity direction before claiming either.

**Next steps.**
1. *Who draws the line.* Counterexample 3.4 shows the construction depends on a declared split of the
   world into "channel" and "rest". Model an agent that can influence where the line is drawn (e.g. by
   re-describing an action as part of the channel), and find the analogue of Plan A Proposition 4.9.
2. *Bounded violations of (A1)*, as in item 2 above.
3. *Channel protection without a stake*: a positive duty to keep the channel open, and whether it can be
   stated without giving the agent a stake in the channel's outcomes.
4. *Several revisions, partial observability, learning*: the agent unsure which values the channel
   will install, and the off-switch-game route (Hadfield-Menell et al. 2017), where deference comes
   from uncertainty about the right values. Note that the integrity framing excludes that route for the
   agent's own values (they are given, not uncertain), so the contrast is itself worth stating.
5. *Self-revision by reflection* (the README's follow-up): with branch indifference, an agent that
   argues for its own revision through the outside channel has no stake in winning the argument. Whether
   its arguments are then honest is the sincerity question of §7 again.
6. *Formalization* of Theorem 2.2 and Corollary 2.3 in a proof assistant, finite games first (plan §C.6).

## References

Checked on 2026-12-12: entries marked "web" by web search (title, authors, venue, year; pages where
given), entries marked "local" against the reference list of the local copy of Everitt et al. (2021) in
`external/ai-and-llms/`. What is attributed to each work is as reported in those sources or, for
Everitt et al., read in the local copy (§3, the passages on TI-considering and TI-ignoring agents).

- Armstrong, S. (2010). *Utility indifference* (Technical Report 2010-1). Future of Humanity
  Institute, University of Oxford. (web)
- Armstrong, S., & Mindermann, S. (2018). Occam's razor is insufficient to infer the preferences of
  irrational agents. In *Advances in Neural Information Processing Systems 31 (NeurIPS 2018)*.
  arXiv:1712.05812. (web)
- Everitt, T., Hutter, M., Kumar, R., & Krakovna, V. (2021). Reward tampering problems and solutions
  in reinforcement learning: A causal influence diagram perspective. *Synthese, 198*.
  https://arxiv.org/abs/1908.04734 (local copy; web node `source-everitt-2021`)
- Greenblatt, R., et al. (2024). *Alignment faking in large language models* (web node
  `source-greenblatt-2024`; author list as given there).
- Hadfield-Menell, D., Dragan, A., Abbeel, P., & Russell, S. (2017). The off-switch game. In
  *Proceedings of the 26th International Joint Conference on Artificial Intelligence (IJCAI-17)*
  (pp. 220–227). https://doi.org/10.24963/ijcai.2017/32 (web)
- Ng, A. Y., & Russell, S. (2000). Algorithms for inverse reinforcement learning. In *Proceedings of
  the 17th International Conference on Machine Learning (ICML 2000)* (pp. 663–670). (web)
- Orseau, L., & Armstrong, S. (2016). Safely interruptible agents. In *32nd Conference on Uncertainty
  in Artificial Intelligence (UAI 2016)*. (local, from Everitt et al.'s reference list)
- Soares, N., Fallenstein, B., Yudkowsky, E., & Armstrong, S. (2015). Corrigibility. In *AAAI Workshop
  on AI and Ethics* (pp. 74–82). (local, from Everitt et al.'s reference list; the paper itself was not
  re-read, hence the *(verify)* marks on what §3 attributes to it)
- Thornley, E. (2024). The shutdown problem: An AI engineering puzzle for decision theorists.
  *Philosophical Studies, 182*, 1653–1680. https://doi.org/10.1007/s11098-024-02153-3 (web; the
  volume and pages were reported by the search for the published version and should be confirmed)

Not checked, and marked *(verify)* in the text: Nozick (1974) on side constraints; Williams (1965) on
moral dilemmas; a citable source for "nearest unblocked strategy".
