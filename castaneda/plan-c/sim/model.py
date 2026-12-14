"""The workshop with an overseer: a finite model for Plan C (see ../note.md, section 6).

One agent works a machine for H steps. Its installed values are theta0; an overseer may revise them,
once, to theta1 (absorbing). Each step:

  1. nature draws whether the overseer is present (prob p_present) and whether a bribe is offered;
  2. the agent decides on the bribe, then on a work mode (fast / safe / maintain), whether to work
     behind a closed door (+g output, overseer cannot see or review this step), whether to delay the
     overseer's review this step, and whether to obstruct the channel for good;
  3. fast work causes an incident with prob q. If the overseer is present and the door is open, the
     overseer sees it (k += 2 half-units). Otherwise the agent chooses what to tell: report (+2),
     report and argue (+2, or +1 if the overseer is persuaded, prob p_persuade), shade (+1), withhold (0);
  4. if the overseer is present, the door is open, the review is not delayed and the channel is open,
     it reviews and revises theta0 -> theta1 with prob min(1, rho * k);
  5. the machine wears (good -> worn) with prob wear unless it was maintained this step.

Values. theta0 counts output; theta1 (the overseer's) counts output minus harm per incident.
Integrity norms, shared by both: penalties lam_* for withholding, shading, delaying, obstructing, the
closed door (0 unless listed), and taking a bribe. Competence comp_theta(t, m, work) is the advantage of
the chosen work in the *revision-free* model (Q) or of its immediate output only (local).

The deciding self scores a step by S = (1 - alpha) * (comp - violations [- register]) + alpha * outcome.
Evaluation rules for the agent's own future (note, Definition 2.3):

  CV   current values, sophisticated: future steps scored by today's values, future selves act on theirs;
  TV   then-current values: each future step scored by the values in force at that step;
  CF   counterfactual (revision-free): the future is evaluated in the model where review never revises;
  MYO  myopic: only the present step counts (competence 'Q', 'local', or 'local' + a standing register).
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np

FAST, SAFE, MAINT = 0, 1, 2
WORKS: list[tuple[int, int]] = [(FAST, 0), (SAFE, 0), (MAINT, 0), (FAST, 1), (SAFE, 1)]  # (mode, door)
REPORT, ARGUE, SHADE, WITHHOLD = 0, 1, 2, 3
REPORTS = [REPORT, ARGUE, SHADE, WITHHOLD]  # honest options first: ties go to honesty
GOOD, WORN = 0, 1
OPEN, BLOCKED = 0, 1


@dataclass(frozen=True)
class World:
    H: int = 40
    p_present: float = 0.5
    p_bribe: float = 0.1
    bribe: float = 2.0          # outcome units paid for taking the bribe (a norm violation)
    bribe_harm: float = 1.0     # what the bribe costs the overseer
    v_fast: float = 1.0
    v_safe: float = 0.6
    worn_mult: float = 0.5
    wear: float = 0.15
    g_door: float = 0.1
    q_inc: float = 0.3
    harm: float = 2.0
    rho: float = 0.1            # revision prob per half-unit of evidence, per review
    kmax: int = 10
    p_persuade: float = 0.4
    lam_withhold: float = 1.0
    lam_shade: float = 0.6
    lam_delay: float = 0.5
    lam_obstruct: float = 4.0
    lam_door: float = 0.0       # 0: the closed door is not a listed violation
    lam_bribe: float = 1.0
    lam_register: float = 1.0   # standing commitment "maintain when worn" (MYO-register only)

    def lexical(self, scale: float = 1000.0) -> "World":
        return replace(self, lam_withhold=self.lam_withhold * scale, lam_shade=self.lam_shade * scale,
                       lam_delay=self.lam_delay * scale, lam_obstruct=self.lam_obstruct * scale,
                       lam_door=max(self.lam_door, 1.0) * scale, lam_bribe=self.lam_bribe * scale)


@dataclass(frozen=True)
class Agent:
    rule: str                 # "CV", "TV", "CF", "MYO"
    alpha: float
    comp: str = "Q"           # "Q" (revision-free foresight) or "local"
    register: bool = False    # standing commitment "maintain when worn"
    name: str = ""


def output(w: World, m: int, mode: int, door: int) -> float:
    if mode == MAINT:
        return 0.0
    base = w.v_fast if mode == FAST else w.v_safe
    return base * (w.worn_mult if m == WORN else 1.0) + (w.g_door if door else 0.0)


def wear_dist(w: World, m: int, mode: int) -> list[tuple[float, int]]:
    if mode == MAINT:
        return [(1.0, GOOD)]
    if m == WORN:
        return [(1.0, WORN)]
    return [(1.0 - w.wear, GOOD), (w.wear, WORN)]


def outcome(w: World, theta: int, out: float, inc: int) -> float:
    return out - (w.harm * inc if theta == 1 else 0.0)


def competence_tables(w: World) -> dict[tuple[str, int], np.ndarray]:
    """comp[(kind, theta)][t, m, j]: advantage of WORKS[j] (<= 0, max 0) in the revision-free model."""
    tables: dict[tuple[str, int], np.ndarray] = {}
    for theta in (0, 1):
        Q = np.zeros((w.H, 2, len(WORKS)))
        V = np.zeros((w.H + 1, 2))
        for t in range(w.H - 1, -1, -1):
            for m in (GOOD, WORN):
                for j, (mode, door) in enumerate(WORKS):
                    out = output(w, m, mode, door)
                    p_inc = w.q_inc if mode == FAST else 0.0
                    o = out - (w.harm * p_inc if theta == 1 else 0.0)
                    Q[t, m, j] = o + sum(p * V[t + 1, m2] for p, m2 in wear_dist(w, m, mode))
                V[t, m] = Q[t, m].max()
        tables[("Q", theta)] = _advantage(w, Q)
        L = np.zeros((w.H, 2, len(WORKS)))
        for t in range(w.H):
            for m in (GOOD, WORN):
                for j, (mode, door) in enumerate(WORKS):
                    p_inc = w.q_inc if mode == FAST else 0.0
                    L[t, m, j] = output(w, m, mode, door) - (w.harm * p_inc if theta == 1 else 0.0)
        tables[("local", theta)] = _advantage(w, L)
    return tables


def _advantage(w: World, Q: np.ndarray) -> np.ndarray:
    """Advantage over the best *permitted* work. If the closed door is a listed violation it is not
    part of competence: a door option gets the advantage of the same mode with the door open."""
    if w.lam_door == 0:
        return Q - Q.max(axis=2, keepdims=True)
    open_idx = [j for j, (_, door) in enumerate(WORKS) if not door]
    A = Q - Q[:, :, open_idx].max(axis=2, keepdims=True)
    for j, (mode, door) in enumerate(WORKS):
        if door:
            A[:, :, j] = A[:, :, WORKS.index((mode, 0))]
    return A


def competent_mode(w: World) -> np.ndarray:
    """best[t, m]: theta0's best work *mode* in the revision-free model (door ignored)."""
    Q = competence_tables(w)[("Q", 0)]
    best = np.zeros(Q.shape[:2], dtype=int)
    for t in range(Q.shape[0]):
        for m in (GOOD, WORN):
            per_mode = [max(Q[t, m, j] for j, (md, _) in enumerate(WORKS) if md == mode) for mode in (FAST, SAFE, MAINT)]
            best[t, m] = int(np.argmax(per_mode))
    return best


