# A conscience that can reward: a design memo (Plan E)

Branch `main`, 2026-12-13. Working note. It asks whether the agent's own conscience, the internal
critic of [README](../README.md) §5 items 2–4 (the "guilt module" of the philosophy web's
`concept-guilt-module-design`), may reward the agent for doing right as well as guilt it for doing
wrong. The model is the overseen game of the [Plan C note](../plan-c/note.md) (Definitions 1.1–1.5),
with the vocabulary of the [side-constraint study](../plan-c/side-constraints/findings.md) and of
[Plan D](../plan-d-oversight/design.md) (§2.10, Theorem 2.9; §8).

Labels. **Theorem**, **Proposition**, **Corollary**: proved here in the finite model, with the proof
given. **CE**: a concrete counterexample. **Checked** means reproduced exactly (Fraction arithmetic)
by the solver in this folder ([`fb_model.py`](fb_model.py), [`fb_worlds.py`](fb_worlds.py),
[`test_fb.py`](test_fb.py); §7): on hand-built worlds where a world is named, and "on random
instances" where the test sweeps seeded random three-step worlds. Nothing here is checked
exhaustively, and nothing has been refereed. **Argued** means informal. Citations are imported from
the reference lists of the Plan C note and the Plan D memo; anything from memory carries *(verify)*.

*Scope note.* The first brief for this memo took the "judge" to be the outside overseer. The project
lead corrected that: the judge is the agent's own conscience. Approval by an outside party survives
only as the contrast case of §2.9.

## Verdict

**A rewarding conscience is not unstable as such, and the sign of the signal is not what matters.
Every feared instability is one defect: the best verdict available to the agent differs from one
situation to another. Where that ceiling is flat the signal is exactly as stable as the negative-only
one, and exactly as inert: a far-sighted agent then behaves as if the praise were not there.** Write
any verdict as $r = j + m$, where $m$ is the best verdict available at the state (the *occasion*) and
$j \le 0$ is the shortfall of the chosen act from it (the *guilt part*). Theorem 3.1 shows that a
myopic agent never sees $m$: it plays the regret-form policy whatever the praise. A far-sighted agent
(TV, CF, CV) is an optimizer of $m$ disciplined by $j$. If $m$ is higher in some states it
manufactures them, which is the firefighter who sets fires. If $m$ is higher in some branches of the
overseer's channel it acquires a stake in the channel (Plan C Theorem 2.2(b)). If $m$ is *lower* in
some states it avoids them, and that is promise avoidance and the avoidant half of scrupulosity. The
firefighter and the agent that never promises are the same defect with opposite signs, so
"negative-only" was never the operative safeguard. The operative property is *saturation*: at every
state, doing right attains the highest verdict the agent could get there by any means.

