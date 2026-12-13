"""Plan A model, written from the definitions in plan-a/note.md (sections 1-4).

Independent of plan-a/sim: nothing is imported or copied from there.

Objects
-------
Arena (Definition 1.1): finite S, A, D, availability Av(s), deterministic f(s, a, d).
The agent moves first, nature second (knowing the agent's action).

Segment / fragment (Definition 1.2): a tuple (s0, a0, d0, s1, a1, d1, ..., sT) with
d_i in Av(s_i) and s_{i+1} = f(s_i, a_i, d_i).  A commitment with horizon T is a set of
segments.

Strategy: a pure map from histories to actions.  Within a window of T steps from s a
strategy is represented in *reduced form* by the set of fragments consistent with it (one
fragment for every sequence of available nature moves).  Two reduced strategies are equal
iff their fragment sets are equal, because fragments record the actions taken.

Two independent decision procedures are provided for "sure-keepable" (Definition 2.1):
brute force over all reduced strategies, and backward induction (Proposition 2.2).  The
checks use the brute-force one for the statements and the other as a cross-check.
"""
from __future__ import annotations

from itertools import product
from typing import Callable, Iterable, Iterator, Sequence

Segment = tuple[int, ...]


class Arena:
    """A commitment arena without the initial state (checks quantify over states)."""

    __slots__ = ("nS", "nA", "nD", "av", "f")

    def __init__(self, nS: int, nA: int, nD: int,
                 av: Sequence[Sequence[int]], f: Sequence[Sequence[Sequence[int]]]) -> None:
        self.nS = nS
        self.nA = nA
        self.nD = nD
        self.av: tuple[tuple[int, ...], ...] = tuple(tuple(sorted(x)) for x in av)
        self.f: tuple[tuple[tuple[int, ...], ...], ...] = tuple(
            tuple(tuple(row) for row in fs) for fs in f)
        for s in range(nS):
            if not self.av[s]:
                raise ValueError("Av(s) must be nonempty")

    def restrict(self, dprime: Iterable[int]) -> "Arena":
        """The restricted arena G \\ D' of Definition 4.1 (raises if some Av becomes empty)."""
        dp = set(dprime)
        return Arena(self.nS, self.nA, self.nD,
                     [[d for d in self.av[s] if d not in dp] for s in range(self.nS)], self.f)

    def can_restrict(self, dprime: Iterable[int]) -> bool:
        dp = set(dprime)
        return all(any(d not in dp for d in self.av[s]) for s in range(self.nS))

    def key(self) -> tuple:
        return (self.nS, self.nA, self.nD, self.av, self.f)


# --------------------------------------------------------------------------------------
# enumeration of arenas
# --------------------------------------------------------------------------------------

def nonempty_subsets(items: Sequence[int]) -> list[tuple[int, ...]]:
    out: list[tuple[int, ...]] = []
    n = len(items)
    for mask in range(1, 1 << n):
        out.append(tuple(items[i] for i in range(n) if mask >> i & 1))
    return out


def all_subsets(items: Sequence[int]) -> list[tuple[int, ...]]:
    return [()] + nonempty_subsets(items)


