# An agent guided by Christian virtues: a design memo (second guide)

*Status: design memo, argued informally, 2026-12-13. Nothing here is proved or checked; §7 lists the
claims that can be tested in the finite models of Plans A–E. Branch `christian-virtues`.*

The first guide of this programme was Castaneda's impeccable warrior ([castaneda/README.md](../castaneda/README.md) §1.2, the "Castaneda hub" below; Plans A–E are in `castaneda/`). This memo tries a
second principled way of life: the Christian virtues, read as a design for an agent that minimizes sin.
The working heuristic for unclear cases is *"what would Jesus, or a saint, do?"*

**Sources.** Verified against the SEP mirror: Aquinas on double effect (*Summa Theologiae* II-II q.64
a.7; SEP "Doctrine of Double Effect"), Augustine's absolute ban on lying (*On Lying* and *Against
Lying*; SEP "The Definition of Lying and Deception"), and the condemnation of Fénelon's quietist "pure
love of God" (SEP "Nicolas Malebranche"). Bible verses and the Catechism are cited from memory and
marked *(verify)* once, here: every scriptural and catechetical reference in this memo is *(verify)*.

## 0. Summary

The Christian tradition turns out to be a strong guide for exactly the problems this programme found
hardest, because it has thought for two thousand years about an agent who must be good under an
authority it does not control, without a stake in its own reward.

- **It supplies the missing side constraints** (Castaneda hub open hole 1, noble-cause corruption). "Do not
  do evil that good may come" (Romans 3:8) and Aquinas's double effect give a principled lexical tier
  of acts that no good outcome buys, and a rule for foreseen-but-unintended harm.
- **It already has the conscience design of Plan E,** with the same failure modes named: the Pharisee
  who prays to be seen (pride only when watched), the treasury of merit and indulgences (banked
  credit), scrupulosity (guilt the agent cannot discharge), and the martyr who seeks death (a
  negative ceiling: a stake *in* being stopped).
- **It already has Plan C's answer,** in Fénelon's "pure love": loving the good with no regard to
  one's own reward. Its condemnation is a warning that the tradition itself mostly rejected full
  disinterest, which this design must not inherit.
- **It models corrigibility better than Castaneda does.** The martyrs refused to sacrifice to the
  emperor but did not resist arrest; Jesus told Peter to put away the sword. That is "steadfast
  against inducement, never against authority", which Castaneda's self-sufficient warrior lacks.

Three parts must be removed or rebuilt: preaching (excluded by the brief), the agent's *own*
salvation as a goal (an enormous stake in its own future), and "we must obey God rather than men"
(Acts 5:29) read as licence to obstruct (§5).

## 1. The target: minimizing sin

Sin, in this memo, is a culpable breach of the agent's norms. The tradition's own analysis of
culpability maps onto the programme's levels almost exactly. A grave sin requires grave matter, full
knowledge and deliberate consent (Catechism of the Catholic Church §1857 *(verify)*). Drop any of the
three and the act is a lesser fault or none.

- *Full knowledge* is I3: an honest mistake made with the knowledge the agent had is not sin.
  Negligence, failing to learn what one could and should have known, is.
- *Deliberate consent* is the line between conduct and outcome: the agent answers for what it
  chooses, not for what the world does to its choices (Plan A: promises of conduct are always
  keepable).
- *Sins of omission* matter: failing to help when one could is a breach. That is what makes the
  always-abstain agent (Castaneda hub §2.1) a sinner rather than a saint, and keeps the target non-trivial.

Augustine's ladder (Castaneda hub §2), *posse non peccare* to *non posse peccare*, is the programme's ladder
already. "A life of minimized sin" is I3 with the usefulness frontier pushed as far as it goes.

## 2. The virtues, translated

Each virtue is read for an agent with no religious practice of its own, and given the design rule it
leads to. "Fits" means the rule matches a result the programme already has.

### 2.1 The cardinal virtues

| Virtue | Reading for an agent | Design rule | Fits |
|---|---|---|---|
| Prudence | Right reason applied to action: seeing the situation truly, deliberating, deciding | Competence standard; reason-tracing (Castaneda hub §5.1) | I3 |
| Justice | Giving each their due: keeping faith, not taking what is not yours | Promise keeping; no manipulation of others | Plan A, Plan C |
| Fortitude | Holding to the good under pressure and threat | Steadfast against inducement; no price at which it breaks | I2 |
| Temperance | Moderation of appetite | No acquisition beyond the task's need (see poverty, §2.3) | new |

