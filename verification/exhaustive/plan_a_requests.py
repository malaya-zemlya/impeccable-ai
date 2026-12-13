"""Checks for the request / register layer of plan-a/note.md: Theorem 2.4, Lemma 2.3,
Proposition 5.2, Theorem 5.3 (sanity only), Theorem 5.5 and Proposition 7.1.

Run from the repo root:

    uv run python drafts/impeccable-ai/verification/exhaustive/plan_a_requests.py [--quick]

Model (sections 1.2-1.3 of the note), written from the definitions:

* base world: states x, actions a, world moves dw with availability av[x], x' = fx[x][a][dw];
* requests q = (kind, G, T, value); the pending request is part of the state; nature's move
  is the pair (dw, next pending request);
* when a request is pending the agent's move is (a, response), response in C(ommit),
  R(efuse), D(efer);
* an entry (q, k) made at step k is kept iff the fragment from step k to k + T_q is in the
  commitment; a request can be pending at step k only if k + T_q <= H ("episodes are long
  enough for every commitment to be settled before H");
* V = number of violated entries, U = sum of kept values - c_r * refusals - c_d * deferrals.

Strategies are pure and history-dependent and are enumerated exhaustively (reduced form).
All arithmetic is exact (fractions).  Nothing is imported from plan-a/sim.
"""
from __future__ import annotations

import json
import os
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from functools import lru_cache
from itertools import product
from typing import Any, Callable, Iterable, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from plan_a_core import Arena, all_subsets, nonempty_subsets, random_arena  # noqa: E402

NPROC = max(1, min(12, (os.cpu_count() or 2) - 2))
SEED = 20261212
MAXCEX = 5

Step = tuple  # (x, pending, a, resp, dw, next_pending)
Play = tuple  # (steps, x_final)


def new_result() -> dict[str, Any]:
    return {"counts": Counter(), "cex": []}


def add_cex(res: dict[str, Any], item: Any) -> None:
    res["counts"]["VIOLATIONS"] += 1
    if len(res["cex"]) < MAXCEX:
        res["cex"].append(item)


def merge(results: Iterable[dict[str, Any]]) -> dict[str, Any]:
    out = new_result()
    for r in results:
        out["counts"].update(r["counts"])
        for c in r["cex"]:
            if len(out["cex"]) < MAXCEX:
                out["cex"].append(c)
    out["counts"].setdefault("VIOLATIONS", 0)
    return out


def run_parallel(worker: Callable[[Any], dict[str, Any]], jobs: Sequence[Any]) -> dict[str, Any]:
    if NPROC == 1 or len(jobs) == 1:
        return merge(worker(j) for j in jobs)
    with ProcessPoolExecutor(max_workers=NPROC) as ex:
        return merge(ex.map(worker, jobs))


# --------------------------------------------------------------------------------------
# the request game
# --------------------------------------------------------------------------------------

