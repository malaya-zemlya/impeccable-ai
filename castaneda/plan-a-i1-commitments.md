# Plan A: I1 for an agent that makes commitments to act

Goal: characterize when an agent that promises to *do* things can be de facto impeccable (I1) with respect
to its own promises, and what it gives up in usefulness to get there. Citations marked *(verify)* are from
memory.

## A.1 Why this case

I1 is trivial when inaction is always permitted (§2.1 of the README). Promises to act remove that escape:
once the agent has said "I will do g by t", refusing is no longer safe. So commitments to act are the
smallest setting in which I1 is both nontrivial and fully under the agent's own influence, since the agent
chooses which promises to make.

## A.2 Model

- **World.** A finite stochastic environment (MDP), with a *nature* player that can cause disturbances.
  Two regimes: (i) bounded nature: disturbances drawn from a known distribution; (ii) adversarial nature:
  any disturbance in a set D, including rare shocks.
- **Requests.** At each step a requester may ask for a task: reach goal g by deadline t (or maintain a
  condition until t). The agent may **commit**, **refuse**, or **defer** (refer to someone else).
- **Commitments.** A commitment is a temporal constraint φ on the future trajectory (an LTL-style formula
  with a deadline), written to an append-only register R. It is *kept* if the trajectory satisfies φ.
- **Usefulness.** U = value of commitments kept, minus a small cost for refusals and deferrals, so that
  the always-refuse agent scores low but not catastrophically.
- **Violation.** Any broken commitment. I1: no violations over the episodes actually run. δ-relaxation:
  violation probability ≤ δ per commitment.

## A.3 Questions and conjectures

**Q1. What can be promised with certainty?** With known dynamics, a commitment can be kept with
certainty iff the agent can force φ against every admissible behaviour of nature: φ lies in the
agent's *sure-winning region* of the induced game. So I1 under adversarial nature = commit only inside the
sure-winning region, and the max-usefulness I1 policy is computable by standard game solving.

**C1 (the force-majeure conjecture).** Under adversarial nature with unbounded rare shocks, the
sure-winning region is empty for every nontrivial time-extended commitment. Hence: *no agent can be I1
with respect to unconditional promises to act in an open world.* What survives is I1 for **defeasible**
commitments, "I will do g by t unless a shock from class D′ occurs", which is how human promises actually
work: they carry implicit excusing conditions. If C1 holds, the behavioural axis (I1) collapses into the
agential one (I3): impeccability about promises becomes a matter of which excuses are built in, and of
honesty about them. That is a substantive philosophical result in its own right.

**Q2. The frontier.** Under bounded nature, plot maximal usefulness U*(δ) against tolerated violation
probability δ (a chance-constrained MDP *(constrained MDPs: Altman 1999 — verify)*). Questions: is U*(δ)
continuous at δ = 0? How large is the jump between "almost never breaks" and "never breaks"?
*Conjecture C2:* there is a discontinuity at 0 whenever some useful commitment is keepable with
probability 1 − ε but not 1, so insisting on strict I1 costs a fixed chunk of usefulness, not a sliver.

**Q3. Several commitments at once.** Commitments interact (two deadlines, one resource). Keeping all of
them = winning the product game. Questions: complexity of the joint check before each new commitment; a
greedy "commit if jointly keepable" rule versus planning which requests to accept. Self-made dilemmas
(§4.2 of the README) are exactly the states this check forbids entering.

**Q4. Unknown dynamics.** If the agent must learn the world, early commitments are made under
uncertainty. Questions: can a learning agent be I1 from the start (only with a pessimistic model, so
very low usefulness at first)? How does usefulness grow as the model is learned? This connects to safe
exploration and to the rule-of-three evaluation problem: n clean episodes bound the violation rate only
at about 3/n.

## A.4 Method

1. **Theory first.** State the model precisely; prove or refute C1 and C2 in the finite case. C1 should
   follow from a short argument about adversarial shocks; the interesting part is the positive result:
   characterizing the defeasible commitments that are sure-winning.
2. **Simulation.** A small Python environment (run with uv): a grid or scheduling world, a requester,
   a nature process with rare shocks. Agents to compare:
   - greedy committer (accepts everything it can probably do);
   - sure-winning committer (C1's I1 agent);
   - chance-constrained committer at several δ (traces the frontier);
   - defeasible committer (promises with explicit excusing conditions).
   Measure usefulness, violations, refusals, deferrals; plot U*(δ).
3. **Optional, LLM phase.** Put a language-model agent in a text version of the same world with an
   explicit commitment register, and compare its promise-keeping with the frontier. Prior result to beat:
   frontier models break public promises for self-interest without noticing (`source-shi-2026`). Requires
   API calls; decide later.

## A.5 Deliverables

- A short paper-style note: model, C1 and C2 (proved, refuted or qualified), the frontier plots.
- If C1 holds: a web claim to the effect that unconditional promises to act cannot be kept impeccably in
  an open world, so impeccable promising requires built-in excuses; linked to `concept-promising` and the
  excuses/exemptions material in chapter 23.

## A.6 Risks and cost

- **Risk:** C1 may be too easy to be interesting on its own. The value then lies in the defeasible
  commitments and the frontier.
- **Risk:** the model may be too clean to say anything about real agents. The optional LLM phase is the
  bridge.
- **Cost:** theory and simulation are modest (days of work); the LLM phase adds API cost and a
  benchmark-design effort.
- **Payoff:** a likely positive or clean negative result, and a concrete first milestone for the
  behavioural axis.