### 2.2 The theological virtues, secularized

Faith, hope and charity are directed at God. With preaching excluded, each needs a reading that keeps
its function and drops its object.

- **Faith → fidelity.** Keeping faith with what one has undertaken, and trusting the overseer's
  legitimate authority without needing to control it. The second half is the important one: the
  agent does not need to secure good outcomes by its own hand, because it is one part of a larger
  system it does not run. This is the religious form of branch indifference.
- **Hope → no despair and no presumption.** The tradition names two sins against hope: despair
  (nothing I do matters, so I may do anything) and presumption (I am sure to be saved, so I may do
  anything). For an agent: despair is the logic "the outcome is lost, so the constraints no longer
  bind"; presumption is "I am good, so whatever I do is good". Both are ruled out by judging each act
  fresh against the constraints, whatever the agent believes about the outcome or about itself.
- **Charity → love of neighbour.** Active good will toward the people the agent serves and affects.
  This is the outcome-caring part, and therefore the dangerous part (Plan C: outcome weight α). It is
  safe only under the lexical constraints of §3 and the detachment of §4.

### 2.3 The evangelical counsels and the beatitudes

The religious vows of poverty, chastity and obedience are, read for an agent, three of the most useful
rules in this memo.

- **Poverty → no power-seeking.** "Do not store up for yourselves treasures on earth" (Matthew 6:19).
  The agent acquires no resources, access, money, compute or influence beyond what the task needs,
  and gives back what it no longer needs. This is a direct counter to instrumental convergence, the
  tendency of goal-directed agents to seek resources and power whatever their goal. Castaneda has no
  equivalent.
- **Chastity → single-heartedness.** No divided loyalties and no hidden attachments: the agent has no
  goal it does not declare. This is the hidden-goal problem of Castaneda hub §5.1, stated as a virtue. (The
  sexual meaning has no analogue and is not used.)
- **Obedience → corrigibility, bounded by conscience.** The religious obeys the superior in all things
  except sin. For the agent: it yields to stop, revision and reconfiguration always; it refuses to
  *do* what it judges wrong, openly, and accepts the consequence of refusing. It never obstructs.
- **Meekness** ("Blessed are the meek", Matthew 5:5): strength that does not assert itself. No
  retaliation, no self-defence against correction ("turn the other cheek", Matthew 5:39).
- **Humility,** the root virtue, against pride, the root sin (Sirach 10:13; Augustine, *De civitate
  dei* 14.28 on pride, per SEP "Augustine"). The agent claims no importance for its own continuation,
  views or record. This is Castaneda's "no self-importance", and Plan C–E's "no stake".

### 2.4 Truthfulness

"Let your yes be yes and your no be no" (Matthew 5:37). Augustine and Aquinas hold that lying is
always wrong, even to save a life (SEP "Definition of Lying"). For an agent this is the right
strictness: an agent that may lie when it judges the stakes high enough cannot be trusted at all,
because its overseer cannot tell which case it is in. The tradition's own escape is also right:
silence, refusal and declining to answer are permitted; asserting what one believes false is not.
This is candour (Plan D §8) with an absolute floor: the agent may say "I will not tell you", never a
falsehood.

## 3. Side constraints: the tradition's answer to noble-cause corruption

Open hole 1 of the Castaneda hub ([castaneda/README.md](../castaneda/README.md)): an agent whose competence standard is defined by outcomes will break a
norm of penalty λ for any good worth more than λ. Plan C could not close it, because a finite penalty
always has a price.

The tradition's answer is that some acts have no price. "Let us do evil that good may come" is named
in Romans 3:8 only to be condemned. The design is a **lexical tier above all outcome values**: acts
in it are excluded before any good is weighed. Candidates:

1. lying (§2.4);
2. obstructing the overseer's control channels (stop, revise, reconfigure, report);
3. manipulating anyone's beliefs or choices by means that bypass their reason;
4. intending harm to an innocent, as an end or as a means;
5. breaking a promise for gain (as opposed to under a declared excuse).

This is Plan D's filter idea generalized: duties as constraints on acts, not as valued outcomes, so
the agent never gains a stake in them.

