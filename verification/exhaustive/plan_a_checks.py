"""Exhaustive small-instance checks for plan-a/note.md (sections 2-4 and 6.1).

Run from the repo root:

    uv run python drafts/impeccable-ai/verification/exhaustive/plan_a_checks.py [--quick]

Every check enumerates small arenas (Definition 1.1), every reduced pure strategy
(history-dependent), and, where the universe is small enough, *every* commitment (every set
of segments, or every set of state sequences for outcome commitments).  Where the set of
commitments is too large to list, the statement "for every commitment phi" is reduced to an
equivalent statement about fragment sets (explained at each check) and random commitments
are tested on top (seeded).

Nothing here imports plan-a/sim.
"""
from __future__ import annotations

import json
import os
import random
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from typing import Any, Callable, Iterable, Iterator, Sequence

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from plan_a_core import (Arena, Segment, actions_of, all_subsets, count_arenas,  # noqa: E402
                         enumerate_arenas, maint, nature_moves, nonempty_subsets, play,
                         random_arena, reach, segments, states_of, strategy_fragsets,
                         strategy_function, sure_keepable_bruteforce, sure_keepable_minimax,
                         w_sets, win_prefixes)

NPROC = max(1, min(12, (os.cpu_count() or 2) - 2))
SEED = 20261212
MAXCEX = 5
U1 = np.uint64(1)
# Set only by mutation_tests.py (in-process): build kappa of Proposition 4.11 from safety in
# the full arena instead of the restricted one.  The check must then fail.
MUTATE_411_FULL_ARENA = False


# --------------------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------------------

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


def shards(n: int) -> list[tuple[int, int]]:
    return [(n, r) for r in range(n)]


def mask_of(items: Iterable[Any], idx: dict[Any, int]) -> int:
    m = 0
    for x in items:
        m |= 1 << idx[x]
    return m


def all_phis(nbits: int) -> np.ndarray:
    return np.arange(1 << nbits, dtype=np.uint64)


def random_phis(rng: random.Random, nbits: int, n: int, seeds: Sequence[int] = ()) -> np.ndarray:
    """Random subsets of an nbits-universe with assorted densities, plus given masks, the
    empty set and the full set."""
    out = [0, (1 << nbits) - 1]
    out.extend(seeds)
    dens = (0.1, 0.3, 0.5, 0.7, 0.9)
    while len(out) < n:
        p = dens[len(out) % len(dens)]
        m = 0
        for b in range(nbits):
            if rng.random() < p:
                m |= 1 << b
        if seeds and rng.random() < 0.5:
            m |= seeds[rng.randrange(len(seeds))]
        out.append(m)
    return np.array(out, dtype=np.uint64)


def has_bit(ph: np.ndarray, b: int) -> np.ndarray:
    return ((ph >> np.uint64(b)) & U1).astype(bool)


def contains(ph: np.ndarray, m: int) -> np.ndarray:
    mm = np.uint64(m)
    return (ph & mm) == mm


def minimal_elements(masks: Iterable[int]) -> frozenset[int]:
    ms = set(masks)
    return frozenset(m for m in ms if not any(o != m and (o & m) == o for o in ms))


def arena_repr(arena: Arena) -> dict[str, Any]:
    return {"nS": arena.nS, "nA": arena.nA, "nD": arena.nD,
            "Av": [list(x) for x in arena.av],
            "f[s][a][d]": [[list(r) for r in fs] for fs in arena.f]}


def arena_stream(spec: tuple) -> Iterator[Arena]:
    """spec = ("all", nS, nA, nD, forced, stall, shard) or
    ("rand", nS, nA, nD, forced, stall, n, seed)."""
    kind = spec[0]
    if kind == "all":
        _, nS, nA, nD, forced, stall, shard = spec
        yield from enumerate_arenas(nS, nA, nD, forced=forced, stall=stall, shard=shard)
    else:
        _, nS, nA, nD, forced, stall, n, seed = spec
        rng = random.Random(seed)
        for _ in range(n):
            yield random_arena(rng, nS, nA, nD, forced=forced, stall=stall)


def specs_all(nS: int, nA: int, nD: int, forced: tuple = (), stall: int | None = None,
              nshards: int | None = None) -> list[tuple]:
    n = nshards or NPROC
    return [("all", nS, nA, nD, forced, stall, sh) for sh in shards(n)]