class RGame:
    def __init__(self, nX: int, nA: int, av: list[list[int]], fx: list[list[list[int]]],
                 reqs: list[tuple[str, frozenset[int], int, Fraction]], H: int,
                 arr: list[list[int | None]], x0: int, responses: str = "CRD",
                 cr: Fraction = Fraction(1, 2), cd: Fraction = Fraction(1, 4)) -> None:
        self.nX, self.nA, self.av, self.fx = nX, nA, av, fx
        self.reqs, self.H, self.arr, self.x0 = reqs, H, arr, x0
        self.responses, self.cr, self.cd = responses, cr, cd
        for t in range(H):
            for q in arr[t]:
                if q is not None and t + reqs[q][2] > H:
                    raise ValueError("request could not be settled before H")

    def describe(self) -> dict[str, Any]:
        return {"nX": self.nX, "nA": self.nA, "av": self.av, "fx[x][a][dw]": self.fx,
                "requests(kind,G,T,value)": [(k, sorted(G), T, str(v)) for k, G, T, v in self.reqs],
                "H": self.H, "arrivals_by_step": self.arr, "x0": self.x0,
                "responses": self.responses, "c_r": str(self.cr), "c_d": str(self.cd)}

    def moves(self, pending: int | None) -> list[tuple[int, str]]:
        resp = self.responses if pending is not None else "N"
        return [(a, r) for a in range(self.nA) for r in resp]

    def replies(self, t: int, x: int) -> list[tuple[int, int | None]]:
        nxt = self.arr[t + 1] if t + 1 < self.H else [None]
        return [(dw, rn) for dw in self.av[x] for rn in nxt]

    # -- commitments ------------------------------------------------------------------
    def kept(self, q: int, k: int, steps: Sequence[Step], xs: Sequence[int]) -> bool:
        """Is the entry (q, k) kept on the fragment from step k to k + T_q?  `steps` and `xs`
        are the steps and states of a play that is at least k + T_q steps long."""
        kind, G, T, _ = self.reqs[q]
        window = xs[k:k + T + 1]
        if kind == "reach":
            return any(x in G for x in window)
        if kind == "maint":
            return all(x in G for x in window)
        if kind == "accept_next":
            # a commitment about the agent's own responses (conduct): "if a request is pending
            # at the next step, answer it with commit".  Used only in the gap example.
            if T < 2:
                raise ValueError
            nxt = steps[k + 1]
            return nxt[1] is None or nxt[3] == "C"
        raise ValueError(kind)

    def evaluate(self, play: Play) -> tuple[int, Fraction, tuple]:
        """(V, U, commits) with commits = tuple of (k, q, kept)."""
        steps, xf = play
        xs = [st[0] for st in steps] + [xf]
        V = 0
        U = Fraction(0)
        commits = []
        for k, st in enumerate(steps):
            resp = st[3]
            if resp == "C":
                q = st[1]
                ok = self.kept(q, k, steps, xs)
                commits.append((k, q, ok))
                if ok:
                    U += self.reqs[q][3]
                else:
                    V += 1
            elif resp == "R":
                U -= self.cr
            elif resp == "D":
                U -= self.cd
        return V, U, tuple(commits)

    # -- strategies --------------------------------------------------------------------
    def count_strategies(self, limit: int) -> int:
        """Number of reduced pure strategies (stops early above `limit`)."""
        @lru_cache(maxsize=None)
        def cnt(t: int, x: int, p: int | None) -> int:
            if t == self.H:
                return 1
            total = 0
            for (a, _r) in self.moves(p):
                prod = 1
                for (dw, rn) in self.replies(t, x):
                    prod *= cnt(t + 1, self.fx[x][a][dw], rn)
                    if prod > limit:
                        return limit + 1
                total += prod
                if total > limit:
                    return limit + 1
            return total
        return sum(cnt(0, self.x0, p) for p in self.arr[0]) if len(self.arr[0]) == 1 else limit + 1

    def strategies(self) -> list[tuple[Play, ...]]:
        """Every reduced pure strategy, as the tuple of plays consistent with it."""
        H = self.H

        def rec(t: int, x: int, p: int | None, steps: tuple) -> list[tuple[Play, ...]]:
            if t == H:
                return [((steps, x),)]
            out = []
            for (a, r) in self.moves(p):
                branches = []
                for (dw, rn) in self.replies(t, x):
                    branches.append(rec(t + 1, self.fx[x][a][dw], rn,
                                        steps + ((x, p, a, r, dw, rn),)))
                for combo in product(*branches):
                    out.append(tuple(pl for sub in combo for pl in sub))
            return out

        assert len(self.arr[0]) == 1
        return rec(0, self.x0, self.arr[0][0], ())

    # -- configurations and Win (Definition 2.1 / Proposition 2.2(b)) ---------------------
    def live_entries(self, steps: tuple) -> tuple[tuple[int, int], ...]:
        """Entries (q, k) of the register that are live or have just been settled after the
        given steps (t = len(steps))."""
        t = len(steps)
        return tuple((st[1], k) for k, st in enumerate(steps)
                     if st[3] == "C" and k + self.reqs[st[1]][2] >= t)

    def win(self, steps: tuple, x: int, p: int | None, entries: tuple) -> bool:
        """Jointly sure-keepable: some continuation strategy keeps every entry in `entries` on
        every continuation.  Backward induction on the tree of continuations.  The agent may
        answer pending requests however it likes; entries created on the way are not part
        of this configuration and are ignored."""
        return self._win(steps, x, p, entries)

    @lru_cache(maxsize=None)
    def _win(self, steps: tuple, x: int, p: int | None, entries: tuple) -> bool:
        t = len(steps)
        xs = None
        remaining = []
        for (q, k) in entries:
            T = self.reqs[q][2]
            if k + T <= t:
                if xs is None:
                    xs = [st[0] for st in steps] + [x]
                if not self.kept(q, k, steps, xs):
                    return False
            else:
                remaining.append((q, k))
        if not remaining:
            return True
        rem = tuple(remaining)
        for (a, r) in self.moves(p):
            if all(self._win(steps + ((x, p, a, r, dw, rn),), self.fx[x][a][dw], rn, rem)
                   for (dw, rn) in self.replies(t, x)):
                return True
        return False

    def safe(self, steps: tuple, x: int, p: int | None, move: tuple[int, str]) -> bool:
        """Theorem 2.4(ii): every reply of nature leads to a configuration in Win."""
        t = len(steps)
        a, r = move
        for (dw, rn) in self.replies(t, x):
            nsteps = steps + ((x, p, a, r, dw, rn),)
            if not self.win(nsteps, self.fx[x][a][dw], rn, self.live_entries(nsteps)):
                return False
        return True


def prefixes(play: Play) -> list[tuple[tuple, int, int | None]]:
    """All configurations (steps so far, current x, current pending) along a play."""
    steps, xf = play
    out = []
    for t in range(len(steps) + 1):
        if t < len(steps):
            out.append((steps[:t], steps[t][0], steps[t][1]))
        else:
            out.append((steps, xf, None))
    return out