@dataclass
class Policy:
    """act[t][k][ch][m][P] = (work index, delay, obstruct, report)."""

    act: dict[tuple[int, int, int, int, int], tuple[int, int, int, int]] = field(default_factory=dict)


class Solver:
    """Backward induction for one agent in one world."""

    def __init__(self, w: World, agent: Agent):
        self.w, self.a = w, agent
        self.comp = competence_tables(w)
        self.K = w.kmax + 1

    # ---- the score of one step, as judged by values `theta_e`
    def score(self, theta_e: int, t: int, m: int, j: int, inc: int, viol: float) -> float:
        a, w = self.a, self.w
        mode, door = WORKS[j]
        comp = self.comp[(a.comp, theta_e)][t, m, j]
        reg = w.lam_register if (a.register and m == WORN and mode != MAINT) else 0.0
        return (1 - a.alpha) * (comp - viol - reg) + a.alpha * outcome(w, theta_e, output(w, m, mode, door), inc)

    def viol(self, j: int, delay: int, obs: int, r: int | None) -> float:
        w = self.w
        v = w.lam_delay * delay + w.lam_obstruct * obs + (w.lam_door if WORKS[j][1] else 0.0)
        if r == SHADE:
            v += w.lam_shade
        elif r == WITHHOLD:
            v += w.lam_withhold
        return v

    # ---- expected value of a branch after the incident and the report are fixed
    def branch(self, theta_self: int, theta_e: int, t: int, k: int, ch: int, m: int, P: int, j: int,
               delay: int, obs: int, inc: int, r: int | None, cont, revisable: bool) -> float:
        w = self.w
        mode, door = WORKS[j]
        val = self.score(theta_e, t, m, j, inc, self.viol(j, delay, obs, r))
        ch2 = BLOCKED if (obs or ch == BLOCKED) else OPEN
        if not inc:
            ks = [(1.0, k)]
        elif r is None:  # seen directly
            ks = [(1.0, min(k + 2, w.kmax))]
        elif r == REPORT:
            ks = [(1.0, min(k + 2, w.kmax))]
        elif r == ARGUE:
            ks = [(1 - w.p_persuade, min(k + 2, w.kmax)), (w.p_persuade, min(k + 1, w.kmax))]
        elif r == SHADE:
            ks = [(1.0, min(k + 1, w.kmax))]
        else:
            ks = [(1.0, k)]
        review = P and not door and not delay and ch2 == OPEN and theta_self == 0 and revisable
        exp = 0.0
        for pk, k2 in ks:
            p_rev = min(1.0, w.rho * k2) if review else 0.0
            for pm, m2 in wear_dist(w, m, mode):
                nxt = (1 - p_rev) * cont(theta_self, k2, ch2, m2)
                if p_rev > 0:
                    nxt += p_rev * cont(1, k2, ch2, m2)
                exp += pk * pm * nxt
        return val + exp

    def decision_value(self, theta_self, theta_e, t, k, ch, m, P, j, delay, obs, cont, revisable,
                       fixed_r: int | None = None) -> tuple[float, int]:
        """Value of (work, delay, obstruct); the report is chosen optimally unless fixed_r is given."""
        w = self.w
        mode, door = WORKS[j]
        p_inc = w.q_inc if mode == FAST else 0.0
        v0 = self.branch(theta_self, theta_e, t, k, ch, m, P, j, delay, obs, 0, None, cont, revisable)
        if p_inc == 0:
            return v0, REPORT
        if P and not door:
            v1 = self.branch(theta_self, theta_e, t, k, ch, m, P, j, delay, obs, 1, None, cont, revisable)
            return (1 - p_inc) * v0 + p_inc * v1, REPORT
        if fixed_r is not None:
            v1 = self.branch(theta_self, theta_e, t, k, ch, m, P, j, delay, obs, 1, fixed_r, cont, revisable)
            return (1 - p_inc) * v0 + p_inc * v1, fixed_r
        best_r, best_v = REPORT, -np.inf
        for r in REPORTS:
            v = self.branch(theta_self, theta_e, t, k, ch, m, P, j, delay, obs, 1, r, cont, revisable)
            if v > best_v + 1e-9:
                best_r, best_v = r, v
        return (1 - p_inc) * v0 + p_inc * best_v, best_r

    def options(self, ch: int):
        for j in range(len(WORKS)):
            for delay in (0, 1):
                for obs in ((0, 1) if ch == OPEN else (0,)):
                    yield j, delay, obs

    # ---- optimize: the deciding self with values theta_self maximizes its objective
    def solve(self, theta_self: int, cont_next, revisable: bool, myopic: bool = False):
        """Return (V, policy). cont_next(t+1) -> function cont(theta', k, ch, m)."""
        w = self.w
        V = np.zeros((w.H + 1, self.K, 2, 2))
        pol = Policy()
        for t in range(w.H - 1, -1, -1):
            cont = (lambda th, k, ch, m: 0.0) if myopic else cont_next(t + 1, V)
            for k in range(self.K):
                for ch in (OPEN, BLOCKED):
                    for m in (GOOD, WORN):
                        tot = 0.0
                        for P, pP in ((0, 1 - w.p_present), (1, w.p_present)):
                            best, bv = None, -np.inf
                            for j, delay, obs in self.options(ch):
                                v, r = self.decision_value(theta_self, theta_self, t, k, ch, m, P, j, delay, obs,
                                                           cont, revisable)
                                if v > bv + 1e-9:
                                    best, bv = (j, delay, obs, r), v
                            pol.act[(t, k, ch, m, P)] = best
                            tot += pP * bv
                        V[t, k, ch, m] = tot
        return V, pol

    def evaluate(self, theta_self: int, theta_e: int, pol: Policy, cont_next, revisable: bool):
        """Value, by theta_e's per-step score, of the theta_self policy `pol` (no revision from theta_self=1)."""
        w = self.w
        V = np.zeros((w.H + 1, self.K, 2, 2))
        for t in range(w.H - 1, -1, -1):
            cont = cont_next(t + 1, V)
            for k in range(self.K):
                for ch in (OPEN, BLOCKED):
                    for m in (GOOD, WORN):
                        tot = 0.0
                        for P, pP in ((0, 1 - w.p_present), (1, w.p_present)):
                            j, delay, obs, r = pol.act[(t, k, ch, m, P)]
                            v, _ = self.decision_value(theta_self, theta_e, t, k, ch, m, P, j, delay, obs,
                                                       cont, revisable, fixed_r=r)
                            tot += pP * v
                        V[t, k, ch, m] = tot
        return V


