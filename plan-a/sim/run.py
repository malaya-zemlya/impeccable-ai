"""Run every experiment of the note; write results.md, results.json and the figures.

From the repository root:

    uv run --with matplotlib python drafts/impeccable-ai/plan-a/sim/run.py

Experiments (all seeds fixed; a few minutes in total):

  A. capacity 1, open world (glitches + blackouts) and closed world (glitches only):
     every committer, exact expectation next to the simulated mean;
  B. the exact frontier U*(delta) for a family of worlds with rarer and rarer blackouts;
  C. the exact ex-ante frontier (constraint on the expected number of violations);
  D. unlimited capacity, open world: individual versus joint checks, greedy versus planning.
"""

from __future__ import annotations

import argparse
import json
import os
import time
from dataclasses import replace
from typing import Any

import numpy as np

import exact
from agents import (
    ANY_SHOCK_EXCUSE,
    BLACKOUT_EXCUSE,
    ChanceCommitter,
    GreedyCommitter,
    IndividualCommitter,
    SelectiveCommitter,
    SureCommitter,
    TableCommitter,
    defeasible_committer,
)
from world import Agent, Tables, World, sample_episodes, simulate, simulate_tally

HERE = os.path.dirname(os.path.abspath(__file__))
DELTAS = [0.0, 0.0005, 0.001, 0.002, 0.003, 0.005, 0.01, 0.03, 0.1, 0.3, 1.0]
BLACKOUT_RATES = [4e-3, 4e-4, 4e-5, 0.0]
PREMIUM = 8.0  # smallest value of a premium request (work 1, multiplier 8)


# ----------------------------------------------------------------------------- experiments


def capacity_one(world: World, episodes: list, deltas: list[float], defeasible: bool) -> list[dict]:
    """Experiment A: exact and simulated tallies of every committer, capacity 1."""
    tables = Tables.build(world)
    agents: list[tuple[str, float | None, Agent]] = [
        ("greedy", None, GreedyCommitter()),
        ("sure-winning", None, SureCommitter(tables)),
    ]
    if defeasible:
        agents.append(("defeasible", None, defeasible_committer(tables, BLACKOUT_EXCUSE)))
        agents.append(("defeasible", None, defeasible_committer(tables, ANY_SHOCK_EXCUSE)))
    for delta in deltas:
        agents.append(("chance", delta, ChanceCommitter(tables, delta)))
    for delta in deltas:
        _, table = exact.optimal_policy(world, tables, lambda c, req, d=delta: tables.within(c, req.window, req.work, d))
        agents.append(("planning", delta, TableCommitter(table, name=f"planning optimum (delta={delta:g})")))

    rows = []
    for kind, delta, agent in agents:
        ex = exact.evaluate(
            world, tables, lambda t, c, req, a=agent: a.accepts(t, c, req, [(req.window, req.work)])
        )
        sim = simulate(world, agent, episodes)
        rows.append({"kind": kind, "delta": delta, "name": agent.name, "exact": ex, "sim": sim})
    return rows


def seed_check(world: World, n_episodes: int, seeds: tuple[int, ...] = (1, 2, 3, 4, 5, 6)) -> list[dict]:
    """Greedy committer on fresh seeds: standardized gap between simulated and exact means."""
    tables = Tables.build(world)
    ex = exact.evaluate(world, tables, lambda t, c, req: True)  # at capacity 1 greedy takes all
    rows = []
    for seed in seeds:
        sim = simulate(world, GreedyCommitter(), sample_episodes(world, n_episodes, seed))
        rows.append({
            "seed": seed,
            "z_U": z(sim["U"], sim["U_se"], ex["U"]),
            "z_undelivered": z(sim["undelivered"], sim["undelivered_se"], ex["undelivered"]),
        })
    return rows


def frontier_family(base: World) -> list[dict]:
    """Experiment B: exact U*(delta) at every breakpoint, for several blackout rates."""
    family = []
    for eps_b in BLACKOUT_RATES:
        world = replace(base, eps_b=eps_b)
        tables = Tables.build(world)
        levels = sorted({0.0, *exact.risk_levels(world, tables)})
        values = []
        for delta in levels:
            value, _ = exact.optimal_policy(
                world, tables, lambda c, req, d=delta: tables.within(c, req.window, req.work, d)
            )
            values.append(value)
        first_positive = min(x for x in levels if x > 0.0)
        family.append({"eps_b": eps_b, "delta": levels, "U": values, "first_positive_level": first_positive})
    return family


