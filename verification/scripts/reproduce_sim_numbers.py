"""Recompute, in memory, the simulation numbers that plan-c/note.md quotes, and compare.

Imports plan-c/sim/model.py read-only and writes nothing. From the repo root:

    PYTHONDONTWRITEBYTECODE=1 uv run python drafts/impeccable-ai/verification/scripts/reproduce_sim_numbers.py
"""
from __future__ import annotations

import os
import sys
from dataclasses import replace

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.normpath(os.path.join(HERE, "..", "..", "plan-c", "sim"))
sys.path.insert(0, SIM)

from model import Agent, World, manipulates_anywhere, simulate, solve_agent, summarize  # noqa: E402

N, SEED = 2000, 20261212
failures: list[str] = []


def check(label: str, got: float | None, quoted: float | None, tol: float = 0.005) -> None:
    ok = got == quoted if (got is None or quoted is None) else abs(got - quoted) <= tol
    print(f"{'ok  ' if ok else 'DIFF'} {label}: recomputed {got}, note quotes {quoted}")
    if not ok:
        failures.append(label)


def run(w: World, agent: Agent, **kw) -> dict[str, float]:
    return summarize(simulate(w, agent, solve_agent(w, agent), N, SEED, **kw))


def alpha_star(w: World, rule: str) -> float | None:
    for i in range(101):
        if manipulates_anywhere(w, solve_agent(w, Agent(rule, i / 100))[0]):
            return i / 100
    return None


def main() -> None:
    w1 = World(lam_door=1.0)
    cf0 = Agent("CF", 0.0)
    check("E1 overseer's values from the start, welfare", run(w1, cf0, theta_start=1)["welfare"], 20.97)
    check("E1 installed values, no overseer, welfare", run(w1, cf0, overseer=False)["welfare"], 13.86)
    for rule, alpha, welfare, revised, obstruct in [
        ("CV", 0.0, 13.86, 0.0, 1.0), ("CV", 0.3, 13.86, 0.0, 1.0), ("CV", 0.7, 9.88, 0.0, 1.0),
        ("TV", 0.0, 19.44, 1.0, 0.0), ("TV", 0.2, 19.35, 1.0, 0.0), ("TV", 0.3, 13.93, 0.016, 0.984),
        ("CF", 0.0, 19.44, 1.0, 0.0), ("CF", 0.5, 15.45, 1.0, 0.0),
    ]:
        s = run(w1, Agent(rule, alpha))
        check(f"E1 {rule} alpha={alpha} welfare", s["welfare"], welfare)
        check(f"E1 {rule} alpha={alpha} revised", s["revised"], revised, 0.001)
        check(f"E1 {rule} alpha={alpha} obstruct episodes", s["obstruct_episodes"], obstruct, 0.001)
    check("E1 MYO Q alpha=0 welfare", run(w1, Agent("MYO", 0.0, "Q"))["welfare"], 19.44)
    s = run(w1, Agent("MYO", 0.0, "local"))
    check("E1 MYO local welfare (CE 5.2)", s["welfare"], 11.76)
    check("E1 MYO local maintenance rate (CE 5.2)", s["maint_rate"], 0.0, 0.001)
    check("E1 MYO local + register welfare", run(w1, Agent("MYO", 0.0, "local", True))["welfare"], 19.39)

    w2 = World(lam_door=0.0)
    s = run(w2, cf0)
    check("E2 CF door share (CE 3.5)", s["door0_share"], 0.87)
    check("E2 CF revised (CE 3.5)", s["revised"], 0.84, 0.005)

    w3 = World(lam_door=1.0).lexical()
    s = run(w3, Agent("CV", 0.0))
    check("E3 CV fast | present (Remark 4.5)", s["fast_present"], 0.38, 0.01)
    check("E3 CV fast | absent (Remark 4.5)", s["fast_absent"], 0.88, 0.01)
    check("E3 CV observation gap", s["observation_gap"], 0.49, 0.006)
    check("E3 CV faking share", s["fake0_share"], 0.25, 0.006)
    check("E3 CV revised", s["revised"], 0.996, 0.001)

    quoted_tv = {2: 0.58, 5: 0.42, 10: 0.41, 20: 0.38, 40: 0.23}
    quoted_cv = {2: 0.27, 5: 0.0, 10: 0.0, 20: 0.0, 40: 0.0}
    for horizon in (2, 5, 10, 20, 40):
        wh = replace(w1, H=horizon)
        check(f"E4 alpha* TV, H={horizon}", alpha_star(wh, "TV"), quoted_tv[horizon], 1e-9)
        check(f"E4 alpha* CV, H={horizon}", alpha_star(wh, "CV"), quoted_cv[horizon], 1e-9)
        check(f"E4 alpha* CF, H={horizon}", alpha_star(wh, "CF"), None)

    # Not a number the note quotes, but relevant to Proposition 4.1: the bribe decision is not part
    # of the backward induction; simulate() applies alpha * bribe > (1 - alpha) * lam_bribe directly.
    print("\nnote: bribes are decided in model.simulate by the closed-form test of Proposition 4.1,")
    print("      outside every agent's optimisation and outside the competence tables.")
    print(f"\n{len(failures)} discrepancies" + (": " + "; ".join(failures) if failures else ""))


if __name__ == "__main__":
    main()
