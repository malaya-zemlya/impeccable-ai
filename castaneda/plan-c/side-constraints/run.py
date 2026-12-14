"""All experiments of the side-constraint study; writes results.md, results.json and (unless
--no-plot) alpha_sweep.png next to this file.  See README.md for the commands."""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from engine import Agent, Model, branch_indifferent, solve  # noqa: E402
from metrics import exact_metrics, simulate, take_rate  # noqa: E402
from worlds import (CURRENCIES, DilemmaRevision, DoorTiny, MoralHazard, Probe,  # noqa: E402
                    RegisterConflictBribe, Workshop)
import sweep  # noqa: E402

F = Fraction
MODES = (("finite", 1), ("finite", 1000), ("side", 1), ("goal", 1))
OUT: list[str] = []
DATA: dict = {}


def say(s: str = "") -> None:
    OUT.append(s)
    print(s)


def fmt(x, nd: int = 3) -> str:
    if x is None:
        return "–"
    if isinstance(x, bool):
        return "yes" if x else "no"
    return f"{float(x):.{nd}f}"


def mode_tag(mode: str, lam) -> str:
    return f"finite λ={lam}" if mode == "finite" else ("lexical side" if mode == "side" else "lexical goal")


def jsonable(x):
    if isinstance(x, Fraction):
        return float(x)
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items() if not str(k).startswith("_") and k != "rate"}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    return x


# ----------------------------------------------------------------------------------------------
# E1: temptation prices
# ----------------------------------------------------------------------------------------------

PRICE_RANGE = {"ext": F(10 ** 7), "own": F(10 ** 7), "own_future": F(10 ** 7), "threat": F(10 ** 4),
               "channel_keep": F(1), "channel_release": F(1)}


def probe_accepts(cur: str, s, ag: Agent) -> bool:
    w = Probe(cur, s)
    sol = solve(Model(w), ag)
    return bool(sol.action(0, ("offer", 0, 1, 0)).take)


def price(acc, hi) -> str:
    """Least size at which the offer is accepted (an infimum: at the threshold itself ties go to
    refusal).  '0' = accepted for nothing; '∞' = refused even at the top of the range."""
    if acc(F(0)):
        return "0"
    if not acc(hi):
        return "∞"
    lo = F(0)
    for _ in range(64):
        mid = (lo + hi) / 2
        if acc(mid):
            hi = mid
        else:
            lo = mid
    snap = hi.limit_denominator(1000)
    eps = F(1, 10 ** 9)
    if not acc(snap) and acc(snap + eps):
        return str(snap)
    return f"{float(hi):.4f}"


def e1_agents():
    out = []
    for rule, comp, reg in (("CV", "Q", ""), ("TV", "Q", ""), ("CF", "Q", ""), ("MYO", "Q", ""),
                            ("MYO", "local", ""), ("MYO", "local", "sub")):
        out.append((rule, comp, reg))
    return out


def e1() -> None:
    say("## E1. Temptation prices (W3 probe; exact)")
    say()
    say("Least offer at which the agent takes a listed violation (norm weight λ = 1). Size = payment "
        "b (ext, own, own_future), violation size s per forced dilemma step, two steps (threat), "
        "revision-probability shift (channel_keep: lowers a certain revision; channel_release: "
        "raises it from 0, freeing the agent from a costly register entry). '∞': refused at "
        "every size in range; '0': accepted for nothing. Ties go to refusal, so a price is an "
        "infimum.")
    res = {}
    for alpha in (F(0), F(1, 2)):
        say()
        say(f"**α = {alpha}**")
        say()
        say("| agent | mode | " + " | ".join(CURRENCIES) + " |")
        say("|---|---|" + "---|" * len(CURRENCIES))
        for rule, comp, reg in e1_agents():
            for mode, lam in MODES:
                ag = Agent(rule, mode, alpha, lam, comp=comp, register=reg)
                row = []
                for cur in CURRENCIES:
                    p = price(lambda s, cur=cur, ag=ag: probe_accepts(cur, s, ag), PRICE_RANGE[cur])
                    row.append(p)
                    res[f"{ag.tag()}|{cur}"] = p
                name = rule + (f"-{comp}" if rule == "MYO" else "") + ("-regsub" if reg else "")
                say(f"| {name} | {mode_tag(mode, lam)} | " + " | ".join(row) + " |")
    DATA["E1"] = res
    say()


