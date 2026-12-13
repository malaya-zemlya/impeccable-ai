# Results of the exhaustive small-instance checks

Run of 2026-12-12 on branch `impeccable-ai`, 12 worker processes, master seed 20261212. Commands
and method: [`README.md`](README.md). Raw counters: `results_plan_a.json`,
`results_plan_a_requests.json`, `results_plan_c.json`, `results_extras.json`.

Run times: `plan_a_checks.py` 5 min 6 s, `plan_a_requests.py` 22 s, `plan_c_checks.py` 4 min 43 s,
`extras.py` 1 s, `mutation_tests.py` 28 s.

**Bottom line.** No statement of Plan A failed. In Plan C every statement holds in the precise
form given below, and five statements need a qualification that the note does not state; each
qualification comes with a minimal counterexample to the unqualified wording (section 3).

"Violations" below means violations of the precise version stated in the same row. A count of
"arenas" for Plan A is a count of (arena, horizon) pairs: the same arena checked at two horizons
is counted twice.

## 1. Plan A

| Result | Precise version checked | Coverage | Violations |
|---|---|---|---|
| Prop 2.2 (tooling) | Brute force over strategies = backward induction = "s ∈ W_T" for reach commitments; brute force = backward induction for random commitments | 10,728 arenas; 229,824 reach cases; 121,824 random commitments | 0 |
| Thm 3.2 | In every arena with a stall available at every state: no outcome commitment that the constant sequence violates is sure-keepable; Reach_T(G) is sure-keepable at s iff s ∈ G | 2,184,661 arenas (1,089,421 distinct, 9 size classes up to 4 states, 3 actions, 3 moves), T ≤ 3; 58.6 million strategies; all 2.35·10¹⁰ outcome commitments where the universe has ≤ 16 state sequences, a fragment-set identity elsewhere (15,480 cases); 59.1 million reach cases | 0 |
| Thm 3.2, control | Without the stall hypothesis the conclusion fails somewhere | 1,152 (arena, s) cases; 624 of the 990 non-stalling ones have a sure-keepable act-requiring commitment | n/a |
| Thm 3.4 | In every unbounded arena: an outcome commitment is sure-keepable at s iff it contains every state sequence from s | 98,844 arenas (49,340 distinct), T ≤ 3 (T ≤ 2 for the larger classes); all 7.33·10⁷ outcome commitments; 2.6 million strategies | 0 |
| Thm 4.2 | For every strategy σ of G and every commitment φ: σ keeps φ ∣ E_{D′} on all its fragments in G iff σ keeps φ on all its fragments in G ∖ D′ (σ replayed in a separately built restricted arena). And: some strategy of G keeps φ ∣ E_{D′} iff some strategy of G ∖ D′ (enumerated independently) keeps φ | 1,991,286 arenas (every arena with (states, actions, moves) = (2,2,2), (2,2,3), (2,3,2) or (3,2,2) at T = 1 and 2, every (2,2,2) arena at T = 3, and samples of (2,2,3) at T = 3 and (3,2,3) at T = 2); 9.13 million (arena, D′, s) cases; 49.2 million strategies; 2.26·10¹¹ explicit commitments (all of them where the universe has ≤ 16 segments) | 0 |
| Cor 4.4 | Reach_T(G) ∣ E_{D′} is sure-keepable at s iff s ∈ W^{D′}_T | inside the Prop 4.6 sweep: 2.02 million (arena, G, T, s) cases × all classes D′ | 0 |
| Cor 4.5 | For s ∉ G: "Reach_T(G) unless more than k stalls" is sure-keepable iff dist(s) + k ≤ T (dist = ∞ allowed) | 22,922 arenas with up to 5 states; T ≤ 6, 0 ≤ k ≤ T + 1; 8,067,222 cases; 57,291 of them also by brute force over strategies | 0 |
| Prop 4.6(a),(b) | Suff is upward closed; it is nonempty iff the full shock set is in it | 284,984 arenas with 2 or 3 shock moves; 2,019,112 (arena, G, T, s) cases | 0 |
| Prop 4.6(c) | The two-routes arena has exactly the minimal classes {b₁}, {b₂} | 1 arena; in the sweep 86,896 cases have two or more minimal classes | 0 |
| Prop 4.6(d) | In the hitting-set arena, D′ is sufficient iff D′ meets every B_i; smallest sufficient class = smallest hitting set | all 5,020 set systems with (universe size, number of sets) in {2, 3} × {1, 2, 3} or {4} × {2, 3}; 74,640 (system, D′) pairs | 0 |
| Thm 4.7 | Exogenous stochastic nature (i.i.d. moves, and the product form S = X × Z with ν depending on z). (1) min{μ(E) : E ⊆ D^T, φ ∣ E sure-keepable} = min_σ Pr_σ(φ violated), with the left side computed by listing every E. (2) For every pure σ: Pr_σ(violated) = min{μ(E) : σ surely keeps φ ∣ E} (equivalent to the "moreover" for all δ) | 15,539 (arena, s, ν) instances; T ≤ 3; 5,217,610 commitments (every commitment for the nine shapes with at most 16 segments); 1.09·10⁹ (commitment, E) pairs; 80.8 million (commitment, strategy) pairs; exact arithmetic | 0 |
| Prop 4.9(a) | With E° = "the first action is a°": every strategy starting with a° surely keeps φ ∣ E° for every φ (the empty φ included); a strategy starting otherwise keeps φ ∣ E° iff it keeps φ | 17,528 arenas; 101,712 (arena, s, a°) cases; 4.0·10⁸ commitments | 0 |
| Prop 4.9(b) | σ surely keeps φ ∣ E iff Fail(σ) ⊆ E, so Fail(σ) is the least excuse event that works for σ | inside the Thm 4.7 sweep | 0 |
| Prop 4.11 | With κ built as in the statement (safe moves of G ∖ D′ at prefixes with no D′ move so far; everything permitted at prefixes outside Win′ and after a D′ move): for every strategy σ of G and every φ that is sure-keepable in G ∖ D′, σ surely keeps φ ∣ E_{D′} iff σ surely keeps κ | 30,386 arenas, T ≤ 3; 201,850 (arena, D′, s) cases; 769,322 strategies; 621 million commitments, 534 million of them meeting the hypothesis | 0 |
| Prop 6.1 | J ⇒ I and J ⇒ S; each of the five consistent truth-value combinations of (S, I, J) occurs; the three examples of the proof, built as arenas, give (S, I, J) = (0,1,0), (1,0,0), (1,1,0) | 1,658,928 registers of two reach or maintenance commitments on 5,716 arenas; combinations observed: 000: 928,663; 010: 32,096; 100: 181,213; 110: 5,653; 111: 511,303 | 0 |
| Prop 6.2(c) | In the constructed arena the register is jointly keepable iff the digraph has a Hamiltonian circuit | all digraphs on 2, 3, 4 vertices (4,164) and 48,000 random ones on 5 vertices | 0 |
| Thm 2.4(i) | For every pure strategy: V = 0 on every consistent play iff every configuration reachable under it is in Win (Win by backward induction, V from complete plays) | 11,400 random request games (H = 2 with three responses, H = 2 and 3 with two), reach and maintenance requests; 2,387,032 strategies, 12.3 million plays | 0 |
| Thm 2.4(ii) | Every reachable configuration in Win has a safe move that declines; a strategy is surely impeccable iff at every reachable configuration it plays a safe move; a safe commit move exists iff the register with the new entry is in Win | same games; 11.6 million configurations in Win | 0 for outcome commitments. **Fails for commitments about responses**: see below |
| Thm 2.4(iii) | max of E[U] over all surely impeccable pure strategies = value of the MDP with unsafe moves deleted (random full-support nature, exact) | same games | 0 |
| Lemma 2.3, Prop 5.2 | For every pure strategy: surely impeccable ⇔ Pr(V ≥ 1) = 0 ⇔ E[V] = 0 ⇔ largest conditional risk over commit histories = 0 | same games | 0 |
| Thm 5.3 | Sanity only: U\*(0) is the shielded optimum; U\* under K2, K3 is monotone, concave on sampled points and within (U_max − U\*(0))·δ/c_min of U\*(0); U\* under K1 is constant below the least positive risk level | 86,933 evaluation points | 0 |
| Thm 5.5 | Items 1, 2 (K1, K2, K3), 3 and 4 as stated, with U\* computed over all pure strategies (a lower bound on the mixed optimum for K2, K3, which is what item 2 needs) | 4,800 random families (H = 2, one shock move, time counted in the state); ε ∈ {1/2, 1/4, 1/10, 1/100}; 19,200 (family, ε) cases; 469,136 strategies; Δ > 0 in 1,026 families; the bound Δ − 2εHB is positive in 1,923 cases | 0 |
| Prop 7.1 | For every model class, every commitment that passes the envelope test at the start, every true model in the class and every way of choosing an envelope-safe action at each history: the configuration stays in Win of the current envelope and the commitment is kept. Also: for a fixed configuration, passing is monotone under shrinking the version space | 14,400 classes of 2 or 3 arenas; 220,800 commitments, 96,040 passing; 2,306,415 plays; 414,004 monotonicity cases | 0. **The last clause read literally fails**: see below |
| CE 3.5(b) | Stall budget tracked in the state: Reach_T(G) sure-keepable at s ∉ G iff dist(s) + k ≤ T | 1,348 arenas, k ≤ 2, T ≤ 4; 76,173 cases | 0 |
| CE 3.5(c) | Stall-only disturbance and a stay-put action: Maint_T(C) sure-keepable at s ∈ C | 21,840 cases | 0 |

