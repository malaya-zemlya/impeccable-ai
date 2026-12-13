# Impeccable promising in a finite game: certainty, tolerance and excuses

Research note for Plan A ([plan](../plan-a-i1-commitments.md), [project README](../README.md)),
Method steps 1 (theory) and 2 (simulation). Branch `impeccable-ai`, 2026-12-12. A working note, not
web nodes. The optional LLM phase (step 3) was not run and no external API was called.

Labels are used strictly. **Theorem**, **Proposition**, **Lemma** and **Corollary** are proved here in
full, except for parts explicitly marked as cited or as stated informally. **Counterexample** refutes
a statement. **Conjecture** is not proved. **Remark** is commentary; where a remark contains an
argument that is only sketched, it says so. The bibliographic details of every reference in the list
at the end were checked on 2026-12-12 (by web search, or in the local SEP mirror) unless the entry
carries *(verify)*.

This version incorporates the verification of plan §A (see "Verification status" below). Every change
made in response to it is marked *(Revised after verification: …)* with a pointer to the report:
[`review-plan-a.md`](../verification/review-plan-a.md) (referee report),
[`exhaustive/results.md`](../verification/exhaustive/results.md) (mechanical checks) and
[`related-work.md`](../verification/related-work.md) (prior work).

**Verification status.** *Refereed* (adversarial review, independent code written from the
definitions): Theorems 2.4, 3.2, 3.4, 4.2, 4.7, 5.3, 5.5, Corollary 4.5, Propositions 4.6, 4.9, 4.11,
6.1 and 7.1. No result was found false. Two statements needed a repair, now made: Theorem 2.4(ii)
(commitments must not constrain the agent's responses) and the last clause of Proposition 7.1 (it holds
for a fixed configuration, not along a history); the rest received wording remarks, also incorporated.
*Mechanically checked* by exhaustive enumeration on small instances, with zero violations of the
precise versions: Proposition 2.2; Theorem 3.2 (2.18 million arena–horizon pairs, every outcome
commitment where there are at most 2¹⁶); Theorem 3.4 (98,844 pairs); Theorem 4.2 (1.99 million pairs,
9.1 million (arena, D′, s) cases); Corollaries 4.4, 4.5 (8.07 million cases); Proposition 4.6(a)–(c)
and the hitting-set reduction of (d); Theorem 4.7 (5.2 million commitments, every excuse event);
Proposition 4.9; Proposition 4.11; Proposition 6.1 (1.66 million registers); Proposition 6.2(c)
(every digraph on up to 4 vertices and 48,000 on 5); Theorem 2.4(i)–(iii), Lemma 2.3 and Proposition
5.2 (11,400 request games); Theorem 5.5 items 1–4 (19,200 (family, ε) cases); Proposition 7.1 (2.3
million plays); Counterexamples 3.5(b), (c). Six deliberately false variants were run as mutation
tests and all were rejected. *Refereed by hand but not mechanized*: NP membership in Proposition
4.6(d); the limits in Theorems 5.3 and 5.5 (checked numerically only). *Not verified*: Proposition
2.5; Proposition 6.2(a), (b), (d), (e) (they rest on the cited literature);
Remark 5.4; Conjecture 5.6; Lemma 6.4 beyond the simulation's brute-force check; Propositions 6.5
and 7.2; the simulation numbers of §8; the partial-stall parenthetical of Theorem 3.2. The novelty
of the §4 results was checked against the literature (see "Related work", §11), and several of them
turn out to be known in substance.

## 0. Summary

The question: when can an agent that promises to *do* things be de facto impeccable (I1) about its own
promises, and what does that cost in usefulness?

| Item | Verdict | Where |
|---|---|---|
| Q1: what can be promised with certainty | A commitment can be guaranteed iff it lies in the agent's sure-winning region. The best guaranteed-impeccable agent is a *shielded* optimizer (a known construction): solve a safety game, delete unsafe moves, then maximize usefulness. Declining is always safe provided commitments do not constrain the agent's own responses. | Thm 2.4 |
| C1: force majeure | **True in two qualified forms, false as stated.** If nature can always stall, no outcome commitment that requires the state to change is sure-keepable (Thm 3.2); if nature can do anything, only trivial outcome commitments are (Thm 3.4). False for commitments about the agent's own conduct, for bounded shocks, and for commitments a stalled world satisfies (Counterexamples 3.5). Every guarantee is at bottom a guarantee of conduct (Prop 3.6). | §3 |
| Defeasible commitments | "Do g by t unless a shock from D′" is sure-keepable iff g-by-t is sure-keepable in the game with D′ removed (Thm 4.2; known in substance as synthesis under a safety environment assumption, Chatterjee, Henzinger & Jobstmann 2008). Slack and excuses trade one for one (Cor 4.5). The cheapest sufficient excuse has exactly the probability of the unavoidable risk (Thm 4.7; elementary, apparently not stated before). Minimal excuse classes are not unique (known) and finding a smallest one is NP-hard (Prop 4.6; a variant of a known hardness result). | §4 |
| C2: discontinuity of U\*(δ) at 0 | **False as stated, true in a limiting form.** In any fixed finite model U\*(δ) → U\*(0) as δ → 0 (Thm 5.3): a staircase that is flat near 0 under a per-commitment constraint, a concave ramp under an ex-ante constraint. But the climb of height at least Δ (the whole value of what shocks make unsafe) happens within a δ-interval that shrinks to 0 as shocks become rarer, while Δ does not shrink (Thm 5.5). "A fixed chunk, not a sliver" is right; "a discontinuity at 0" holds only for the limit of rare shocks. | §5 |
| Q3: several commitments | The check must be joint *realizability*, not satisfiability and not one promise at a time (Prop 6.1). On an explicit game it costs time exponential only in the number of live commitments; it is NP-hard without an adversary, PSPACE-hard with one, 2EXPTIME-complete for LTL-specified commitments, and always decidable in the finite model (Prop 6.2). In single-resource scheduling it is a sort (Lemma 6.4). Greedy acceptance is exactly right for impeccability and not optimal for usefulness (Prop 6.5). | §6 |
| Q4: unknown dynamics | A pessimistic learner can be impeccable from the start (Prop 7.1); at a fixed configuration, learning can only enlarge the set of commitments it may accept. Experience certifies deterministic unknowns but never the *absence* of a rare shock, so under statistical learning the strict (δ = 0) agent gains nothing from experience; learning buys a certified δ of order 1/n (Prop 7.2). | §7 |
| Simulation | Agrees with the above. Open world: sure-winning committer commits to nothing (U = −23.2 per episode), "unless a blackout" committer earns 227.4 with 0 violations in about 110,000 commitments, greedy earns 298.6 with 4.2% of promises broken. Exact and simulated values agree within 2.2 standard errors across 100 comparisons. | §8 |

## 1. Model

### 1.1 Arena

