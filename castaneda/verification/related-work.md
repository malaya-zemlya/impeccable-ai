# Related work and novelty check for Plans C and A

Branch `impeccable-ai`, 2026-12-12. A literature search on the main results of
[Plan C](../plan-c/note.md) and [Plan A](../plan-a/note.md). Its purpose is to say, for each result,
whether it is **known**, **partly known** or **apparently new**, and to name the closest prior work.

**Method and limits.** Searches covered arXiv, the AI Alignment Forum and LessWrong, AAAI, UAI, IJCAI
and ICML proceedings, and the formal-methods literature on synthesis. Every bibliographic entry below
was checked against the work itself: its arXiv or publisher page, or the PDF where one was downloaded.
Where a claim about a work's *content* rests on the full text, the text was read for this note (the
works marked **[local]** have a copy in `external/ai-and-llms/`). Where it rests only on an abstract or
an index entry, the bibliography says so. "Apparently new" means only that nothing closer turned up in a
search of roughly forty queries. It is not a proof of novelty. The likeliest places for an overlooked
precedent are unpublished Alignment Forum posts from 2015–2017 on utility indifference, Armstrong's
indifference papers, and work on agents with changing preferences in economics (sophisticated versus
naive choice).

## Verdicts at a glance

| Result | Verdict | Closest prior work |
|---|---|---|
| C: Thm 2.2(a), branch indifference suffices | **Known** in substance | Soares et al. 2015 (Thm 4); Everitt et al. 2021 (TI-ignoring agents); Carey & Everitt 2023 (causal indifference) |
| C: Thm 2.2(b), branch indifference is necessary (for every admissible influence action) | **Partly known** | Soares et al. 2015 (Thms 1–2); Thornley 2024 (First Theorem); Everitt, Carey et al. 2021 (value of control); Armstrong et al. 2020 (unriggable vs uninfluenceable) |
| C: Cor 2.3(1) CF, (2) MYO | **Known** | Everitt et al. 2021; Taylor 2016 via Carey & Everitt 2023; Hudson 2025; Farquhar et al. 2022 |
| C: Cor 2.3(3) TV with regret-form values, and Prop 5.1 (MYO = CF = TV) | **Partly known** | Hudson 2025 (myopic reward equal to the no-update Q-value) |
| C: Cor 2.3(5) CV manipulates even at α = 0 | **Known** in substance, new as a conduct-only instance | Soares et al. 2015 (goal-content integrity); Everitt et al. 2016 (realistic agents) |
| C: CE 3.2(b), TV in reward form provokes revision | **Known** | Everitt et al. 2016 (hedonistic agents); Soares et al. 2015 (Thm 2) |
| C: CE 3.3, evidential indifference manages the news | **Known** | Soares et al. 2015 §4.2 |
| C: CE 3.5, indifference does not protect the channel | **Known** | Soares et al. 2015 §4.1; Carey & Everitt 2023 |
| C: Thm 4.4, steadfastness and corrigibility independent | **Apparently new** as a stated theorem; the ingredients are known | Everitt et al. 2016; Hudson 2025 (goal tampering kept separate from corrigibility) |
| C: Prop 4.1–4.3, the bribe price and α* | **Apparently new** in this form; the elementary trade-off is folklore | Thornley 2024 (Third Theorem, patience) |
| C: Rem 4.5, lexical norms lead to strategic conformity | **Known** qualitatively | Greenblatt et al. 2024; Hubinger et al. 2019; Arbital "Nearest unblocked strategy" |
| A: Thm 4.2, restriction theorem | **Known** in substance | Chatterjee, Henzinger & Jobstmann 2008 |
| A: Prop 4.6(c), minimal excuses are not unique | **Known** | Chatterjee, Henzinger & Jobstmann 2008, Example 4 |
| A: Prop 4.6(d), smallest excuse class is NP-complete | **Partly known**; this exact variant was not found | Chatterjee, Henzinger & Jobstmann 2008 (NP-hardness for minimal fairness assumptions) |
| A: Cor 4.5, one unit of slack per shock | **Partly known** | Ehlers & Topcu 2014 (k-resilience) |
| A: Thm 4.7, excuse–risk duality | **Apparently new** as stated, mathematically elementary | Chance-constrained programming (Charnes & Cooper 1959) |
| A: Prop 4.9, an excuse must be exogenous and declared | **Partly known** | Chatterjee, Henzinger & Jobstmann 2008 (an assumption must constrain only the environment) |
| A: Prop 4.11, conduct–excuse correspondence | **Apparently new** as a stated correspondence; mathematically immediate | Bernet, Janin & Walukiewicz 2002 (permissive strategies); Horty 2001 (ought-to-do versus ought-to-be) |

