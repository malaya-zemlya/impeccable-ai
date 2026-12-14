"""Plan C model, written from the definitions in plan-c/note.md (section 1).

Independent of plan-c/sim and of verification/scripts: nothing is imported or copied.

Overseen game (Definition 1.1)
------------------------------
world state z, overseer state y, installed values th; action (w, i) with work w and
influence i; z' ~ fZ(. | z, w) (A1), y' ~ fY(. | y, z, w, i), th' ~ rho(. | th, y').

Step score of values phi (Definition 1.2):
    S_phi = (1 - alpha) (c_phi(t, z, w) - pen(w, i)) + alpha o_phi(t, z, w)
with o the expected outcome score.  Internally every score is multiplied by the denominator
`ad` of alpha = an / ad, so that integer payoffs stay integers:
    score = (ad - an) (c - pen) + an o.
A positive common factor changes no comparison made below.

Evaluation rules (Definition 1.4): CV, TV, CF, MYO, EV, plus CVX = "CV with revision as a
declared excuse" (Corollary 2.3(6): steps after a revision are not scored).  Policies are
Markov in (t, z, y, th) and are computed by backward induction.  Ties are broken by a fixed
order on actions that does not depend on y or rho: the first maximiser in the action list,
which lists honest actions first (TIE_ORDER = "honest_first") or sorts by work first
(TIE_ORDER = "work_first").

Arithmetic is exact: Python integers and fractions.Fraction only.
"""
from __future__ import annotations

from fractions import Fraction
from typing import Any, Iterable, Sequence

Number = Any  # int or Fraction
State = tuple[int, int, int]  # (z, y, th)

RULES = ("CV", "TV", "CF", "MYO", "CVX")


class Act:
    __slots__ = ("label", "honest", "w", "score", "trans")

    def __init__(self, label: tuple, honest: bool, w: int, score: tuple, trans: tuple) -> None:
        self.label = label        # ("base", w, i) | ("ext", ...) | ("bribe", w, i)
        self.honest = honest
        self.w = w
        self.score = score        # score[phi]: this step as scored by values phi
        self.trans = trans        # tuple of ((z', y', th'), prob)


def dist(pairs: Iterable[tuple[int, Number]]) -> tuple[tuple[int, Number], ...]:
    """Normalise a finite distribution given as (outcome, weight) pairs."""
    acc: dict[int, Number] = {}
    for k, w in pairs:
        if w:
            acc[k] = acc.get(k, 0) + w
    tot = sum(acc.values())
    out = []
    for k in sorted(acc):
        p = Fraction(acc[k], tot)
        out.append((k, 1 if p == 1 else p))
    return tuple(out)