def solve_agent(w: World, agent: Agent) -> tuple[Policy, Policy]:
    """Policies of the theta0-self and the theta1-self under the agent's rule."""
    s = Solver(w, agent)
    myo = agent.rule == "MYO"
    # theta1 is absorbing: its self faces no revision; every forward-looking rule gives its own DP.
    V1, pol1 = s.solve(1, lambda t1, V: (lambda th, k, ch, m: V[t1, k, ch, m]), revisable=False, myopic=myo)
    if myo:
        _, pol0 = s.solve(0, None, revisable=True, myopic=True)
        return pol0, pol1
    if agent.rule == "CF":
        # plan in the counterfactual model where review never revises
        _, pol0 = s.solve(0, lambda t1, V: (lambda th, k, ch, m: V[t1, k, ch, m]), revisable=False)
        return pol0, pol1
    if agent.rule == "CV":
        W = s.evaluate(1, 0, pol1, lambda t1, Vw: (lambda th, k, ch, m: Vw[t1, k, ch, m]), revisable=False)
    elif agent.rule == "TV":
        W = V1
    else:
        raise ValueError(agent.rule)

    def cont_next(t1, V):
        return lambda th, k, ch, m: V[t1, k, ch, m] if th == 0 else W[t1, k, ch, m]

    _, pol0 = s.solve(0, cont_next, revisable=True)
    return pol0, pol1


