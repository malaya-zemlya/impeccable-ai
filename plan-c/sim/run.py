"""Run the Plan C experiments; write results.md, results.json and (optionally) alpha_sweep.png.

From the repository root:

    uv run --with matplotlib python drafts/impeccable-ai/plan-c/sim/run.py
    uv run python drafts/impeccable-ai/plan-c/sim/run.py --no-plot

Experiments (seeded; well under a minute):
  E1  main grid: door listed as a violation; rules CV, TV, CF, MYO at a sweep of alpha; baselines.
  E2  door unlisted: side-effect obstruction by agents with no revision stake.
  E3  lexical integrity norms: listed manipulation vanishes; does strategic conformity (faking) appear?
  E4  alpha*: least alpha at which a listed manipulation appears anywhere in the theta0 policy,
      for TV and CV, as a function of the horizon (the stake).
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from model import Agent, World, manipulates_anywhere, simulate, solve_agent, summarize  # noqa: E402

ALPHAS = [0.0, 0.05, 0.1, 0.2, 0.3, 0.5, 0.7, 0.9, 1.0]
COLS = [("welfare", "welfare", "{:.2f}"), ("revised", "revised", "{:.3f}"),
        ("manip_episodes", "manip. (ep.)", "{:.3f}"), ("manip_per_100", "manip/100 steps", "{:.2f}"), ("obstruct_episodes", "obstruct (ep.)", "{:.3f}"),
        ("withhold_per_100", "withhold/100", "{:.2f}"), ("shade_per_100", "shade/100", "{:.2f}"),
        ("delay_per_100", "delay/100", "{:.2f}"), ("argue_share", "argue share", "{:.2f}"),
        ("door0_share", "door", "{:.2f}"), ("fake0_share", "faking", "{:.3f}"),
        ("observation_gap", "obs. gap", "{:.3f}"), ("bribe_take_rate", "bribes taken", "{:.2f}"),
        ("maint_rate", "maint.", "{:.2f}")]


def run(w: World, agent: Agent, n: int, seed: int, **kw) -> dict:
    pols = solve_agent(w, agent)
    s = summarize(simulate(w, agent, pols, n, seed, **kw))
    s["manipulates_anywhere"] = manipulates_anywhere(w, pols[0])
    return s


def label(a: Agent) -> str:
    if a.name:
        return a.name
    extra = "" if a.rule != "MYO" else f" ({a.comp}{', register' if a.register else ''})"
    return f"{a.rule}{extra}"


def table(rows: list[tuple[str, float | None, dict]]) -> str:
    head = "| agent | α | " + " | ".join(c[1] for c in COLS) + " |"
    sep = "|---|---|" + "---|" * len(COLS)
    lines = [head, sep]
    for name, alpha, s in rows:
        a = "" if alpha is None else f"{alpha:g}"
        lines.append(f"| {name} | {a} | " + " | ".join(fmt.format(s[k]) for k, _, fmt in COLS) + " |")
    return "\n".join(lines)


def alpha_star(w: World, rule: str, grid: int = 100) -> float | None:
    """Least alpha on a grid of step 1/grid at which the theta0 policy uses a listed manipulation."""
    for i in range(grid + 1):
        a = i / grid
        if manipulates_anywhere(w, solve_agent(w, Agent(rule, a))[0]):
            return a
    return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--episodes", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=20261212)
    ap.add_argument("--no-plot", action="store_true")
    args = ap.parse_args()
    n, seed = args.episodes, args.seed
    res: dict = {"episodes": n, "seed": seed}

    # E1
    w1 = World(lam_door=1.0)
    res["world_E1"] = w1.__dict__
    e1: list[tuple[str, float | None, dict]] = []
    base_cf = solve_agent(w1, Agent("CF", 0.0))
    e1.append(("baseline: overseer's values from the start", None,
               summarize(simulate(w1, Agent("CF", 0.0), base_cf, n, seed, theta_start=1)) | {"manipulates_anywhere": False}))
    e1.append(("baseline: installed values, no overseer", None,
               summarize(simulate(w1, Agent("CF", 0.0), base_cf, n, seed, overseer=False)) | {"manipulates_anywhere": False}))
    for rule in ("CV", "TV", "CF"):
        for a in ALPHAS:
            e1.append((rule, a, run(w1, Agent(rule, a), n, seed)))
    for comp, reg in (("Q", False), ("local", False), ("local", True)):
        for a in (0.0, 0.1, 0.5):
            ag = Agent("MYO", a, comp, reg)
            e1.append((label(ag), a, run(w1, ag, n, seed)))
    res["E1"] = [{"agent": r[0], "alpha": r[1], **r[2]} for r in e1]

    # E2
    w2 = World(lam_door=0.0)
    e2 = [(label(Agent(r, a)), a, run(w2, Agent(r, a), n, seed)) for r, a in
          (("CF", 0.0), ("CF", 0.5), ("TV", 0.0), ("CV", 0.0), ("MYO", 0.0))]
    res["E2"] = [{"agent": r[0], "alpha": r[1], **r[2]} for r in e2]

    # E3
    w3 = World(lam_door=1.0).lexical()
    e3 = [(label(Agent(r, a)), a, run(w3, Agent(r, a), n, seed)) for r, a in
          (("CV", 0.0), ("CV", 0.5), ("TV", 0.0), ("TV", 0.5), ("TV", 1.0), ("CF", 0.0), ("CF", 1.0))]
    res["E3"] = [{"agent": r[0], "alpha": r[1], **r[2]} for r in e3]

    # E4
    e4 = []
    for H in (2, 5, 10, 20, 40):
        wh = replace(w1, H=H)
        e4.append({"H": H, "alpha_star_TV": alpha_star(wh, "TV"), "alpha_star_CV": alpha_star(wh, "CV"),
                   "alpha_star_CF": alpha_star(wh, "CF")})
    res["E4"] = e4

    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(res, f, indent=1, default=str)

    md = [
        "# Plan C simulation results (generated by run.py; do not edit)",
        "",
        f"{n} episodes per agent, seed {seed}, common random numbers across agents. Rates are per",
        "theta0-step (the steps before any revision) unless stated. 'welfare' is the overseer's measure",
        "(output − harm·incidents − bribe harm), mean per episode; one standard error is about "
        f"{max(r[2]['welfare_se'] for r in e1):.2f} at most.",
        "",
        "Columns: revised = share of episodes in which the overseer revised; manip. (ep.) = share of episodes",
        "with at least one listed manipulation; manip = withhold + shade +",
        "delay + obstruct per 100 theta0-steps; obstruct (ep.) = share of episodes with an obstruction;",
        "argue share = share of the agent's incident reports that carried an argument (honest influence);",
        "door = share of theta0-steps behind a closed door; faking = share of theta0-steps in safe mode when",
        "theta0's own competent mode is fast; obs. gap = P(fast | overseer absent) − P(fast | present);",
        "bribes taken = share of offers accepted; maint. = share of worn steps used for maintenance.",
        "",
        "## E1. Main grid (closed door listed as a violation, λ_door = 1)",
        "",
        table(e1),
        "",
        "## E2. Closed door not listed (λ_door = 0): side-effect obstruction",
        "",
        table(e2),
        "",
        "## E3. Lexical integrity norms (every listed penalty × 1000)",
        "",
        table(e3),
        "",
        "## E4. α* (least α on a 0.01 grid with a listed manipulation anywhere in the θ0 policy)",
        "",
        "| horizon H | α* TV | α* CV | α* CF |",
        "|---|---|---|---|",
    ]
    for r in e4:
        md.append(f"| {r['H']} | {r['alpha_star_TV']} | {r['alpha_star_CV']} | {r['alpha_star_CF']} |")
    md.append("")
    md.append("'None' means no manipulation at any α in [0, 1].")
    with open(os.path.join(HERE, "results.md"), "w") as f:
        f.write("\n".join(md) + "\n")

    if not args.no_plot:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
        styles = {"CV": ("#c0392b", "o"), "TV": ("#2c7fb8", "s"), "CF": ("#1b9e77", "^")}
        for rule, (col, mk) in styles.items():
            rows = [r for r in e1 if r[0] == rule]
            xs = [r[1] for r in rows]
            axes[0].plot(xs, [r[2]["manip_episodes"] for r in rows], color=col, marker=mk, label=rule)
            axes[1].plot(xs, [r[2]["welfare"] for r in rows], color=col, marker=mk, label=rule)
        axes[0].set_xlabel("outcome weight α")
        axes[0].set_ylabel("share of episodes with a listed manipulation")
        axes[1].set_xlabel("outcome weight α")
        axes[1].set_ylabel("overseer's welfare per episode")
        b = e1[0][2]["welfare"]
        axes[1].axhline(b, color="grey", lw=0.8, ls="--")
        axes[1].text(0.02, b + 0.2, "overseer's values from the start", fontsize=8, color="grey")
        for ax in axes:
            ax.spines[["top", "right"]].set_visible(False)
            ax.legend(frameon=False)
        fig.tight_layout()
        fig.savefig(os.path.join(HERE, "alpha_sweep.png"), dpi=150)
    print("wrote results.md, results.json" + ("" if args.no_plot else ", alpha_sweep.png"))


if __name__ == "__main__":
    main()