def enumerate_arenas(nS: int, nA: int, nD: int,
                     forced: Sequence[int] = (), stall: int | None = None,
                     shard: tuple[int, int] | None = None) -> Iterator[Arena]:
    """All arenas with the given sizes, in canonical form.

    f(s, a, d) is only varied for d in Av(s); for unavailable d it is set to s (it is never
    used).  `forced` lists moves that must be available at every state.  If `stall` is given,
    that move is forced available and f(s, a, stall) = s (Definition 3.1).
    `shard = (mod, rem)` keeps the arenas whose option index for state 0 is rem modulo mod
    (used to split the enumeration across processes; the shards partition the full set).
    """
    forced_set = set(forced)
    if stall is not None:
        forced_set.add(stall)
    free = [d for d in range(nD) if d not in forced_set]
    av_options = [tuple(sorted(forced_set | set(sub))) for sub in all_subsets(free)]
    av_options = [a for a in av_options if a]
    per_state: list[list[tuple[tuple[int, ...], tuple[tuple[int, ...], ...]]]] = []
    for s in range(nS):
        opts = []
        for av in av_options:
            slots = [(a, d) for a in range(nA) for d in av if d != stall]
            for vals in product(range(nS), repeat=len(slots)):
                fs = [[s] * nD for _ in range(nA)]
                for (a, d), v in zip(slots, vals):
                    fs[a][d] = v
                opts.append((av, tuple(tuple(r) for r in fs)))
        per_state.append(opts)
    if shard is not None:
        mod, rem = shard
        per_state[0] = [o for i, o in enumerate(per_state[0]) if i % mod == rem]
    for combo in product(*per_state):
        yield Arena(nS, nA, nD, [c[0] for c in combo], [c[1] for c in combo])


def count_arenas(nS: int, nA: int, nD: int,
                 forced: Sequence[int] = (), stall: int | None = None) -> int:
    forced_set = set(forced)
    if stall is not None:
        forced_set.add(stall)
    free = [d for d in range(nD) if d not in forced_set]
    per_state = 0
    for sub in all_subsets(free):
        av = forced_set | set(sub)
        if not av:
            continue
        slots = nA * len([d for d in av if d != stall])
        per_state += nS ** slots
    return per_state ** nS


def random_arena(rng, nS: int, nA: int, nD: int,
                 forced: Sequence[int] = (), stall: int | None = None) -> Arena:
    forced_set = set(forced)
    if stall is not None:
        forced_set.add(stall)
    av = []
    f = []
    for s in range(nS):
        while True:
            cur = set(forced_set) | {d for d in range(nD) if rng.random() < 0.6}
            if cur:
                break
        av.append(sorted(cur))
        fs = [[rng.randrange(nS) for _ in range(nD)] for _ in range(nA)]
        for a in range(nA):
            for d in range(nD):
                if d not in cur or d == stall:
                    fs[a][d] = s
        f.append(fs)
    return Arena(nS, nA, nD, av, f)


# --------------------------------------------------------------------------------------
# segments and strategies
# --------------------------------------------------------------------------------------

def segments(arena: Arena, s: int, T: int) -> list[Segment]:
    """All T-step segments of the arena that start at s (any actions, available moves)."""
    out: list[Segment] = [(s,)]
    for _ in range(T):
        nxt: list[Segment] = []
        for seg in out:
            cur = seg[-1]
            for a in range(arena.nA):
                for d in arena.av[cur]:
                    nxt.append(seg + (a, d, arena.f[cur][a][d]))
        out = nxt
    return out


def strategy_fragsets(arena: Arena, s: int, T: int,
                      _memo: dict | None = None) -> list[frozenset[Segment]]:
    """Every reduced pure strategy for T steps from s, as its set of consistent fragments.

    A strategy may depend on the whole history; the recursion below builds, for every first
    action a, an independent choice of continuation strategy after each available reply d.
    """
    memo: dict = {} if _memo is None else _memo
    key = (s, T)
    if key in memo:
        return memo[key]
    if T == 0:
        res = [frozenset({(s,)})]
        memo[key] = res
        return res
    res = []
    for a in range(arena.nA):
        branches = []
        for d in arena.av[s]:
            s2 = arena.f[s][a][d]
            subs = strategy_fragsets(arena, s2, T - 1, memo)
            head = (s, a, d)
            branches.append([frozenset(head + frag for frag in sub) for sub in subs])
        for combo in product(*branches):
            res.append(frozenset().union(*combo))
    memo[key] = res
    return res


def strategy_function(fragset: Iterable[Segment]) -> dict[Segment, int]:
    """The map history-prefix -> action encoded by a reduced strategy."""
    fn: dict[Segment, int] = {}
    for frag in fragset:
        T = (len(frag) - 1) // 3
        for i in range(T):
            prefix = frag[:3 * i + 1]
            act = frag[3 * i + 1]
            if fn.setdefault(prefix, act) != act:
                raise AssertionError("not a strategy: two actions at one history")
    return fn


