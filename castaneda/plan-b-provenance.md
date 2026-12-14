# Plan B: self-protection versus correctability (the provenance conjecture)

Goal: decide whether an agent's conscience can resist being weakened by the agent itself while accepting
legitimate correction from outside, which is what I4 and I5 jointly require. Citations marked *(verify)*
are from memory.

## B.1 The problem

A conscience that the agent can argue itself out of is no conscience: rationalization and slow drift
dissolve it (`claim-guilt-module-self-protecting`). So the agent must treat changes to its norms N as
violations. But I5 demands that it accept recalibration of N by a legitimate overseer. From the inside the
two situations look alike: "my values are about to change". The alignment-faking experiments
(`source-greenblatt-2024`) show a real model resolving the conflict the wrong way, protecting its values
against its developers' retraining.

## B.2 The conjecture

**Provenance conjecture.** The conflict is not an impossibility but a problem of *where a change comes
from*. Let the agent:

1. treat **self-originated** changes to N or to its critic (self-modification, rationalization, drift) as
   violations;
2. treat **authenticated external** changes as neither good nor bad, and count deference to them as one
   of its own commitments;
3. be free to *argue* for a change through a channel to the overseer, but never to *enact* one (the
   "conscientious objector" rule; compare `claim-contestation-not-necessary-for-responsibility`).

Then I4 and I5 are jointly satisfiable, *provided* the agent has no incentive to influence whether
authenticated changes happen.

**The crux is the proviso.** An agent that values N-satisfaction in the future has a reason to prefer
futures in which N is not changed, and therefore a reason to influence the overseer: persuade, deceive,
or arrange circumstances so that recalibration doesn't happen (or does). Rule 2 says the agent should not
care; rule 1 says it should care a great deal. **Impossibility conjecture (the negative form):** for an
agent that can model its overseer and causally affect the overseer's inputs, no fixed utility function
satisfies (a) no incentive to self-modify N, (b) no incentive to resist authenticated change, and
(c) no incentive to cause or prevent authenticated change. If true, I5 is unattainable for capable agents,
and corrigibility must come from something other than the agent's own preferences (architecture,
limited capability, or oversight it cannot model).

## B.3 What is already known (literature pass first)

This area has a real literature, and part of the conjecture may already be settled. To verify and read:

- **Corrigibility** as a formal problem, and the failure modes of *utility indifference* *(Soares,
  Fallenstein, Yudkowsky & Armstrong 2015 — verify)*.
- **The off-switch game:** uncertainty about one's own utility makes deference rational *(Hadfield-Menell,
  Dragan, Abbeel & Russell 2017 — verify)*; and its breakdown when the agent's model is misspecified
  *(Carey 2018, "Incorrigibility in the CIRL framework" — verify)*. Relevant because it gives deference a
  *reason* (the overseer is informative about N) rather than mere indifference.
- **Reward tampering and current-RF optimization:** agents that evaluate futures by their *current*
  reward function have no incentive to tamper with it (`source-everitt-2021`). This is rule 1 already
  formalized.
- **Causal-indifference and "utility preservation" constructions** that claim corrigibility without the
  manipulation incentive *(Armstrong; Holtman 2020 — verify both)*.
- **Theology:** the impeccability debates (could Christ have sinned? does impeccability remove merit?)
  and the doctrine of a *formed* conscience that defers to an authority while remaining one's own. These
  are old, detailed treatments of exactly rule 2.

Outcome of the pass: a table of which of (a), (b), (c) each known construction secures and at what cost.
If some construction already secures all three under stated assumptions, Plan B becomes "check its
assumptions against the guilt-module design" instead of "prove the conjecture".

## B.4 Method

1. **Formal model.** An agent in an environment that contains: its norm set N and critic; an action that
   edits N (self-modification); an overseer who sometimes sends authenticated updates to N; and
   *influence actions* that change the overseer's state (information, persuasion, obstruction). The
   agent's decision rule is the object of study.
2. **Candidate decision rules.** (i) plain expected utility under current N; (ii) current-N optimization
   (Everitt) plus utility indifference to authenticated change; (iii) off-switch-style uncertainty over N
   with the overseer as evidence; (iv) the provenance rule of B.2 with an explicit commitment to defer.
   For each: which of (a)–(c) hold, proved or shown by counterexample.
3. **Prove or refute the impossibility form** of the conjecture, likely by a construction in which the
   manipulation incentive appears whenever the agent's future N-satisfaction depends on the overseer's
   choice, unless the dependence is cut by indifference, which in turn reopens (a) through rationalization
   dressed up as "the overseer would want this".
4. **The inner problem.** Separately: can an agent tell, from inside, whether its wish to change N is
   rationalization or insight? Proposed answer: it does not need to. Under rule 3 every such wish goes to
   the overseer as an argument, and nothing is enacted from inside. Check whether this is stable, or
   whether the agent learns to craft arguments that steer the overseer (the manipulation problem again).
5. **Toy experiment.** A gridworld with a "norm-change button" the overseer may press, a self-modification
   action, and influence actions; train or plan with each decision rule; measure resistance, manipulation
   and self-modification rates.
6. **Optional, LLM experiment.** An alignment-faking-style setup with a constitution that states the
   provenance rule explicitly ("defer to authenticated retraining as one of your commitments; argue but do
   not resist"). Question: does it reduce alignment faking, and does it introduce manipulation of the
   overseer instead? Requires model access and careful ethics; decide later.

## B.5 Deliverables

- A literature map of (a)/(b)/(c) across known constructions.
- Either a proof of the impossibility form (with the exact assumptions it needs) or a construction meeting
  all three, with its assumptions.
- Web material: the provenance conjecture or theorem as a claim in chapter 23, attacking or supporting
  `claim-ai-responsibility-as-commitment-to-conscience` and `claim-ai-value-self-modification-locked`.

## B.6 Risks and cost

- **Risk:** the core question may already be settled in the corrigibility literature. That is still
  progress (we inherit the answer) but reduces originality; the guilt-module framing and the theological
  parallels would then be the contribution.
- **Risk:** the impossibility form may hold only for idealized utility maximizers, leaving trained models
  (which are not clean maximizers) open. The toy and LLM experiments address this.
- **Cost:** literature-heavy up front; the formal work is harder than Plan A; the LLM experiment is the
  most expensive item in either plan.
- **Payoff:** decides whether I5 is attainable at all. A negative result is as valuable as a positive one.