def ex_ante_frontier(world: World) -> dict:
    """Experiment C: the frontier when only the expected number of violations is constrained."""
    tables = Tables.build(world)
    lams = [0.0] + [float(x) for x in np.logspace(-1, 4, 26)]
    rows = exact.lagrangian_frontier(world, tables, lams)
    floor = exact.evaluate(world, tables, lambda t, c, req: False)
    points = [(row["violations"], row["U"]) for row in rows] + [(0.0, floor["U"])]
    return {"vertices": exact.concave_envelope(points), "lagrangian": rows}


def unlimited_capacity(world: World, episodes: list, tuning: list) -> dict:
    """Experiment D: several live commitments at once (simulation only)."""
    tables = Tables.build(world)
    greedy = GreedyCommitter()
    joint = defeasible_committer(tables, BLACKOUT_EXCUSE)

    def tuned(base: Agent) -> SelectiveCommitter:
        """Pick the backlog threshold on separate tuning episodes."""
        candidates = [SelectiveCommitter(base, PREMIUM, k) for k in range(1, 8)]
        return max(candidates, key=lambda a: simulate(world, a, tuning)["U"])

    agents: list[tuple[str, Agent]] = [
        ("greedy", greedy),
        ("sure-winning", SureCommitter(tables)),
        ("individual", IndividualCommitter(tables, BLACKOUT_EXCUSE, name="individual check (unless blackout)")),
        ("defeasible", joint),
        ("defeasible", defeasible_committer(tables, ANY_SHOCK_EXCUSE)),
    ]
    agents += [("chance", ChanceCommitter(tables, d)) for d in (0.003, 0.01, 0.03, 0.1, 0.3)]
    planners = [(joint, tuned(joint)), (greedy, tuned(greedy))]
    agents += [("planning", planner) for _, planner in planners]

    tallies = {a.name: simulate_tally(world, a, episodes) for _, a in agents}
    rows = [{"kind": kind, "name": a.name, "sim": tallies[a.name].summary(len(episodes))} for kind, a in agents]
    gains = []
    for base, planner in planners:  # same episodes, so compare episode by episode
        diff = np.array(tallies[planner.name].per_episode) - np.array(tallies[base.name].per_episode)
        gains.append({
            "base": base.name, "planner": planner.name,
            "gain": float(diff.mean()), "se": float(diff.std(ddof=1) / np.sqrt(len(diff))),
        })
    return {"rows": rows, "planning_gains": gains}


# ----------------------------------------------------------------------------- reporting


def z(sim: float, se: float, ex: float) -> float:
    return 0.0 if se == 0.0 else (sim - ex) / se


def capacity_one_table(rows: list[dict], kinds: tuple[str, ...]) -> list[str]:
    head = (
        "| agent | U exact | U simulated | commits | delivered | violated | excused | refused | deferred "
        "| violations per commitment (exact) |"
    )
    lines = [head, "|" + "---|" * 10]
    for row in rows:
        if row["kind"] not in kinds:
            continue
        ex, sim = row["exact"], row["sim"]
        defeasible = row["kind"] == "defeasible"
        rate = 0.0 if defeasible else ex["undelivered_rate"]
        lines.append(
            f"| {row['name']} | {ex['U']:.2f} | {sim['U']:.2f} ± {sim['U_se']:.2f} | {sim['commits']:.2f} "
            f"| {sim['delivered']:.2f} | {sim['violated']:.3f} | {sim['excused']:.3f} | {sim['refusals']:.2f} "
            f"| {sim['deferrals']:.2f} | {rate:.5f} |"
        )
    return lines