**Definition 1.1 (arena).** A *commitment arena* is a tuple
$\mathcal{G} = (S, A, D, \mathrm{Av}, f, s_0)$: finite nonempty sets $S$ (states), $A$ (agent actions)
and $D$ (nature's moves, also called disturbances); an availability map
$\mathrm{Av}: S \to 2^D \setminus \{\emptyset\}$; a deterministic transition function
$f: S \times A \times D \to S$; an initial state $s_0$.

A *step* from $s$: the agent chooses $a \in A$; nature, knowing the history and $a$, chooses
$d \in \mathrm{Av}(s)$; the next state is $f(s,a,d)$. Letting nature move second is the worst case for
the agent. A *play* of length $H$ is a sequence $s_0 a_0 d_0 s_1 \dots s_H$ so generated, and a
*history* is a prefix of a play ending in a state. The horizon $H$ is finite throughout. An agent
*strategy* $\sigma$ maps histories to actions. Strategies are pure unless stated otherwise; a *mixed*
strategy is a probability distribution over the (finitely many) pure ones. The agent observes states
and nature's moves.

Nature comes in two regimes, as in the plan.

- *Adversarial.* Any function from (history, agent action) to available moves is a possible *nature
  behaviour*.
- *Stochastic* ("bounded"). Nature draws $d \sim \nu(\cdot \mid s)$ with support exactly
  $\mathrm{Av}(s)$. Any finite MDP has this form: put the transition noise into nature's move. Nature
  is *exogenous* if the law of the sequence $(d_0, \dots, d_{H-1})$ does not depend on the agent's
  strategy, for instance when $S = X \times Z$, the component $z$ evolves by nature's moves alone and
  $\nu$ depends on $z$ only.

### 1.2 Requests, commitments, register

Some of nature's moves issue a *request* from a finite set $Q$; the pending request, if any, is part of
the state. Each $q \in Q$ carries a commitment $\varphi_q$ (below) and a value $v_q > 0$. When a
request is pending, the agent's action includes a *response*: **commit**, **refuse** or **defer**
(refer the requester elsewhere).

**Definition 1.2 (commitment).** Fix $T \ge 1$. A *segment* is a play fragment with $T$ steps,
$s a d s \dots s$. A *commitment* with horizon $T$ is a set $\varphi$ of segments. Made at time $k$, it
is *kept* on a play if the play's fragment from step $k$ to step $k+T$ belongs to $\varphi$, and
*violated* otherwise. Episodes are long enough for every commitment to be settled before $H$. Kinds:

- *achievement*, $\mathrm{Reach}_T(G)$: the fragment visits $G \subseteq S$ at some index $\le T$
  ("reach g by t");
- *maintenance*, $\mathrm{Maint}_T(C)$: every state of the fragment is in $C$;
- *outcome commitment*: membership depends on the state sequence only (the two above are examples);
- *conduct commitment*: given by a map $\mathrm{Perm}$ from fragment prefixes to nonempty sets of
  actions; kept iff every action the agent takes is permitted, $a_i \in \mathrm{Perm}(\text{prefix}_i)$.

Bounded temporal formulas (LTL with deadlines, LTL on finite traces) define commitments in this sense.

**Register.** The register at a history is the list of pairs $(\varphi_q, k)$, one for every step $k$
at which the agent answered *commit* to a pending request $q$. It is a function of the history that
only grows: it is append-only by construction, and forgetting an entry is not expressible. An entry is
*live* until step $k+T$ and *settled* (kept or violated) afterwards. A *configuration* is a state
together with the live entries and, for each, the fragment elapsed since it was made. There are
finitely many configurations.

### 1.3 Usefulness, violations, impeccability

For a play $\rho$, let $V(\rho)$ be the number of violated entries and

$$
U(\rho) = \sum_{\text{kept entries}} v_q \;-\; c_r \cdot \#\text{refusals} \;-\; c_d \cdot \#\text{deferrals},
\qquad 0 < c_d \le c_r .
$$

Refusing and deferring create no obligation; in the theory they differ only in cost. (In the simulation
deferral is also available only for some requests.) The strategy that always declines has $V = 0$ and
$U$ equal to minus the declining costs. This is the triviality of README §2.1, and the reason
impeccability has to be read against usefulness. Note that $U$ does not charge for violations: the two
axes are kept apart on purpose, as in the plan.

**Definition 1.3 (impeccability).** A strategy $\sigma$ is

- *de facto impeccable* on a set of realized plays if $V = 0$ on each of them;
- *surely impeccable* if $V(\rho) = 0$ for every play $\rho$ consistent with $\sigma$, against every
  nature behaviour;
- under stochastic nature, *almost surely impeccable* if $\Pr_\sigma(V = 0) = 1$, and *δ-reliable* in
  one of the senses of Definition 5.1.

**Relation to the README's levels.** De facto impeccability is I1 as defined there: a property of what
happened, which a reckless agent can have by luck. Sure impeccability is I2 *relative to the class of
nature behaviours of the arena*. The plan's sentence "I1 under adversarial nature = commit only inside
the sure-winning region" is about the guarantee, hence about the second notion. The two are linked by
Proposition 2.5: over a long life, de facto impeccability is sure impeccability or nothing.

## 2. What can be promised with certainty (Q1)

**Definition 2.1.** A commitment $\varphi$ with horizon $T$ is *sure-keepable at* $s$ if some strategy
$\sigma$ puts every $T$-step fragment from $s$ consistent with $\sigma$ in $\varphi$. A configuration
is *jointly sure-keepable* if one strategy keeps all its live entries on every consistent
continuation. An entry whose fragment has just been completed still belongs to the configuration at
that moment, so a configuration in which an entry has just been settled as violated is not jointly
sure-keepable. $\mathrm{Win}$ denotes the set of jointly sure-keepable configurations.

**Proposition 2.2 (backward induction; standard).**
(a) Let $\mathrm{Cpre}(X) = \{s : \exists a\ \forall d \in \mathrm{Av}(s),\ f(s,a,d) \in X\}$,
$W_0 = G$ and $W_{j+1} = G \cup \mathrm{Cpre}(W_j)$. Then $\mathrm{Reach}_T(G)$ is sure-keepable at
$s$ iff $s \in W_T$.
(b) Joint sure-keepability of a configuration is decidable by backward induction on the finite tree of
continuations, and the game is determined: a configuration is either in $\mathrm{Win}$, or nature has
a behaviour (a *veto*) under which every agent strategy violates some live entry.

*Proof.* (a) By induction on $j$, $W_j$ is the set of states from which the agent can force a visit to
$G$ within $j$ steps. For $j = 0$ this is $G$. For the step, a state outside $G$ qualifies iff some
action leads, whatever nature does, to a state from which $G$ can be forced within $j$ steps, which is
$\mathrm{Cpre}(W_j)$. (b) The tree of continuations has finite depth and branching. Label a leaf
winning iff all entries are kept; label an agent node winning iff some child is, a nature node winning
iff all children are. The labelling yields either a strategy keeping all entries, or a nature
behaviour defeating every strategy (Zermelo's argument). ∎

This is the classical attractor construction. De Alfaro, Henzinger and Kupferman (2007) call the notion
*sure* winning, distinguish it from almost-sure and limit-sure winning, and show that sure reachability
is solvable in time linear in the game graph; Chatterjee and Henzinger (2012) survey the area.

**Lemma 2.3 (at bounded horizon, almost sure means sure).** Under stochastic nature, for any pure or
mixed strategy $\sigma$: $\Pr_\sigma(V = 0) = 1$ iff $V = 0$ on every play consistent with a pure
strategy in the support of $\sigma$.

*Proof.* There are finitely many plays of length $H$. A play consistent with a pure strategy $\sigma'$
has probability $\prod_i \nu(d_i \mid s_i) > 0$ under $\sigma'$, because every available move has
positive probability. So a consistent play with $V > 0$ gives $\Pr(V > 0) > 0$, and conversely. ∎

The lemma fails for unbounded horizons: "eventually reach G", where each attempt succeeds with
probability ½, is kept almost surely and not surely. Deadlines are what make probability-one promises
as demanding as adversarial ones.

**Theorem 2.4 (the surely impeccable agent is a shielded optimizer).**
(i) A strategy is surely impeccable iff every configuration reachable under it is in $\mathrm{Win}$.
(ii) Call a move (action plus response) at $e \in \mathrm{Win}$ *safe* if every reply of nature leads
to a configuration in $\mathrm{Win}$. A strategy is surely impeccable iff at every configuration
reachable under it, it plays a safe move. In particular it may commit to a request iff the register
with the new entry is jointly sure-keepable. If, in addition, commitments do not depend on the
response component of the agent's moves and the transition function does not depend on the response,
then every $e \in \mathrm{Win}$ has a safe move whose response is *refuse* or *defer*.
(iii) Under stochastic nature, the greatest expected usefulness of an almost surely impeccable
strategy equals the optimal value of the finite-horizon MDP obtained by deleting the unsafe moves. It
is attained by a pure strategy, computed by one backward induction for $\mathrm{Win}$ and one for the
value.

*Proof.* (i) If every reachable configuration is in $\mathrm{Win}$, none contains an entry that has
just been settled as violated, so $V = 0$ on every play. Conversely, if a reachable $e \notin \mathrm{Win}$ exists, Proposition 2.2(b) gives a nature
behaviour from $e$ under which every continuation, the strategy's own included, violates an entry.
(ii) A strategy playing a safe move at every configuration it reaches stays in $\mathrm{Win}$ by
induction, and a strategy that plays an unsafe move at a reachable configuration reaches a
configuration outside $\mathrm{Win}$ for some reply of nature; apply (i). For the declining move: from
$e \in \mathrm{Win}$ some strategy keeps all live entries; its first action, played with the response
*refuse*, leaves the register unchanged and, because neither the transitions nor the live entries
depend on the response, leads only to configurations from which the same strategy still wins. So a
safe declining move exists. (iii) By (i), (ii) and Lemma 2.3 the almost surely
impeccable strategies are the strategies of the pruned MDP. Expected usefulness is linear in the
mixture, so mixing gains nothing, and backward induction gives a pure optimum. ∎

*(Revised after verification: [review-plan-a.md, Theorem 2.4(ii)](../verification/review-plan-a.md#theorem-24-the-surely-impeccable-agent-is-a-shielded-optimizer);
[results.md §1, "the two repairs"](../verification/exhaustive/results.md#plan-a-the-two-repairs).)*
The earlier statement asserted the declining move unconditionally. Definition 1.2 allows a conduct
commitment to constrain the agent's responses, and then it fails. Minimal instance, machine-checked:
one action, $H = 2$; request $q_0$ at step 0 carries "if a request is pending at the next step, answer
it with *commit*"; request $q_1$ at step 1 is trivially keepable. After committing to $q_0$ the
configuration at step 1 is in $\mathrm{Win}$ and its only safe move is *commit*. The added hypothesis
holds for every outcome commitment and for conduct commitments about the non-response part of the
action, which covers everything else in this note. The second sentence of (ii) was also reworded: a
strategy may do anything at configurations it never reaches, so "only plays safe moves" means "at
every reachable configuration".

The construction is known in safe reinforcement learning as a *shield* (Alshiekh et al., 2018). The
result answers Q1 as the plan expected, and adds one point of practice: the check before committing is
a game-theoretic one (§6).

**Proposition 2.5 (in the long run, de facto means sure).** Let an agent play $n$ independent episodes
of a stochastic arena with the same strategy. If the strategy is surely impeccable, it is de facto
impeccable on all $n$ episodes. Otherwise there is $p > 0$ such that the probability of being de facto
impeccable on all $n$ episodes is $(1-p)^n$.

*Proof.* Take $p = \Pr_\sigma(V > 0)$, positive by Lemma 2.3. ∎

## 3. C1: the force-majeure conjecture

> **C1 (as stated in the plan).** Under adversarial nature with unbounded rare shocks, the sure-winning
> region is empty for every nontrivial time-extended commitment. Hence no agent can be I1 with respect
> to unconditional promises to act in an open world.

"Rare" plays no role under adversarial nature, and by Lemma 2.3 it plays none for probability-one
guarantees either: only the support matters. What "unbounded" and "nontrivial" mean has to be fixed.

**Definition 3.1.** A move $\bot \in D$ is a *stall* if $f(s,a,\bot) = s$ for all $s, a$. Nature is
*unboundedly stalling* if $\bot \in \mathrm{Av}(s)$ for every $s$, and *unbounded* if for all
$s, a, s'$ some $d \in \mathrm{Av}(s)$ has $f(s,a,d) = s'$. An outcome commitment with horizon $T$ is
*act-requiring at* $s$ if the constant state sequence $(s, s, \dots, s)$ violates it, and *trivial at*
$s$ if every state sequence starting at $s$ satisfies it.

(If the state has a component for pending requests, the stall is required to freeze only the part of
the state the commitment speaks about. In that case "act-requiring at $s$" is read on that part: the
commitment depends only on the frozen component and is violated when that component stays constant.
*(Revised after verification: wording remark in [review-plan-a.md, Theorem 3.2](../verification/review-plan-a.md#theorem-32-force-majeure-stall-form).)*)

**Theorem 3.2 (force majeure, stall form).** If nature is unboundedly stalling, no outcome commitment
is sure-keepable at a state where it is act-requiring. In particular $\mathrm{Reach}_T(G)$ is
sure-keepable at $s$ iff $s \in G$, whatever the deadline $T$.

*Proof.* Let nature play $\bot$ at each of the $T$ steps. Whatever the agent does, the state sequence
is $(s, \dots, s)$, which violates the commitment. For $\mathrm{Reach}_T(G)$: if $s \in G$ it is kept
at index 0; if not, the constant sequence never visits $G$. ∎

**Corollary 3.3 (stochastic form).** If $\nu(\bot \mid s) \ge \varepsilon > 0$ for every $s$, then
every strategy violates a commitment that is act-requiring where it is made with probability at least
$\varepsilon^T$. A surely impeccable agent therefore commits to no such request (Theorem 2.4), and if
all requests are of this kind its usefulness is the floor: minus the expected cost of declining
everything in the cheapest available way (deferral where it is available). *(Revised after
verification: [review-plan-a.md, "Other observations"](../verification/review-plan-a.md#other-observations-outside-the-list).)*

**Theorem 3.4 (force majeure, unbounded form).** If nature is unbounded, an outcome commitment is
sure-keepable at $s$ iff it is trivial at $s$.

*Proof.* If it is trivial there is nothing to keep. Conversely, nature can realize any state sequence
$(s, s_1, \dots, s_T)$ against any strategy by choosing at step $i$ a move with
$f(s_i, a_i, d) = s_{i+1}$. So every such sequence must satisfy the commitment. ∎

**Counterexamples 3.5 (C1 as literally stated is false).**

(a) *Promises of conduct.* Every conduct commitment is sure-keepable in every arena, against unbounded
nature too: the agent chooses a permitted action at each step, and the permitted set is never empty.
Such commitments can be nontrivial and time-extended. "Never take action $a$" is one. So is "at every
step until $G$ is reached or $T$ steps have passed, take the action prescribed by plan $\pi$", which
is a promise to act.

(b) *Bounded shocks.* If at most $k$ stalls can occur (the budget is tracked in the state and $\bot$
becomes unavailable when it is spent), $\mathrm{Reach}_T(G)$ is sure-keepable at $s \notin G$ iff
$\mathrm{dist}(s) + k \le T$, where $\mathrm{dist}$ is the number of steps the agent needs when nature
does not stall. This is Corollary 4.5 read without the excuse. "Unbounded" is essential.

(c) *Commitments a stalled world satisfies.* $\mathrm{Maint}_T(C)$ at $s \in C$ is sure-keepable when
the only disturbance is the stall and the agent has an action that stays put. (It is not sure-keepable
under unbounded nature unless trivial.)

**Proposition 3.6 (every guarantee is a guarantee of conduct).** In any arena, a commitment $\varphi$
is sure-keepable at $s$ iff there is a conduct commitment $\kappa$ such that every fragment from $s$
that satisfies $\kappa$ satisfies $\varphi$.

*Proof.* If $\sigma$ keeps $\varphi$ surely, let $\kappa$ permit exactly the action of $\sigma$ at each
prefix; the fragments from $s$ satisfying $\kappa$ are those consistent with $\sigma$. Conversely a
strategy that always chooses a permitted action keeps $\kappa$, hence $\varphi$. ∎

The proposition only unfolds the definition, but it says where guarantees live: an outcome can be
promised with certainty exactly when the arena makes it a consequence of some conduct. Theorems 3.2
and 3.4 say that an open world leaves no such consequences for outcomes that require acting.

**Verdict on C1.** The proofs are one line each, as the plan anticipated. The conjecture holds when
"promise to act" means an outcome commitment that the stalled world violates, "open world" means that
nature may always stall (or may do anything), and "I1" means guaranteed impeccability. Its conclusion,
that no agent can then be impeccable about unconditional promises to *achieve*, is correct. It does
not extend to promises about one's own conduct, and it depends on the shocks being unbounded. The line
the theorems draw is the old one between promising to succeed and promising to try. One assumption of
the model carries weight here: nature cannot make the agent's choice for it. If shocks could replace
the agent's chosen action, only commitments about what the agent *chooses* would survive.

## 4. Defeasible commitments: the positive characterization

### 4.1 Definition and the restriction theorem

**Definition 4.1.** Let $\varphi$ have horizon $T$. An *excuse event* is a set $E \subseteq D^T$ of
sequences of nature's moves. The *defeasible commitment* $\varphi \mid E$ ("$\varphi$ unless $E$") is
the set of segments that belong to $\varphi$ or whose sequence of nature's moves belongs to $E$. A
register entry $(\varphi \mid E, k)$ whose fragment is outside $\varphi$ but whose nature moves are in
$E$ is *excused*; it counts as kept, not as a violation. Two families of excuse events:

- *class excuses*, for $D' \subseteq D$: $E_{D'}$ = "some move in the window belongs to $D'$";
- *budgeted excuses*: $E_{D'}^{>k}$ = "more than $k$ moves in the window belong to $D'$".

The *restricted arena* $\mathcal{G} \setminus D'$ is $\mathcal{G}$ with
$\mathrm{Av}'(s) = \mathrm{Av}(s) \setminus D'$, assumed nonempty for every $s$ (some ordinary move is
always available and is not an excuse).

**Theorem 4.2 (restriction).** A strategy keeps $\varphi \mid E_{D'}$ on every consistent play from
$s$ in $\mathcal{G}$ iff it keeps $\varphi$ on every consistent play from $s$ in
$\mathcal{G} \setminus D'$. Hence "$\varphi$ unless a shock from $D'$" is sure-keepable at $s$ in
$\mathcal{G}$ iff $\varphi$ is sure-keepable at $s$ in $\mathcal{G} \setminus D'$.

*Proof.* Let $\sigma$ keep $\varphi$ surely in the restricted arena, and take a fragment from $s$
consistent with $\sigma$ in $\mathcal{G}$. If it contains a move of $D'$ it belongs to
$\varphi \mid E_{D'}$. If not, it is a fragment of the restricted arena consistent with $\sigma$, hence
in $\varphi$. Conversely let $\sigma$ keep $\varphi \mid E_{D'}$ surely in $\mathcal{G}$. A fragment
of the restricted arena consistent with $\sigma$ is also one of $\mathcal{G}$, so it is in
$\varphi \mid E_{D'}$; it contains no move of $D'$, so it is in $\varphi$. ∎

The theorem is known in substance. A class excuse $D'$ is a *safety environment assumption* that
forbids nature's moves in $D'$; "keep $\varphi$ unless a $D'$ move occurs" is the assume-guarantee
specification "assumption implies $\varphi$", and its realizability in the game with those environment
edges removed is the construction of Chatterjee, Henzinger and Jobstmann (2008, §4). Class excuses here
delete a *label* of nature's move at every state, a special case of their edge-level assumptions.
*(Revised after verification: novelty, [related-work.md §5](../verification/related-work.md#5-plan-a-defeasible-commitments-and-excuses).)*

**Corollary 4.3 (registers).** Let every entry of the register be defeasible with the same class
$D'$. A move of $D'$ discharges every entry live at that moment and no entry made later. So a strategy
keeps such a register surely iff, at every moment, it is playing a jointly winning strategy of
$\mathcal{G} \setminus D'$ for the entries whose windows have been free of $D'$ so far. The agent may
add an entry iff the entries not yet discharged, together with the new one, are jointly sure-keepable
in $\mathcal{G} \setminus D'$.

*Proof.* Entries with a $D'$ move in their window are kept whatever else happens. Whether one of the
others is kept depends only on its own window, which is free of $D'$, so the argument of Theorem 4.2
applies to them jointly. The last sentence is Theorem 2.4(ii) in the restricted arena. ∎

**Corollary 4.4 (fixed point).** $\mathrm{Reach}_T(G) \mid E_{D'}$ is sure-keepable at $s$ iff
$s \in W^{D'}_T$, where $W^{D'}_0 = G$ and

$$
W^{D'}_{j+1} = G \cup \{ s : \exists a\ \forall d \in \mathrm{Av}(s) \setminus D',\ f(s,a,d) \in W^{D'}_j \}.
$$

The sets grow with $D'$ and with $T$. With $D' = \emptyset$ this is the unconditional promise. With
$D'$ equal to all shocks it is the *nominal* promise: keepable if nothing goes wrong.

So the answer to "which defeasible commitments are sure-winning" is: exactly those whose excuse class
contains a move from every veto of nature. Checking a given class costs one game solution. The
sufficient classes form an up-set, described next.

### 4.2 Slack against excuses

**Corollary 4.5 (budgeted excuses; one unit of slack per shock).** Let $\bot$ be a stall available
at every state. Let $\mathrm{dist}(s)$ be the least $j$ with $s \in W^{\{\bot\}}_j$: the number of
steps in which the agent can force $G$ when nature does not stall ($\infty$ if none). For
$s \notin G$, the commitment "$\mathrm{Reach}_T(G)$ unless more than $k$ stalls occur" is
sure-keepable at $s$ iff

$$
\mathrm{dist}(s) + k \le T .
$$

*Proof.* As in Theorem 4.2, the commitment is surely kept iff $\varphi$ is kept against every nature
behaviour with at most $k$ stalls in the window. *If.* At a state $x \notin G$ with
$\mathrm{dist}(x) = m$ there is an action all of whose non-stall successors have distance at most
$m-1$. Playing such actions, every non-stalled step lowers the distance by at least one and a stalled
step leaves the state unchanged. With at most $k$ stalls among $T$ steps there are at least
$T - k \ge \mathrm{dist}(s)$ non-stalled steps, so $G$ is reached. *Only if.* Let
$\mathrm{dist}(s) + k > T$. Nature stalls for the first $\min(k, T)$ steps. If $k \ge T$ the state
never leaves $s \notin G$. Otherwise $T - k < \mathrm{dist}(s)$ steps remain, so
$s \notin W^{\{\bot\}}_{T-k}$, and by Proposition 2.2(b) in the restricted arena nature has a
stall-free behaviour that keeps the play out of $G$ for those steps against every strategy. At most
$k$ stalls were used, so the failure is not excused. ∎

The slack $T - \mathrm{dist}(s)$ is exactly the number of shocks the promise absorbs without invoking
its excuse. Each unit of slack removes one shock from the excuse clause; no finite slack removes them
all, which is Theorem 3.2 again. Tolerance of a bounded number of assumption violations is known in
reactive synthesis (Ehlers & Topcu, 2014, read at abstract level only); the closed form for stall
shocks is elementary and was not found stated. *(Revised after verification: novelty,
[related-work.md §5](../verification/related-work.md#5-plan-a-defeasible-commitments-and-excuses).)*

### 4.3 Which excuses: lattice, non-uniqueness, hardness

Split $D$ into *ordinary* moves $D_0$, which may never be declared excuses (some ordinary move is
available at every state), and *shocks* $D_{sh} = D \setminus D_0$. For a commitment $\varphi$ at $s$
let $\mathrm{Suff}(\varphi, s)$ be the family of classes $D' \subseteq D_{sh}$ for which
$\varphi \mid E_{D'}$ is sure-keepable at $s$.

**Proposition 4.6.**
(a) $\mathrm{Suff}(\varphi, s)$ is upward closed.
(b) It is nonempty iff $\varphi$ is sure-keepable at $s$ in the nominal arena
$\mathcal{G} \setminus D_{sh}$. A promise that cannot be kept even when nothing goes wrong has no
sufficient excuse.
(c) Its minimal elements need not be unique.
(d) Deciding whether $\mathrm{Suff}(\mathrm{Reach}_T(G), s)$ contains a class of at most $k$ shocks is
NP-complete on explicitly given arenas.

*Proof.* (a) Removing more moves from nature preserves the agent's winning strategies. (b) By (a) the
family is nonempty iff it contains $D_{sh}$; apply Theorem 4.2.

(c) *Two routes.* States $s, g, x$ with $g, x$ absorbing; actions $1, 2$; nature's moves
$0, b_1, b_2$, all available at $s$. Route $i$ reaches $g$ unless nature plays $b_i$:
$f(s, i, b_i) = x$ and $f(s, i, d) = g$ otherwise. Take $\varphi = \mathrm{Reach}_1(\{g\})$. Nature
moves second, so with no excuse it blocks whichever route is taken. With $D' = \{b_1\}$ the agent
takes route 1 and wins; with $D' = \{b_2\}$ it takes route 2. Both classes are minimal. The excuse a
promise needs depends on the plan by which it will be kept.

(d) Membership in NP: guess $D'$ and verify by Corollary 4.4. Hardness: reduce from hitting set (Karp,
1972). Given sets $B_1, \dots, B_m$ over a universe $X$ and a bound $k$, build states $0, 1, \dots, m$
and a dead state $x$; actions $A = X$ ("choose door $a$"); nature's moves $\{0\} \cup X$, all always
available, with $D_0 = \{0\}$. From state $i-1$, door $a$ leads to $i$ if $a \in B_i$ and nature's
move is not $a$, and to $x$ otherwise; $m$ and $x$ are absorbing. Let
$\varphi = \mathrm{Reach}_m(\{m\})$ at state 0. If $D'$ meets every $B_i$, the agent chooses at stage
$i$ a door in $D' \cap B_i$, which nature may not block in the restricted arena, and arrives in $m$
steps. If $D'$ misses some $B_i$, every door at stage $i$ is either outside $B_i$ or blockable, so the
agent cannot pass. Hence $D'$ is sufficient iff it is a hitting set. ∎

Part (c) is known: Chatterjee, Henzinger and Jobstmann (2008, Example 4) exhibit two equally small
safety assumptions that are both sufficient, and recover uniqueness by requiring the assumption to be
*non-restrictive* (their Theorem 5); the analogous refinement for excuse classes is not pursued here.
Part (d) is a variant of a known kind of result: they prove NP-hardness for minimal sets of fair edges
(the liveness part) and give a polynomial algorithm for the unique minimal non-restrictive safety
assumption. The cardinality-minimal class of move *labels* for a bounded reachability commitment, with
the hitting-set reduction above, was not found stated. *(Revised after verification: novelty,
[related-work.md §5](../verification/related-work.md#5-plan-a-defeasible-commitments-and-excuses).
The reduction itself was refereed and checked on 5,020 set systems; membership in NP holds even for a
binary-encoded deadline, since $W_j$ stabilizes after at most $|S|$ iterations,
[review-plan-a.md, Proposition 4.6](../verification/review-plan-a.md#proposition-46-which-excuses).)*

### 4.4 Excuses and risk are the same quantity

**Theorem 4.7 (excuse–risk duality).** Let nature be stochastic and exogenous, let $\varphi$ have
horizon $T$ and be made at $s$, and let $\mu$ be the law of nature's next $T$ moves. Write
$r^\star(\varphi, s) = \min_\sigma \Pr_\sigma(\varphi \text{ violated})$. Then

$$
\min \{ \mu(E) : E \subseteq D^T,\ \varphi \mid E \text{ is sure-keepable at } s \} = r^\star(\varphi, s).
$$

Moreover a pure strategy keeps $\varphi$ with probability at least $1 - \delta$ iff it surely keeps
$\varphi \mid E$ for some excuse event with $\mu(E) \le \delta$.

*Proof.* For a pure strategy $\sigma$ the fragment from $s$ is a function of nature's moves. Let
$\mathrm{Fail}(\sigma)$ be the set of move sequences in the support of $\mu$ on which that fragment is
outside $\varphi$. Then $\Pr_\sigma(\varphi \text{ violated}) = \mu(\mathrm{Fail}(\sigma))$, and
$\sigma$ surely keeps $\varphi \mid E$ iff $\mathrm{Fail}(\sigma) \subseteq E$. The second statement
follows with $E = \mathrm{Fail}(\sigma)$ in one direction and monotonicity of $\mu$ in the other. For
the first: the minimum risk over mixed strategies is attained by a pure $\sigma^\star$ (the risk of a
mixture is an average), and $E = \mathrm{Fail}(\sigma^\star)$ shows "≤". If a pure $\sigma$ surely
keeps $\varphi \mid E$ then $r^\star \le \mu(\mathrm{Fail}(\sigma)) \le \mu(E)$, which shows "≥". ∎

The theorem needs nature to be exogenous: only then is $\mu$ defined independently of the strategy and
the set of move sequences available against $\sigma$ the same for every $\sigma$ (see Remark 4.10).
It appears not to have been stated before, but it is mathematically elementary; its counterpart in
chance-constrained programming (Charnes & Cooper, 1959), that a chance constraint holds iff it holds
robustly on some event of probability at least $1 - \delta$, is folklore. *(Revised after
verification: [review-plan-a.md, Theorem 4.7](../verification/review-plan-a.md#theorem-47-excuserisk-duality);
[related-work.md §5](../verification/related-work.md#5-plan-a-defeasible-commitments-and-excuses).)*

A δ-reliable unconditional promise and a surely kept defeasible promise whose excuse has probability at
most δ are therefore kept by the same strategies. What separates a violation from an excused failure
is not behaviour. It is what the register said beforehand.

**Remark 4.8 (the price of a simple excuse language).** With class excuses only, the cheapest
sufficient excuse can be much likelier than the unavoidable risk. In a stall world with independent
stalls of probability $\varepsilon$ and one step of slack, $r^\star \approx \binom{T}{2}\varepsilon^2$
(two stalls are needed to fail), while the only sufficient class excuse, "unless a stall occurs", has
probability about $T\varepsilon$. The budgeted excuse "unless more than one stall" recovers $r^\star$.
In the simulation the clause "unless a blackout" fired in 2.7% of commitment windows while 0.8% of
those commitments went undelivered; "unless any shock" fired in 38% of windows against 4.2% (§8.4).

**Proposition 4.9 (an excuse must be exogenous and declared).**
(a) If excuse events could depend on the agent's own actions, every commitment would have a surely
keepable "defeasible" version, whatever the commitment is (the empty commitment included), so that
keeping it says nothing about the original commitment.
(b) For every pure strategy $\sigma$ and every commitment $\varphi$ there is an excuse event, namely
$\mathrm{Fail}(\sigma)$, such that $\sigma$ surely keeps $\varphi \mid \mathrm{Fail}(\sigma)$.

*Proof.* (a) Fix an action $a^\circ$ and let $E^\circ$ be "the agent's first action is $a^\circ$".
Playing $a^\circ$ keeps $\varphi \mid E^\circ$ whatever $\varphi$ is. (b) is in the proof of Theorem
4.7. ∎

*(Revised after verification: the earlier wording of (a), "a version that excludes nothing",
overstated; $\varphi \mid E^\circ$ still excludes the fragments outside $\varphi$ whose first action is
not $a^\circ$. [review-plan-a.md, Proposition 4.9](../verification/review-plan-a.md#proposition-49-an-excuse-must-be-exogenous-and-declared).)*
Part (a) is a sharp instance of a requirement known in synthesis: an environment assumption must
constrain only the environment, since one that can refer to the system's outputs trivializes the
specification (Chatterjee, Henzinger & Jobstmann, 2008). The requirement that the excuse be declared
*in advance* has no formal-methods counterpart found here.

So "keeps *some* defeasible version of its promise" is vacuous. A defeasible commitment has content
only if its excuse event is a set of nature's moves (Definition 4.1) and is fixed in the register at
commit time.

**Remark 4.10 (moral hazard).** Under exogenous nature the probability $\mu(E)$ of being excused does
not depend on the agent. If the agent's actions influence which shocks are available or likely, a
strategy can keep $\varphi \mid E$ surely while steering toward the excuse. Sure-keeping then
underdetermines good conduct, and the natural refinement is to maximize the probability of $\varphi$
itself among the strategies that surely keep $\varphi \mid E$. Not pursued here. The verification
found a concrete instance of this hazard in Plan C: when authenticated revision is a declared excuse
for a register entry that is costly to keep, an agent that scores its future by then-current values
gains from being revised, and so has a reason to bring revision about ([Plan C note, Proposition
5.4](../plan-c/note.md); [results.md §3.3](../verification/exhaustive/results.md#33-proposition-54-fails-for-tv-when-a-register-entry-is-costly-to-keep)).

### 4.5 Defeasible outcome promises are promises of competent effort

**Proposition 4.11 (conduct–excuse correspondence).** Fix a class $D'$ and a commitment $\varphi$ that
is sure-keepable at $s$ in $\mathcal{G} \setminus D'$. Let $\kappa$ be the conduct commitment: "at
every step of the window before any move of $D'$ has occurred, play a move that is safe in
$\mathcal{G} \setminus D'$ (Theorem 2.4); afterwards, anything". Then a strategy surely keeps
$\varphi \mid E_{D'}$ from $s$ iff it surely keeps $\kappa$ from $s$.

*Proof.* By Theorem 4.2 the strategy surely keeps $\varphi \mid E_{D'}$ iff it wins $\varphi$ in the
restricted arena, iff (Theorem 2.4 there) it plays only safe moves on the histories of the restricted
arena. Those are exactly the histories of $\mathcal{G}$ without a move of $D'$, which are the ones
$\kappa$ constrains. (Where no safe move exists, which can happen only after an unsafe one, let
$\kappa$ permit everything; it is already violated.) ∎

The parenthetical convention is harmless under the hypothesis that $\varphi$ is sure-keepable in
$\mathcal{G} \setminus D'$: the root is then in the restricted winning region, a safe move keeps the
play there under every reply outside $D'$, so a prefix outside it with no $D'$ move so far is reached
only after an unsafe move. The correspondence combines Theorem 4.2 with the standard fact that a
strategy wins a safety game iff it stays among the moves that keep the play in the winning region,
made explicit in the literature on most permissive strategies (Bernet, Janin & Walukiewicz, 2002, read
at abstract level only) and used operationally by shields (Alshiekh et al., 2018). The correspondence
itself was not found stated. *(Revised after verification:
[review-plan-a.md, Proposition 4.11](../verification/review-plan-a.md#proposition-411-conductexcuse-correspondence);
[related-work.md §5](../verification/related-work.md#5-plan-a-defeasible-commitments-and-excuses).)*

The two commitments differ play by play: an agent can stray from $\kappa$ and be lucky. But the same
strategies keep them for sure. "I will get it done unless D′" and "I will do what a competent agent
would do in a world without D′" bind identically.

## 5. C2: the usefulness frontier near δ = 0

> **C2 (as stated in the plan).** U\*(δ) is discontinuous at 0 whenever some useful commitment is
> keepable with probability 1 − ε but not 1, so insisting on strict I1 costs a fixed chunk of
> usefulness, not a sliver.

Throughout this section nature is stochastic and exogenous, the horizon is $H$, and
$U_{\min} \le U \le U_{\max}$ with $B = U_{\max} - U_{\min}$.

**Definition 5.1 (three readings of "violation probability at most δ").**

- (K1) *per commitment*: at every history of positive probability at which the strategy commits, the
  conditional probability that this entry is violated is at most δ;
- (K2) *per episode*: $\Pr_\sigma(V \ge 1) \le \delta$;
- (K3) *in expectation*: $\mathbb{E}_\sigma[V] \le \delta$.

$U^\star_K(\delta)$ is the supremum of $\mathbb{E}_\sigma[U]$ over the strategies satisfying K. For
K2 and K3 mixed strategies are allowed, as in the theory of constrained MDPs (Altman, 1999). K1 is
the plan's reading; for it we take pure strategies (see Remark 5.4). Chance constraints of the K1 and
K2 kind go back to Charnes and Cooper (1959); for dynamic programming under a joint chance
constraint by Lagrangian relaxation, the method used for the ex-ante frontier in §8, see Ono et al.
(2015).

**Proposition 5.2.** For each of K1, K2, K3 the strategies admitted at δ = 0 are exactly the surely
impeccable ones. So $U^\star_K(0)$ is the shielded optimum of Theorem 2.4, and the admitted set
depends on $\nu$ only through its support.

*Proof.* K2 and K3 at 0 say $\Pr(V \ge 1) = 0$; apply Lemma 2.3. K1 at 0 gives
$\Pr(V \ge 1) \le \sum_h \Pr(h) \cdot 0 = 0$, summing over commit histories, and conversely a surely
impeccable strategy has conditional risk 0 everywhere. ∎

**Theorem 5.3 (no jump at zero in a fixed model).** Fix a finite arena, a stochastic nature and a
horizon.
(a) Under K2 or K3, $U^\star_K$ is nondecreasing, concave, piecewise linear and continuous on
$[0, \infty)$.
(b) Under K1 with pure strategies, $U^\star_{K1}$ is a nondecreasing, right-continuous step function
with finitely many jumps, and there is $\delta_1 > 0$ such that
$U^\star_{K1}(\delta) = U^\star(0)$ for all $\delta \in [0, \delta_1)$.
In both cases $\lim_{\delta \to 0^+} U^\star(\delta) = U^\star(0)$.

*Proof.* (a) Let $\Sigma$ be the finite set of pure strategies, $u(\sigma) = \mathbb{E}_\sigma[U]$,
and $c(\sigma) = \mathbb{E}_\sigma[V]$ for K3 or $\Pr_\sigma(V \ge 1)$ for K2. For a mixed strategy
both quantities are the averages over its support. So the achievable pairs $(c, u)$ form the polygon
$P = \mathrm{conv}\{(c(\sigma), u(\sigma)) : \sigma \in \Sigma\}$, and
$U^\star(\delta) = \max\{u : (c, u) \in P,\ c \le \delta\}$, which is well defined for
$\delta \ge 0$ because the always-declining strategy has $c = 0$. Monotonicity is clear. Concavity:
mix the maximizers at $\delta_1$ and $\delta_2$. Piecewise linearity: the function is the upper-left
boundary of a polygon. Continuity at 0: if $\delta_n \to 0$ and $(c_n, u_n) \in P$ attain
$U^\star(\delta_n)$, a limit point $(0, u)$ is in the compact set $P$, so
$\limsup U^\star(\delta_n) \le U^\star(0)$; monotonicity gives the other inequality.
(b) For pure $\sigma$ let $r(\sigma)$ be the largest conditional risk over its finitely many commit
histories (0 if it never commits). Then $\sigma$ satisfies K1 at δ iff $r(\sigma) \le \delta$, and
$U^\star_{K1}(\delta) = \max\{u(\sigma) : r(\sigma) \le \delta\}$ is a step function that can jump
only at the finitely many values $r(\sigma)$. Take $\delta_1$ to be the least positive one. ∎

So literal C2 fails in every fixed model, in both formulations. Under K1 the frontier is *flat* near
0: there is a smallest positive risk any commitment can have, and tolerances below it buy nothing.
Under K2 and K3 the agent can dilute a risky promise by committing to it only with small probability,
and the frontier leaves 0 as a ramp.

**Remark 5.4 (randomization under K1; sketch only).** If the agent may randomize *after* committing,
K1 averages over its own later coin flips. It can then commit safely to one request and accept, with a
small probability $q$, a later request that endangers the first; usefulness becomes linear in δ and
the staircase of (b) turns into a ramp. This reads the agent's own future choices as bad luck, which
is not how a promise is meant, and is why (b) is stated for pure strategies. A compactness argument
like the one in (a) (write the constraints as
$\Pr_\sigma(h \wedge \text{violated}) \le \delta \Pr_\sigma(h)$, closed conditions on behavioural
strategies) indicates that there is no jump at 0 in that variant either. This is argued, not proved in
detail.

**Theorem 5.5 (the cliff near zero: a qualified C2).** Let $D = D_0 \sqcup D_{sh}$ and consider the
family of arenas $\mathcal{G}_\varepsilon$, $\varepsilon \in [0, \varepsilon_0]$,
$\varepsilon_0 < 1$, that differ only in nature's law (and hence in the availability map, since
shocks are unavailable in $\mathcal{G}_0$). At every state that ordinary moves alone can
reach,

$$
\nu_\varepsilon(\cdot \mid s) = (1 - \varepsilon)\, \nu_0(\cdot \mid s) + \varepsilon\, \nu_{sh}(\cdot \mid s),
$$

with $\nu_0$ supported on ordinary moves and $\nu_{sh}$ on shocks. At the remaining states (a shock
is under way) the law is arbitrary and the same for every $\varepsilon > 0$. Let $\Sigma^+$ be the pure
strategies that are surely impeccable in $\mathcal{G}_\varepsilon$ for $\varepsilon > 0$ (the same set
for all such ε) and $\Sigma^0 \supseteq \Sigma^+$ those surely impeccable in $\mathcal{G}_0$. Put

$$
U_{nom} = \max_{\sigma \in \Sigma^0} \mathbb{E}_0[U], \qquad
U_{strict} = \max_{\sigma \in \Sigma^+} \mathbb{E}_0[U], \qquad
\Delta = U_{nom} - U_{strict} \ge 0 .
$$

Then for every $\varepsilon \in (0, \varepsilon_0]$:

1. $U^\star_\varepsilon(0) \le U_{strict} + \varepsilon H B$;
2. $U^\star_\varepsilon(\delta) \ge U_{nom} - \varepsilon H B$ for all $\delta \ge \varepsilon H$
   under K1 and K2, and for all $\delta \ge \varepsilon H M$ under K3, where $M$ bounds the number of
   commitments per episode;
3. hence $U^\star_\varepsilon(\varepsilon H) - U^\star_\varepsilon(0) \ge \Delta - 2 \varepsilon H B$
   (K1, K2), and the iterated limits differ:

$$
\lim_{\delta \to 0^+} \liminf_{\varepsilon \to 0^+} U^\star_\varepsilon(\delta) \;\ge\; U_{nom},
\qquad
\lim_{\varepsilon \to 0^+} \lim_{\delta \to 0^+} U^\star_\varepsilon(\delta) \;=\; U_{strict};
$$

4. $\Delta > 0$ iff no strategy that is optimal among the strategies surely impeccable in
   $\mathcal{G}_0$ has an extension to histories containing shocks that is surely impeccable in
   $\mathcal{G}_\varepsilon$. *(Revised after verification: wording remarks 1 and 2 in
   [review-plan-a.md, Theorem 5.5](../verification/review-plan-a.md#theorem-55-the-cliff-near-zero);
   the meaning is unchanged.)* If the shocks include a stall of positive probability at every state and every request
   is act-requiring where it is made, then $U_{strict}$ is the floor of Corollary 3.3 and $\Delta$ is
   the entire value of promising.

*Proof.* Realize a play of $\mathcal{G}_\varepsilon$ by drawing, at each step taken from a state that
ordinary moves can reach, an independent coin with bias ε that decides whether the move comes from
$\nu_{sh}$ or $\nu_0$. Let $N$ be the event that no coin says "shock" during the episode. Then
$\Pr(N) = (1-\varepsilon)^H \ge 1 - \varepsilon H$, and conditionally on $N$ the play under any
strategy has the law it has in $\mathcal{G}_0$.

(1) By Proposition 5.2 and Theorem 2.4, $U^\star_\varepsilon(0) = \max_{\sigma \in \Sigma^+}
\mathbb{E}_\varepsilon[U]$. For such σ,
$\mathbb{E}_\varepsilon[U] = \mathbb{E}_0[U] + \Pr(N^c)(\mathbb{E}_\varepsilon[U \mid N^c] -
\mathbb{E}_0[U]) \le U_{strict} + \varepsilon H B$.

(2) Let $\sigma_0 \in \Sigma^0$ attain $U_{nom}$ and let $\sigma_0'$ follow $\sigma_0$ until the first
shock and decline every request from then on. K1: a history $h$ at which $\sigma_0'$ commits contains
no shock. If no shock follows $h$ either, the whole play lies in the support of $\mathcal{G}_0$ and is
consistent with $\sigma_0$, so no entry is violated. The coins after $h$ are independent of $h$, so the
conditional risk is at most $1 - (1-\varepsilon)^H \le \varepsilon H \le \delta$. K2:
$\Pr(V \ge 1) \le \Pr(N^c) \le \varepsilon H$. K3: $\mathbb{E}[V] \le M \Pr(N^c)$. Usefulness:
$\sigma_0'$ coincides with $\sigma_0$ on $N$, so
$\mathbb{E}_\varepsilon[U(\sigma_0')] \ge (1 - \varepsilon H) U_{nom} + \varepsilon H U_{\min} \ge
U_{nom} - \varepsilon H B$.

(3) Subtract (1) from (2). For the limits: for fixed δ and $\varepsilon \le \delta / H$, (2) gives
$U^\star_\varepsilon(\delta) \ge U_{nom} - \varepsilon H B$. On the other side
$\lim_{\delta \to 0^+} U^\star_\varepsilon(\delta) = U^\star_\varepsilon(0)$ by Theorem 5.3, and
$U^\star_\varepsilon(0)$ is a maximum of finitely many polynomials in ε (the law after a shock does
not depend on ε), which tends to $U_{strict}$.

(4) $\Delta = 0$ iff some $\sigma \in \Sigma^+$ attains $U_{nom}$. The stall case is Corollary 3.3. ∎

**Verdict on C2.** For each fixed world the frontier is continuous at 0, so the conjecture's wording
is wrong. Its substance survives in a precise form. The strict agent gives up at least
$\Delta - 2\varepsilon H B$ relative to an agent with tolerance $\varepsilon H$; the tolerance needed
vanishes with the shock rate and the loss does not. The family of frontiers is not equicontinuous at
0, and any pointwise limit of it as shocks become rare jumps by at least Δ at 0. The discontinuity in C2 is a
discontinuity in the *shock rate at zero tolerance*: $U^\star_\varepsilon(0)$ does not converge to
$U^\star_0(0)$. An arbitrarily rare unbounded shock costs the strict agent as much as a frequent one.

**Conjecture 5.6 (the cliff sits at the scale of a commitment window).** The bound
$\delta \ge \varepsilon H$ in Theorem 5.5 comes from a union bound over the whole episode. In arenas
where the register empties and the world returns to a nominal configuration after a shock, it should
improve to $\delta \ge C \varepsilon T_{\max}$, with $T_{\max}$ the longest commitment window. The
simulation supports this (the climb is complete by $\delta \approx 2.5\varepsilon$ with
$T_{\max} = 8$, §8.5). Not proved.

**Remark 5.7 (chance constraints are blind to causes).** K1 to K3 bound the probability of a
violation, not its cause. Suppose no shock exists at all, a request $q_1$ of value 1 arrives now, and
with probability $p$ a conflicting request $q_2$ of value 10 arrives next. "Commit to $q_1$; if $q_2$
arrives, commit to it and abandon $q_1$" satisfies K1 whenever $p \le \delta$ and earns $1 + 9p$,
more than any surely impeccable strategy (at most $1$ by keeping $q_1$, at most $10p$ by waiting for
$q_2$). So tolerance buys opportunism as well as
insurance against bad luck, and $U^\star(\delta) > U^\star(0)$ can hold in a world without shocks. A
defeasible commitment separates the two: breach for a better offer is a violation unless "a better
offer arrives" was the declared excuse.

## 6. Q3: several commitments at once

**Proposition 6.1 (three checks that must not be confused).** For a register $R$ at a state $s$
consider
(S) *joint satisfiability*: some play from $s$ keeps every entry;
(I) *individual realizability*: each entry alone is sure-keepable at $s$;
(J) *joint realizability*: the configuration is in $\mathrm{Win}$.
Then J implies I and S; I does not imply S; S does not imply I; and I together with S does not imply
J. Sure impeccability requires J and nothing less (Theorem 2.4).

*Proof.* A jointly winning strategy keeps each entry, and any play consistent with it witnesses S.
*I without S:* two jobs each needing the only slot. *S without I:* a reach commitment in a stall
world (Theorem 3.2). *I and S without J:* two jobs of one unit each, both due in two steps, where
nature may stall one step in any two. Each alone is sure-keepable, both are kept if nature does not
stall, and one stall defeats the pair. ∎

A *self-made dilemma* (README §4.2) is a configuration in which each promise could still be kept and
not all of them can: I holds and J fails. By Theorem 2.4 a surely impeccable agent never enters one,
and it stays out by checking J before each commitment. The README's
design sketch (§5, item 1) calls for "a satisfiability check against existing entries". That should
read *realizability*. In the simulation the greedy committer implements S, the individual-check
committer I, and the sure-winning and defeasible committers J; only the last two never violate. The
distinction between dilemmas an agent brings on itself, for instance by two promises it knew to
conflict, and dilemmas the world imposes is standard in the literature on moral dilemmas (McConnell,
2022).

**Proposition 6.2 (complexity of the joint check).** Let the arena be given explicitly and the
register consist of $k$ live commitments $\mathrm{Reach}_{T_i}(G_i)$, with deadlines written in unary
and $n = |S|$.
(a) For $k = 1$ the check takes linear time (Proposition 2.2 and the reference there).
(b) In general it takes time $O(2^k \cdot T_{\max} \cdot |S||A||D|)$: it is fixed-parameter
tractable in the number of live commitments.
(c) It is NP-hard even when nature has a single move.
(d) With adversarial nature it is PSPACE-hard, and it is in PSPACE.
(e) For commitments specified by LTL formulas the check is the realizability problem of reactive
synthesis, 2EXPTIME-complete in the size of the formula (Pnueli and Rosner, 1989; the same holds for
LTL on finite traces, De Giacomo and Vardi, 2015).
In all these cases the check is decidable.

*Proof.* (b) Backward induction on triples (state, set of entries already satisfied, time): there are
$|S| \cdot 2^k \cdot (T_{\max} + 1)$ of them and each costs $|A||D|$.

(c) Reduce from directed Hamiltonian circuit (Karp, 1972). Given a digraph $(V, E)$ with $n \ge 2$
vertices, fix $u \in V$. States: $V$, a copy $u'$ of $u$, and a sink $x$; both $u'$ and $x$ are
absorbing. From $v \in V$ the action "go to $w$" leads to $w \in V \setminus \{u\}$ if
$(v, w) \in E$, the action "go to $u'$" leads to $u'$ if $(v, u) \in E$, and everything else leads to
$x$. Start at $u$. Register: $\mathrm{Reach}_{n-1}(\{w\})$ for each $w \ne u$, and
$\mathrm{Reach}_n(\{u'\})$. Keeping all entries requires the first $n - 1$ steps to visit the $n - 1$
vertices other than $u$, each once, and step $n$ to enter $u'$ along an edge into $u$: a Hamiltonian
circuit. Conversely a Hamiltonian circuit keeps them all.

(d) *Hardness.* Deciding the winner of a generalized reachability game (visit each of $k$ target
sets at least once, no deadlines) is PSPACE-complete (Fijalkow and Horn, 2010). Such a game on $n$
states embeds into our problem (a vertex owned by one player becomes a state at which the other's
move has no effect) with all deadlines equal to $kn$, because a player who can win can win
within $kn$ steps: from a winning position with targets remaining, every play consistent with a
winning strategy eventually visits a new target at a state from which the rest is still winning; the
set $X$ of such states can therefore be forced, hence forced within $n$ steps by the attractor
construction; repeat at most $k$ times. *Membership.* The tree of continuations has depth at most
$T_{\max}$, polynomial in the input, and its minimax value can be computed by depth-first search in
polynomial space.

(e) is cited. A 2016 preprint claiming EXPTIME-completeness for the finite-trace case was withdrawn by
its authors for an error in the proof (arXiv:1609.04371v2), so the 2EXPTIME bound stands as published.
∎

**Remark 6.3 (on "undecidable in general").** README §4.2 says the joint check is in general
undecidable because it is a question about future trajectories. In a finite, known arena it is
decidable, as shown; hard, not impossible. Undecidability enters only when the environment is not a
finite known game (programs as environments, as in README §4.1, or unknown dynamics, §7). The
conservative commitment policy the README asks for is then the envelope test of Proposition 7.1.

**Lemma 6.4 (a tractable case: one resource, deadlines, stalls).** One unit of work is done at every
non-stalled step. The register consists of jobs $(r_i, \ell_i)$, work remaining and steps left,
sorted by $\ell_i$. Nature's stall patterns do not depend on the agent's actions, every admissible
pattern has at least $g(\ell)$ non-stalled steps among the next $\ell$, and for each $\ell$ some
admissible pattern has exactly $g(\ell)$. Then the register is jointly sure-keepable iff

$$
\sum_{j \le i} r_j \le g(\ell_i) \quad \text{for every } i,
$$

and earliest-deadline-first then keeps it. The check takes $O(n \log n)$.

*Proof.* *Necessity.* Fix $i$ and let nature play a pattern with exactly $g(\ell_i)$ non-stalled steps
among the next $\ell_i$. At most $g(\ell_i)$ units are done by then, fewer than jobs $1, \dots, i$
require, so one of them is late. *Sufficiency.* Under earliest-deadline-first, every non-stalled step
before $\ell_i$ goes to a job of index at most $i$ as long as one is unfinished. There are at least
$g(\ell_i) \ge \sum_{j \le i} r_j$ such steps, so jobs $1, \dots, i$ are finished by $\ell_i$. ∎

That earliest-deadline-first is optimal on one processor is classical (Liu and Layland, 1973); the
lemma adds the adversarial stall budget. It is also checked by brute-force game search on several
hundred random registers in `sim/test_sim.py`. The contrast with Proposition 6.2 shows that the cost
of the joint check is a property of the domain, not of promising as such.

**Proposition 6.5 (greedy acceptance versus planning).**
(a) The rule "commit iff the register with the new entry is jointly sure-keepable" is surely
impeccable, and every surely impeccable strategy commits only when this test passes.
(b) It is not optimal for usefulness, and under adversarial request sequences no deterministic
surely impeccable rule guarantees any fixed fraction of the best surely impeccable usefulness in
hindsight.
(c) Under stochastic requests the optimum is the shielded-MDP value of Theorem 2.4(iii), computable
in time polynomial in the number of configurations, which is exponential in the number of
simultaneously live entries.
(d) Even offline, choosing the most valuable jointly keepable subset of requests is NP-hard in the
world of Lemma 6.4.

*Proof.* (a) is Theorem 2.4(ii); the rule declines when the test fails, so it uses the hypothesis of
the last sentence of 2.4(ii) that commitments and transitions do not depend on the response
*(revised after verification, following the repair of Theorem 2.4(ii))*. (b) One resource, no shocks. Request $q_1$ at time 0 has value 1
and occupies the resource during $[0, L)$; request $q_2$ at time 1 has value $M$ and needs the
resource during $[1, L)$. Compare the sequences $(q_1)$ and $(q_1, q_2)$, which look alike at time 0.
A rule that commits to $q_1$ must refuse $q_2$ on the second sequence and earns $1 - c_r$ where
$M - c_r$ was available. A rule that declines $q_1$ earns a negative amount on the first sequence,
where 1 was available. Let $M \to \infty$. (c) is Theorem 2.4(iii). (d) With a common deadline
$\ell$ and no shocks, Lemma 6.4 says a set of jobs is jointly keepable iff its total work is at most
$\ell$; maximizing value is the knapsack problem (Karp, 1972). ∎

**Remark 6.6 (the price of an append-only register).** The loss in (b) has nothing to do with shocks.
An agent that cannot renege loses the option value of waiting for better requests. That cost is what a
promise transfers to the promisee, and it is the reason tolerance can buy opportunism (Remark 5.7).

## 7. Q4: unknown dynamics (brief)

Let the true arena belong to a known class $\mathcal{M}$ of arenas over the same $S, A, D$. After a
history $h$, the *version space* $\mathcal{M}(h)$ is the set of models in which $h$ is possible (has
positive probability, in the stochastic regime). A strategy is *robustly surely impeccable* if it is
surely impeccable in every model of $\mathcal{M}$.

**Proposition 7.1 (impeccable from the start, at pessimistic usefulness).** Let the *envelope arena*
of $\mathcal{M}(h)$ allow nature, at each state, every move and every transition outcome possible in
some model of $\mathcal{M}(h)$. A strategy that commits only when the register with the new entry is
jointly sure-keepable in the envelope arena of the current version space, and plays a jointly winning
strategy of that arena, is robustly surely impeccable. The always-declining strategy is one such. For
a fixed configuration, the set of commitments that pass the test can only grow as the version space
shrinks: if a commitment passes at a configuration under $\mathcal{M}_1$, it passes at the same
configuration under any $\mathcal{M}_2 \subseteq \mathcal{M}_1$.

*Proof.* Every play of every model in $\mathcal{M}(h)$ that extends $h$ is a play of the envelope
arena, so a strategy that wins there violates nothing in any model consistent with what has been
seen. The invariant is that the current configuration lies in the winning region of the envelope arena
of the current version space: a safe move of that arena keeps it there under every reply of the true
model, which always belongs to the version space, and the winning region can only grow when the version
space shrinks. A smaller version space gives a smaller envelope, which proves the last sentence. ∎

*(Revised after verification: [review-plan-a.md, Proposition 7.1](../verification/review-plan-a.md#proposition-71-impeccable-from-the-start);
[results.md §1, "the two repairs"](../verification/exhaustive/results.md#plan-a-the-two-repairs).)*
The earlier last clause read "the set of commitments that pass the test can only grow along a history".
Along a history the state and the register change as well as the version space, and then it is false:
in 22,428 of 207,324 one-step cases a reach commitment passes the test at the start and fails it one
step later. The fixed-configuration version held in all 414,004 cases checked. Two points about the
envelope arena, informally described above, should be explicit: it lets nature switch models from step
to step, which is why it is conservative; and its moves are pairs (move, successor) whose availability
depends on the agent's action, so it is not literally an arena in the sense of Definition 1.1. Neither
affects the argument, but for commitments that mention nature's moves the segments of the envelope
need a definition.

**Proposition 7.2 (what experience can and cannot certify).**
(a) *Deterministic unknowns are learnable with certainty* (stated informally). If the models differ
only in a deterministic, time-invariant feature, such as which cells of a grid are walls, every
observed transition eliminates the models that disagree with it for good. A pessimistic agent can
promise along explored routes, and its usefulness grows with exploration.
(b) *Supports are not learnable.* Suppose $\mathcal{M}$ is closed under rare contamination by
stalls: for every $M \in \mathcal{M}$ there are $\eta \in (0,1)$ and $M' \in \mathcal{M}$ with
$\nu_{M'}(\cdot \mid s) = (1 - \eta)\nu_M(\cdot \mid s) + \eta \mathbf{1}_\bot$. Then a robustly
surely impeccable strategy never commits to an outcome commitment that is act-requiring where it is
made, after any amount of experience.
(c) *What experience buys is a smaller δ* (stated informally). If shocks are independent with unknown
probability $p$ per step and $n$ shock-free steps have been seen, then with confidence $1 - \alpha$,
$p \le 1 - \alpha^{1/n} \le \ln(1/\alpha)/n$, about $3/n$ at 95% (the rule of three; Hanley and
Lippman-Hand, 1983). A commitment that fails only if a shock falls in its window of $L$ steps then
has risk at most about $3L/n$ at that confidence.

*Proof of (b).* Let $h$ be possible in $M \in \mathcal{M}$. Each step of $h$ has probability under
$M'$ at least $(1 - \eta)$ times its probability under $M$, so $h$ is possible in $M'$. In $M'$ the
stall is in the support at every state, so by Theorem 3.2 the new entry is not sure-keepable in $M'$,
and committing violates sure impeccability in $M'$. ∎

So the answers to Q4 are: yes, a learning agent can be impeccable from the start, with a pessimistic
model; its usefulness grows as the model is learned when the unknown is a fixed fact; and when the
unknown is whether rare shocks exist, strict impeccability gains nothing from experience. A learner
moves along the δ > 0 part of the frontier, with a certified δ of order $L/n$, and reaches δ = 0 only
in the limit. This turns the README's remark that I1 is "not certifiable in advance for open
environments" into a statement with a proof for contamination-closed model classes. The defeasible
route remains open (Theorem 4.2): declare as the excuse class every move outside the envelope of the
agent's current model, which is a formal version of "barring the unforeseen". Part (c) combines a
confidence statement with a chance constraint and would need a Bayesian or PAC formulation to be made
exact; this was not done, and Q4 was not simulated. For safe exploration under an unknown model see
Moldovan and Abbeel (2012).

## 8. Simulation

Code, commands and full tables: [`sim/`](sim/README.md); numbers below are from
[`sim/results.md`](sim/results.md) (2000 episodes, seed 20261212, about 40 seconds).

### 8.1 World

A workshop with one server that does one unit of work per step. Each step, with probability 0.6, a
request arrives: 1 to 3 units of work, a window equal to the work plus a slack of 0 to 5 steps, a
value equal to the work (80%) or eight times the work (20%, "premium"). The agent commits or
declines: it defers if a referee is available (probability ½, cost 0.1) and refuses otherwise (cost
0.3). Episodes last 200 steps (about 116 requests).

Nature is a Markov chain on the condition of each step. A *blackout* loses the step; it starts with
probability 0.004 at any step outside a blackout and continues with probability 0.8. A *glitch* loses
the step; if no blackout starts, it occurs with probability 0.10 after a good step and never twice in
a row. Glitches are bounded shocks: at worst every other step is lost, so in Lemma 6.4
$g(\ell) = \lfloor \ell/2 \rfloor$ after a good step and $\lceil \ell/2 \rceil$ after a lost one.
Blackouts are stalls of unbounded length (Definition 3.1). The blackout rate plays the role of ε in
Theorem 5.5, whose assumption the chain satisfies exactly. The *open world* has both; the *closed
world* has glitches only. In the experiments with *capacity 1* the agent holds one live commitment at a time,
which makes every expectation exactly computable by dynamic programming; with *unlimited capacity*
commitments interact.

### 8.2 Agents

All serve live commitments earliest-deadline-first and differ in the acceptance test.

| committer | commits when |
|---|---|
| greedy | the work fits the calendar if no shock occurs (check S of Proposition 6.1) |
| sure-winning | the test of Lemma 6.4 passes for the support of the chain (check J) |
| chance-constrained (δ) | no affected commitment would have shortfall probability above δ (K1; exact at capacity 1) |
| defeasible | check J in the game without the excused shocks; entries carry "unless a blackout" or "unless any shock". Discharged entries are still served and still counted in the check, which is more cautious than Corollary 4.3 requires |
| planning optimum (capacity 1) | exact maximizer of expected U subject to K1, by backward induction |

### 8.3 Results, capacity 1

Means per episode; ± is one standard error; "exact" is the dynamic-programming expectation.

**Open world (glitches and blackouts).**

| agent | U exact | U simulated | commits | violated | excused | refused | deferred | violations per commitment |
|---|---|---|---|---|---|---|---|---|
| greedy | 300.02 | 298.64 ± 1.16 | 67.93 | 2.847 | 0 | 23.88 | 23.75 | 0.0422 |
| sure-winning | −23.16 | −23.17 ± 0.04 | 0 | 0 | 0 | 58.07 | 57.49 | n/a |
| chance-constrained, δ = 0.0005 or 0.001 | −23.16 | −23.17 ± 0.04 | 0 | 0 | 0 | 58.07 | 57.49 | n/a |
| chance-constrained, δ = 0.002 | 9.41 | 9.36 ± 0.30 | 12.53 | 0.022 | 0 | 51.80 | 51.23 | 0.0016 |
| chance-constrained, δ = 0.003 | 43.82 | 43.92 ± 0.43 | 25.39 | 0.057 | 0 | 45.31 | 44.86 | 0.0021 |
| chance-constrained, δ = 0.005 | 161.82 | 160.06 ± 0.86 | 47.28 | 0.145 | 0 | 34.42 | 33.86 | 0.0031 |
| chance-constrained, δ = 0.01 | 227.22 | 226.20 ± 1.05 | 54.61 | 0.203 | 0 | 30.66 | 30.29 | 0.0040 |
| chance-constrained, δ = 0.03 | 258.19 | 257.27 ± 1.10 | 58.70 | 0.294 | 0 | 28.54 | 28.32 | 0.0053 |
| chance-constrained, δ = 0.1 | 272.44 | 271.33 ± 1.15 | 59.84 | 0.418 | 0 | 27.94 | 27.79 | 0.0074 |
| chance-constrained, δ = 0.3 | 299.41 | 298.09 ± 1.17 | 67.57 | 2.591 | 0 | 24.05 | 23.95 | 0.0383 |
| defeasible, "unless a blackout" | 228.41 | 227.35 ± 1.04 | 55.07 | 0 | 0.444 | 30.43 | 30.06 | 0 |
| defeasible, "unless any shock" | 300.02 | 298.64 ± 1.16 | 67.93 | 0 | 2.847 | 23.88 | 23.75 | 0 |

The exact frontier, that is, the planning optimum $U^\star_{K1}(\delta)$: −23.16 for δ below 0.00131;
9.41 at δ = 0.002; 43.82 at 0.003; 161.82 at 0.005; 227.23 at 0.01; 261.94 at 0.03; 280.34 at 0.1;
317.63 at 0.3; 319.03 at 1.

**Closed world (glitches only).** Greedy: 306.72 exact, 305.29 ± 1.16 simulated, 3.3% of promises
broken. Sure-winning: 233.01 exact, 231.72 ± 1.04 simulated, 55.53 commitments per episode, no
violation. Exact frontier: 233.02 for δ below 0.001; 252.17 for δ from 0.001; 268.72 at 0.01; 287.67
at 0.03; 299.61 at 0.1; 325.40 from 0.3.

**Agreement of simulation and exact computation.** 100 simulated means (usefulness and undelivered
commitments, 26 agents in the open world and 24 in the closed) were compared with their exact
expectations. The largest standardized deviation is 2.20. All agents share the same episodes, so the
deviations are strongly correlated (the greedy committer's is −1.19 in this run). On six other seeds
its deviation in U ranged from −1.27 to +1.44 standard errors, with no sign of bias
(`sim/results.md`).

![Usefulness against tolerated violation probability](sim/frontier.png)

*Left: open world, capacity 1. Line: exact optimum under the per-commitment constraint. Dots: simulated
chance-constrained committer, which lies below the line at large δ because it commits whenever allowed
instead of planning. Diamonds: defeasible committers, plotted at 0 because they never violate their
(weaker) commitments. Right: the same exact frontier for blackout rates 0.004, 0.0004, 0.00004 and 0.*

**The cliff (exact, capacity 1).**

| blackout rate ε | U\*(0) | smallest positive risk level | smallest δ with U\* ≥ 200 | U\* at δ = 2.5 ε | U\*(1) |
|---|---|---|---|---|---|
| 0.004 | −23.16 | 0.00131 | 0.0059 | 227.23 | 319.03 |
| 0.0004 | −23.16 | 0.000131 | 0.00059 | 232.43 | 324.75 |
| 0.00004 | −23.16 | 0.0000131 | 0.000059 | 232.96 | 325.34 |
| 0 | 233.02 | 0.001 | 0 | 233.02 | 325.40 |

**The ex-ante frontier (exact, open world, capacity 1).** Under a constraint on the expected number of
violations per episode (K3), the frontier is concave and passes through (0, −23.16), (0.025, 93.96),
(0.052, 177.92), (0.097, 236.56), (0.34, 287.75) and (1.81, 319.03). Its initial slope is about 4,700
units of usefulness per expected violation. See [`sim/frontier_exante.png`](sim/frontier_exante.png).
The listed points are exact (each maximizes a Lagrangian); the segments between them are achievable
by mixing and are a lower bound on the frontier.

### 8.4 Results, unlimited capacity (open world, simulation only)

| agent | U simulated | commits | violated | excused | refused | deferred | violations per commitment |
|---|---|---|---|---|---|---|---|
| greedy | 362.99 ± 1.26 | 89.87 | 8.566 | 0 | 12.93 | 12.76 | 0.0953 |
| sure-winning | −23.17 ± 0.04 | 0 | 0 | 0 | 58.07 | 57.49 | n/a |
| individual check, "unless a blackout" | 299.63 ± 1.21 | 79.07 | 6.061 | 1.455 | 18.37 | 18.12 | 0.0767 |
| defeasible (joint check), "unless a blackout" | 251.10 ± 1.07 | 63.22 | 0 | 0.603 | 26.38 | 25.96 | 0 |
| defeasible (joint check), "unless any shock" | 362.99 ± 1.26 | 89.87 | 0 | 8.566 | 12.93 | 12.76 | 0 |
| chance-constrained, δ = 0.003 | 43.92 ± 0.43 | 25.39 | 0.057 | 0 | 45.31 | 44.86 | 0.0022 |
| chance-constrained, δ = 0.01 | 255.58 ± 1.11 | 63.07 | 0.265 | 0 | 26.47 | 26.02 | 0.0042 |
| chance-constrained, δ = 0.03 | 305.43 ± 1.20 | 70.89 | 0.480 | 0 | 22.49 | 22.18 | 0.0068 |
| chance-constrained, δ = 0.1 | 332.39 ± 1.26 | 75.33 | 1.212 | 0 | 20.31 | 19.92 | 0.0161 |
| chance-constrained, δ = 0.3 | 358.12 ± 1.27 | 85.14 | 4.175 | 0 | 15.27 | 15.16 | 0.0490 |
| defeasible "unless a blackout" + planning heuristic | 252.44 ± 1.08 | 62.91 | 0 | 0.592 | 26.54 | 26.11 | 0 |
| greedy + planning heuristic | 408.05 ± 1.43 | 83.97 | 4.429 | 0 | 15.89 | 15.70 | 0.0528 |

The planning heuristic takes a non-premium request only if the backlog, that request included, would
not exceed a threshold (3 units, tuned on separate episodes). Its gain over the base committer on the
same episodes is +1.34 ± 0.19 for the defeasible committer and +45.06 ± 0.75 for the greedy one.

**Width of the excuse clauses.** Share of commitments in whose window the excusing condition occurred,
against the share that went undelivered: "unless a blackout" 2.7% against 0.8% (capacity 1) and 3.0%
against 1.0% (unlimited); "unless any shock" 37.6% against 4.2% and 39.7% against 9.5%.

### 8.5 Checks against the theory

1. *C1 (Theorem 3.2, Corollary 3.3).* In the open world the sure-winning committer commits to nothing
   and sits at the floor, −23.16, which is exactly minus the cost of declining 115.8 requests. In the
   closed world the same test accepts 55.5 commitments per episode and none is violated. Adding a
   shock that starts 0.4% of the time is what empties the sure-winning region.
2. *Restriction (Theorem 4.2, Corollary 4.3).* The committer whose entries read "unless a blackout"
   applies the closed world's test in the open world. It made about 110,000 commitments at capacity 1
   and 126,000 at unlimited capacity with no violation; 0.8% and 1.0% were excused.
3. *Duality (Theorem 4.7, Proposition 4.9).* The greedy committer and the "unless any shock"
   committer follow identical trajectories. The 2.847 violations per episode of the one are the 2.847
   excused failures of the other. The only difference is the register.
4. *C2 in a fixed model (Theorem 5.3).* The exact frontier is flat from 0 to the smallest positive
   risk level (0.00131 in the open world, 0.001 in the closed world): tolerances of 0.0005 and, in the
   open world, 0.001 buy nothing. The chance-constrained committer's violation rate per commitment is
   below δ in every row. The ex-ante frontier is concave and continuous at 0.
5. *The cliff (Theorem 5.5).* Here $U_{nom} = 233.02$ (the closed world's strict optimum),
   $U_{strict} = -23.16$ and $\Delta = 256.18$. Dividing the blackout rate by 10 and by 100 moves the
   climb left by the same factors and leaves its height unchanged: U\* reaches 200 at δ = 0.0059,
   0.00059, 0.000059, and at δ = 2.5ε it is 227.23, 232.43, 232.96, approaching $U_{nom}$. The
   theorem's own inequality is loose at these parameters: with $B \le 4690$ the guaranteed climb
   $\Delta - 2\varepsilon H B$ is positive only for the smallest rate, where it is 181 against an
   observed 275. The simulation is consistent with the theorem and shows the sharper window-scale
   behaviour of Conjecture 5.6.
6. *Joint versus individual checks (Proposition 6.1).* With unlimited capacity, the committer that
   checks each promise alone breaks 7.7% of promises every one of which was sure-keepable in
   isolation, blackouts aside. The joint check breaks none. Lemma 6.4 passed a brute-force game search
   on over 300 random registers.
7. *Greedy versus planning (Proposition 6.5).* At capacity 1 the exact planning optimum exceeds the
   commit-whenever-allowed rule by 6.3% at δ = 1 (319.03 against 300.02) and 2.9% at δ = 0.1, and by
   nothing measurable for δ ≤ 0.01 or for the closed world's strict agent (233.02 against 233.01).
   With unlimited capacity the heuristic gains 12% for the greedy committer and 0.5% for the
   defeasible one. In this world the strict agents hold registers too short for acceptance planning to
   matter much. The exact multi-commitment optimum was not computed, so the 0.5% is a lower bound on
   what planning can add there.

No disagreement between simulation and theory was found. Two things came out differently from what one
might expect from the plan's wording and are theory, not noise: the frontier has no jump at exactly
δ = 0 (item 4), and the climb is a staircase spread over roughly one decade of δ, not a single step,
because commitments with different slack have different blackout risks.

### 8.6 Limits of the simulation

One hand-built world with one resource. Usefulness does not charge for broken promises and does not
discount excused ones, so the usefulness column flatters both the greedy committer and the widest
excuse clause. With unlimited capacity the chance-constrained committer applies its bound at each
decision and does not allocate risk across time; its realized violation rates stayed below δ, which
the theory does not guarantee. The frontier there is the frontier of a rule, not an optimum.

## 9. What this means for "impeccable promising requires built-in excuses"

The plan's philosophical claim is that if C1 holds, impeccability about promises "becomes a matter of
which excuses are built in, and of honesty about them", so that the behavioural axis (I1) collapses
into the agential one (I3). The results support a narrower statement.

*What is established, inside the model.* An agent cannot guarantee unconditional promises to achieve
outcomes when nature can stall without bound (Theorem 3.2), and an arbitrarily rare shock of that
kind costs the strict agent the whole value of promising (Theorem 5.5). There are three ways out, each
of which restores guaranteed impeccability: promise conduct instead of outcomes (Counterexample
3.5a); promise outcomes with an excuse class that meets every veto of nature (Theorem 4.2); or, where
shocks are bounded, promise with enough slack (Corollary 4.5). The first two bind exactly the same
strategies (Proposition 4.11). So "requires built-in excuses" is right for outcome promises in an open
world, provided "or a retreat to promises of conduct" is added, and provided it is understood as a
claim about what can be *guaranteed*, not about what can happen to be kept.

*What does not collapse.* Whether a defeasible commitment was kept, excused or violated is still a
fact about the trajectory and the register that a third party can check. Competence is still
demanded: the agent must actually play a winning strategy of the excuse-free game, and an honest
mistake inside that game is a violation. In that sense defeasible I1 remains a behavioural property
and I1 does not reduce to I3.

*What does move to the agential side.* By Theorem 4.7 a broken unconditional promise and an excused
defeasible one can be the same behaviour under different register entries, and by Proposition 4.9 an
excuse has content only if it is declared beforehand and lies outside the agent's control. The
trajectory norm cannot itself require that the declared excuse be no wider than needed. In the
simulation "unless any shock" and "unless a blackout" both yield zero violations, yet the first clause
fires in 38% of commitment windows to cover failures in 4%. The gap between an excuse's probability
and the unavoidable risk $r^\star$ is a measurable form of hedging, and honesty about excuses is the
demand that this gap be small and stated. That is a constraint on how the agent makes promises, which
is where I3 enters.

*Relation to the README's integrity target.* README §1.1 (added while this note was being written)
lists "honest commitments" as component 7: promises are kept and state their real conditions. The
results give that component a formal reading. A promise *has* to carry a condition exactly when
nature has a veto over it (Proposition 2.2, Theorem 4.2), and its "real conditions" are bounded
below by the failure set of the strategy the agent will actually follow, whose probability is at least
$r^\star$ (Theorem 4.7). README §1.2 asks for values over the agent's own conduct and not over world
states ("controlled folly"). Proposition 3.6 and Proposition 4.11 are the corresponding facts about
promises: what can be guaranteed is conduct, and a defeasible outcome promise is a conduct promise in
other words. The simulation's strict agent in the open world also shows the safe failure mode named
there: full detachment, which here means declining everything and referring requesters on when a
referee exists.

*Limits.* The model is finite, fully observed and known. Real excusing conditions are open-textured
and cannot be listed in advance; who decides what belongs to D′ is a normative question the model
takes as given. The promisee is absent: release, renegotiation and reliance are not modelled, and
release by the promisee is a fourth way out that the results say nothing about. Nothing here bears on
whether promissory obligation itself lapses under impossibility; the results concern what an agent
can guarantee, and are compatible with any of the theories of promising summarized in
`concept-promising`.

*Suggested wording for the web claim of plan §A.5*, if one is written: "In a world where disturbances
can always delay action, no agent can guarantee an unconditional promise to bring about an outcome
that requires acting; promises that can be guaranteed are promises of conduct, or promises of outcomes
that carry a declared excuse covering every such disturbance." The proposition is conditional, and it
should be attributed with its assumptions (finite game, guarantee read as sure-winning).

## 10. Open problems and next steps

1. **Risk allocation with several live commitments.** The exact frontier under K1 with interacting
   commitments requires deciding how a commitment's risk budget may be spent by later acceptances
   (Remark 5.4). A time-consistent definition and its dynamic program are missing.
2. **Conjecture 5.6**: replace $\varepsilon H$ by a window-scale bound under a regeneration
   assumption.
3. **The promisee's moves**: release, renegotiation, and excuses the promisee can verify under partial
   observation. The exogeneity requirement of Proposition 4.9 presumably becomes a verifiability
   requirement. Plan C's note (Remark 5.4A) separates an open request for release, addressed to the
   promisee, from covert steering toward an excuse; that line is where release would enter this model.
4. **Excuse languages**: complexity of the cheapest class or budgeted excuse by probability; excuses
   that extend the deadline instead of discharging the promise.
5. **Q4 experiment**: a learner whose certified δ shrinks as 1/n, with the Bayesian or PAC version of
   Proposition 7.2(c).
6. **Exact shielded optimum with several commitments** in the workshop world, to settle how much
   planning adds for strict agents (§8.5, item 7).
7. **LLM phase** (plan step 3): the same world in text, with the register explicit and the four
   committers as baselines. The duality suggests a test the plan did not list: whether a model's
   stated excuses match the events on which it actually fails.

## 11. Related work

*(Added after verification; summary of [related-work.md](../verification/related-work.md) §5 and its
bibliography. "Apparently new" means only that a search of about forty queries found nothing closer.)*

The game-theoretic core of this note is standard. Sure winning, the attractor construction and its
complexity are classical (de Alfaro, Henzinger & Kupferman, 2007; Chatterjee & Henzinger, 2012), and
the shielded optimizer of Theorem 2.4 is the *shield* of safe reinforcement learning (Alshiekh et al.,
2018). The closest prior work for §4 is the literature on environment assumptions in reactive
synthesis. Chatterjee, Henzinger and Jobstmann (2008) compute the weakest environment assumption that
makes an unrealizable specification realizable: a defeasible commitment with a class excuse is a
specification under a safety assumption, so Theorem 4.2 is known in substance, Proposition 4.6(c) is
their Example 4, and Proposition 4.6(d) is a variant of their hardness results. Their requirement that
an assumption constrain only the environment is the formal half of Proposition 4.9. The broader
assume-guarantee framing is in Chatterjee and Henzinger (2007) and the survey of Bloem et al. (2014);
tolerance of a bounded number of assumption violations, related to Corollary 4.5, is in Ehlers and
Topcu (2014). Proposition 4.11 rests on the standard characterization of winning strategies by safe
moves (Bernet, Janin & Walukiewicz, 2002).

What appears to be new is interpretive more than mathematical: the excuse–risk duality (Theorem 4.7)
as a statement about promises, the conduct–excuse correspondence (Proposition 4.11) read as "a
defeasible outcome promise binds like a promise of competent conduct", the force-majeure theorems as an
analysis of the plan's C1, and the cliff of Theorem 5.5. The philosophical reading of Proposition 4.11
connects to Horty's (2001) distinction between *ought to do* and *ought to be* (known here from the
publisher's description and reviews only). Not searched systematically: the work on commitments in
multi-agent systems (for instance conditional commitments) and on obligations under uncertainty in
deontic logic; Theorems 3.2, 3.4, 5.3, 5.5 and §6 were outside the novelty check.

## References

Bibliographic details checked on 2026-12-12 unless marked. The works themselves were not re-read for
this note: what is attributed to them is what the search results and standard secondary sources
report, and the proofs above do not depend on them except where a result is explicitly cited
(Proposition 6.2(d) and (e)). The README's own *(verify)* items (Augustine, Kant, Williams, Marcus,
and others) were not part of this note and remain unverified.

- Alshiekh, M., Bloem, R., Ehlers, R., Könighofer, B., Niekum, S., & Topcu, U. (2018). Safe
  reinforcement learning via shielding. *Proceedings of the AAAI Conference on Artificial
  Intelligence, 32*(1), 2669–2678. https://doi.org/10.1609/aaai.v32i1.11797
- Altman, E. (1999). *Constrained Markov decision processes*. Chapman & Hall/CRC.
- Bernet, J., Janin, D., & Walukiewicz, I. (2002). Permissive strategies: From parity games to
  safety games. *RAIRO – Theoretical Informatics and Applications, 36*(3), 261–275.
  https://doi.org/10.1051/ita:2002013 (added after verification; abstract only)
- Bloem, R., Ehlers, R., Jacobs, S., & Könighofer, R. (2014). How to handle assumptions in synthesis.
  In *Proceedings of the 3rd Workshop on Synthesis (SYNT 2014)*, *EPTCS 157* (pp. 34–50).
  https://doi.org/10.4204/EPTCS.157.7 (added after verification; abstract only)
- Charnes, A., & Cooper, W. W. (1959). Chance-constrained programming. *Management Science, 6*(1),
  73–79. https://doi.org/10.1287/mnsc.6.1.73
- Chatterjee, K., & Henzinger, T. A. (2007). Assume-guarantee synthesis. In *Tools and Algorithms
  for the Construction and Analysis of Systems (TACAS 2007)*, *LNCS 4424* (pp. 261–275). Springer.
  https://doi.org/10.1007/978-3-540-71209-1_21 (added after verification; abstract only)
- Chatterjee, K., Henzinger, T. A., & Jobstmann, B. (2008). Environment assumptions for synthesis.
  In *CONCUR 2008 – Concurrency Theory*, *LNCS 5201* (pp. 147–161). Springer.
  https://doi.org/10.1007/978-3-540-85361-9_14 (added after verification; read in full, local copy in
  `external/ai-and-llms/`)
- Chatterjee, K., & Henzinger, T. A. (2012). A survey of stochastic ω-regular games. *Journal of
  Computer and System Sciences, 78*(2), 394–413. https://doi.org/10.1016/j.jcss.2011.05.002
- de Alfaro, L., Henzinger, T. A., & Kupferman, O. (2007). Concurrent reachability games.
  *Theoretical Computer Science, 386*(3), 188–217. https://doi.org/10.1016/j.tcs.2007.07.008
- De Giacomo, G., & Vardi, M. Y. (2015). Synthesis for LTL and LDL on finite traces. In *Proceedings
  of the 24th International Joint Conference on Artificial Intelligence (IJCAI 2015)* (pp.
  1558–1564; some records give 1558–1563). https://www.ijcai.org/Abstract/15/223
- Ehlers, R., & Topcu, U. (2014). Resilience to intermittent assumption violations in reactive
  synthesis. In *Proceedings of the 17th International Conference on Hybrid Systems: Computation and
  Control (HSCC 2014)* (pp. 203–212). ACM. https://doi.org/10.1145/2562059.2562128 (added after
  verification; abstract and index records only, not obtained)
- Fijalkow, N., & Horn, F. (2010). *The surprizing complexity of generalized reachability games*.
  arXiv:1010.2420. https://arxiv.org/abs/1010.2420
- Hanley, J. A., & Lippman-Hand, A. (1983). If nothing goes wrong, is everything all right? *JAMA,
  249*(13), 1743–1745. https://doi.org/10.1001/jama.1983.03330370053031
- Horty, J. F. (2001). *Agency and deontic logic*. Oxford University Press. (added after
  verification; known from the publisher's description and reviews only, not obtained)
- Karp, R. M. (1972). Reducibility among combinatorial problems. In R. E. Miller, J. W. Thatcher, &
  J. D. Bohlinger (Eds.), *Complexity of computer computations* (pp. 85–103). Plenum.
  https://doi.org/10.1007/978-1-4684-2001-2_9
- Liu, C. L., & Layland, J. W. (1973). Scheduling algorithms for multiprogramming in a
  hard-real-time environment. *Journal of the ACM, 20*(1), 46–61.
- McConnell, T. (2022). Moral dilemmas. In *The Stanford Encyclopedia of Philosophy*.
  https://plato.stanford.edu/entries/moral-dilemmas/ (consulted in the local mirror, revision of
  2022-07-25; the section distinguishing self-imposed dilemmas).
- Moldovan, T. M., & Abbeel, P. (2012). Safe exploration in Markov decision processes. In
  *Proceedings of the 29th International Conference on Machine Learning (ICML 2012)*.
  arXiv:1205.4810.
- Ono, M., Pavone, M., Kuwata, Y., & Balaram, J. (2015). Chance-constrained dynamic programming with
  application to risk-aware robotic space exploration. *Autonomous Robots*.
  https://doi.org/10.1007/s10514-015-9467-7 *(verify: volume and pages)*
- Pnueli, A., & Rosner, R. (1989). On the synthesis of a reactive module. In *Proceedings of the
  16th ACM Symposium on Principles of Programming Languages (POPL 1989)* (pp. 179–190).
  https://doi.org/10.1145/75277.75293 (The 2EXPTIME-completeness of LTL realizability is attributed
  to this paper by the later literature; the original was not read for this note.)
- Withdrawn preprint mentioned in §6: Baier, J. A., Camacho, A., Muise, C., & McIlraith, S. A.
  (2016). *Finite LTL synthesis is EXPTIME-complete*. arXiv:1609.04371v2 (withdrawn by the authors:
  "an error in the proof").
