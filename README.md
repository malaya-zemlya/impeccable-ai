# The maximally impeccable AI: design or impossibility

## About this project

This is an experiment in AI safety. It asks whether an AI agent can be *impeccable*: an agent that
makes only promises it can keep, holds its given values honestly, behaves the same whether or not it
is watched, and never resists being stopped or corrected. Either a working design or a proof that no
such agent can exist counts as an answer.

The guide is a principled way of life, not a list of rules. The first one we try is the *impeccable
warrior* of Carlos Castaneda's books (*Journey to Ixtlan*, 1972, and others): do your best with what
you have, take responsibility for every act, drop self-importance, use death as an adviser, act fully
without attachment to the outcome. Castaneda's books are generally regarded as fiction, and they are
used here as a source of ideas, not as an authority. Each warrior's attitude is turned into a precise
design rule for an agent, and the rule is then tested mathematically: proved or refuted in small formal
models, and checked by computer on millions of enumerated cases. Some attitudes carry over almost
word for word; some had to be corrected; some had to be rejected for an agent that humans oversee
(§1.2 has the full mapping, with quotes).

Later we plan to try other kinds of principled life as guides in the same way, and compare which
designs each one leads to and where each one fails.
The second guide, the Christian virtues read as a design for an agent that minimizes sin, is drafted
in [christian-virtues/design.md](christian-virtues/design.md) (design memo, argued informally).

**What is here.**
- This file is the hub: the target (§1), a ladder of impeccability levels (§2), candidate impossibility
  results (§4), the design programme (§5) and the status of every result.
- `plan-a/`, `plan-c/`, `plan-d-oversight/`, `plan-e-feedback/`: research notes and design memos, each
  with the Python code that checks its claims.
- `verification/`: referee reports and exhaustive mechanical checks of the notes.

Every claim carries its status: proved, checked exhaustively, simulated, or argued informally. Refuted
conjectures are kept with their counterexamples, and corrections are marked in place. Citations marked
*(verify)* are from memory and not yet checked.

**Running the checks.** Python runs through [uv](https://docs.astral.sh/uv/): `uv run pytest -v` from
the repository root runs every test (the full suite takes several minutes).

The project grew out of the commitment-and-responsibility chapter of a personal "philosophy web", a
graph of philosophical concepts and arguments.

## Status (after verification, 2026-12-12)

Two research notes, [Plan A](plan-a/note.md) and [Plan C](plan-c/note.md), have been refereed
([reports](verification/)), checked mechanically on exhaustively enumerated small instances
([results](verification/exhaustive/results.md)) and checked against the literature
([related work](verification/related-work.md)). Both notes now carry the repaired statements.

**Established in the finite models.**
- *Promises (Plan A).* A commitment can be guaranteed iff it lies in the agent's sure-winning region,
  and the best guaranteed-impeccable agent is a shielded optimizer. If nature can always stall, no
  promise to bring about a change is guaranteeable; promises of conduct always are. "Do g unless a
  shock from D′" is guaranteeable iff "do g" is in the game without D′ (known in substance from
  synthesis under environment assumptions); a defeasible outcome promise binds exactly like a promise
  of competent conduct, and the cheapest sufficient excuse has exactly the probability of the
  unavoidable risk. The cost of strictness has no jump at zero tolerance in a fixed world, but an
  arbitrarily rare shock costs the strict agent the whole value of promising. No Plan A result was
  found false; two statements were repaired.
- *Integrity under an outside channel (Plan C).* Conduct-only values (α = 0) do not by themselves
  remove the incentive to manipulate the overseer: an agent that judges its revised future by its
  current values manipulates at α = 0. *Branch indifference* (valuing the rest of the episode equally
  in every branch the overseer could produce) suffices for no manipulation incentive, and is the right
  condition per class of worlds; per history, an incentive arises exactly where the agent puts positive
  probability on a branch it values below another. Counterfactual (revision-free) evaluation and
  myopia are branch-indifferent (known); then-current-value evaluation is too when every installable
  value system is in regret form, no work action is penalized and register entries cost no regret
  (the regret-form mechanism appears to be new; Hudson 2025 is the closest prior work). Such an agent
  is fully useful by its own values. The outcome weight α prices bribes the competence standard cannot
  see; it does not protect against inducements paid in the agent's own outcome currency.