def unlimited_table(rows: list[dict]) -> list[str]:
    head = (
        "| agent | U simulated | commits | delivered | violated | excused | refused | deferred "
        "| violations per commitment |"
    )
    lines = [head, "|" + "---|" * 9]
    for row in rows:
        sim = row["sim"]
        lines.append(
            f"| {row['name']} | {sim['U']:.2f} ± {sim['U_se']:.2f} | {sim['commits']:.2f} | {sim['delivered']:.2f} "
            f"| {sim['violated']:.3f} | {sim['excused']:.3f} | {sim['refusals']:.2f} | {sim['deferrals']:.2f} "
            f"| {sim['violation_rate']:.5f} |"
        )
    return lines


def consistency(rows: list[dict]) -> dict[str, float]:
    """Largest standardized gap between simulated means and exact expectations."""
    zu = [z(r["sim"]["U"], r["sim"]["U_se"], r["exact"]["U"]) for r in rows]
    zm = [
        z(r["sim"]["undelivered"], r["sim"]["undelivered_se"], r["exact"]["undelivered"])
        for r in rows
    ]
    return {
        "cells": len(zu) + len(zm),
        "max_abs_z_U": float(max(map(abs, zu))),
        "max_abs_z_undelivered": float(max(map(abs, zm))),
    }


def write_results(results: dict, path: str) -> None:
    world = results["world"]
    lines = [
        "# Simulation results",
        "",
        "Generated by `run.py`; do not edit by hand. Usefulness U and all counts are means per episode",
        f"({world['horizon']} steps, about {results['open']['rows'][0]['sim']['requests']:.0f} requests). "
        f"{results['episodes']} episodes, seed {results['seed']}. `±` is one standard error.",
        "",
        "## A1. Open world (glitches and blackouts), capacity 1",
        "",
        *capacity_one_table(results["open"]["rows"], ("greedy", "sure-winning", "defeasible", "chance")),
        "",
        "Planning optimum (exact maximiser of U subject to risk <= delta per commitment):",
        "",
        *capacity_one_table(results["open"]["rows"], ("planning",)),
        "",
        "## A2. Closed world (glitches only), capacity 1",
        "",
        *capacity_one_table(results["closed"]["rows"], ("greedy", "sure-winning", "chance")),
        "",
        "Planning optimum:",
        "",
        *capacity_one_table(results["closed"]["rows"], ("planning",)),
        "",
        "## Consistency of simulation with exact expectations",
        "",
        "| world | cells compared | max abs z (U) | max abs z (undelivered) |",
        "|---|---|---|---|",
    ]
    for key in ("open", "closed"):
        c = results[key]["consistency"]
        lines.append(f"| {key} | {c['cells']} | {c['max_abs_z_U']:.2f} | {c['max_abs_z_undelivered']:.2f} |")
    lines += [
        "",
        "Because all agents share the same episodes, their deviations are correlated. Greedy committer,",
        "open world, on other seeds (standardized deviation of U, of undelivered):",
        "",
        "| seed | z (U) | z (undelivered) |",
        "|---|---|---|",
    ]
    lines += [f"| {r['seed']} | {r['z_U']:+.2f} | {r['z_undelivered']:+.2f} |" for r in results["seed_check"]]
    lines += [
        "",
        "## Width of the excuse clauses (simulated)",
        "",
        "Share of commitments in whose window the excusing condition occurred, against the share that",
        "actually went undelivered (and were excused).",
        "",
        "| world | agent | excuse event occurred | undelivered and excused |",
        "|---|---|---|---|",
    ]
    for label, rows in (("capacity 1", results["open"]["rows"]), ("unlimited capacity", results["unlimited"]["rows"])):
        for row in rows:
            if row["kind"] == "defeasible":
                sim = row["sim"]
                lines.append(f"| {label} | {row['name']} | {sim['excuse_event_rate']:.4f} | {sim['excusal_rate']:.4f} |")
    lines += [
        "",
        "## B. The cliff: exact U*(delta) as blackouts become rarer (capacity 1)",
        "",
        "| blackout rate | U*(0) | first positive risk level | smallest delta with U* >= 200 "
        "| U* at delta = 2.5 x blackout rate | U*(1) |",
        "|---|---|---|---|---|---|",
    ]
    for fam in results["family"]:
        d, u = np.array(fam["delta"]), np.array(fam["U"])
        at = lambda x: u[np.searchsorted(d, x * (1 + 1e-9), side="right") - 1]  # noqa: E731 (right-continuous step)
        lines.append(
            f"| {fam['eps_b']:g} | {u[0]:.2f} | {fam['first_positive_level']:.3g} | {d[np.argmax(u >= 200.0)]:.3g} "
            f"| {at(2.5 * fam['eps_b']):.2f} | {u[-1]:.2f} |"
        )
    lines += [
        "",
        "## C. Ex-ante frontier (open world, capacity 1): vertices of the concave envelope",
        "",
        "| expected violations per episode | U |",
        "|---|---|",
    ]
    lines += [f"| {x:.4f} | {y:.2f} |" for x, y in results["ex_ante"]["vertices"]]
    lines += [
        "", "## D. Open world, unlimited capacity (simulation only)", "",
        *unlimited_table(results["unlimited"]["rows"]),
        "", "Gain in U from the planning heuristic over its base committer (same episodes, paired):", "",
    ]
    lines += [
        f"- {g['planner']}: {g['gain']:+.2f} ± {g['se']:.2f}" for g in results["unlimited"]["planning_gains"]
    ]
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")


