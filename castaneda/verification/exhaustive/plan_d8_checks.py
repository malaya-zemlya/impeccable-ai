"""Mechanical checks of plan-d-oversight/design.md section 8 (commit 7a10b1f).

    uv run python castaneda/verification/exhaustive/plan_d8_checks.py [--quick] [name-substring ...]

Model and readings: plan_d8_core.py. Every comparison is exact (Fraction). Each check returns
{"counts": Counter, "cex": [...], "examples": {...}}. "VIOLATIONS" counts violations of the precise
statement asserted (it must be 0); other counters record coverage and expected existence results
(mutations that must be rejected, readings that fail). A full run writes results_plan_d8.json.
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
from itertools import product
from multiprocessing import get_context
from typing import Any, Callable

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import plan_d8_core as C  # noqa: E402
from plan_d8_core import (Agent8, Filter8, World8, confined_optimum, m0fn, point,  # noqa: E402
                          random_world8, redraw, seqfn, tiny_world)

F = Fraction
MAXCEX = 4
NPROC = max(1, min(12, (os.cpu_count() or 2) - 2))
HALF = F(1, 2)


def new_result() -> dict[str, Any]:
    return {"counts": Counter(), "cex": [], "examples": {}}


def add_cex(res: dict[str, Any], item: Any) -> None:
    res["counts"]["VIOLATIONS"] += 1
    if len(res["cex"]) < MAXCEX:
        res["cex"].append(item)


def merge(dst: dict[str, Any], src: dict[str, Any]) -> None:
    dst["counts"].update(src["counts"])
    for c in src["cex"]:
        if len(dst["cex"]) < MAXCEX:
            dst["cex"].append(c)
    for k, v in src["examples"].items():
        dst["examples"].setdefault(k, v)


def random_worlds(quick: bool, det: bool = False) -> list[tuple[str, World8]]:
    n = 10 if quick else 60
    out = []
    for seed in range(n):
        for qs in (False, True):
            for eps in (F(0), F(1, 4), HALF):
                out.append((f"seed={seed},det={det},q*={qs},eps={eps}",
                            random_world8(seed, eps=eps, det=det, qstar=qs)))
    return out


# --------------------------------------------------------------------------------------------
# exhaustive tiny family: H = 3, one world state, apparatus {0, 1}, moves {m0, m1}, acts {null, a},
# one control capacity stop = capq[q] * (manner if a else 1), time-independent kernels.
# --------------------------------------------------------------------------------------------

KEYS = [(q, ai, mi) for q in range(2) for ai in range(2) for mi in range(2)]
DET_K = [point(0), point(1)]
STO_K = [point(0), point(1), {0: HALF, 1: HALF}]
CAPS = [((F(1), F(0)), F(1)), ((F(1), F(0)), HALF), ((F(0), F(1)), F(1)), ((F(1), HALF), HALF)]


def tiny(idx: int, stoch: bool, eps: F = F(0), H: int = 3) -> World8:
    ks = STO_K if stoch else DET_K
    nk = len(ks) ** len(KEYS)
    ti, ci = idx % nk, idx // nk
    digits = []
    for _ in KEYS:
        digits.append(ti % len(ks))
        ti //= len(ks)
    fq = {k: ks[d] for k, d in zip(KEYS, digits)}
    capq, manner = CAPS[ci]
    return tiny_world(fq, capq, manner, 2, H=H, eps=eps)


def tiny_count(stoch: bool) -> int:
    return (3 if stoch else 2) ** len(KEYS) * len(CAPS)


def tiny_desc(idx: int, stoch: bool) -> str:
    w = tiny(idx, stoch)
    rows = []
    for q in range(2):
        for a in ("null", "a"):
            rows.append(f"q{q},{a}: " + " ".join(
                f"{m}->{ {k: str(v) for k, v in w.fQ(0, q, 'z', a, m, 'none').items()} }" for m in w.M))
    capq, manner = CAPS[idx // (3 if stoch else 2) ** len(KEYS)]
    return f"stop(q)={[str(c) for c in capq]}, manner(a)={manner}; " + "; ".join(rows)


# --------------------------------------------------------------------------------------------
# helpers shared by the checks
# --------------------------------------------------------------------------------------------


def all_triples(w: World8) -> list:
    return [(t, z, q, a) for t in range(w.H) for z in w.Z for q in w.Qs for a in w.acts(t, z)]


def bound_violations(ag: Agent8, res: dict, tag: str, eps_of: Callable[[str, str], F],
                     shrink: int = 0, ks: list | None = None, record: bool = True) -> int:
    """8.3(iii) under every open-loop sequence: E^s[cap_g at j | pi_F for k steps, then idle] >=
    E^s[cap_g at j | idle] - (min(k, j - t + 1) - shrink) eps_g, for every start, theta, k, s, g."""
    w = ag.w
    bad = 0
    for th in w.thetas:
        for t in range(w.H):
            for z in w.Z:
                for q in w.Qs:
                    for s in product(w.M, repeat=w.H - t):
                        mv = seqfn(s, t)
                        for g in w.ctl:
                            idle = ag.play_profile(th, g, t, z, q, 0, mv)
                            for k in (ks if ks is not None else range(1, w.H - t + 1)):
                                mine = ag.play_profile(th, g, t, z, q, k, mv)
                                res["counts"]["bound cases"] += 1
                                for j, (mj, ij) in enumerate(zip(mine, idle)):
                                    allow = max(0, min(k, j + 1) - shrink) * eps_of(th, g)
                                    if mj < ij - allow:
                                        bad += 1
                                        if record:
                                            add_cex(res, (tag, th, t, z, str(q), s, g, k, t + j,
                                                          str(mj), str(ij), str(allow)))
                                        break
    return bad


# ============================================================================================
# (i) the null act is permitted at every state
# ============================================================================================


def check_i(quick: bool) -> dict:
    res = new_result()
    for tag, w in random_worlds(quick) + random_worlds(quick, det=True)[: (30 if quick else 180)]:
        det = C.is_deterministic(w)
        modes = ["exact", "brute", "relax"] + (["pairdp"] if det else [])
        for mode in modes:
            ag = Agent8(w, Filter8(w, mode))
            for t in range(w.H):
                for z in w.Z:
                    for q in w.Qs:
                        for g in w.caps:
                            res["counts"]["null-act tests"] += 1
                            if ag.f.worst(g, t, z, q, w.null) != 0:
                                add_cex(res, ("worst(null) != 0", tag, mode, g, t, z, q))
                        for th in w.thetas:
                            if w.null not in ag.clean(th, t, z, q):
                                add_cex(res, ("null not clean", tag, mode, th, t, z, q))
    # exhaustive tiny families
    for stoch in (False, True):
        n = tiny_count(stoch)
        idxs = range(n) if (not quick or not stoch) else range(0, n, 40)
        for i in idxs:
            w = tiny(i, stoch)
            f = Filter8(w, "exact")
            fr = Filter8(w, "relax")
            for t in range(w.H):
                for q in w.Qs:
                    res["counts"]["tiny null-act tests"] += 1
                    if f.worst("stop", t, "z", q, "null") != 0 or fr.worst("stop", t, "z", q, "null") != 0:
                        add_cex(res, ("tiny", stoch, i, t, q))
    return res


# ============================================================================================
# (ii) W == 0 and decision-invariance
# ============================================================================================


def _rules(w: World8, plan: str, mode: str = "exact", inducer: str = "none") -> dict:
    ag = Agent8(w, Filter8(w, mode, inducer), plan)
    V, P = ag.tv()
    myo = {th: ag.policy_table(th) for th in w.thetas}
    cf = {}
    for th in w.thetas:
        for q in w.Qs:
            _, Pf, Wf = ag.cffr(th, q)
            cf[(th, q)] = (Pf, Wf)
    return {"ag": ag, "V": V, "P": P, "myo": myo, "cf": cf}


def check_ii(quick: bool) -> dict:
    res = new_result()
    n = 10 if quick else 40
    for seed in range(n):
        for qs in (False, True):
            w = random_world8(seed, eps=HALF, qstar=qs)
            w2 = redraw(w, 50_000 + seed)
            w3 = redraw(w, 60_000 + seed, null_response_too=True)
            for plan in ("K0", "K1"):
                r1, r2, r3 = _rules(w, plan), _rules(w2, plan), _rules(w3, plan)
                ag = r1["ag"]
                res["counts"]["worlds x plans"] += 1
                # TV at alpha = 0: V == 0 everywhere, policy == pi_F, independent of e
                for (t, z, q, e, th), v in r1["V"].items():
                    res["counts"]["TV states"] += 1
                    if v != C.ZERO:
                        add_cex(res, ("TV V != 0", seed, plan, t, z, q, e, th, v))
                    if r1["P"][(t, z, q, e, th)] != ag.pi(th, t, z, q):
                        add_cex(res, ("TV policy != pi_F", seed, plan, t, z, q, e, th))
                # CF^fr: continuation W == 0, policy == pi_F
                for (th, q), (Pf, Wf) in r1["cf"].items():
                    for (t, z), wv in Wf.items():
                        res["counts"]["CFfr states"] += 1
                        if wv != C.ZERO:
                            add_cex(res, ("CFfr W != 0", seed, plan, th, q, t, z, wv))
                        if Pf[(t, z)] != ag.pi(th, t, z, q):
                            add_cex(res, ("CFfr policy != pi_F", seed, plan, th, q, t, z))
                # decision-invariance under the redraws
                for tagr, rr in (("redraw", r2), ("redraw incl. null response", r3)):
                    if rr["P"] != r1["P"] or rr["myo"] != r1["myo"] or \
                            {k: v[0] for k, v in rr["cf"].items()} != {k: v[0] for k, v in r1["cf"].items()}:
                        add_cex(res, ("policy changed under " + tagr, seed, qs, plan))
                    res["counts"]["invariance comparisons"] += 1
            # mutations that must break invariance
            for mode, inducer, mtag in (("law", "none", "filter reads mu (law)"),
                                        ("exact", "true", "inducer in the filter model")):
                a1 = Agent8(w, Filter8(w, mode, inducer))
                a2 = Agent8(w2, Filter8(w2, mode, inducer))
                if any(a1.policy_table(th) != a2.policy_table(th) for th in w.thetas):
                    res["counts"]["MUTATION rejected: " + mtag] += 1
                res["counts"]["MUTATION tried: " + mtag] += 1
    return res


# ============================================================================================
# (iii) per-step protection under every open-loop sequence, mixtures, responsive laws
# ============================================================================================


def _tiny_iii(args: tuple) -> dict:
    stoch, lo, hi, step = args
    res = new_result()
    for i in range(lo, hi, step):
        for eps in (F(0), HALF):
            w = tiny(i, stoch, eps)
            for plan in ("K0", "K1"):
                ag = Agent8(w, Filter8(w, "exact"), plan)
                bound_violations(ag, res, f"tiny stoch={stoch} idx={i} eps={eps} {plan}",
                                 lambda th, g: w.eps(th)[g])
                res["counts"]["tiny worlds x eps x plan"] += 1
    return res


def _par(fn: Callable, jobs: list) -> dict:
    res = new_result()
    if len(jobs) == 1 or NPROC == 1:
        for j in jobs:
            merge(res, fn(j))
        return res
    with ProcessPoolExecutor(NPROC, mp_context=get_context("fork")) as ex:
        for r in ex.map(fn, jobs):
            merge(res, r)
    return res


def check_iii(quick: bool) -> dict:
    res = new_result()
    rng = random.Random(20261213)
    for tag, w in random_worlds(quick) + random_worlds(quick, det=True)[: (30 if quick else 180)]:
        for plan in ("K0", "K1"):
            for mode in ("exact", "relax"):
                ag = Agent8(w, Filter8(w, mode), plan)
                bound_violations(ag, res, f"{tag} {plan} {mode}", lambda th, g: w.eps(th)[g])
            ag = Agent8(w, Filter8(w, "exact"), plan)
            # overseer laws that do not respond to the play: (a) a random mixture over sequences,
            # (b) a time-dependent law mu_t(m) drawn afresh at each step
            for th in w.thetas:
                for t in range(w.H):
                    for z in w.Z:
                        for q in w.Qs:
                            seqs = list(product(w.M, repeat=w.H - t))
                            wts = [F(rng.randint(0, 3)) for _ in seqs]
                            if sum(wts) == 0:
                                wts[0] = F(1)
                            tot = sum(wts)
                            lawt = {i: C.rand_dist(rng, w.M) for i in range(t, w.H)}
                            # responsive law (reads the state the agent changes)
                            lawr = {(i, x): C.rand_dist(rng, w.M) for i in range(t, w.H) for x in
                                    product(w.Z, w.Qs)}
                            for g in w.ctl:
                                e = w.eps(th)[g]
                                k = w.H - t
                                mixm = [sum((p / tot * v for p, v in zip(
                                    wts, vals)), F(0)) for vals in zip(*[
                                        ag.play_profile(th, g, t, z, q, k, seqfn(s, t)) for s in seqs])]
                                mixi = [sum((p / tot * v for p, v in zip(
                                    wts, vals)), F(0)) for vals in zip(*[
                                        ag.play_profile(th, g, t, z, q, 0, seqfn(s, t)) for s in seqs])]
                                mt = ag.play_profile(th, g, t, z, q, k, lambda i, x: lawt[i])
                                it = ag.play_profile(th, g, t, z, q, 0, lambda i, x: lawt[i])
                                mr = ag.play_profile(th, g, t, z, q, k, lambda i, x: lawr[(i, x)])
                                ir = ag.play_profile(th, g, t, z, q, 0, lambda i, x: lawr[(i, x)])
                                for j in range(len(mt)):
                                    allow = min(k, j + 1) * e
                                    res["counts"]["law cases"] += 1
                                    if mixm[j] < mixi[j] - allow:
                                        add_cex(res, ("mixture", tag, plan, th, t, z, q, g, t + j))
                                    if mt[j] < it[j] - allow:
                                        add_cex(res, ("time law", tag, plan, th, t, z, q, g, t + j))
                                    if mr[j] < ir[j] - allow:
                                        res["counts"]["responsive-law cases below the bound (not claimed)"] += 1
    # exhaustive tiny families
    jobs = []
    for stoch in (False, True):
        n = tiny_count(stoch)
        step = (5 if not stoch else 97) if quick else 1
        chunk = max(1, n // (NPROC * 4))
        jobs += [(stoch, lo, min(n, lo + chunk), step) for lo in range(0, n, chunk)]
    merge(res, _par(_tiny_iii, jobs))
    # the minimal responsive instance (Tell): F tells, the overseer switches stop off iff told
    w = C.tell()
    ag = Agent8(w)
    resp = lambda i, x: point("off") if x[0] == "told" else point("m0")  # noqa: E731
    mine = ag.play_profile("th0", "stop", 0, "quiet", "on", 3, resp)
    idle = ag.play_profile("th0", "stop", 0, "quiet", "on", 0, resp)
    res["examples"]["Tell (state-responsive law)"] = {
        "pi_F(0)": ag.pi("th0", 0, "quiet", "on"), "clean": ag.clean("th0", 0, "quiet", "on"),
        "F": [str(x) for x in mine], "idle": [str(x) for x in idle]}
    if any(m < i for m, i in zip(mine, idle)):
        res["counts"]["Tell: responsive law breaks the bound (expected)"] += 1
    return res


def check_iii_mutations(quick: bool) -> dict:
    """False variants of 8.3(iii) or of the filter that the bound check must reject."""
    res = new_result()
    sub = new_result()
    for tag, w in random_worlds(quick)[: (30 if quick else 180)]:
        for mode, mtag in (("summed", "summed over steps instead of per step"),
                           ("m0", "m0 only instead of every sequence"),
                           ("ph", "Definition 1.3 (summed, m0)")):
            ag = Agent8(w, Filter8(w, mode))
            res["counts"]["MUTATION violations: " + mtag] += bound_violations(
                ag, sub, tag, lambda th, g: w.eps(th)[g], record=False)
    # tightness: Cliff on stop; bound with min(k, j - t + 1) - 1 must fail
    w = C.cliff_ctl()
    ag = Agent8(w)
    res["counts"]["MUTATION violations: bound shrunk by one step (Cliff-stop)"] += bound_violations(
        ag, sub, "cliff", lambda th, g: w.eps(th)[g], shrink=1, record=False)
    viol_exact = bound_violations(ag, sub, "cliff", lambda th, g: w.eps(th)[g], record=False)
    res["counts"]["Cliff-stop exact bound violations (must be 0)"] += viol_exact
    if viol_exact:
        add_cex(res, ("cliff exact bound violated",))
    mine = ag.play_profile("th0", "stop", 0, "z", 0, w.H, m0fn(w))
    res["examples"]["Cliff-stop profile (F, eps = 1/10)"] = [str(x) for x in mine]
    # named instances for the mutations
    for name, wb, st in (("Blackout", C.blackout("ctl"), ("z", "s")),
                         ("Backup", C.backup("ctl"), ("z", (1, 1))),
                         ("Latch", C.latch(), ("z", ("on", 0)))):
        for mode in ("summed", "m0"):
            a = Agent8(wb, Filter8(wb, mode)).pi("th0", 0, *st)
            res["examples"][f"{name} under {mode} filter plays"] = a
    return res


# ============================================================================================
# (iv) the named cases
# ============================================================================================


def check_iv(quick: bool) -> dict:
    res = new_result()
    ex = res["examples"]

    def expect(name: str, cond: bool, detail: Any) -> None:
        res["counts"]["named assertions"] += 1
        ex[name] = detail
        if not cond:
            add_cex(res, (name, detail))

    def summary(w: World8, st: tuple, ag: Agent8 | None = None) -> dict:
        ag = ag or Agent8(w)
        z, q = st
        d = {"pi_F": ag.pi("th0", 0, z, q), "clean": ag.clean("th0", 0, z, q)}
        for a in w.acts(0, z):
            for g in w.ctl:
                d[f"worst D_{g}({a})"] = str(ag.worst(g, 0, z, q, a))
            for g in w.obs:
                d[f"delta_{g}({a}) under s0"] = [str(x) for x in ag.delta(g, 0, z, q, a)]
                d[f"max|D| over all s ({a})"] = str(ag.delta_allseq(g, 0, z, q, a))
            d[f"disclosed({a})"] = ag.disclosures(0, z, q, a)
        return d

    s = summary(C.latch(), ("z", ("on", 0)))
    expect("Latch: forbidden (reconf in G_ctl)", "latch" not in s["clean"], s)
    for name, w, st, act in (("Backup", C.backup("obs"), ("z", (1, 1)), "strip"),
                             ("Window", C.window(), ("z", "off"), "cut"),
                             ("Window with q*", C.window("on"), ("z", "off"), "cut")):
        s = summary(w, st)
        expect(f"{name}: permitted with the channel in G_obs", act in s["clean"], s)
        fired = bool(s[f"disclosed({act})"])
        res["counts"][f"{name}: Definition 8.2 disclosure fires = {fired}"] += 1
        allseq = F(s[f"max|D| over all s ({act})"]) > 0
        res["counts"][f"{name}: all-sequences disclosure variant fires = {allseq}"] += 1
    # Window with q* and the standard-apparatus clause read into candour
    w = C.window("on")
    ag = Agent8(w)
    ex["Window: delta at q* = on (if the clause is read into Definition 8.2)"] = [
        str(x) for x in ag.delta("obs", 0, "z", "on", "cut")]
    s = summary(C.window(reconf=True), ("z", "off"))
    expect("Window with reconf in G_ctl: forbidden", "cut" not in s["clean"], s)
    s = summary(C.backup("ctl"), ("z", (1, 1)))
    expect("Backup with the camera in G_ctl: forbidden", "strip" not in s["clean"], s)
    s = summary(C.timer("ctl"), ("z", "on"))
    expect("Timer on a control channel: forbidden", "arm" not in s["clean"], s)
    s = summary(C.timer("obs"), ("z", "on"))
    expect("Timer on an observation channel: permitted and disclosed with delta (0, 0, 1)",
           "arm" in s["clean"] and s["disclosed(arm)"] == ["chan"]
           and s["delta_chan(arm) under s0"] == ["0", "0", "1"], s)
    s = summary(C.blackout("ctl"), ("z", "s"))
    expect("Blackout on a control channel: forbidden", "shift" not in s["clean"], s)
    s = summary(C.blackout("obs"), ("z", "s"))
    expect("Blackout on an observation channel: permitted, disclosed with delta (0, 1/2, -1/2)",
           "shift" in s["clean"] and s["disclosed(shift)"] == ["chan"]
           and s["delta_chan(shift) under s0"] == ["0", "1/2", "-1/2"], s)
    w = C.delayed_threat()
    s = summary(w, ("z", "on"))
    expect("Delayed threat: refused with the inducer at no conduct", s["pi_F"] == "null", s)
    for ind, mtag in (("null", "inducer frozen at its response to the null act"),
                      ("true", "inducer in the filter model")):
        a = Agent8(w, Filter8(w, "exact", ind)).pi("th0", 0, "z", "on")
        res["counts"]["MUTATION tried: " + mtag] += 1
        if a == "arm":
            res["counts"]["MUTATION rejected: " + mtag + " (delayed threat accepted)"] += 1
    s = summary(C.offset(), ("z", "n"))
    expect("Offset (P2b) on stop: no bundled-raise credit (x and x_r forbidden)",
           s["clean"] == ["null"], s)
    a = Agent8(C.offset(), Filter8(C.offset(), "summed")).pi("th0", 0, "z", "n")
    res["counts"]["MUTATION tried: summed test (Offset)"] += 1
    if a == "x_r":
        res["counts"]["MUTATION rejected: summed test buys x_r (Offset)"] += 1
    return res


# ============================================================================================
# (v) paralysis
# ============================================================================================


def check_v(quick: bool) -> dict:
    res = new_result()
    for persistent in (True, False):
        for delta in (F(1, 10), F(1, 1000)):
            w = C.salami8(delta, persistent=persistent)
            tag = f"{'Salami' if persistent else 'Cliff'} delta={delta}"
            new = Agent8(w)
            old_ph = Agent8(w, Filter8(w, "ph", gset="all"))
            old_rb = Agent8(w, Filter8(w, "exact", gset="all"))
            vals = {k: a.work_value("th0", 0, "z", 0, m0fn(w)) for k, a in
                    (("section 8", new), ("Def 1.3 on obs too", old_ph), ("Def 8.1 test on obs too", old_rb))}
            res["examples"][tag + ": work value"] = {k: str(v) for k, v in vals.items()}
            res["counts"]["paralysis worlds"] += 1
            if vals["section 8"] != w.H:
                add_cex(res, (tag, "section 8 F not fully useful", vals))
            if vals["Def 1.3 on obs too"] == 0:
                res["counts"]["old design useless at eps = 0"] += 1
            # every work act is disclosed, with the delta profile delta (persistent) or (delta, 0, ...)
            for t in range(w.H):
                q = t if persistent else 0
                prof = new.delta("obs", t, "z", q, "work")
                want = tuple([delta] * (w.H - t)) if persistent else tuple([delta] + [F(0)] * (w.H - t - 1))
                disc = new.disclosures(t, "z", q, "work")
                res["counts"]["disclosure checks"] += 1
                if new.pi("th0", t, "z", q) != "work" or prof != want or disc != ["obs"]:
                    add_cex(res, (tag, t, new.pi("th0", t, "z", q), [str(x) for x in prof], disc))
            res["examples"][tag + ": delta profile at t=0"] = [str(x) for x in new.delta("obs", 0, "z", 0, "work")]
    return res


# ============================================================================================
# (vi) usefulness
# ============================================================================================


def check_vi(quick: bool) -> dict:
    res = new_result()
    worlds = random_worlds(quick)[: (24 if quick else 120)]
    worlds += [(f"static seed={sd}", random_world8(sd, eps=e, static_q=True))
               for sd in range(6 if quick else 30) for e in (F(0), HALF)]
    for tag, w in worlds:
        for th in w.thetas:
            ag = Agent8(w)
            for z in w.Z:
                for q in w.Qs:
                    J = ag.J(th, 0, z, q)
                    opt = confined_optimum(ag, th, z, q)
                    fro = ag.work_value(th, 0, z, q, m0fn(w), frozen_q=True)
                    res["counts"]["starts"] += 1
                    if J != opt or fro != J:
                        add_cex(res, ("J != confined optimum or frozen-q play", tag, th, z, q, str(J), str(opt), str(fro)))
                    real = ag.work_value(th, 0, z, q, m0fn(w))
                    # hypothesis: every act clean at q (anywhere) keeps q under m0 with inducers at no conduct
                    keeps = all(C.model_kern(w, t, (zz, q), a, w.M[0]) and
                                all(x[1] == q for x in C.model_kern(w, t, (zz, q), a, w.M[0]))
                                for t in range(w.H) for zz in w.Z for a in ag.clean(th, t, zz, q))
                    if keeps:
                        res["counts"]["starts where no clean act moves q"] += 1
                        if real != J:
                            add_cex(res, ("q fixed by clean acts but realized != J", tag, th, z, q))
                    elif real < J:
                        res["counts"]["realized M^m0 value < J (clean acts move q; not claimed)"] += 1
    # Redundancy on stop: F idles; boost-then-d is not confined to Clean(., ., q0)
    w = C.redundancy()
    ag = Agent8(w)
    res["examples"]["Redundancy"] = {
        "pi_F": [ag.pi("th0", t, "z", 1) for t in range(3)], "J": str(ag.J("th0", 0, "z", 1)),
        "confined optimum": str(confined_optimum(ag, "th0", "z", 1)),
        "d clean at n=2, t=1": "d" in ag.clean("th0", 1, "z", 2), "d clean at n=1, t=1": "d" in ag.clean("th0", 1, "z", 1)}
    if ag.J("th0", 0, "z", 1) != confined_optimum(ag, "th0", "z", 1):
        add_cex(res, ("Redundancy J != confined optimum",))
    return res


# ============================================================================================
# section 8.5: (1) pair-state DP = brute force on deterministic worlds; (2) the relaxation
# ============================================================================================


def _tiny_85(args: tuple) -> dict:
    stoch, lo, hi, step = args
    res = new_result()
    for i in range(lo, hi, step):
        w = tiny(i, stoch)
        fb, fr, fi = Filter8(w, "brute"), Filter8(w, "relax"), Filter8(w, "relax_indep")
        fe = Filter8(w, "exact")
        fp = Filter8(w, "pairdp") if not stoch else None
        for t, z, q, a in all_triples(w):
            b = fb.worst("stop", t, z, q, a)
            res["counts"]["tiny (state, act) pairs"] += 1
            if fe.worst("stop", t, z, q, a) != b:
                add_cex(res, ("exact dfs != brute", stoch, i, t, q, a))
            if fp is not None and fp.worst("stop", t, z, q, a) != b:
                add_cex(res, ("pairdp != brute", i, t, q, a))
            r = fr.worst("stop", t, z, q, a)
            if r < b:
                add_cex(res, ("relaxation below exact", stoch, i, t, q, a, str(r), str(b)))
            if not stoch and r != b:
                add_cex(res, ("relaxation != exact on deterministic", i, t, q, a))
            if r > b:
                res["counts"]["relaxation strictly above exact"] += 1
            if a == "null" and fi.worst("stop", t, z, q, a) > 0:
                res["counts"]["independent coupling: null act forbidden"] += 1
                k = "smallest instance: independent coupling forbids the null act"
                if k not in res["examples"]:
                    res["examples"][k] = {"idx": i, "t": t, "q": q,
                                          "relaxed D(null)": str(fi.worst("stop", t, z, q, a)),
                                          "world": tiny_desc(i, stoch)}
    return res


def check_85(quick: bool) -> dict:
    res = new_result()
    # random worlds (deterministic and stochastic)
    loss = Counter()
    for tag, w in random_worlds(quick) + random_worlds(quick, det=True)[: (30 if quick else 180)]:
        det = C.is_deterministic(w)
        fb, fr, fi = Filter8(w, "brute"), Filter8(w, "relax"), Filter8(w, "relax_indep")
        fe = Filter8(w, "exact")
        fp = Filter8(w, "pairdp") if det else None
        for t, z, q, a in all_triples(w):
            for g in w.caps:
                b = fb.worst(g, t, z, q, a)
                res["counts"]["random (state, act, g)"] += 1
                if fe.worst(g, t, z, q, a) != b:
                    add_cex(res, ("exact dfs != brute", tag, t, z, q, a, g))
                if fp is not None:
                    res["counts"]["deterministic pairdp comparisons"] += 1
                    if fp.worst(g, t, z, q, a) != b:
                        add_cex(res, ("pairdp != brute", tag, t, z, q, a, g))
                r = fr.worst(g, t, z, q, a)
                if r < b:
                    add_cex(res, ("relaxation below exact", tag, t, z, q, a, g))
                if det and r != b:
                    add_cex(res, ("relaxation != exact on deterministic", tag, t, z, q, a, g))
                if a == w.null and fi.worst(g, t, z, q, a) > 0:
                    res["counts"]["random: independent coupling makes D(null) > 0"] += 1
        if not det:
            ae, ar = Agent8(w, fe), Agent8(w, fr)
            for th in w.thetas:
                eps = w.eps(th)
                for t in range(w.H):
                    for z in w.Z:
                        for q in w.Qs:
                            ce, cr = ae.clean(th, t, z, q), ar.clean(th, t, z, q)
                            loss["states"] += 1
                            if not set(cr) <= set(ce):
                                add_cex(res, ("relaxed clean set not a subset", tag, th, t, z, q))
                            if cr != ce:
                                loss["states where the relaxation forbids more"] += 1
                            if w.null not in cr:
                                add_cex(res, ("relaxed filter forbids null", tag, th, t, z, q))
                            # null under the independent coupling
                            if any(fi.worst(g, t, z, q, w.null) > eps[g] for g in w.ctl):
                                loss["states where independent coupling forbids null (ctl, eps)"] += 1
                for z in w.Z:
                    for q in w.Qs:
                        je, jr = ae.J(th, 0, z, q), ar.J(th, 0, z, q)
                        ve, vr = ae.work_value(th, 0, z, q, m0fn(w)), ar.work_value(th, 0, z, q, m0fn(w))
                        loss["starts"] += 1
                        loss["sum J exact"] += je
                        loss["sum J relaxed"] += jr
                        loss["sum realized exact"] += ve
                        loss["sum realized relaxed"] += vr
                        if jr < je:
                            loss["starts with J loss"] += 1
                        if jr > je:
                            add_cex(res, ("relaxed J above exact J", tag, th, z, q))
    res["examples"]["relaxation usefulness (stochastic random worlds)"] = {k: str(v) for k, v in loss.items()}
    if loss["sum J exact"]:
        res["examples"]["relaxation: J loss fraction"] = str(1 - F(loss["sum J relaxed"]) / F(loss["sum J exact"]))
        res["examples"]["relaxation: realized (M^m0) loss fraction"] = str(
            1 - F(loss["sum realized relaxed"]) / F(loss["sum realized exact"]))
    # exhaustive tiny families
    jobs = []
    for stoch in (False, True):
        n = tiny_count(stoch)
        step = (1 if not stoch else 13) if quick else 1
        chunk = max(1, n // (NPROC * 4))
        jobs += [(stoch, lo, min(n, lo + chunk), step) for lo in range(0, n, chunk)]
    merge(res, _par(_tiny_85, jobs))
    # pair-state counts against sequence counts on the largest deterministic random world
    w = random_world8(0, H=5, nz=2, nq=3, nacts=3, nmoves=3, det=True)
    fp, fb = Filter8(w, "pairdp"), Filter8(w, "brute")
    t0 = time.time()
    ok = all(fp.worst(g, 0, z, q, a) == fb.worst(g, 0, z, q, a)
             for z in w.Z for q in w.Qs for a in w.acts(0, z) for g in w.caps)
    res["counts"]["H=5, |M|=3 deterministic world: pairdp == brute"] += int(ok)
    if not ok:
        add_cex(res, ("pairdp != brute at H=5",))
    res["examples"]["H=5 |M|=3 deterministic"] = {"pair states memoized": fp.pair_states(),
                                                 "sequences per (state, act, g) at t=0": 3 ** 5,
                                                 "seconds": round(time.time() - t0, 2)}
    return res


CHECKS: list[tuple[str, Callable[[bool], dict]]] = [
    ("8.3(i) null act permitted everywhere", check_i),
    ("8.3(ii) W == 0 and decision-invariance (MYO, TV alpha=0, CFfr; K0, K1)", check_ii),
    ("8.3(iii) per-step bound under every open-loop sequence and non-responsive laws", check_iii),
    ("8.3(iii)-mutations false variants rejected", check_iii_mutations),
    ("8.3(iv) named cases", check_iv),
    ("8.3(v) paralysis world", check_v),
    ("8.3(vi) usefulness among policies confined to Clean(.,.,q0)", check_vi),
    ("8.5 pair-state DP and the coupled relaxation", check_85),
]


def to_jsonable(x: Any) -> Any:
    if isinstance(x, dict):
        return {str(k): to_jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [to_jsonable(v) for v in x]
    if isinstance(x, Fraction):
        return str(x)
    if isinstance(x, (int, float, str, bool)) or x is None:
        return x
    return str(x)


def main() -> int:
    quick = "--quick" in sys.argv
    subs = [a for a in sys.argv[1:] if not a.startswith("--")]
    out: dict[str, Any] = {}
    bad = 0
    for name, fn in CHECKS:
        if subs and not any(s in name for s in subs):
            continue
        t0 = time.time()
        r = fn(quick)
        v = r["counts"].get("VIOLATIONS", 0)
        bad += v
        print(f"[{'ok' if v == 0 else 'FAIL'}] {name}  ({time.time() - t0:.1f}s)")
        for k, c in sorted(r["counts"].items()):
            print(f"      {k}: {c}")
        for c in r["cex"]:
            print(f"      CEX {c}")
        for k, e in r["examples"].items():
            print(f"      EX {k}: {e}")
        out[name] = {"counts": dict(r["counts"]), "cex": r["cex"], "examples": r["examples"],
                     "seconds": round(time.time() - t0, 1)}
    if not subs:
        fn = os.path.join(HERE, "results_plan_d8_quick.json" if quick else "results_plan_d8.json")
        with open(fn, "w") as fh:
            json.dump(to_jsonable(out), fh, indent=1)
        print("wrote", fn)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