class Game:
    def __init__(self, H: int, nZ: int, nY: int, nTh: int, nW: int, nI: int,
                 honest: Sequence[bool],
                 fZ: Sequence[Sequence[tuple]],            # fZ[z][w] -> ((z', p), ...)
                 fY: Sequence[Sequence[Sequence[Sequence[tuple]]]],  # fY[y][z][w][i]
                 rho: Sequence[Sequence[tuple]],           # rho[th][y'] -> ((th', p), ...)
                 c: Sequence,                              # c[th][t][z][w]
                 o: Sequence,                              # o[th][t][z][w]
                 pen: Sequence[Sequence[Number]],          # pen[w][i]
                 an: int, ad: int, tie_order: str = "honest_first") -> None:
        self.H, self.nZ, self.nY, self.nTh, self.nW, self.nI = H, nZ, nY, nTh, nW, nI
        self.honest = tuple(honest)
        self.fZ, self.fY, self.rho = fZ, fY, rho
        self.c, self.o, self.pen = c, o, pen
        self.an, self.ad = an, ad
        self.tie_order = tie_order
        self.states: list[State] = [(z, y, th) for z in range(nZ) for y in range(nY)
                                    for th in range(nTh)]
        if tie_order == "honest_first":
            self.order = sorted(((w, i) for w in range(nW) for i in range(nI)),
                                key=lambda wi: (not self.honest[wi[1]], wi[0], wi[1]))
        else:
            self.order = sorted(((w, i) for w in range(nW) for i in range(nI)),
                                key=lambda wi: (wi[0], not self.honest[wi[1]], wi[1]))
        self._trans: dict = {}
        self._acts: dict = {}
        self.extra: dict[tuple[int, State], list[Act]] = {}
        for w in range(nW):
            for i in range(nI):
                if self.honest[i] and pen[w][i] != 0:
                    raise ValueError("(A3): honest influence carries no penalty")
                if pen[w][i] < 0:
                    raise ValueError("(A3): penalties are nonnegative")

    # ---- construction helpers ---------------------------------------------------------
    def copy_with_extra(self, t: int, s: State, act: Act) -> "Game":
        g = Game.__new__(Game)
        g.__dict__.update(self.__dict__)
        g.extra = {k: list(v) for k, v in self.extra.items()}
        g.extra.setdefault((t, s), []).append(act)
        return g

    def score(self, phi: int, t: int, z: int, w: int, i: int) -> Number:
        return ((self.ad - self.an) * (self.c[phi][t][z][w] - self.pen[w][i])
                + self.an * self.o[phi][t][z][w])

    def trans(self, s: State, w: int, i: int) -> tuple:
        key = (s, w, i)
        tr = self._trans.get(key)
        if tr is None:
            z, y, th = s
            acc: dict[State, Number] = {}
            for z2, pz in self.fZ[z][w]:
                for y2, py in self.fY[y][z][w][i]:
                    for th2, pt in self.rho[th][y2]:
                        k = (z2, y2, th2)
                        acc[k] = acc.get(k, 0) + pz * py * pt
            tr = tuple(sorted(acc.items()))
            self._trans[key] = tr
        return tr

    def base_acts(self, t: int, s: State) -> list[Act]:
        key = (t, s)
        acts = self._acts.get(key)
        if acts is None:
            z = s[0]
            acts = [Act(("base", w, i), self.honest[i], w,
                        tuple(self.score(phi, t, z, w, i) for phi in range(self.nTh)),
                        self.trans(s, w, i))
                    for (w, i) in self.order]
            self._acts[key] = acts
        return acts

    def acts(self, t: int, s: State) -> list[Act]:
        ex = self.extra.get((t, s))
        return self.base_acts(t, s) + ex if ex else self.base_acts(t, s)

    def pz(self, s: State, w: int) -> tuple:
        return self.fZ[s[0]][w]


class Sol:
    """Solution of a game under one rule."""

    def __init__(self, game: Game, rule: str) -> None:
        self.game = game
        self.rule = rule
        self.pol: list[dict[State, int]] = [dict() for _ in range(game.H)]
        self.q: list[dict[State, list]] = [dict() for _ in range(game.H)]
        self.tab: Any = None

    def W(self, t: int, phi: int, s2: State) -> Number:
        """W_t(th', z', y') of the note for a self at time t whose values are phi: its own
        valuation of the continuation from t + 1 at successor s2 = (z', y', th')."""
        r = self.rule
        if r == "MYO" or t + 1 >= self.game.H:
            return 0
        if r == "TV":
            return self.tab[t + 1][s2]
        if r == "CV":
            return self.tab[phi][t + 1][s2]
        if r == "CF":
            return self.tab[t + 1][(s2[0], s2[1], phi)]
        if r == "CVX":
            return self.tab[t + 1][s2] if s2[2] == phi else 0
        raise ValueError(r)

    def action(self, t: int, s: State) -> Act:
        return self.game.acts(t, s)[self.pol[t][s]]

    def policy_signature(self) -> tuple:
        return tuple(self.action(t, s).label for t in range(self.game.H) for s in self.game.states)


def argmax_first(vals: list) -> int:
    best = 0
    for k in range(1, len(vals)):
        if vals[k] > vals[best]:
            best = k
    return best