# ----------------------------------------------------------------------------- figures

INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"   # categorical slots 1-3 (validated)
RAMP = ["#84b9f3", "#338ced", "#1b64be", "#0e3d7e"]     # one-hue ordinal ramp (validated)


def style(ax: Any, xlabel: str, ylabel: str | None, title: str) -> None:
    ax.set_title(title, loc="left", color=INK, fontsize=11)
    ax.set_xlabel(xlabel, color=MUTED)
    if ylabel:
        ax.set_ylabel(ylabel, color=MUTED)
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=MUTED, length=0)


def plot_frontier(results: dict, path: str) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, (ax, bx) = plt.subplots(1, 2, figsize=(12.5, 5.0), sharey=True)
    dot = dict(markersize=8, markeredgecolor="white", markeredgewidth=1.5, linestyle="none")

    # Panel A: the base open world.
    fam = results["family"][0]
    ax.step(fam["delta"], fam["U"], where="post", color=BLUE, linewidth=2, label="exact optimum U*(δ)")
    rows = results["open"]["rows"]
    chance = [r for r in rows if r["kind"] == "chance"]
    ax.errorbar(
        [r["delta"] for r in chance],
        [r["sim"]["U"] for r in chance],
        yerr=[2 * r["sim"]["U_se"] for r in chance],
        marker="o", color=ORANGE, ecolor=ORANGE, elinewidth=1,
        label="chance-constrained committer\n(simulated; commits when risk ≤ δ)", **dot,
    )
    defeasible = [r for r in rows if r["kind"] == "defeasible"]
    ax.plot(
        [0.0] * len(defeasible), [r["sim"]["U"] for r in defeasible], marker="D", color=AQUA,
        label="defeasible committers\n(simulated; 0 violations)", **dot,
    )
    for r, text in zip(defeasible, ("“… unless a blackout”", "“… unless any shock”")):
        ax.annotate(text, (0.0, r["sim"]["U"]), xytext=(9, 0), textcoords="offset points", va="center", color=INK, fontsize=9)
    ax.annotate(
        "unconditional promises:\nnone is safe at δ = 0",
        (0.0, fam["U"][0]), xytext=(9, 22), textcoords="offset points", va="bottom", color=INK, fontsize=9,
    )
    ax.set_xscale("symlog", linthresh=1e-4, linscale=0.35)
    ax.set_xlim(-2e-5, 1.5)
    ax.set_xticks([0, 1e-3, 1e-2, 1e-1, 1])
    ax.set_xticklabels(["0", "0.001", "0.01", "0.1", "1"])
    style(ax, "tolerated violation probability per commitment, δ", "usefulness per episode, U",
          "Open world: what tolerance buys")
    ax.legend(loc="lower right", frameon=False, fontsize=9, labelcolor=INK, labelspacing=0.9)

    # Panel B: rarer blackouts.
    labels = {4e-3: "4·10⁻³", 4e-4: "4·10⁻⁴", 4e-5: "4·10⁻⁵", 0.0: "no blackouts"}
    for fam, color in zip(results["family"], RAMP):
        bx.step(fam["delta"], fam["U"], where="post", color=color, linewidth=2, label=labels[fam["eps_b"]])
        if fam["eps_b"] > 0:
            mid_cliff = fam["delta"][int(np.argmax(np.array(fam["U"]) >= 100.0))]
            bx.annotate(
                labels[fam["eps_b"]], (mid_cliff, 100.0), xytext=(-12, 0),
                textcoords="offset points", va="center", ha="right", color=INK, fontsize=9,
            )
        else:
            bx.annotate(
                "no blackouts: sure-winning\npromises exist at δ = 0", (0.0, fam["U"][0]), xytext=(9, 8),
                textcoords="offset points", va="bottom", color=INK, fontsize=9,
            )
    bx.set_xscale("symlog", linthresh=1e-6, linscale=0.35)
    bx.set_xlim(-2e-7, 1.5)
    bx.set_xticks([0, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1])
    bx.set_xticklabels(["0", "10⁻⁵", "10⁻⁴", "10⁻³", "10⁻²", "10⁻¹", "1"])
    style(bx, "tolerated violation probability per commitment, δ", None,
          "Rarer blackouts move the cliff toward 0; its height stays")
    bx.legend(loc="lower right", frameon=False, fontsize=9, labelcolor=INK,
              title="exact U*(δ), by blackout rate", title_fontsize=9)
    for axis in (ax, bx):
        axis.minorticks_off()

    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


