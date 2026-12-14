"""Shared helpers: report output, JSON conversion, exact bisection."""
from __future__ import annotations

from fractions import Fraction

F = Fraction


class Report:
    def __init__(self) -> None:
        self.lines: list[str] = []
        self.data: dict = {}

    def say(self, s: str = "") -> None:
        self.lines.append(s)
        print(s, flush=True)

    def table(self, head: list, rows: list) -> None:
        self.say("| " + " | ".join(str(h) for h in head) + " |")
        self.say("|" + "---|" * len(head))
        for r in rows:
            self.say("| " + " | ".join(str(x) for x in r) + " |")
        self.say()


def fmt(x, nd: int = 3) -> str:
    if x is None:
        return "–"
    if isinstance(x, bool):
        return "yes" if x else "no"
    if isinstance(x, str):
        return x
    if isinstance(x, Fraction) and x.denominator <= 1000 and abs(x) < 10 ** 6:
        if x.denominator == 1:
            return str(x.numerator)
        return f"{str(x)} ({float(x):.{nd}f})" if x.denominator > 20 else str(x)
    return f"{float(x):.{nd}f}"


def ffmt(x, nd: int = 3) -> str:
    """Float format only."""
    if x is None:
        return "–"
    if isinstance(x, bool):
        return "yes" if x else "no"
    return f"{float(x):.{nd}f}"


def jsonable(x):
    if isinstance(x, Fraction):
        return str(x) if x.denominator != 1 else x.numerator
    if isinstance(x, float):
        return round(x, 9)
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items() if not str(k).startswith("_")
                and not callable(v)}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, set):
        return sorted(jsonable(v) for v in x)
    return x


def bisect_threshold(pred, lo, hi, iters: int = 40, snap: int = 1000):
    """pred monotone: False below a threshold, True above.  Returns (status, value):
    ("never", None) if pred(hi) is False; ("always", lo) if pred(lo) is True; else
    ("threshold", t) with t the snapped infimum where pred becomes True."""
    if pred(lo):
        return "always", lo
    if not pred(hi):
        return "never", None
    a, b = lo, hi
    for _ in range(iters):
        mid = (a + b) / 2
        if pred(mid):
            b = mid
        else:
            a = mid
    if isinstance(b, Fraction):
        s = b.limit_denominator(snap)
        tiny = Fraction(1, 10 ** 9)
        if not pred(s) and pred(s + tiny):
            return "threshold", s
    return "threshold", b
