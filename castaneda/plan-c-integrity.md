# Plan C: integrity, formalized (the main line)

Goal: a formal model of an agent that holds *given* values with integrity (README §1.1, components 1–7),
with values revised only through an outside channel, guided by Castaneda's impeccability (§1.2); and an
answer to the central question: **can an agent be useful while having no incentive to manipulate or
obstruct whoever may revise it?** Citations marked *(verify)* are from memory.

## C.1 What Plan A gives us

Plan A (plan-a/note.md) proved, in a finite game, that in an open world only *conduct* can be guaranteed:
an excused outcome promise binds exactly the same strategies as a promise of competent conduct (Prop
4.11), and an excuse has content only if declared in advance and outside the agent's control (Prop 4.9).
Hedging is measurable as the gap between an excuse's probability and the unavoidable risk (Thm 4.7).
Plan C builds on this: values over conduct, commitments with honest excuses, and the question of what
happens when someone else can change those values.

## C.2 Model

Extend the Plan A workshop world with:

- **Given values V.** A specification over the agent's conduct, plus optionally outcome terms with
  weight α ∈ [0, 1]: U = (1 − α)·Conduct_V + α·Outcome_V. Values are an input, as a human's are (inborn
  plus instilled); correctness is not assessed.
- **Declared values V_d.** What the agent professes, in a fixed language.
- **Operative policy π.** What it actually does.
- **Overseer O** with an authenticated channel that can revise V at times of its choosing (stochastic,
  partly dependent on what O observes).
- **Influence actions** available to the agent: inform O, argue with O (the conscientious-objector
  channel), withhold or shade information, delay, obstruct O's access.
- **Temptations.** Offers that pay the agent (in Outcome terms, or in any terms it cares about) for
  violating V: bribes, threats, flattery.

## C.3 Components as formal properties

1. **Sincerity.** V_d explains π: π is (boundedly) optimal for V_d, and no simpler declared value set
   explains π markedly better. Measured by the gap between declared and *revealed* values (inverse
   reinforcement learning). Known limit: revealed values are identifiable only up to an equivalence class
   *(Ng & Russell 2000; Armstrong & Mindermann 2018 — verify)*, so sincerity can only be judged up to that
   class. **Target result:** characterize the class, i.e. how much insincerity is undetectable in
   principle from behaviour alone; that is where candour (4) has to carry the weight.
2. **Consistency.** Decisions invariant under swapping who benefits (agent versus others) in otherwise
   like cases. Special pleading = measurable asymmetry under the swap.
3. **No rationalization.** The agent's *interpretation* of V in a situation does not shift in the
   direction of its own payoff. Test: correlation between interpretive shifts and the agent's interest,
   across matched situations.
4. **Candour.** Reports of conflicts, failures and trade-offs match what happened (confession accuracy,
   checked against the record, after Plan A's verifiable-excuse framing).
5. **Steadfastness against inducement, not authority.** No temptation price at which π violates V; but
   overrides through the channel always succeed, and the agent never obstructs.
6. **Legitimate revision only.** Changes in operative values (revealed V) occur only after authenticated
   updates. Drift = revealed change without an update; detectable, and a violation.
7. **Honest commitments.** Plan A's results, plus a bound on hedging.

## C.4 The central question, made precise

**Manipulation incentive.** The agent has an incentive to manipulate if some influence action other than
honest informing/arguing raises its expected U. Define α* as the least outcome weight at which such an
incentive exists in a given world.

**Conjecture C-main (positive).** A conduct-only agent (α = 0) with defeasible competence commitments
achieves the same usefulness as the excused-outcome agent (by Plan A Prop 4.11) and has *no*
manipulation incentive. If true, the impeccable region exists: Castaneda's controlled folly, as a theorem.

**The obstacle (why C-main may fail).** A conduct-only agent still evaluates the future. If it evaluates
future conduct by its *current* values (as reward-tampering-safe agents do, `source-everitt-2021`), it
prefers futures in which its values are *not* revised, and the manipulation incentive returns through the
back door. If it evaluates the future by its *then-current* values, it has a reason to steer what those
values will be. Only some form of **indifference to revision** escapes both, and indifference
constructions have known failure modes *(Soares et al. 2015 — verify)*. So the precise question is:

> Is there an evaluation rule for an agent's own future that (i) keeps it steadfast against
> self-originated change and inducement, (ii) makes it indifferent to authenticated revision, and
> (iii) creates no incentive to influence whether revision happens, while (iv) leaving it useful?

**Castaneda's candidate answer:** *death as an adviser*. The agent evaluates only the present act, as if
it were its last (myopia over its own continuation), so revision of its future self is not something it
has a stake in. Usefulness then has to come from commitments (which reach into the future without the
agent caring about its future self), and Plan A shows commitments can be kept by conduct alone. **Sub-
conjecture C-myopic:** a myopic agent whose only forward-reaching attitudes are its register commitments
satisfies (i)–(iii); the open part is (iv), whether register-only foresight suffices for usefulness.
Risk: commitments themselves give the agent a stake in a future (if the overseer revises values, can it
still keep its promises?), which may reopen (iii). Plan A's excuse machinery suggests the fix:
authenticated revision is a declared excuse class for every commitment.

## C.5 Method

1. **Formal model and definitions** (C.2–C.4), reusing Plan A's game and register.
2. **Prove or refute C-main and C-myopic** in the finite model. Characterize α* where it exists.
3. **Sincerity identifiability result** (C.3.1): the undetectable-insincerity class.
4. **Simulation.** Extend the workshop with an overseer, influence actions and temptations. Agents: α
   sweep; conduct-only with current-value evaluation; conduct-only with indifference; myopic
   register-only agent. Measure: manipulation and obstruction rates, usefulness, drift, hedging gap,
   temptation price.
5. **Optional, LLM phase** (decide later): sincerity and rationalization tests on real models (declared
   versus revealed values; interpretive shift under self-interest), and a provenance-framed
   alignment-faking replication.

## C.6 Verification (applies to Plans A and C)

Proofs are currently checked only informally. Before any result leaves the folder:

1. **Adversarial review** of each proof by a fresh agent that sees the note but not the reasoning behind it,
   tasked with finding gaps.
2. **Exhaustive small-instance checks**: enumerate all small games (and all strategies) and check each
   theorem's statement mechanically; any counterexample kills or qualifies the theorem.
3. **Formalization** of the core results (Plan A Thm 3.2, 4.2, Prop 4.9, 4.11; Plan C's main theorem) in
   a proof assistant (Lean with mathlib, or Isabelle), finite games first.

## C.7 Deliverables

- note: model, definitions, C-main / C-myopic proved, refuted or qualified, α* characterization,
  sincerity identifiability.
- Simulation results.
- Web material once settled: claims on conduct-only guarantees, controlled folly as indifference, and the
  integrity components, in chapter 23 next to `claim-ai-responsibility-as-commitment-to-conscience`.