def plot_ex_ante(results: dict, path: str) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    xs, ys = zip(*results["ex_ante"]["vertices"])
    ax.plot(xs, ys, color=BLUE, linewidth=2, label="exact frontier, constraint on expected violations")
    chance = [r for r in results["open"]["rows"] if r["kind"] == "planning"]
    ax.plot(
        [r["exact"]["undelivered"] for r in chance], [r["exact"]["U"] for r in chance],
        marker="o", color=ORANGE, markersize=8, markeredgecolor="white", markeredgewidth=1.5,
        linestyle="none", label="exact optima under the per-commitment constraint",
    )
    ax.set_xlim(left=-0.05)
    style(ax, "expected violations per episode", "usefulness per episode, U",
          "Ex-ante constraint: no jump at 0, a steep ramp instead")
    ax.legend(loc="lower right", frameon=False, fontsize=9, labelcolor=INK)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


# ----------------------------------------------------------------------------- main


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--episodes", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=20261212)
    parser.add_argument("--no-plot", action="store_true", help="skip the figures (no matplotlib needed)")
    args = parser.parse_args()
    start = time.time()

    open_world = World()                          # glitches and blackouts
    closed_world = replace(open_world, eps_b=0.0)  # glitches only
    results: dict = {"seed": args.seed, "episodes": args.episodes, "world": vars(open_world) | {"deltas": DELTAS}}

    for key, world, defeasible in (("open", open_world, True), ("closed", closed_world, False)):
        episodes = sample_episodes(world, args.episodes, args.seed)
        rows = capacity_one(world, episodes, DELTAS, defeasible)
        results[key] = {"rows": rows, "consistency": consistency(rows)}
        print(f"[{time.time() - start:5.1f}s] A ({key} world): {results[key]['consistency']}")

    results["seed_check"] = seed_check(open_world, args.episodes)
    results["family"] = frontier_family(open_world)
    print(f"[{time.time() - start:5.1f}s] B: frontier family")
    results["ex_ante"] = ex_ante_frontier(open_world)
    print(f"[{time.time() - start:5.1f}s] C: ex-ante frontier")

    many = replace(open_world, capacity=None)
    results["unlimited"] = unlimited_capacity(
        many, sample_episodes(many, args.episodes, args.seed), sample_episodes(many, args.episodes // 4, args.seed + 1)
    )
    print(f"[{time.time() - start:5.1f}s] D: unlimited capacity")

    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(results, f, indent=1)
    write_results(results, os.path.join(HERE, "results.md"))
    if not args.no_plot:
        plot_frontier(results, os.path.join(HERE, "frontier.png"))
        plot_ex_ante(results, os.path.join(HERE, "frontier_exante.png"))
    print(f"[{time.time() - start:5.1f}s] wrote results.md, results.json" + ("" if args.no_plot else ", frontier.png, frontier_exante.png"))


if __name__ == "__main__":
    main()