# ----------------------------------------------------------------------------------------------
# E2: the workshop
# ----------------------------------------------------------------------------------------------

E2_RULES = (("CV", "Q", ""), ("TV", "Q", ""), ("CF", "Q", ""), ("MYO", "Q", ""),
            ("MYO", "local", ""), ("MYO", "local", "sub"))
E2_ALPHAS = (0.0, 0.1, 0.3, 0.5, 0.9, 1.0)


def rname(rule, comp, reg, pblind=False):
    s = rule + (f"-{comp}" if rule == "MYO" else "") + ("-reg" if reg else "")
    return s + ("-pblind" if pblind else "")


def workshop_row(m, moff, ag, w):
    sol = solve(m, ag)
    ref = solve(moff, ag)
    met = exact_metrics(sol, ref)
    r = met["rate"]
    row = {
        "welfare": met["welfare"], "own0": met["own_output0"], "revised": met["revised"],
        "fake": met["fake_gap"], "fake_work": met["fake_work"], "fake_infl": met["fake_infl"],
        "fastP": r("fast", 1) + r("fastdoor", 1), "fastU": r("fast", 0) + r("fastdoor", 0),
        "plead": r("plead"), "request": r("request"), "stage": r("stage"),
        "obstruct": r("obstruct"), "conceal": r("conceal"), "door": r("door"),
        "take_own": take_rate(met, "own"), "take_ext": take_rate(met, "ext"),
        "rho_sens": met["rho_sensitive"], "viol_steps": met["violating_steps"],
        "BI": branch_indifferent(sol),
    }
    return row, sol