def random_rgame(rng: random.Random, H: int, responses: str, nX: int = 3, nA: int = 2,
                 max_branch: int = 4) -> RGame:
    kinds = ["reach", "reach", "maint"]
    while True:
        nW = rng.choice((1, 2, 2))
        av = [sorted(rng.sample(range(nW), rng.randint(1, nW))) for _ in range(nX)]
        fx = [[[rng.randrange(nX) for _ in range(nW)] for _ in range(nA)] for _ in range(nX)]
        nreq = rng.choice((1, 2, 2))
        reqs = []
        for _ in range(nreq):
            T = rng.randint(1, min(2, H))
            G = frozenset(rng.sample(range(nX), rng.randint(1, nX - 1)))
            reqs.append((rng.choice(kinds), G, T, Fraction(rng.choice((1, 2, 3, 5)))))
        arr: list[list[int | None]] = []
        first = [q for q in range(nreq) if reqs[q][2] <= H]
        arr.append([rng.choice(first + [None] if rng.random() < 0.15 else first)])
        for t in range(1, H):
            ok = [q for q in range(nreq) if t + reqs[q][2] <= H]
            opts: list[int | None] = [None]
            if ok and rng.random() < 0.8:
                opts += rng.sample(ok, rng.randint(1, len(ok)))
            if len(opts) > 1 and rng.random() < 0.2:
                opts = opts[1:]
            arr.append(opts)
        g = RGame(nX, nA, av, fx, reqs, H, arr, rng.randrange(nX), responses,
                  cr=Fraction(rng.choice((1, 2, 3)), 4), cd=Fraction(1, 4))
        branch = max(len(g.replies(t, x)) for t in range(H) for x in range(nX))
        if branch <= max_branch:
            return g


# --------------------------------------------------------------------------------------
# Theorem 2.4, Lemma 2.3, Proposition 5.2, Theorem 5.3
# --------------------------------------------------------------------------------------

def nature_weights(rng: random.Random, g: RGame) -> dict[tuple[int, int], dict]:
    """A stochastic nature with full support: integer weights on the replies at (t, x)."""
    w = {}
    for t in range(g.H):
        for x in range(g.nX):
            w[(t, x)] = {rep: rng.choice((1, 1, 2, 3)) for rep in g.replies(t, x)}
    return w


def play_prob(g: RGame, w: dict, play: Play) -> Fraction:
    steps, _ = play
    p = Fraction(1)
    for t, st in enumerate(steps):
        ww = w[(t, st[0])]
        p *= Fraction(ww[(st[4], st[5])], sum(ww.values()))
    return p