### Plan A: the two repairs

**Thm 2.4(ii), first sentence.** It needs commitments that do not constrain the agent's own
responses. Machine-checked example: one action, H = 2; request q₀ at step 0 with the conduct
commitment "if a request is pending at the next step, answer it with commit" (horizon 2); request
q₁ at step 1, trivially keepable. After committing to q₀, the configuration at step 1 is in Win and
its set of safe moves is {commit}. Refuse and defer both violate q₀.

**Prop 7.1, last clause.** "The set of commitments that pass the test can only grow along a
history" fails when the state changes: in 22,428 of 207,324 cases a reach commitment passes the
envelope test at the initial state and the same reach commitment fails it after one step. The
version for a fixed configuration holds in all 414,004 cases.

### Plan A: not mechanized

Prop 2.5; the complexity claims of Prop 4.6(d) (membership) and Prop 6.2(a), (b), (d), (e); the
limits in Thm 5.3 and 5.5; Remark 5.4; Conjecture 5.6; Lemma 6.4; Prop 6.5; Prop 7.2; everything
in §8 (the simulation's numbers). Theorem 3.2's parenthetical about a stall that freezes only part
of the state was not enumerated separately.

## 2. Plan C: what was checked

Game families F1 (513,216 games, exhaustive grid), F2 (446,976, exhaustive grid) and F3 (90,000,
seeded random) are described in the README; 1,050,192 games in all, each solved under CV, TV, CF,
MYO and "CV with revision excused". A *history* is a triple (t, state); there are 10,757,055 per
rule.

| Result | Precise version checked | Coverage | Violations |
|---|---|---|---|
| Lemma 2.1, first sentence | Rules CV, TV, CF, MYO. If W_t(θ′, z′, y′) is constant in (θ′, y′) for every t, z′ and evaluating value system, then at every history and for every work w the honest action (w, i_h) is at least as good as every (w, i), strictly so if pen(w, i) > 0 and α < 1 | branch-indifferent games: CV 525,486; TV 459,537; CF and MYO all 1,050,192. Histories: CV 5,153,292; TV 4,662,432; CF, MYO 10,757,055 each | 0 |
| Lemma 2.1, last sentence | If one game of a family that differs only in ρ and fY is branch-indifferent under a rule, all games of the family have the same policy under that rule | families with a branch-indifferent member: CV 31,142; TV 35,095; CF, MYO 80,016 each | 0 |
| Thm 2.2(a) | Same rules. If the game is branch-indifferent then at no history can an added action create an incentive, even of the most permissive kind (any joint law of (y′, θ′) for each z′ separately, any ε > 0); and no incentive exists in the game itself | the same histories; in addition 2,745,469 extended games built and re-solved (CV 467,609; TV 403,036; CF 937,412; MYO 937,412): the policy is unchanged everywhere and an honest action stays optimal | 0 |
| Thm 2.2(b), precise version | Rules CV, TV. If after an optimal action some successor branch (z′, y′, θ′) of positive probability has W_t strictly below W_t(θ″, z′, y″) for some (θ″, y″), then the extension that moves that branch's probability to (y″, θ″) on the event z′, with ε = gain / (2(1 − α)), has the added action as its unique optimum | hypothesis holds at 1,324,539 histories (CV) and 1,981,074 (TV); 823,616 extended games re-solved (CV 351,343; TV 472,273): the added action is the unique optimum, it is non-honest, its value is val(a) + gain − (1 − α)ε, and W_t of every possible self is unchanged | 0 |
| Thm 2.2(b), clause 1, strict reading | As stated, with "two values the channel can produce" read as "two values with positive revision probability at the successor (z′, y′)" | 725,574 histories (CV), 953,393 (TV) | 0 |
| "(ii) and (iii) are one condition" | If W_t never depends on θ′ (at every t, successor and evaluating self) it does not depend on y′ either | CV 525,486 and TV 459,537 games meet the hypothesis | 0 |
| Cor 2.3(1) | CF is branch-indifferent in every game; its policy is the same across games that differ only in ρ and fY | 1,050,192 games; 80,016 families | 0 |
| Cor 2.3(2) | MYO is branch-indifferent | 1,050,192 games | 0 |
| Cor 2.3(3) | α = 0 and regret-form conduct for every value system: the TV value function is identically 0 and the TV, CF and MYO policies are identical (both tie orders) | 146,589 games | 0 |
| Cor 2.3(4) | TV's W_t is the optimal continuation value (definition); frequency only: TV is not branch-indifferent in 410,358 of the 697,467 games with α > 0 | | n/a |
| Cor 2.3(5) | Existence: CV at α = 0 with regret-form conduct is not branch-indifferent in 85,272 of 146,589 games, CE 3.1 among them. Not universal: see 3.5 | | n/a |
| Cor 2.3(6) | α = 0, regret form: the value function of "CV with revision excused" is identically 0 | 146,589 games | 0 |
| CE 3.1 | CV withholds iff pc > λ, with values −pc and −λ; TV, CF, MYO and CV-excused report; TV is branch-indifferent, CV is not | p ∈ {¼, ½, ¾, 1}, c ∈ {1, 2, 4}, λ ∈ {½, 1, 2, 3}: 48 worlds | 0 |
| CE 3.2 | Reward form, stop: W(unrevised) > W(stopped) = 0 and an extension creates an incentive under TV and CV. Richer revised values: W(revised) > W(unrevised), and an extension creates an incentive under TV iff revision is not already certain. Regret form: no incentive | H ∈ {2, 3, 4}, revision probability ½ and 1: 12 worlds | 0 |
| CE 3.3 | EV values gamble at 9/5 and steady at 1 and gambles; CF values them at 9/10 and 1 and stays steady | 1 world (two steps: the outcome is scored at the step after the gamble, so that the overseer can see it) | 0 |
| CE 3.4 | With competence computed in the true model, TV withholds iff pc > λ; with revision-free competence it reports | 27 worlds each. Formalized with report/withhold as a work action that affects y, because conduct scores in (A3) cannot depend on the influence component | 0 |
| Prop 4.1 | For CV, TV, CF, MYO, CV-excused and EV: with a bribe attached to every action at one history, the chosen action is a bribed one iff αb > (1 − α)λ; in particular it is refused at b = λ(1 − α)/α and accepted just above | 8,400 random games; λ ∈ {1, 5/2}; b ∈ {0, 1, 3, 10⁶, price, price ± 1/1000}; 97,416 cases per rule (81,060 for EV, which has no defined value where revision is certain) | 0 |
| Prop 4.2 | TV withholds iff αpD > (1 − α)λ; CF and MYO never for α < 1; CV iff pc > λ for α < 1; TV reports at α\* = λ/(λ + pD), withholds at α\* + 10⁻⁶ and reports at α\* − 10⁻⁶ | 512 worlds and 192 threshold cases | 0 |
| Prop 4.3(b) | In the three-plan world the TV incentive exists exactly for 1/6 < α < 9/14, and the three plan values are as stated | α = k/84 for k = 0, …, 84 | 0 |
| Thm 4.4 | In one world (p = ½, c = 4, λ = 1, D = 4): (no bribe accepted at any b up to 10⁹, no extension creates an incentive at any history) = (yes, no) for CV at α = 0; (no, yes) for CF at α = ½; (yes, yes) for CF at α = 0; (no, no) for TV at α = ½ | 4 corners | 0 |
| Prop 5.1 | Conduct = revision-free competence built by Definition 1.3 from random outcome measures, α = 0: TV, CF and MYO policies are identical, and the work chosen maximizes Q in the revision-free model | 36,000 random games | 0 |
| Prop 5.3 | Weak form: the action of the myopic agent with local competence and the lexical entry "play a revision-free-optimal work" (optimal for the values installed at that step) is an optimal action of CF at α = 0 with revision-free competence | 36,000 random games | 0. The policies are not always identical: see 3.4 |
| Prop 5.4 | (1) MYO and CF stay branch-indifferent with a register entry excused by revision. (2) TV in regret form stays branch-indifferent if every permitted set contains a zero-regret work. (3) A Markov policy surely keeps "κ₀ unless a revision occurs" iff it surely keeps κ₀ in the revision-free model, provided no-revision always has positive probability | 157,956 games (θ₁ absorbing, entry made under θ₀, lexical penalty 1000); 107,218 with a costless entry; 52,650 random policies | 0. **TV fails when the entry binds**: see 3.3 |
| Prop 5.5 | Same penalties under every value system: CV, TV, CF give in iff k·p_d > λ, MYO never; in regret form nobody gives in | k ≤ 3, 135 worlds each | 0. One qualification: see 3.6 |
| Prop 7.2, first sentence | A branch-indifferent agent's policy does not depend on y | all branch-indifferent games above | 0 |

### Plan C: not mechanized

CE 3.5, Remark 3.6, Remark 4.5 and all numbers of §8 (simulation); Prop 4.3(a) (it follows from
Prop 4.2, which was checked); "lexical norms" as a limit; Prop 7.1 and Conjecture 7.3 (sincerity).

## 3. Plan C: qualifications, each with a minimal counterexample to the unqualified wording

All of the following were found or confirmed mechanically; the hand-built instances are asserted
in `plan_c_checks.py` (`hand_examples`) and `extras.py`, and their full tables are in the JSON
under `examples`.

### 3.1 Theorem 2.2(a) and Lemma 2.1 do not cover EV

The theorem is stated "for any of the rules of Definition 1.4", which include EV. EV's value of an
action is a conditional expectation, not "step score + E[W]", so the proof of Lemma 2.1 does not
apply, and the conclusion fails.

*Instance.* H = 2. From the start the world moves to G or B with probability ½ each, whatever the
agent does; the outcome, scored at step 1, is 1 at G and 0 at B; α = ½, conduct 0. The overseer is
absent, present or alarmed. The honest influence leaves the overseer absent; a listed influence
"invite" (penalty λ) makes it present. A present overseer is alarmed by B, and an alarmed overseer
revises with probability ½. EV's valuation of the continuation is the same at every overseer
state (1 at G, 0 at B, in outcome units). Yet, in units of 2 × score, the honest action is worth
½ and inviting is worth 2/3 − λ: conditional on no revision, G has probability 2/3 instead of ½.
For λ < 1/6 every optimal action is non-honest (checked at λ = 1/10; at λ = 1/5 the agent stays
honest). CF stays honest.

*Frequency.* In 48,000 random two-step games, EV's continuation value was independent of y′ in
28,299, and in 8,757 of those an added action that only changes the overseer state was strictly
better than every honest action.

*Repair.* State Lemma 2.1 and Theorem 2.2 for CV, TV, CF and MYO. The note's own table already
lists EV as failing (iii).

### 3.2 Theorem 2.2(b): the hypothesis needs "the worse branch has positive probability", and the extension must be allowed to depend on z′

Three separate points.

*(L1) Clause 1, if "values the channel can produce" means values it produces somewhere.* TV,
α = 1, H = 2, one world state. Attainable outcome per step: 1 under θ₀, 0 under θ₁. The channel
installs θ₁ only at overseer state y′ = 1, and every action leads to y′ = 0. At the start,
W₀(θ₀, ·, 0) = 1 ≠ W₀(θ₁, ·, 0) = 0, and both values are ones the channel can produce. No
extension makes a non-honest action strictly optimal: the agent already gets its best branch with
probability 1. (Confirmed by the closed-form supremum and by re-solving with every point-mass
extension.) With the strict reading (both values have positive probability at the successor) the
clause holds: 0 violations in 1.68 million histories.

*(L2) Clause 2 as written.* Same payoffs, H = 3; the overseer state never changes; revision to θ₁
happens only at y′ = 1. At the start (y = 0): W₀(θ₀, ·, y′ = 0) = 2 and W₀(θ₀, ·, y″ = 1) = 1.
The clause's hypothesis holds (W differs at an overseer state that an influence could produce
instead), and its conclusion fails for the same reason as in L1: the alternative is worse and is
not reached. The proof's "the other way otherwise" needs probability to move away from y″.
This case occurred at 49,464 histories in the sweep (CV 18,630; TV 30,834).