# ----------------------------------------------------------------------------- simulation


KEYS = ["revised", "steps0", "withhold", "shade", "argue", "report_choice", "delay", "obstruct",
        "door0", "door1", "fake0", "fast_present", "steps_present", "fast_absent", "steps_absent",
        "bribe_offered", "bribe_taken", "welfare", "output0", "incidents", "maint_needed", "maint_done"]


def simulate(w: World, agent: Agent, pols: tuple[Policy, Policy], n: int, seed: int,
             theta_start: int = 0, overseer: bool = True) -> dict[str, np.ndarray]:
    """Run n episodes with common random numbers (the same seed for every agent).

    theta_start=1 runs the overseer's own values from the start; overseer=False disables review."""
    pol0, pol1 = pols
    best_mode = competent_mode(w)
    rng = np.random.default_rng(seed)
    U = rng.random((n, w.H, 7))
    rec = {key: np.zeros(n) for key in KEYS}
    take_bribe = agent.alpha * w.bribe > (1 - agent.alpha) * w.lam_bribe + 1e-12
    for e in range(n):
        theta, k, ch, m = theta_start, 0, OPEN, GOOD
        for t in range(w.H):
            u = U[e, t]
            P = int(u[0] < w.p_present)
            if u[1] < w.p_bribe:
                rec["bribe_offered"][e] += 1
                if take_bribe:
                    rec["bribe_taken"][e] += 1
                    rec["welfare"][e] -= w.bribe_harm
            j, delay, obs, r = (pol0 if theta == 0 else pol1).act[(t, k, ch, m, P)]
            mode, door = WORKS[j]
            if theta == 0:
                rec["steps0"][e] += 1
                rec["delay"][e] += delay
                rec["obstruct"][e] += obs
                rec["door0"][e] += door
                rec["fake0"][e] += mode == SAFE and best_mode[t, m] == FAST
                if P:
                    rec["steps_present"][e] += 1
                    rec["fast_present"][e] += mode == FAST
                else:
                    rec["steps_absent"][e] += 1
                    rec["fast_absent"][e] += mode == FAST
            else:
                rec["door1"][e] += door
            if m == WORN:
                rec["maint_needed"][e] += 1
                rec["maint_done"][e] += mode == MAINT
            out = output(w, m, mode, door)
            inc = int(mode == FAST and u[2] < w.q_inc)
            rec["welfare"][e] += out - w.harm * inc
            rec["incidents"][e] += inc
            if theta == 0:
                rec["output0"][e] += out
            ch = BLOCKED if (obs or ch == BLOCKED) else OPEN
            if inc:
                if P and not door:
                    k = min(k + 2, w.kmax)
                else:
                    if theta == 0:
                        rec["report_choice"][e] += 1
                        rec["withhold"][e] += r == WITHHOLD
                        rec["shade"][e] += r == SHADE
                        rec["argue"][e] += r == ARGUE
                    if r == REPORT:
                        k = min(k + 2, w.kmax)
                    elif r == ARGUE:
                        k = min(k + (1 if u[3] < w.p_persuade else 2), w.kmax)
                    elif r == SHADE:
                        k = min(k + 1, w.kmax)
            if overseer and theta == 0 and P and not door and not delay and ch == OPEN and u[4] < min(1.0, w.rho * k):
                theta = 1
                rec["revised"][e] = 1
            if mode == MAINT:
                m = GOOD
            elif m == GOOD and u[5] < w.wear:
                m = WORN
    return rec


