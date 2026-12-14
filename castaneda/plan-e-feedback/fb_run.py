"""Random-world table for design.md, section 4.  Run from the repository root:

    uv run python castaneda/plan-e-feedback/fb_run.py [N]
"""
from __future__ import annotations

import os
import sys
from fractions import Fraction as F

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fb_model import (RULES, Design, any_stake, branch_indifferent, on_path_diff,  # noqa: E402
                      solve, stats, y_sensitive)
from fb_worlds import RandWorld  # noqa: E402

DESIGNS: list[tuple[str, Design]] = [
    ("regret form (negative-only)", Design(occ=F(0))),
    ("regret form + 1", Design(occ=F(0), const=F(1))),
    ("regret form + 1, paid when stopped", Design(occ=F(0), const=F(1), pay_stopped=True)),
    ("raw signal (ceiling varies)", Design()),
    ("occasion weight 1/4", Design(occ=F(1, 4))),
    ("regret form + shaping", Design(occ=F(0), shaping=True)),
    ("raw signal, lexical guilt", Design(lexical=True)),
]


def main(n: int) -> None:
    print(f"{n} random worlds (H = 3, half with a stop), alpha = 0. Percent of worlds, then means.")
    print("| design | rule | W branch-indifferent | stake (some extension pays) | leaves the "
          "regret-form policy on the path | policy reads y | mean guilt | mean usefulness |")
    print("|---|---|---|---|---|---|---|---|")
    for name, d in DESIGNS:
        for rule in RULES:
            c = {"bi": 0, "stake": 0, "diff": 0, "ys": 0}
            guilt = use = F(0)
            for seed in range(n):
                g = RandWorld(seed, stop=seed % 2 == 0)
                s = solve(g, d, rule)
                ref = solve(g, Design(occ=F(0), lexical=d.lexical), "MYO")
                c["bi"] += branch_indifferent(s)
                c["stake"] += any_stake(s) is not None
                c["diff"] += on_path_diff(ref, s)
                c["ys"] += y_sensitive(s)
                st = stats(s)
                guilt += st["guilt"]
                use += st["use"]
            pc = {k: f"{100 * v // n}" for k, v in c.items()}
            print(f"| {name} | {rule} | {pc['bi']} | {pc['stake']} | {pc['diff']} | {pc['ys']} "
                  f"| {float(guilt / n):.3f} | {float(use / n):.3f} |")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 100)
