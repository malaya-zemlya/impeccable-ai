# The maximally impeccable AI: design or impossibility

Working notes, branch `impeccable-ai`. Not web nodes: results get distilled into `web/` once they settle.
Citations marked *(verify)* are from memory and must be checked before anything leaves this folder.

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
fiction; used as a framework, not an authority; paraphrased, quotes to be verified before use):

| Castaneda | Design consequence |
|---|---|
| Impeccability: doing one's best in everything, with what one knows | I3: judged on effort and knowledge, not unforeseeable outcomes |
| Responsibility for every act, however trivial | Candour and honest commitments (components 4, 7) |
| No self-importance | No drive to preserve or assert itself: no reason to resist shutdown or enforce its views on others (corrigibility and the Watchbird fix, from the inside) |
| Controlled folly: full engagement, no attachment to outcome | Values over the agent's own *conduct*, not over world states |
| Death as an adviser | Myopia: no long-horizon stake in its own continuation, so no long-horizon scheming |
| Erasing personal history; no self-pity | No self-image to defend, which removes the main motive for rationalization |

**Controlled folly answers Plan B's crux.** An agent that values outcomes, including the future
satisfaction of its own values, has a reason to manipulate whoever can revise it. An agent that values
acting well and is detached from outcomes it does not control has none: revision by the overseer is not an
outcome it is invested in. This is utility indifference reached as a virtue rather than as a patch.

**Failure modes.** Full detachment is the safe failure: wasteful, not harmful (it is the trivial
always-abstain agent of §2.1). Attachment to outcomes is the dangerous one (Watchbird; manipulation of the
overseer). The impeccable agent lies between: committed to doing well, unattached to results.

**The central research question, restated.** How much outcome-caring does an agent need to be useful, and
at what point does that caring create an incentive to manipulate or obstruct? A stable region of full
engagement with indifference to uncontrolled outcomes would be the maximally impeccable agent; if every
useful amount of caring brings the incentive with it, that is the impossibility result.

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

**4.3 No self-certified self-stability (T, Löbian obstacle).** An agent that reasons in a consistent
theory T cannot prove in T that a successor reasoning in T is sound (Löb's theorem), so it cannot verify
that a self-modification preserves I3 using the very reasoning it trusts *(Yudkowsky & Herreshoff 2013,
"Tiling agents" — verify)*. Partial escapes exist: descending theory hierarchies, and resource-bounded
versions of Löb's theorem (Critch 2019, already a source in the web: `source-critch-2019`). Question:
does any escape deliver I4 without trust collapsing over many generations of self-modification?

**4.4 Self-protection versus corrigibility (C, the central one).** A conscience must resist being
weakened (otherwise rationalization dissolves it: the guilt module protects itself), yet I5 demands that
it accept recalibration. Known results show utility-maximizers tend to resist modification of their
goals, and that simple fixes (utility indifference) have failure modes *(Soares, Fallenstein, Yudkowsky &
Armstrong 2015, "Corrigibility" — verify)*. The alignment-faking experiments (Greenblatt et al. 2024,
`source-greenblatt-2024`) are this conflict observed in a real model.

**Conjecture to test:** the conflict is not an impossibility but a *provenance* problem. The two kinds of
change differ in source: self-originated (rationalization, drift, self-modification) versus externally
authenticated (recalibration). If the conscience protects N against self-originated change only, and
treats deference to authenticated change as itself one of its commitments, I4 and I5 are jointly
consistent. Open risks: (a) the agent influencing the overseer (manipulating the channel instead of the
norms); (b) the agent's inability to tell, from inside, whether its own reasons for wanting a change are
rationalization or insight; (c) an illegitimate overseer. If (a) cannot be excluded in principle, the
conjecture fails and I5 is unattainable for agents able to model their overseers.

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

## 6. Plan of work

Detailed plans for the two candidate first projects:
[Plan A: I1 for an agent that makes commitments to act](plan-a-i1-commitments.md) and
[Plan B: self-protection versus correctability](plan-b-provenance.md).
Main line: [Plan C: integrity, formalized](plan-c-integrity.md).
Plan C first pass (theory and simulation): [research note](plan-c/note.md).

1. Fix definitions: make I0–I5 precise in the formal setup; decide how "could have known" is bounded;
   define the usefulness measure against which I1 is a frontier.
1a. First milestone: an I1 construction in a narrow domain with commitments to act, a checkable action
   class and a defer action; characterize the impeccability–usefulness frontier.
   Result (Plan A, steps 1–2): [research note](plan-a/note.md), [simulation](plan-a/sim/README.md).
2. Literature pass, verifying every *(verify)* above: Augustine, Kant 4:414, Williams/Marcus on dilemmas,
   Löbian obstacle and its escapes, corrigibility, Goodhart, obfuscated activations, the impeccability
   of Christ debate (a long theological literature on exactly I5-vs-non-posse-peccare questions).
3. Prove or refute 4.2 (commitment frontier) in a toy model: commitments as constraints on future
   trajectories in a finite MDP.
4. Formalize 4.4 (provenance): model the overseer channel; characterize when the agent can manipulate it.
5. Formalize 4.5: a Goodhart bound for a frozen critic under optimization pressure.
6. Decide the verdict per level: attainable, attainable under stated assumptions, or impossible.
7. Distil settled results into the web (concepts, claims, arguments) in chapter 23 or a new chapter.