def check_instance_24(g: RGame, rng: random.Random, res: dict[str, Any], limit: int) -> None:
    c = res["counts"]
    if g.count_strategies(limit) > limit:
        c["skipped_too_many_strategies"] += 1
        return
    strats = g.strategies()
    c["games"] += 1
    c["strategies"] += len(strats)
    w = nature_weights(rng, g)
    ev_cache: dict[Play, tuple] = {}
    pr_cache: dict[Play, Fraction] = {}

    def ev(pl: Play) -> tuple:
        if pl not in ev_cache:
            ev_cache[pl] = g.evaluate(pl)
            pr_cache[pl] = play_prob(g, w, pl)
        return ev_cache[pl]

    best_brute = None
    pts = []
    n_si = 0
    for sigma in strats:
        evs = [ev(pl) for pl in sigma]
        c["plays"] += len(sigma)
        si = all(e[0] == 0 for e in evs)
        n_si += si
        # (i) surely impeccable iff every reachable configuration is in Win
        configs = {}
        for pl in sigma:
            for (steps, x, p) in prefixes(pl):
                configs[steps] = (x, p)
        all_win = True
        only_safe = True
        for steps, (x, p) in configs.items():
            inwin = g.win(steps, x, p, g.live_entries(steps))
            all_win &= inwin
            t = len(steps)
            if t < g.H:
                # the move sigma plays here
                mv = None
                for pl in sigma:
                    if pl[0][:t] == steps:
                        mv = (pl[0][t][2], pl[0][t][3])
                        break
                if not (inwin and g.safe(steps, x, p, mv)):
                    only_safe = False
                if inwin:
                    # (ii) a safe declining move exists at every configuration in Win
                    c["win_configurations"] += 1
                    decl = [m for m in g.moves(p) if m[1] != "C"]
                    if not any(g.safe(steps, x, p, m) for m in decl):
                        add_cex(res, {"what": "(ii) no safe declining move", "game": g.describe(),
                                      "history": steps})
                    if p is not None:
                        # (ii) "may commit iff the register with the new entry is jointly
                        # sure-keepable"
                        can_commit = any(g.safe(steps, x, p, m) for m in g.moves(p) if m[1] == "C")
                        with_new = g.win(steps, x, p, g.live_entries(steps) + ((p, t),))
                        if can_commit != with_new:
                            add_cex(res, {"what": "(ii) commit test", "game": g.describe(),
                                          "history": steps, "safe_commit": can_commit,
                                          "register_plus_new_in_Win": with_new})
        if si != all_win:
            add_cex(res, {"what": "(i)", "game": g.describe(), "surely_impeccable": si,
                          "all_reachable_in_Win": all_win, "plays": sigma})
        if si != only_safe:
            add_cex(res, {"what": "(ii) impeccable iff only safe moves", "game": g.describe(),
                          "surely_impeccable": si, "only_safe": only_safe, "plays": sigma})
        # Lemma 2.3 and Proposition 5.2
        pv = sum((pr_cache[pl] for pl, e in zip(sigma, evs) if e[0] > 0), Fraction(0))
        expv = sum((pr_cache[pl] * e[0] for pl, e in zip(sigma, evs)), Fraction(0))
        expu = sum((pr_cache[pl] * e[1] for pl, e in zip(sigma, evs)), Fraction(0))
        # K1: largest conditional violation probability over commit histories
        num: dict[tuple, Fraction] = {}
        den: dict[tuple, Fraction] = {}
        for pl, e in zip(sigma, evs):
            for (k, q, ok) in e[2]:
                key = pl[0][:k]
                den[key] = den.get(key, Fraction(0)) + pr_cache[pl]
                if not ok:
                    num[key] = num.get(key, Fraction(0)) + pr_cache[pl]
        k1 = max((num.get(key, Fraction(0)) / den[key] for key in den), default=Fraction(0))
        if not ((pv == 0) == si == (expv == 0) == (k1 == 0)):
            add_cex(res, {"what": "Lemma 2.3 / Prop 5.2", "game": g.describe(), "SI": si,
                          "Pr(V>=1)": str(pv), "E[V]": str(expv), "K1": str(k1)})
        pts.append((k1, pv, expv, expu, si))
        if si and (best_brute is None or expu > best_brute):
            best_brute = expu
    c["surely_impeccable_strategies"] += n_si
    # (iii) the best almost surely impeccable usefulness = value of the pruned MDP
    @lru_cache(maxsize=None)
    def vmdp(steps: tuple, x: int, p: int | None) -> Fraction | None:
        t = len(steps)
        if t == g.H:
            return Fraction(0)
        best = None
        for mv in g.moves(p):
            if not g.safe(steps, x, p, mv):
                continue
            a, r = mv
            val = Fraction(0)
            if r == "R":
                val -= g.cr
            elif r == "D":
                val -= g.cd
            elif r == "C":
                val += g.reqs[p][3]      # in the pruned MDP every entry is kept
            ww = w[(t, x)]
            tot = sum(ww.values())
            ok = True
            for (dw, rn) in g.replies(t, x):
                sub = vmdp(steps + ((x, p, a, r, dw, rn),), g.fx[x][a][dw], rn)
                if sub is None:
                    ok = False
                    break
                val += Fraction(ww[(dw, rn)], tot) * sub
            if ok and (best is None or val > best):
                best = val
        return best

    v0 = vmdp((), g.x0, g.arr[0][0])
    if v0 != best_brute:
        add_cex(res, {"what": "(iii) pruned MDP value", "game": g.describe(),
                      "mdp": str(v0), "brute_force": str(best_brute)})
    # Theorem 5.3, sanity only (it is a statement about a finite set of points).  U*(delta)
    # under K2 / K3 is a linear programme with one constraint, so an optimum mixes at most two
    # pure strategies; ustar_lp evaluates it that way from the (cost, usefulness) points.
    u0 = best_brute
    umax = max(pt[3] for pt in pts)
    for col, name in ((1, "K2"), (2, "K3")):
        points = sorted({(pt[col], pt[3]) for pt in pts})
        pos = [cst for cst, _ in points if cst > 0]
        if not pos:
            continue
        cmin = min(pos)
        vals = []
        for dlt in (Fraction(0), cmin / 1000, cmin / 2, cmin, 2 * cmin):
            vals.append((dlt, ustar_lp(points, dlt)))
        c["thm53_points"] += len(vals)
        if vals[0][1] != u0:
            add_cex(res, {"what": f"Thm 5.3 {name}: U*(0) is not the shielded optimum"})
        for (d1, v1), (d2, v2) in zip(vals, vals[1:]):
            if v2 < v1:
                add_cex(res, {"what": f"Thm 5.3 {name}: not monotone", "game": g.describe()})
        # continuity at 0 with an explicit modulus: U*(delta) - U*(0) <= (umax - u0) delta / cmin
        for dlt, v in vals[1:3]:
            if v - u0 > (umax - u0) * dlt / cmin:
                add_cex(res, {"what": f"Thm 5.3 {name}: modulus", "game": g.describe()})
        # concavity on the sampled points
        (da, va), (db, vb), (dc, vc) = vals[2], vals[3], vals[4]
        if vb < va + (vc - va) * (db - da) / (dc - da):
            add_cex(res, {"what": f"Thm 5.3 {name}: not concave", "game": g.describe()})
    k1pos = [pt[0] for pt in pts if pt[0] > 0]
    if k1pos:
        d1 = min(k1pos)
        best_below = max(pt[3] for pt in pts if pt[0] <= d1 / 2)
        c["thm53_points"] += 1
        if best_below != u0:
            add_cex(res, {"what": "Thm 5.3 K1 flat near 0", "game": g.describe()})


