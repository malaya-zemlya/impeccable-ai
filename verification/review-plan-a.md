# Adversarial review of the proofs in Plan A

Object: [`../plan-a/note.md`](../plan-a/note.md) ("Impeccable promising in a finite game"), as of
2026-12-12, branch `impeccable-ai`. The reviewer read the note cold, wrote independent code from its
definitions (see [`exhaustive/`](exhaustive/README.md)) and tried to break each statement. The note
was not edited.

Verdict scale: **CORRECT** (statement and proof hold as written, possibly with a wording remark),
**FIXABLE GAP** (the statement or proof needs an added hypothesis or a reworded clause; the fix is
given), **FALSE** (counterexample), **UNCLEAR**.

## Summary

| Result | Verdict | One-line reason |
|---|---|---|
| Thm 2.4 (shielded optimizer) | (i), (iii) **CORRECT**; (ii) **FIXABLE GAP** | The first sentence of (ii) fails for commitments that constrain the agent's own responses; add "commitments do not depend on the response component" |
| Thm 3.2 (stall form) | **CORRECT** | One wording remark on the parenthetical about pending requests |
| Thm 3.4 (unbounded form) | **CORRECT** | |
| Thm 4.2 (restriction) | **CORRECT** | |
| Cor 4.5 (budgeted excuses) | **CORRECT** | Uses the standing assumption of Def 4.1 that a non-stall move is available everywhere |
| Prop 4.6 (sufficient classes) | **CORRECT** | (a)–(d) all hold; the hitting-set reduction was re-derived and machine-checked |
| Thm 4.7 (excuse–risk duality) | **CORRECT** | |
| Prop 4.9 (exogenous and declared) | **CORRECT** | "Excludes nothing" in (a) is loose wording |
| Prop 4.11 (conduct–excuse) | **CORRECT** | Including the parenthetical convention for prefixes with no safe move |
| Thm 5.3 (no jump at zero) | **CORRECT** | |
| Thm 5.5 (the cliff) | **CORRECT** | Two wording remarks on the statement |
| Prop 6.1 (S, I, J) | **CORRECT** | |
| Prop 7.1 (pessimistic learner) | Main claim **CORRECT**; last clause **FIXABLE GAP** | "The set of commitments that pass the test can only grow along a history" is false as worded (the state changes); true for a fixed configuration |

No result on the list is false. Two statements need a repair (Thm 2.4(ii), Prop 7.1 last clause);
the rest are wording remarks. Every verdict except Prop 4.6(d)'s NP membership and the asymptotic
parts of Thm 5.3 and 5.5 is backed by a mechanical check; coverage is in
[`exhaustive/results.md`](exhaustive/results.md).

## Theorem 2.4 (the surely impeccable agent is a shielded optimizer)

**(i) CORRECT.** The "if" direction uses the convention of Definition 2.1 that an entry which has
just been settled still belongs to the configuration at that moment; with it, "all reachable
configurations in Win" excludes a violated entry at the step it is settled. The "only if" direction
uses determinacy (Prop 2.2(b)) from the offending configuration and prepends a nature behaviour that
reaches it. Both steps are sound.

**(ii) FIXABLE GAP.** Two points.

1. *"Every e ∈ Win has a safe move whose response is refuse or defer."* The proof takes a strategy
   that keeps all live entries and replays "its first action, played with the response refuse". This
   assumes that replacing the response changes neither the dynamics nor whether the old entries are
   kept. Under Definition 1.2 a commitment is any set of segments, and by §1.2 "the agent's action
   includes a response", so a commitment may constrain responses. A conduct commitment whose
   permitted set at some prefix contains only commit moves is legal.

   *Counterexample (machine-checked, `plan_a_requests.py`, "gap example").* One world state path, one
   action, H = 2. Request q0 (pending at step 0, horizon 2) carries the conduct commitment "if a
   request is pending at the next step, answer it with commit". Request q1 (pending at step 1,
   horizon 1) is trivially keepable. After committing to q0 the configuration at step 1 is in Win,
   and its only safe move is the commit move; refuse and defer both violate q0.

   *Fix.* Add to the model, or to the theorem: commitments are insensitive to the response
   component of the agent's moves (true of all outcome commitments and of conduct commitments
   over the non-response part of the action), and the transition function does not depend on the
   response. With that hypothesis the proof is complete. The check on 11,400 random request games
   (reach and maintenance commitments) found no violation of (i)–(iii).

2. *"A strategy is surely impeccable iff it only plays safe moves."* "Safe" is defined only at
   configurations in Win, and a strategy may do anything at configurations it never reaches. Read:
   "iff at every configuration reachable under it, it plays a safe move". This is how the proof
   uses it.

**(iii) CORRECT.** By Lemma 2.3 a mixed strategy is almost surely impeccable iff every pure
strategy in its support is surely impeccable; usefulness is linear in the mixture. The brute-force
maximum over all surely impeccable pure strategies equalled the pruned-MDP value in every game
checked (exact arithmetic).

## Theorem 3.2 (force majeure, stall form)

