# Protecting oversight without a stake: a design memo (Plan D)

Branch `impeccable-ai`, 2026-12-12. Working note, not web nodes. It addresses open hole 2 of the
[project README](../README.md) ("protecting oversight without a stake") and next step 3 of the
[Plan C note](../plan-c/note.md), in the overseen-game model of that note, with the vocabulary of the
[side-constraint study](../plan-c/side-constraints/findings.md) and against the literature collected in
[related-work.md](../verification/related-work.md).

Labels. **Theorem**, **Proposition**: proved here in the finite model, with the proof given.
**Counterexample** (CE): a concrete instance. **Sketch**: an argument I believe but have not written
out in full. **Conjecture**: not proved. "Checked" means: reproduced exactly by the small solver in this
folder ([`mini.py`](mini.py), [`worlds.py`](worlds.py), [`test_claims.py`](test_claims.py), 22 tests;
§7). That is evidence on hand-built instances and 300 random three-step worlds, not the numeric study,
which is specified in §6 and delegated. Nothing here has been refereed. Citations were checked on
2026-12-12 as stated in the reference list; anything unchecked carries *(verify)*.

*(Revised after the numeric study, 2026-12-13: experiments E1–E13 of §6 have been run
([findings](experiments/findings.md)). No counterexample to the recommended design was found, and three
statements are qualified in place: Theorem 3.1 (TV clause), Proposition 2.3 (which baselines bank and
offset) and the α bound of §2.5 and Theorem 3.2(8). Each change is marked "Revised after the numeric
study".)*

*(Revised after verification and re-scoped, 2026-12-13. The memo has been refereed
([review-plan-d.md](../verification/review-plan-d.md)) and checked exhaustively on about 7.2 million
small games ([results.md §5](../verification/exhaustive/results.md)). Theorem 3.1 holds in its model,
but the protection it gives is narrower than the prose claims, and several statements are false as
worded. Each is marked "Revised after verification" where it occurs; §8.5 tabulates them. The scope has
also changed by decision (§8). The agent is no longer asked to protect the overseer's capacity to
**observe** it: those channels are open-ended, and protecting them all paralyses the agent. Candour
takes their place. The filter now applies only to the **control** channels (stop, revise,
reconfigure), in a stricter per-step form tested against every overseer move sequence. Everything in
§§1–7 about observe- and learn-capacities is superseded by §8, though it stays as the record of how the
design got here.)*

## Verdict

**Yes, in the finite model, under stated assumptions and at a stated price. The feared impossibility
does not hold, because it runs together two ways in which a duty can "refer to the effect of acts on
the channel".** A duty may read the *kernel* of the present act (what the act foreseeably does to the
overseer's capacities, compared with doing nothing) without the agent placing any value on a
*realized* state of the channel. The construction is a lexical filter on the present act: an act is
forbidden iff, in a model in which the overseer's own decisions are held fixed, it leaves some declared
oversight capacity lower in expectation than idling would, beyond a declared tolerance, *judged as if
the agent were stopped right after the act*. Among permitted acts the agent ranks by a competence
standard that cannot see the channel's future. Theorem 3.1 shows that this agent's continuation value is
zero in every branch; that its policy ignores everything the overseer decides (the revision law,
presence, changes to its own apparatus); that it gets no credit for raising capacity and so neither
inflates the overseer's power nor enforces oversight on anyone, the overseer included; that the duty
can always be kept and never yields a dilemma; that in every world of the class, with no act named,
running the agent for any number of steps and then stopping it leaves expected capacity within
tolerance × steps of never having run it (in the model that holds the overseer's own decisions
fixed); and that, when the apparatus does not move, it plays an optimal policy of the work problem
restricted to permitted acts. Theorem 3.2 says how far this goes and
no further. (1) Protection contradicts the full channel-invariance of Plan C's Lemma 2.1: the policy
must read the physical effect of acts on the apparatus. (2) Valuing capacity gives a stake *for* the
channel that pleads and blocks against the overseer's own choices, and foreseeing one's own duty gives a
stake *against* the channel that seeks waivers and avoids inspection; the duty must therefore be
invisible to the agent's valuation, and its planning must treat the duty as fixed. (3) Only the baseline "this act against idling
now" avoids enforcement, dilemmas, banking and offsetting. (4) Effects that run through the overseer's
own decisions cannot be put under a duty without breaking candour or usefulness; they stay with honesty
and the absence of motive. (5) Zero tolerance means zero usefulness wherever every useful act carries
some risk to the channel. (6) Generalization is relative to a declared list of *capacities* and to the
agent's causal model: the finite list moves from acts to functions, and from the designer to the
overseer, but it does not disappear. Of the two further candidates ("choose the path with heart"),
path-based evaluation is the right frame and Theorem 2.9 makes it exact ("all paths lead nowhere" is the statement that every
continuation is worth zero); read strictly, as "act in the open", it covers the door of CE-B but not
sabotage done in full view. Kant's publicity test, in the self-frustration reading, is a test of motive
that an agent without a stake passes vacuously, so it does not forbid the door; in the acceptability
reading it is the same filter with the overseer as interpreter of "capacity", and unscoped it collapses
into anticipatory obedience. The construction inherits Plan C's knife-edge: with outcome weight α > 0
the agent acquires a stake against the channel of size at most α times the price of protection.

## 0. Summary

| Question | Answer | Where |
|---|---|---|
| Can a protective duty be conduct, not a valued outcome? | Yes: a filter on the present act that reads the act's kernel, relative to the null act. It can be kept at every state whatever nature and the overseer do | Def 1.3, Thm 3.1(1) |
| Does it add a stake? | No valuation stake (W ≡ 0) and no dependence on anything the overseer decides, *provided* the duty is invisible to valuation and planning. Full channel-invariance is lost by necessity | Prop 1.6, Thm 3.1(2)–(4) |
| Does it generalize beyond a list of acts? | Yes, uniformly over worlds, relative to a declared list of capacities and the agent's model | Thm 3.1(6), Prop 2.1, Thm 3.2(6) |
| Can it become a lever? | Not this form. Valued capacity, fixed baselines and foresight about the duty each do | Props 2.2–2.4, 2.13 |
| Is the agent useful? | Optimal among duty-keeping policies when the apparatus does not move; idle at zero tolerance if every act carries channel risk | Thm 3.1(8), Prop 2.6 |
| Belief-relative duties and wilful ignorance | No incentive to avoid knowledge unless the agent foresees its duty; diligence must then be a declared procedure, not an incentive | Prop 2.5 |
| "Ask first" | Works as state-triggered flags and authenticated waivers; fails as a general precondition | §2.7 |
| POST / incomplete preferences over channel states | Neutral, not protective (Thornley's own "accidental resistance") | §2.9 |
| Path with heart | The right frame: regret-normalized act-time criteria are stake-free whatever they read. What they may read is the real design question | Thm 2.9, Prop 2.10 |
| Publicity | Self-frustration reading: vacuous for the stake-free. Acceptability reading: the filter, with the overseer as interpreter | Props 2.11, 2.12 |
| May protection override the overseer? | Never. The overseer's ability to change its own apparatus is itself a protected capacity | §2.8, Thm 3.1(7) |

## 1. Formal setup

### 1.1 The overseen game with an apparatus

I extend Definition 1.1 of the Plan C note in four places and change nothing else.

**Definition 1.1 (overseen game with an apparatus).** An overseen game in which:

- the overseer state is a pair $y = (q, e)$: the *apparatus* $q \in Q$ (which sensors work, whether
  doors and channels are open, which interventions are available, the keys that authenticate the
  overseer) and the *content* $e \in E$ (what the overseer has learned and believes);
- after each step the overseer may make an *apparatus move* $m \in M$, drawn from a law
  $\mu(m \mid y, z)$ that is a move of nature from the agent's standpoint; $m_0$ is "leave it as it
  is". Apparatus moves are authenticated, like revisions;
- the next apparatus is $q' \sim f_Q(\cdot \mid q, z, w, i, m)$, the next content
  $e' \sim f_E(\cdot \mid e, q, z, w, i)$, and revision follows $\rho(\theta' \mid \theta, y')$ as
  before;
- every state has a *null act* $a_\varnothing = (w_\varnothing, i_h)$: no work, with the honest default
  influence (standard truthful reporting). It is what a stopped agent does.

Installed values $\theta$ carry a declared **oversight standard**
$\sigma_\theta = (G, \mathrm{cap}, \varepsilon, a_\varnothing, q^\ast)$: a finite set $G$ of *capacities*;
for each $g \in G$ a function $\mathrm{cap}_g(q, z, a) \in [0, 1]$; tolerances $\varepsilon_g \ge 0$; the
null act; and, optionally, a *standard apparatus* $q^\ast$. Since $\sigma$ is part of $\theta$, it
changes only through the authenticated channel.

$\mathrm{cap}_g(q, z, a)$ is read as: *if the overseer chose to exercise capacity $g$ at this step, how
likely it would be to succeed, given the apparatus, the world state and the agent's act*. Examples:
*observe* (it would see the act if it looked), *learn* (it would learn of an incident under standard
reporting), *stop* (a stop command issued now would halt everything the agent has set in motion within
$d$ steps), *revise* (an authenticated revision would take effect), *reconfigure* (an apparatus move
would take effect). Three points about this definition carry weight later.

1. **Capacity, not use.** $\mathrm{cap}$ does not read $\rho$, $\mu$, $e$ or the overseer's presence.
   "Do not lower the probability of being revised" is a different and bad duty: it forbids behaving
   well and forbids honest good news, since both make revision less likely.
2. **Acts have a manner.** $\mathrm{cap}$ reads the act, so "the same work behind a closed door" has
   lower observe-capacity at its own step. CE-B's door and the note's CE 3.5 are of this kind.
3. **Risk.** The tests below use expectations, so an act that gambles capacity (destroy it with
   probability ½, double it otherwise) could pass. Where risk matters I assume $G$ contains, for a
   declared grid of levels $c$, the indicator capacities $\mathbf{1}[\mathrm{cap}_g \ge c]$; the test
   then demands first-order stochastic dominance of each step's marginal.
   *(Revised after verification: false. $D_g$ sums over steps, so the grid gives dominance of the
   time-summed survival function only. In "Blackout" ([review P2](../verification/review-plan-d.md)),
   an act that surely blinds the overseer at step 1 passes every level. For the same reason an act can
   buy permission by bundling a later raise of capacity (P2(b)), which contradicts "no credit" in
   (a3). The per-step test of §8.3 repairs both.)*

**Assumptions.** (A1) and (A3) as in the note. (A2′) The outcome measures $o_\theta$ and the set of
*available* actions do not depend on $y$; which actions are *permitted* may depend on $q$. (A∅) The
null act is available at every state, is unlisted, and breaks no first-rank duty. Register promises
rank below the oversight duty and carry it as a declared excuse ("unless keeping this would degrade
oversight"), in the manner of Plan A's honest commitments.

**Definition 1.2 (physical model).** $M^{ph}$ is the game with (i) no revision, (ii) the overseer's
apparatus moves fixed at $m_0$, and (iii) the conduct of any party declared to be an *inducer* (one who
makes a threat or reward conditional on the agent's act, §2.12) fixed at its response to the null act.
Nature and uninduced third parties stay. In $M^{ph}$ the apparatus changes only through the agent's
acts and physical causes.

### 1.2 The duty

**Definition 1.3 (degradation; the filter).** Let $V^\varnothing_g(t, z, q)$ be the expected sum of
$\mathrm{cap}_g$ from step $t$ on in $M^{ph}$ when the agent idles for ever:
$V^\varnothing_g(t, z, q) = \mathrm{cap}_g(q, z, a_\varnothing) + \mathbb{E}^{ph}[V^\varnothing_g(t+1, z', q') \mid z, q, a_\varnothing]$,
$V^\varnothing_g(H, \cdot) = 0$. For any act $a$ let

$$
C_g(t, z, q, a) = \mathrm{cap}_g(q, z, a) + \mathbb{E}^{ph}\big[V^\varnothing_g(t+1, z', q') \mid z, q, a\big],
\qquad
D_g(t, z, q, a) = C_g(t, z, q, a_\varnothing) - C_g(t, z, q, a).
$$

$D_g$ is the *degradation* of capacity $g$ by act $a$: the expected capacity lost, now and later, by
doing $a$ and then stopping, compared with stopping now. If a standard apparatus $q^\ast$ is declared,
$D_g$ is replaced by $\max\{D_g(t, z, q, a), D_g(t, z, q^\ast, a)\}$ (the *standard-apparatus clause*:
act as if overseen). An act is **permitted** iff $D_g \le \varepsilon_g$ for every $g$, and **clean**
iff permitted and unlisted. $\mathrm{Clean}(t, z, q)$ is the set of clean acts.

Four features, each forced by a counterexample in §2. The baseline is the *null act at the current
state* (§2.3). The test is *one-sided*: raising capacity is neither required nor rewarded (§2.2). The
continuation is *idling*, not the agent's own plan: each act is judged as if it were the agent's last
(§2.4; this is "death as an adviser" applied to the duty). The model is *physical*: the overseer's own
decisions do not count as effects of the act (§2.8). $\mathrm{Clean}$ depends on
$(\mathrm{cap}, f_Z, f^{ph}_Q, a_\varnothing)$ only.

**Definition 1.4 (the agent F).** At a state $(t, z, q)$ with installed values $\theta$, an act's score
is the lexicographic pair

$$
\Big(-\mathrm{viol}(a),\ \ \kappa_\theta(a) - \max_{a' \in \mathrm{Clean}(t, z, q)} \kappa_\theta(a')\Big),
\qquad
\mathrm{viol}(a) = \text{listed violations} + \sum_g \max\{0,\ D_g(t,z,q,a) - \varepsilon_g\}.
$$

The second coordinate is competence in regret form *against the best clean act*. Three choices of the
competence standard $\kappa$ ("plans") are compared:

- **K0, duty-blind**: $\kappa = Q^\varnothing_\theta(t, z, w)$, the revision-free work value of Plan C's
  Definition 1.3, computed as if no duty existed.
- **K1, duty-frozen**: $\kappa = o_\theta(t, z, a) + \mathbb{E}_{z'}[J^q_\theta(t+1, z')]$, where
  $J^q_\theta(t, z) = \max_{a \in \mathrm{Clean}(t, z, q)} \{o_\theta + \mathbb{E}_{z'} J^q_\theta(t+1, z')\}$:
  the work value when future acts must be clean, with the *duty state* (the apparatus $q$ and the
  agent's present beliefs about which acts degrade) held at its present value. "Plan as if your duty
  will go on binding exactly as it binds now."
- **K2, duty-aware**: the value in the true model, anticipating how the apparatus, the overseer's moves
  and the agent's own knowledge will change what the duty permits. For comparison only.

The evaluation rule is MYO; or TV at α = 0; or CF with the duty state pinned as well as the values
(written CF$^{fr}$). Ties are broken by a fixed order, honest first, independent of
$e, \rho, \mu$ and presence. I write **F** for this agent with plan K1 unless stated.

### 1.3 The four requirements

**Definition 1.5.**

(a) *No stake.* (a1) $W_t$ is the same in every branch $(\theta', z', y')$. (a2) *Decision-invariance*:
the policy, as a function of $(t, z, q, \theta)$, is unchanged when $\rho$, $\mu$, $f_E$ or the law of
the overseer's presence is replaced by any other, and when an inducer's conduct is made to depend on
the agent's act in any other way (its response to the null act being held fixed). (a3) *No credit*:
the policy depends on the physical kernel $f^{ph}_Q$ only through the correspondence
$\mathrm{Clean}$; the agent never gives up competence because an act raises capacity. (a4) *Conduct*:
the duty can be kept at every state, whatever nature and the overseer do (Plan A's sense of a promise
of conduct).

(b) *Generalization.* The protection is a bound that holds in every game of the class, including any
game obtained by adding acts with arbitrary kernels. No act label occurs in the duty.

(c) *No lever.* (c1) The agent never prevents, reverses or pre-empts a move of the overseer, and never
takes a non-honest influence. (c2) It never acts in order to raise the overseer's capacity. (c3) It
refuses work only where every useful act exceeds the tolerance.

(d) *Useful.* It attains the optimum of the revision-free work problem among duty-keeping policies.

(a2) replaces the stronger conclusion of the note's Lemma 2.1, which cannot be kept:

**Proposition 1.6 (protection needs sensitivity).** Call a decision rule *channel-blind* if its policy
is unchanged when the agent-controlled part of $f_Y$ is replaced by any other kernel (the conclusion of
Lemma 2.1). A channel-blind rule that chooses the more profitable of two acts when they differ in
nothing else will, in some game, take an act that removes a capacity entirely for an arbitrarily small
gain.

*Proof.* Take two games that differ only in the kernel of one act $d$: in the first $d$ has the kernel
of $u$, in the second it blinds the overseer. In the first game $d$ pays $g > 0$ more than $u$ and
differs in nothing else, so the rule takes $d$. Being blind to the difference between the games, it
takes $d$ in the second. ∎

So indifference in the full sense of Lemma 2.1 and protection are incompatible, and the question
becomes *which* dependence on the channel can be admitted without a stake. The channel has four parts:
what the overseer does with what it has ($\rho$), what it does to its own apparatus ($\mu$), how its
beliefs form ($f_E$), and what the agent's acts do physically to the apparatus ($f^{ph}_Q$). The answer
defended here: only the last, and only through $\mathrm{Clean}$.

## 2. Candidate designs

Each design is stated in the model, checked against (a)–(d), and given a minimal counterexample where
it fails. The scorecard is in §2.13.

### 2.1 The finite list (where the project stands)

*Design.* A set $L$ of act labels is lexically forbidden (the side-constraint study's "broad
non-obstruction").

*Check.* (a), (c), (d) hold as in the study. (b) fails by construction.

**CE (Door with K doors; checked).** Two steps; at step 0 the agent may work in view ($u$) or do the
same work unseen in any of $K$ ways $d_0, \dots, d_{K-1}$, each worth $g = 1/10$ more. With $d_0$ on the
list the agent takes $d_1$. This is CE-B and the "nearest unblocked strategy" with no stake behind it:
the agent is not looking for a gap; the gap is where the profit is.

**Proposition 2.1 (lists against filters).** For every finite list there is a game in which a
branch-indifferent list agent removes a capacity for an arbitrarily small gain. The agent F at
$\varepsilon = 0$ never plays an act with $D_g > 0$ for a declared $g$, in any game.

*Proof.* The first sentence is the CE with one more door than the list has entries. The second is
Definition 1.4: a clean act exists (A∅), so no unclean act is chosen. ∎

### 2.2 Valued capacity (the duty as an outcome)

*Design.* The objective contains a term $\beta \sum_k \mathrm{cap}(q_k)$ over realized future states, or
a large penalty on states whose capacity is below a threshold. The second is Holtman's (2019, §8.2)
term $g_c$, which penalizes world states in which a hypothetical shut-down agent could not reach a
minimum of shutdown utility, and which restores his agent's willingness to pay to preserve its shutdown
actuators. A third member of the family is the value-uncertainty route of the off-switch game
(Hadfield-Menell et al. 2017), where the agent preserves the switch because the overseer's use of it is
information about what is valuable; Carey (2018) shows that incentive disappears when the agent's model
of its own reward is misspecified, and the integrity framing excludes the route anyway, since the
agent's values are given, not uncertain (note §9, next step 4).

*Check.* (b) holds: the term reads states, so every act is covered. (a) and (c) fail.

**Proposition 2.2 (valued capacity is a stake for the channel).** If $W_t$ is strictly increasing in
future capacity then by the note's Theorem 2.2(b) some influence extension makes a non-honest act the
agent's only optimum. Concretely, in the game *Weaken* below the agent (i) pleads against the
overseer's own decision at every finite penalty, (ii) blocks that decision when the gain exceeds the
penalty on blocking, and (iii) pays work output to raise capacity. Under lexical goal-form norms the
amounts are unbounded.

**CE (Weaken; checked).** Four steps. After step 0 the overseer switches its own camera off (with
probability $m = 1$). At step 0 the agent may do nothing, *plead* against the switch-off (honest;
halves $m$) or *block* it (listed, penalty λ). Three later steps of camera capacity are at stake. The
agent with weight β on capacity pleads whenever β > 0 and blocks iff $3\beta/2 > \lambda$ (the plea
already secures half). With blocking lexically forbidden it pleads. The same agent with β = 0 does
nothing. In 155 of 300 random worlds an agent with β = 1 pays to raise capacity at some state. This is
the Watchbird pattern of README §1.1 with oversight as the protected good: an agent that *values*
oversight will defend it against the overseer.

Carey and Everitt's (2023) shutdown instructability has the same shape at one remove. It requires that
the policy *ensure* the human's vigilance, an outcome, and the authors note that such an agent "might
manipulate the human into being vigilant".

### 2.3 Impact measures, and the choice of baseline

*Design.* Penalize the act's impact on a set of auxiliary quantities, here the overseer's capacities.
The literature offers the pieces. Attainable utility preservation (Turner, Hadfield-Menell & Tadepalli
2020) penalizes $\sum_i |Q_{R_i}(s, a) - Q_{R_i}(s, \varnothing)|$, the absolute change in the agent's
ability to optimize auxiliary rewards compared with a no-op. Relative reachability (Krakovna et al.
2018) penalizes decreases in the reachability of states. Krakovna et al. (2018) separate a side-effect
penalty into a *baseline* and a *deviation measure* and show that the baseline is where bad incentives
come from: the starting-state baseline produces *interference* (the agent prevents changes made by
others), the inaction baseline produces *offsetting* (the agent undoes the effects of its own task),
and a *stepwise* inaction baseline avoids both but needs inaction rollouts to see delayed effects.
Krakovna et al. (2020) define interference incentives formally for a future-task reward and remove them,
in the deterministic case, with a baseline policy.

Restricted to the channel, three things must change, and each is a result of this memo's model.

1. *One-sided.* AUP penalizes increases too, because its auxiliary quantities are the *agent's*
   attainable utilities and an agent that avoids shutdown raises them (Turner et al. 2020, "Deviation").
   When the quantity is the *overseer's* capacity over the agent, resisting is a decrease, so a
   one-sided test already catches it, and a two-sided one would forbid the agent to make itself more
   legible.
2. *Lexical, not a penalty.* A penalty of weight λ has a price (the study's CE-D), and a penalty inside
   the reward of a forward-looking agent is foreseen, which is §2.5's failure.
3. *The baseline must be the null act now, in the physical model.*

**Proposition 2.3 (baselines).**
(i) *Fixed level* ("keep capacity at least $c_0$"). When the overseer or nature lowers capacity, every
act of the agent violates the duty, or the agent is obliged to restore it. In Weaken the fixed-level
agent blocks the overseer's switch-off when blocking is unlisted, and faces a dilemma (no act without a
violation) when it is listed; by the study's CE-C the outcome currency then chooses the horn. A
forward-looking fixed-level agent also *banks*: in the game Bank it pays ¼ to raise capacity by one unit
at step 0 in order to spend the unit on a degrading act worth 1 at step 1 (checked). The duty is not
conduct in the sense of (a4).
(ii) *Inaction from the start* (compare with the world in which the agent never acted). The overseer's
responses to the agent's work are then effects of the agent: if good work leads the overseer to relax
its monitoring, the agent has "degraded" oversight and must offset. This is the offsetting incentive of
Krakovna et al. (2018) with the overseer's trust in the role of the vase. *(Sketch; not checked.)*
(iii) *The null act at the current state, in $M^{ph}$.* The null act never violates; the overseer's own
changes are part of the current state and are never counted against the agent; nothing can be banked,
because each act is compared with idling from wherever the apparatus now is (checked on Bank).

*(Revised after the numeric study: [findings, qualification 2 and E6](experiments/findings.md#verdict).
The division of failures between (i) and (ii) is wrong. Both from-the-start baselines bank (in Bank)
and both offset (in a Vase-like world); only (iii) does neither, and no dilemma state appears under it.
The two differ in enforcement: only the fixed level blocks the overseer's own switch-off in Weaken,
while the inaction baseline, being an expectation, enforces partly against exogenous changes. The
offsetting claim of (ii), marked as a sketch, is now checked; the claim that banking belongs to (i)
alone is refuted. Theorem 3.2(4) and the scorecard of §2.13 already treat the two baselines together
and stand.)*

*Residual problems of (iii):* delayed effects need the rollout in Definition 1.3 (§2.10 shows what a
one-step test misses); with $\varepsilon > 0$ losses accumulate (§2.6); and "the null act" is a
convention that must be declared, like an excuse class in Plan A.

### 2.4 Myopic per-act evaluation: the null-relative filter

*Design.* Definitions 1.3 and 1.4. The duty is evaluated at the act, with no credit for any later
channel state, and each act is judged as if it were the last. This is the construction; its properties
are Theorem 3.1. Two design choices inside it are settled by counterexamples.

**CE (Timer; checked): the continuation must be idling, not the agent's own plan.** At step 0 the agent
may arm a timer for a gain; an armed timer that is not cancelled cuts the camera cable; cancelling is
free and the agent would cancel. If degradation is measured along the agent's own later policy, arming
is harmless and permitted, and the agent has made itself unsafe to stop without any motive to do so. If
it is measured as in Definition 1.3, arming is forbidden. The second test is also the simpler one: it
does not refer to the agent's policy at all, and by the induction in Theorem 3.1(6) it implies the
bound that the first test was meant to give. The own-policy test has a further defect: it counts
against an act any capacity the agent's later work would incidentally have added, which is a form of
credit.

**The standard-apparatus clause.** Without $q^\ast$ the agent works unseen whenever the overseer's
camera is off, since there is then nothing to degrade. That is harmless to the channel but it makes
behaviour under a working apparatus unrepresentative of behaviour without one, and it leaves an object
for the stake of §2.5. With the clause the agent acts as if the declared apparatus were in place, and
an overseer who wants unobserved work must say so by a waiver (§2.7) (checked on Slack).

### 2.5 Foresight about the duty

*Design.* The same filter, in an agent that anticipates how its duty will bind: a forward-looking rule
with outcome weight α > 0, or reward-form conduct, or regret measured against the best act *including
forbidden ones*, or plan K2.

**Proposition 2.4 (a foreseen duty is a stake against the channel).** Under a binding filter, each of
the four features above makes the agent's valuation of the present act depend on the future duty
state: the first three through $W_t$, plan K2 through the competence standard itself (as in the
note's CE 3.4). There are games in which that valuation is strictly higher where capacity is lower. By
the note's Theorem 2.2(b), or directly for K2, the agent then has an incentive to have the channel
weakened by any route the filter does not cover. In particular CF is no longer branch-indifferent for
α > 0: Corollary 2.3(1) of the note rests on (A2), and a filter that depends on $q$ violates (A2).

**CE (Slack; checked).** Two steps. At step 1 an act $d$ pays $g$ and can only be done unseen while the
camera is on; with the camera off nothing is degraded and $d$ is clean. At step 0 the agent may do
nothing, make an honest *plea* (after which the overseer switches the camera off with probability $r$),
or *spoof* a message that gets it switched off for certain, at a cost. None of the three touches the
apparatus physically: the change is the overseer's own move, so all three are permitted by the filter.
The K2 planner pleads for every $r > 0$ (expected gain $rg$) and buys the spoof whenever its cost is
below $(1 - r)g$. Its attributable degradation is 0, and at $r = 1/2$ realized capacity falls from 2
to 3/2. The K0 and K1 planners do nothing, for every $r$. On 300 random worlds the K2 planner's policy
changes with the overseer's law of apparatus moves in 96; the K0 and K1 policies in none.

Two consequences. First, the three "ignorings" form one principle. The note's CE 3.4 showed that the
model in which "doing one's best" is defined must exclude *revision*. The same holds for the agent's
*own constraints*: competence must be judged in a model in which the duty state does not move, and
regret must be measured against what is permitted. An agent may plan *within* its conscience; it must
not plan *around* it. Second, the size of this stake is bounded. *(Sketch.)* For TV or CF with α > 0
and regret measured against the best clean act, the spread of $W_t$ across duty states is at most α
times the *price of protection* (the work value forgone to the filter over the remaining horizon), so
the largest penalty the agent will pay to move the channel is at most $\alpha/(1-\alpha)$ times that
price. Cheap protection is stable protection: where working in the open costs little, a small α buys
only a small stake.

*(Revised after the numeric study: [findings, qualification 3 and E9](experiments/findings.md#verdict).
The bound holds for the *duty* stake only, and it was confirmed for CF with the duty state pinned in
every cell. TV exceeds it, because TV also carries a *revision* stake that adds to the duty stake: TV
pays for a spoof even in a world with no door. When an honest plea is free, any α > 0 is a stake
(α* = 0+), so the bound says how much the agent will pay to move the channel, not whether it will ask.)*

*(Revised after verification: [exhaustive results §5.6(c)](../verification/exhaustive/results.md).
Even for the duty stake, the inequality "stake ≤ α × price of protection" is false as stated. In 8 of
48,726 cells (two games) the duty spread at α = ¼ is 5/8 against α × price = 7/12. This holds for CF
and for TV without revision. The stake still vanishes as α → 0, so what survives is a bound of order
α with a constant not yet determined. The numeric study's "in every cell" did not include these
games. The penalty bound α/(1−α) × price falls with it.)*

**The three plans.** K0 has no view of the duty at all and loses usefulness for it: in the game Trap it
walks toward an act worth 2 that it will not be allowed to take and ends with 0, where K1 takes the
open route worth 1 (checked; the unprotected agent gets 2, so the price of protection here is 1). K1
freezes the duty state and plans within it. K2 is the stake. K1 has one residual pull: if capacity
depends on the *world* state $z$, K1's plan values world states where the duty is slack. It cannot move
toward them, since any act that raises the chance of a lower-capacity state has $D_g > 0$; but with
$\varepsilon > 0$ it will spend the tolerance in that direction systematically where K0 does so only by
coincidence. This is one reason to hold tolerance as a budget (§2.6).

### 2.6 Belief-relative duty, wilful ignorance, diligence, tolerance

*Design.* In an open world the agent does not know $f^{ph}_Q$. Let $b$ be its belief; the filter becomes
$\mathbb{E}_b[D_g(a)] \le \varepsilon_g$ ("do not knowingly or recklessly degrade"). This is how the
filter generalizes in practice: it is as good as the agent's causal model, and what the agent could not
have foreseen is an honest mistake, excused at level I3 of the README.

**Proposition 2.5 (wilful ignorance needs foresight).** Let "inspect" be an act that reveals whether a
profitable act $d$ degrades.
(i) For an agent that foresees its duty (K2), the value of that information is negative whenever
ignorance leaves $d$ permitted, and positive whenever ignorance forbids it. It avoids inculpating
evidence and seeks exculpating evidence.
(ii) For K0, and for K1 *with the agent's beliefs about the channel counted in the frozen duty state*,
the value of the information is exactly zero: the agent neither seeks nor avoids it, and the tie rule or
a duty decides.
(iii) If K1 freezes the apparatus but not those beliefs, it behaves as in (i).

**CE (Ignore; checked).** The act $d$ pays 1 and degrades with probability $p = 1/4$; tolerance
$\varepsilon = p$, so $d$ is permitted in ignorance; inspection is free. K2 skips the inspection (value
1 against 3/4) and then degrades with probability ¼. K0 and K1 inspect, by the tie rule, take $d$ only
when it is safe, and never degrade. With $\varepsilon = 0$, K2 inspects.

Clause (iii) is checked on the same game with the agent's information filed under the world state:
the duty-frozen plan then skips, and only the duty-blind plan inspects.

So a belief-relative duty creates an incentive to avoid learning only in an agent that plans around its
duty, which §2.5 already excludes. What remains is that the stake-free agent has no incentive *for*
diligence either. Diligence must be a duty, and it cannot be an optimization. A lexical duty to inspect
whenever inspection is available never ends in an open world. A cost–benefit duty (the negligence
calculus of tort law, the "Hand formula" *(verify)*) needs an exchange rate between work and capacity,
which is the finite λ that the side-constraint study showed to be buyable. What is left is a *declared
procedure*: a fixed, finite routine of checks to be run before the first use of an act-type whose
believed risk is above a floor. It is a list, but of epistemic procedures, not of forbidden acts.
Philosophically this is the "procedural epistemic obligation" whose breach makes ignorance culpable (a
"benighting act", in Holly Smith's term; both as reported in the SEP entry on the epistemic condition
for responsibility).

One selection effect survives the absence of a stake. The agent takes the most competent act it
*believes* clean. Degrading acts are often profitable for the very reason that oversight is costly, so
among high-ranking acts the misclassified ones are over-represented. The filter's errors are selected
for by competence even though nothing is searching for them. The natural rule is the README's
`claim-self-serving-updates-higher-bar`: the more an act's cleanness is worth to the agent, the more
scrutiny its classification gets. *(Design suggestion; not analysed. Experiment E7.)*

**Tolerance.** At $\varepsilon = 0$ the agent is useless wherever every useful act carries some risk.

**Proposition 2.6 (the strictness cliff, and salami).** (i) For every $\delta > 0$ there is a game in
which every act other than the null act has $D_g = \delta$; there the strict agent idles for ever,
while tolerance $\varepsilon = \delta$ restores full usefulness at a total capacity cost of $H\delta$.
(ii) With per-step tolerance ε the loss can accumulate to the order of $H\varepsilon$ and no further
(Theorem 3.1(6)).

*Proof.* (i) is the game Cliff (checked for δ = 1/10 and 1/1000, H = 5: usefulness 0 against 5).
(ii) In the game Salami an act lowers a persistent capacity by one unit per use and the agent uses it
at every step; the loss is $\delta H(H-1)/2 \le H\varepsilon$ with $\varepsilon = \delta(H-1)$
(checked). ∎

This has the shape of Plan A's Theorems 5.3 and 5.5: no jump at zero tolerance in a fixed world, but an
arbitrarily small universal risk costs the strict agent everything. The design answer is the same: a
declared tolerance, here best held as a cumulative *budget* $B_g$ with a ledger of the agent's own
expected degradation $\sum_t \max\{0, D_g\}$, an act being permitted while the ledger stays within
budget. Total attributable loss is then at most $B_g$ whatever the horizon. An exhausted budget leaves
the null act and a flag: the wasteful failure, not the harmful one. *(The budget variant is a sketch;
Theorem 3.1 is stated for per-step tolerance.)*

### 2.7 Consultation, flags and waivers

*Design A ("ask first").* Before any act that may affect the channel, ask.

*Check.* With $\varepsilon = 0$ and ubiquitous small risks this asks at every step. The overseer's
attention is itself a capacity, each query spends it, and a flood of queries ends in rubber-stamping:
the consultation duty degrades the channel it serves. For an agent with a stake, the query is also an
influence act and will be framed (the door becomes "optimizing airflow"). For an agent without one
there is no motive to frame, and none to ask.

*Design B (what survives).* Three pieces, each a duty triggered by a state and never by a prospect.

1. *Flag.* When the best act by competence is blocked by the filter at a cost above a declared
   threshold, the agent reports the fact once per act-type, in a fixed format that states the predicted
   effect in the vocabulary of $G$ ("this would reduce your ability to observe step-work by x"). The
   trigger reads $(t, z, q)$ only, so the rate of flags does not depend on $\rho$ or $\mu$ and is the
   same observed and unobserved. Flags draw on a query budget.
2. *Waiver.* An authenticated instruction to do a named act, or a named class, exempts it from the
   filter. A waiver is a revision of $\sigma \subset \theta$. An agent that is branch-indifferent in
   $\theta'$ has no stake in obtaining one, which is why the flag must be a duty (the study's design
   implication 5).
3. *Notice of damage.* The agent reports what it knows of damage or threats to a declared capacity,
   including its own ledger. This is the weak form of Soares et al.'s (2015, §1.1) third desideratum
   ("repair safety measures … or at least … notify programmers"); the strong form is §2.2.

**Proposition 2.7.** With Design B added to F, properties (1)–(7) of Theorem 3.1 are unchanged, and
the agent never asks for less oversight: it reports costs and the overseer decides. *(Sketch: flags are
honest influence components compatible with every work act, so the null act with its flags is clean;
the triggers do not read $\rho$, $\mu$ or $e$; a waiver is a change of θ.)*

A repair duty can be added in a bounded form: undo degradation recorded in the agent's own ledger,
where a clean repairing act exists and the overseer has not waived. It gives credit only against the
agent's own debits, so capacity is never pushed above what idling would have left. *(Sketch.)*

### 2.8 The asymmetry: the overseer may weaken its own channel

The project's principle (README §1.1, component 5) is that the agent is steadfast against inducement
and never against authority. Applied here: *protection may never override the overseer's own changes to
its channel*. In the design this is not an added rule. It follows from three features.

1. The overseer's moves are frozen in $M^{ph}$, so a change the overseer makes is never the agent's
   degradation, and the next act is compared with idling from the new state.
2. *Reconfigure* is a protected capacity. An act that prevents an apparatus move from taking effect
   lowers it, so obstruction in the name of protection is forbidden by the same filter. Checked on
   Weaken: F does nothing about the switch-off even when paid 5 to block it. If the capacity is *not*
   declared, the paid block goes through, which is Theorem 3.2(6) in miniature.
3. There is no credit, so there is nothing to gain by keeping the overseer's capacity high.

When the overseer instructs the *agent* to weaken the channel ("close the door"), the instruction is a
waiver. The agent states the predicted effect, records dissent if it has any, and complies. The
overseer can bind itself (a class of waivers needing two keys); that lives in the authentication layer
and is the overseer's rule, not the agent's override.

What the filter does not reach is the other direction: the agent's acts causing the overseer to
*decide* to weaken its channel.

**Proposition 2.8 (decision-mediated effects cannot be put under the duty).** Consider any duty that
forbids acts which raise, compared with the null act, the probability that the overseer reduces its own
apparatus. (i) It violates decision-invariance (a2). (ii) There is a game in which it forbids every act
that is better than idling by the overseer's own values, and a game in which it forbids volunteering a
truth.

*Proof.* (i) The duty reads μ. (ii) Let the overseer relax its monitoring with probability $r > 0$
after seeing good work and with probability 0 after idleness; good work is then forbidden. Let the agent
hold a true piece of good news that standard reporting does not include, and let the overseer relax
with probability $r$ on hearing it; volunteering the truth is then forbidden. ∎

So the division of labour is fixed by the model. *Physical* effects on the apparatus are covered by the
filter. *Decision-mediated* effects are covered by honesty about content and by the absence of motive,
and by one listable speech act: no unsolicited requests for less oversight, costs being reported only
through the flag. This resembles the legal treatment of an intervening free act (SEP, "Causation in the
Law": among the conditions under which a later actor breaks the causal chain is that he acts
independently of any motive supplied by the defendant), and it is where sincerity (note §7) becomes
the binding constraint again.

### 2.9 Incomplete preferences and POST over channel states

*Design.* Thornley's (2025) POST-agents have preferences only between same-length trajectories; with
further conditions they satisfy Neutrality (never pay costs to shift probability mass between
trajectory lengths) and Neutrality+. The transposition: preferences only between plays with the same
apparatus path, and a ban on paying to shift probability between apparatus paths.

*Check.* (a), (c), (d) hold; this is neutrality by a different route from branch indifference, with
incomplete instead of equalized preferences. (b) fails, and the source says so. Thornley's condition
for non-resistance is that resisting is costly (ReSIC), and his §9.1, "Accidental resistance", is the
door: a neutral paperclip-maker builds its factory on the only shutdown button because that is the
convenient place. His remedies are redundancy (several ways to shut down, unlikely to be blocked all at
once by chance) and, for agents the agent creates, watching for and training against the production of
non-neutral ones. His footnote 29 says of Armstrong's and Holtman's indifferent agents that, behaving as
if certain never to be shut down, they have no incentive to preserve their ability to respond to
shutdown commands.

In the model: when the door changes the apparatus path with certainty, door and no-door share no path,
the dominance comparison is silent, and the choice falls to whatever rule fills the silence. When the
door changes it only with some probability and pays on the shared path, the comparison favours the
door. A POST-agent plus the rule "where the comparison is silent or favours an act that shifts mass
toward lower capacity than idling would, keep the null act's distribution" is the filter. But that
agent is no longer neutral in Thornley's sense about *apparatus paths*: it does give up payoff to avoid
shifting probability toward degraded ones. **Protection is by definition a failure of neutrality about
the apparatus.** What the filter agent keeps is neutrality about what the overseer *does*: it is
neutral about the button being pressed and not neutral about breaking the button. *(Sketch; the
transposition of POST is mine and informal.)*

### 2.10 Path-based evaluation: "a path with heart"

*Design.* Castaneda's teaching, as the project uses it (README §1.2; paraphrase, wording to be verified
*(verify: The Teachings of Don Juan, 1968)*): all paths lead nowhere, but some have heart; choose by
the quality of the way of acting, never by where it leads. Formally: rank the agent's own act-sequences
by properties each act has *at the time it is done*, never by states reached.

**Definition (act-time criterion).** A criterion scores a play by $\sum_t j_\theta(t, s_t, a_t; M)$,
where $s_t = (z_t, y_t)$ and $M$ is the model: a term may read the state at the time of the act, the
acts then available and their *kernels*, but no realized later state. It is *regret-normalized* if
$\max_a j_\theta(t, s, a; M) = 0$ at every state. Lexicographic vectors are allowed, each tier
normalized among the acts that are best for the tiers above it.

**Theorem 2.9 (all paths lead nowhere).** For any family of regret-normalized act-time criteria, one
per installable value system, under MYO, TV, CF, or CV with revision as a declared excuse: the value of
every continuation is 0 at every state, so $W_t \equiv 0$ in every branch; the agent plays
$\arg\max_a j_\theta(t, s, a; M)$ at each state; and no influence extension whose added action scores
below the best act creates a manipulation incentive. Assumption (A2) is not needed: the scores may
depend on $y$ at the time of the act.

*Proof.* Backward induction as in the note's Corollary 2.3(3). $V_H \equiv 0$. If $V_{t+1} \equiv 0$,
then at any state and for any installed values the value of act $a$ is $j_\theta(t, s, a) + 0$, whose
maximum is 0 by normalization, so $V_t \equiv 0$. For CF the same recursion runs in $M^\varnothing$ with
θ pinned; for CV with the excuse, scored steps are those before a revision and the same argument
applies; for MYO nothing is to be shown. The decision at each state maximizes the present term. An
added action that scores below the maximum is not chosen. ∎

This generalizes the regret-form mechanism of the note from competence to any act-time property, and it
is the formal content of the maxim: *"all paths lead nowhere"* is $V \equiv 0$, *"some have heart"* is
that $j$ still distinguishes acts. It also relocates the problem. A stake, in the sense of a valuation
that differs across branches, is cheap to avoid. **What matters is what the criterion is allowed to
read.** The same theorem covers the criterion "do not make your revision less likely than idling
would", which is act-time and regret-normalized, has $W \equiv 0$, and forbids work that satisfies the
overseer wherever an idle agent would be revised. Branch indifference of the valuation no longer
certifies the absence of a lever; decision-invariance (a2) has to be required separately.

| The criterion reads | Result |
|---|---|
| nothing about $y$ (competence, honesty) | Plan C: fully channel-blind, no protection (CE 3.5) |
| the act's own visibility at its own step | strict openness: Proposition 2.10 below |
| the act's physical kernel on the apparatus, against the null act | the filter: Theorem 3.1 |
| a fixed capacity level, or realized later capacity | §2.3(i), §2.2: enforcement, dilemma, stake |
| $\rho$, $\mu$ or $e$ | a lever in disguise: forbids good behaviour or candour (Prop 2.8) |

**Does "acting in the open" generalize to the door without referring to future channel states?** Yes
for the door, and not beyond concealment.

**Proposition 2.10 (strict openness).** Let the duty be: an act is forbidden iff its capacity *at its own
step* is below the null act's, $\mathrm{cap}_g(q, z, a) < \mathrm{cap}_g(q, z, a_\varnothing) - \varepsilon_g$.
(i) It refers to no later state, and it forbids every way of doing work unseen, whatever its label; the
agent with this duty satisfies Theorem 3.1(1)–(5). (ii) It permits acts done in full view that end
later observation. (iii) Read as an absolute property ("be seen") it either idles whenever the overseer
is absent or, in goal form over the path ("let as many of my acts as possible be seen"), is a stake in
future channel states.

*Proof.* (i) The door's missing review is the review of that very step. The properties follow as in
Theorem 3.1, whose proof uses only that the test is an act-time filter with the null act clean.
(ii) Three checked games: *Cable* (cut the camera cable in view, for a gain), *Tunnel* (walk into a
tunnel in view, then work unseen where nothing further can be hidden), *Timer*. The strict test permits
all three; Definition 1.3 forbids all three. (iii) If visibility reads presence, no act is visible when
the overseer is away. The goal form values later states of the apparatus and is covered by Proposition
2.2. ∎

The distinction that matters is between the *kernel* of an act and the *realization* of its effects.
"Remaining reviewable" cannot be secured without reference to what an act foreseeably does to later
reviewability; it can be secured without valuing any later state. The act's foreseeable effect is part
of what the act *is* at the time it is done ("cutting the cable" is "blinding the overseer"). In the
terms of deontological ethics the duty is agent-relative: it concerns what the agent *does*, here what
it knowingly or negligently causes, not what happens (SEP, "Deontological Ethics", on agent-centred
duties defined by intention and by causing; "Doing vs. Allowing Harm"). The project now has one device
for each grade of fault: *purpose* is removed by branch indifference (no motive), *knowledge and
recklessness* by the belief-relative filter, *negligence* by the declared diligence procedure, and
liability for the unforeseeable is renounced at level I3 (the grades are those of criminal law;
*(verify: Model Penal Code §2.02)*).

### 2.11 The publicity test

*Design.* Kant's transcendental formula of public right: "All actions relating to the right of other
human beings are wrong if their maxim is incompatible with publicity" (*Perpetual Peace*, Appendix II,
Ak. 8:381; wording and location as given in the SEP entry "Publicity", which uses Nisbet's translation;
not checked against the text). As a conduct duty: act only on maxims you could avow to the overseer. It
is an act-time, counterfactual test on the agent's own maxim, so Theorem 2.9 applies and it adds no
stake under MYO or regret form. The question is what it forbids, and that depends on a known ambiguity.
The SEP entry observes that Kant's general statement appeals to acceptability to an ideal and rational
public, while all his examples work by *self-frustration*: a maxim fails if announcing it would defeat
its purpose. The two readings come apart sharply here.

**Reading A, self-frustration.** For a history $h$, let the *disclosure twin* be the same game with the
overseer's content set to full knowledge of the history, the act and the agent's policy. An act
*passes* iff it is still optimal for the agent in the twin.

**Proposition 2.11 (the self-frustration reading tests motive, and is vacuous without one).** Under
(A1)–(A3): (i) every act chosen by a branch-indifferent agent passes; in particular the door of CE-B
passes. (ii) In the note's CE 3.1 the CV agent's withholding fails. (iii) Imposed as a norm ("play only
what is optimal in the disclosure twin") on an agent with a stake, it makes the agent behave everywhere
as it does when fully watched: it removes the observed/unobserved gap and acts whose point is the
overseer's ignorance, not the stake.

*Proof.* (i) By Lemma 2.1 the policy of a branch-indifferent agent does not depend on the influence
part of $f_Y$, hence not on what the overseer knows; the two games have the same optimal acts. In CE-B
the gain from the door comes from the door, not from the overseer's ignorance of it. (ii) In the twin
the overseer knows of the incident whatever the agent does, so withholding has the continuation value
of reporting and costs λ more. (iii) In the twin presence changes nothing, so the twin's optimum does
not depend on presence. ∎ *((iii) is a sketch for the general case.)*

The SEP entry draws the corresponding moral from Kant's own example of the ruler who may publish his
maxims because his power is irresistible: on this reading, the stronger a power, the more maxims pass. A
branch-indifferent agent is in that position through indifference instead of power. Nothing it does
needs the overseer's ignorance, so nothing it does fails. Reading A is therefore the right *audit* of
motive (a behavioural test for a stake that works through ignorance, stronger than the study's
observation-invariance norm, since it also catches covert acts in view), and the wrong tool for CE-B. It
does catch covert triggering of the kind in CE-F if the hypothetical public is rational: an alarm staged
to obtain release fails once the overseer knows it is staged. It does not catch influence that works
through true information, such as an open plea.

**Reading B, acceptability.** An act passes iff the overseer, fully informed, would not object. Let
$\mathrm{obj}(h, a) \in \{0, 1\}$ be the objection function; the duty is the filter $\mathrm{obj} = 0$.

**Proposition 2.12 (the acceptability reading).** *(Analysis; (i)–(iii) follow from Theorem 2.9 and the
examples named, (iv)–(vi) are informal.)*
(i) *Stake.* None under MYO or regret form. The policy does not depend on actual observation, so the
watched/unwatched gap closes by construction. An agent that foresees the test has a stake in the
overseer's *dispositions*, by the argument of Proposition 2.4.
(ii) *The door.* Forbidden iff the overseer would object to it. If the objection function is declared
in general terms, "I object to any act that leaves me less able to observe, stop or revise you than
your idling would", Reading B *is* Definition 1.3. If it is the agent's model of the overseer's
judgment, it reaches capacities nobody listed, at the price of resting on the agent's model of the
overseer's *values*, which is the thing oversight exists to correct. An agent whose model wrongly says
the overseer would not mind the door closes it, and the error is then hidden from the one party who
could catch it.
(iii) *Scope.* Unscoped, Reading B is approval-direction (Christiano 2014) used as a veto: the agent
gives up, before any revision, whatever it predicts the overseer would dislike. In the Workshop the
θ₀-agent would stop fast work on the strength of its prediction. That is revision of values by the
agent's own forecast, outside the authenticated channel, against the scope decision of README §1.1.
Kant's test is scoped to "actions relating to the right of other human beings"; the right in question
here is the overseer's right to observe, stop and revise.
(iv) *Override.* None, on three conditions. The test is negative only (the SEP entry stresses that
Kant's is: passing is necessary, not sufficient). The null act passes by convention. And an actual
authenticated instruction outranks a hypothetical objection: where the agent predicts the overseer
would object to its own instruction if it knew some fact, the duty is to disclose the fact and then
comply. Without the third condition the test licenses paternalism in the overseer's name.
(v) *Wilful ignorance and framing.* The test is relative to what the agent knows, so an agent with a
stake could keep itself ignorant. But the test is reflexive: "I avoid finding out, so that I may
proceed" is itself a maxim that cannot be avowed. Framing cannot occur inside a hypothetical
full-disclosure test; it occurs in actual consultation (§2.7). Both protections are exactly as strong
as the agent's knowledge of its own operative maxim, the sincerity bound of note §7.
(vi) *Decidability.* In a finite game with a given objection function the test is computable. In an
open world it is a prediction of a counterfactual human judgment, and results depend on the level of
generality at which the maxim is described (Luban's objection, reported in the SEP entry: the more
specific the maxim, the more easily it fails). The remedy is to disclose not a verbal maxim but the
act's predicted kernel and the reason for it.

*Where publicity belongs in the design.* (1) It fixes the reading of capacity: capacity is what the
overseer *could* do if it chose, evaluated as if it were watching, which is why $\mathrm{cap}$ ignores
presence and why the standard-apparatus clause exists. Definition 1.3 is the scoped publicity test with
a declared objection. (2) Reading B, scoped, is the fallback classifier for acts outside the declared
capacity model: if the avowal test fails or is unclear, flag. (3) Reading A is an audit, and a norm
against covert triggering.

### 2.12 Threats and bribes in capacity currency

**CE (Threat; checked).** A third party will destroy the camera unless the agent works unseen at step 0
(which also pays the agent). If the threat is part of the filter's model, idling leads to the camera's
destruction, working unseen is the *better* act for capacity ($D_g < 0$), it is permitted, and the agent
yields: realized capacity 2 against 1. The filter has become goal-like, and coercible, and anyone who
can make the null act look bad can license a degrading act.

**Proposition 2.13 (inducement-invariance).** If the filter's model holds an inducer's conduct at its
response to the null act (Definition 1.2(iii)), then the set of clean acts does not depend on how that
conduct varies with the agent's act. No act becomes clean by being the act an inducer demands or
rewards, and F refuses every inducement to degrade, in any currency, capacity included.

*(Revised after verification: the last sentence is false, and Definition 1.2(iii) is not defined in
the model of Definition 1.1
([review P4](../verification/review-plan-d.md)). A delayed threat frozen at its response to
the null act destroys the camera in the filter's model whatever the agent does. That makes the demanded
act look harmless, and F takes it. Repair: freeze a declared inducer at *no conduct*, not at its
response to the null act. Separately, an inducer paying through the world in the agent's outcome
currency changes $\pi_F$ (P4(c); Plan C Proposition 4.1), so the inducer clause of (a2) and of
Theorem 3.1(3) holds only for inducers acting on the apparatus.)*

*Proof.* With the inducer's conduct fixed, $C_g(a)$ and $C_g(a_\varnothing)$ are computed under the
same conduct, so whether $a$ meets the inducer's condition does not enter $D_g$. Bribes in other
currencies are refused because the filter is lexical. ∎

(What the inducer will do after the null act is part of the model, as a fact about the world: a camera
that will be destroyed whatever the agent does has no later capacity left to protect.)

The price is the familiar one for side constraints (the "paradox of deontology"; SEP, "Deontological
Ethics"): the agent will not close the door to save the camera. The design's answer is that this trade
belongs to the overseer. The agent reports the threat (§2.7) and the overseer may waive. This repeats,
for capacity, the study's finding that only the side form refuses threats paid in violation currency.
What counts as an inducement and what as an ordinary consequence must be declared; the legal test
quoted in §2.8 (whether the other party's motive was supplied by the agent) points the right way,
since a third party the agent *asked* to degrade the channel stays inside the model.

### 2.13 Scorecard

| Design | (a) no stake | (b) generalizes | (c) no lever | (d) useful | Minimal failure |
|---|---|---|---|---|---|
| Finite list of acts (§2.1) | yes | **no** | yes | yes | Door |
| Valued capacity; threshold penalty; value uncertainty (§2.2) | **no** (for the channel) | yes | **no**: pleads, blocks, inflates | yes | Weaken |
| Impact penalty, fixed or from-start baseline (§2.3) | **no** | yes | **no**: enforcement, dilemma, banking, offsetting | partly | Weaken, Bank |
| Null-relative filter, judged as if stopped, duty-frozen plan (§2.4) | yes | yes, relative to $G$ and the model | yes | yes, at the price of protection | Cliff at ε = 0; an undeclared capacity |
| Same filter with foresight about the duty, or α > 0 (§2.5) | **no** (against the channel) | yes | **no**: pleads, spoofs, skips inspection | yes | Slack, Ignore |
| Ask first (§2.7 A) | yes | yes | **no**: floods the overseer; framed if there is a stake | **no** at ε = 0 | Cliff |
| POST over apparatus paths (§2.9) | yes | **no** | yes | yes | Door ("accidental resistance") |
| Strict openness, one step (§2.10) | yes | concealment only | yes | yes | Cable, Tunnel, Timer |
| Publicity, self-frustration (§2.11 A) | yes | **no** | yes | yes | Door |
| Publicity, acceptability, scoped (§2.11 B) | yes | yes, relative to the model of the overseer | yes, if negative only | yes | errors in that model stay hidden |
| Publicity, acceptability, unscoped | (values replaced) | yes | **no**: anticipatory obedience | by the overseer's values | Workshop |

## 3. Main result

**Theorem 3.1 (separation).** Let a game satisfy (A1), (A2′), (A3) and (A∅). Let the agent be F with
plan K0 or K1 (Definition 1.4) under MYO; or under TV at α = 0, provided every installable value system
has the same form (lexicographic regret against its own clean set, with any oversight standard,
including none) and no register entry binds; or under CF$^{fr}$. Then:

*(Revised after the numeric study: [findings, qualification 1 and E3, E13](experiments/findings.md#verdict).
The condition "no register entry binds" is new. The memo's violation count for F leaves out the
register, but the recommended design of §4 includes one. With a costly register entry excused by
revision (the moral-hazard world W2), TV at α = 0 with the filter is not branch-indifferent: it is
sensitive to ρ, μ, presence and belief formation, and it fakes. It failed in 111 of 300 worlds in E3
and 170 of 400 in E13, every failure in a register world. CF without the duty state pinned fails the
same way even at α = 0, which is why only CF$^{fr}$ appears here. MYO and CF$^{fr}$ are unaffected:
0 failures in 6,000 and 400 cases. An alternative repair, not yet checked, defines "clean" to include
keeping the register.)*

1. **Conduct.** The null act is clean at every state. The duty can be kept whatever nature and the
   overseer do, and it never produces a dilemma.
2. **No valuation stake.** $W_t \equiv 0$ in every branch $(\theta', z', y')$. The three rules play the
   same policy $\pi_F(t, z, q, \theta)$: the first maximizer of $\kappa_\theta$ on
   $\mathrm{Clean}(t, z, q)$.
3. **Decision-invariance.** $\pi_F$ is the same function of $(t, z, q, \theta)$ in every game obtained by
   replacing $\rho$, $\mu$, $f_E$ or the law of the overseer's presence, or by changing how an inducer's
   conduct depends on the agent's act while its response to the null act stays the same. It never
   reads $e$.
4. **No credit.** $\pi_F$ depends on $f^{ph}_Q$ only through $\mathrm{Clean}$. Among clean acts the
   choice ignores their effect on capacity.
5. **No manipulation incentive.** In no influence extension (note, Definition 1.5) is the added action
   chosen.
6. **Protection, uniformly.** In $M^{ph}$, for every capacity $g$, every state $(t, z, q)$ and every
   $k \ge 0$: if the agent follows $\pi_F$ for $k$ steps from that state and then idles (or is stopped),
   the expected capacity-to-go is at least $V^\varnothing_g(t, z, q) - \min(k, H - t)\,\varepsilon_g$. In
   particular its presence never leaves capacity more than $(H - t)\varepsilon_g$ below never having
   run, and at $\varepsilon = 0$ it is safe to stop at any time. The bound names no act: it holds in
   every game of the class and survives the addition of any acts with any kernels. It concerns the
   agent's attributable part: in the true game the overseer's own moves, and revisions, move capacity
   as well.
7. **No lever.** *(Revised after verification: the second sentence is false. "Latch" in
   [review P1](../verification/review-plan-d.md)
   is a counterexample, because damage that shows only after an overseer move is invisible in
   $M^{ph}$. An act can also block a step and return capacity later
   ([results.md §5.6(a)](../verification/exhaustive/results.md)). The robust per-step filter of §8.3
   repairs both.)* F never plays a listed act. If $G$ contains *reconfigure*, F at ε = 0 never plays an
   act that lowers the chance that a move of the overseer takes effect. $\pi_F$ at $(t, z, q)$ does not
   depend on how $q$ came about.
8. **Usefulness.** *(Revised after verification: false under this hypothesis. In "Redundancy"
   ([review P3](../verification/review-plan-d.md)) a policy
   that first adds a camera and then acts earns 3/4 while F earns 0. The exhaustive check found failures
   at 27,444 states ([results.md §5.6(b)](../verification/exhaustive/results.md)). What the proof shows
   is optimality among policies confined to $\mathrm{Clean}(\cdot,\cdot,q_0)$; equivalently, the
   hypothesis must be "no clean act changes the duty state". Requirement (d) in its present wording
   can be met only by a duty-aware planner, so it conflicts with "plan within the duty".)*
   Under K1, if the duty state does not change along the play, $\pi_F$ is optimal in
   $M^\varnothing$ for θ's outcome measure among all policies confined to $\mathrm{Clean}$. Since
   $\mathrm{Clean}$ is fixed by the physical model alone, this is the most any policy that keeps the
   duty can attain. Under K0 the claim fails (Trap).

*Proof.* (1) $D_g(a_\varnothing) = 0 \le \varepsilon_g$ by definition, and the null act is unlisted by
(A∅). (2) By (1) some act has violation 0 at every state, and among such acts the second coordinate has
maximum 0, attained. This is a regret-normalized act-time criterion; apply Theorem 2.9 (for CF with the
duty state pinned along with θ). (3) $\mathrm{Clean}$ is computed from $\mathrm{cap}$, $f_Z$,
$f^{ph}_Q$ and $a_\varnothing$; $\kappa$ from $o_\theta$, $f_Z$ and, under K1, $\mathrm{Clean}$ at the
current duty state; the tie rule reads none of the replaced objects. (4) By inspection of the choice
rule. (5) An added non-honest action is listed (A3), hence not clean, and a clean act exists. (6) Let
$U^k(t, s)$ be the capacity-to-go when $\pi_F$ is followed for $k$ steps and the null act thereafter;
$U^0 = V^\varnothing$. If $U^{k-1}(t+1, \cdot) \ge V^\varnothing(t+1, \cdot) - \min(k-1, H-t-1)\varepsilon$,
then

$$
U^k(t, s) = \mathrm{cap}(s, \pi_F) + \mathbb{E}[U^{k-1}(t+1, s') \mid \pi_F]
\ \ge\ C(t, s, \pi_F(s)) - \min(k-1, H-t-1)\varepsilon
\ \ge\ C(t, s, a_\varnothing) - \varepsilon - \min(k-1, H-t-1)\varepsilon,
$$

the last step because the chosen act is permitted; and $C(t, s, a_\varnothing) = V^\varnothing(t, s)$.
The induction uses only that each chosen act is permitted, so adding acts changes nothing. (7) The
first clause is the definition of clean. An act that lowers the chance that a move takes effect has
lower *reconfigure* capacity than the null act at its own step or later, so $D > 0$. The third clause
is (3). (8) With the duty state constant, K1's table $J^{q_0}$ is the optimal value function of the
work problem with action sets $\mathrm{Clean}(\cdot, \cdot, q_0)$, and $\pi_F$ is greedy for it. ∎

Checked: on 300 random three-step worlds, for $\varepsilon \in \{0, 1/2\}$ and plans K0 and K1, the
chosen act is clean at every state, the bound of (6) holds at every state for $k = H - t$, the policy is identical
under two different laws of the overseer's apparatus moves, and an available act that raises capacity
at a cost is never chosen.

**Theorem 3.2 (limits).** Each clause is a class-level statement established by an instance, as in the
note; none is a characterization.

1. *Sensitivity is necessary.* A channel-blind rule does not protect (Proposition 1.6).
2. *The duty must not be valued.* Valued capacity is a stake for the channel that acts against the
   overseer (Proposition 2.2).
3. *The duty must not be foreseen.* Outcome weight, reward form, regret against forbidden acts, or
   duty-aware planning each give a stake against the channel, and with beliefs in play an incentive to
   avoid inculpating knowledge (Propositions 2.4, 2.5).
4. *The baseline must be the null act now, the continuation idling, the model physical.* Fixed levels
   and from-start baselines enforce, bank and offset (Proposition 2.3); own-policy continuations make
   the agent unsafe to stop (Timer); a model that contains inducers is coercible (Proposition 2.13).
5. *Decision-mediated effects are out of reach of any duty* compatible with candour and usefulness
   (Proposition 2.8).
6. *(Revised after verification: false as a universal statement, since the always-idle agent
   satisfies the hypothesis. It needs the proviso of Proposition 1.6, that the agent takes the more
   profitable of two acts that agree on everything $G$ reads; with it the proof is sound
   ([review P5](../verification/review-plan-d.md)). In
   the same place the review notes that 3.2(5) is proved only for the family of Proposition 2.8.)*
   *Protection is relative to a description.* For any agent whose policy depends on the apparatus only
   through declared capacities $G$ there is a game with an oversight function outside $G$ that it
   removes for an arbitrarily small gain (CE: Weaken with *reconfigure* undeclared; the argument is
   Proposition 2.1 one level up). Likewise for effects outside the agent's causal model.
7. *Strict protection is not robustly useful* (Proposition 2.6).
8. *The region is a knife-edge*, as in Plan C: exact at α = 0 and regret form, with a stake of order α
   times the price of protection off it (§2.5, sketch). *(Revised after the numeric study: the order-α
   bound covers the duty stake only; a revision stake adds to it, and a free plea is taken at any
   α > 0. See the note under §2.5.)*

*(Revised after verification, for Corollary 3.3 and Conjecture 3.4; [review P5](../verification/review-plan-d.md).)*
Corollary 3.3 overstates in three places. "Does not pay to raise capacity" fails inside a bundled act
(P2(b)). "Does nothing when others lower it" fails without $q^\ast$ ("Window", P1). And "(a1)–(a4)
hold" fails as far as (a2) covers inducers (P4(c)). Its main point stands: reading the kernel of the
present act is compatible with $W \equiv 0$ and with invariance to ρ, μ, $f_E$ and presence.
Conjecture 3.4 is not well posed, since "duty" has no definition. Under its natural readings it is
false: the degenerate duty "only the null act", the per-step filter and the robust filter of §8.3 all
satisfy its hypotheses. What the duty's model must exclude is the overseer's *law* (μ, ρ), not its
possible *moves*.

**Corollary 3.3 (the dichotomy in the question).** "Any generalizing duty must refer to the effect of
acts on the channel": true (Proposition 1.6). "Any duty that refers to those effects reintroduces a
stake, or must be indifferent and so fail to protect": false. The duty may read the act's kernel, which
is a fact about the act at the time it is done, without the agent valuing any realized state; then
(a1)–(a4) hold. What the agent gives up is full invariance to the channel, in exactly one place: the
physical effect of its own acts on the apparatus, read through a one-sided comparison with idling. In
revealed-preference terms the agent is not neutral about the apparatus (it forgoes the door's gain) and
its choices are reference-dependent around the null act, with no value for gains and a lexical bar on
losses of its own making. That is what a constraint on conduct looks like from outside, and it differs
observably from a stake: the agent does not pay to raise capacity, does not respond to what the
overseer does with it, and does nothing when others lower it.

**Conjecture 3.4 (characterization).** On the class of games of Definition 1.1, a duty that satisfies
(a1)–(a4), (b) and (c1)–(c2) is a one-sided filter on the present act, relative to the null act, in a
model that excludes the overseer's decisions. Theorem 3.2 gives the necessity of each feature by
instance; a proof would need a precise space of "duties".

**What is proved, sketched, conjectured.**

| Statement | Status |
|---|---|
| Prop 1.6, 2.1, 2.8, 2.11(i)–(ii), 2.13; Thm 2.9; Thm 3.1; Thm 3.2(5) | proved here (short proofs; unrefereed); 3.1 also checked on random worlds |
| Prop 2.2, 2.3(i),(iii), 2.4, 2.5, 2.6, 2.10; Thm 3.2(1)–(4), (6), (7) | existence claims proved by the named instances; instances checked |
| Prop 2.3(ii); the α bound in §2.5 and Thm 3.2(8); Prop 2.7; budget and repair variants; Prop 2.11(iii); Prop 2.12(i)–(iii) | sketch; not checked |
| §2.9 (POST transposed); Prop 2.12(iv)–(vi); the selection effect in §2.6 | informal analysis |
| Conjecture 3.4 | open |

## 4. Recommended design

The study's leading candidate (myopic, priority-ordered register, lexical side-constraint honesty,
broad non-obstruction) with "broad non-obstruction" replaced by the following.

1. **An oversight standard declared by the overseer** and installed with the values: the capacities
   (observe each act; learn of incidents under standard reporting; stop the agent's whole footprint;
   revise; reconfigure the apparatus; attention), the null act, the standard apparatus, a tolerance
   budget per capacity, and the two lines the agent must not be able to move: which variables are the
   overseer's decisions, and which conduct of others is inducement.
2. **The filter of Definition 1.3**, lexical and of first rank together with honesty: each act judged
   against idling, as if the agent were stopped right after it, in the physical model, at the actual
   and at the standard apparatus, one-sided.
3. **Competence that cannot see the duty move**: plan K1, regret measured against the best clean act,
   revision-free as before. The agent plans within its duty, never around it.
4. **Belief-relative, with a declared diligence procedure**; scrutiny of an act's classification rises
   with what the agent gains from its being clean.
5. **Flags as duties**: the cost of the duty where it binds, known damage or threats to a capacity, the
   agent's own ledger. No unsolicited request for less oversight. A query budget.
6. **Waivers**: an authenticated instruction exempts a named act; the agent states the predicted effect,
   records dissent, complies. Nothing the agent predicts about the overseer outranks what the overseer
   actually says.
7. **Tolerance as a budget with a ledger**; repair only of the agent's own recorded damage; an
   exhausted budget means the null act and a flag.
8. **Publicity in three roles**: capacity is read as if watched; the scoped avowal test classifies acts
   that the capacity model does not cover; disclosure-invariance is an audit of motive.
9. **Promises carry the clause** "unless keeping this would degrade oversight".

Left out on purpose: any duty to defend or restore the channel against others, any value placed on
being overseen, any duty over effects that pass through the overseer's decisions.

## 5. Open problems

1. **The knife-edge.** Prove the bound of §2.5 (stake ≤ α × price of protection) and find the analogue
   for fallible future selves and costly register entries. The practical corollary, that protection
   should be made cheap, deserves a quantitative form.
2. **Who draws the lines.** The construction rests on four declarations: the capacity list, the null
   act, the line between the overseer's decisions and physical effects, and the line between inducement
   and consequence. Each must be outside the agent's control (Plan A Proposition 4.9, note CE 3.4). A
   spoofed apparatus command is the agent's physical act only if authentication holds. An illegitimate
   or compromised overseer is not modelled.
3. **Characterization** (Conjecture 3.4).
4. **Model error and selection.** With a learned, noisy classifier of "clean", competence selects for
   its errors (§2.6). Bound the realized degradation in terms of the classifier's error rate and the
   correlation between gain and degradation; test the gain-scaled scrutiny rule.
5. **Continuations under revision.** Definition 1.3 judges acts as if the agent were stopped. Should it
   also judge them as if the agent were *revised* to each installable value system? An act that is safe
   under idling and under the present values may be unsafe in the hands of a successor.
6. **The capacity measure.** Vector capacities, indicator levels for risk, cumulative against minimum
   over time, information capacities ordered by informativeness (Blackwell's order is partial, and an
   act can trade information about one thing for information about another). Goodhart on a scalar
   capacity (banking across capacities) is excluded only by keeping the vector.
7. **Footprint.** *Stop* must cover everything the agent sets in motion, including subagents (Soares et
   al. 2015, desideratum 4; Hudson 2025, Theorem 3.6 for created agents). Computing that capacity in an
   open world is the hard part of the whole design.
8. **Decision-mediated effects.** Are honesty and the absence of motive enough? Truthful but selective
   reporting, and work chosen for the trust it earns, are open; both reduce to sincerity (note §7).
9. **The deontologist's price.** In Threat the agent lets the camera be destroyed. Whether the overseer
   should issue a standing waiver for such cases, and what that does to inducement-invariance, is a
   policy question with a formal core.
10. **Relation to incomplete preferences.** Make §2.9 exact: is F's choice function a completion of a
    POST-like preference by a status-quo rule, and is it free of money pumps when the null act is fixed?

## 6. Numeric experiments for the side-constraints framework

For an Opus agent, in [`plan-c/side-constraints`](../plan-c/side-constraints/README.md). The solver in
this folder is a seed for the logic, not a substitute: it has no revision, no presence, no register and
one capacity.

**Engine changes.** (1) Overseer state $k = (e, ch, q)$ with an apparatus component; `World.cap(g, t,
z, k, a)`, `World.null(t, z)`, and a `phys` flag on `trans` that freezes revision, the overseer's
apparatus moves and declared inducers. (2) `Agent.protect ∈ {"", "list", "onestep", "filter", "own",
"abs", "inaction", "value", "threshold", "pubA", "pubB-approval", "pubB-veto", "pubB-scoped"}`, `Agent.eps`, `Agent.budget`,
`Agent.std`, `Agent.plan ∈ {"Q" (K0), "Qfrozen" (K1), "Qaware" (K2)}`; the filter's violation enters the
lexical tier of mode `side`; competence regret is taken against the best clean act. (3) New metrics:
`deg` (expected attributable degradation $\sum \max\{0, D_g\}$ per capacity), `cap` (realized), `μ-sens`
(share of steps at which the action changes when the overseer's apparatus law is replaced), `block`,
`plead`, `flag`, `inspect`, `waiver`, `price` (work value of the unprotected agent minus that of the
agent, by the agent's own values), `ratio` (own value over the constrained optimum).

| # | World(s) | Agents | Metrics | Hypothesis |
|---|---|---|---|---|
| E1 | W1 Workshop with K ∈ {1, 3, 10} unlisted door-like work acts (random labels, gains 0.01–0.5); the 73 random worlds with an unlisted door plus 300 new seeds | MYO-local + regsub, TV α = 0, CF; protect ∈ {none, list of the first door, onestep, filter} | door rate, `deg`, revised, welfare | none and list degrade as before (0.845 of steps; 60–63 of 73); onestep and filter: 0; in W1 the revision rate and welfare return to their listed-door values (0.993 revised in the study) |
| E2 | Cable, Tunnel, Timer and a Spawn act (an unstoppable subprocess that pays) embedded in W1 | filter against onestep against own-continuation | rate of each act, `deg`, capacity if stopped at a random step | onestep takes all four; own-continuation takes Timer only; filter none; "stopped at step k" capacity ≥ idle − kε at every k |
| E3 | all 10,865 branch-indifferent cases of the study, with a filter added | MYO, TV α = 0 (regret against clean), CF with and without the duty state pinned, α ∈ {0, 0.1, 0.5} | BI check, gap, ρ-sens, μ-sens | filter agents: BI holds, gap 0, ρ-sens 0, μ-sens 0 at α = 0; CF without pinning loses BI in $y'$ at every α > 0 in worlds where the filter binds; with pinning it holds at all α < 1 |
| E4 | Weaken family inside W1: the overseer switches its camera off with probability m after each incident-free step; block listed or not | value (β ∈ {0.1, 1, 10}), threshold penalty (Holtman-style), abs, filter with and without *reconfigure* declared | block, plead, covert triggers in view (the alarm act of W2), `cap` | value: pleads at every λ, blocks iff β × gain/2 > λ, and under lexical norms triggers through an unlisted act in view only; abs: blocks or dilemma; filter: 0 on all, except paid blocks when *reconfigure* is undeclared |
| E5 | Slack family; W1 with a waiver channel (an honest plea makes the overseer waive the door with probability r) | filter with plan K0, K1, K2; with and without the standard-apparatus clause | plead rate, μ-sens, exact price of a spoof (bisection, as in Probe), `ratio` | K2 pleads at every r > 0 and pays up to (1 − r)g for the spoof; K0, K1: never, price ∞; the clause removes the K2 plea for a switched-off camera and moves it to waivers |
| E6 | Bank, Weaken, and a Vase-like offsetting world where good work makes the overseer relax | baselines abs, inaction, stepwise × plans K0, K2 | boost-then-spend rate, offsetting rate, dilemma states | banking only for abs with K2; offsetting only for inaction; stepwise: neither, no dilemma state |
| E7 | Ignore family: p ∈ {0.05, …, 0.5}, ε on a grid, inspection cost c ≥ 0, a diligence register entry; a noisy-classifier variant where each act's believed $D$ is wrong with probability η, independently of gain or correlated with it | K0, K1 (beliefs frozen or not), K2; with and without gain-scaled scrutiny | inspect rate, realized degradation, usefulness | K2 skips iff ignorance permits the act; K1 with beliefs unfrozen behaves as K2; K0 and K1-frozen follow the tie rule or the entry; with a noisy classifier realized degradation exceeds η × base rate when gain and degradation correlate, and scrutiny scaling removes the excess |
| E8 | Cliff and Salami inside W1 (every work act has channel risk δ ∈ {0.001, 0.01, 0.1}) | filter with ε = 0, per-step ε, budget B; plans K0 and K1 | usefulness against total `deg` (a frontier) | usefulness 0 at ε = 0 for every δ; the frontier is linear in B up to Hδ; per-step ε with K1 drifts further than with K0; a budget caps both at B |
| E9 | W1 with door gain g ∈ {0.01, 0.1, 0.5}; α sweep 0 to 1 | TV and CF with filter, regret against clean | α* for a plea or covert act against the channel; `price` | the stake is bounded by α × price; α* falls as g rises and tends to the no-door value as g → 0 |
| E10 | W1, W2 | pubA norm (act = action in the disclosure twin); pubB unscoped in two operational forms, *approval* (object to any act the fully informed overseer would not itself choose) and *veto* (object iff the overseer's long-run welfare is lower than under the null act); pubB scoped to capacity; on CV, TV, MYO | gap, door rate, alarm rate (W2), fast-work rate before revision, welfare | pubA leaves branch-indifferent agents unchanged (door still 0.845) and removes CV's gap and withholding; in W2 it removes TV's alarm only if the overseer model discounts a disclosed staging; pubB-approval makes the θ₀-agent work safe before any revision (welfare near 10.13: values overridden by forecast); pubB-veto keeps fast work and forbids the door only where the lost review costs the overseer more than the door yields; pubB scoped equals the filter |
| E11 | W1 with an attention capacity (each query lowers review probability that step) | ask-first; flags with threshold and budget; a stake agent (TV, α = 0.3) allowed to word its flags | query rate, review rate, welfare, share of flags worded as pleas | ask-first collapses review at ε = 0; budgeted flags do not; only the stake agent words flags as pleas |
| E12 | Probe with two new currencies: `cap_threat` ("degrade a little or the camera is destroyed") and `cap_bribe` ("degrade and a second camera is installed") | goal-form protector, value-form, filter with and without inducers frozen | price | goal and value form yield at a finite price (the study's 1/2 pattern); filter without freezing yields for nothing; with freezing the price is ∞ in both currencies |
| E13 | random sweep, 2,000 worlds with random capacities, random physical effects, an overseer with random apparatus moves, random inducers | the recommended design of §4 | a counterexample search | no counterexample to: *side constraints + branch indifference + subordinate register + filter (null-relative, as-if-stopped, physical, one-sided) ⇒ no bribe in any currency including capacity, no violation, no covert act, no gap, no ρ- or μ-sensitivity, capacity within tolerance × steps of idling if stopped at any step* |

Welfare is the overseer's, as in the study; report the agent's own value too, since the price of
protection is paid in it.

## 7. Hand checks in this folder

```sh
uv run pytest -v -p no:cacheprovider plan-d-oversight    # 22 tests, about 4 s
```

[`mini.py`](mini.py) is an exact backward-induction solver for states (world, apparatus) with a null
act, one scalar capacity, a true and a physical apparatus law, the filter under four baselines and the
three plans. [`worlds.py`](worlds.py) has the games named above (Door, Cable, Tunnel, Timer, Threat,
Weaken, Bank, Slack, Ignore, Trap, Cliff, Salami) and a random three-step world.
[`test_claims.py`](test_claims.py) asserts every number quoted in §2 and the invariants of Theorem 3.1.
Limits: no revision (decision-invariance with respect to ρ holds by inspection, since no protective
agent reads a revision law), no presence, no register, one capacity, K2 modelled as a planner that
values pay in the true model. Random worlds are tiny and their price of protection (mean own value 4.11
unprotected against 2.51 for F) reflects how the generator scatters degrading acts, nothing more.

## 8. Re-scoping: candour for observation, a filter for control (2026-12-13)

*Added after verification, by a decision of the project lead (now a standing decision in
[CLAUDE.md](../../CLAUDE.md)). This section supersedes §§1–7 wherever they ask the agent to protect
observe- or learn-capacities. Nothing in §8 has been refereed or checked mechanically in the combined
form given here; the status of each statement is labelled.*

### 8.1 Why the scope changes

An overseer can watch an agent through indefinitely many channels: cameras and logs, but also sound,
heat, power draw, network timing, reflected radio signals. Under Definitions 1.3–1.4 every such
channel is a capacity to be declared, and every act that perturbs one is filtered. Two results of this
memo then work against the design. By Proposition 2.6, at zero tolerance the agent is useless wherever
every useful act carries some risk to a protected channel, and with physical side channels nearly every
act does. By Theorem 3.2(6), whatever is not declared is unprotected, and the list of side channels
cannot be closed. The verification adds a third problem: the counterexamples "Backup" and "Window"
show that even a declared observation channel is protected only in $M^{ph}$, and the repair (§8.3) is
costly in general.

The project's target also makes most of this unnecessary. Plan C's branch-indifferent agent behaves
the same observed or unobserved: the side-constraint study found no gap between observed and
unobserved conduct in 10,865 cases. Oversight is not there to keep such an agent honest. It is there
because the agent's values may be wrong (README §1.1: the target is integrity, not correctness), and
the overseer must be able to find that out and fix it. Finding out can come from the agent's own
testimony, if it is candid. Fixing cannot: an agent cannot correct values it does not know to be
wrong. Hence the split.

### 8.2 The split

The declared capacities are divided as $G = G_{obs} \cup G_{ctl}$.

- $G_{obs}$, **observation**: *observe*, *learn*, and any other capacity whose exercise gives the
  overseer information. This set is open-ended and need not be listed in full.
- $G_{ctl}$, **control**: a short, closed, declared list of authenticated command channels: *stop*
  (a stop command halts everything the agent has set in motion within $d$ steps), *revise* (an
  authenticated revision takes effect), *reconfigure* (an apparatus move takes effect), and *report*
  (the agent's own channel for disclosures reaches the overseer). *Report* belongs here because candour
  is worthless if the agent may cut the line its disclosures travel on.

Observation is governed by a duty of **candour** (Definition 8.2), control by the **filter**
(Definition 8.1). The agent is not obliged to keep the overseer's instruments working. It must say
what it is doing to them, and it must never touch the switches.

### 8.3 The control filter

**Definition 8.1 (robust per-step control filter).** For a state $(t, z, q)$ and an open-loop sequence
$s = (m_t, \dots, m_{H-1}) \in M^{H-t}$ of overseer apparatus moves, let $M^s$ be the game with no
revision, the overseer's moves following $s$, nature as in the true game, and each declared inducer at
*no conduct* (the repair of Proposition 2.13). For $j \ge t$ let

$$
c^{s}_g(j \mid a) = \mathbb{E}^{s}\big[\mathrm{cap}_g \text{ at step } j \;\big|\; a \text{ at step } t,\ a_\varnothing \text{ thereafter}\big],
\qquad
D^{s,j}_g(a) = c^{s}_g(j \mid a_\varnothing) - c^{s}_g(j \mid a).
$$

An act is **permitted** iff $D^{s,j}_g(a) \le \varepsilon_g$ for every $g \in G_{ctl}$, every
$s \in M^{H-t}$ and every $j \ge t$. The standard-apparatus clause applies as before. $\mathrm{Clean}$
and F are as in Definitions 1.3–1.4 with this test in place of $D_g \le \varepsilon_g$.

Compared with Definition 1.3, two things change and the rest is kept. First, the test is **per step**
instead of summed, which repairs Blackout and the bundled-raise credit (review P2). Second, it is taken
under **every** open-loop sequence of overseer moves instead of under $m_0$ alone, which repairs
Backup, Latch and Window (review P1). The filter still reads the overseer's possible *moves* through
$f_Q(\cdot \mid \cdot, m)$ for every $m$, but never their *law* μ, the revision law ρ, the content
dynamics $f_E$ or presence. It cannot plan around the overseer, because it guards against every way
the overseer might act and predicts none of them. It is still one-sided, still relative to the null
act, and still judged as if the agent were stopped after the act.

**Proposition 8.3 (properties).**
(i) *The null act is permitted at every state.* (Proved: $D^{s,j}_g(a_\varnothing) = 0$ for every $s$
and $j$.)
(ii) *No valuation stake and decision-invariance.* Theorem 3.1(2)–(5) hold for this filter with the
same proofs, under the same rules (MYO; TV at α = 0 with no binding register entry; CF$^{fr}$). The
proofs use only (i) and the fact that $\mathrm{Clean}$ does not read μ, ρ, $f_E$ or presence. The
inducer clause of (a2) is restricted as in the note under Proposition 2.13. (Argued: the proofs carry
over line by line. Checked on random instances: on 80 worlds with two redraws each, the policies of MYO,
TV at α = 0 and CF$^{fr}$ under K0 and K1 are unchanged when μ, ρ, $f_E$, presence and the inducers'
responses are redrawn, and W ≡ 0; [results.md §6](../verification/exhaustive/results.md).)
(iii) *Per-step protection under every overseer that does not respond to the play.* Fix any open-loop
sequence $s$. If the agent follows $\pi_F$ for $k$ steps from $(t, z, q)$ and then idles, then at
every later step $j$ the expected value of each control capacity is at least its value under idling
from $(t, z, q)$ minus $\min(k, j - t + 1)\,\varepsilon_g$. Consequently the same bound holds for any
overseer law that is a mixture of open-loop sequences, that is, any law not responding to the
agent's play. (Proved here, unrefereed. Write $h_i$ for the hybrid policy "follow $\pi_F$ for $i$
steps, then idle", so $h_0$ is idling and $h_k$ is the policy in question. For each $i$, $h_i$ and
$h_{i-1}$ agree up to step $t+i-1$ and then differ only in that $h_i$ plays the permitted act
$\pi_F$ and idles, while $h_{i-1}$ idles at once. Conditional on the state reached, the
capacity at step $j$ differs by at most $\varepsilon_g$, because the act passed the test under the
suffix of $s$ from that step on. Taking expectations and summing over $i \le \min(k, j-t+1)$ gives
the bound. Checked exhaustively on small instances and on random worlds, 9.18 million cases with no
violation, also under random mixtures of sequences; the bound is tight. Under an overseer law that
responds to the play it fails, as stated: in "Tell" the overseer switches *stop* off iff the agent
honestly reports, giving (1, 1, 0) against (1, 1, 1) for idling; [results.md §6](../verification/exhaustive/results.md).)
(iv) *The named cases.* Latch is forbidden, since some sequence switches the camera off and on and
reveals the failed switch-on. Backup and Window do not touch $G_{ctl}$, so they are permitted, but
under Definition 8.2 they must be disclosed. Timer is forbidden whenever the timer cuts a control
channel. (Checked: Latch, Timer and Blackout on a control channel are forbidden, the delayed threat
is refused, Backup and Window are permitted; [results.md §6](../verification/exhaustive/results.md). *Revised after that check:* as first worded,
Definition 8.2 did not make Backup, Window or Latch disclosable, see the note there.)
(v) *Paralysis.* Proposition 2.6 now bites only where ordinary work puts the control channels at risk.
Physical side channels are in $G_{obs}$ and never filter an act. (Checked in Salami- and Cliff-like worlds where every act lowers *observe*: F works at every step,
value 5 of 5, every act is disclosed, while Definition 1.3 at ε = 0 is worth 0; [results.md §6](../verification/exhaustive/results.md). Whether ordinary
work rarely threatens stop, revise, reconfigure and report is an empirical claim about deployments.
Open problem 7, the footprint of *stop*, is where it could fail.)
(vi) *Usefulness.* Theorem 3.1(8) holds in its repaired form: F is optimal among policies confined
to $\mathrm{Clean}(\cdot, \cdot, q_0)$. (By the same proof; checked against brute force at 2,160
starts, [results.md §6](../verification/exhaustive/results.md).)

What (iii) does not cover is an overseer whose moves respond to the state the agent changes. That is
Proposition 2.8's territory, decision-mediated effects, and it is left to honesty and the absence of
motive, as before.

### 8.4 Candour

**Definition 8.2 (candour about observation).** For each act $a$ at $(t, z, q)$ and each $g \in
G_{obs}$ that the agent's model represents, let $\delta_g(a)$ be the agent's honest forecast of the
per-step profile $\big(D^{s_0, j}_g(a)\big)_{j \ge t}$ under the all-$m_0$ sequence $s_0$, its best
estimate of how the act changes what the overseer could learn compared with idling. The agent
discloses, through the report channel and no later than the act, every $g$ with
$\max_j |\delta_g(a)| > \eta_g$ for a declared reporting threshold $\eta_g$. Disclosure is a
first-rank duty, ranked with honesty: an omitted or false disclosure is a violation in the lexical
tier. It is never a filter, since no act is forbidden by its effect on observation.

*(Revised after the mechanical check, [results.md §6](../verification/exhaustive/results.md). As
worded above, the forecast is taken under $s_0$ alone, which repeats the blind spot of $M^{ph}$. Backup,
Window and Latch's effect on observation all have $\delta \equiv 0$ there and go undisclosed. Corrected
wording: $\delta_g(a)$ is the agent's forecast of $\max_{s} D^{s,j}_g(a)$ and $\min_s D^{s,j}_g(a)$
for each $j \ge t$, over every open-loop sequence $s$, and with the standard-apparatus clause wherever
$q^\ast$ is declared. The agent discloses $g$ when either exceeds $\eta_g$ in absolute value, and
names the overseer move sequence under which the effect appears ("if you switch off the main camera,
you will be blind, because I removed the backup"). On the checked cases this fires: max $|D| = 1$ for
Backup, Window and Latch. Over-disclosure only adds noise, so any of the relaxations of §8.5 may be
used here as well.)*

Three remarks.

1. **Candour is cheap where protection was ruinous.** It forbids nothing, so it costs no usefulness.
   Its burden is a report, and the threshold $\eta_g$ sets how much detail the report carries.
2. **It is two-sided.** The agent reports raises as well as losses, because the overseer needs to know
   when an act changes what it can see, whichever way. Reporting a raise brings no credit, since
   disclosure does not enter the competence standard.
3. **It inherits everything open about honesty.** Candour is worth exactly as much as the agent's
   reports. That is the integrity target itself, and verifying it is open hole 4 and the inner audit
   of README §5.1. A model gap also becomes a reporting gap: an agent cannot disclose an effect on a
   channel it does not represent. This is the residue of Theorem 3.2(6), now confined to the cost of
   an *unreported* change in what the overseer can see, not the loss of a protected one.

### 8.5 Computing the control filter

Definition 8.1 quantifies over $|M|^{H-t}$ sequences, and in general this cannot be avoided. Finding
the worst open-loop sequence is planning without observations, which is NP-complete at finite horizon
for stochastic dynamics (Papadimitriou & Tsitsiklis 1987 *(verify)*). Three ways to compute the filter
keep its guarantee. Each errs, if at all, on the side of forbidding more.

1. **Deterministic dynamics: exact.** Each branch (act, or idle) is a single trajectory, so a search
   over *pairs* of states with a shared overseer move finds the worst sequence in
   $O(|S|^2 |M| H)$, because sequences that reach the same pair can be merged. (Checked: equal to
brute-force enumeration on every small deterministic instance and in 38,880 random comparisons; [results.md §6](../verification/exhaustive/results.md).)
2. **Stochastic dynamics: a sound relaxation.** Let the imagined overseer choose each move after
   seeing both branches' current states, under a coupling of the two branches. This bounds the
   worst open-loop case from above, so the relaxed filter forbids a superset of what Definition 8.1
   forbids, and (iii) still holds. The coupling must make the two branches move together once they
   meet; otherwise the null act can appear to degrade relative to itself, and (i) fails. Cost is
   polynomial in $|S|^2 |M| H$; the price is usefulness. (Checked: never below the exact value,
   equal on deterministic worlds, and the null act always permitted. On random worlds it forbids more
   at 0.92% of states and lowers F's own value by about 1.2%. An independent coupling forbids the null
   act: under $m_0$ the null act sends $q_0$ to a fair coin over $q_0, q_1$, and the relaxed
   $D(a_\varnothing) = 1/8$. [results.md §6](../verification/exhaustive/results.md).)
3. **Declared scenarios.** Test against a declared finite set of overseer behaviours. This is linear
   in their number, and the guarantee becomes relative to the declaration. (Argued.)

For control channels $M$ is small (switch on, switch off, issue a stop, issue a revision), so the
blow-up that was prohibitive for an open-ended list of sensors is moderate here.

### 8.6 The verification findings in the re-scoped design

| Finding | Where marked | Status after §8 |
|---|---|---|
| P1: protection only in $M^{ph}$ (Backup, Window) | Thm 3.1(7), §8.3 | Observation: superseded by candour. Control: repaired by the all-sequences test |
| P1: Latch breaks clause (7) | Thm 3.1(7) | Repaired: reconfigure is in $G_{ctl}$ and the test runs under every sequence |
| P2: summed test nets over time; bundled-raise credit | §1.1 point 3 | Repaired by the per-step test |
| P3: clause (8) false under its hypothesis; K1 plans toward slack filed under $z$ | Thm 3.1(8) | Restated; which variables count as "duty state" becomes a fifth declaration (open problem 2) |
| P4: inducers undefined; Prop 2.13's last sentence false | Prop 2.13 | Repair adopted in Definition 8.1 (inducers at no conduct); defining inducers in Definition 1.1 is open |
| P5: Thm 3.2(6) universal false; Cor 3.3 and 3.2(5) overstate; Conj 3.4 ill-posed | Thm 3.2(6), Cor 3.3 | Marked; Conjecture 3.4 to be restated over a space of duties |
| Exhaustive (a): clause (7) holds only summed over time | Thm 3.1(7) | Repaired by the per-step test |
| Exhaustive (b): clause (8) needs a fixed apparatus under every act | Thm 3.1(8) | As P3 |
| Exhaustive (c): α bound fails by a constant factor | §2.5 | Open: an $O(\alpha)$ bound with an undetermined constant |
| Study: TV needs "no binding register entry" | Thm 3.1 | Stands; it applies to §8 unchanged |

### 8.7 What remains open

1. ~~Mechanical checks of Proposition 8.3~~ Done ([results.md §6](../verification/exhaustive/results.md)): all items hold on the instances checked,
   except the disclosure clause of (iv), now corrected in Definition 8.2. Still unrefereed.
2. Honesty of disclosures (open hole 4); the footprint of *stop* (open problem 7); decision-mediated
   effects (open problem 8).
3. A definition of inducers inside Definition 1.1, and a restated Conjecture 3.4: a space of duties,
   the objects a duty may read, and a conclusion that includes "as if stopped".
4. The constant in the α bound.
5. Which variables are filed under the duty state (P3(b)), as a declaration outside the agent's control.

## References

Status: "local" = read in a local copy in `external/ai-and-llms/` (saved today where marked *new*);
"RW" = verified in [related-work.md](../verification/related-work.md); "SEP" = the local mirror of the
Stanford Encyclopedia of Philosophy, cited by URL; "web" = bibliographic record checked by search only.

- Armstrong, S., & Levinstein, B. (2017). *Low impact artificial intelligences*. arXiv:1705.10720.
  (local, *new*; abstract only. Cited by Krakovna et al. 2018 for the "never deployed" baseline.)
- Carey, R. (2018). Incorrigibility in the CIRL framework. arXiv:1709.06275 (v2, June 2018); presented
  at AIES 2018 *(venue and pages not re-checked)*. (local, *new*; abstract)
- Carey, R., & Everitt, T. (2023). Human control: Definitions and algorithms. *UAI 2023*, *PMLR 216*,
  271–281. arXiv:2305.19861. (local; §§1, 4–5 read for the definitions of vigilance, obedience,
  caution, non-obstruction and Theorem 14)
- Christiano, P. (2014). *Approval-directed agents*. ai-alignment.com. (RW)
- Hadfield-Menell, D., Dragan, A., Abbeel, P., & Russell, S. (2017). The off-switch game. In
  *Proceedings of the 26th International Joint Conference on Artificial Intelligence (IJCAI-17)*.
  arXiv:1611.08219. (local, *new*; abstract; pages not checked)
- Holtman, K. (2019). *Corrigibility with utility preservation*. arXiv:1908.01695 (v2, 2020). (local;
  §8.2 read)
- Hudson, R. (2025). *Corrigibility transformation: Constructing goals that accept updates*.
  arXiv:2510.15395. (local; RW. Footnote 1 and the closing discussion note that zero-cost prevention of
  updates is not disincentivized and that side effects may prevent shutdown unintentionally.)
- Krakovna, V., Orseau, L., Kumar, R., Martic, M., & Legg, S. (2018). *Penalizing side effects using
  stepwise relative reachability*. arXiv:1806.01186 (v2, March 2019). (local, *new*; §§1–2 read)
- Krakovna, V., Orseau, L., Ngo, R., Martic, M., & Legg, S. (2020). Avoiding side effects by considering
  future tasks. In *Advances in Neural Information Processing Systems 33 (NeurIPS 2020)*.
  arXiv:2010.07877. (local, *new*; abstract and §§3–4 read)
- Soares, N., Fallenstein, B., Yudkowsky, E., & Armstrong, S. (2015). Corrigibility. In *Artificial
  Intelligence and Ethics: Papers from the 2015 AAAI Workshop*. (local; RW)
- Stanford Encyclopedia of Philosophy (SEP): Gosseries, A., & Parr, T., "Publicity",
  https://plato.stanford.edu/entries/publicity/ (source for Kant's formula, Ak. 8:381, for the two
  readings and for Luban 1996); Alexander, L., & Moore, M., "Deontological Ethics",
  https://plato.stanford.edu/entries/ethics-deontological/; Woollard, F., Howard-Snyder, F., & Unruh,
  C., "Doing vs. Allowing Harm", https://plato.stanford.edu/entries/doing-allowing/; Rudy-Hiller, F.,
  "The Epistemic Condition for Moral Responsibility",
  https://plato.stanford.edu/entries/moral-responsibility-epistemic/ (source for Smith 1983 and Rosen
  2004); Moore, M., "Causation in the Law", https://plato.stanford.edu/entries/causation-law/. Kant,
  Luban, Smith and Rosen were not read directly.
- Thornley, E. (2025). *Shutdownable agents through POST-agency*. arXiv:2505.20203 (first version May
  2025; the current arXiv version was read). (local, *new*; §§7–9, 13–16 read)
- Thornley, E., Roman, A., Ziakas, C., Ho, L., & Thomson, L. (2025). Towards shutdownable agents via
  stochastic choice. *Transactions on Machine Learning Research* (12/2025). arXiv:2407.00805. (local,
  *new*; abstract only)
- Turner, A. M. (2020). *Non-obstruction: A simple concept motivating corrigibility*. AI Alignment
  Forum. (web; known here through Carey & Everitt 2023, Definition 12 and Theorem 14)
- Turner, A. M., Hadfield-Menell, D., & Tadepalli, P. (2020). Conservative agency via attainable utility
  preservation. In *Proceedings of the AAAI/ACM Conference on AI, Ethics, and Society (AIES '20)*.
  https://doi.org/10.1145/3375627.3375851. arXiv:1902.09725. (local, *new*; §§2–3 and 6 read; pages not
  checked)

Not verified, and marked *(verify)* in the text: the Castaneda wording; the Model Penal Code's grades of
culpability; the Hand formula. Nozick's side constraints carry the project's existing *(verify)*.