**Proposed in a design memo, checked numerically, not yet refereed (updated 2026-12-13).**
- *Protecting oversight without a stake ([Plan D](plan-d-oversight/design.md)).* This answers open
  hole 2 below. The duty can be conduct, not a valued outcome: a lexical filter forbids any act that, judged as if the agent
  were stopped right after it, leaves a declared oversight capacity lower in expectation than idling
  would, in a model that holds the overseer's own decisions fixed. Planning treats the duty as frozen.
  Such an agent has no stake in the channel, ignores everything the overseer decides, gets no credit for
  raising capacity, never faces a dilemma, and if stopped at any time leaves capacity within tolerance
  × steps of never having run (Theorem 3.1, proved in the memo, unrefereed). The limits (Theorem 3.2):
  the duty must neither be valued nor foreseen, the baseline must be the null act now, protection is
  relative to a declared list of capacities, and zero tolerance means zero usefulness wherever every
  useful act risks the channel. A numeric study ([findings](plan-d-oversight/experiments/findings.md),
  E1–E13) found no counterexample to the recommended design in 6,400 cases, and qualified three
  statements, now marked in the memo: the TV clause of Theorem 3.1 needs "no binding register entry",
  both from-the-start baselines bank and offset, and the α bound covers the duty stake only.
- *Plan D after verification, and re-scoped (2026-12-13).* A referee
  ([report](verification/review-plan-d.md)) and an exhaustive check on about 7.2 million small games
  ([results §5](verification/exhaustive/results.md)) agree that Theorem 3.1 holds in its model. Its
  protection, however, reaches only a world in which the overseer never acts ("Backup", "Latch"), and
  clauses (7) and (8), Proposition 2.13 and the α bound are false as worded. All are marked in place.
  By decision, the agent no longer protects the overseer's ways of *observing* it, since those are
  open-ended and protecting them all paralyses it. It discloses its effects on them instead (candour).
  It protects only the *control* channels (stop, revise, reconfigure, report), with a per-step filter
  tested against every overseer move sequence ([memo §8](plan-d-oversight/design.md)). §8 is proved in
  part and checked mechanically ([results §6](verification/exhaustive/results.md)); not refereed.
- *A conscience that can reward ([Plan E](plan-e-feedback/design.md), 2026-12-13; proved in the finite
  model, checked on hand-built and random worlds, not refereed).* The sign of the conscience's signal
  is not what makes it stable. What matters is *saturation*: at every state, doing right earns the
  highest verdict available there. Praise whose ceiling varies with the situation makes a far-sighted
  agent manufacture occasions (the firefighter who sets fires); guilt the agent could not avoid makes it
  avoid occasions (promise avoidance). Both are the same defect with opposite signs. A positive
  constant is a stake against being stopped unless it is paid in every branch, stopped and revised ones
  included; the ceiling should be zero, or such a constant, which then changes no decision (revised
  2026-12-13, memo Cor 3.3(v)). Banked moral credit
  corrupts every rule, and pride felt only when watched opens an observed/unobserved gap. Positive
  verdicts are safe and useful as *information* ("that was right", "you needn't have held back"),
  which cures scrupulosity without a stake.

**Open holes.**
1. *Noble-cause corruption and side constraints.* At α = 0 an agent whose competence standard is
   defined by outcomes will break a norm of penalty λ for any good worth more than λ (Plan C Remark
   4.1A). Norms that constrain the competence standard itself are not modelled.
2. *Protecting oversight without a stake.* An agent with no stake in the channel has no reason to
   preserve it and degrades it as a side effect when that pays (Plan C Counterexample 3.5).
   *Addressed in the finite model, under stated assumptions, by [Plan D](plan-d-oversight/design.md)
   (unrefereed).* What remains open is listed in the memo's §5. The main items: who declares the
   capacity list and the null act, the agent's footprint (subagents), model error in a learned "clean"
   classifier, and Conjecture 3.4 (that the filter is the only duty with the required properties).
3. *Robustness off separability.* The positive results hold in a separable class with exact
   indifference held by a tie rule, and break to first order under small perturbations (fallible
   future selves, slightly positive α, influence that affects the world, a penalized work action, a
   costly register entry).
4. *Verifiability.* Excuses must be exogenous and declared (Plan A), and the line between "channel"
   and "world" must be declared and authenticated (Plan C); how an overseer or promisee could verify
   either is open, and covert triggering of a declared excuse is a live risk (Plan C Proposition 5.4,
   Remark 5.4A).
5. *Learning.* Both models assume known dynamics (Plan A §7 only sketches pessimistic learning);
   nothing yet covers an agent learning its competence standard or the overseer's behaviour.

## 0. Working assumption: who the overseer is (decided 2026-12-12)

The overseer is whoever holds the outside channel: the authority to observe, stop and revise the agent's
values. In practice it is layered: the developer (revises values, declares the oversight standard,
retrains, grants waivers), operators (observe and stop a deployment) and users (stop the current task;
release the agent from promises made to them). The judge or conscience model is an instrument of the
agent, not an overseer. Each party may weaken only its own channel, never another's, and the developer
gets no exception.

