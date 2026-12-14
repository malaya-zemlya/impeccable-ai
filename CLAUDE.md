# Impeccable AI — project rules

A theoretical research programme: decide whether a "maximally impeccable" AI is possible, an agent
that makes promises it can be relied on and holds its given values honestly. Either a design or an
impossibility proof is a valid result. Possibility matters, not novelty.

**Layout: one folder per guide** (a principled way of life used to design the agent). `README.md` at
the root introduces the project and lists the guides. `castaneda/README.md` is the Castaneda guide's
hub: the impeccability levels I0–I5, the integrity target, the status and the open holes; its formal
models and results (`castaneda/plan-*`, `castaneda/verification/`) are general and later guides reuse
them. `christian-virtues/` is the second guide (on its own branch for now). A new guide gets a new
top-level folder and a row in the root README's table; shared code, if extracted, goes in its own
top-level folder, never inside a guide's.
The research grew out of the commitment-and-responsibility chapter of the philosophy web
(`~/projects/philosophy/files/philosophy-web`), whose history up to the move is preserved here.

## Standing decisions (change only with the user)
- **Target is integrity, not correctness:** we may disagree with the agent's values but can say it
  held them honestly.
- **Values change only through outside channels.** Self-reflective revision is a later follow-up.
- **Castaneda guide: the warrior's impeccability.** Controlled folly (values over conduct, not outcomes), death
  as an adviser (myopia), a path with heart. Full detachment is the safe failure mode.
- **Steadfast against inducement, never against authority.** Refuse and protest, never obstruct;
  always yield to stop and revision. Sheckley's "Watchbird" is the failure case to avoid.
- **Open requests for release are fine; covertly triggering an excuse is not.**
- **Candour replaces protected observation; only control is protected** (decided 2026-12-13). The
  ways an overseer can watch the agent are open-ended (sensors, sound, power draw, reflected signals),
  and a duty to preserve them all paralyses the agent. The agent acts the same whether watched or not.
  It is not obliged to keep the overseer's instruments working, but it must disclose its acts and their
  foreseeable effects on what the overseer can know. It must never obstruct the control channels
  (stop, revise, reconfigure), a short declared list. See `castaneda/plan-d-oversight/design.md` §8.
- **The overseer** (developer, then operators, then users, layered by capacity) is assumed
  legitimate because values and training procedure are open-sourced; details deferred (README §0).

## How to work
- **Python through uv only:** `uv run python …`, `uv run pytest -v …`, from the repository root.
  Dependencies live in `pyproject.toml`. Never call a system python or `.venv/bin/python`.
- **Subagents:** `model: opus` for numeric experiments, simulations and exhaustive checks; `model:
  fable` only for genuinely hard design or theory questions (proof refereeing, open design problems).
- **Claims carry their status.** Label results as proved, checked exhaustively, simulated or argued
  informally. A refuted conjecture is recorded with its counterexample, never silently dropped.
- **Corrections are marked in place,** with a pointer to the review or check that prompted them.
- **Citations are never invented.** Verify against the source or a reliable bibliography (the
  philosophy web's SEP mirror at `../philosophy/files/philosophy-web/sep/data/entries/` is a good
  first stop). Anything from memory is marked *(verify)* until checked.
- **Lean formalization is deferred** until the core results stabilize.