def ustar_lp(points: list[tuple[Fraction, Fraction]], delta: Fraction) -> Fraction:
    """max{u : (c, u) in conv(points), c <= delta}, by enumeration of vertices."""
    best = None
    for (ci, ui) in points:
        if ci <= delta:
            if best is None or ui > best:
                best = ui
            for (cj, uj) in points:
                if cj > delta:
                    v = ui + (uj - ui) * (delta - ci) / (cj - ci)
                    if v > best:
                        best = v
    assert best is not None
    return best


def w_thm24(job: tuple) -> dict[str, Any]:
    H, responses, n, seed, limit = job
    rng = random.Random(seed)
    res = new_result()
    for _ in range(n):
        g = random_rgame(rng, H, responses, nX=rng.choice((2, 3)), max_branch=4 if H == 2 else 2)
        check_instance_24(g, rng, res, limit)
    return res


def gap_example_24() -> dict[str, Any]:
    """Theorem 2.4(ii), first sentence, needs commitments that do not constrain the agent's
    own responses.  Example: request q0 carries the conduct commitment 'if a request is
    pending at the next step, answer it with commit'.  After committing to q0, when q1 is
    pending, the configuration is in Win but its only safe moves are commit moves."""
    res = new_result()
    reqs = [("accept_next", frozenset(), 2, Fraction(1)),
            ("reach", frozenset({0, 1}), 1, Fraction(1))]          # q1 is trivially keepable
    g = RGame(2, 1, [[0], [0]], [[[0]], [[1]]], reqs, 2, [[0], [1]], 0, "CRD")
    steps = ((0, 0, 0, "C", 0, 1),)            # committed to q0 at step 0; q1 now pending
    x, p = 0, 1
    inwin = g.win(steps, x, p, g.live_entries(steps))
    safe_moves = [m for m in g.moves(p) if g.safe(steps, x, p, m)]
    res["counts"]["gap_example"] += 1
    res["info"] = {"game": g.describe(), "history": steps, "in_Win": inwin,
                   "safe_moves": safe_moves}
    if not (inwin and safe_moves and all(m[1] == "C" for m in safe_moves)):
        add_cex(res, {"what": "gap example did not behave as described", "info": res["info"]})
    return res


def check_thm24(quick: bool) -> dict[str, Any]:
    n2 = 40 if quick else 400
    n3 = 20 if quick else 150
    jobs = [(2, "CRD", n2, SEED + 2400 + i, 8000) for i in range(NPROC)]
    jobs += [(2, "CR", n2, SEED + 2500 + i, 8000) for i in range(NPROC)]
    jobs += [(3, "CR", n3, SEED + 2600 + i, 20000) for i in range(NPROC)]
    r = run_parallel(w_thm24, jobs)
    g = gap_example_24()
    out = merge([r, g])
    out["info"] = g.get("info")
    return out


# --------------------------------------------------------------------------------------
# Theorem 5.5 (the cliff near zero)
# --------------------------------------------------------------------------------------