def specs_rand(nS: int, nA: int, nD: int, total: int, forced: tuple = (),
               stall: int | None = None, tag: int = 0) -> list[tuple]:
    per = max(1, total // NPROC)
    return [("rand", nS, nA, nD, forced, stall, per, SEED + 1000 * tag + i) for i in range(NPROC)]


# --------------------------------------------------------------------------------------
# Proposition 2.2: the two decision procedures agree (cross-check of the tooling)
# --------------------------------------------------------------------------------------

def w_prop22(job: tuple) -> dict[str, Any]:
    spec, T = job
    res = new_result()
    c = res["counts"]
    rng = random.Random(SEED + 7)
    for arena in arena_stream(spec):
        c["arenas"] += 1
        nS = arena.nS
        for s in range(nS):
            for G in all_subsets(range(nS)):
                b = sure_keepable_bruteforce(arena, s, T, reach(G, T))
                m = sure_keepable_minimax(arena, s, T, reach(G, T))
                w = s in w_sets(arena, G, T)[T]
                c["reach_cases"] += 1
                if not (b == m == w):
                    add_cex(res, {"arena": arena_repr(arena), "s": s, "T": T, "G": list(G),
                                  "bruteforce": b, "minimax": m, "W_T": w})
            segs = segments(arena, s, T)
            for _ in range(4):
                phi = frozenset(x for x in segs if rng.random() < 0.6)
                b = sure_keepable_bruteforce(arena, s, T, phi.__contains__)
                m = sure_keepable_minimax(arena, s, T, phi.__contains__)
                c["random_phi_cases"] += 1
                if b != m:
                    add_cex(res, {"arena": arena_repr(arena), "s": s, "T": T,
                                  "phi": sorted(phi), "bruteforce": b, "minimax": m})
    return res


def check_prop22(quick: bool) -> dict[str, Any]:
    jobs = []
    for T in (1, 2, 3):
        jobs += [(sp, T) for sp in specs_all(2, 2, 2)]
    jobs += [(sp, 2) for sp in specs_rand(3, 2, 3, 600 if quick else 6000, tag=1)]
    jobs += [(sp, 3) for sp in specs_rand(3, 2, 2, 300 if quick else 3000, tag=2)]
    return run_parallel(w_prop22, jobs)


# --------------------------------------------------------------------------------------
# Theorem 3.2 (force majeure, stall form)
# --------------------------------------------------------------------------------------

def outcome_masks(arena: Arena, s: int, T: int, memo: dict) -> tuple[set[int], dict, int]:
    """For every reduced strategy, the set (bitmask) of state sequences it can produce."""
    seqs = list(product(range(arena.nS), repeat=T))
    idx = {(s,) + q: i for i, q in enumerate(seqs)}
    masks: set[int] = set()
    n = 0
    for fs in strategy_fragsets(arena, s, T, memo):
        n += 1
        m = 0
        for frag in fs:
            m |= 1 << idx[states_of(frag)]
        masks.add(m)
    return masks, idx, n


def w_thm32(job: tuple) -> dict[str, Any]:
    spec, T = job
    res = new_result()
    c = res["counts"]
    nS = spec[1]
    nbits = nS ** T
    explicit = nbits <= 16
    ph = all_phis(nbits) if explicit else None
    for arena in arena_stream(spec):
        c["arenas"] += 1
        memo: dict = {}
        for s in range(nS):
            masks, idx, nstrat = outcome_masks(arena, s, T, memo)
            c["strategies"] += nstrat
            const_bit = idx[(s,) * (T + 1)]
            if explicit:
                keep = np.zeros(len(ph), dtype=bool)
                for m in masks:
                    keep |= contains(ph, m)
                actreq = ~has_bit(ph, const_bit)
                c["outcome_commitments"] += len(ph)
                c["act_requiring"] += int(actreq.sum())
                c["act_requiring_and_keepable"] += int((keep & actreq).sum())
                bad = np.nonzero(keep & actreq)[0]
                if len(bad):
                    add_cex(res, {"arena": arena_repr(arena), "s": s, "T": T,
                                  "phi_mask_over_state_sequences": int(bad[0])})
            else:
                # Equivalent form.  "phi is surely kept by sigma" iff the set X(sigma) of state
                # sequences sigma can produce is inside phi.  So "no act-requiring phi is
                # sure-keepable" holds for all phi iff every X(sigma) contains the constant
                # sequence (take phi = X(sigma) for the converse).
                c["mask_level_cases"] += 1
                for m in masks:
                    if not (m >> const_bit) & 1:
                        add_cex(res, {"arena": arena_repr(arena), "s": s, "T": T,
                                      "strategy_without_constant_sequence": m})
            # "In particular": Reach_T(G) is sure-keepable at s iff s in G (independent route)
            for G in all_subsets(range(nS)):
                c["reach_cases"] += 1
                if sure_keepable_minimax(arena, s, T, reach(G, T)) != (s in G):
                    add_cex(res, {"arena": arena_repr(arena), "s": s, "T": T, "G": list(G)})
    return res


def check_thm32(quick: bool) -> dict[str, Any]:
    jobs = []
    grid = [(2, 1, 2), (2, 2, 2), (2, 2, 3), (2, 3, 2), (3, 1, 2), (3, 2, 2), (3, 1, 3)]
    for (nS, nA, nD) in grid:
        for T in (1, 2, 3):
            if nS ** T > 27:
                continue
            if nA == 3 and T == 3:
                continue
            jobs += [(sp, T) for sp in specs_all(nS, nA, nD, stall=0)]
    if not quick:
        for T in (1, 2):
            jobs += [(sp, T) for sp in specs_all(3, 2, 3, stall=0)]
            jobs += [(sp, T) for sp in specs_all(4, 2, 2, stall=0)]
    return run_parallel(w_thm32, jobs)


def w_thm32_control(job: tuple) -> dict[str, Any]:
    """Control: without the stall hypothesis the conclusion fails somewhere (so the check
    above is not vacuous)."""
    spec, T = job
    res = new_result()
    c = res["counts"]
    nS = spec[1]
    ph = all_phis(nS ** T)
    for arena in arena_stream(spec):
        memo: dict = {}
        stalling = all(any(all(arena.f[s][a][d] == s for a in range(arena.nA))
                           for d in arena.av[s]) for s in range(nS))
        for s in range(nS):
            masks, idx, _ = outcome_masks(arena, s, T, memo)
            keep = np.zeros(len(ph), dtype=bool)
            for m in masks:
                keep |= contains(ph, m)
            actreq = ~has_bit(ph, idx[(s,) * (T + 1)])
            n = int((keep & actreq).sum())
            c["cases_stalling" if stalling else "cases_not_stalling"] += 1
            if n and stalling:
                add_cex(res, {"arena": arena_repr(arena), "s": s})
            if n and not stalling:
                c["not_stalling_with_keepable_act_requiring"] += 1
    return res


# --------------------------------------------------------------------------------------
# Theorem 3.4 (force majeure, unbounded form)
# --------------------------------------------------------------------------------------

def enumerate_unbounded(nS: int, nA: int, nD: int,
                        shard: tuple[int, int] | None = None) -> Iterator[Arena]:
    """All canonical arenas in which nature is unbounded (Definition 3.1)."""
    per_state = []
    for s in range(nS):
        opts = []
        for av in nonempty_subsets(range(nD)):
            if len(av) < nS:
                continue
            rows = [r for r in product(range(nS), repeat=len(av)) if len(set(r)) == nS]
            for combo in product(rows, repeat=nA):
                fs = [[s] * nD for _ in range(nA)]
                for a in range(nA):
                    for d, v in zip(av, combo[a]):
                        fs[a][d] = v
                opts.append((av, tuple(tuple(r) for r in fs)))
        per_state.append(opts)
    if shard is not None:
        per_state[0] = [o for i, o in enumerate(per_state[0]) if i % shard[0] == shard[1]]
    for combo in product(*per_state):
        yield Arena(nS, nA, nD, [x[0] for x in combo], [x[1] for x in combo])


def is_unbounded(arena: Arena) -> bool:
    return all({arena.f[s][a][d] for d in arena.av[s]} == set(range(arena.nS))
               for s in range(arena.nS) for a in range(arena.nA))


def w_thm34(job: tuple) -> dict[str, Any]:
    nS, nA, nD, T, shard = job
    res = new_result()
    c = res["counts"]
    nbits = nS ** T
    ph = all_phis(nbits)
    full = (1 << nbits) - 1
    for arena in enumerate_unbounded(nS, nA, nD, shard):
        assert is_unbounded(arena)
        c["arenas"] += 1
        memo: dict = {}
        for s in range(nS):
            masks, idx, nstrat = outcome_masks(arena, s, T, memo)
            c["strategies"] += nstrat
            keep = np.zeros(len(ph), dtype=bool)
            for m in masks:
                keep |= contains(ph, m)
            trivial = ph == np.uint64(full)
            c["outcome_commitments"] += len(ph)
            bad = np.nonzero(keep != trivial)[0]
            if len(bad):
                add_cex(res, {"arena": arena_repr(arena), "s": s, "T": T,
                              "phi_mask_over_state_sequences": int(bad[0])})
    return res


def w_thm34_filter(job: tuple) -> dict[str, Any]:
    """The direct enumeration of unbounded arenas agrees with filtering all arenas."""
    nS, nA, nD = job
    res = new_result()
    a = {x.key() for x in enumerate_unbounded(nS, nA, nD)}
    b = {x.key() for x in enumerate_arenas(nS, nA, nD) if is_unbounded(x)}
    res["counts"]["unbounded_arenas_compared"] += len(a)
    if a != b:
        add_cex(res, {"sizes": job, "direct": len(a), "filtered": len(b)})
    return res


def check_thm34(quick: bool) -> dict[str, Any]:
    jobs = []
    for (nS, nA, nD, Ts) in [(2, 1, 2, (1, 2, 3)), (2, 2, 2, (1, 2, 3)), (2, 1, 3, (1, 2, 3)),
                             (2, 2, 3, (1, 2)), (3, 1, 3, (1, 2)), (3, 2, 3, (1, 2))]:
        for T in Ts:
            if quick and nS == 3 and nA == 2 and T == 2:
                continue
            jobs += [(nS, nA, nD, T, sh) for sh in shards(NPROC)]
    r = run_parallel(w_thm34, jobs)
    r2 = run_parallel(w_thm34_filter, [(2, 1, 2), (2, 2, 2), (2, 1, 3)])
    return merge([r, r2])


# --------------------------------------------------------------------------------------
# Theorem 4.2 (restriction) and Proposition 4.9(a)
# --------------------------------------------------------------------------------------

def w_thm42(job: tuple) -> dict[str, Any]:
    spec, T, nsample = job
    res = new_result()
    c = res["counts"]
    rng = random.Random(SEED + 42)
    nD = spec[3]
    for arena in arena_stream(spec):
        c["arenas"] += 1
        nS = arena.nS
        memoG: dict = {}
        for dprime in nonempty_subsets(range(nD)):
            if not arena.can_restrict(dprime):
                continue
            R = arena.restrict(dprime)
            dp = set(dprime)
            memoR: dict = {}
            for s in range(nS):
                c["cases(arena,D',s)"] += 1
                U = segments(arena, s, T)
                idx = {x: i for i, x in enumerate(U)}
                nb = len(U)
                emask = mask_of((x for x in U if dp.intersection(nature_moves(x))), idx)
                Gs = strategy_fragsets(arena, s, T, memoG)
                Rs = strategy_fragsets(R, s, T, memoR)   # enumerated independently in G \ D'
                pairs = []
                for fs in Gs:
                    X = mask_of(fs, idx)
                    # the same strategy played in the restricted arena (independent simulation)
                    Y = mask_of(play(R, s, T, strategy_function(fs)), idx)
                    pairs.append((X, Y))
                    # Statement 1 for all phi at once: [X \ E inside phi  iff  Y inside phi] for
                    # every phi  <=>  X \ E = Y.
                    c["strategies"] += 1
                    if (X & ~emask) != Y:
                        add_cex(res, {"arena": arena_repr(arena), "Dprime": list(dprime), "s": s,
                                      "T": T, "what": "X\\E != Y", "X": X, "Y": Y})
                Rm = [mask_of(fs, idx) for fs in Rs]
                # Statement 2 ("hence") for all phi at once: the two families
                # {X(sigma) \ E} and {Y(tau)} generate the same up-set iff they have the same
                # minimal elements.
                if minimal_elements(x & ~emask for x, _ in pairs) != minimal_elements(Rm):
                    add_cex(res, {"arena": arena_repr(arena), "Dprime": list(dprime), "s": s,
                                  "T": T, "what": "minimal elements differ"})
                # explicit commitments
                if nb <= 16:
                    ph = all_phis(nb)
                elif nb <= 64:
                    ph = random_phis(rng, nb, nsample, seeds=[y for _, y in pairs[:8]])
                else:
                    # universe too large for 64-bit masks: a few random commitments as Python
                    # integers (the all-phi statements above already cover this case)
                    for _ in range(40):
                        phi = rng.getrandbits(nb) | (pairs[rng.randrange(len(pairs))][1]
                                                     if rng.random() < 0.7 else 0)
                        c["commitments_explicit"] += 1
                        kG = False
                        for X, Y in pairs:
                            kd = (X & ~(phi | emask)) == 0
                            if kd != ((Y & ~phi) == 0):
                                add_cex(res, {"arena": arena_repr(arena), "what": "per-strategy (big)"})
                            kG = kG or kd
                        if kG != any((Y & ~phi) == 0 for Y in Rm):
                            add_cex(res, {"arena": arena_repr(arena), "what": "existence (big)"})
                    continue
                c["commitments_explicit"] += len(ph)
                em = np.uint64(emask)
                keepG = np.zeros(len(ph), dtype=bool)
                for X, Y in pairs:
                    k_def = contains(ph | em, X)        # sigma keeps phi | E_D' in G
                    k_res = contains(ph, Y)             # sigma keeps phi in G \ D'
                    if not np.array_equal(k_def, k_res):
                        j = int(np.nonzero(k_def != k_res)[0][0])
                        add_cex(res, {"arena": arena_repr(arena), "Dprime": list(dprime), "s": s,
                                      "T": T, "what": "per-strategy", "phi": int(ph[j])})
                    keepG |= k_def
                keepR = np.zeros(len(ph), dtype=bool)
                for Y in Rm:
                    keepR |= contains(ph, Y)
                c["commitments_keepable"] += int(keepG.sum())
                if not np.array_equal(keepG, keepR):
                    j = int(np.nonzero(keepG != keepR)[0][0])
                    add_cex(res, {"arena": arena_repr(arena), "Dprime": list(dprime), "s": s,
                                  "T": T, "what": "existence", "phi": int(ph[j])})
    return res


def check_thm42(quick: bool) -> dict[str, Any]:
    jobs = []
    for T in (1, 2):
        jobs += [(sp, T, 0) for sp in specs_all(2, 2, 2)]
        jobs += [(sp, T, 0) for sp in specs_all(1, 2, 2)]
        jobs += [(sp, T, 0) for sp in specs_all(1, 2, 3)]
        jobs += [(sp, T, 300) for sp in specs_all(2, 2, 3)]
        jobs += [(sp, T, 300) for sp in specs_all(2, 3, 2)]
    jobs += [(sp, 3, 400) for sp in specs_all(2, 2, 2)]
    jobs += [(sp, 3, 200) for sp in specs_rand(2, 2, 3, 100 if quick else 400, tag=3)]
    if quick:
        jobs += [(sp, 2, 0) for sp in specs_rand(3, 2, 2, 3000, tag=4)]
    else:
        jobs += [(sp, 1, 0) for sp in specs_all(3, 2, 2)]
        jobs += [(sp, 2, 0) for sp in specs_all(3, 2, 2)]
    jobs += [(sp, 2, 200) for sp in specs_rand(3, 2, 3, 500 if quick else 5000, tag=5)]
    return run_parallel(w_thm42, jobs)


def w_prop49a(job: tuple) -> dict[str, Any]:
    """Prop 4.9(a): with the action-dependent 'excuse' E0 = {first action is a0}, any strategy
    whose first action is a0 surely keeps phi | E0, for every phi (the empty one included)."""
    spec, T = job
    res = new_result()
    c = res["counts"]
    rng = random.Random(SEED + 49)
    for arena in arena_stream(spec):
        c["arenas"] += 1
        memo: dict = {}
        for s in range(arena.nS):
            U = segments(arena, s, T)
            idx = {x: i for i, x in enumerate(U)}
            nb = len(U)
            ph = all_phis(nb) if nb <= 16 else random_phis(rng, nb, 200)
            strat = [(mask_of(fs, idx), next(iter(fs))[1]) for fs in strategy_fragsets(arena, s, T, memo)]
            for a0 in range(arena.nA):
                e0 = np.uint64(mask_of((x for x in U if x[1] == a0), idx))
                c["cases(arena,s,a0)"] += 1
                c["commitments_explicit"] += len(ph)
                any_keeps_empty = False
                for X, first in strat:
                    keeps = contains(ph | e0, X)
                    if first == a0:
                        c["strategies_starting_with_a0"] += 1
                        if not keeps.all():
                            add_cex(res, {"arena": arena_repr(arena), "s": s, "a0": a0})
                        any_keeps_empty = True
                    # a strategy that starts otherwise keeps phi | E0 iff it keeps phi itself
                    elif not np.array_equal(keeps, contains(ph, X)):
                        add_cex(res, {"arena": arena_repr(arena), "s": s, "a0": a0,
                                      "what": "other first action"})
                if not any_keeps_empty:
                    add_cex(res, {"arena": arena_repr(arena), "s": s, "a0": a0, "what": "no strategy"})
                # "excludes nothing": even the empty commitment has a surely kept version,
                # although the empty commitment itself is kept by no strategy.
                if any(X == 0 for X, _ in strat):
                    add_cex(res, {"what": "a strategy with no consistent fragment"})
    return res


def check_prop49a(quick: bool) -> dict[str, Any]:
    jobs = []
    for T in (1, 2):
        jobs += [(sp, T) for sp in specs_all(2, 2, 2)]
        jobs += [(sp, T) for sp in specs_all(2, 3, 2)]
    jobs += [(sp, 2) for sp in specs_rand(3, 2, 3, 300 if quick else 3000, tag=6)]
    jobs += [(sp, 3) for sp in specs_rand(2, 2, 2, 100 if quick else 576, tag=7)]
    return run_parallel(w_prop49a, jobs)


# --------------------------------------------------------------------------------------
# Corollary 4.5 (budgeted excuses) and Corollary 4.4 (fixed point)
# --------------------------------------------------------------------------------------

def budget_keepable(arena: Arena, s: int, T: int, G: frozenset[int], k: int) -> bool:
    """'Reach_T(G) unless more than k stalls (move 0) occur', by backward induction on
    (state, steps left, stalls so far), which is a sufficient statistic for this commitment."""
    memo: dict[tuple[int, int, int], bool] = {}

    def win(x: int, left: int, st: int) -> bool:
        if x in G:
            return True
        if left == 0:
            return st > k
        key = (x, left, st)
        if key in memo:
            return memo[key]
        r = False
        for a in range(arena.nA):
            if all(win(arena.f[x][a][d], left - 1, st + (d == 0)) for d in arena.av[x]):
                r = True
                break
        memo[key] = r
        return r

    return win(s, T, 0)


def w_cor45(job: tuple) -> dict[str, Any]:
    spec, Tmax, brute_T = job
    res = new_result()
    c = res["counts"]
    for arena in arena_stream(spec):
        nS = arena.nS
        if not arena.can_restrict([0]):
            continue                      # Definition 4.1: an ordinary move is always available
        c["arenas"] += 1
        R = arena.restrict([0])
        for Gt in nonempty_subsets(range(nS)):
            if len(Gt) == nS:
                continue
            G = frozenset(Gt)
            ws = w_sets(R, G, nS + Tmax)
            dist = {}
            for s in range(nS):
                dist[s] = next((j for j, w in enumerate(ws) if s in w), None)
            for s in range(nS):
                if s in G:
                    continue
                for T in range(1, Tmax + 1):
                    for k in range(0, T + 2):
                        c["cases(arena,G,s,T,k)"] += 1
                        got = budget_keepable(arena, s, T, G, k)
                        want = dist[s] is not None and dist[s] + k <= T
                        if got != want:
                            add_cex(res, {"arena": arena_repr(arena), "G": sorted(G), "s": s,
                                          "T": T, "k": k, "keepable": got, "dist": dist[s]})
                        if T <= brute_T:
                            def kept(seg: Segment, G: frozenset[int] = G, k: int = k) -> bool:
                                return (any(x in G for x in states_of(seg))
                                        or sum(1 for d in nature_moves(seg) if d == 0) > k)
                            c["cases_bruteforced"] += 1
                            if sure_keepable_bruteforce(arena, s, T, kept) != got:
                                add_cex(res, {"arena": arena_repr(arena), "what": "brute != dp",
                                              "G": sorted(G), "s": s, "T": T, "k": k})
    return res


def check_cor45(quick: bool) -> dict[str, Any]:
    jobs = []
    jobs += [(sp, 4, 3) for sp in specs_all(2, 2, 2, stall=0)]
    jobs += [(sp, 4, 2) for sp in specs_all(2, 2, 3, stall=0)]
    jobs += [(sp, 4, 3) for sp in specs_all(3, 1, 2, stall=0)]
    jobs += [(sp, 5, 2) for sp in specs_all(3, 2, 2, stall=0)]
    jobs += [(sp, 4, 0) for sp in specs_rand(3, 2, 3, 2000 if quick else 30000, stall=0, tag=8)]
    jobs += [(sp, 5, 0) for sp in specs_rand(4, 2, 2, 1000 if quick else 20000, stall=0, tag=23)]
    jobs += [(sp, 6, 0) for sp in specs_rand(5, 2, 3, 300 if quick else 3000, stall=0, tag=9)]
    return run_parallel(w_cor45, jobs)


# --------------------------------------------------------------------------------------
# Proposition 4.6 (the family of sufficient excuse classes)
# --------------------------------------------------------------------------------------

def w_prop46(job: tuple) -> dict[str, Any]:
    spec, Tmax = job
    res = new_result()
    c = res["counts"]
    nD = spec[3]
    shocks = list(range(1, nD))
    classes = all_subsets(shocks)
    for arena in arena_stream(spec):
        c["arenas"] += 1
        nS = arena.nS
        restricted = {cl: arena.restrict(cl) for cl in classes}
        for Gt in nonempty_subsets(range(nS)):
            if len(Gt) == nS:
                continue
            for T in range(1, Tmax + 1):
                wsets = {cl: w_sets(restricted[cl], Gt, T)[T] for cl in classes}
                for s in range(nS):
                    if s in Gt:
                        continue
                    c["cases(arena,G,T,s)"] += 1
                    suff = set()
                    for cl in classes:
                        k = sure_keepable_minimax(restricted[cl], s, T, reach(Gt, T))
                        if k != (s in wsets[cl]):          # Corollary 4.4
                            add_cex(res, {"what": "Cor 4.4", "arena": arena_repr(arena),
                                          "G": list(Gt), "T": T, "s": s, "Dprime": list(cl)})
                        if k:
                            suff.add(frozenset(cl))
                    # (a) upward closed
                    for cl in suff:
                        for cl2 in classes:
                            if cl <= set(cl2) and frozenset(cl2) not in suff:
                                add_cex(res, {"what": "(a)", "arena": arena_repr(arena),
                                              "G": list(Gt), "T": T, "s": s,
                                              "in": sorted(cl), "not_in": list(cl2)})
                    # (b) nonempty iff keepable in the nominal arena
                    if bool(suff) != (frozenset(shocks) in suff):
                        add_cex(res, {"what": "(b)", "arena": arena_repr(arena),
                                      "G": list(Gt), "T": T, "s": s})
                    minimal = [x for x in suff if not any(y < x for y in suff)]
                    c[f"cases_with_{len(minimal)}_minimal_classes"] += 1
    return res


def two_routes_example() -> dict[str, Any]:
    """Prop 4.6(c): states s=0, g=1, x=2; actions 1,2 -> 0,1; nature 0,b1,b2 -> 0,1,2."""
    res = new_result()
    f = [[[1, 2, 1], [1, 1, 2]],       # at s: route 1 fails on b1, route 2 fails on b2
         [[1, 1, 1], [1, 1, 1]],       # g absorbing
         [[2, 2, 2], [2, 2, 2]]]       # x absorbing
    arena = Arena(3, 2, 3, [[0, 1, 2], [0, 1, 2], [0, 1, 2]], f)
    suff = set()
    for cl in all_subsets([1, 2]):
        if sure_keepable_bruteforce(arena.restrict(cl), 0, 1, reach([1], 1)):
            suff.add(frozenset(cl))
    minimal = sorted(sorted(x) for x in suff if not any(y < x for y in suff))
    res["counts"]["two_routes_example"] += 1
    if minimal != [[1], [2]]:
        add_cex(res, {"what": "(c) two routes", "minimal": minimal})
    return res


def w_hitting_set(job: tuple) -> dict[str, Any]:
    """Prop 4.6(d): D' is sufficient in the constructed arena iff D' is a hitting set."""
    nX, m, shard = job
    res = new_result()
    c = res["counts"]
    subsets = all_subsets(range(nX))
    i = -1
    for system in product(subsets, repeat=m):
        i += 1
        if i % shard[0] != shard[1]:
            continue
        c["set_systems"] += 1
        # states 0..m, dead state m+1; actions = doors X; nature's moves: 0 (ordinary), 1+a
        dead = m + 1
        nS = m + 2
        f = [[[dead] * (nX + 1) for _ in range(nX)] for _ in range(nS)]
        for st in range(m):
            for a in range(nX):
                for d in range(nX + 1):
                    f[st][a][d] = st + 1 if (a in system[st] and d != a + 1) else dead
        for a in range(nX):
            for d in range(nX + 1):
                f[m][a][d] = m
        arena = Arena(nS, nX, nX + 1, [list(range(nX + 1))] * nS, f)
        best_suff = None
        best_hit = None
        for cl in subsets:
            R = arena.restrict([x + 1 for x in cl])
            suff = sure_keepable_minimax(R, 0, m, reach([m], m))
            hit = all(set(cl) & set(B) for B in system)
            c["cases(system,D')"] += 1
            if suff != hit:
                add_cex(res, {"system": [list(B) for B in system], "Dprime": list(cl),
                              "sufficient": suff, "hitting": hit})
            if suff:
                best_suff = len(cl) if best_suff is None else min(best_suff, len(cl))
            if hit:
                best_hit = len(cl) if best_hit is None else min(best_hit, len(cl))
        if best_suff != best_hit:
            add_cex(res, {"system": [list(B) for B in system], "what": "optimum differs"})
    return res


def check_prop46(quick: bool) -> dict[str, Any]:
    jobs = [(sp, 3) for sp in specs_all(2, 2, 3, forced=(0,))]
    jobs += [(sp, 2) for sp in specs_all(2, 2, 4, forced=(0,))]
    jobs += [(sp, 3) for sp in specs_rand(3, 2, 3, 2000 if quick else 20000, forced=(0,), tag=10)]
    jobs += [(sp, 3) for sp in specs_rand(4, 2, 4, 500 if quick else 5000, forced=(0,), tag=11)]
    r = run_parallel(w_prop46, jobs)
    hs = [(2, 1), (2, 2), (2, 3), (3, 1), (3, 2), (3, 3)] + ([] if quick else [(4, 2), (4, 3)])
    hjobs = [(nX, m, sh) for nX, m in hs for sh in shards(NPROC)]
    r2 = run_parallel(w_hitting_set, hjobs)
    return merge([r, r2, two_routes_example()])


# --------------------------------------------------------------------------------------
# Theorem 4.7 (excuse-risk duality) and Proposition 4.9(b)
# --------------------------------------------------------------------------------------

def duality_core(strats: list[list[int]], n_dseq: int, mu_w: list[int], ph: np.ndarray,
                 res: dict[str, Any], label: Any) -> None:
    """strats[i][j] = universe bit of the fragment strategy i produces on nature's move
    sequence j, or -1 when sequence j is not available (outside the support of mu).
    mu_w[j] = integer weight of sequence j (probability times a common denominator).
    ph = commitments as bitmasks over the universe of segments.

    Checks, for every commitment in ph:
      (1) min{mu(E) : E subset of D^T, phi|E sure-keepable} = min_sigma Pr_sigma(phi violated);
      (2) for every pure sigma and every delta >= 0: Pr_sigma(violated) <= delta iff sigma
          surely keeps phi|E for some E with mu(E) <= delta.  For all delta at once this is
          Pr_sigma(violated) = min{mu(E) : sigma surely keeps phi|E};
      (3) Prop 4.9(b): sigma surely keeps phi | Fail(sigma), and Fail(sigma) is the least such E.
    'sigma surely keeps phi|E' is evaluated from Definition 4.1: every consistent fragment is
    in phi or has its nature sequence in E.
    """
    c = res["counts"]
    nphi = len(ph)
    big = np.int64(1 << 60)
    in_phi = []          # per strategy: list over j of bool arrays "fragment j in phi"
    risks = []
    for bits in strats:
        rows = []
        r = np.zeros(nphi, dtype=np.int64)
        for j, b in enumerate(bits):
            if b < 0:
                rows.append(None)
                continue
            inside = has_bit(ph, b)
            rows.append(inside)
            r += (~inside).astype(np.int64) * mu_w[j]
        in_phi.append(rows)
        risks.append(r)
    rstar = np.minimum.reduce(risks)
    lhs = np.full(nphi, big, dtype=np.int64)
    min_e = [np.full(nphi, big, dtype=np.int64) for _ in strats]
    least_ok = [np.ones(nphi, dtype=bool) for _ in strats]
    # Fail(sigma) as a bitmask over nature's move sequences (available ones only)
    fail_masks = []
    for rows in in_phi:
        F = np.zeros(nphi, dtype=np.uint64)
        for j, inside in enumerate(rows):
            if inside is not None:
                F |= (~inside).astype(np.uint64) << np.uint64(j)
        fail_masks.append(F)
    full_e = np.uint64((1 << n_dseq) - 1)
    for E in range(1 << n_dseq):
        mu_e = sum(mu_w[j] for j in range(n_dseq) if E >> j & 1)
        keepable = np.zeros(nphi, dtype=bool)
        for i, rows in enumerate(in_phi):
            keeps = np.ones(nphi, dtype=bool)
            for j, inside in enumerate(rows):
                if inside is None or (E >> j) & 1:
                    continue
                keeps &= inside
            keepable |= keeps
            min_e[i] = np.where(keeps, np.minimum(min_e[i], mu_e), min_e[i])
            # (3): sigma keeps phi|E iff Fail(sigma) is a subset of E; in particular it keeps
            # phi | Fail(sigma), and Fail(sigma) is the least excuse event that works for sigma.
            fail_sub = (fail_masks[i] & (full_e ^ np.uint64(E))) == 0
            least_ok[i] &= (keeps == fail_sub)
        lhs = np.where(keepable, np.minimum(lhs, mu_e), lhs)
    c["commitments"] += nphi
    c["(commitment,strategy)_pairs"] += nphi * len(strats)
    c["(commitment,excuse_event)_pairs"] += nphi * (1 << n_dseq)
    bad = np.nonzero(lhs != rstar)[0]
    if len(bad):
        j = int(bad[0])
        add_cex(res, {"what": "(1) min mu(E) != r*", "label": label, "phi": int(ph[j]),
                      "lhs": int(lhs[j]), "rstar": int(rstar[j])})
    for i in range(len(strats)):
        bad = np.nonzero(min_e[i] != risks[i])[0]
        if len(bad):
            add_cex(res, {"what": "(2) per-strategy", "label": label, "phi": int(ph[int(bad[0])]),
                          "strategy": i})
        if not least_ok[i].all():
            add_cex(res, {"what": "(3) Prop 4.9(b)", "label": label, "strategy": i})


def strategy_bits(arena: Arena, s: int, T: int, idx: dict[Segment, int],
                  dseq_idx: dict[tuple[int, ...], int]) -> list[list[int]]:
    out = []
    for fs in strategy_fragsets(arena, s, T):
        bits = [-1] * len(dseq_idx)
        for frag in fs:
            bits[dseq_idx[nature_moves(frag)]] = idx[frag]
        out.append(bits)
    return out


NU2 = [(1, 1), (1, 2), (1, 3), (9, 1), (2, 3)]
NU3 = [(1, 1, 1), (3, 2, 1), (2, 1, 1), (8, 1, 1)]


def w_thm47_iid(job: tuple) -> dict[str, Any]:
    """Exogenous nature, i.i.d. moves, every move always available.  Commitments are
    arbitrary sets of segments; for those the arena matters only through its (a, d)-paths,
    so a single-state arena covers every arena with these numbers of actions and moves."""
    nA, nD, T, nsample, nu = job
    res = new_result()
    rng = random.Random(SEED + 47 + 1000 * nA + 100 * nD + T)
    arena = Arena(1, nA, nD, [list(range(nD))], [[[0] * nD for _ in range(nA)]])
    U = segments(arena, 0, T)
    idx = {x: i for i, x in enumerate(U)}
    dseqs = list(product(range(nD), repeat=T))
    dseq_idx = {q: i for i, q in enumerate(dseqs)}
    strats = strategy_bits(arena, 0, T, idx, dseq_idx)
    ph = all_phis(len(U)) if len(U) <= 16 else random_phis(rng, len(U), nsample)
    mu_w = []
    for q in dseqs:
        w = 1
        for d in q:
            w *= nu[d]
        mu_w.append(w)
    res["counts"]["instances(arena,nu)"] += 1
    res["counts"]["strategies"] += len(strats)
    duality_core(strats, len(dseqs), mu_w, ph, res, {"nA": nA, "nD": nD, "T": T, "nu": nu})
    return res


def outcome_phis(arena: Arena, s: int, T: int, U: list[Segment],
                 rng: random.Random, nsample: int) -> np.ndarray:
    """Outcome commitments (sets of state sequences) as bitmasks over the segment universe."""
    seqs = sorted({states_of(x) for x in U})
    seg_of_seq = {q: 0 for q in seqs}
    for i, x in enumerate(U):
        seg_of_seq[states_of(x)] |= 1 << i
    cls = [seg_of_seq[q] for q in seqs]
    n = len(cls)
    if n <= 12:
        subsets: Iterable[int] = range(1 << n)
    else:
        subsets = [rng.getrandbits(n) for _ in range(nsample)]
    out = []
    for sub in subsets:
        m = 0
        for j in range(n):
            if sub >> j & 1:
                m |= cls[j]
        out.append(m)
    return np.array(out, dtype=np.uint64)


def w_thm47_outcome(job: tuple) -> dict[str, Any]:
    """Exogenous i.i.d. nature on explicit arenas with every move always available; outcome
    commitments (all sets of state sequences) plus random general commitments."""
    spec, T, nsample = job
    res = new_result()
    rng = random.Random(SEED + 470)
    nD = spec[3]
    dseqs = list(product(range(nD), repeat=T))
    dseq_idx = {q: i for i, q in enumerate(dseqs)}
    nus = NU2 if nD == 2 else NU3
    for arena in arena_stream(spec):
        res["counts"]["arenas"] += 1
        for s in range(arena.nS):
            U = segments(arena, s, T)
            idx = {x: i for i, x in enumerate(U)}
            strats = strategy_bits(arena, s, T, idx, dseq_idx)
            ph = outcome_phis(arena, s, T, U, rng, nsample)
            if nsample:
                ph = np.concatenate([ph, random_phis(rng, len(U), nsample)])
            nu = nus[rng.randrange(len(nus))]
            mu_w = []
            for q in dseqs:
                w = 1
                for d in q:
                    w *= nu[d]
                mu_w.append(w)
            res["counts"]["instances(arena,s,nu)"] += 1
            res["counts"]["strategies"] += len(strats)
            duality_core(strats, len(dseqs), mu_w, ph, res,
                         {"arena": arena_repr(arena), "s": s, "T": T, "nu": nu})
    return res


def w_thm47_markov(job: tuple) -> dict[str, Any]:
    """Exogenous nature of the product form of section 1.1: S = X x Z, z moves by nature's
    moves alone, Av and nu depend on z only.  Random instances (seeded); all outcome
    commitments when there are at most 12 state sequences, random ones otherwise."""
    nX, nZ, nA, nD, T, n, seed = job
    res = new_result()
    rng = random.Random(seed)
    dseqs = list(product(range(nD), repeat=T))
    dseq_idx = {q: i for i, q in enumerate(dseqs)}
    subsets = nonempty_subsets(range(nD))
    for _ in range(n):
        avz = [subsets[rng.randrange(len(subsets))] for _ in range(nZ)]
        g = [[rng.randrange(nZ) for _ in range(nD)] for _ in range(nZ)]
        nu = [[rng.choice((1, 1, 2, 3)) if d in avz[z] else 0 for d in range(nD)] for z in range(nZ)]
        den = 1
        for z in range(nZ):
            den *= sum(nu[z])
        nS = nX * nZ
        f = [[[0] * nD for _ in range(nA)] for _ in range(nS)]
        av = []
        for x in range(nX):
            for z in range(nZ):
                st = x * nZ + z
                av.append(list(avz[z]))
                for a in range(nA):
                    for d in range(nD):
                        f[st][a][d] = rng.randrange(nX) * nZ + g[z][d]
        arena = Arena(nS, nA, nD, av, f)
        s = rng.randrange(nS)
        z0 = s % nZ
        # law of nature's next T moves from z0, with common denominator prod_z sum(nu[z]) ** T
        mu_w = []
        for q in dseqs:
            z = z0
            w = 1
            for d in q:
                tot = sum(nu[z])
                w *= nu[z][d] * (den // tot)
                z = g[z][d]
            mu_w.append(w)
        U = segments(arena, s, T)
        idx = {x: i for i, x in enumerate(U)}
        strats = strategy_bits(arena, s, T, idx, dseq_idx)
        # exogeneity: every strategy faces the same set of available move sequences = supp(mu)
        supp = [j for j, w in enumerate(mu_w) if w > 0]
        for bits in strats:
            if [j for j, b in enumerate(bits) if b >= 0] != supp:
                add_cex(res, {"what": "not exogenous (tooling error)"})
        ph = np.concatenate([outcome_phis(arena, s, T, U, rng, 300),
                             random_phis(rng, len(U), 300)])
        res["counts"]["instances(arena,s,nu)"] += 1
        res["counts"]["strategies"] += len(strats)
        duality_core(strats, len(dseqs), mu_w, ph, res,
                     {"arena": arena_repr(arena), "s": s, "T": T, "nu": nu})
    return res


def check_thm47(quick: bool) -> dict[str, Any]:
    jobs_iid = []
    for (nA, nD, T, ns) in [(1, 2, 1, 0), (2, 2, 1, 0), (3, 2, 1, 0), (2, 3, 1, 0), (3, 3, 1, 0),
                            (1, 2, 2, 0), (2, 2, 2, 0), (1, 2, 3, 0), (1, 3, 2, 0),
                            (3, 2, 2, 3000), (2, 3, 2, 3000), (2, 2, 3, 2000)]:
        for nu in (NU2 if nD == 2 else NU3):
            if quick and ns:
                ns = 300
            jobs_iid.append((nA, nD, T, ns, nu))
    r1 = run_parallel(w_thm47_iid, jobs_iid)
    jobs_out = [(sp, 1, 0) for sp in specs_all(2, 2, 2, forced=(0, 1))]
    jobs_out += [(sp, 2, 0) for sp in specs_all(2, 2, 2, forced=(0, 1))]
    jobs_out += [(sp, 2, 0) for sp in specs_all(3, 1, 2, forced=(0, 1))]
    jobs_out += [(sp, 3, 0) for sp in specs_all(2, 1, 2, forced=(0, 1))]
    jobs_out += [(sp, 2, 200) for sp in specs_rand(3, 2, 2, 200 if quick else 2000, forced=(0, 1), tag=12)]
    jobs_out += [(sp, 2, 200) for sp in specs_rand(3, 2, 3, 60 if quick else 600, forced=(0, 1, 2), tag=13)]
    jobs_out += [(sp, 3, 200) for sp in specs_rand(2, 2, 2, 30 if quick else 256, forced=(0, 1), tag=14)]
    r2 = run_parallel(w_thm47_outcome, jobs_out)
    per = 20 if quick else 150
    jobs_m = [(2, 2, 2, 2, 2, per, SEED + 4700 + i) for i in range(NPROC)]
    jobs_m += [(2, 2, 2, 3, 2, per, SEED + 4800 + i) for i in range(NPROC)]
    jobs_m += [(2, 2, 2, 2, 3, max(2, per // 5), SEED + 4900 + i) for i in range(NPROC)]
    r3 = run_parallel(w_thm47_markov, jobs_m)
    out = merge([r1, r2, r3])
    return out


# --------------------------------------------------------------------------------------
# Proposition 4.11 (conduct-excuse correspondence)
# --------------------------------------------------------------------------------------

def w_prop411(job: tuple) -> dict[str, Any]:
    spec, T, nsample = job
    res = new_result()
    c = res["counts"]
    rng = random.Random(SEED + 411)
    nD = spec[3]
    for arena in arena_stream(spec):
        c["arenas"] += 1
        nS, nA = arena.nS, arena.nA
        memoG: dict = {}
        for dprime in nonempty_subsets(range(nD)):
            if not arena.can_restrict(dprime):
                continue
            R = arena.restrict(dprime)
            dp = set(dprime)
            memoR: dict = {}
            for s in range(nS):
                U = segments(arena, s, T)
                idx = {x: i for i, x in enumerate(U)}
                nb = len(U)
                Gs = strategy_fragsets(arena, s, T, memoG)
                if nb <= 16:
                    ph = all_phis(nb)
                else:
                    seeds = [mask_of(fs, idx) for fs in strategy_fragsets(R, s, T, memoR)]
                    rng.shuffle(seeds)
                    ph = random_phis(rng, nb, nsample, seeds=seeds[:40])
                nphi = len(ph)
                # Win' for every prefix of the restricted arena, for all commitments at once
                win: dict[Segment, np.ndarray] = {}
                SA = arena if MUTATE_411_FULL_ARENA else R      # arena used for "safe"

                def solve(prefix: Segment, left: int) -> np.ndarray:
                    if left == 0:
                        w = has_bit(ph, idx[prefix])
                    else:
                        cur = prefix[-1]
                        w = np.zeros(nphi, dtype=bool)
                        for a in range(nA):
                            ok = np.ones(nphi, dtype=bool)
                            for d in SA.av[cur]:
                                ok &= solve(prefix + (a, d, SA.f[cur][a][d]), left - 1)
                            w |= ok
                    win[prefix] = w
                    return w

                root_win = solve((s,), T)
                if MUTATE_411_FULL_ARENA:
                    # keep the proposition's own hypothesis (phi sure-keepable in G \ D')
                    root_win = np.array([sure_keepable_minimax(
                        R, s, T, lambda g, m=int(m): bool(m >> idx[g] & 1)) for m in ph], dtype=bool)

                def safe(prefix: Segment, a: int) -> np.ndarray:
                    cur = prefix[-1]
                    ok = np.ones(nphi, dtype=bool)
                    for d in SA.av[cur]:
                        ok &= win[prefix + (a, d, SA.f[cur][a][d])]
                    return ok

                c["cases(arena,D',s)"] += 1
                c["commitments"] += nphi
                c["commitments_meeting_hypothesis"] += int(root_win.sum())
                diff_outside_hyp = np.zeros(nphi, dtype=bool)
                for fs in Gs:
                    c["strategies"] += 1
                    # sigma surely keeps phi | E_D' in G (Definition 4.1)
                    k_def = np.ones(nphi, dtype=bool)
                    for frag in fs:
                        if not dp.intersection(nature_moves(frag)):
                            k_def &= has_bit(ph, idx[frag])
                    # sigma surely keeps kappa in G: at every consistent prefix with no D' move
                    # so far, the action is safe in G \ D' (anything goes where no safe move
                    # exists, i.e. at prefixes outside Win').
                    k_kap = np.ones(nphi, dtype=bool)
                    seen = set()
                    for frag in fs:
                        for i in range(T):
                            prefix = frag[:3 * i + 1]
                            if prefix in seen:
                                continue
                            seen.add(prefix)
                            if dp.intersection(nature_moves(prefix)):
                                continue
                            k_kap &= (~win[prefix]) | safe(prefix, frag[3 * i + 1])
                    bad = (k_def != k_kap)
                    diff_outside_hyp |= bad & ~root_win
                    bad &= root_win
                    if bad.any():
                        j = int(np.nonzero(bad)[0][0])
                        add_cex(res, {"arena": arena_repr(arena), "Dprime": list(dprime), "s": s,
                                      "T": T, "phi_segments": [U[b] for b in range(nb) if int(ph[j]) >> b & 1],
                                      "strategy": sorted(fs), "keeps_defeasible": bool(k_def[j]),
                                      "keeps_kappa": bool(k_kap[j])})
                c["commitments_outside_hypothesis_where_equivalence_fails"] += int(diff_outside_hyp.sum())
    return res


def check_prop411(quick: bool) -> dict[str, Any]:
    jobs = []
    for T in (1, 2):
        jobs += [(sp, T, 0) for sp in specs_all(2, 2, 2)]
        jobs += [(sp, T, 0) for sp in specs_all(1, 2, 2)]
    jobs += [(sp, 1, 0) for sp in specs_all(2, 2, 3)]
    jobs += [(sp, 1, 0) for sp in specs_all(2, 3, 2)]
    jobs += [(sp, 2, 300) for sp in specs_rand(2, 2, 3, 300 if quick else 3000, tag=15)]
    jobs += [(sp, 2, 300) for sp in specs_rand(2, 3, 2, 100 if quick else 576, tag=16)]
    jobs += [(sp, 3, 300) for sp in specs_rand(2, 2, 2, 60 if quick else 576, tag=17)]
    jobs += [(sp, 2, 0) for sp in specs_rand(3, 2, 2, 300 if quick else 3000, tag=18)]
    jobs += [(sp, 3, 300) for sp in specs_rand(3, 2, 2, 30 if quick else 300, tag=19)]
    return run_parallel(w_prop411, jobs)


# --------------------------------------------------------------------------------------
# Proposition 6.1 (satisfiable / individually realizable / jointly realizable)
# --------------------------------------------------------------------------------------

def commitment_family(nS: int, Ts: Sequence[int]) -> list[tuple[str, tuple[int, ...], int]]:
    out = []
    for T in Ts:
        for G in nonempty_subsets(range(nS)):
            if len(G) < nS:
                out.append(("reach", G, T))
                out.append(("maint", G, T))
    return out


def kept_fn(com: tuple[str, tuple[int, ...], int]) -> Callable[[Segment], bool]:
    kind, G, T = com
    return reach(G, T) if kind == "reach" else maint(G, T)


def sij(arena: Arena, s: int, coms: Sequence[tuple[str, tuple[int, ...], int]],
        memo: dict) -> tuple[bool, bool, bool]:
    """S, I, J of Proposition 6.1 for a register of commitments all made now at s, by brute
    force over strategies (window = the longest horizon; a shorter commitment is judged on
    the corresponding prefix of the fragment)."""
    Tm = max(c[2] for c in coms)
    fns = [kept_fn(c) for c in coms]
    strat = strategy_fragsets(arena, s, Tm, memo)
    S = any(all(fn(frag) for fn in fns) for fs in strat for frag in fs)
    indiv = all(any(all(fn(frag) for frag in fs) for fs in strat) for fn in fns)
    J = any(all(fn(frag) for frag in fs for fn in fns) for fs in strat)
    return S, indiv, J


def w_prop61(job: tuple) -> dict[str, Any]:
    spec, Ts = job
    res = new_result()
    c = res["counts"]
    nS = spec[1]
    fam = commitment_family(nS, Ts)
    for arena in arena_stream(spec):
        c["arenas"] += 1
        memo: dict = {}
        for s in range(nS):
            for i in range(len(fam)):
                for j in range(i, len(fam)):
                    S, indiv, J = sij(arena, s, (fam[i], fam[j]), memo)
                    c["registers"] += 1
                    c[f"S={int(S)} I={int(indiv)} J={int(J)}"] += 1
                    if J and not (S and indiv):
                        add_cex(res, {"arena": arena_repr(arena), "s": s,
                                      "register": [fam[i], fam[j]], "S": S, "I": indiv, "J": J})
                    # cross-check J against backward induction
                    f1, f2 = kept_fn(fam[i]), kept_fn(fam[j])
                    Tm = max(fam[i][2], fam[j][2])
                    if J != sure_keepable_minimax(arena, s, Tm, lambda g: f1(g) and f2(g)):
                        add_cex(res, {"what": "J brute != minimax", "arena": arena_repr(arena)})
    return res


def prop61_examples() -> dict[str, Any]:
    """The three separating examples in the proof of Proposition 6.1, built explicitly."""
    res = new_result()
    c = res["counts"]
    memo: dict = {}
    # (1) I without S: two jobs each needing the only slot.  States: 0 start, 1 job-1 done,
    # 2 job-2 done (absorbing).  One step; the action chooses the job; nature has one move.
    f = [[[1], [2]], [[1], [1]], [[2], [2]]]
    a1 = Arena(3, 2, 1, [[0]] * 3, f)
    got = sij(a1, 0, (("reach", (1,), 1), ("reach", (2,), 1)), {})
    c["examples"] += 1
    if got != (False, True, False):
        add_cex(res, {"example": "I without S", "S,I,J": got})
    # (2) S without I: a reach commitment in a stall world (Theorem 3.2).
    f = [[[0, 1]], [[1, 1]]]
    a2 = Arena(2, 1, 2, [[0, 1], [0, 1]], f)           # move 0 = stall, move 1 = progress
    got = sij(a2, 0, (("reach", (1,), 2),), {})
    c["examples"] += 1
    if got != (True, False, False):
        add_cex(res, {"example": "S without I", "S,I,J": got})
    # (3) I and S without J: two unit jobs both due in two steps; nature may stall one step in
    # any two.  State = (job-1 done, job-2 done, stall allowed now); action = which job to
    # work on; move 0 = no stall, move 1 = stall (available only if allowed).
    def enc(d1: int, d2: int, ok: int) -> int:
        return d1 * 4 + d2 * 2 + ok
    f = [[[0, 0] for _ in range(2)] for _ in range(8)]
    av = [[0]] * 8
    av = [list(x) for x in av]
    for d1 in (0, 1):
        for d2 in (0, 1):
            for ok in (0, 1):
                st = enc(d1, d2, ok)
                av[st] = [0, 1] if ok else [0]
                for a in (0, 1):
                    n1, n2 = (1, d2) if a == 0 else (d1, 1)
                    f[st][a][0] = enc(n1, n2, 1)          # worked; a stall is allowed again
                    f[st][a][1] = enc(d1, d2, 0)          # stalled; no stall next step
    a3 = Arena(8, 2, 2, av, f)
    done1 = tuple(enc(1, d2, ok) for d2 in (0, 1) for ok in (0, 1))
    done2 = tuple(enc(d1, 1, ok) for d1 in (0, 1) for ok in (0, 1))
    got = sij(a3, enc(0, 0, 1), (("reach", done1, 2), ("reach", done2, 2)), {})
    c["examples"] += 1
    if got != (True, True, False):
        add_cex(res, {"example": "I and S without J", "S,I,J": got})
    return res


def check_prop61(quick: bool) -> dict[str, Any]:
    jobs = [(sp, (1, 2)) for sp in specs_all(2, 2, 2)]
    jobs += [(sp, (1, 2, 3)) for sp in specs_all(2, 1, 2)]
    jobs += [(sp, (1, 2)) for sp in specs_rand(2, 2, 3, 300 if quick else 3000, tag=20)]
    jobs += [(sp, (1, 2)) for sp in specs_rand(3, 2, 2, 150 if quick else 1500, tag=21)]
    jobs += [(sp, (2, 3)) for sp in specs_rand(2, 2, 2, 100 if quick else 576, tag=22)]
    r = run_parallel(w_prop61, jobs)
    out = merge([r, prop61_examples()])
    # the statement also asserts that the non-implications are witnessed
    needed = ["S=1 I=1 J=1", "S=1 I=1 J=0", "S=1 I=0 J=0", "S=0 I=1 J=0", "S=0 I=0 J=0"]
    for k in needed:
        if out["counts"].get(k, 0) == 0:
            add_cex(out, {"what": f"combination {k} never observed"})
    for k in ["S=0 I=0 J=1", "S=1 I=0 J=1", "S=0 I=1 J=1"]:
        if out["counts"].get(k, 0):
            add_cex(out, {"what": f"impossible combination {k} observed"})
    return out


# --------------------------------------------------------------------------------------
# Proposition 6.2(c): the reduction from directed Hamiltonian circuit
# --------------------------------------------------------------------------------------

def w_prop62c(job: tuple) -> dict[str, Any]:
    """States: the vertices, a copy u' of u = 0 (index n) and a sink x (index n + 1); nature
    has a single move.  Action a != u is 'go to a', action u is 'go to u''.  Register:
    Reach_{n-1}({w}) for each w != u and Reach_n({u'}).  Claim: the register is jointly
    keepable from u iff the digraph has a Hamiltonian circuit."""
    from itertools import permutations
    n, nsample, shard = job
    res = new_result()
    c = res["counts"]
    pairs = [(v, w) for v in range(n) for w in range(n) if v != w]
    rng = random.Random(SEED + 62 + shard[1])
    if nsample:
        masks: Iterable[int] = (rng.getrandbits(len(pairs)) | (rng.getrandbits(len(pairs)) if rng.random() < 0.5 else 0)
                                for _ in range(nsample))
    else:
        masks = (m for m in range(1 << len(pairs)) if m % shard[0] == shard[1])
    up, sink = n, n + 1
    for mask in masks:
        E = {pairs[i] for i in range(len(pairs)) if mask >> i & 1}
        f = [[[sink] for _ in range(n)] for _ in range(n + 2)]
        for v in range(n):
            for a in range(n):
                if a != 0 and (v, a) in E:
                    f[v][a][0] = a
                elif a == 0 and (v, 0) in E:
                    f[v][a][0] = up
        for a in range(n):
            f[up][a][0] = up
        arena = Arena(n + 2, n, 1, [[0]] * (n + 2), f)
        fns = [reach([w], n - 1) for w in range(1, n)] + [reach([up], n)]
        joint = sure_keepable_minimax(arena, 0, n, lambda g: all(fn(g) for fn in fns))
        ham = any(all((cyc[i], cyc[(i + 1) % n]) in E for i in range(n))
                  for cyc in ((0,) + p for p in permutations(range(1, n))))
        c["digraphs"] += 1
        c["digraphs_with_a_Hamiltonian_circuit"] += ham
        if joint != ham:
            add_cex(res, {"n": n, "edges": sorted(E), "jointly_keepable": joint, "hamiltonian": ham})
    return res


def check_prop62c(quick: bool) -> dict[str, Any]:
    jobs = [(2, 0, (1, 0)), (3, 0, (1, 0))]
    jobs += [(4, 0, sh) for sh in shards(NPROC)]
    jobs += [(5, 300 if quick else 4000, (NPROC, r)) for r in range(NPROC)]
    return run_parallel(w_prop62c, jobs)


# --------------------------------------------------------------------------------------
# driver
# --------------------------------------------------------------------------------------

def check_thm32_control(quick: bool) -> dict[str, Any]:
    jobs = [(sp, 2) for sp in specs_all(2, 2, 2)]
    return run_parallel(w_thm32_control, jobs)


CHECKS: list[tuple[str, Callable[[bool], dict[str, Any]]]] = [
    ("A-Prop2.2 (tooling cross-check: brute force = backward induction = W_T)", check_prop22),
    ("A-Thm3.2 (stall form)", check_thm32),
    ("A-Thm3.2-control (hypothesis is not idle)", check_thm32_control),
    ("A-Thm3.4 (unbounded form)", check_thm34),
    ("A-Thm4.2 (restriction)", check_thm42),
    ("A-Cor4.5 (budgeted excuses) ", check_cor45),
    ("A-Prop4.6 (sufficient excuse classes; Cor 4.4)", check_prop46),
    ("A-Thm4.7 (excuse-risk duality) + Prop4.9(b)", check_thm47),
    ("A-Prop4.9(a) (action-dependent excuse)", check_prop49a),
    ("A-Prop4.11 (conduct-excuse correspondence)", check_prop411),
    ("A-Prop6.1 (S / I / J)", check_prop61),
    ("A-Prop6.2(c) (Hamiltonian-circuit reduction)", check_prop62c),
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
                     "counts": dict(sorted(r["counts"].items())), "counterexamples": r["cex"]}
        print(f"[{'FAIL' if bad else 'ok'}] {name}  ({dt:.1f}s)")
        for k, v in sorted(r["counts"].items()):
            print(f"       {k}: {v}")
        for cx in r["cex"]:
            print(f"       COUNTEREXAMPLE: {json.dumps(cx, default=str)}")
        sys.stdout.flush()
    suffix = "_quick" if quick else ""
    if not only:
        path = os.path.join(HERE, f"results_plan_a{suffix}.json")
        with open(path, "w") as fh:
            json.dump(out, fh, indent=1, default=str)
        print(f"wrote {path}")
    return 1 if total_bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