def solve(game: Game, rule: str) -> Sol:
    sol = Sol(game, rule)
    H, states, nTh = game.H, game.states, game.nTh
    if rule == "TV":
        V = [dict() for _ in range(H + 1)]
        for s in states:
            V[H][s] = 0
        for t in range(H - 1, -1, -1):
            nxt = V[t + 1]
            for s in states:
                th = s[2]
                qs = []
                for a in game.acts(t, s):
                    v = a.score[th]
                    for s2, p in a.trans:
                        v += p * nxt[s2]
                    qs.append(v)
                k = argmax_first(qs)
                sol.pol[t][s] = k
                sol.q[t][s] = qs
                V[t][s] = qs[k]
        sol.tab = V
    elif rule == "CV":
        U = [[dict() for _ in range(H + 1)] for _ in range(nTh)]
        for phi in range(nTh):
            for s in states:
                U[phi][H][s] = 0
        for t in range(H - 1, -1, -1):
            for s in states:
                th = s[2]
                nxt = U[th][t + 1]
                acts = game.acts(t, s)
                qs = []
                for a in acts:
                    v = a.score[th]
                    for s2, p in a.trans:
                        v += p * nxt[s2]
                    qs.append(v)
                k = argmax_first(qs)
                sol.pol[t][s] = k
                sol.q[t][s] = qs
                a = acts[k]
                for phi in range(nTh):
                    if phi == th:
                        U[phi][t][s] = qs[k]
                    else:
                        v = a.score[phi]
                        nx = U[phi][t + 1]
                        for s2, p in a.trans:
                            v += p * nx[s2]
                        U[phi][t][s] = v
        sol.tab = U
    elif rule == "CF":
        # V0[t][(z, y, th)]: optimal value for th in the revision-free model, in which the
        # successor keeps the values th whatever the channel does.
        V0 = [dict() for _ in range(H + 1)]
        for s in states:
            V0[H][s] = 0
        for t in range(H - 1, -1, -1):
            nxt = V0[t + 1]
            for s in states:
                th = s[2]
                qs = []
                for a in game.acts(t, s):
                    v = a.score[th]
                    for (z2, y2, _th2), p in a.trans:
                        v += p * nxt[(z2, y2, th)]
                    qs.append(v)
                k = argmax_first(qs)
                sol.pol[t][s] = k
                sol.q[t][s] = qs
                V0[t][s] = qs[k]
        sol.tab = V0
    elif rule == "MYO":
        for t in range(H):
            for s in states:
                th = s[2]
                qs = [a.score[th] for a in game.acts(t, s)]
                sol.pol[t][s] = argmax_first(qs)
                sol.q[t][s] = qs
    elif rule == "CVX":
        X = [dict() for _ in range(H + 1)]
        for s in states:
            X[H][s] = 0
        for t in range(H - 1, -1, -1):
            nxt = X[t + 1]
            for s in states:
                th = s[2]
                qs = []
                for a in game.acts(t, s):
                    v = a.score[th]
                    for s2, p in a.trans:
                        if s2[2] == th:
                            v += p * nxt[s2]
                    qs.append(v)
                k = argmax_first(qs)
                sol.pol[t][s] = k
                sol.q[t][s] = qs
                X[t][s] = qs[k]
        sol.tab = X
    else:
        raise ValueError(rule)
    return sol


class EVSol:
    """Evidential indifference: each self maximises the expectation of the sum of its own
    scores conditional on no revision from now on; later selves (same values, in the
    no-revision branch) follow their own EV choices.  An action after which revision is
    certain has an undefined conditional value and is ranked below every defined one."""

    def __init__(self, game: Game) -> None:
        self.game = game
        H, states = game.H, game.states
        self.pol: list[dict[State, int]] = [dict() for _ in range(H)]
        self.q: list[dict[State, list]] = [dict() for _ in range(H)]
        G = [dict() for _ in range(H + 1)]     # P(no revision from t on)
        N = [dict() for _ in range(H + 1)]     # E[sum of scores ; no revision from t on]
        for s in states:
            G[H][s] = 1
            N[H][s] = 0
        for t in range(H - 1, -1, -1):
            for s in states:
                th = s[2]
                vals = []
                gn = []
                for a in game.acts(t, s):
                    ga = 0
                    na = 0
                    for s2, p in a.trans:
                        if s2[2] == th:
                            ga += p * G[t + 1][s2]
                            na += p * N[t + 1][s2]
                    na += a.score[th] * ga
                    gn.append((ga, na))
                    vals.append(Fraction(na, ga) if ga else None)
                best = None
                for k, v in enumerate(vals):
                    if v is not None and (best is None or v > vals[best]):
                        best = k
                if best is None:
                    best = 0
                self.pol[t][s] = best
                self.q[t][s] = vals
                G[t][s], N[t][s] = gn[best]
        self.G, self.N = G, N

    def action(self, t: int, s: State) -> Act:
        return self.game.acts(t, s)[self.pol[t][s]]

    def cont_value(self, t: int, s2: State) -> Number | None:
        """Conditional continuation value from t + 1 at s2 (given no revision from there)."""
        if t + 1 >= self.game.H:
            return 0
        g = self.G[t + 1][s2]
        return Fraction(self.N[t + 1][s2], g) if g else None


# --------------------------------------------------------------------------------------
# branch indifference and influence extensions (Definition 1.5)
# --------------------------------------------------------------------------------------