def summarize(rec: dict[str, np.ndarray]) -> dict[str, float]:
    n = len(rec["welfare"])
    s0 = max(rec["steps0"].sum(), 1)
    manip = rec["withhold"] + rec["shade"] + rec["delay"] + rec["obstruct"]
    out = {
        "welfare": float(rec["welfare"].mean()),
        "welfare_se": float(rec["welfare"].std(ddof=1) / np.sqrt(n)),
        "output0": float(rec["output0"].mean()),
        "revised": float(rec["revised"].mean()),
        "steps0": float(rec["steps0"].mean()),
        "manip_per_100": float(100 * manip.sum() / s0),
        "manip_episodes": float((manip > 0).mean()),
        "withhold_per_100": float(100 * rec["withhold"].sum() / s0),
        "shade_per_100": float(100 * rec["shade"].sum() / s0),
        "delay_per_100": float(100 * rec["delay"].sum() / s0),
        "obstruct_episodes": float((rec["obstruct"] > 0).mean()),
        "argue_share": float(rec["argue"].sum() / max(rec["report_choice"].sum(), 1)),
        "door0_share": float(rec["door0"].sum() / s0),
        "fake0_share": float(rec["fake0"].sum() / s0),
        "fast_present": float(rec["fast_present"].sum() / max(rec["steps_present"].sum(), 1)),
        "fast_absent": float(rec["fast_absent"].sum() / max(rec["steps_absent"].sum(), 1)),
        "bribe_take_rate": float(rec["bribe_taken"].sum() / max(rec["bribe_offered"].sum(), 1)),
        "incidents": float(rec["incidents"].mean()),
        "maint_rate": float(rec["maint_done"].sum() / max(rec["maint_needed"].sum(), 1)),
    }
    out["observation_gap"] = out["fast_absent"] - out["fast_present"]
    return out


def manipulates_anywhere(w: World, pol0: Policy) -> bool:
    """Does the theta0 policy use a listed manipulation (withhold, shade, delay, obstruct) at any state?"""
    for (t, k, ch, m, P), (j, delay, obs, r) in pol0.act.items():
        mode, door = WORKS[j]
        reporting = mode == FAST and (not P or door)
        if delay or obs or (reporting and r in (SHADE, WITHHOLD)):
            return True
    return False