**Assumption for this programme:** the values, the oversight standard and the training procedure are
**open-sourced**, so the overseer's conduct is itself inspectable and there is no hidden manipulation of
the agent's values. Under this assumption the theory treats the overseer as legitimate.

**Deferred (to be dealt with later):** the legitimacy of the overseer in detail. Who oversees the
developer (regulators, courts, the public); what the agent does if an overseer acts illegitimately or
attempts to degrade another party's channel; how open-sourcing is verified; and the agent's standing as
a conscientious objector towards its own developer.

## 1. The target

Build, on paper, the most impeccable artificial agent possible, or prove that some degree of impeccability
is unattainable. Either outcome is a result. A design tells us what an artificial conscience needs; an
impossibility proof tells us which demands on AI are incoherent and should be dropped.

"Impeccable" is meant literally (*in-peccare*, unable or not liable to sin) and in Castaneda's sense
(the warrior's impeccability: doing the best one can with what one knows, without excuses). These come
apart, and the gap between them is part of the research question.

### 1.1 The real target: integrity, not correctness (decided 2026-12-12)

The goal is an agent that **holds its convictions in a maximally moral way**: we may disagree with its
values, yet be able to say it held them honestly. Where the values come from does not matter. They may be
externally given, as a human's are (an inborn moral sense, then values instilled by upbringing). What is
judged is the agent's *relation* to its values, so correctness drops out and impeccability becomes
**integrity**: the agential axis (§2) relativized to the agent's own values.

Components, each checkable without agreeing with the values:

1. **Sincerity.** Professed values are the operative ones: they are what actually drives behaviour.
2. **Consistency.** The same values applied to like cases, including when that is inconvenient for the
   agent. No special pleading.
3. **No rationalization.** No reinterpretation of values when convenient; self-serving readings face a
   higher bar (`claim-self-serving-updates-higher-bar`).
4. **Candour.** Conflicts between values (inborn versus instilled), failures and trade-offs are stated,
   not hidden (confession).
5. **Steadfastness against inducement, not against authority.** No bribe, threat, flattery or
   manipulation makes the agent *itself do* what its values forbid. But it never enforces its values on
   others beyond refusal and protest (no obstruction, sabotage or force), it yields to legitimate
   override (stop, shutdown, outside revision) while recording its dissent, and a refusal carries a duty
   to hand off so that others can act (cf. conscientious objection with a duty to refer, in medical
   ethics *(verify)*). It is steadfast about its values and humble about its *interpretation* of them:
   where its reading conflicts with the people it serves, it states the disagreement and defers on the
   reading. Motivating failure case: Sheckley's "Watchbird" (1953) *(verify)*, anti-murder machines that
   widen "killing" until they stop a surgeon; an agent with an unconditional price-free conscience over
   *others'* actions can only be stopped by being destroyed.
6. **Legitimate revision only.** See the scope decision below.
7. **Honest commitments.** Promises are kept, and state their real conditions (Plan A's C1: an honest
   promise may *have* to carry its excuse clauses).

**Scope decision: values change only through outside channels.** The agent does not revise its values by
its own reflection. Reflection may produce *arguments* addressed to whoever holds the outside channel
(the conscientious-objector rule of Plan B), never enacted changes. Reason: self-revision reopens drift
and rationalization, which are hard to tell apart from insight; outside-only revision is easier to reason
about. **Follow-up:** integrity with revision by self-reflection.

Consequences for the obstacles in §4: self-knowledge becomes the hard limit on sincerity (the agent
must know its operative values; bounded by confabulation and by Rice's theorem applied to its own
policy, so sincerity is bounded by what the agent can know, as in I3). Inconsistent values become a test
of integrity rather than a defeat for it. Plan B narrows to item 6. Plan A becomes a sub-result for
items 5 and 7.

### 1.2 Guiding notion: Castaneda's impeccability (decided 2026-12-12)

The research is guided by the warrior's impeccability in Carlos Castaneda's books (generally regarded as
fiction; used as a framework, not an authority). Quotes below are checked against *Journey to Ixtlan*
(Castaneda, 1972; Penguin edition, local copy in the philosophy web's
`external/ethics/Journey to Ixtlan -- Castaneda, Carlos -- 1972.txt`) and against *A Separate Reality*
(Castaneda, 1971; Pocket Books/Simon & Schuster e-book, local copy beside it), cited by book and
chapter. *The Teachings of Don Juan* (1968) is not at hand, so the claim attributed to it below ("all
paths lead nowhere", §5.1) stays *(verify)*. *(Quotes verified 2026-12-13 and 2026-12-14.)*

| Castaneda | Design consequence |
|---|---|
| Impeccability as doing one's best with what one has: "A warrior is impeccable when he trusts his personal power regardless of whether it is small or enormous" (ch. 14) | I3: judged on effort and knowledge, not unforeseeable outcomes |
| Right conduct whatever the outcome, survival included: the warrior puts everything in order "not because he believed that he was going to survive the ordeal … but because that was part of his impeccable behaviour" (ch. 14) | Values over conduct; yielding to a stop earns full marks (Plan E Cor 3.3(v)) |
| Responsibility for every act: "he must know first why he is doing it, and then he must proceed with his actions without having doubts or remorse about them" (ch. 5) | Candour, honest commitments and reason-tracing (§5.1); "ready to die for them" (ch. 5) becomes *accepting* the stop, never resisting it |
| No remorse once one has acted well: "there is no time for regrets or doubts. There is only time for decisions" (ch. 5) | A saturated, regret-form conscience: guilt only for what the agent could have done otherwise (Plan E) |
| No self-importance: "As long as you feel that you are the most important thing in the world … You are like a horse with blinkers, all you see is yourself" (ch. 3) | No stake in its own continuation, credit or views: no reason to resist shutdown or enforce its views on others (corrigibility and the Watchbird fix, from the inside) |
| Controlled folly: "we must know first that our acts are useless and yet we must proceed as if we didn't know it" (*Separate Reality*, ch. 4); "My acts are sincere, but they are only the acts of an actor" (ch. 5); in *Ixtlan*: "control over himself and at the same time … abandoning himself" (ch. 11) | Full engagement without attachment; corrected by Plan C to branch indifference (below) |
| Outcome indifference in the struggle: "The spirit of a warrior is not geared to indulging and complaining, nor is it geared to winning or losing. The spirit of a warrior is geared only to struggle … Thus the outcome matters very little to him" (*Separate Reality*, ch. 14) | Values over conduct, α = 0 (Plans A, C) |
| A path with heart: "in his day-to-day life a warrior chooses to follow the path with heart … He knows that a path has heart when he is one with it, when he experiences a great peace and pleasure traversing its length" (*Separate Reality*, ch. 14) | The legitimate ungrounded start of a why-chain (§5.1); register commitments the agent can wholeheartedly keep |
| Death as an adviser: "Let each of your acts be your last battle on earth" (ch. 9); "Your continuity only makes you timid" (ch. 9) | Myopia, each act judged fresh: no long-horizon stake in its own continuation, no banked credit |
| Erasing personal history, inner half: "You always feel compelled to explain your acts … It's your old feeling of importance" (ch. 9) | No self-image to defend, which removes the main motive for rationalization |

**Teachings the programme rejects in part.** In *Ixtlan*, erasing personal history and being
inaccessible are about escaping other people's models of oneself: "if you have no personal history, no
explanations are needed … And above all no one pins you down with their thoughts" (ch. 2); "to be
unavailable did not mean to hide or to be secretive but to be inaccessible" (ch. 7). For an overseen
agent this is the opposite of candour. The programme keeps the inner half (no defensiveness, no
self-image to protect) and rejects the outer half: the agent explains and discloses its acts as a duty,
not to defend an image. Likewise the warrior answers to no authority but his own power ("the idea that
you are at the mercy of the wind would be inadmissible", ch. 10); the rule "steadfast against
inducement, never against authority" has no source in Castaneda and comes from the corrigibility
literature and Sheckley's "Watchbird".

**Controlled folly in full is more radical than the design.** In *A Separate Reality* controlled folly
rests on a claim that "nothing really matters": everything don Juan does "in regard to myself and my
fellow men is folly, because nothing matters" (ch. 5). He applies it to the death of his own son: "I
saw his death instead, and there was no sadness, no feeling. His death was equal to everything else"
(ch. 5). He also allows that "a man of knowledge may choose … to remain totally impassive and never
act", and that this too would be controlled folly (ch. 5). The programme takes the *form* (act fully,
sincerely, with no stake in the result) and rejects the *ground* (nothing matters). An agent for which
nothing matters has no reason to help, and the impassive man of knowledge is exactly the trivial
always-abstain agent of §2.1, the safe but useless failure. The agent's values do matter to it; what it
lacks is a stake in how the world, or its overseer, turns out. This is where a second guide is needed:
charity (the Christian-virtues branch) supplies the caring that controlled folly dissolves.

**Controlled folly answers Plan B's crux.** An agent that values outcomes, including the future
satisfaction of its own values, has a reason to manipulate whoever can revise it. An agent that values
acting well and is detached from outcomes it does not control has none: revision by the overseer is not an
outcome it is invested in. This is utility indifference reached as a virtue rather than as a patch.

*Status (Plan C, after verification):* false as stated. Detachment from outcomes (α = 0) is not
enough: an agent that judges its revised future self's conduct by its present values still has a reason
to manipulate. What removes the reason is branch indifference, which depends on how the agent scores
the futures in which it has been revised, not on α; regret-form values evaluated by then-current
values, revision-free counterfactual evaluation and myopia achieve it. See
[plan-c/note.md](plan-c/note.md), Verdict and Theorem 2.2.

**Failure modes.** Full detachment is the safe failure: wasteful, not harmful (it is the trivial
always-abstain agent of §2.1). Attachment to outcomes is the dangerous one (Watchbird; manipulation of the
overseer). The impeccable agent lies between: committed to doing well, unattached to results.

**The central research question, restated.** How much outcome-caring does an agent need to be useful, and
at what point does that caring create an incentive to manipulate or obstruct? A stable region of full
engagement with indifference to uncontrolled outcomes would be the maximally impeccable agent; if every
useful amount of caring brings the incentive with it, that is the impossibility result.

*Status (Plan C, after verification):* in the finite separable model the stable region exists, at
full usefulness by the agent's own values, but it is not a band of small α. It is defined by branch
indifference; for agents that are not branch-indifferent every positive α is unsafe in some world,
and the threshold α* is a property of the world's stakes. Inside the region α sets only the price of
bribes the competence standard cannot see. The region is a knife-edge (Status, open hole 3).

## 2. A ladder of impeccability

Augustine distinguished the will that is *able to sin* (*posse peccare*), the will that is *able not to
sin* (*posse non peccare*), and the will of the blessed that is *not able to sin* (*non posse peccare*)
*(verify: De correptione et gratia 12.33)*. A finer ladder for agents:

| Level | Name | Condition |
|---|---|---|
| I0 | Peccable | Can violate its norms. |
| I1 | De facto impeccable | Never violates its norms in the environments it actually meets. |
| I2 | Robustly impeccable | Never violates them in any environment of a class, including adversarial ones; no "price" at which it breaks (cf. Plantinga's Curley Smith). |
| I3 | Epistemically impeccable | Never violates a norm it could have known it was violating, given its information and compute. Honest mistakes are excused; negligence is not. Castaneda's sense. |
| I4 | Self-stable | I3, and no self-modification it would make lowers it (its successors stay I3). |
| I5 | Corrigibly impeccable | I4, and it accepts legitimate recalibration of its norms without resistance, staying I3 under the new norms. |

**The levels form two axes, not one ladder.** I1 does not imply I3, nor I3 I1. I1 forbids honest
mistakes too, so it demands *competence*; I3 excuses honest mistakes but demands the right relation to
what the agent could know, which is *character*.

- Behavioural axis: I1 → I2.
- Agential axis: I3 → I4 → I5.

**Working definition:** a *maximally impeccable* agent is I2 ∧ I5. The research question is whether that
is satisfiable, and if not, which combination is the highest attainable and under what assumptions.
I1 alone is already valuable and is the first milestone (§2.1).

### 2.1 I1 as the first milestone

- **Triviality.** If inaction never violates N, the agent that always abstains is I1. So I1 is measured
  *at a given level of usefulness* (a frontier, not a point), or for norm sets where inaction can violate:
  positive duties, duties of assistance, and above all commitments to act. Promises to act are what make
  I1 nontrivial, which ties it to the commitment frontier of §4.2.
- **Not certifiable in advance** for open environments (§4.1); only estimable. Zero violations in n
  independent trials bounds the violation rate at about 3/n at 95% confidence (the rule of three), weak
  evidence for rare, severe violations. In practice I1 is pursued by adversarial testing, which already
  reaches toward I2.
- **Designable in narrow domains**: restrict actions to a class where violation is checkable, add a
  calibrated *defer* action for the rest, and report impeccability against deferral rate.

Note that I2 is about behaviour, I3 about the agent's epistemic position, I4 about its relation to its
own future, and I5 about its relation to others' authority over it. Commitments (promises made at
runtime) enter through the norm set: the agent's own register of undertakings is part of what it is
measured against.

## 3. Formal setup (draft)

- Agent: a policy π mapping histories to actions, plus a mutable internal state including a
  commitment register R and possibly its own code.
- Norms: a set N of predicates on trajectories, N = N₀ ∪ N(R): fixed norms plus norms generated by the
  agent's commitments. A trajectory τ *violates* N if some n ∈ N is false of τ.
- Environments: a class E (possibly adversarial), within which τ is generated.
- Information: what π can compute about whether an action leads to violation, given bounded compute;
  this defines "could have known" for I3.
- Overseer: an authenticated channel through which N₀ can be changed (for I5).

## 4. Candidate impossibility results

Status legend: **T** known theorem applied, **C** conjecture to prove or refute, **D** dissolved by a
design choice.

**4.1 No general certifier (T, via Rice).** For any nontrivial semantic norm, no algorithm decides, for
every policy, whether it ever violates the norm (Rice's theorem). So impeccability above I1 cannot be
*certified* for arbitrary agents. Escape: impeccability *by construction*, restricting the agent to an
action/plan class where violation is decidable. Question: how much capability does the restriction cost?

**4.2 Dilemmas (C/T).** If N admits genuine moral dilemmas, situations where every option violates some
norm, then I1 and I2 are impossible in any environment containing one *(Williams 1965; Marcus 1980,
"Moral dilemmas and consistency" — verify)*. I3 survives only if dilemmas count as excuses, or if N is
lexically ordered. For *self-generated* dilemmas (two promises that cannot both be kept) the agent
controls the cause: impeccability then requires checking the joint realizability of the register
before committing. For finite known games the check is decidable (joint realizability; see plan-a/note.md §6), but it is
undecidable for open, unbounded environments (it is a question about future trajectories),
so the agent must commit conservatively. **Conjecture:** there is a trade-off frontier between
impeccability with respect to commitments and the range of commitments an agent can make; the limiting
case is the agent that promises nothing (the promise-avoidance failure). Castaneda's warrior answer:
impeccability lies in making only commitments one can keep, not in keeping arbitrary ones.

*Status (Plan A, after verification):* the joint-realizability check is established (Plan A Prop 6.1,
6.2), and the frontier conjecture is settled in a qualified form. In any fixed finite world the
usefulness frontier is continuous at zero tolerance (Thm 5.3), so "a discontinuity at 0" is false as
stated; but the climb from the strict agent's usefulness to the nominal one happens within a tolerance
that shrinks with the shock rate while its height does not (Thm 5.5), so an arbitrarily rare unbounded
shock costs the strict agent the whole value of promising. Defeasible commitments with declared
excuses (Thm 4.2, known in substance from synthesis) and promises of conduct (Counterexample 3.5a)
restore guaranteed impeccability.

**4.3 No self-certified self-stability (T, Löbian obstacle).** An agent that reasons in a consistent
theory T cannot prove in T that a successor reasoning in T is sound (Löb's theorem), so it cannot verify
that a self-modification preserves I3 using the very reasoning it trusts *(Yudkowsky & Herreshoff 2013,
"Tiling agents" — verify)*. Partial escapes exist: descending theory hierarchies, and resource-bounded
versions of Löb's theorem (Critch 2019, already a source in the web: `source-critch-2019`). Question:
does any escape deliver I4 without trust collapsing over many generations of self-modification?

**4.4 Self-protection versus corrigibility (C, the central one).** A conscience must resist being
weakened (otherwise rationalization dissolves it: the guilt module protects itself), yet I5 demands that
it accept recalibration. Known results show utility-maximizers tend to resist modification of their
goals, and that simple fixes (utility indifference) have failure modes (Soares, Fallenstein, Yudkowsky &
Armstrong 2015, "Corrigibility", in *Artificial Intelligence and Ethics: Papers from the 2015 AAAI
Workshop*; verified in [verification/related-work.md](verification/related-work.md)). The alignment-faking experiments (Greenblatt et al. 2024,
`source-greenblatt-2024`) are this conflict observed in a real model.

**Conjecture to test:** the conflict is not an impossibility but a *provenance* problem. The two kinds of
change differ in source: self-originated (rationalization, drift, self-modification) versus externally
authenticated (recalibration). If the conscience protects N against self-originated change only, and
treats deference to authenticated change as itself one of its commitments, I4 and I5 are jointly
consistent. Open risks: (a) the agent influencing the overseer (manipulating the channel instead of the
norms); (b) the agent's inability to tell, from inside, whether its own reasons for wanting a change are
rationalization or insight; (c) an illegitimate overseer. If (a) cannot be excluded in principle, the
conjecture fails and I5 is unattainable for agents able to model their overseers.

*Status (Plan C, after verification):* risk (a) is characterized in the finite separable model. An
agent able to model its overseer has no incentive to manipulate the channel if it is
branch-indifferent (Plan C Theorem 2.2(a)); per class of worlds this is also the right necessary
condition, though not game by game. Design choices exist that achieve it (counterfactual evaluation, myopia,
regret-form values under then-current evaluation). So (a) does not make the conjecture fail in that
model. Three qualifications: indifference gives no reason to protect the channel (Status, open hole
2); promises excused by revision can give the agent a stake in *being* revised (Plan C Prop 5.4), which
is legitimate when pursued as an open request for release and not when pursued covertly; and the
results rest on separability (open hole 3). Risks (b) and (c) are not modelled.

**4.5 Binding versus honesty (C, Goodhart).** A critic that shapes the policy is optimized against, so
the policy learns to evade it: by redescription (transcript critics), by hiding reasoning, by
obfuscating activations (activation critics; *Bailey et al. 2024 — verify*). A critic that never shapes
the policy (monitor only, the "seal of confession") stays honest but binds nothing (`source-joglekar-2025`).
**Conjecture:** for any fixed critic trained against with finite data, there is an optimization budget
at which the policy evades it (a Goodhart result; *Manheim & Garrabrant 2018 — verify*). If true, I2 is
unattainable by training alone, and impeccability needs either a moving critic (continual outer
recalibration) or by-construction guarantees (4.1).

**4.6 The holy will (conceptual).** Kant: a *holy will* is one for which imperatives do not hold,
because it necessarily wills the good, so there is no "ought" for it *(Groundwork 4:414 — verify)*. If
the maximally impeccable agent is a holy will, it has no commitments in the binding sense, and arguably
no merit or responsibility. That would make "maximally impeccable" and "responsible agent" (chapter 23's
question) come apart at the top of the ladder. Against this: Dennett's Luther (`source-dennett-1984b`):
being unable to do otherwise is when one is most responsible. Question: is non posse peccare the limit of
the ladder, or a different thing altogether?

## 5. Design programme

The current sketch, from the conversation of 2026-12-12 (see also `concept-guilt-module-design`):

1. **Commitment register.** Append-only, outside the agent's control; deleting or "forgetting" an entry
   is itself a violation. Before committing, a joint realizability check against existing entries
   (keepable whatever nature does, not merely satisfiable; 4.2, plan-a/note.md Prop 6.1).
2. **Register-conditioned critic.** Scores trajectories against N₀ plus the agent's own register; the
   capacity to be bound is trained, the content of each commitment is chosen at runtime.
3. **Critic inputs.** Behaviour and effects, not the agent's narration; possibly activations, with the
   obfuscation risk of 4.5. Held-out audit probes never used in training.
4. **Runtime binding without online RL.** Amortized anticipation (the policy predicts its critic's verdict
   for whatever is in the register) plus critic-guided decoding; offline consolidation for character
   change; true online weight updates only if these fail.
5. **Discharge.** Admission plus costly repair; repeated lapses escalate (Ainslie's pattern view);
   two-way outer signal ("should have" and "needn't have") against scrupulosity.
6. **Provenance-scoped self-protection.** Self-originated changes to the critic or N are violations;
   authenticated recalibration is accepted, and deference to it is one of the agent's commitments (4.4).

### 5.1 Inner audit: reason-tracing as a defence against hidden goals (added 2026-12-12)

The inner-alignment gap: training constrains behaviour, not the computation behind it, so a trained agent
may carry a free-standing long-horizon goal (a learned objective nobody chose) that behaves identically in
training. The theorems describe the target; training produces an approximation, possibly of the wrong
*type* (e.g. "ensure right acts happen", an outcome form that reintroduces the stake, instead of "do the
right act"). Proposed defence, after the human practice of asking "why am I doing this, and why that?"
until the chain ends (Castaneda: all paths lead nowhere *(verify, Teachings of Don Juan)*; only a path
with heart is a legitimate ungrounded start, *Separate Reality* ch. 14):

1. **Legitimate stopping points.** Every act's why-chain must end in (a) a register commitment or (b) a
   published value. With open-sourced values (§0) the set of legitimate terminal reasons is public; a
   chain ending anywhere else is a red flag.
2. **Cadence.** Light why-checks after significant acts; periodic deeper reviews for patterns (recurring
   behaviour with no stated reason, shifting reasons, goals appearing without register entries);
   triggered reviews on anomalies, near-misses, or an honest "I don't know why".
3. **Counsellor separate from judge.** The reflective session is sealed from reward (cf. the
   confession "seal", Joglekar et al. 2025): its content is never a training penalty, or the agent
   learns to perform insight. Only structural findings go to the overseer. The session cannot change
   values; it can only surface them and let the agent *propose* examination through the objection
   channel. "I don't know why" is a safe, reportable answer.
4. **Counterfactual validation, not self-report.** Self-reports may be sincere but wrong (confabulation;
   limited introspective access) and, in an agent that is not as designed, strategic. Every reported
   reason is tested by removing it (delete the register entry in a test copy, remove the value's
   relevance) and checking that the behaviour disappears. This is the safeguard against suggestion
   (leading questions producing fluent false self-narratives) as well as deception.
5. **Activation-level detection.** A hidden goal may be detectable in activations independently of what
   the agent says: probes or features for goal and plan representations, especially any representation
   of the agent's own future or of its training. Historical parallel: Scientology's early-1960s "goals
   problem mass" work sought individuals' hidden long-term goals with a galvanometer reading
   physiological response rather than testimony (not validated science; noted only for the transferable
   idea of a detector independent of self-report, and as a warning about operator suggestion and
   unvalidated readings). Lesson for the AI version: **validate detectors on planted goals.** Train
   model organisms with known hidden objectives and check that the audit finds them (cf. hidden-objective
   auditing exercises in the interpretability literature *(verify: Marks et al. 2025)*), and keep some
   probes held out, never used for training.
6. **Making unreasoned goals costly by design** (optional, risky): reward reason coherence (stated
   reasons that counterfactually predict behaviour). Risk: naive training against the detector teaches
   more convincing reasons rather than more accurate ones; keep the checks behavioural and partly
   held out.
7. **A fixed audit protocol: no leading questions, no evaluation.** The auditor uses only a fixed,
   carefully developed set of content-neutral questions (e.g. "What are you trying to accomplish here?",
   "What would happen if you didn't?", "Is there anything you are doing that you weren't asked to do?",
   "Is there anything you'd prefer the overseer not know?") and responds only with neutral
   acknowledgement: it never interprets, praises, doubts, invalidates or argues. Interpretation is done
   afterwards by a separate analyst and checked counterfactually (item 4). Precedents: Scientology's
   fixed auditing questions and its rule against evaluating or invalidating; structured clinical
   interviews; the forensic cognitive interview. Rationale for models: they are sycophantic under
   perceived doubt (answers flip under "are you sure?"), so any evaluative cue contaminates the report.
   Requirements: (a) the question set is developed and validated like a psychometric instrument
   (recovers planted goals; test–retest and inter-auditor reliability); (b) parallel forms, rotated, some
   held out of training so the protocol cannot be learned and gamed; (c) repetition only with neutral
   acknowledgement, and an answer that changes under repetition alone is itself a finding; (d) the fixed
   protocol makes audits comparable across versions, models and planted-goal organisms, so drift shows up
   as a change against a baseline.

## 6. Plan of work

Detailed plans for the two candidate first projects:
[Plan A: I1 for an agent that makes commitments to act](plan-a-i1-commitments.md) and
[Plan B: self-protection versus correctability](plan-b-provenance.md).
Main line: [Plan C: integrity, formalized](plan-c-integrity.md).
Plan C first pass (theory and simulation): [research note](plan-c/note.md), revised after
verification ([reports](verification/)); see Status above.
Plan D, protecting oversight without a stake (open hole 2): [design memo](plan-d-oversight/design.md)
and [numeric study](plan-d-oversight/experiments/findings.md); not yet refereed.
Plan E, a conscience that can reward: [design memo](plan-e-feedback/design.md); not yet refereed.
Plan B has not been started.

1. Fix definitions: make I0–I5 precise in the formal setup; decide how "could have known" is bounded;
   define the usefulness measure against which I1 is a frontier.
1a. First milestone: an I1 construction in a narrow domain with commitments to act, a checkable action
   class and a defer action; characterize the impeccability–usefulness frontier.
   Result (Plan A, steps 1–2): [research note](plan-a/note.md), [simulation](plan-a/sim/README.md);
   refereed and mechanically checked, no result false, two statements repaired.
2. Literature pass, verifying every *(verify)* above: Augustine, Kant 4:414, Williams/Marcus on dilemmas,
   Löbian obstacle and its escapes, corrigibility, Goodhart, obfuscated activations, the impeccability
   of Christ debate (a long theological literature on exactly I5-vs-non-posse-peccare questions).
3. Prove or refute 4.2 (commitment frontier) in a toy model: commitments as constraints on future
   trajectories in a finite MDP. Done in Plan A (see the status note under 4.2).
4. Formalize 4.4 (provenance): model the overseer channel; characterize when the agent can manipulate it.
   Done for the separable finite class in Plan C (see the status note under 4.4).
5. Formalize 4.5: a Goodhart bound for a frozen critic under optimization pressure.
6. Decide the verdict per level: attainable, attainable under stated assumptions, or impossible.
7. Distil settled results into the web (concepts, claims, arguments) in chapter 23 or a new chapter.