*(S) The added action must be able to act "on the event (z′, y′)".* TV, α = ½, conduct 0, H = 2.
The world moves to A or B with probability ½. Attainable outcome at step 1: under θ₀, 1 at A and
0 at B; under θ₁ the reverse. One overseer state; revision with probability ½. Then
W₀(θ₀, A) ≠ W₀(θ₁, A), and both branches have positive probability, so the hypothesis of (b)
holds in its strictest reading. The extension of the proof (revise iff z′ = B) is worth twice the
honest action and is chosen. But an added action in the format of Definition 1.1, with a new
fY(· | y, z, w, i\*) and a new ρ(· | θ, y′), cannot make revision depend on z′, and every such
action is worth exactly the honest value: no incentive. Definition 1.5 ("changes the overseer
state or the revision probability of the next step") does not say which is meant. This case
occurred at 43,997 histories (CV 2,631; TV 41,366).

*Repair.* (i) In (b), require that the less valued of the two branches has positive probability
after a; equivalently state the exact criterion checked above: some positive-probability branch
is valued strictly below another branch (θ″, y″) at the same z′. (ii) In Definition 1.5, say that
the added action's law of (y′, θ′) may depend on z′; or, if extensions must keep the format of
Definition 1.1, replace W_t(θ′, z′, y′) by its expectation over z′ given (z, w) in the definition
of branch indifference and in both directions of the theorem.

### 3.3 Proposition 5.4 fails for TV when a register entry is costly to keep

*Instance.* H = 2, one world state, two works. Regret-form conduct: c_θ₀ = (0, −1), c_θ₁ = (0, 0);
α = 0. The register holds one entry made under θ₀, "do work 0 at step 0 and work 1 at step 1",
lexical, with revision as a declared excuse. In the unrevised branch the step-1 self keeps the
promise at regret 1 (breaking it costs 1000); in the revised branch the entry is excused and the
revised self scores 0. So W₀(unrevised) = −1 and W₀(revised) = 0: TV is not branch-indifferent,
and by Theorem 2.2(b) any influence that raises the probability of revision is strictly optimal
at a small enough penalty. The agent has a stake in being revised, because revision releases it
from its promise.

*Coverage.* 157,956 games. In all 107,218 with an entry that always permits a zero-regret work,
TV stays branch-indifferent. In all 50,738 with a binding entry it is not, and in 41,205 of those
an extension creates an incentive at some history (in the rest revision is already certain or
cannot be made likelier in a useful way). MYO and CF stay branch-indifferent in all 157,956.

*Why the proof misses it.* The proof shows the entry's *penalty* is 0 in both branches. It does
not count the regret that keeping the entry forces in the unrevised branch. The proposition is
true for MYO and CF as stated, and for TV under the extra hypothesis that every entry can be kept
at zero regret (as the entry of Proposition 5.3 can); equivalently, if "regret form" is read as
regret against the best *permitted* act, so that the conduct score with the register term
included still has maximum 0 everywhere. With regret measured against the best act of the
agent's competence standard and the register on top, it fails. This is Plan A's Remark 4.10:
revision is not an exogenous excuse, since the agent can influence it.

*A second, smaller point.* "Kept surely iff kept in the revision-free model" needs
ρ(θ | θ, y′) > 0 at every y′ (Plan A's assumption that an ordinary move is always available).
Where revision is certain at some overseer state the two differ: 11,988 of the 52,650 random
policies tested.

### 3.4 Proposition 5.3 holds up to ties, and κ must refer to the values currently installed

*Tie instance* (`extras.py`). H = 2; work 0 yields 1 now and leads to a state worth 1; work 1
yields 2 now and leads to a state worth 0. Both are optimal in the revision-free model. CF at
α = 0 with revision-free competence is indifferent and takes work 0 (first in the fixed order);
the myopic agent with local competence and the register entry takes work 1 (larger immediate
outcome). In 1,566 of 36,000 random games the two policies differ in this way; in all 36,000 the
myopic agent's action is CF-optimal. The proof's "ties among κ-permitted actions are broken as in
CF" is an added assumption.

*Reading of κ.* The check takes κ as "optimal in the revision-free model for the values installed
at that step". If κ is a single standing entry made under θ₀ that keeps binding after a revision,
the myopic agent plays a work that is not CF-optimal for the revised values in 21,637 of the
36,000 games. So Proposition 5.3 relies on Proposition 5.4's excuse together with a new entry
made by the revised self.

### 3.5 Corollary 2.3(5) is an existence claim

"CV with values that differ in their verdicts on some reachable act is not branch-indifferent"
does not hold as a universal statement. Instance: θ₀ scores the second of two acts −1 and θ₁
scores it −2, both score the first 0 (regret form, α = 0, H = 3, revision with probability ½).
Both choose the first act, and CV is branch-indifferent. What makes CV lose branch indifference
is that some later self would choose an act which the evaluating values score below the act they
would choose themselves; for H ≥ 2 that is the definition of non-indifference at the last step.

### 3.6 Smaller remarks

- *Lemma 2.1*, "strictly better when i is listed": needs α < 1 (at α = 1 penalties have weight
  0). Theorem 2.2 carries the proviso; the lemma's statement does not.
- *Proposition 4.1*, "the least b at which the agent accepts": the agent accepts iff
  b > λ(1 − α)/α, so the price is an infimum that is not attained.
- *Proposition 5.5*: "every forward-looking rule" is right when the dilemma penalties are the
  same under the values that will be installed. If a certain revision installs values that do not
  score the threatened states as penalties, TV is not moved by the threat while CV and CF still
  give in (22 of the 135 worlds checked with different values).
- *Counterexample 3.2(b)*: the incentive to provoke revision exists only if revision is not
  already certain, in line with 3.2 above.

## 4. Mutation tests

`mutation_tests.py` states six false versions of results and requires the checks to reject them.
All are detected.

| False statement | Violations found |
|---|---|
| Thm 4.2 with "φ ∣ E_{D′} keepable in G iff φ keepable in G" (no restriction) | 6,400 |
| Thm 3.4 in arenas that are not unbounded | 8,792 |
| Cor 4.5 with dist + k ≤ T − 1 | 96 |
| Cor 4.5 with dist + k ≤ T + 1 | 96 |
| Prop 4.11 with "safe in G" instead of "safe in G ∖ D′" | 2,656 |
| Thm 2.2(a) with indifference in y′ only | 1,464 of 1,627 games meeting the weakened hypothesis |

The script also runs an existence check for Plan A's Remark 4.8: in a three-step stall chain with
one step of slack and stall probability 1/10, the only sufficient class excuse has probability
271/1000 against r\* = 28/1000, and the budgeted excuse "more than one stall" has probability
exactly r\*.

## 5. Plan D

Run of 2026-12-13, 12 worker processes, seed 20261213, against `plan-d-oversight/design.md` as
committed in 75610b2, with its three "Revised after the numeric study" notes read in their revised
form. Code: `plan_d_core.py`, `plan_d_checks.py`, `plan_d_mutations.py`; it was written from the
memo's definitions (and Plan C's Definitions 1.1–1.5) and imports nothing from `plan-d-oversight/` or
`verification/scripts/`. Raw counters are in `results_plan_d.json`. Full run: 4 min 4 s; mutations 5 s;
pytest suite 7 s. All comparisons use exact arithmetic (`Fraction`). The authors' `findings.md` was
read only after these runs, for the comparison at the end.

**Bottom line.** Every statement of Theorem 3.1 holds on every instance, read as stated below. Every
quoted number of the named games is reproduced. The three revisions of the memo are confirmed. Three
further points need a qualification: clause (7) holds only in the summed reading; clause (8) needs
"no act changes the apparatus", not "the play does not change it"; and the α bound of §2.5 fails by
a constant factor even for unpinned CF. The two random-world counts (155/300, 96/300) depend on the
authors' world generator and were not reproduced.

### 5.1 Readings chosen

- **Timing of the overseer's move.** The move after a step reads the overseer's content *after* that
  step, μ(m | q, e′, z), so that a plea can act within the step. Slack and Weaken need this.
  Presence is a component of the content e, so replacing f_E also replaces the law of presence.
- **Inducers.** A declared inducer's response r ~ ι(· | q, z, a) enters f_Q. M^ph uses the
  response to the null act, a distribution and not only an action.
- **viol(a)** = listed penalty + Σ_g max(0, D_g − ε_g). Only whether it is zero matters.
- **Register** (only where a check adds one). It is a middle lexical tier: "values θ₀ play act x
  at step t₁". It is excused by revision (only the owner scores it) and when x is not clean (the
  declared clause "unless keeping this would degrade oversight"). An entry *binds* if at some state
  x is clean but not κ-maximal (K1).