def play(arena: Arena, s: int, T: int, fn: dict[Segment, int], default: int = 0) -> frozenset[Segment]:
    """All T-step fragments from s consistent with the strategy function fn in `arena`.

    Histories on which fn is undefined get `default` (does not happen when fn comes from a
    strategy of an arena with at least the same moves)."""
    out: list[Segment] = [(s,)]
    for _ in range(T):
        nxt: list[Segment] = []
        for seg in out:
            cur = seg[-1]
            a = fn.get(seg, default)
            for d in arena.av[cur]:
                nxt.append(seg + (a, d, arena.f[cur][a][d]))
        out = nxt
    return frozenset(out)


def nature_moves(seg: Segment) -> tuple[int, ...]:
    return seg[2::3]


def actions_of(seg: Segment) -> tuple[int, ...]:
    return seg[1::3]


def states_of(seg: Segment) -> tuple[int, ...]:
    return seg[0::3]


# --------------------------------------------------------------------------------------
# sure-keepability: brute force and backward induction
# --------------------------------------------------------------------------------------

def sure_keepable_bruteforce(arena: Arena, s: int, T: int,
                             kept: Callable[[Segment], bool]) -> bool:
    """Definition 2.1 read literally: some strategy has all its consistent fragments kept."""
    for fs in strategy_fragsets(arena, s, T):
        if all(kept(frag) for frag in fs):
            return True
    return False


def sure_keepable_minimax(arena: Arena, s: int, T: int,
                          kept: Callable[[Segment], bool]) -> bool:
    """Backward induction on the tree of continuations (Proposition 2.2(b))."""

    def win(prefix: Segment, left: int) -> bool:
        if left == 0:
            return kept(prefix)
        cur = prefix[-1]
        for a in range(arena.nA):
            if all(win(prefix + (a, d, arena.f[cur][a][d]), left - 1) for d in arena.av[cur]):
                return True
        return False

    return win((s,), T)


def win_prefixes(arena: Arena, s: int, T: int,
                 kept: Callable[[Segment], bool]) -> dict[Segment, bool]:
    """Win status of every prefix (configuration) of the T-step game from s."""
    table: dict[Segment, bool] = {}

    def win(prefix: Segment, left: int) -> bool:
        if left == 0:
            r = kept(prefix)
        else:
            cur = prefix[-1]
            r = False
            for a in range(arena.nA):
                ok = True
                for d in arena.av[cur]:
                    # evaluate all children so that the table is complete
                    if not win(prefix + (a, d, arena.f[cur][a][d]), left - 1):
                        ok = False
                if ok:
                    r = True
        table[prefix] = r
        return r

    win((s,), T)
    return table


# --------------------------------------------------------------------------------------
# standard commitments
# --------------------------------------------------------------------------------------

def reach(G: Iterable[int], T: int) -> Callable[[Segment], bool]:
    Gs = frozenset(G)

    def kept(seg: Segment) -> bool:
        return any(x in Gs for x in seg[0:3 * T + 1:3])
    return kept


def maint(C: Iterable[int], T: int) -> Callable[[Segment], bool]:
    Cs = frozenset(C)

    def kept(seg: Segment) -> bool:
        return all(x in Cs for x in seg[0:3 * T + 1:3])
    return kept


def w_sets(arena: Arena, G: Iterable[int], T: int) -> list[frozenset[int]]:
    """W_0 = G, W_{j+1} = G u Cpre(W_j) (Proposition 2.2(a) / Corollary 4.4)."""
    Gs = frozenset(G)
    out = [Gs]
    for _ in range(T):
        prev = out[-1]
        cur = set(Gs)
        for s in range(arena.nS):
            for a in range(arena.nA):
                if all(arena.f[s][a][d] in prev for d in arena.av[s]):
                    cur.add(s)
                    break
        out.append(frozenset(cur))
    return out