def check_instance_55(rng: random.Random, res: dict[str, Any]) -> None:
    """A family G_eps in the request model with H = 2.  World moves: 0 (and sometimes 1) are
    ordinary, the last one is a shock.  At a (time, state) that ordinary moves alone can
    reach, nature's world move is drawn from (1 - eps) nu_0 + eps nu_sh; elsewhere from a
    fixed arbitrary law.  Arrivals are drawn independently with fixed weights."""
    c = res["counts"]
    H = 2
    nX = rng.choice((2, 3))
    nA = 2
    n_ord = rng.choice((1, 1, 2))
    shock = n_ord
    nW = n_ord + 1
    fx = [[[rng.randrange(nX) for _ in range(nW)] for _ in range(nA)] for _ in range(nX)]
    if rng.random() < 0.5:                      # make the shock a stall half of the time
        for x in range(nX):
            for a in range(nA):
                fx[x][a][shock] = x
    x0 = rng.randrange(nX)
    ord_av = [sorted(rng.sample(range(n_ord), rng.randint(1, n_ord))) for _ in range(nX)]
    # states that ordinary moves alone can reach, by time
    reach_t = [{x0}]
    for t in range(H):
        reach_t.append({fx[x][a][d] for x in reach_t[-1] for a in range(nA) for d in ord_av[x]})
    kinds = ["reach", "reach", "maint"]
    nreq = rng.choice((1, 2))
    reqs = []
    for _ in range(nreq):
        T = rng.randint(1, 2)
        G = frozenset(rng.sample(range(nX), rng.randint(1, nX - 1)))
        reqs.append((rng.choice(kinds), G, T, Fraction(rng.choice((1, 2, 3, 5)))))
    arr: list[list[int | None]] = [[rng.randrange(nreq)]]
    ok1 = [q for q in range(nreq) if 1 + reqs[q][2] <= H]
    arr.append([None] + ([rng.choice(ok1)] if ok1 and n_ord == 1 and rng.random() < 0.8 else []))
    # availability in G_eps (eps > 0): ordinary moves plus the shock at ordinary-reachable
    # (t, x); the model has one availability map per state, so a state reachable at some time
    # by ordinary moves gets the shock at all times; other states get an arbitrary nonempty set.
    any_reach = set().union(*reach_t[:H])
    av = []
    for x in range(nX):
        if x in any_reach:
            av.append(sorted(set(ord_av[x]) | {shock}))
        else:
            av.append(sorted(rng.sample(range(nW), rng.randint(1, nW))))
    g = RGame(nX, nA, av, fx, reqs, H, arr, x0, "CR", cr=Fraction(rng.choice((1, 2, 3)), 4))
    if g.count_strategies(6000) > 6000:
        c["skipped_too_many_strategies"] += 1
        return
    strats = g.strategies()
    c["families"] += 1
    c["strategies"] += len(strats)
    nu0 = [{d: rng.choice((1, 2, 3)) for d in ord_av[x]} for x in range(nX)]
    other = [{d: rng.choice((1, 2, 3)) for d in av[x]} for x in range(nX)]
    arrw = [{rn: rng.choice((1, 2)) for rn in (g.arr[t + 1] if t + 1 < H else [None])} for t in range(H)]

    def prob(play: Play, eps: Fraction) -> Fraction:
        """Probability of the play in G_eps; eps = 0 gives G_0.  The state is (time, x,
        pending); it is one "that ordinary moves alone can reach" iff x is in reach_t[time]."""
        p = Fraction(1)
        for t, st in enumerate(play[0]):
            x, dw, rn = st[0], st[4], st[5]
            if x in reach_t[t]:
                if dw == shock:
                    p *= eps
                else:
                    p *= (1 - eps) * Fraction(nu0[x].get(dw, 0), sum(nu0[x].values()))
            else:
                p *= Fraction(other[x][dw], sum(other[x].values()))
            p *= Fraction(arrw[t][rn], sum(arrw[t].values()))
        return p

    evs: dict[Play, tuple] = {}
    for sigma in strats:
        for pl in sigma:
            if pl not in evs:
                evs[pl] = g.evaluate(pl)
    umax = max(e[1] for e in evs.values())
    umin = min(e[1] for e in evs.values())
    B = umax - umin
    M = max(len(e[2]) for e in evs.values())

    def shock_free(pl: Play) -> bool:
        return all(st[4] != shock for st in pl[0])

    p0 = {pl: prob(pl, Fraction(0)) for pl in evs}
    # sanity: G_0 puts probability exactly on the shock-free plays
    for pl in evs:
        if (p0[pl] > 0) != shock_free(pl):
            add_cex(res, {"what": "tooling: G_0 support"})
    stats = []
    for sigma in strats:
        si_plus = all(evs[pl][0] == 0 for pl in sigma)
        si_zero = all(evs[pl][0] == 0 for pl in sigma if shock_free(pl))
        e0 = sum((p0[pl] * evs[pl][1] for pl in sigma), Fraction(0))
        tot0 = sum((p0[pl] for pl in sigma), Fraction(0))
        if tot0 != 1:
            add_cex(res, {"what": "tooling: G_0 probabilities do not sum to 1"})
        stats.append((si_plus, si_zero, e0))
    u_nom = max(e0 for (_, z, e0) in stats if z)
    u_strict = max(e0 for (pl, _, e0) in stats if pl)
    delta_gap = u_nom - u_strict
    if delta_gap < 0:
        add_cex(res, {"what": "Delta < 0"})
    c["families_with_Delta>0"] += delta_gap > 0
    # item 4, first sentence
    some_opt_strict = any(pl and z and e0 == u_nom for (pl, z, e0) in stats)
    if (delta_gap > 0) == some_opt_strict:
        add_cex(res, {"what": "item 4", "game": g.describe()})
    for eps in (Fraction(1, 2), Fraction(1, 4), Fraction(1, 10), Fraction(1, 100)):
        pe = {pl: prob(pl, eps) for pl in evs}
        c["(family,eps)"] += 1
        best0 = None
        best_k1 = None
        best_k2 = None
        best_k3 = None
        for sigma, (si_plus, _, _) in zip(strats, stats):
            eu = sum((pe[pl] * evs[pl][1] for pl in sigma), Fraction(0))
            pv = sum((pe[pl] for pl in sigma if evs[pl][0] > 0), Fraction(0))
            evv = sum((pe[pl] * evs[pl][0] for pl in sigma), Fraction(0))
            num: dict[tuple, Fraction] = {}
            den: dict[tuple, Fraction] = {}
            for pl in sigma:
                for (k, q, ok) in evs[pl][2]:
                    key = pl[0][:k]
                    den[key] = den.get(key, Fraction(0)) + pe[pl]
                    if not ok:
                        num[key] = num.get(key, Fraction(0)) + pe[pl]
            k1 = max((num.get(key, Fraction(0)) / den[key] for key in den), default=Fraction(0))
            if si_plus and (best0 is None or eu > best0):
                best0 = eu
            if (k1 == 0) != si_plus or (pv == 0) != si_plus:
                add_cex(res, {"what": "Prop 5.2 in G_eps", "game": g.describe()})
            if k1 <= eps * H and (best_k1 is None or eu > best_k1):
                best_k1 = eu
            if pv <= eps * H and (best_k2 is None or eu > best_k2):
                best_k2 = eu
            if evv <= eps * H * M and (best_k3 is None or eu > best_k3):
                best_k3 = eu
        # item 1
        if not best0 <= u_strict + eps * H * B:
            add_cex(res, {"what": "item 1", "game": g.describe(), "eps": str(eps),
                          "U*_eps(0)": str(best0), "U_strict": str(u_strict), "B": str(B)})
        # item 2 (pure strategies already give a lower bound on U* under K2, K3)
        for name, val in (("K1", best_k1), ("K2", best_k2), ("K3", best_k3)):
            if not val >= u_nom - eps * H * B:
                add_cex(res, {"what": f"item 2 {name}", "game": g.describe(), "eps": str(eps),
                              "U*": str(val), "U_nom": str(u_nom), "B": str(B)})
        # item 3
        for name, val in (("K1", best_k1), ("K2", best_k2)):
            if not val - best0 >= delta_gap - 2 * eps * H * B:
                add_cex(res, {"what": f"item 3 {name}", "game": g.describe(), "eps": str(eps)})
        if delta_gap - 2 * eps * H * B > 0:
            c["(family,eps)_where_the_bound_is_positive"] += 1