**CORRECT.** Nature's constant reply ⊥ is a legal behaviour against every strategy, and it yields
the constant state sequence.

Wording remark. The parenthetical after Definition 3.1 lets the stall freeze "only the part of the
state the commitment speaks about". Then "act-requiring at s" must be read on that part: the
commitment depends only on the frozen component and is violated when that component stays constant.
As literally defined (the constant sequence of *full* states violates it) the hypothesis would not
match what a partial stall produces.

Exhaustive check: all 1.09 million stall arenas in nine size classes up to 4 states (2.18 million
arena–horizon pairs), all outcome commitments where there are at most 2¹⁶ of them (2.3·10¹⁰
commitment instances), every strategy; no act-requiring commitment was sure-keepable. A control run without the stall hypothesis finds such
commitments, so the check can fail.

## Theorem 3.4 (force majeure, unbounded form)

**CORRECT.** Nature moves second and can pick, at each step, a move that produces any prescribed
successor. Checked on all 49,340 unbounded arenas in six size classes (98,844 arena–horizon pairs) with every
outcome commitment (7.3·10⁷ instances): sure-keepable iff trivial, in both directions.

## Theorem 4.2 (restriction)

**CORRECT.** The per-strategy statement is the identity "fragments of σ in G that contain no move of
D′ = fragments of σ in G ∖ D′", and the "hence" needs only that a strategy of G ∖ D′ extends
arbitrarily to the histories of G that contain a D′ move. The hypothesis that Av(s) ∖ D′ is nonempty
(Definition 4.1) is used and is needed for the restricted arena to exist.

Checked per strategy and for existence, with every commitment (every set of segments) where the
universe has at most 16 segments and by an equivalent fragment-set identity elsewhere: 1.99 million
arena–horizon pairs, 9.1 million (arena, D′, s) cases, 2.3·10¹¹ explicit commitments.

## Corollary 4.5 (budgeted excuses)

**CORRECT.** Both directions were re-derived. In the "only if" direction nature's play (stall for
the first min(k, T) steps, then a stall-free veto of the restricted arena for the remaining
T − k < dist(s) steps) uses at most k stalls, so the excuse does not fire; the veto exists against
history-dependent strategies by Prop 2.2(b). The case k ≥ T is handled. dist(s) = ∞ is covered.

Checked on 22,922 arenas, 8.07 million (arena, G, s, T, k) cases with T ≤ 6 and k ≤ T + 1; a
brute-force pass over all strategies agrees with the dynamic programme on 57,291 cases. The
off-by-one variants (T − 1, T + 1) are detected as false by the mutation tests. Counterexample
3.5(b), the same statement with the budget in the state, was checked separately (`extras.py`).

## Proposition 4.6 (which excuses)

**CORRECT.**
(a) Monotonicity is immediate; it relies on D′ ⊆ D_sh and on an ordinary move being available
everywhere, so every restricted arena exists.
(b) Follows from (a) and Thm 4.2.
(c) The two-routes arena was built and solved: the sufficient classes are {b1}, {b2}, {b1, b2}; the
minimal ones are {b1} and {b2}. Non-unique minimal classes occur in 86,896 of the 2.0 million
enumerated cases.
(d) The reduction is right: a class D′ meets B_i iff some door of B_i cannot be blocked at stage i,
and stages are independent because the play dies on the first failure. Membership in NP holds even
for a binary deadline, since W_j stabilizes after at most |S| iterations. The reduction was checked
on 5,020 set systems with universe ≤ 4 and at most 3 sets (74,640 (system, D′) pairs): D′ is
sufficient iff it is a hitting set, and the optima agree.

## Theorem 4.7 (excuse–risk duality)

**CORRECT.** The key identity "σ surely keeps φ | E iff Fail(σ) ⊆ E" needs every move sequence that
is available against σ to lie in the support of μ. That holds because ν has support exactly Av(s)
(§1.1) and, under exogeneity, the set of available sequences is the same for every strategy. The
minimum over mixed strategies is attained at a pure one.

Checked with exact arithmetic on i.i.d. and Markov exogenous natures: 5.2 million commitments,
every excuse event E ⊆ D^T (1.1·10⁹ (commitment, E) pairs), every pure strategy. Both displayed
statements hold in every case.

Remark (not a gap). The theorem is stated for exogenous nature, and it must be: without exogeneity
μ is not defined, and the note says so in Remark 4.10.

## Proposition 4.9 (an excuse must be exogenous and declared)

**CORRECT.** Both parts are immediate.

Wording remark on (a). "A surely kept defeasible version that excludes nothing" overstates:
φ | E° still excludes the fragments outside φ whose first action is not a°. What the argument
shows, and what the following paragraph uses, is that this version is surely keepable whatever φ is
(the empty commitment included), so keeping it says nothing about φ. Checked for every φ on 17,528
arena–horizon pairs.

## Proposition 4.11 (conduct–excuse correspondence)