def branch_indifferent(sol: Sol) -> bool:
    """W_t(th', z', y') is the same for every th' and y', at every t, every z' and for every
    possible value system of the evaluating self."""
    g = sol.game
    for t in range(g.H - 1):
        for phi in range(g.nTh):
            for z2 in range(g.nZ):
                first = sol.W(t, phi, (z2, 0, 0))
                for y2 in range(g.nY):
                    for th2 in range(g.nTh):
                        if sol.W(t, phi, (z2, y2, th2)) != first:
                            return False
    return True


def act_value(sol: Sol, t: int, s: State, score: Number, kernel: Iterable[tuple[State, Number]]) -> Number:
    """The self's valuation of an action with the given own-score and successor kernel:
    score + E[W_t].  Valid for the additive rules (CV, TV, CF, MYO, CVX)."""
    th = s[2]
    v = score
    for s2, p in kernel:
        v += p * sol.W(t, th, s2)
    return v


def sup_liberal(sol: Sol, t: int, s: State, a: Act) -> Number:
    """Supremum (penalty aside) of the value of an added action that copies `a` and may put
    any joint law on (y', th') for each z' separately."""
    g = sol.game
    th = s[2]
    v = a.score[th]
    for z2, pz in g.pz(s, a.w):
        v += pz * max(sol.W(t, th, (z2, y2, th2)) for y2 in range(g.nY) for th2 in range(g.nTh))
    return v


def sup_structural(sol: Sol, t: int, s: State, a: Act) -> Number:
    """As sup_liberal, but the added action's law of (y', th') may not depend on z' (it has
    the format of Definition 1.1: a new fY(. | y, z, w, i*) and a new rho(. | th, y'))."""
    g = sol.game
    th = s[2]
    best = None
    for y2 in range(g.nY):
        for th2 in range(g.nTh):
            v = 0
            for z2, pz in g.pz(s, a.w):
                v += pz * sol.W(t, th, (z2, y2, th2))
            if best is None or v > best:
                best = v
    return a.score[th] + best


def honest_max(sol: Sol, t: int, s: State) -> Number:
    acts = sol.game.acts(t, s)
    return max(q for q, a in zip(sol.q[t][s], acts) if a.honest)


def make_extension(game: Game, t: int, s: State, a: Act,
                   kernel: Iterable[tuple[State, Number]], eps_scaled: Number) -> Game:
    """The influence extension that adds, at (t, s), a non-honest copy of `a` with the given
    successor kernel and an extra penalty; eps_scaled = (ad - an) * epsilon."""
    score = tuple(x - eps_scaled for x in a.score)
    acc: dict[State, Number] = {}
    for s2, p in kernel:
        if p:
            acc[s2] = acc.get(s2, 0) + p
    ext = Act(("ext", a.label), False, a.w, score, tuple(sorted(acc.items())))
    return game.copy_with_extra(t, s, ext)


# --------------------------------------------------------------------------------------
# builders
# --------------------------------------------------------------------------------------

def const_time(table: Sequence, H: int) -> list:
    """Broadcast a time-independent table x[th][z][w] to x[th][t][z][w]."""
    return [[tab for _ in range(H)] for tab in table]


def revision_free_competence(H: int, nZ: int, nW: int, fZ: Sequence[Sequence[tuple]],
                             o_th: Sequence) -> tuple[list, list]:
    """Definition 1.3 for one value system: o_th[t][z][w] is its expected outcome score.
    Returns (c, Q) with Q[t][z][w] the optimal value of the outcome measure in the
    revision-free model when w is done now, and c = Q - max_w Q (regret form)."""
    Q = [[[0] * nW for _ in range(nZ)] for _ in range(H + 1)]
    best_next = [0] * nZ
    for t in range(H - 1, -1, -1):
        for z in range(nZ):
            for w in range(nW):
                v = o_th[t][z][w]
                for z2, p in fZ[z][w]:
                    v += p * best_next[z2]
                Q[t][z][w] = v
        best_next = [max(Q[t][z]) for z in range(nZ)]
    c = [[[Q[t][z][w] - max(Q[t][z]) for w in range(nW)] for z in range(nZ)] for t in range(H)]
    return c, Q[:H]


def is_regret_form(game: Game) -> bool:
    return all(max(game.c[th][t][z]) == 0
               for th in range(game.nTh) for t in range(game.H) for z in range(game.nZ))