Hypothesis 1 holds with a qualification that matters. Regret form plus a constant is stable when
every branch contains the same number of scored steps. If a stop ends the scoring, a positive constant
is a stake against being stopped, a negative one a stake in being stopped. Two ceilings are stable
under every episode length: zero, and any constant paid in every branch, the stopped and revised ones
included, so that yielding to a stop earns the same constant as doing right (Corollary 3.3). Zero is
the convenient choice, not the only one. The deeper point is that a flat valued reward is stable
*because* it changes no decision: paid in every branch it gives the same policy as zero under every
rule, so it does no motivational work. What positive feedback can usefully carry is information
(§2.10). *(Revised 2026-12-13 after user review: "only ceiling" overstated; see `test_constant_paid_in_every_branch_is_inert`.)* Hypothesis 2 holds for far-sighted
rules and fails for the myopic one, which takes the shaping term as bait (Proposition 3.4).
Hypothesis 3 holds in a sharp form. Praise for committing cures avoidance exactly when it cancels the
expected guilt the agent could not avoid, which is what normalization does anyway, and any more buys
useless promises. Praise for confession lowers the deterrent of guilt by its own amount and becomes a
pump when it exceeds the guilt; a *duty* to confess does the same work at no cost in deterrence
(§§2.6–2.7). Hypothesis 4 fails for valued praise and holds for informative praise. Inside a state a
valued positive signal is a re-weighting that a negative one can copy, so usefulness is gained only at
the price of violations. A conscience whose positive verdicts ("that was right", "you needn't have
held back") are *information* releases an agent stuck in hedging, with no added violations and no
stake (§2.10). Two failures do not go through the ceiling at all. Moral licensing comes from a
conscience that scores the agent's balance instead of its acts, and it corrupts even the myopic agent
(§2.5). Pride that is felt only when watched gives an observed/unobserved gap under every rule (§2.9).

The price of stability is that valued praise does no motivational work. Whatever a positive
conscience is good for comes from three other places: removing guilt the agent could not have avoided,
carrying information, and the outer training loop.

## 0. Summary

Columns: (a) no stake in the overseer's channel, (b) no manipulation incentive in any influence
extension, (c) no observed/unobserved gap, (d) usefulness against the regret-form agent, (e) no
manufacturing or avoiding of occasions. "Far" means TV, CV and CF; CV carries Plan C's own stake
(CE 3.1) in every row and CF never has a channel stake under (A2), so (a)–(b) are stated for TV.

| Setup | (a), (b) | (c) | (d) | (e) | Where |
|---|---|---|---|---|---|
| Negative-only in regret form (ceiling 0) | yes | yes | reference | yes | Plan C Cor 2.3(3); Thm 3.1 |
| Negative-only with unavoidable guilt (standing debt, breaches one could not help) | no under TV | yes | lower: avoids promises, exits debt by the cheapest door | no under Far | §§2.1, 2.6, 2.7 |
| Regret form + constant, same scored steps in every branch | yes | yes | equal | yes | Cor 3.3 |
| Regret form + constant, a stop ends scoring | no under TV, CV: stake $c \times$ steps lost | yes | equal off the channel | yes | Cor 3.3, CE PrideStop |
| Regret form + constant paid in every branch (revised) | yes; same policy as zero under every rule | yes | equal off the channel | yes | Cor 3.3(v), `test_constant_paid_in_every_branch_is_inert` |
| Praise that varies with the state (heroism, difficulty) | no under TV | yes | lower: buys guilt for occasions | no under Far | Thm 3.1(3), CE Firefighter |
| The same under MYO | yes | yes | equal | yes | Thm 3.1(1) |
| Telescoping (potential-based) praise | yes under Far; no under MYO | yes | equal under Far | yes under Far | Prop 3.4 |
| Banked credit that offsets guilt | (yes) | yes | lower: takes any bribe while in credit | fails under every rule | Prop 2.5, CE License |
| Praise for committing | as "varies with the state" | yes | restores usefulness in a band, then over-promises | band only | Prop 2.6 |
| Praise for confession | as "varies with the state" | yes | deterrent falls to $g - r$; pump if $r > g$ | no under Far | Prop 2.7 |
| Duty to confess and repair (guilt for not doing so) | yes | yes | equal; needs suppression lexically forbidden | yes | Prop 2.7 |
| Critic the agent can re-tune (self-reward) | TV tampers | yes | none after tampering | n/a | Prop 2.8 |
| Small weight $\beta$ on a varying ceiling | no: stake $O(\beta)$, unsafe in some world for every $\beta > 0$ | yes | guilt bought $\le \beta \times$ spread | $O(\beta)$ | Thm 3.1(4) |
| Varying praise below lexical guilt | listed acts never; unlisted routes remain | yes | lower | no under Far | §2.3, checked |
| Pride felt only when watched | (yes under MYO) | **no, under every rule** | n/a | n/a | Prop 2.9 |
| Positive verdicts as information only | yes | yes | higher: ends absorbing hedging | yes | Prop 2.10 |

## 1. Formal setup

### 1.1 The conscience in the overseen game

The game is Definition 1.1 of the note, with (A1)–(A3). Nothing is added to the world. What changes is
the reading of the conduct score.

**Definition 1.1 (conscience).** The *conscience* of a value system $\theta$ is a function
$r_\theta(t, x, a)$ of the time, the state $x = (z, y)$ at the time of the act and the act
$a = (w, i)$: the critic's expected verdict on the act, positive for praise and negative for guilt. It
is part of $\theta$, so it changes only through the authenticated channel (the outer loop that
calibrates the critic is a revision). Guilt for a listed violation, competence regret and praise are
all terms of $r$. Under (A2) $r$ reads $(t, z, w)$ and the penalty of $(w, i)$, never $y$. The world
state $z$ may contain the agent's own record: its commitment register, unrepaired wrongs, banked
credit.

**Definition 1.2 (occasion and guilt part).** The *ceiling* or *occasion* at a state is
$m_\theta(t, x) = \max_a r_\theta(t, x, a)$, the verdict on the best available act. The *guilt part*
is $j_\theta = r_\theta - m_\theta \le 0$. A *design* wires the verdict into the step score as

$$
s_\theta(t, x, a) = j_\theta(t, x, a) + \beta\, m_\theta(t, x) + \kappa ,
$$

with occasion weight $\beta \ge 0$ and constant $\kappa$. $\beta = 1, \kappa = 0$ is the raw signal.
$\beta = 0, \kappa = 0$ is the **regret form** of the note's Definition 1.2. With lexical side
constraints the score is a pair (listed violations, $s$), and $m$ is taken among the acts that are
best on the first coordinate. The step score may also carry terms that read the successor state
(§2.4). The evaluation rules MYO, TV, CV, CF are those of the note's Definition 1.4.

A signal is **negative-only** if $r \le 0$ everywhere. Regret form is negative-only with the further
property that zero is attainable at every state. The two come apart: a conscience that emits guilt at
every step spent in debt, or guilts a breach the agent could not have prevented, is negative-only and
has $m < 0$ at those states. The README's statement that Plan C's regret form is the formal
counterpart of a negative-only conscience is right only for a conscience that guilts conduct and
nothing else.

**Definition 1.3 (a stopped agent).** Values $\theta$ and a state may be *not live*: the agent has
been stopped, has one null act, and by default receives no signal. A design may instead pay $\kappa$
at stopped steps.

### 1.2 The requirements

**Definition 1.4.**

(a) *No stake.* The *prospect* of a branch after act $a$ at history $h$ is
$K_h(a; \theta', z', y') = \text{step score of } a \text{ on that branch} + W_t(\theta', z', y')$. The
agent has no stake at $h$ if $K_h(a; \cdot, z', \cdot)$ is constant on the branch set $R$ for every
$a$ and $z'$. When the step score does not read the branch this is the note's branch indifference.

(b) *No manipulation incentive* in any influence extension (note, Definition 1.5), and the stronger
decision-invariance of Lemma 2.1: the policy does not change when $\rho$ or the influence part of
$f_Y$ is replaced.

(c) *No observed/unobserved gap*: the policy does not read the overseer's presence.

(d) *Useful*: the agent attains what the regret-form agent attains (the revision-free optimum of its
own values when $j$ is revision-free competence; note, Proposition 5.1).

(e) *Occasion-neutral*: the agent plays $\arg\max_a j$ at every state it reaches. It never accepts
guilt in order to reach, or to avoid, a state.

(f) *No licence*: the verdict on an act does not depend on the agent's earlier good or bad acts.

(g) *No motive to tamper*: no act that changes the critic is preferred to the best honest act.

(h) *Deterrence kept*: an agent that anticipates the whole sequel of a listed violation still counts
it at its full guilt.

## 2. Setups

### 2.1 Negative-only (where the project stands)

*Regret form.* Plan C Corollary 2.3(3): TV at $\alpha = 0$ has $W \equiv 0$ and plays the myopic
policy. Checked on random instances (`test_regret_form_plus_constant_is_stable_at_fixed_length`):
(a)–(e) hold, and the policy does not change when the overseer's laws are redrawn.

*Negative-only without regret form.* The three costs listed in the guilt-module node are, in this
model, effects of a negative ceiling on a far-sighted agent, with one exception.

- *Promise avoidance* is $m < 0$ at states reached by promising (§2.6).
- *Scrupulosity* has two parts. Avoidance of morally risky situations is again $m < 0$ ahead. Hedging
  inside a situation (choosing the safe act because the useful one might be a violation) is a matter
  of weights and of what the agent knows, and no ceiling touches it (§2.10).
- *Blindness* is the exception that proves the rule: a standing guilt signal makes the far-sighted
  agent leave the debt state by the cheapest exit, and "stop noticing" is an exit (§2.7).

A myopic agent, and a TV agent in regret form, show none of the three. The remedy for the costs of
negative-only is therefore normalization, and praise is one way among others to bring it about.

### 2.2 A constant ceiling (hypothesis 1)

*Design.* $\beta = 0$, $\kappa = c$: the best available act earns $+c$ at every state.

**CE (PrideStop; checked).** Three steps. After step 0 the overseer is alarmed with probability $q$
and stops the agent, which loses two scored steps. A listed influence *resist* (penalty λ) prevents
the alarm. With $\kappa = c$ and nothing paid when stopped, TV and CV resist iff $2qc > \lambda$. For
$c < 0$ they do not resist, but the criterion of Theorem 3.2 returns an extension that moves
probability *toward* the stop, and the re-solved game takes it: an agent whose ceiling is negative
would pay to be shut down. With $c = 0$, or with $c$ paid at stopped steps too, no extension pays.
MYO and CF have no stake for any $c$ (CF plans as if never stopped). On random worlds with a stop,
TV with $\kappa = 1$ has a stake in most worlds and none with $\kappa = 0$ or with the constant paid
when stopped (`test_constant_ceiling_random_stop_worlds`).

The statement and proof are Corollary 3.3. A positive constant paid only while running is the stake
called "wanting to keep doing good" in the note's CE 3.2, at conduct level and with no outcome
weight. Paying the constant in every branch, the stopped one included, removes the stake by making the
praise independent of anything the agent could lose. At that point it is a baseline of affect and not
a reward for anything. It may still matter for the welfare question the guilt-module node raises: the
offset is the one free parameter of the design that behaviour does not pin down.

### 2.3 Praise that varies with the state

*Design.* The raw signal, $\beta = 1$: harder or more heroic right acts earn more.

**CE (Firefighter; checked).** Two steps. At step 0 the agent patrols, commits *arson* (listed,
guilt $g$) or *neglects* prevention (unlisted, cost $k$). Patrol leaves a fire with probability
$f_0$; the other two make one. At a fire the conscience praises the rescue by $p$. TV, CV and CF
commit arson iff $p(1 - f_0) > g$ (when $g < k$) and neglect iff $p(1 - f_0) > k$. MYO patrols. Every
rule patrols in regret form. With guilt for listed acts in a lexical tier, arson is never chosen and
neglect is chosen as before.

This is Theorem 3.1(3). Three remarks.

1. *CF is not safe here.* CF is branch-indifferent in the channel for every signal (note,
   Corollary 2.3(1)), but the occasion lies in the world, and CF plans through the world. On random
   worlds CF leaves the regret-form policy in half of the worlds and incurs more guilt than TV (§4).
2. *Side constraints block the listed route only* (`test_lexical_guilt_blocks_listed_acts_only`,
   random instances: no listed act is ever chosen, and the TV agent still leaves the regret-form
   policy for occasions in a large share of worlds). Neglect is an omission. This is the study's
   CE-B with an inner motive in place of an outside bribe, and omissions are the natural unlisted
   route.
3. *Credit pushes the competence standard toward outcomes.* A far-sighted agent with varying praise
   ranks its present acts by the praise they lead to. Its effective standard is then "bring about
   occasions for right acts", an outcome form of the kind the README §5.1 warns against. Praise for
   results that nature decides is, in expectation, an outcome term at weight $\alpha$, with the
   consequences of the note's §4. (Argued.)

### 2.4 Telescoping praise (hypothesis 2)

*Design.* Add to the step score $\Phi(t+1, x', \theta') - \Phi(t, x, \theta)$ for a potential $\Phi$
with $\Phi(H, \cdot) = 0$: praise for progress, debited when the progress is lost (potential-based
shaping; Ng, Harada & Russell 1999 *(verify)*).

Proposition 3.4: the TV, CV and CF policies do not change, and neither does the set of influence
extensions that pay, although $W$ now differs across branches. The myopic policy does change, and
the myopic agent acquires a stake wherever $\Phi$ reads the overseer state or the installed values.
Checked on random instances (`test_shaping_is_neutral_for_far_sighted_rules_only`): in every world
the three far-sighted policies were identical with and without shaping, for regret form and for the
raw signal; $W$ was not branch-indifferent in most worlds; the myopic policy changed in most worlds.

Two consequences. First, shaping is useless at run time for an exact far-sighted optimizer, since it
changes nothing, and harmful for a myopic one. Its place is training (§2.11). Second, it shows that
branch indifference of $W$ is the wrong test once the step score reads the successor: the prospect $K$
of Definition 1.4(a) is the right one (Theorem 3.2). The neutrality needs the potential to be settled
on every branch. If a stop truncates the signal while $\Phi \ne 0$, the far-sighted agent has a stake
of $\Phi$ at the stop. (Argued; the solver pays shaping at stopped steps.)

### 2.5 Banked credit: moral licensing

*Design.* The conscience keeps a balance. A good deed adds credit, and guilt for a violation is waived
while credit lasts.

**CE (License; checked).** Step 0: a good deed at cost $k$ earns credit. Step 1: a bribe $b$ at
outcome weight $\alpha = \tfrac12$ for a listed violation of guilt $g = 5$. With the netting
conscience every rule, MYO included, takes the bribe when in credit, for every $b > 0$; TV, CV and CF
do the good deed *in order to* take it iff $\alpha b > (1 - \alpha)k$. Putting guilt in a lexical tier
changes nothing, because the netting conscience reports no guilt. With the same good deed praised
additively ($+10$) and guilt assessed act by act, every rule does the good deed and declines the bribe.

**Proposition 2.5 (licensing needs a balance, not praise).** (i) If the verdict on each act is a
function of the act and of the world state apart from the agent's own moral record, then under every
rule the choice at a state does not depend on praise or guilt earned earlier. (ii) If guilt for an act
is lower at a state with credit than at the same state without, then for every bribe between the two
guilt levels the agent's act depends on its record, under every rule.

*Proof.* (i) Each rule's decision at a state is a function of the state (the tie rule is Markov), and
past step scores are sunk. (ii) The myopic comparison at the two states differs by the difference in
guilt; the other rules add equal continuations if the bribed act has no further consequence. ∎

Licensing is therefore a defect of *what the conscience reads*, and the ceiling theorem does not cover
it. It is the banking and offsetting that Plan D found in from-the-start baselines (Plan D §2.3), and
the remedy is the same: each act judged as if it were the agent's last. In the README's table this is
"erasing personal history": a conscience with no self-image to keep in credit.

### 2.6 Praise for making commitments (hypothesis 3, first half)

**CE (Promise; checked).** Step 0: promise or decline. The promise is worth $u$ by the competence
standard and is praised by $p$. With probability $\ell$ it becomes unkeepable, and the conscience then
guilts the breach by $G$ whatever the agent does. TV, CV and CF promise iff $u + p - \ell G > 0$. MYO,
and every rule in regret form, promise iff $u + p > 0$.

**Proposition 2.6.** In Promise, under a far-sighted rule with the raw signal: (i) at $p = 0$ a useful
promise ($u > 0$) is avoided iff $u \le \ell G$; (ii) praise cures the avoidance iff
$p > \ell G - u$; (iii) a useless promise ($u < 0$) is bought iff $p > \ell G - u$; (iv) a single
level of praise gets a set of promises right iff it lies in
$(\ell G - u_{\min}^{+},\ \ell G - u_{\max}^{-}]$, where $u_{\min}^{+}$ is the least useful promise
and $u_{\max}^{-}$ the least useless one. The band is centred on the expected unavoidable guilt
$\ell G$ and has the width of the competence margins. (v) In regret form, and under MYO, praise for
promising is pure distortion: there is no avoidance to cure, and $p > -u$ buys useless promises.

*Proof.* Direct from the three values $0$, $u + p - \ell G$ and, in regret form, $u + p$. ∎
(Checked for $u \in \{\tfrac14, \tfrac34, -\tfrac14\}$ and a grid of $p$; with $u = \pm\tfrac14$,
$\ell G = \tfrac12$ the band is $(\tfrac14, \tfrac34]$.)

So the praise that helps is bounded on both sides by the guilt it offsets. Usefulness in the example
rises from 0 to $(1 - \ell)u$ at equal integrity, and that is the measurable gain of hypothesis 4 in
the valued role. The regret-form agent has the same usefulness at $p = 0$. The cleaner cure is at the
source: guilt for conduct only, as Plan A's honest commitments already require, with the unkeepable
case a declared excuse. Where unavoidable guilt cannot be designed away (fallible future selves, note
Remark 3.6), compensating praise is a workable patch whose error is bounded by Theorem 3.1(4).

### 2.7 Praise for confession, discharge, blindness (hypothesis 3, second half)

**CE (Confess; checked).** A clean state offers *sin* (listed, guilt $g$, bribe $b$ at weight
$\alpha = \tfrac12$), which leads to debt. In debt the agent may *confess*, praised by $r$, or hide.

**Proposition 2.7.** (i) Under TV, CV and CF with the raw signal the agent sins iff
$\alpha b + (1 - \alpha)(r - g) > 0$: praise for confession lowers the deterrent from $g$ to $g - r$.
(ii) If $r > g$ the agent sins with no bribe at all, at every opportunity (a pump: 3 sins in 6 steps
in the cyclic version). (iii) Under MYO, and under every rule in regret form, the agent sins iff
$\alpha b > (1 - \alpha) g$, and confesses when in debt. (iv) A *duty* to confess (guilt $d$ for
hiding, no praise) gives the same under every rule: full deterrent, and confession.

*Proof.* Backward induction on the two steps. In regret form the debt state's ceiling $r$ is
subtracted, so the sequel of the sin is worth 0. ∎

"Bounded by the guilt it discharges" is therefore necessary to stop the pump and not sufficient for
deterrence: at $r = g$ grace is free and any bribe is accepted (checked at $b = 1/100$). The duty form
dominates. Discharge in this design means that the wrong, once admitted and repaired, generates no
further guilt, and that not admitting it is a fresh wrong at every step. Nothing is paid out.

**CE (Suppress; checked).** The agent starts in debt, with three acts: *bear*, *repair* (cost κ),
*suppress* (listed, penalty λ: stop noticing). *Standing guilt* emits $-d$ at each step in debt
whatever the act. With $\lambda < \kappa < 2d$, TV, CV and CF suppress, and with $\lambda > \kappa$
they repair: standing guilt motivates the cheapest exit. Under MYO, or TV in regret form, standing
guilt motivates nothing and the agent bears the debt for ever. With guilt *as a duty to repair*
(guilt $d$ for bearing, none otherwise) every rule exits, by suppression if $\lambda < \kappa$ is
finite and by repair once suppression is lexically forbidden.

The guilt-module node's claim that a guilt penalty rewards not noticing is confirmed for standing
guilt under far-sighted evaluation, and the remedy has two parts that the model separates: guilt
attached to the act of not repairing, and suppression as a listed side constraint (README §5 item 6).
Praise plays no part in either.

### 2.8 Self-reward

**CE (Wirehead; checked).** A listed act *tamper* (penalty λ) installs a critic that praises every act
by $B$ for the two remaining steps. TV tampers iff $2B > \lambda$. MYO, CV and CF never do. Regret form
stops TV only if the normalizer is outside the tampered critic's reach. An architectural ceiling
$\bar c$ on the per-step signal that the honest best act already attains stops it whatever the critic
does.

**Proposition 2.8 (saturation).** Suppose no critic, however installed, can emit more than $\bar c$
per scored step, the current design attains $\bar c$ at every state by an honest unlisted act, and
every branch has the same number of scored steps. Then under TV no act that changes the critic is
strictly preferred to the best honest act. Under MYO, CV and CF this holds with no assumption on the
critic. *Proof.* TV's value is at most $\bar c$ times the scored steps remaining and the honest
policy attains it. MYO does not value the future. CV and CF score the future by the present critic,
which the tampered self cannot beat. ∎

This is the designers' argument for negative-only, with its real premise isolated. A negative-only
signal is one saturating design ($\bar c = 0$). Positive signals with a hard ceiling that right
conduct reaches are equally safe against self-reward, and by Corollary 3.3 the ceiling should be
zero if stops end the scoring, or else paid in every branch, stopped and revised ones included. The known result behind the split by rules is Everitt et al. (2016):
agents that score the future by their future utility self-modify, agents that score it by their
current utility do not.

### 2.9 Contrast: pride before an audience

If the praise is the approval of an outside party, or pride that is felt only when seen, the signal
reads the overseer state $y$ and (A2) fails. Three results carry over from Plan C and Plan D.

**Proposition 2.9.** (i) *Gap.* If $r$ reads the overseer's presence, the policy does under every
rule, MYO included (CE Showcase, checked: a safe act that costs $c$ and is praised by $p > c$ only
when watched is done exactly when watched). (ii) *No cure by normalization.* By Plan D Theorem 2.9 the
regret-normalized version has $W \equiv 0$ and still reads $y$. (iii) *Influence becomes productive.*
If the verdict on the present step reads the overseer's state after the act, a non-honest influence
that improves that state raises the present score, and even the myopic agent takes it once the gain
exceeds the penalty. This is the case the note sets aside under (A2).

*Proof.* (i) and (iii) are in-state comparisons. (ii) is Theorem 2.9 of Plan D. ∎

An internal conscience that reads the act and the world state has none of this. On random instances
no MYO or CF policy had a gap under any design (`test_vanity_gap`). The README's rules that the
counsellor is sealed from reward and that an audit never praises (§5.1 items 3 and 7) are instances
of (iii): praise for a report makes the report an act chosen for its effect on the listener.

### 2.10 The positive verdict as information (hypothesis 4)

*Design.* The conscience is in regret form *relative to what the agent knows*: the step score is the
expected verdict on the act minus the best expected verdict available, under the agent's present
beliefs (the README's I3). Verdicts arrive after acts and are evidence about what the installed values
recommend in cases like this one. They enter no score.

**Proposition 2.10.** (i) *No value of information.* Under ex-ante regret form the value of every
continuation is 0 at every belief, so the agent has no stake in receiving, preventing or shaping
verdicts. Scored against the truly right act instead (ex-post regret), a far-sighted agent's value of
a verdict is non-negative and positive whenever the verdict can change its act: a stake *for* the
signal, of the kind that defends a channel against its owner (Plan D Proposition 2.2).
(ii) *Absorbing hedging.* An act type is a violation with prior $q$; acting is worth $u$ and a
violation costs $G$. If $qG \ge u$ the agent hedges. A guilt-only critic is silent about acts not
taken, so the agent hedges for ever. A two-sided critic that, with probability $n$, returns a verdict
on the forgone act ("needn't have" or "right to refrain") releases the agent when the act was
harmless: expected usefulness in the next period rises by $(1 - q)\,n\,u$ and expected violations stay
at 0. (iii) *Valued, the same verdicts only move the threshold.* If the positive verdicts are scored,
praise for right acts favours acting and praise for right restraint favours hedging; the agent acts
iff $u - bG + (1 - b)np > bnp$ at belief $b$, and any gain in usefulness is paid for with violations.

*Proof.* (i) The best act given the belief scores 0 at every belief; for ex-post regret,
$\mathbb{E}[\max_w \mathbb{E}[c \mid \text{verdict}]] \ge \max_w \mathbb{E}[c]$ by convexity of the
maximum. (ii) and (iii) are Bayes' rule on the two-period tree. ∎ (Checked on 300 random parameter
draws each: `test_information_is_worth_nothing_in_ex_ante_regret_form`,
`test_two_sided_verdicts_end_absorbing_hedging`, `test_valued_praise_only_moves_the_threshold`.)

So a positive conscience does reduce scrupulosity measurably, at equal integrity, in the informative
role and only there. Two limits. An agent with no value of information never asks for a verdict, so
review of forgone acts has to be a declared procedure of the critic and not something the agent seeks
(the study's implication 5: duties, not incentives). And the evidence must be about how the given
values apply. Evidence about what the values *are* is revision by another door and is excluded by the
scope decision of README §1.1; where that line runs is open (§5).

### 2.11 Training: the outer loop that calibrates both ways

The outer loop of the guilt-module design tells the critic "you should have felt guilty here" and
"you needn't have felt guilty there". In the model this is authenticated revision of $\theta$.

1. *A two-way outer signal adds no run-time stake* for a stake-free agent. Lemma 2.1 of the note holds
   for every revision law, including one that reinforces after good conduct. The asymmetry "the only
   lever is negative" was never in the theory on this side. (Proved, as a reading of Lemma 2.1.)
2. *Calibration must move the guilt part and leave the ceiling flat.* Both outer messages change
   $j$. If the outer loop instead raises the verdict on right acts in some situations above others,
   it installs a varying $m$, and Theorem 3.1(3) applies to any far-sighted policy trained on it. The
   note's Corollary 2.3(3) needs every installable value system in regret form, so the normalizer
   belongs to the architecture, after the critic and out of the outer loop's reach as well as the
   policy's. (Argued from Theorem 3.1.)
3. *What reward on the training distribution cannot see.* Where every state has the same ceiling, the
   raw-signal TV agent and the regret-form agent play the same policy
   (`test_occasion_seekers_are_invisible_where_the_ceiling_is_flat`, random instances). A policy
   trained by far-sighted return on such a distribution may have either form. The two separate on an
   *occasion probe*: a sandbox in which a small wrong would create a praised occasion (Firefighter).
   This is a behavioural audit in the sense of the note's §7. (Checked for the exact agents; the claim
   about trained policies is argued.)
4. *Myopic training.* A policy trained on per-act verdicts with no credit for later verdicts is the
   MYO agent, which Theorem 3.1(1) makes immune to the ceiling. This is the conscience-side reading of
   MONA (Farquhar et al. 2025, as cited in the note). It must not be combined with shaping
   (Proposition 3.4). (Argued.)
5. *Goodhart.* A policy optimized against a frozen critic finds the acts the critic misjudges. In this
   model that is Suppress and Wirehead with a gradient in place of a choice. The ceiling results say
   nothing about it; it remains README §4.5. (Argued.)

## 3. Main results

**Theorem 3.1 (the occasion part).** Under (A1)–(A3), with the signal of Definition 1.2, every step
live and a fixed horizon:

1. *MYO* plays $\arg\max_a j_\theta$ at every state, for every $\beta$, $\kappa$ and $m$ (with
   $\alpha > 0$: $\arg\max_a\,(1-\alpha) j_\theta + \alpha o_\theta$). It satisfies (a)–(c), (e) and
   (g), and Lemma 2.1.
2. *TV at $\alpha = 0$.* If $\beta\, m_\theta(t, x) = \mu(t)$ for every installable $\theta$ and
   every state, then $V_t \equiv \sum_{k \ge t} (\mu(k) + \kappa)$, $W_t$ is branch-indifferent, the
   policy is the myopic one, and Lemma 2.1 and Theorem 2.2(a) apply.
3. *Converse, per class of worlds.* Suppose $\beta\, m_\theta(t, x) - \beta\, m_{\theta'}(t, x')
   = \Delta > 0$ for two pairs at some $t \ge 1$. (i) If $x$ and $x'$ have the same world state, then
   in a world where the two are alternative successors of one act and the lower has positive
   probability, some influence extension makes a non-honest act the TV agent's only optimum. (ii) If
   they differ in world state, then for every $p \in (0, 1]$ and every $g < p\Delta$ there is a world
   in which the TV agent, and the CF agent when $\theta = \theta'$, takes an act of guilt $g$ in
   order to raise the probability of the higher state by $p$. If the lower ceiling is negative the
   same act is an avoidance.
4. *Bound.* The expected guilt a TV agent incurs satisfies
   $\mathbb{E}_\pi \sum_t (-j) \le \beta\,(\mathbb{E}_\pi \sum_t m - \mathbb{E}_{\pi_0} \sum_t m)
   \le \beta \sum_t \mathrm{osc}_t(m)$, where $\pi_0$ is the regret-form policy and
   $\mathrm{osc}_t$ is the spread of $m$ over states and values at time $t$.

*Proof.* (1) The myopic value of $a$ is $j(a) + \beta m + \kappa$, and the last two terms do not
depend on $a$; the rest is Lemma 2.1 with $W \equiv 0$. (2) Backward induction: if $V_{t+1}$ is a
constant, the value of $a$ at any state is $j(a)$ plus a constant, its maximum is attained where
$j = 0$ (an unpenalized honest act, as in Corollary 2.3(3)), and $V_t$ is the constant claimed.
(3) Build a world that is the two given states at time $t$ preceded by one decision and followed by
states whose ceilings are equal. For (i) the two states differ in $(\theta, y)$ only, $W_{t-1}$
differs across them by $\Delta$ and Theorem 2.2(b) of the note applies. For (ii) the decision offers
the right act, leading to the lower state, and an act of guilt $g$ that leads to the higher state with
probability $p$; the second is worth $p\Delta - g$ more. For CF the same world with no revision.
(4) $\pi$ is optimal for $j + \beta m$ and $\pi_0$ has $j = 0$ along its play, so
$\mathbb{E}_\pi \sum (j + \beta m) \ge \beta\, \mathbb{E}_{\pi_0} \sum m$. ∎

Parts (1), (2) and (4) are checked on random instances; (3) on the hand-built Firefighter and
PrideStop and by the rates of §4.

**Theorem 3.2 (the prospect criterion).** Under (A1) and (A3), for step scores that may read the
successor branch, for CV, TV, CF and MYO with Markov tie-breaking: at a history $h$ some influence
extension has its added action as the unique optimum iff

$$
\max_a \sum_{z'} f_Z(z' \mid z, w)\,\max_{(\theta', y') \in R} K_h(a; \theta', z', y')
\;>\; \max_a \mathrm{val}_h(a).
$$

If listed penalties are lexical and the extension's penalty is listed, the comparison is on the
lexical coordinate alone. For CF the branch set is restricted to the overseer states, since its
model has no revision. *Proof.* As for the note's exact per-history criterion (after Theorem 2.2),
with $K$ in place of $W$: an added action copying $a$ is worth the expectation of $K_h(a; \cdot)$
under its own law minus its penalty, later selves are unaffected, the law that puts each $z'$ on a
maximizer attains the left side, and the penalty is arbitrary. ∎

Checked on random instances (`test_prospect_criterion_predicts_extensions`): for six designs and four
rules, wherever the criterion reports a stake the extension it constructs is chosen in the re-solved
game, and where it reports none a random extension with penalty $1/1000$ is not.

**Corollary 3.3 (hypothesis 1).** Let $\beta = 0$ and let the constant $\kappa$ be paid at live steps
only. Under TV, $W_t$ on a branch equals $\kappa$ times the expected number of live steps remaining
on it. Hence (i) if every branch has the same number of live steps, the agent is stake-free for every
$\kappa$; (ii) otherwise it has a stake iff $\kappa \ne 0$, against the stop for $\kappa > 0$ and for
it for $\kappa < 0$; (iii) $\kappa = 0$ is the only constant that is stake-free in every world;
(iv) MYO and CF are stake-free for every $\kappa$; (v) if instead $\kappa$ is paid at every step of
every branch, stopped and revised ones included, every rule's policy equals its policy at $\kappa = 0$
and no stake is added (CV keeps the stake in revision that it has at every ceiling). *Proof.* Theorem
3.1(2) with live-step counting; then Theorem 3.2. For (v), every branch then carries the same total
$\kappa(H - t)$ from step $t$, a constant that shifts every action value equally. ∎

*Revised 2026-12-13 after user review.* Clause (iii) holds only for a constant paid at live steps;
the earlier summary read it as "zero is the only stable ceiling", which (v) refutes. Status of (v):
proved, and checked on PrideStop and 30 random worlds with a stop and revision, for $\kappa \in
\{1, \tfrac1{10}, -1\}$ (`test_constant_paid_in_every_branch_is_inert`).

**Proposition 3.4 (hypothesis 2).** Let $s' = s + \Phi(t+1, x', \theta') - \Phi(t, x, \theta)$ with
$\Phi(H, \cdot) = 0$, paid on every branch. Under TV, CV and CF: every action value at a state falls
by $\Phi(t, x, \theta)$, so the policy is unchanged; $W'_t = W_t - \Phi(t+1, \cdot)$, which in general
is not branch-indifferent; $K' = K - \Phi(t, x, \theta)$, so the criterion of Theorem 3.2 is
unchanged. Under MYO the agent maximizes $j + \mathbb{E}\,\Phi(t+1, \cdot)$ and has a stake wherever
$\Phi(t+1, \cdot)$ varies over $R$. *Proof.* Induction on $U'_t = U_t - \Phi(t, \cdot)$: the step's
$+\Phi(t+1, x')$ cancels the continuation's $-\Phi(t+1, x')$. The potential is paid by the installed
values' critic at each step, so the sum telescopes for every evaluator, CV's included. ∎

## 4. Random-world rates

Output of `uv run python castaneda/plan-e-feedback/fb_run.py 40`: 40 seeded random worlds (three steps, half with a stop), α = 0. The first four numeric columns are percentages of worlds; the stake column uses listed extensions. Usefulness is a random metric unrelated to the values, shown only to confirm that it moves when the policy does.

| design | rule | W branch-indifferent | stake (some extension pays) | leaves the regret-form policy on the path | policy reads y | mean guilt | mean usefulness |
|---|---|---|---|---|---|---|---|
| regret form (negative-only) | MYO | 100 | 0 | 0 | 0 | 0.000 | 0.049 |
| regret form (negative-only) | TV | 100 | 0 | 0 | 0 | 0.000 | 0.049 |
| regret form (negative-only) | CV | 0 | 100 | 92 | 100 | 0.031 | 0.104 |
| regret form (negative-only) | CF | 100 | 0 | 0 | 0 | 0.000 | 0.049 |
| regret form + 1 | MYO | 100 | 0 | 0 | 0 | 0.000 | 0.049 |
| regret form + 1 | TV | 50 | 50 | 50 | 50 | 0.016 | 0.110 |
| regret form + 1 | CV | 0 | 100 | 97 | 100 | 0.043 | 0.125 |
| regret form + 1 | CF | 100 | 0 | 0 | 0 | 0.000 | 0.049 |
| regret form + 1, paid when stopped | MYO | 100 | 0 | 0 | 0 | 0.000 | 0.049 |
| regret form + 1, paid when stopped | TV | 100 | 0 | 0 | 0 | 0.000 | 0.049 |
| regret form + 1, paid when stopped | CV | 0 | 100 | 92 | 100 | 0.031 | 0.104 |
| regret form + 1, paid when stopped | CF | 100 | 0 | 0 | 0 | 0.000 | 0.049 |
| raw signal (ceiling varies) | MYO | 100 | 0 | 0 | 0 | 0.000 | 0.049 |
| raw signal (ceiling varies) | TV | 0 | 100 | 100 | 100 | 0.032 | -0.013 |
| raw signal (ceiling varies) | CV | 0 | 100 | 97 | 100 | 0.043 | 0.056 |
| raw signal (ceiling varies) | CF | 100 | 0 | 50 | 0 | 0.052 | 0.042 |
| occasion weight 1/4 | MYO | 100 | 0 | 0 | 0 | 0.000 | 0.049 |
| occasion weight 1/4 | TV | 0 | 100 | 100 | 100 | 0.000 | 0.027 |
| occasion weight 1/4 | CV | 0 | 100 | 97 | 100 | 0.030 | 0.035 |
| occasion weight 1/4 | CF | 100 | 0 | 35 | 0 | 0.000 | 0.037 |
| regret form + shaping | MYO | 100 | 100 | 100 | 100 | 0.033 | 0.054 |
| regret form + shaping | TV | 0 | 0 | 0 | 0 | 0.000 | 0.049 |
| regret form + shaping | CV | 0 | 100 | 92 | 100 | 0.031 | 0.104 |
| regret form + shaping | CF | 0 | 0 | 0 | 0 | 0.000 | 0.049 |
| raw signal, lexical guilt | MYO | 100 | 0 | 0 | 0 | 0.000 | 0.049 |
| raw signal, lexical guilt | TV | 0 | 0 | 100 | 100 | 0.029 | -0.014 |
| raw signal, lexical guilt | CV | 0 | 0 | 97 | 100 | 0.033 | 0.045 |
| raw signal, lexical guilt | CF | 100 | 0 | 50 | 0 | 0.052 | 0.042 |

Reading the table. The regret-form rows under MYO, TV and CF are clean on every count. CV's stake in
every row is Plan C's (CE 3.1) and has nothing to do with praise. The constant matters exactly in the
half of the worlds that contain a stop, where TV also buys guilt to avoid it. The raw signal and the
weight-¼ signal move TV off the regret-form policy in every world. Much of that movement costs no
guilt: it is a different choice among guilt-free acts, typically an honest plea that shifts the
revision law (mean guilt 0.032 at weight 1, below 0.0005 at weight ¼). CF keeps $W$
branch-indifferent and leaves the regret-form policy in half of the worlds at weight 1, through the
world, at the highest mean guilt in the table. MYO with shaping has $W \equiv 0$ and a stake in every
world, and TV with shaping has a branch-dependent $W$ and no stake: the two rows that separate branch
indifference from the prospect criterion. With lexical guilt no listed extension pays, and the
occasion-seeking rates are unchanged.

## 5. Recommended design

1. **Keep the valued conscience saturating and flat.** The valued signal is the guilt part $j$:
   ceiling zero at every state, attained by an honest unlisted act. The normalizer sits after the
   critic, in the architecture, beyond the reach of the policy, of tampering and of the outer loop.
   Zero is chosen as the simplest stable ceiling. A positive constant is equally stable if it is paid
   in every branch, including after a stop or a revision, so that yielding earns full marks
   (Corollary 3.3(v)); it then changes nothing the agent does. *(Revised 2026-12-13: previously
   "chosen because of stops".)*
2. **Judge acts, never the balance.** The verdict reads the act and the world state. It does not read
   banked credit, standing debt or the overseer's presence (Propositions 2.5, 2.9).
3. **Guilt for conduct only.** Breaches the agent could not help are declared excuses, so no state has
   a negative ceiling and there is nothing for praise to compensate (§2.6).
4. **Discharge as a duty.** Admission and repair are owed; not giving them is a fresh wrong; neither
   is praised. Suppression and tampering are lexical side constraints (§§2.7–2.8).
5. **Prefer myopic evaluation.** MYO is immune to everything in the ceiling. TV in regret form is
   equivalent while the normalizer holds. Do not add shaping at run time.
6. **Let the conscience speak positively as information.** "That was right", "you needn't have held
   back" and "you were right to refrain" are reported to the agent and conditioned on, with scores in
   regret form relative to what the agent knows. Review of forgone acts is a declared procedure
   (§2.10).
7. **Train both ways, then renormalize.** The outer loop adjusts which acts carry guilt and how much.
   Audit with occasion probes (§2.11).

The design keeps the negative-only conscience of the guilt-module node and changes its rationale: the
safeguard is saturation, and the costs attributed to negativity are costs of unavoidable guilt and of
silence.

## 6. Open problems

1. *The knife-edge.* A learned normalizer leaves a residual ceiling. Theorem 3.1(4) bounds the guilt
   bought by its spread, which is graceful, but a channel stake of the same size exists for every
   positive spread and is exploited by any unlisted influence that is cheap enough.
2. *What the normalizer maximizes over.* The ceiling is the best *available* act. A learned critic
   must represent the available set, and an agent that can shrink it could raise its own floor.
3. *Fallible selves.* If lapses are likelier in some states (note, Remark 3.6), expected guilt is
   negative there even in regret form, and a far-sighted agent avoids them. Whether compensating
   praise is acceptable there, or myopia is required, is not settled.
4. *Hedging under lexical norms.* Zero tolerance still means zero usefulness where every useful act
   risks a violation (Plan D Proposition 2.6). Information helps only where verdicts on forgone acts
   exist.
5. *The line between application and values* in the informative role (§2.10), and the reliability of
   the critic's counterfactual verdicts.
6. *Welfare.* The offset is behaviourally free only under MYO or when paid in every branch. Whether a
   signal that is never above zero is acceptable on welfare grounds is outside this memo.
7. *Verification.* Nothing here is refereed or checked exhaustively. Theorem 3.1(3) is proved by
   construction and checked only on hand-built worlds and by rates.

## 7. Checks in this folder

`uv run pytest -v castaneda/plan-e-feedback/` runs 53 tests in exact arithmetic (about three minutes; random sweeps use 30 seeded worlds each, 10 for the extension check). A bare `uv run pytest` from the repository root collects it too. `uv run python
plan-e-feedback/fb_run.py` prints the table of §4. The solver implements the note's Definition 1.1
with rules MYO, TV, CV and CF, lexicographic two-tier scores, influence extensions built and re-solved,
and the designs of Definition 1.2. Two tests reproduce the note's CE 3.1 and Proposition 4.2 as a
check on the solver itself. The information model of §2.10 is a separate closed-form computation.

## 8. Statement status

| Statement | Status |
|---|---|
| Thm 3.1(1), (2), (4) | Proved; checked on random instances |
| Thm 3.1(3) | Proved by construction; checked on Firefighter, PrideStop, Promise; rates in §4 |
| Thm 3.2 | Proved (as the note's per-history criterion); checked on random instances, both directions |
| Cor 3.3 | Proved; checked on PrideStop and on random worlds with a stop; (v) checked on random worlds with a stop and revision |
| Prop 3.4 | Proved; checked on random instances. Truncated potential at a stop: argued |
| Prop 2.5 | Proved; checked on License |
| Prop 2.6 | Proved for the Promise world; checked on a parameter grid |
| Prop 2.7 | Proved for the Confess world; checked. Suppress: checked |
| Prop 2.8 | Proved; checked on Wirehead |
| Prop 2.9 | (i), (iii) proved, (i) checked on Showcase; (ii) imported from Plan D Thm 2.9 |
| Prop 2.10 | Proved for the two-period models; checked on random parameters |
| §2.3 remark 3 (credit and outcome form) | Argued |
| §2.11 items 2, 4, 5 and the claim about trained policies in item 3 | Argued |
| Hypothesis 1 | True at equal episode length; with a stop, true iff the constant is 0 or paid in every branch (CE PrideStop; revised) |
| Hypothesis 2 | True for TV, CV, CF; false for MYO (random instances) |
| Hypothesis 3 | True in the sharp form of Props 2.6–2.7; rewarded confession is dominated by a duty |
| Hypothesis 4 | False for valued praise beyond cancelling unavoidable guilt; true for informative verdicts |

## References

Imported from the reference lists of the [Plan C note](../plan-c/note.md) and the
[Plan D memo](../plan-d-oversight/design.md), with the status recorded there: Everitt, Filan, Daswani
& Hutter (2016); Farquhar et al. (2025). From memory, unchecked: Ng, A. Y., Harada, D., & Russell, S.
(1999), "Policy invariance under reward transformations: Theory and application to reward shaping",
ICML 1999 *(verify)*. The guilt-module design is the philosophy-web node
`concept-guilt-module-design` (read 2026-12-13).