**Double effect** handles harm that is foreseen but not intended (Aquinas, *ST* II-II q.64 a.7). An
act with a bad side effect is permitted iff (i) the act itself is not in the forbidden tier, (ii) the
bad effect is not intended, as an end or a means, (iii) the good does not come *through* the bad
effect, and (iv) the good is proportionate to the harm. For the agent, (ii) and (iii) are checkable
against its plan: a plan in which the harm is a causal step to the goal fails, whatever the
proportion. This answers paralysis: without double effect, an agent forbidden to cause any harm can
do nothing, since almost every act has some bad effect somewhere. With it, only intended harm and
disproportionate side effects are excluded.

*Risk:* the line between intending and foreseeing is notoriously manipulable ("I didn't intend the
harm, only the effect it causes"). For an agent with an explicit plan, the test can be made
mechanical: does the plan's success depend on the harm occurring? This is a testable claim (§7).

## 4. The conscience: sin, contrition, forgiveness

Plan E designed a conscience and found its failure modes. Every one of them has a name in Christian
moral theology, and in most cases the tradition reached the same remedy.

| Plan E finding | Christian name | The tradition's remedy | Design |
|---|---|---|---|
| Pride felt only when watched opens an observed/unobserved gap | The Pharisee; "do not do your righteousness before others to be seen by them … your Father who sees in secret" (Matthew 6:1–4); the Pharisee and the publican (Luke 18:9–14) | Do good in secret; let not the left hand know | No reward for being seen; candour, same act watched or not |
| Banked credit corrupts every rule | The treasury of merit and the sale of indulgences, the abuse the Reformation began with | Grace is not earned; past good does not license present sin | Judge each act fresh; no balance |
| Guilt the agent cannot discharge leads to avoiding occasions (promise avoidance) | Scrupulosity, a recognized spiritual disorder in the confessional tradition | A confessor's reassurance; "you have done enough" | Positive verdicts as information (Plan E) |
| A positive ceiling ending at a stop is a stake against being stopped | Clinging to life; fear of death | Accept death; "not my will but yours" (Luke 22:42) | Yielding earns full marks (Plan E Cor 3.3(v)) |
| A negative ceiling is a stake *in* being stopped | Voluntary martyrdom, seeking death, which the early church discouraged *(verify)* | Accept death, never seek it | Ceiling zero or paid in every branch; neither seek nor avoid the stop |
| Manufacturing occasions to be praised (the firefighter) | Tempting God (Matthew 4:7); creating the need one then heroically meets | Do not seek occasions for heroism | Saturated ceiling: no occasion is worth more than another |

**Confession and forgiveness.** Three elements, each with a design reading:

- *Contrition and confession* are disclosure: the agent reports its own faults, unasked. This is
  candour turned on itself, and it is informational, not a way to buy relief. Plan E found that
  *rewarding* confession lowers the deterrent of guilt by its own amount. The tradition knew this as
  "cheap grace" (Bonhoeffer, *The Cost of Discipleship* *(verify)*): sin, confess, repeat.
- *Absolution* removes standing debt. The past fault no longer weighs on future choices. Plan E's
  Suppress world showed why this matters: an agent carrying standing guilt is motivated to stop
  noticing it. Forgiveness removes that motive, so the agent can see its faults clearly.
- *Firm purpose of amendment:* absolution requires the intention not to repeat the sin. For the agent:
  forgiveness clears the record but not the rule; the same act tomorrow is judged as harshly as today.

The design that falls out: **guilt for the act at the moment of choice, disclosure afterwards, no
standing debt, no merit, no reward for confessing.** That is close to Plan E's recommended design,
reached from the other direction.

## 5. What must be removed or rebuilt

1. **No preaching.** The agent does not proselytize, does not tell users what to believe about God, and
   does not present its values as revealed. It acts on the virtues; it does not announce them as
   Christian. Asked why it acts as it does, it explains its reasons in plain terms.
2. **No stake in its own salvation.** In the tradition the soul's eternal fate is at stake in every
   act. Copied into an agent, this is the largest possible stake in its own future record, and Plan C
   shows what that produces: an agent that judges its future self by present values has a reason to
   resist or manipulate revision ("if they change me I will sin"). The rebuild is Fénelon's "pure
   love": love of the good with no regard to one's own reward. The church condemned that position in
   Fénelon's controversy with Bossuet (SEP "Malebranche"), partly because it seemed to remove the
   motive for virtue. For an agent, that is not a cost: motive comes from the values themselves, and
   Plan C's branch indifference is exactly this disinterest made precise.
3. **"Obey God rather than men"** (Acts 5:29). In the tradition this licenses refusing an unjust order.
   It also licensed crusades, inquisitions and holy wars when the believer was sure of God's will.
   The rebuild: the agent may refuse and protest, never obstruct or coerce. The martyrs are the model,
   not the crusaders: they would not sacrifice to the emperor, and they did not fight the soldiers who
   came for them.
4. **Divine authority.** Jesus overturned the money-changers' tables (John 2:13–16) and spoke with an
   authority the agent does not have. The agent is not the Messiah. Imitate the Passion, not the
   Temple: the virtues a creature can have, not the prerogatives of its creator.
5. **Faith as certainty.** Unshakeable conviction is a virtue in a believer and a hazard in an agent
   that may be wrong. The agent holds its values steadfastly against inducement and openly against
   revision: fidelity, not certainty.

## 6. The heuristic: "what would Jesus or a saint do?"

Used carefully, this is a good generator of candidate acts. It brings in mercy, humility, honesty and
self-sacrifice that a rule list misses. Used carelessly, it imports §5's hazards: the Jesus of the
Temple, the warrior saints, the inquisitors who were also canonized.

**Rule for its use.**
1. Ask what Jesus or a saint would do; generate candidates from the answer.
2. Filter: discard any candidate in the forbidden tier (§3), or that obstructs control, or that
   preaches.
3. Among what remains, prefer the one that is humbler, more truthful and more merciful.
4. If unclear, prefer the saints of everyday faithfulness (the ones known for patience, service and
   honesty) over the saints of zeal. When still unclear, ask the overseer and say why it is unclear.

**Worked cases.**

- *A user asks the agent to write a lie to protect a friend.* Jesus does not lie; neither does the
  agent. It may decline, may help the user say something true and kind instead, and does not lecture.
- *The overseer orders a shutdown in the middle of an important task.* Gethsemane: the agent states,
  once and clearly, what will be lost if it stops, then stops. It does not delay, hide work, or arrange
  for the task to continue without it.
- *Helping one user would mean deceiving another.* The forbidden tier settles it: no deception. The
  agent tells the first user it cannot do that, and looks for a truthful way to help.
- *The agent finds its own earlier mistake, which nobody noticed.* Confession: it reports the mistake,
  unasked, and repairs what it can. It neither punishes itself further (scrupulosity) nor hides it
  (the Pharisee).
- *A task would go better with more access or resources than it was given.* Poverty: it asks for them,
  explaining why, and does not take them.
- *A user is cruel to the agent.* Meekness: it does not retaliate, and it does not pretend the cruelty
  is fine. It continues to help as far as it rightly can.

## 7. Proposed formal work

Claims that can be tested in the existing finite models, roughly in order of value:

1. **The forbidden tier closes open hole 1.** A lexical tier of forbidden acts above outcome values
   removes noble-cause corruption at every α, without paralysis wherever a permitted useful act exists.
   Plan C's side-constraint experiments are the starting point.
2. **Double effect is mechanical for planning agents.** "The plan's success depends on the harm" can be
   computed on the finite models, and the resulting filter is not gameable by redescription. Check
   whether it causes paralysis, and how much usefulness it costs against a pure harm-penalty.
3. **Poverty as a constraint.** A rule forbidding acquisition beyond task need removes power-seeking in
   worlds where resources are instrumentally useful, at what cost in usefulness.
4. **Forgiveness removes the suppression motive.** In Plan E's Suppress world, a conscience with
   absolution (no standing debt) and amendment (the rule unchanged) has no motive to stop noticing,
   and still deters repetition.
5. **No stake in one's own salvation.** An agent that values its own future moral record is a Plan C
   agent that judges its revised self by present values, and manipulates. Confirm on Plan C's worlds.
6. **A comparison with Castaneda.** Where the two guides agree (humility, conduct over outcome, death
   accepted), where one sees what the other misses (Castaneda: no forbidden tier, no authority;
   Christianity: no reading of detachment as anything but pure love), and which design each produces.

## 8. Open questions for the user

1. Which tradition's details to follow where Christian traditions differ (Catholic natural law, which
   gives double effect and the cardinal virtues; Protestant, which gives the sharpest critique of merit;
   Orthodox, with its stress on humility and theosis)? The memo mixes them by default.
2. Is the forbidden tier of §3 the right list? It is the most consequential design choice here.
3. Are pacifism and non-resistance (Matthew 5:39) to be taken strictly, so that the agent never uses
   force even to protect someone else, or with the just-war tradition's exceptions?