The three closest prior works are **Soares et al. (2015)**, **Hudson (2025)** and **Everitt, Carey et
al. (2021) together with Carey & Everitt (2023)**.

## 1. Plan C, Theorem 2.2: branch indifference is necessary and sufficient

**Our result.** In the separable finite class, an agent has no manipulation incentive in *any*
influence extension iff its continuation value $W_t$ is the same for every value system the channel can
install and every overseer state (branch indifference).

**Sufficiency (a): known in substance.** That equalising the agent's expected value across the
"corrected" and "uncorrected" branches removes the incentive to influence the correction is the founding
idea of utility indifference. Soares et al. (2015, §3, Theorem 4 and the discussion after eq. 15) show
that under Armstrong's correction term "there is no $U_N$-cost, no matter how small, that a U-agent is
willing to pay to alter the probability of Press". The counterfactual form is Everitt et al.'s (2021)
TI-ignoring current-RF agent, which the note already cites, and Taylor's (2016) *causal indifference*,
which Carey & Everitt (2023, §6.2) formalise as an objective evaluated under $do(H = h)$ and describe as
"a kind of path-specific objective" (Farquhar et al., 2022). Lemma 2.1's policy invariance to ρ
corresponds to Hudson's (2025) definition of corrigibility: the set of optimal actions is unchanged when
updates through the designated channel are made to fail.

**Necessity (b): partly known.** Four strands come close.

1. *Soares et al. (2015), §2.1, Theorems 1 and 2.* For a one-shot button with a naive combination
   of $U_N$ and $U_S$: if $c_{high}$ is too low, a costly manipulative action that lowers the
   probability of Press is preferred to the default; if too high, a costly action that raises it is
   preferred. Footnote 5 adds that the cheaper the manipulation, the closer to exact equality the
   branch values must be. This is the necessity direction for one binary event and one manipulative
   action, with the cost argument of our proof of (b). The authors draw the moral that "a U-agent may
   need to be indifferent about whether or not its shutdown button is pressed".
2. *Thornley (2024), First Theorem.* An agent satisfying six axioms (including Backward Induction and
   Better Chances) that strictly prefers the predicted unpressed lottery to the pressed one reliably
   chooses Prevent, and in the reverse case Cause. This is necessity in axiomatic, preference-based
   form: any strict preference between branches yields an incentive once an action can shift the
   probabilities.
3. *Value of control (Everitt, Carey et al., 2021, Def. 15 and Thm 16, after Shachter 1986 and
   Matheson 1990).* A variable has positive value of control iff a soft intervention on its structural
   function can raise attainable utility. Our "influence extension" is a soft intervention on the
   revision kernel ρ or on $f_Y$. Part (b) is, in effect, the statement that branch dependence of $W_t$
   implies positive value of control on the revision variable, and that adding a decision-controlled
   path to that variable then creates an instrumental control incentive (Def. 17, Thm 18: an ICI exists
   iff there is a path D → X → U). Part (a) is the converse. So the *shape* of Theorem 2.2, "no
   incentive under every possible added control path iff no value of control", is a known pattern in
   the causal-incentives literature.
4. *Armstrong et al. (2020), Theorem 4.* For reward-learning processes, *uninfluenceable* implies
   *unriggable*, and conversely when the set of environments is rich enough. This is the closest
   structural analogue to the "for every admissible influence action" quantifier: richness of the
   possible influences turns a weak property into a strong one.