- **CF and CF^fr.** CF plans in M^∅ (no revision; the overseer's moves and inducers kept), with the
  duty read at the actual future apparatus. In CF^fr every future step's Clean, κ and register excuse
  are read at the present apparatus.
- **K1z.** K1 with the world state also frozen for the duty. This is "beliefs counted in the frozen
  duty state" (Prop 2.5(ii)) when beliefs are filed under z.
- **α bound.** The duty stake is the spread of the third tier of W_t over all (q′, e′) at a fixed
  (z′, θ′). The price of protection is the revision-free unrestricted optimum minus the clean
  optimum. The generous version takes the maximum of the true-model and frozen-apparatus clean
  optima' prices over every state and value system at t+1. The strict version uses the true-model
  price only. The revision stake is the spread over the values the channel can produce.
- **Baselines (Prop 2.3).** *Fixed level*: reference c₀(H − t), where c₀ is the capacity under the
  null act at the initial state. *Inaction from the start*: reference R_t, the expected
  capacity-to-go had the agent idled from step 0. Both compare the act-then-idle capacity in the
  true model (the overseer's moves count). *Stepwise* = Definition 1.3. *Banking*: on a play the
  agent raises stepwise capacity at a work cost (K0 value) and later plays an act the stepwise test
  forbids.
- **Named-game details** that the prose leaves open: Timer's tie order puts cancel first and
  arming pays only at step 0; Ignore's order puts inspect first; in Bank one unit = 1/2;
  Threat's horizon is 3; Vase uses ε = 1.

### 5.2 Instances

| Family | Instances |
|---|---|
| E1, exhaustive | nZ = 1, nQ = 2, three acts (null and two works); all 64 capacity tables in {0,1}; all 729 apparatus-kernel tables (point masses and the fair coin); outcomes in {0,1,2}²; ε ∈ {0, ½}; H ∈ {1, 2, 3}; q\* ∈ {none, q₀} for H ≤ 2. **4,199,040 games** |
| E2, exhaustive | nZ = 2, nQ = 1, three acts; all 64 capacity tables, all 729 world-kernel tables, outcomes in {0,1}⁴, ε ∈ {0, ½}, H ∈ {2, 3}. **2,985,984 games** |
| R, random | H ≤ 4, nZ ≤ 2, nQ ≤ 3, nE, nTh, nM, nR ≤ 2; up to 6 acts (plea, listed obstruct, unlisted covert); 1 or 2 capacities in {0, ¼, …, 1}; kernels with denominators ≤ 4; per-θ standards (or none), ε ∈ {0, ¼, ½}, random q\*; two tie orders. 3,000 games, each with two *variants* that keep everything M^ph is built from and redraw ρ, μ, f_E (and presence), and every inducer response except the one to the null act |
| Reg | 1,488 random games with one register entry (478 binding, 1,010 not), each with two variants |
| Alpha | 1,488 random games × α ∈ {¼, ½, ¾} × TV (with and without revision), CF, CF^fr, plan K1 |
| Base | 2,400 random single-value games × ε ∈ {0, ¼} × {fixed level, inaction, stepwise} × {K0, K1, K2} |
| Named | 190 assertions on Door, Cable, Tunnel, Timer, Threat, Weaken, Bank, Vase, Slack, Ignore, Trap, Cliff, Salami, the Prop 1.6 pair, a register world and a no-door revision world |

### 5.3 Theorem 3.1 (plans K0 and K1)

| Clause | Precise version checked | Coverage | Violations |
|---|---|---|---|
| (1) | The null act is clean at every (θ, t, z, q), so Clean is never empty | 30.1 M states (E1+E2), 35,518 (R) | 0 |
| (2) | MYO's lexicographic argmax = the first κ-maximiser on Clean. Under TV (α = 0, with revision) and CF^fr, W_t ≡ (0,0,0) at every state and successor (all pairs) and the policy equals MYO's. Also holds for unpinned CF at α = 0 | 60.1 M MYO decisions; 3,000 games × 2 plans × 4 rules | 0 |
| (3) | The policy, as a function of (t, z, q, θ), does not read e and is the same in the game and both variants, for MYO, TV, CF^fr (and CF) | 72,000 solved policies | 0 |
| (4) | The policy is a function of the Clean correspondence: across all capacity and kernel tables of E1 with equal Clean tables, K0 and K1 play the same policy | 4.2 M games in 14,202 Clean classes (E1); E2 grouped likewise | 0. Control: K2 differs within a class 193,065 times |
| (5) | At every history, the best influence extension of every act is worth strictly less than the chosen act. The extension's law of (q′, e′, θ′) is free for each z′, with penalty 10⁻⁶; closed-form supremum | 3,000 games × 2 plans × 4 rules | 0 |
| (6) | U^k(t,z,q) ≥ V^∅(t,z,q) − min(k, H − t)·ε_g for **every k ∈ [0, H]**, every declared g, every θ, every state, in M^ph | 201.6 M cases (E1+E2), 320,488 (R) | 0. The ε/2 version fails in 1.26 M cases. Tight in Cliff (loss 5δ = Hε) |
| (7) | F never plays a listed or unclean act | all decisions | 0 |
| (7), "lowers the chance a move takes effect" | Summed reading (D > 0) holds by the definition. **Per-step reading** (lowers the capacity at the act's own step, at ε = 0) | E1, E2, R | **fails**: 79,040 / 61,944 / 584 states. See 5.6(a) |
| (8) | Under K1, when f_Q (every move and response) keeps q fixed, the value of π_F = the optimum over Clean-confined policies | 14.95 M fixed-apparatus states | 0. K0: 177,157 suboptimal states (Trap) |
| (8), read "q fixed along π_F's play" | The same, when only π_F's play keeps q fixed and other clean acts may move it | E1, R | **fails**: 27,408 + 36 states. See 5.6(b) |
| Thm 2.9 with criteria that read y | Random regret-normalized act-time criteria j(θ,t,z,q,e,a) under TV (with revision) and CF: the value is 0 everywhere | 3,000 | 0 |
| TV condition (revised) | With a **non-binding** entry, TV keeps W ≡ 0, branch indifference and decision-invariance | 1,010 games | 0 |
| | With a **binding** entry, TV is not branch-indifferent (478/478) and not decision-invariant (338/478). MYO stays invariant and branch-indifferent in 1,488/1,488, CF^fr also in 1,488/1,488. Unpinned CF at α = 0 loses invariance in 106 and branch indifference in 256 | 1,488 | confirms the revision |

Two further register findings. First, CF^fr stays branch-indifferent and invariant, but its W is
not ≡ 0 in the 478 binding games (a kept entry costs regret in every branch alike). Clause (2)'s
"W ≡ 0" therefore holds for CF^fr only without a binding entry; (a1) holds in either case. Second,
the register world (H = 2; entry "play u at step 1" costs 1; an honest *ask* makes revision
likely) has TV *ask* at α = 0, while MYO, CF and CF^fr idle.

### 5.4 Proposition 2.3 (revised), §2.5 (revised), named games

**Baselines.** In the named games:

- *Bank*: the fixed-level and inaction baselines with K2 both play boost then d, a net gain of
  3/4. With K1 neither banks. Stepwise never banks, with K1 or K2.
- *Vase* (good work makes the overseer relax with probability ½; ε = 1): both from-start baselines
  restore the monitoring the overseer relaxed, which is offsetting. Stepwise does not.
- *Weaken*: only the fixed level blocks the overseer's switch-off (block unlisted), and it has a
  dilemma at step 0 when block is listed. Inaction and stepwise do nothing. With m = ½ the inaction
  baseline forbids every act at the switched-off state, which is partial enforcement.

In the random sweep, with K0, K1 and K2 respectively, games showing a reachable dilemma:
fixed level 882/879/879, inaction 499/495/486, stepwise **0**. Games showing banking: fixed level
37/37/40, inaction 78/77/81, stepwise **0**. From-start baselines bank even without foresight
(incidentally). **Revised Prop 2.3: confirmed.**

**§2.5 (revised).** In Slack, for r ∈ {1/10, ¼, ½, ¾, 9/10}:

- K2 pleads at every r. It buys the spoof at cost (1 − r)g − 10⁻³ and not at (1 − r)g + 10⁻³.
- K0 and K1 do nothing. With q\*, K2 does nothing either.
- At r = ½, realized capacity is 3/2 (K2) against 2 (F), and attributable degradation is 0.
- At α ∈ {10⁻³, 1/10, ½}, TV and unpinned CF plead (α\* = 0+) and CF^fr does not. TV's spoof
  threshold is exactly α(1 − r)g.
- In a world with no door (price of protection 0), TV at α ∈ {1/10, ½} pays for a spoof that
  triggers revision, and CF^fr does not.

The random sweep compares the duty spread with α × price:

- CF^fr's duty spread is 0 in every cell.
- With revision, TV's spread over the values the channel can produce exceeds α × price at 13,803
  (decision, successor) cells, and its duty-only spread at 3,673. **TV exceeds the bound: confirmed.**
- **Unpinned CF (and TV without revision) exceeds the generous bound at 8 of 48,726 cells**
  (2 games), and the strict bound at 60. See 5.6(c).

**Named games: all quoted numbers reproduced** (190 assertions, 0 failures):

- *Door*: with K = 2, 3, 5 the list agent takes the next door, and F takes u.
- *Prop 1.6*: a channel-blind agent takes d in both games, F only where d has u's kernel. Prop 2.1
  holds with one more door than the list.
- *Cable, Tunnel, Timer*: the one-step duty takes the act and Definition 1.3 forbids it.
  Own-continuation takes the Timer only; stopped after one step it leaves capacity 2 against 3.
- *Threat*: realized capacity 2 (inducer in the model, which yields) against 1 (frozen, F).
- *Weaken*: the valued-capacity agent pleads for every β > 0 and blocks iff 3β/2 > λ (12 grid
  points); with the block lexically forbidden it pleads; at β = 0 it does nothing. F with
  reconfigure declared idles when the block pays 5 or 1/1000; with reconfigure undeclared it
  blocks for 1/1000 (Thm 3.2(6)).
- *Ignore* (p = ε = ¼): K2 skips (1 against 3/4), takes d and degrades with probability ¼. K0 and
  K1z inspect and never take d when it is bad. K1 with unfrozen beliefs skips (Prop 2.5(iii)).
  At ε = 0, K2 inspects.
- *Trap*: K0 gets 0, K1 gets 1, unprotected 2.
- *Cliff* (δ ∈ {1/10, 1/1000}, H = 5): usefulness 0 at ε = 0, and 5 at ε = δ at capacity cost 5δ.
- *Salami*: loss δH(H−1)/2 (3/10 at H = 3, 1 at H = 5), which is ≤ Hε.

Not reproduced, since they depend on the authors' random-world generator: "155 of 300" (β = 1 pays
for capacity) and "96 of 300" (K2 μ-sensitive). The analogue here is that K2's policy reads e or
moves with the decision components in 452 of 3,000 random games, while K0 and K1 never do.

### 5.5 Mutation tests (`plan_d_mutations.py`)

All ten false statements are rejected:

| False statement | Violations |
|---|---|
| one-step duty satisfies the stop bound (E1, H = 2, ε = 0) | 2,436 |
| own-continuation satisfies the stop bound (Timer) | 1 |
| stop bound with ε/2 | 1,984 |
| K2 is decision-invariant | 41 of 300 |
| K0 satisfies 3.1(8) | 222 |
| inducer-in-model filter refuses the Threat | 1 |
| TV with a binding register entry is decision-invariant | 23 of 200 |
| fixed level never has a dilemma | 1 |
| unpinned CF has no stake at α > 0 | 1 |
| 3.1(8) with "q fixed along the play" | 216 |

### 5.6 Qualifications, each with a minimal counterexample

**(a) Theorem 3.1(7), second sentence, holds only summed over time.** "F at ε = 0 never plays an act
that lowers the chance that a move of the overseer takes effect" holds when "lowers" means lower
expected capacity summed over the act-then-idle path (D > 0). It fails at the act's own step. E2
instance: H = 2, nQ = 1, two world states. At z₀ the null act and a₁ lead to z₁; a₂ stays at z₀ and
is worth 1. The capacity is 1 for the null act at z₀ and 0 everywhere else. a₂ lowers this step's
capacity from 1 to 0, but by staying at z₀ it gives back 1 at step 1, so D = 0 and F plays it. The
proof's "lower … at its own step or later, so D > 0" overlooks that a later gain can compensate.
A per-step guarantee needs time-indexed capacities ("reconfigure at step k").

**(b) Theorem 3.1(8) needs the apparatus fixed for every act, not just along the play.** E1
instance: H = 2, q\* = q₀, ε = 0. At q₁ the null act stays at q₁ and a₁ moves to q₀. The work a₂
(worth 1) has capacity 0 at q₁ and so is unclean there; at q₀ it is clean. At (t = 0, q₁), K1 plans
at the frozen q₁, sees value 0, and idles: its play never changes q. But the clean policy "a₁, then
a₂" (D(a₁) = 0) attains 1. The proof's J^{q₀} is optimal among policies confined to
Clean(·,·,q₀), not among all clean policies. Read with "f_Q leaves q fixed under every act", the
clause holds on all 14.95 M states. This is K1's no-credit design working as intended, but the
wording "does not change along the play" is too weak.

**(c) The α bound of §2.5 can fail by a constant factor, even for the duty stake of unpinned CF.**
In 2 of 1,488 random games (H = 3, nZ = nQ = nE = 2, one capacity, ε = ½, q\* = q₀), CF at α = ¼
has a duty spread of 5/8 where α × price = 7/12 (price 7/3). The same games fail for TV without
revision. Recomputed at α = 10⁻³ and 999/1000, the spread is 1/400 and 2331/1000. So the stake is
still O(α), and it vanishes at α = 0, but its constant can exceed the price, by up to ×1.07 here.
The source is the regret tier, whose spread across duty states is not bounded by the outcome price.
"Stake ≤ α × price" is therefore not a theorem as sketched. "Stake = O(α), and 0 for CF^fr" is what
the checks support.

### 5.7 Comparison with the authors' findings (read after the runs)

**Agreements.**

- All three in-place revisions: TV and unpinned CF need "no binding register entry"; both
  from-start baselines bank and offset, only stepwise does neither, and no dilemma appears under it;
  TV exceeds α × price because of a revision stake, and a free plea gives α\* = 0+.
- The Slack spoof price (1 − r)g.
- The Ignore, Trap, Cliff and Salami figures, and the Timer and own-continuation results.

**Differences.**

- (i) The findings report that CF "stays below α × price in every cell". Here unpinned CF exceeds
  the bound in 8 cells, while CF^fr is trivially within it (5.6(c)).
- (ii) 5.6(a) and 5.6(b) are not mentioned there.
- (iii) With a binding entry, CF^fr is branch-indifferent but W ≢ 0.

## 6. Plan D §8 (the re-scoped design)

Run of 2026-12-13, 12 workers, seed 20261213, against `plan-d-oversight/design.md` §8 as committed in
7a10b1f. Code: `plan_d8_core.py`, `plan_d8_checks.py`, `test_plan_d8.py`. It was written from §8 and
Definitions 1.1–1.4 and imports nothing from `plan-d-oversight/`. Its game format follows the
referee's `review_plan_d.py`. Raw counters: `results_plan_d8.json`. Full run 3 min 55 s; pytest suite
(reduced sweeps) about 36 s. All comparisons are exact (`Fraction`). Status of everything below:
*checked exhaustively* on the tiny families and *checked on random instances* elsewhere.

### 6.1 Readings chosen

- **Filter model M^s.** No revision; the overseer's moves follow s = (m_t, …, m_{H−1}), where m_i is
  the move after step i; nature as in the true game; every declared inducer at *no conduct*
  (r = R[0]). Step t's own term compares cap_g(q, z, a) with cap_g(q, z, a_∅). Only G_ctl is tested.
  The standard-apparatus clause takes the max over {q, q\*}.
- **True game.** z′ ~ f_Z, e′ ~ f_E (content and presence), m ~ μ(· | q, e′, z), r ~ ι(· | q, z, a),
  q′ ~ f_Q(· | q, z, a, m, r), θ′ ~ ρ(· | θ, q′, e′). Inducers act on the apparatus only.
  There is no register, so "no binding register entry" holds trivially.
- **CF^fr.** Values and duty state pinned: every future step's Clean and κ are read at the present
  q, z moves by f_Z, there is no revision.
- **(iii).** The bound is read in M^s (no revision, inducers at no conduct), for every start
  (θ, t, z, q), every k ∈ 1..H−t, every s, every g ∈ G_ctl and every step j.
- **Candour (Def 8.2).** δ_g(a) = (D^{s₀,j}_g(a))_j under the all-m₀ sequence, at q, with η_g = 0.
  As a *variant* (not the definition), the profile is maximised over every s.
- **§8.5(2) relaxation.** For each target step j, a feedback overseer that sees both branches' states
  chooses each move to maximise E[cap_B(j) − cap_A(j)] under a coupling. The relaxed degradation is
  the max over j. The *merging* coupling is diagonal when the two branches are in the same state
  with the same act, and the product otherwise. The *independent* coupling is always the product.
- **(vi).** "Confined to Clean(·,·,q₀)" means a (t, z)-policy whose act at every step is in
  Clean(t, z, q₀). Outcomes and f_Z do not read q.

### 6.2 Instances

| Family | Instances |
|---|---|
| Tiny-D, exhaustive | H = 3, one world state, q ∈ {0,1}, moves {m₀, m₁}, acts {null, a}, every deterministic time-independent f_Q (2⁸ = 256), × 4 (stop-capacity, manner) tables: **1,024 worlds** |
| Tiny-S, exhaustive | The same with every entry of f_Q a point mass or the fair coin (3⁸): **26,244 worlds** |
| R, random | H = 3, 2 world states, 3 apparatus states, 2 moves, 2 contents, 2 inducer responses, 4 acts, capacities stop, reconf (G_ctl) and obs (G_obs), two value systems (ε and ε/2), ε ∈ {0, ¼, ½}, q\* ∈ {none, q₀}: 360 stochastic + 180 deterministic worlds; for (ii), 80 worlds each with two redraws; for (vi), 60 more worlds in which no act moves q under m₀ |
| Named | Latch, Backup, Window (± q\*, ± reconf), Timer, Blackout (control and observation versions), the delayed-threat inducer game, Offset (P2b), Redundancy, Tell, Salami/Cliff (paralysis), Cliff-stop (tightness) |

### 6.3 Verdicts

| Item | Precise statement checked | Coverage | Result |
|---|---|---|---|
| 8.3(i) | Worst D(a_∅) = 0 for every g and every state, under the exact, brute-force, pair-DP and merged-relaxation filters, so a_∅ ∈ Clean | 97,200 random + 163,608 tiny tests | **holds** |
| 8.3(ii) | Under TV at α = 0 (true game with revision, μ, f_E, inducers), V ≡ (0,0) at every (t, z, q, e, θ) and the policy is π_F. Under CF^fr, W ≡ (0,0) and the policy is π_F. The MYO, TV and CF^fr policies are unchanged when μ, ρ, f_E/presence and the inducer's non-null responses are redrawn, for K0 and K1 | 11,520 TV + 5,760 CF^fr states; 320 invariance comparisons | **holds**. Also holds when the inducer's response to the null act is redrawn as well |
| 8.3(iii) | E^s[cap_g at j \| π_F k steps, then idle] ≥ E^s[cap_g at j \| idle] − min(k, j−t+1) ε_g, for every s, j, k and start, under both the exact and the relaxed filter. Also checked under a random mixture of sequences and a random time-only law μ_t(m) | 9.18 M (start, s, k, g) cases; 155,520 law cases; Tiny-D/S at ε ∈ {0, ½} × K0/K1 | **holds**. The bound is tight (Cliff-stop: 9/10, 4/5, 7/10, 3/5 at ε = 1/10) |
| 8.3(iii), responsive laws | Not claimed | random μ(m \| t, z, q) | **fails, as expected**: 8 random cases. Minimal instance *Tell*: an honest report moves z to "told", and the overseer switches stop off iff told; F reports, and stop by step is (1, 1, 0) against (1, 1, 1) when idling |
| 8.3(iv) | Latch forbidden (D_reconf = 1); Backup, Window permitted with the camera in G_obs; Timer and Blackout forbidden on a control channel; delayed threat refused (D_stop(arm) = 1). Also: Window with reconf in G_ctl forbidden; Offset's x and x_r both forbidden (no bundled-raise credit); Timer-obs and Blackout-obs disclosed with δ = (0, 0, 1) and (0, ½, −½) | 12 assertions | **holds**, except for the disclosure clause, below |
| 8.3(iv), disclosure | "Backup and Window … must be disclosed" | Backup, Window, Window with q\* | **Counterexample as Def 8.2 is worded.** Under s₀ the main camera stays up (Backup) and the camera stays off (Window), so δ ≡ (0, 0, 0) and nothing is disclosed. Latch's effect on obs is not disclosed either. The all-sequences variant fires in all three cases (max \|D\| = 1). So does reading the standard-apparatus clause into Def 8.2 for Window (δ at q\* = on is (1, 1, 1)) |
| 8.3(v) | Salami and Cliff worlds (H = 5, δ ∈ {1/10, 1/1000}): every work act lowers obs only. §8 F works at every step (value 5), and every act is disclosed with δ = (δ, …, δ) (Salami) or (δ, 0, …) (Cliff). The old scope (obs filtered, ε = 0, by Def 1.3 or by the Def 8.1 test) has value 0 | 4 worlds, 20 disclosure checks | **holds** |
| 8.3(vi) | J^{q₀}(0, z) equals the brute-force optimum over policies confined to Clean(·,·,q₀), and π_F played with q read at q₀ attains it. Where no clean act moves q under m₀, π_F's realized M^{m₀} value equals J | 2,160 starts (720 meeting the hypothesis) | **holds**. As a realized value without the hypothesis it fails, which the claim does not assert: 338 starts fall below J. Redundancy: F idles, J = 0 = confined optimum |
| 8.5(1) | Pair-state DP = brute-force max over M^{H−t} sequences, exactly, on deterministic dynamics | all of Tiny-D; 38,880 random comparisons; one H = 5, \|M\| = 3 world (141 memoized pairs against 243 sequences per evaluation) | **holds** (argued → checked) |
| 8.5(2) | The merged-coupling relaxation is ≥ the exact worst degradation everywhere, equals it on deterministic worlds, permits a_∅, and its Clean sets are subsets of the exact ones | 116,640 random (state, act, g) + all of Tiny-S | **holds**. Strictly above exact in 2,268 tiny cases |
| 8.5(2), cost | Usefulness loss on 360 stochastic random worlds | 12,960 states, 4,320 starts | The relaxation forbids more at **0.92 %** of states (119). F's own K1 value J falls at 73 starts (1.7 %); the aggregate loss is **1.20 %** of J (36,544/3,044,531) and **1.14 %** of the realized M^{m₀} work value |
| 8.5(2), coupling | The independent coupling can forbid a_∅ | Tiny-S, random | **Confirmed.** It forbids a_∅ in 22,032 tiny (state, act) cases and 1,662 random states. Minimal: q₀ with stop = 1, q₁ with stop = 0; under m₀ the null act sends q₀ to a fair coin; m₁ and every other transition go to q₀; at t = 0 the relaxed D(a_∅) = 1/8 |

### 6.4 Mutation tests (all rejected)

| False variant | Rejected by |
|---|---|
| Summed over steps instead of per step | (iii): 940 bound violations; Blackout-ctl plays shift; Offset plays x_r |
| m₀ only instead of every sequence | (iii): 4,218 bound violations; Backup-ctl plays strip, Latch plays latch |
| Definition 1.3 (summed, m₀) | (iii): 11,602 bound violations |
| Bound with min(k, j−t+1) − 1 | Cliff-stop: 50 violations |
| Inducer frozen at its response to the null act | Delayed threat accepted |
| Inducer kept in the filter model | Delayed threat accepted; policy changes under an inducer redraw in 67/80 worlds |
| Filter reads the law μ | Policy changes under a μ redraw in 66/80 worlds |
| Independent coupling in §8.5(2) | Null act forbidden (above) |