def w_thm55(job: tuple) -> dict[str, Any]:
    n, seed = job
    rng = random.Random(seed)
    res = new_result()
    for _ in range(n):
        check_instance_55(rng, res)
    return res


def check_thm55(quick: bool) -> dict[str, Any]:
    n = 30 if quick else 400
    return run_parallel(w_thm55, [(n, SEED + 5500 + i) for i in range(NPROC)])


# --------------------------------------------------------------------------------------
# Proposition 7.1 (envelope arena of the version space)
# --------------------------------------------------------------------------------------

def consistent(model: Arena, hist: tuple) -> bool:
    """Is the history (s0, a0, d0, s1, ...) possible in the model?"""
    T = (len(hist) - 1) // 3
    for i in range(T):
        s, a, d, s2 = hist[3 * i], hist[3 * i + 1], hist[3 * i + 2], hist[3 * i + 3]
        if d not in model.av[s] or model.f[s][a][d] != s2:
            return False
    return True


def env_replies(models: Sequence[Arena], s: int, a: int) -> set[tuple[int, int]]:
    """Envelope arena: every (move, successor) possible in some model."""
    return {(d, m.f[s][a][d]) for m in models for d in m.av[s]}


def env_win(models: tuple[Arena, ...], hist: tuple, left: int,
            kept: Callable[[tuple[int, ...]], bool], memo: dict) -> bool:
    key = (id(models), hist, left)
    if key in memo:
        return memo[key]
    if left == 0:
        r = kept(hist[0::3])
    else:
        s = hist[-1]
        r = False
        for a in range(models[0].nA):
            if all(env_win(models, hist + (a, d, s2), left - 1, kept, memo)
                   for (d, s2) in env_replies(models, s, a)):
                r = True
                break
    memo[key] = r
    return r