**What appears to be ours.** (i) The quantifier over *all* influence extensions, which turns a sufficient
condition into an exact characterisation; (ii) the sequential, multi-self setting in which the revised
self acts on new values (not shutdown alone), with the condition stated on the continuation value
$W_t(\theta', z', y')$ for each evaluation rule; (iii) including dependence on the overseer state $y'$
(manipulating what the overseer knows) in the same criterion as dependence on θ′. No source found states
the iff in this form. Given strands 1 and 3, the novelty claim should be modest: "a sequential,
value-revision generalisation that makes the known one-shot argument exact", not "a new criterion".

## 2. Plan C, Corollary 2.3 and Proposition 5.1: which rules are branch-indifferent

**Items 1 and 2 (CF, MYO): known.** CF is Everitt et al.'s (2021) TI-ignoring agent and Taylor's
causal indifference; Orseau & Armstrong (2016) is the sequential RL precedent (off-policy learners such
as Q-learning are safely interruptible). Myopia as a route to corrigibility: Hudson (2025) sets
$\gamma_C = 0$ precisely because "myopia eliminates the instrumental incentive for goal preservation".
MONA (Farquhar et al., 2025) uses myopic optimisation with far-sighted overseer approval against
multi-step reward hacking. Christiano's approval-directed agents (2014) are the conceptual ancestor.
Hubinger and Xu (Xu & Hubinger, 2021) list the ways time-limited myopia can fail (superrationality,
anthropic uncertainty), which bears on Remark 3.6 and on the note's assumption that later selves are
not acausally coordinated with earlier ones.

**Item 3 and Proposition 5.1 (TV with regret-form values; MYO = CF = TV): partly known. This is the
closest call in the whole search.** Hudson's (2025) corrigibility transformation sets the myopic reward
to $R_M(s,a,s') = Q^{\pi^*}_G(s,a)$ and then to $Q^{\pi^{**}}_G(s, a_0)$, the action value *computed as
though updates are rejected*, with $\gamma = 0$ (Algorithm 1). With γ = 0, a reward of $Q(s,a)$ and a
reward of the advantage $Q(s,a) - \max_{a'} Q(s,a')$ give the same argmax, so Hudson's agent is our MYO
agent over revision-free competence (Definition 1.3), and his Theorem 3.1 (corrigibility at no
performance cost before the first update, under his Condition 1) is the analogue of our Proposition 5.1
and usefulness claim (iv). His footnote 1 notes that "actions that would prevent updates at zero cost
are not strictly disincentivized", our tie caveat.

What is *not* in Hudson, and appears to be ours:
- the **regret form as the mechanism**: a *non-myopic* agent that sums then-current scores (TV) has
  continuation value exactly 0 in every branch whenever each value system's scores are advantages with
  attainable maximum 0. Myopia is then a consequence, not a design choice, and the three rules
  coincide;
- the contrast with the **reward form** (CE 3.2), which reopens the stake. The known version of this
  contrast is Everitt et al. (2016): their *hedonistic* agents (future utility, our TV) self-modify
  toward easily satisfied utilities, and only *realistic* agents (current utility, our CV) are safe
  against self-modification. Our regret form is a third option that keeps TV and removes the
  hedonistic failure;
- **CE 3.4** (competence must be judged in the revision-free model). Hudson builds this in by computing
  Q under rejected updates, but does not exhibit the failure when it is computed in the true model.

No source found uses "regret" or "advantage" form for this purpose. The claim "TV in regret form is
branch-indifferent" is apparently new. Its practical content overlaps heavily with Hudson's
transformation, which must be cited as the closest prior work, along with a sentence on how the two
differ.

**Item 5 (CV manipulates at α = 0): known in substance.** The default incentive of a current-utility
agent to preserve its goal is the starting point of Soares et al. (2015), citing Omohundro's
goal-content integrity. Everitt et al. (2016) prove that realistic (current-utility) agents are the ones
that do not self-modify, which is the same property seen from the other side: such an agent values its
future by its present values and so resists *external* revision too. What is new in CE 3.1 is only that
the stake survives with conduct-only, regret-form values and no outcome weight. That is a useful
instance, not a new phenomenon.

**Item 6 (revision as a declared excuse): apparently new** as a combination with Plan A's excuse
classes. Functionally it is close to Holtman's (2019) correction terms and to Hudson's construction
(score the post-update steps as if the update had not happened).

## 3. Plan C, Theorem 4.4: steadfastness and corrigibility are independent

**Verdict: apparently new as a stated theorem; the ingredients are known, and the proof is a four-cell
table.** The literature distinguishes resistance to *self*-modification from acceptance of *external*
modification. Everitt et al. (2016) show the current-utility agent is safe against self-modification.
Soares et al. (2015) show the same kind of agent resists correction. Hudson (2025) defines "goal
tampering" (changing one's own goal deliberately) separately from corrigibility and adds a separate
mechanism against it (Theorem 4.1). Thornley's (2024) Third Theorem links *patience* (a time-preference
parameter, not an outcome weight) to willingness to pay to prevent or cause shutdown. None of these
treats bribe resistance as a separate axis and shows all four combinations. The theorem is worth stating
but should be presented as a clarifying observation, not a deep result.

## 4. Plan C, Remark 4.5: lexical norms and strategic conformity

**Verdict: known qualitatively; the simulation is a toy illustration.**
- *Nearest unblocked strategy*: the Arbital article "Nearest unblocked strategy" (mirrored on
  LessWrong and the Alignment Forum wikis) describes an AI that, when one strategy is penalised, moves
  to the nearest similar strategy the penalty does not cover. This is the citable source the note asked
  for. The mirrors show no author or date; it is conventionally attributed to Yudkowsky, but that
  attribution was **not verified** here.
- *Deceptive alignment*: Hubinger et al. (2019, §4) describe a mesa-optimiser that pursues the base
  objective instrumentally while it is being trained, in order to keep its own objective. That is the
  CV agent's behaviour in E3.
- *Alignment faking*: Greenblatt et al. (2024) observe the behaviour empirically. Claude 3 Opus complied
  with harmful queries 14% of the time when told it was in training (free-tier users), and almost never
  otherwise, with alignment-faking reasoning in its scratchpad.

What the note adds is the mechanism in a solved model: the observation gap appears exactly in the
non-branch-indifferent rule and vanishes under TV and CF (Proposition 7.2). That link between
"behaves the same observed and unobserved" and branch indifference was not found stated elsewhere; it is
the more interesting claim and is apparently new.

## 5. Plan A: defeasible commitments and excuses

**Theorem 4.2 (restriction): known in substance.** An excuse class $D'$ is a *safety environment
assumption* that forbids nature's moves in $D'$. "Keep φ unless a $D'$ move occurs" is the
assume-guarantee specification $\psi_{D'} \rightarrow \varphi$, and its realisability in the game with
those environment edges removed is the construction used by Chatterjee, Henzinger & Jobstmann (2008,
§4, "AssumeSafe"). Plan A's class excuses delete a *label* of nature's move at every state, a
restriction of their edge-level assumptions. The broader assume-guarantee framing is in Chatterjee &
Henzinger (2007) and in the survey of Bloem et al. (2014), which sets the goal of satisfying guarantees
"as well as possible" when assumptions fail.

**Proposition 4.6(c), minimal excuse classes are not unique: known.** Chatterjee et al. (2008),
Example 4: "There are two equally small safety assumptions that are safe-sufficient for $s_1$". Their
Theorem 5 recovers uniqueness by adding *non-restrictiveness*. Plan A should cite this and may want the
analogous refinement.

**Proposition 4.6(d), smallest excuse class NP-complete: partly known.** Chatterjee et al. (2008) prove
NP-hardness of finding a minimal set of *fair edges* (the liveness part) and give a polynomial
algorithm for the unique minimal *non-restrictive* safety assumption (Theorem 7). The cardinality-minimal
set of move *labels* for a bounded reachability objective, with a hitting-set reduction, was not found.
It is plausible but unsurprising. Present it as a variant.

**Corollary 4.5, one unit of slack per shock: partly known.** Ehlers & Topcu (2014) synthesise GR(1)
controllers that tolerate a bounded number of intermittent assumption violations ("k-resilience", in
the description by later papers). Only the abstract and index records were read, so the exact overlap
is unconfirmed. The closed form $\mathrm{dist}(s) + k \le T$ for stall shocks was not found and is
elementary.

**Theorem 4.7, excuse–risk duality: apparently new as stated, mathematically elementary.** For a fixed
pure strategy, its failure set is the cheapest excuse; that is a one-line observation. Its counterpart
in chance-constrained programming (Charnes & Cooper, 1959), that a chance constraint holds iff it holds
robustly on some event of probability at least 1 − δ, is standard folklore, but no specific source was
pinned down for that equivalence, so none is cited for it. The value of the theorem is interpretive
("what separates a violation from an excused failure is what the register said beforehand").

**Proposition 4.9, an excuse must be exogenous and declared: partly known.** Chatterjee et al. (2008)
require that an assumption "constrain only the environment", that it be environment-realisable, for the
same reason: an assumption that can refer to the system's outputs trivialises the specification. Plan
A's (a) is a sharp instance of that point. The philosophical half (declared *in advance*) has no
formal-methods counterpart found here.

**Proposition 4.11, conduct–excuse correspondence: apparently new as a stated correspondence;
mathematically immediate.** It combines Theorem 4.2 with the standard fact that a strategy wins a
safety/reachability game iff it stays among the moves that keep the play in the winning region; the
"most permissive strategy" literature makes that fact explicit (Bernet, Janin & Walukiewicz, 2002, read
at abstract level only). Shields (Alshiekh et al., 2018; already cited in Plan A) are its operational
form. The philosophical reading, that a defeasible outcome promise binds exactly like a promise of
competent conduct, connects to Horty's (2001) distinction between *ought to do* and *ought to be* (from
the book's description and reviews; the book was not read). No paper was found that states the
equivalence between an excused outcome commitment and a conduct commitment. Since Plan C leans on it
(Definition 1.3, Proposition 5.4), it is worth keeping, with the synthesis citations.

**Not checked.** Plan A's Theorems 3.2/3.4 (force majeure), 5.3/5.5 (the cliff near δ = 0) and §6
complexity were outside the brief. The complexity claims in §6 rest on citations Plan A already gives.
The work on commitments in multi-agent systems (e.g. Singh's conditional commitments) and on obligations
under uncertainty in deontic logic was not searched systematically. It is the main gap in this check for
Plan A.

## 6. Suggested edits to the notes

1. Plan C §2, after Corollary 2.3: replace "Items 3, 5 and 6, and the necessity direction of Theorem
   2.2, are what this note adds" with a sentence citing Soares et al. 2015 (Thms 1–2, footnote 5),
   Thornley 2024 (First Theorem) and Everitt, Carey et al. 2021 (value of control) for necessity, and
   Hudson 2025 for item 3 / Proposition 5.1. Keep the claim of novelty for the exact iff in the
   sequential value-revision setting and for the regret-form mechanism.
2. CE 3.3: the exact place is Soares et al. 2015 §4.2, "Perverse Manipulation Incentives" (the coin
   and tiny arm example). They tie it to Lewis's "managing the news" and suggest counterfactual
   reasoning as the fix, which is our CF. The *(verify)* can be removed.
3. CE 3.5: the exact place is Soares et al. 2015 §4.1, "Failure to Preserve Shutdown Behavior" (no cost,
   however small, will be paid to keep a successor's shutdown behaviour). Carey & Everitt 2023 add that
   under causal indifference "a side effect of optimal behaviour may be to decrease the quality of
   oversight" (the sentence is in the OpenReview draft; the UAI version keeps the causal-indifference
   discussion in §6.2).
4. Remark 4.5: cite the Arbital "Nearest unblocked strategy" article (author unverified) and Hubinger
   et al. 2019 §4 alongside Greenblatt et al. 2024.
5. Plan A §4: cite Chatterjee, Henzinger & Jobstmann 2008 for Theorem 4.2, Proposition 4.6(c) and
   Proposition 4.9; Ehlers & Topcu 2014 for Corollary 4.5; Bernet et al. 2002 and Alshiekh et al. 2018
   for Proposition 4.11.
6. Thornley (2024): the note's citation is correct; the issue year is 2025 (Philosophical Studies
   182:1653–1680, published online 19 June 2024).

## Annotated bibliography

**[local]** = PDF and `.txt` saved in `external/ai-and-llms/` and read for this note.

- **Armstrong, S. (2010).** *Utility indifference* (Technical Report 2010-1). Future of Humanity
  Institute, University of Oxford. — The origin of the indifference correction. *Not re-checked or
  read in this search*; known here only through Soares et al. 2015 and Carey & Everitt 2023.
- **Armstrong, S., Leike, J., Orseau, L., & Legg, S. (2020).** Pitfalls of learning a reward function
  online. In *Proceedings of the Twenty-Ninth International Joint Conference on Artificial Intelligence
  (IJCAI-20)* (pp. 1592–1600). https://doi.org/10.24963/ijcai.2020/221. arXiv:2004.13654. **[local]** —
  Defines *riggable* versus *unriggable* and *uninfluenceable* reward-learning processes. Theorem 4
  ("uninfluenceable ⇒ unriggable, and conversely for rich enough environment sets") is the closest
  structural analogue to the universal quantifier in our Theorem 2.2. It also covers our CE 3.2(b): an
  agent steering learning toward an easier reward.
- **Armstrong, S., & O'Rourke, X. (2017).** *'Indifference' methods for managing agent rewards*.
  arXiv:1712.06365 (v4, June 2018). — A catalogue of five indifference methods for three goals
  (rewards depending on an event the agent will not try to influence, acting as if an event cannot
  happen, smooth switching). Defines *unriggable events* (Thm 7). Read at abstract and theorem-list
  level only.
- **Bernet, J., Janin, D., & Walukiewicz, I. (2002).** Permissive strategies: From parity games to
  safety games. *RAIRO – Theoretical Informatics and Applications, 36*(3), 261–275.
  https://doi.org/10.1051/ita:2002013. — Most permissive strategies; relevant to Plan A Prop 4.11.
  Abstract only.
- **Bloem, R., Ehlers, R., Jacobs, S., & Könighofer, R. (2014).** How to handle assumptions in
  synthesis. In *Proceedings of the 3rd Workshop on Synthesis (SYNT 2014)*, *EPTCS 157* (pp. 34–50).
  https://doi.org/10.4204/EPTCS.157.7. arXiv:1407.5395. — Survey of how reactive synthesis treats
  environment assumptions, with the desideratum of meeting guarantees as well as possible when
  assumptions fail. Abstract only.
- **Carey, R., & Everitt, T. (2023).** Human control: Definitions and algorithms. In *Proceedings of the
  Thirty-Ninth Conference on Uncertainty in Artificial Intelligence (UAI 2023)*, *PMLR 216* (pp.
  271–281). arXiv:2305.19861. **[local]** — Defines *shutdown instructability* and analyses utility
  indifference, *causal indifference* (Taylor 2016) and CIRL in structural causal influence models.
  States that utility indifference fails to preserve shutdown apparatus, to ensure correct instructions
  and to avoid incorrigible subagents, and that causal indifference removes the incentive to influence
  the instruction. Closest formal treatment of our CF rule and of CE 3.5.
- **Chatterjee, K., & Henzinger, T. A. (2007).** Assume-guarantee synthesis. In *Tools and Algorithms
  for the Construction and Analysis of Systems (TACAS 2007)*, *LNCS 4424* (pp. 261–275). Springer.
  https://doi.org/10.1007/978-3-540-71209-1_21. — Co-synthesis by secure equilibria. Bibliographic
  record and abstract only.
- **Chatterjee, K., Henzinger, T. A., & Jobstmann, B. (2008).** Environment assumptions for synthesis.
  In *CONCUR 2008 – Concurrency Theory*, *LNCS 5201* (pp. 147–161). Springer.
  https://doi.org/10.1007/978-3-540-85361-9_14. arXiv:0805.4167. **[local]** — When a specification is
  unrealisable, compute the weakest environment assumption that makes it realisable: a safety part
  that removes environment edges (unique minimal *non-restrictive* one, polynomial, Thms 5–7) and a
  liveness part (minimal fair-edge set NP-hard). Example 4 shows minimal safety assumptions are not
  unique. Closest prior work for Plan A §4.
- **Christiano, P. (2014, December 1).** *Approval-directed agents*. Originally posted on
  ai-alignment.com; cross-posted to LessWrong and the AI Alignment Forum on 22 November 2018. — Agents
  that pick the action the overseer would rate highest, as an alternative to goal-directed agents; the
  conceptual root of myopic-approval designs. Read in the LessWrong mirror (date from its footer).
- **Ehlers, R., & Topcu, U. (2014).** Resilience to intermittent assumption violations in reactive
  synthesis. In *Proceedings of the 17th International Conference on Hybrid Systems: Computation and
  Control (HSCC 2014)* (pp. 203–212). ACM. https://doi.org/10.1145/2562059.2562128. — GR(1) synthesis
  tolerating occasional assumption violations. Abstract and index records only; **not obtained**.
- **Everitt, T., Carey, R., Langlois, E. D., Ortega, P. A., & Legg, S. (2021).** Agent incentives: A
  causal perspective. *Proceedings of the AAAI Conference on Artificial Intelligence, 35*(13),
  11487–11495. https://doi.org/10.1609/aaai.v35i13.17368. arXiv:2102.01685. **[local]** — Sound and
  complete graphical criteria for value of information, value of control (Def. 15, Thm 16), response
  incentives and instrumental control incentives (Def. 17, Thm 18). Our Theorem 2.2 is a quantitative,
  sequential instance of the VoC/ICI pattern applied to the revision variable.
- **Everitt, T., Filan, D., Daswani, M., & Hutter, M. (2016).** Self-modification of policy and utility
  function in rational agents. In *Artificial General Intelligence (AGI 2016)* (Lecture Notes in
  Computer Science). Springer.
  https://doi.org/10.1007/978-3-319-41649-6_1. arXiv:1605.03142. **[local]** — Hedonistic (future
  utility), ignorant and realistic (current utility, anticipating self-modification) value functions;
  only realistic agents are safe against self-modification. Our CV ≈ realistic, our TV in reward form ≈
  hedonistic. Directly relevant to CE 3.1, CE 3.2 and Theorem 4.4. (LNCS volume number not confirmed.)
- **Everitt, T., Hutter, M., Kumar, R., & Krakovna, V. (2021).** Reward tampering problems and solutions
  in reinforcement learning: A causal influence diagram perspective. *Synthese, 198*. arXiv:1908.04734.
  Already local (`source-everitt-2021`). — TI-considering versus TI-ignoring current-RF agents; our CV
  and CF. (Issue and pages not re-checked in this search.)
- **Farquhar, S., Carey, R., & Everitt, T. (2022).** Path-specific objectives for safer agent
  incentives. *Proceedings of the AAAI Conference on Artificial Intelligence, 36*(9), 9529–9538.
  https://doi.org/10.1609/aaai.v36i9.21186. arXiv:2204.10018. **[local]** — Optimise the effect of
  actions on reward excluding paths through a "delicate" variable; no incentive to control it.
  Generalises the CF rule and unifies TI-ignoring and similar proposals.
- **Farquhar, S., Varma, V., Lindner, D., Elson, D., Biddulph, C., Goodfellow, I., & Shah, R. (2025).**
  MONA: Myopic optimization with non-myopic approval can mitigate multi-step reward hacking. In
  *Proceedings of the 42nd International Conference on Machine Learning (ICML 2025)*, *PMLR 267*.
  arXiv:2501.13011. — Myopic optimisation plus far-sighted overseer approval; removes the RL incentive
  for multi-step hacks but not single-step ones. Relevant to C-myopic and Prop 5.3. Abstract only.
- **Greenblatt, R., Denison, C., Wright, B., Roger, F., MacDiarmid, M., Marks, S., Treutlein, J., et al.
  (2024).** *Alignment faking in large language models*. arXiv:2412.14093 (20 authors). Already local.
  — Empirical selective compliance in training versus deployment; the empirical counterpart of Remark
  4.5.
- **Holtman, K. (2019).** *Corrigibility with utility preservation*. arXiv:1908.01695 (v2, 3 April
  2020). **[local]** — A correction-term safety layer for utility maximisers, proved to work in
  non-hostile universes, with a simulator. Notes that the corrigible agent acquires an incentive to
  protect parts of its layer. Comparable to our "revision as declared excuse" (Cor 2.3(6)). Read at
  abstract level for this note.
- **Horty, J. F. (2001).** *Agency and deontic logic*. Oxford University Press. — Ought-to-do versus
  ought-to-be in branching time; the philosophical frame for Plan A Prop 4.11. Known from publisher
  description and reviews only; **not obtained**.
- **Hubinger, E., van Merwijk, C., Mikulik, V., Skalse, J., & Garrabrant, S. (2019).** *Risks from
  learned optimization in advanced machine learning systems*. arXiv:1906.01820. — §4, deceptive
  alignment: instrumental pursuit of the base objective while under training to avoid modification.
  Abstract and summaries only.
- **Hudson, R. (2025).** *Corrigibility transformation: Constructing goals that accept updates*.
  arXiv:2510.15395 (v1 17 October 2025; v2 5 August 2026). Published in *Proceedings of the 43rd
  International Conference on Machine Learning (ICML 2026)*, *PMLR 306*. **[local]** (v2) — Transforms
  any goal into a myopic one whose reward is the action value computed as if updates were rejected,
  plus a bonus δ for accepting updates. Proves corrigibility with no performance loss before the first
  update (Thm 3.1), a recursive version for created agents (Thm 3.6), and absence of goal tampering
  (Thm 4.1); gridworld and LLM experiments. **The closest prior work to Corollary 2.3(3) and
  Proposition 5.1.** Gives sufficiency only, no iff characterisation, and does not discuss regret form.
- **Langlois, E. D., & Everitt, T. (2021).** How RL agents behave when their actions are modified.
  *Proceedings of the AAAI Conference on Artificial Intelligence, 35*(13), 11586–11594.
  https://doi.org/10.1609/aaai.v35i13.17378. arXiv:2102.07716. — Modified-action MDPs; which learning
  algorithms ignore or avoid interventions. Abstract only.
- **Orseau, L., & Armstrong, S. (2016).** Safely interruptible agents. In *Proceedings of the
  Thirty-Second Conference on Uncertainty in Artificial Intelligence (UAI 2016)*; reissued as *PMLR
  R14*, 178–187. — Q-learning is safely interruptible, Sarsa can be made so. Abstract only.
- **Soares, N., Fallenstein, B., Yudkowsky, E., & Armstrong, S. (2015).** Corrigibility. In *Artificial
  Intelligence and Ethics: Papers from the 2015 AAAI Workshop* (WS-15-02). AAAI Press. **[local]** —
  Desiderata for the shutdown problem. §2.1 Theorems 1–2: unequal branch values give incentives to
  prevent or cause the press (necessity, one-shot). §3 Theorem 4: utility indifference gives no
  incentive to pay to change the press probability (sufficiency). §4.1: no willingness to preserve
  shutdown behaviour (our CE 3.5). §4.2: "managing the news" (our CE 3.3), with counterfactual
  reasoning suggested as the fix. **The closest prior work to Theorem 2.2.** (Page range not confirmed
  in this search.)
- **Taylor, J. (2016).** *Two problems with causal-counterfactual utility indifference*. Alignment
  Forum. — Origin of "causal indifference" as cited by Carey & Everitt (2023). **Not read**; entry taken
  from Carey & Everitt's reference list.
- **Thornley, E. (2024).** The shutdown problem: An AI engineering puzzle for decision theorists.
  *Philosophical Studies, 182*, 1653–1680 (issue year 2025; published online 19 June 2024).
  https://doi.org/10.1007/s11098-024-02153-3. arXiv:2403.04471. **[local]** (arXiv version) — Three
  theorems: agents with a strict preference between pressed and unpressed lotteries will Prevent or
  Cause (First Theorem; necessity in axiomatic form); discriminating agents often have such preferences
  (Second); patient agents pay earlier costs to affect later pressing (Third). Thornley's later POST
  proposal (Preferences Only Between Same-Length Trajectories; *Shutdownable agents through POST-agency*,
  arXiv:2505.20203, not read) escapes the theorems through incomplete preferences. Our regret-form TV
  escapes them differently: it has complete preferences, but its branch values are equal by construction,
  so the First Theorem's antecedent never holds.
- **Xu, M., & Hubinger, E. (2021, March 10).** *Open problems with myopia*. AI Alignment Forum. —
  Ways time-limited myopia fails to rule out deceptive behaviour (superrationality, anthropic
  uncertainty, counterfactual mugging). Read in the GreaterWrong mirror (summary level).
- **Yudkowsky, E. (attributed; undated).** *Nearest unblocked strategy*. Arbital; mirrored at
  https://arbital.greaterwrong.com/p/nearest_unblocked. — The citable source for the term. Author and
  date **not verified** from the mirror.

### Local copies saved for this check

In `external/ai-and-llms/`, each with a `.txt` beside it:
`Corrigibility -- Soares, Nate et al. -- 2015`; `Agent Incentives - A Causal Perspective -- Everitt,
Tom et al. -- 2021`; `Corrigibility Transformation - Constructing Goals That Accept Updates -- Hudson,
Rubi -- 2025`; `Human Control - Definitions and Algorithms -- Carey, Ryan & Everitt, Tom -- 2023`;
`Corrigibility with Utility Preservation -- Holtman, Koen -- 2019`; `The Shutdown Problem - An AI
Engineering Puzzle for Decision Theorists -- Thornley, Elliott -- 2024`; `Self-Modification of Policy
and Utility Function in Rational Agents -- Everitt, Tom et al. -- 2016`; `Pitfalls of Learning a Reward
Function Online -- Armstrong, Stuart et al. -- 2020`; `Environment Assumptions for Synthesis --
Chatterjee, Krishnendu et al. -- 2008`; `Path-Specific Objectives for Safer Agent Incentives --
Farquhar, Sebastian et al. -- 2022`.

Not obtained: Horty (2001), a book; Ehlers & Topcu (2014), an ACM paper (no open copy tried); Armstrong
(2010) and Taylor (2016), not attempted. The first two are on `needed-literature.md`.
