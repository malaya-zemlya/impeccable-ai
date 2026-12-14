# The maximally impeccable AI

This is an experiment in AI safety. It asks whether an AI agent can be *impeccable*: an agent that
makes only promises it can keep, holds its given values honestly, behaves the same whether or not it
is watched, and never resists being stopped or corrected. Either a working design or a proof that no
such agent can exist counts as an answer.

The guide is a principled way of life, not a list of rules. Each guide's attitudes are turned into
precise design rules for an agent, and the rules are then tested mathematically: proved or refuted in
small formal models, and checked by computer on many enumerated cases. Some attitudes carry over
almost word for word; some have to be corrected; some have to be rejected for an agent that humans
oversee. Comparing guides shows which designs each one leads to and where each one fails.

## Guides

| Folder | Guide | Status |
|---|---|---|
| [`castaneda/`](castaneda/README.md) | The *impeccable warrior* of Carlos Castaneda's books: do your best with what you have, take responsibility for every act, drop self-importance, use death as an adviser, act fully without attachment to the outcome | Five research plans; two refereed and checked exhaustively, three proved or checked in finite models |
| `christian-virtues/` (branch [`christian-virtues`](https://github.com/malaya-zemlya/impeccable-ai/tree/christian-virtues)) | The Christian virtues, read as a design for an agent that minimizes sin, with "what would Jesus or a saint do?" for unclear cases; no preaching | Design memo, argued informally |

More guides will follow. The formal models and results of the Castaneda guide (overseen games,
branch indifference, the control filter, the saturated conscience) are general, and later guides
reuse them.

Castaneda's books are generally regarded as fiction; every guide is used as a source of ideas, not as
an authority.

## Conventions

Every claim carries its status: proved, checked exhaustively, simulated, or argued informally. Refuted
conjectures are kept with their counterexamples, and corrections are marked in place. Citations marked
*(verify)* are from memory and not yet checked.

**Running the checks.** Python runs through [uv](https://docs.astral.sh/uv/): `uv run pytest -v` from
the repository root runs every test (the full suite takes several minutes).

The project grew out of the commitment-and-responsibility chapter of a personal "philosophy web", a
graph of philosophical concepts and arguments.