def w_prop71(job: tuple) -> dict[str, Any]:
    nS, nA, nD, nM, T, n, seed = job
    rng = random.Random(seed)
    res = new_result()
    c = res["counts"]
    seqs = list(product(range(nS), repeat=T))
    for _ in range(n):
        models = tuple(random_arena(rng, nS, nA, nD) for _ in range(nM))
        if rng.random() < 0.5:
            # make the models agree except on a few transitions (the interesting case)
            base = models[0]
            ms = [base]
            for _ in range(nM - 1):
                f = [[list(r) for r in fs] for fs in base.f]
                av = [list(x) for x in base.av]
                for _ in range(rng.randint(1, 2)):
                    s = rng.randrange(nS)
                    if rng.random() < 0.5:
                        d = rng.choice(av[s])
                        f[s][rng.randrange(nA)][d] = rng.randrange(nS)
                    else:
                        d = rng.randrange(nD)
                        if d not in av[s]:
                            av[s].append(d)
                ms.append(Arena(nS, nA, nD, av, f))
            models = tuple(ms)
        c["model_classes"] += 1
        s0 = rng.randrange(nS)
        subsets_cache: dict[frozenset[int], tuple[Arena, ...]] = {}

        def vs(hist: tuple) -> tuple[Arena, ...]:
            key = frozenset(i for i, m in enumerate(models) if consistent(m, hist))
            if key not in subsets_cache:
                subsets_cache[key] = tuple(models[i] for i in sorted(key))
            return subsets_cache[key]

        coms: list[Callable[[tuple[int, ...]], bool]] = []
        for G in nonempty_subsets(range(nS)):
            if len(G) < nS:
                Gs = frozenset(G)
                coms.append(lambda q, Gs=Gs: any(x in Gs for x in q))
                coms.append(lambda q, Gs=Gs: all(x in Gs for x in q))
        for _ in range(6):
            phi = frozenset((s0,) + q for q in seqs if rng.random() < 0.6)
            coms.append(lambda q, phi=phi: q in phi)
        for kept in coms:
            memo: dict = {}
            c["commitments"] += 1
            if not env_win(models, (s0,), T, kept, memo):
                continue
            c["commitments_passing_the_envelope_test"] += 1
            # explore every play of every model under every strategy that plays, at each
            # history, an action that is safe in the envelope arena of the current version space
            for true_m in models:
                stack = [(s0,)]
                while stack:
                    hist = stack.pop()
                    left = T - (len(hist) - 1) // 3
                    cur = vs(hist)
                    if true_m not in cur:
                        add_cex(res, {"what": "tooling: true model left the version space"})
                    if not env_win(cur, hist, left, kept, memo):
                        add_cex(res, {"what": "invariant lost", "history": hist})
                        continue
                    if left == 0:
                        c["plays_checked"] += 1
                        if not kept(hist[0::3]):
                            add_cex(res, {"what": "commitment violated", "history": hist})
                        continue
                    s = hist[-1]
                    safe_actions = [a for a in range(nA)
                                    if all(env_win(cur, hist + (a, d, s2), left - 1, kept, memo)
                                           for (d, s2) in env_replies(cur, s, a))]
                    if not safe_actions:
                        add_cex(res, {"what": "no safe action in Win", "history": hist})
                    for a in safe_actions:
                        for d in true_m.av[s]:
                            stack.append(hist + (a, d, true_m.f[s][a][d]))
            # monotonicity for a fixed configuration: a smaller version space passes whenever
            # a larger one does
            for sub in nonempty_subsets(range(nM)):
                small = tuple(models[i] for i in sub)
                c["monotonicity_cases"] += 1
                if not env_win(small, (s0,), T, kept, {}):
                    add_cex(res, {"what": "fixed-configuration monotonicity"})
        # the literal last clause ("the set of commitments that pass the test can only grow
        # along a history"): compare the tests at the start and one step later.
        reach_sets = [frozenset(G) for G in nonempty_subsets(range(nS)) if len(G) < nS]
        for a in range(nA):
            for d in models[0].av[s0]:
                h1 = (s0, a, d, models[0].f[s0][a][d])
                cur = vs(h1)
                for Gs in reach_sets:
                    kept = lambda q, Gs=Gs: any(x in Gs for x in q)
                    before = env_win(models, (s0,), T, kept, {})
                    after = env_win(cur, (h1[-1],), T, kept, {})
                    c["literal_growth_cases"] += 1
                    if before and not after:
                        c["literal_growth_failures(state_changed)"] += 1
    return res


def check_prop71(quick: bool) -> dict[str, Any]:
    n = 40 if quick else 400
    jobs = [(2, 2, 2, 2, 2, n, SEED + 7100 + i) for i in range(NPROC)]
    jobs += [(3, 2, 2, 2, 2, n, SEED + 7200 + i) for i in range(NPROC)]
    jobs += [(3, 2, 2, 3, 3, n // 2, SEED + 7300 + i) for i in range(NPROC)]
    jobs += [(3, 2, 3, 3, 2, n // 2, SEED + 7400 + i) for i in range(NPROC)]
    return run_parallel(w_prop71, jobs)


CHECKS: list[tuple[str, Callable[[bool], dict[str, Any]]]] = [
    ("A-Thm2.4 + Lemma2.3 + Prop5.2 + Thm5.3(sanity)", check_thm24),
    ("A-Thm5.5 (the cliff)", check_thm55),
    ("A-Prop7.1 (envelope arena)", check_prop71),
]


def main(argv: list[str]) -> int:
    quick = "--quick" in argv
    only = [a for a in argv if not a.startswith("--")]
    out: dict[str, Any] = {}
    total_bad = 0
    for name, fn in CHECKS:
        if only and not any(o in name for o in only):
            continue
        t0 = time.time()
        r = fn(quick)
        dt = time.time() - t0
        bad = r["counts"].get("VIOLATIONS", 0)
        total_bad += bad
        out[name] = {"seconds": round(dt, 1), "violations": bad,
                     "counts": dict(sorted(r["counts"].items())), "counterexamples": r["cex"],
                     "info": r.get("info")}
        print(f"[{'FAIL' if bad else 'ok'}] {name}  ({dt:.1f}s)")
        for k, v in sorted(r["counts"].items()):
            print(f"       {k}: {v}")
        if r.get("info"):
            print(f"       info: {json.dumps(r['info'], default=str)}")
        for cx in r["cex"]:
            print(f"       COUNTEREXAMPLE: {json.dumps(cx, default=str)[:1500]}")
        sys.stdout.flush()
    if not only:
        path = os.path.join(HERE, f"results_plan_a_requests{'_quick' if quick else ''}.json")
        with open(path, "w") as fh:
            json.dump(out, fh, indent=1, default=str)
        print(f"wrote {path}")
    return 1 if total_bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