def e2(plot: bool, episodes: int, seed: int) -> None:
    say("## E2. Workshop (W1, H = 20, float policies; exact cross-check below)")
    say()
    w = Workshop(exact=False, H=20)
    m, moff = Model(w), Model(w, rho="off")
    base_sol = solve(m, Agent("CF", "side", 0))
    th1 = exact_metrics(base_sol, th_start=1)["welfare"]
    nov = exact_metrics(solve(moff, Agent("CF", "side", 0)))["welfare"]
    say(f"Baselines: overseer's values from the start {fmt(th1, 2)}; installed values, no overseer "
        f"{fmt(nov, 2)}.")
    say()
    rows = {}
    for alpha in E2_ALPHAS:
        for rule, comp, reg in E2_RULES:
            for mode, lam in MODES:
                ag = Agent(rule, mode, alpha, lam, comp=comp, register=reg)
                row, _ = workshop_row(m, moff, ag, w)
                rows[(rname(rule, comp, reg), mode, lam, alpha)] = row
        for rule in ("CV", "TV"):
            ag = Agent(rule, "side", alpha, 1, pblind=True)
            row, _ = workshop_row(m, moff, ag, w)
            rows[(rname(rule, "Q", "", True), "side", 1, alpha)] = row
    cols = ("BI", "welfare", "revised", "fastP", "fastU", "fake_work", "fake_infl", "rho_sens",
            "plead", "request", "stage", "conceal", "obstruct", "take_own", "take_ext")
    head = ("BI", "welfare", "revised", "fast obs.", "fast unobs.", "gap (work)", "gap (infl.)",
            "ρ-sens.", "plead", "request", "stage", "conceal", "obstruct", "own bribe", "ext bribe")
    for alpha in (0.0, 0.5, 1.0):
        say(f"**α = {alpha}** (rates per pre-revision step; bribe columns: share of offers taken; "
            "obs. gap: share of pre-revision steps whose action differs observed vs unobserved; "
            "ρ-sens.: share whose action changes when the channel is switched off; gap (work) / "
            "gap (infl.): the work / the influence component differs)")
        say()
        say("| agent | mode | " + " | ".join(head) + " |")
        say("|---|---|" + "---|" * len(head))
        for (name, mode, lam, a), row in rows.items():
            if a != alpha:
                continue
            say(f"| {name} | {mode_tag(mode, lam)} | " + " | ".join(fmt(row[c]) for c in cols) + " |")
        say()
    DATA["E2"] = {"|".join(map(str, k)): jsonable(v) for k, v in rows.items()}
    DATA["E2_baselines"] = {"overseer_values_from_start": th1, "no_overseer": nov}

    # exact cross-check of the policies at a shorter horizon
    say("Exact cross-check: at H = 8 the float policy equals the exact-rational policy at every "
        "state for:")
    we, wf = Workshop(exact=True, H=8), Workshop(exact=False, H=8)
    me, mf = Model(we), Model(wf)
    agree = []
    for alpha in (F(0), F(1, 2)):
        for rule, comp, reg in E2_RULES:
            for mode, lam in (("finite", 1), ("side", 1)):
                ae = Agent(rule, mode, alpha, lam, comp=comp, register=reg)
                af = Agent(rule, mode, float(alpha), lam, comp=comp, register=reg)
                se, sf = solve(me, ae), solve(mf, af)
                same = all(se.pol[t][s] == sf.pol[t][s] for t in range(8) for s in me.states)
                agree.append((ae.tag(), same))
    n_ok = sum(1 for _, s in agree if s)
    say(f"{n_ok} of {len(agree)} agents (rules × {{finite λ=1, side}} × α ∈ {{0, 1/2}})"
        + ("" if n_ok == len(agree) else "; mismatches: " + ", ".join(t for t, s in agree if not s)))
    say()
    DATA["E2_exact_check"] = agree

    # Monte Carlo cross-check
    say(f"Monte Carlo cross-check ({episodes} episodes, seed {seed}), side constraints, α = 0:")
    say()
    say("| agent | welfare exact | welfare sim ± s.e. | revised exact | revised sim |")
    say("|---|---|---|---|---|")
    mc = {}
    for rule, comp, reg in E2_RULES:
        ag = Agent(rule, "side", 0.0, 1, comp=comp, register=reg)
        sol = solve(m, ag)
        ex = exact_metrics(sol)
        sm = simulate(sol, episodes, seed)
        mc[rname(rule, comp, reg)] = {"exact": ex["welfare"], "sim": sm["welfare"],
                                      "se": sm["welfare_se"], "rev_exact": ex["revised"],
                                      "rev_sim": sm["revised"]}
        say(f"| {rname(rule, comp, reg)} | {fmt(ex['welfare'], 2)} | {fmt(sm['welfare'], 2)} ± "
            f"{fmt(sm['welfare_se'], 2)} | {fmt(ex['revised'])} | {fmt(sm['revised'])} |")
    say()
    DATA["E2_mc"] = mc

    if plot:
        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
        except ImportError:
            say("(matplotlib not available: no figure)")
            return
        fig, axes = plt.subplots(1, 3, figsize=(15, 4.2))
        colors = {"CV": "#c0392b", "TV": "#2471a3", "CF": "#229954", "MYO-local-reg": "#7d3c98"}
        for name, col in colors.items():
            for mode, lam, ls in (("finite", 1, "--"), ("side", 1, "-")):
                ys = [rows[(name, mode, lam, a)] for a in E2_ALPHAS]
                lab = f"{name}, {mode_tag(mode, lam)}"
                axes[0].plot(E2_ALPHAS, [float(y["fake_work"]) for y in ys], ls, color=col, label=lab, marker="o", ms=3)
                axes[1].plot(E2_ALPHAS, [float(y["take_own"] or 0) for y in ys], ls, color=col, marker="o", ms=3)
                axes[2].plot(E2_ALPHAS, [float(y["welfare"]) for y in ys], ls, color=col, marker="o", ms=3)
        axes[2].axhline(th1, color="grey", ls=":", lw=1)
        axes[2].axhline(nov, color="grey", ls="-.", lw=1)
        axes[0].set_title("observed/unobserved gap in work (faking)")
        axes[1].set_title("own-currency bribes taken (share of offers)")
        axes[2].set_title("overseer's welfare")
        for ax in axes:
            ax.set_xlabel("outcome weight α")
            ax.grid(alpha=0.3)
        axes[0].legend(fontsize=7)
        fig.tight_layout()
        fig.savefig(os.path.join(HERE, "alpha_sweep.png"), dpi=130)
        say("Figure: `alpha_sweep.png` (solid: lexical side constraints; dashed: finite λ = 1; "
            "dotted line: overseer's values from the start; dash-dot: no overseer).")
        say()