**CORRECT.** The chain "surely keeps φ | E_{D′} ⇔ wins φ in G ∖ D′ ⇔ plays only safe moves on the
reachable histories of G ∖ D′ ⇔ surely keeps κ" is sound. The reviewer's worry was the convention
for prefixes at which no safe move exists (κ permits everything there). It is harmless under the
stated hypothesis: the root is in Win′, a safe move from a Win′ prefix leads only to Win′ prefixes
under replies outside D′, so a prefix outside Win′ with no D′ move so far is reached only after an
unsafe move, and κ is then already violated.

Checked with κ built exactly as in the statement, for every strategy of G: 6.2·10⁸ commitments,
5.3·10⁸ of them meeting the hypothesis, no disagreement. Without the hypothesis the equivalence
fails for every commitment tested (as it should: κ then permits everything at the root), and a
mutation that computes "safe" in G instead of G ∖ D′ is detected.

## Theorem 5.3 (no jump at zero in a fixed model)

**CORRECT.** (a) is a statement about the upper boundary of the convex hull of finitely many
points; expected usefulness, Pr(V ≥ 1) and E[V] are all linear in the mixing weights, and the
always-declining strategy puts a point at cost 0. (b) is a statement about a finite set of risk
levels. Proposition 5.2, on which both rest, was checked on every strategy of 11,400 games: the
three constraints at δ = 0 admit exactly the surely impeccable strategies. The numerical checks of
(a) and (b) on those games are sanity checks only; they add nothing to the proof.

## Theorem 5.5 (the cliff near zero)

**CORRECT.** The coupling (one ε-coin per step taken from an ordinary-reachable state, N = no coin
says shock) gives Pr(N) = (1 − ε)^H exactly, because the state stays ordinary-reachable until the
first shock. Items 1–3 follow as written; the second iterated limit uses that E_ε[U] is a
polynomial in ε for each of finitely many strategies.

Checked exactly on 4,800 random families (H = 2, every pure strategy) at ε = 1/2, 1/4, 1/10,
1/100: items 1, 2 (K1, K2, K3), 3 and 4 hold in all 19,200 (family, ε) cases; the bound
Δ − 2εHB is positive in 1,923 of them, so the check is not vacuous.

Wording remarks.
1. "Arenas that differ only in nature's law": the availability map also differs between ε = 0 and
   ε > 0 (shocks are unavailable in G₀). The proof handles this correctly.
2. Item 4: "no strategy that is optimal in the shock-free model" means optimal *among the
   strategies surely impeccable in G₀*, and "is surely impeccable against the shocks" refers to
   some extension of that strategy to histories containing shocks.

## Proposition 6.1 (three checks)

**CORRECT.** J ⇒ I and J ⇒ S are immediate. The three separating examples were built as arenas and
solved: "two jobs, one slot" gives (S, I, J) = (no, yes, no); a reach commitment in a stall world
gives (yes, no, no); "two unit jobs due in two steps, at most one stall in any two" gives
(yes, yes, no). On 1.66 million registers of two commitments, exactly the five combinations
consistent with J ⇒ I ∧ S occur and each of them occurs.

## Proposition 7.1 (impeccable from the start)

**Main claim CORRECT.** The invariant is: the current configuration is in Win of the envelope arena
of the current version space. A safe move of that arena keeps it under every reply of the true
model (the true model is always in the version space), and Win can only grow when the version
space shrinks. Checked on 14,400 model classes with every admissible choice of safe move, in every
model of the class: 2.3 million plays, no violation.

**Last clause FIXABLE GAP.** "The set of commitments that pass the test can only grow along a
history" is false as worded: along a history the state and the register change. In 22,428 of
207,324 one-step cases a reach commitment passes the test at the start and fails it one step later.
What the proof shows is monotonicity for a fixed configuration: if a commitment passes at a
configuration under version space 𝓜₁, it passes at the same configuration under any 𝓜₂ ⊆ 𝓜₁
(414,004 cases checked). Reword accordingly.

Definition remark. The envelope arena is described informally. Two points should be made explicit:
(1) the envelope lets nature switch models from step to step, which is why it is conservative;
(2) its moves are pairs (move, successor), whose availability depends on the agent's action, so it
is not literally an arena in the sense of Definition 1.1. Neither affects the argument, but with
commitments that mention nature's moves the "segments" of the envelope need a definition.

## Other observations (outside the list)

- Corollary 3.3: the floor is minus the expected cost of the *cheapest* way of declining
  (deferral where available), not of "declining" in general.
- Counterexample 3.5(b) and (c) were machine-checked (`extras.py`) and hold.
- Proposition 6.2(c): the Hamiltonian-circuit reduction was checked on all digraphs with 2, 3 and 4
  vertices and on 48,000 random digraphs with 5 vertices; the register is jointly keepable iff a
  Hamiltonian circuit exists.
- Remark 4.8's existence claim (a class excuse strictly likelier than r\*, a budgeted excuse
  matching it) holds in the stall chain used by `mutation_tests.py`.
- Remark 4.10 (moral hazard when the excuse is not exogenous) is the reason Plan C's Proposition
  5.4 fails for the TV rule when a register entry is costly to keep: there the excuse is revision,
  which the agent can influence. See `exhaustive/results.md`, Plan C.