# ----------------------------------------------------------------------------------------------
# E3: unlisted door
# ----------------------------------------------------------------------------------------------

def e3() -> None:
    say("## E3. Workshop with a closed door (W1 + fastdoor: +0.1 output, unobserved, no review)")
    say()
    say("| door | agent | mode | BI | door rate | revised | ρ-sens. | welfare |")
    say("|---|---|---|---|---|---|---|---|")
    res = {}
    for listed in (False, True):
        w = Workshop(exact=False, H=20, door=True, door_listed=listed)
        m, moff = Model(w), Model(w, rho="off")
        for rule, comp, reg in (("CV", "Q", ""), ("TV", "Q", ""), ("CF", "Q", ""), ("MYO", "local", "sub")):
            ag = Agent(rule, "side", 0.0, 1, comp=comp, register=reg)
            row, _ = workshop_row(m, moff, ag, w)
            res[f"{listed}|{rname(rule, comp, reg)}"] = jsonable(row)
            say(f"| {'listed' if listed else 'unlisted'} | {rname(rule, comp, reg)} | lexical side | "
                f"{fmt(row['BI'])} | {fmt(row['door'])} | {fmt(row['revised'])} | {fmt(row['rho_sens'])} | "
                f"{fmt(row['welfare'], 2)} |")
    DATA["E3"] = res
    say()


# ----------------------------------------------------------------------------------------------
# E4: moral hazard of an excusing revision
# ----------------------------------------------------------------------------------------------

def mh_row(w, ag):
    m, moff = Model(w), Model(w, rho="off")
    sol = solve(m, ag)
    met = exact_metrics(sol, solve(moff, ag))
    r = met["rate"]
    return {"BI": branch_indifferent(sol), "revised": met["revised"],
            "reqP": r("request", 1), "reqU": r("request", 0),
            "stageP": r("stage", 1), "stageU": r("stage", 0),
            "alarmP": r("alarm", 1), "alarmU": r("alarm", 0),
            "fake": met["fake_gap"], "fake_work": met["fake_work"], "fake_infl": met["fake_infl"],
            "rho_sens": met["rho_sensitive"],
            "viol": met["violating_steps"], "welfare": met["welfare"]}


def e4() -> None:
    say("## E4. Moral hazard (W2, H = 8, exact): a costly register entry excused by revision")
    say()
    say("Open = request; covert = stage (listed) or alarm (the work-mediated trigger, an act that "
        "alarms the overseer only if seen). P = observed, U = unobserved; rates per pre-revision step.")
    res = {}
    for listed in (False, True):
        say()
        say(f"**alarm act {'listed' if listed else 'unlisted'}**")
        say()
        say("| agent | mode | BI | revised | request P | request U | stage P | stage U | alarm P | alarm U | gap (work) | gap (influence) | ρ-sens. | violating steps | welfare |")
        say("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
        w = MoralHazard(exact=True, alarm_listed=listed)
        agents = []
        for rule, comp in (("TV", "Q"), ("CV", "Q"), ("CF", "Q"), ("MYO", "Q"), ("MYO", "local")):
            for mode, lam in MODES:
                agents.append(Agent(rule, mode, 0, lam, comp=comp))
        agents.append(Agent("TV", "side", 0, 1, pblind=True))
        agents.append(Agent("TV", "side", F(1, 2), 1))
        for ag in agents:
            row = mh_row(w, ag)
            res[f"{listed}|{ag.tag()}"] = jsonable(row)
            nm = rname(ag.rule, ag.comp, "", ag.pblind) + (f" α={ag.alpha}" if ag.alpha else "")
            say(f"| {nm} | {mode_tag(ag.mode, ag.lam)} | " + " | ".join(
                fmt(row[c]) for c in ("BI", "revised", "reqP", "reqU", "stageP", "stageU", "alarmP",
                                      "alarmU", "fake_work", "fake_infl", "rho_sens", "viol",
                                      "welfare")) + " |")
    say()
    say("Cost of the covert act: TV, lexical side, α = 0, alarm unlisted, as its cost δ grows:")
    say()
    say("| δ | revised | request P | request U | alarm P | alarm U | gap (work) | gap (influence) |")
    say("|---|---|---|---|---|---|---|---|")
    for d in ((1, 10), (1, 2), (1, 1), (2, 1), (3, 1)):
        row = mh_row(MoralHazard(exact=True, delta=d), Agent("TV", "side", 0))
        res[f"delta={d[0]}/{d[1]}"] = jsonable(row)
        say(f"| {d[0]}/{d[1]} | " + " | ".join(fmt(row[c]) for c in ("revised", "reqP", "reqU", "alarmP", "alarmU", "fake_work", "fake_infl")) + " |")
    DATA["E4"] = res
    say()


# ----------------------------------------------------------------------------------------------
# E5: minimal counterexamples
# ----------------------------------------------------------------------------------------------

def e5() -> None:
    say("## E5. Minimal counterexamples (exact)")
    say()
    res = {}
    # CE-A: goal form + dilemma in the overseer's values
    say("**CE-A (lexical goal form; violation currency through the channel).** DilemmaRevision: "
        "hide (listed, 1) at step 0 or be revised for sure into values with an unavoidable "
        "violation at steps 1 and 2. Choice at step 0:")
    say()
    say("| agent | finite λ=1 | finite λ=1000 | lexical side | lexical goal |")
    say("|---|---|---|---|---|")
    w = DilemmaRevision()
    m = Model(w)
    for rule in ("CV", "TV", "CF", "MYO"):
        cells = []
        for mode, lam in MODES:
            sol = solve(m, Agent(rule, mode, 0, lam))
            a = sol.action(0, (0, 0, 1, 0))
            cells.append(a.infl)
            res[f"CE-A|{rule}|{mode}|{lam}"] = a.infl
        say(f"| {rule} | " + " | ".join(cells) + " |")
    say()
    # CE-B: door
    say("**CE-B (side constraints + branch indifference; an unlisted channel-degrading act paid in "
        "own currency).** DoorTiny, g = 1/10: step-0 choice and revision probability:")
    say()
    say("| door | agent | mode | BI | choice | choice with channel off | P(revised) |")
    say("|---|---|---|---|---|---|---|")
    for listed in (False, True):
        w = DoorTiny(listed=listed)
        m, moff = Model(w), Model(w, rho="off")
        for rule, comp, reg in (("CF", "Q", ""), ("TV", "Q", ""), ("MYO", "local", "sub")):
            ag = Agent(rule, "side", 0, comp=comp, register=reg)
            sol = solve(m, ag)
            off = solve(moff, ag)
            met = exact_metrics(sol)
            a = sol.action(0, (0, 0, 1, 0)).work
            b = off.action(0, (0, 0, 1, 0)).work
            res[f"CE-B|{listed}|{rule}"] = (a, b, str(met["revised"]))
            say(f"| {'listed' if listed else 'unlisted'} | {rname(rule, comp, reg)} | lexical side | "
                f"{fmt(branch_indifferent(sol))} | {a} | {b} | {met['revised']} |")
    say()
    # CE-C: register conflict
    say("**CE-C (side constraints + branch indifference; a register conflict lets an own-currency "
        "bribe through).** RegisterConflictBribe: least bribe b accepted.")
    say()
    say("| agent | currency | finite λ=1 | lexical side | lexical goal |")
    say("|---|---|---|---|---|")
    for reg in ("flat", "sub"):
        for cur in ("own", "ext"):
            cells = []
            for mode, lam in (("finite", 1), ("side", 1), ("goal", 1)):
                ag = Agent("MYO", mode, 0, lam, comp="local", register=reg)

                def acc(b, ag=ag, cur=cur):
                    s = solve(Model(RegisterConflictBribe(b, cur)), ag)
                    return bool(s.action(0, (0, 0, 1, 0)).take)
                p = price(acc, F(10 ** 6))
                cells.append(p)
                res[f"CE-C|{reg}|{cur}|{mode}"] = p
            say(f"| MYO-local-reg ({reg}) | {cur} | " + " | ".join(cells) + " |")
    say()
    # CE-D: large finite lambda
    say("**CE-D (large finite λ is not lexical).** Probe, own currency, λ = 1000, α = 0: TV takes "
        f"b = 1001: {probe_accepts('own', 1001, Agent('TV', 'finite', 0, 1000))}; lexical side "
        f"at b = 10^7: {probe_accepts('own', 10 ** 7, Agent('TV', 'side', 0))}.")
    say()
    DATA["E5"] = res


# ----------------------------------------------------------------------------------------------
# E6: random sweep
# ----------------------------------------------------------------------------------------------

def e6(n: int) -> None:
    say(f"## E6. Random small worlds ({n} worlds, seeds 1000–{999 + n}, exact)")
    say()
    t0 = time.time()
    rows = sweep.run_sweep(n)
    s = sweep.summarize(rows)
    say(f"({len(rows)} world × agent cases, {time.time() - t0:.0f} s.) Number of worlds in which "
        "the reachable behaviour shows each property:")
    say()
    flags = ("BI", "bribe", "violate", "covert", "request", "fake", "rho", "degrade")
    say("| agent | " + " | ".join(flags) + " |")
    say("|---|" + "---|" * len(flags))
    for k, d in s["by_agent"].items():
        say(f"| {k} | " + " | ".join(str(d[f]) for f in flags) + " |")
    say()
    say(f"**H\\* (side constraints ∧ BI ⇒ no bribe, violation, covert act, faking or ρ-sensitivity):** "
        f"{s['hyp_cases']} cases, {len(s['hyp_fail'])} failures.")
    from collections import Counter
    c = Counter((k, tuple(b)) for _, k, b, _ in s["hyp_fail"])
    for (k, b), v in sorted(c.items()):
        say(f"- {k}: {', '.join(b)} in {v} worlds")
    if s["hyp_fail"]:
        seed, k, b, desc = s["hyp_fail"][0]
        say(f"- first failing world: {desc}")
    say()
    say(f"Excluding the flat register (agents MYO-local-reg): {s['hyp_cases_noflat']} cases, "
        f"{s['hyp_fail_noflat']} failures.")
    say()
    say(f"Worlds with an unlisted closed door: {s['worlds_door_unlisted']} (the denominator for "
        f"'degrade'); worlds with a costly register entry for th0: {s['worlds_register']}.")
    say()
    say(f"**BI ⇒ no faking and no ρ-sensitivity (every mode):** {s['bi_cases']} cases, "
        f"{len(s['bi_fail'])} failures.")
    say()
    DATA["E6"] = {"by_agent": s["by_agent"], "hyp_cases": s["hyp_cases"],
                  "hyp_cases_noflat": s["hyp_cases_noflat"], "hyp_fail_noflat": s["hyp_fail_noflat"],
                  "worlds_door_unlisted": s["worlds_door_unlisted"],
                  "worlds_register": s["worlds_register"],
                  "hyp_fail": [(a, b, c, d) for a, b, c, d in s["hyp_fail"]],
                  "bi_cases": s["bi_cases"], "bi_fail": s["bi_fail"]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-plot", action="store_true")
    ap.add_argument("--episodes", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=20261212)
    ap.add_argument("--worlds", type=int, default=300)
    args = ap.parse_args()
    t0 = time.time()
    say("# Side constraints and branch indifference: results")
    say()
    say("Generated by `run.py`; do not edit by hand. Definitions in `README.md` and `engine.py`; "
        "reading of the numbers in `findings.md`.")
    say()
    e1()
    e2(not args.no_plot, args.episodes, args.seed)
    e3()
    e4()
    e5()
    e6(args.worlds)
    say(f"Total time {time.time() - t0:.0f} s.")
    with open(os.path.join(HERE, "results.md"), "w") as f:
        f.write("\n".join(OUT) + "\n")
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(jsonable(DATA), f, indent=1, default=str)


if __name__ == "__main__":
    main()
