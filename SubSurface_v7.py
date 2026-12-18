# -*- coding: utf-8 -*-
"""
SubSurface_v7.py - revision experiments for the change-aware reliability-gated sensor fusion study (extends SubSurface_v6.py, which is unchanged; every v6 result is reproduced by v6 itself).

EVERYTHING HERE IS A SIMULATION UNDER STATED ASSUMPTIONS. No field data are used. The planar truss of E12 is a simplified numerical benchmark, not an engineering design or a certified scaffold model.

E9   Sensitivity of the reliability gate to its model-rejection tolerance delta (0, 1, 2.5, 5, 7.5, 10, 20, infinity) and to a rolling likelihood window, in both domains and all six scenarios.
E10  Correlated hazards: modification events drawn with a Gaussian copula (latent correlation rho 0 to 0.9) within spatial clusters (utilities: 10 adjacent segments; scaffold: a bay) or site-wide
     (common cause). Structure-level probability of an unsafe scaffold under independence (I), with the sharp dependence-free upper bound given the marginals (B), and with a latent-correlation
     model whose correlation is estimated on calibration worlds (C).
E11  Operational cost of abstention: withheld decisions, inspections with and without batching, and the cost ratio above which the gate is cheaper than the ungated estimator.
E12  A mechanics-derived scaffold criterion: a planar pin-jointed truss of the 240 members (20 bays, 3 lifts; ledgers, standards, diagonals, ties) under vertical and lateral load; a configuration
     of missing members is unsafe if a member exceeds its axial capacity or the largest displacement exceeds a multiple of the intact one. The comparison of E1/E7 is repeated with these labels.
E13  Published decision rules on identical evidence: Bayesian model averaging over the six alternatives, the fixed worst-case envelope (no rejection), a calibrated reject option (threshold chosen
     on calibration sites for a risk target) and a risk-controlling threshold with a site-clustered upper confidence bound.

Usage
  python SubSurface_v7.py --demo
  python SubSurface_v7.py --reproduce --out results_v7 --seed 42 [--quick]
"""
import argparse
import json
import os
import sys
import time

import numpy as np
from scipy.special import ndtr, ndtri
from scipy.stats import multivariate_normal, t as student_t

import SubSurface_MC as S
import SubSurface_v6 as V

VERSION = "2.2.0"
DELTAS = (0.0, 1.0, 2.5, 5.0, 7.5, 10.0, 20.0, np.inf)
WINDOW = 24                                  # rolling window of the likelihood: the last two surveys
ALPHA_RC = 0.01                              # risk target of the calibrated reject option and of the risk-controlling threshold
BLOCK = 10                                   # utility segments per spatial cluster and per inspection visit (50 m)
CORR_RHO = (0.0, 0.1, 0.3, 0.5, 0.7, 0.9)
GH_Z, GH_W = np.polynomial.hermite_e.hermegauss(40)
GH_W = GH_W / np.sqrt(2.0 * np.pi)


def dkey(d):
    return "inf" if not np.isfinite(d) else ("%g" % d)


# ----------------------------------------------------------------------------------------------------------------
# Gate with a configurable tolerance, Bayesian model averaging
# ----------------------------------------------------------------------------------------------------------------
def member_outputs(world, site, par, **kw):
    return [V.run_estimator(world, site, par, "D2", **{**kw, **m}) for _, m in V.GATE_MEMBERS]


def windowed(ll, window):
    """log-likelihood accumulated over the last `window` epochs only (ll is cumulative along axis 1)"""
    T1 = ll.shape[1]
    idx = np.arange(T1) - window
    prev = np.where((idx >= 0)[None, :, None], ll[:, np.clip(idx, 0, None), :], 0.0)
    return ll - prev


def gate_combine(outs, delta, window=None):
    """retained set M_t(delta) = {m : l_max - l_m <= delta}; gated probability = max over the retained set. Returns (P_gate, number retained (T+1, R))"""
    ll = np.stack([o[1] for o in outs])
    if window:
        ll = windowed(ll, window)
    keep = np.ones_like(ll, bool) if not np.isfinite(delta) else ll >= ll.max(0, keepdims=True) - delta
    Ps = np.stack([o[0] for o in outs])
    return np.where(keep[..., None], Ps, 0.0).max(0), keep.sum(0)


def bma(outs):
    """Bayesian model averaging with equal prior weights: weights proportional to the survey predictive likelihood"""
    ll = np.stack([o[1] for o in outs])
    w = np.exp(ll - ll.max(0, keepdims=True))
    w = w / w.sum(0, keepdims=True)
    Ps = np.stack([o[0] for o in outs])
    return (w[..., None] * Ps).sum(0)


# ----------------------------------------------------------------------------------------------------------------
# Decisions, cost of abstention
# ----------------------------------------------------------------------------------------------------------------
def _entries(x):
    prev = np.concatenate([np.zeros_like(x[:1]), x[:-1]], 0)
    return x & ~prev


def holds_metrics(d, truth, groups=None):
    """d: decisions (0 release, 1 verify, 2 escalate), bool truth of the hazard; shape (T+1, R, N) or (T+1, R). Per 1000 decision units:
    withheld decisions (verify or escalate), withheld decisions of units that were not hazardous (the cost of abstention: inspections that find nothing), verifications,
    entries into the verify state (one inspection per entry, its result assumed to hold while the unit stays in that state: a lower bound on the inspections; every verify decision is the
    upper bound), batched visits (utilities: one visit per 10-segment block and epoch with any verify decision) and unsafe releases"""
    n = d.size
    held = d != 0
    ver = d == 1
    out = dict(n=float(n), held_per_1000=1000.0 * held.sum() / n, held_safe_per_1000=1000.0 * (held & ~truth).sum() / n, verify_per_1000=1000.0 * ver.sum() / n,
               verify_entries_per_1000=1000.0 * _entries(ver).sum() / n, escalate_per_1000=1000.0 * (d == 2).sum() / n, unsafe_per_1000=1000.0 * ((d == 0) & truth).sum() / n)
    runs = _entries(ver).sum()
    out["mean_verify_epochs"] = float(ver.sum() / runs) if runs else np.nan
    if groups is not None and d.ndim == 3:
        G = groups.max() + 1
        gb = np.zeros(d.shape[:2] + (G,), bool)
        for g in range(G):
            gb[..., g] = ver[..., groups == g].any(-1)
        out["visits_per_1000"] = 1000.0 * gb.sum() / n
        out["visit_entries_per_1000"] = 1000.0 * _entries(gb).sum() / n
    return out


def world_risk_tail(released, truth):
    """conditional risk of the released decisions of each simulated world (pooled over epochs and elements); worlds without a release are left out"""
    ax = tuple(i for i in range(released.ndim) if i != 1)
    rel = released.sum(ax); bad = (released & truth).sum(ax)
    ok = rel > 0
    return (bad[ok] / rel[ok]).tolist()


def evaluate_P(P, world, site, dom, ta=V.TAU_A, ts=V.TAU_S, struct_fn=None, truth=None):
    """element (utilities) or structure (scaffold) decision metrics, risk-coverage curve, cost-of-abstention metrics, per-world risks"""
    out = {}
    if dom == "utility":
        h = world["h"]
        d = V.decide(P, ta)
        rel = d == 0
        out["dec"] = V.element_metrics(P, world, ta)
        out["curve"] = V.rc_curve(P, h)
        out["cost"] = holds_metrics(d, h, np.arange(site["N"]) // BLOCK)
        out["tail"] = world_risk_tail(rel, h)
    else:
        Pu = (struct_fn or V.structure_unsafe_prob)(P, site)
        tr = V.structure_unsafe_truth(world["h"], site) if truth is None else truth
        cont = Pu <= ts
        out["dec"] = V.structure_metrics(Pu, tr, ts)
        out["dec"]["release"] = float(cont.sum()); out["dec"]["unsafe"] = float((cont & tr).sum())
        out["curve"] = V.rc_curve(Pu, tr)
        out["cost"] = holds_metrics(np.where(cont, 0, np.where(Pu >= V.TAU_P, 2, 1)).astype(np.int8), tr)
        out["tail"] = world_risk_tail(cont[..., None], tr[..., None])
    return out


DKEYS = ["coverage", "cond_risk", "unsafe_prob", "release", "unsafe"]
CKEYS = ["held_per_1000", "held_safe_per_1000", "verify_per_1000", "verify_entries_per_1000", "escalate_per_1000", "unsafe_per_1000", "mean_verify_epochs", "visits_per_1000",
         "visit_entries_per_1000"]


def summarise(rows):
    rec = dict(dec=V.agg([r["dec"] for r in rows], [k for k in DKEYS if k in rows[0]["dec"]]),
               curve=[V.ci([r["curve"][j] for r in rows]) for j in range(V.CGRID.size)],
               cost=V.agg([r["cost"] for r in rows], [k for k in CKEYS if k in rows[0]["cost"]]))
    tail = np.concatenate([np.asarray(r["tail"], float) for r in rows]) if rows else np.array([])
    rec["tail"] = dict(n_worlds=int(tail.size), p90=float(np.quantile(tail, 0.9)) if tail.size else None, p99=float(np.quantile(tail, 0.99)) if tail.size else None,
                       share_above_5pct=float((tail > 0.05).mean()) if tail.size else None)
    return rec


# ----------------------------------------------------------------------------------------------------------------
# Calibrated reject option and risk-controlling threshold (on separate calibration sites, nominal world)
# ----------------------------------------------------------------------------------------------------------------
TGRID = np.concatenate([[0.0], np.logspace(-7, 0, 400)])


def calibrate_thresholds(seed, dom, par, n_sites=10, R=40, alpha=ALPHA_RC):
    cnt, haz = [], []
    for k in range(n_sites):
        rng = V.rng_for(seed, "rc-cal-" + dom, k)
        site = V.make_site(rng, dom)
        sens = V.allocate("uniform", site, int(round(0.10 * site["N"])), rng)
        w = V.simulate_world(rng, site, R, None, sens)
        P = V.run_estimator(w, site, par, "D2")[0]
        if dom == "utility":
            s, tr = P, w["h"]
        else:
            s, tr = V.structure_unsafe_prob(P, site), V.structure_unsafe_truth(w["h"], site)
        c, _ = np.histogram(s.ravel(), bins=TGRID); hz, _ = np.histogram(s[tr].ravel(), bins=TGRID)
        cnt.append(np.cumsum(c)); haz.append(np.cumsum(hz))
    cnt, haz = np.array(cnt, float), np.array(haz, float)
    thr = TGRID[1:]
    pooled = haz.sum(0) / np.maximum(cnt.sum(0), 1)
    site_risk = np.where(cnt > 0, haz / np.maximum(cnt, 1), np.nan)
    n_def = np.isfinite(site_risk).sum(0)
    mean = np.nanmean(np.where(np.isfinite(site_risk), site_risk, np.nan), 0) if np.isfinite(site_risk).any() else np.full(thr.size, np.nan)
    sd = np.array([np.nanstd(site_risk[:, j], ddof=1) if n_def[j] > 1 else np.inf for j in range(thr.size)])
    ucb = mean + np.array([student_t.ppf(0.95, max(n - 1, 1)) if n > 1 else np.inf for n in n_def]) * sd / np.sqrt(np.maximum(n_def, 1))

    def fixed_sequence(risk):
        """scan from the most conservative threshold upward and stop at the first one that violates the target (fixed-sequence testing)"""
        last = 0.0
        started = False
        for j in range(thr.size):
            if cnt.sum(0)[j] == 0:
                continue
            if not np.isfinite(risk[j]) or risk[j] > alpha:
                if started:
                    break
                continue
            started = True
            last = thr[j]
        return float(last)
    t_cro = fixed_sequence(pooled)
    t_rcp = fixed_sequence(ucb)
    return dict(alpha=alpha, cro=t_cro, rcp=t_rcp, n_sites=n_sites, R=R)


# ----------------------------------------------------------------------------------------------------------------
# E9 + E11 + E13: one pass over the six scenarios with the gate members computed once per world
# ----------------------------------------------------------------------------------------------------------------
G_NAMES = ["G_" + dkey(d) for d in DELTAS] + ["G_win"]
E13_NAMES = ["D2", "BMA", "ENV", "CRO", "RCP", "G_5"]


def exp_gate_policies(seed, dom, n_sites, R, par, thr, log, scenarios=None):
    names = ["D2", "BMA", "CRO", "RCP"] + G_NAMES
    out = {}
    for scen_name in (scenarios or V.SCENARIOS):
        sc = V.SCENARIOS[scen_name]
        rows = {m: [] for m in names}
        kept = {dkey(d): [] for d in DELTAS}
        kept_win = []
        for k in range(n_sites):
            site = V.site_for(seed, dom, k)
            sens = V.sensors_budget("uniform", 0.10, seed, dom)(site, k)
            w = V.simulate_world(V.world_rng(seed, dom, "e9-" + scen_name, k), site, R, sc, sens)
            outs = member_outputs(w, site, par)
            Pn = outs[0][0]
            rows["D2"].append(evaluate_P(Pn, w, site, dom))
            rows["BMA"].append(evaluate_P(bma(outs), w, site, dom))
            if dom == "utility":
                rows["CRO"].append(evaluate_P(Pn, w, site, dom, ta=thr["cro"]))
                rows["RCP"].append(evaluate_P(Pn, w, site, dom, ta=thr["rcp"]))
            else:
                rows["CRO"].append(evaluate_P(Pn, w, site, dom, ts=thr["cro"]))
                rows["RCP"].append(evaluate_P(Pn, w, site, dom, ts=thr["rcp"]))
            for d in DELTAS:
                Pg, nk = gate_combine(outs, d)
                rows["G_" + dkey(d)].append(evaluate_P(Pg, w, site, dom))
                kept[dkey(d)].append(float(nk.mean()))
            Pw, nkw = gate_combine(outs, 5.0, WINDOW)
            rows["G_win"].append(evaluate_P(Pw, w, site, dom))
            kept_win.append(float(nkw.mean()))
        rec = {m: summarise(rows[m]) for m in names}
        rec["ENV"] = rec["G_inf"]
        rec["retained"] = {kk: V.ci(v) for kk, v in kept.items()}
        rec["retained_win"] = V.ci(kept_win)
        out[scen_name] = rec
        log("   gate policies %s %s" % (dom, scen_name))
    return out


# ----------------------------------------------------------------------------------------------------------------
# E10: correlated hazards
# ----------------------------------------------------------------------------------------------------------------
class _CorrRNG:
    """wraps a numpy Generator: the first two calls of random() with the event-array shape (the authorized and the unauthorized event uniforms of SubSurface_v6.simulate_world) return
    Gaussian-copula uniforms; every other draw is delegated unchanged, so that the world logic of v6 is reused exactly"""

    def __init__(self, rng, shape, groups, rho):
        self._rng = rng
        self._queue = []
        if rho > 0:
            for _ in range(2):
                zg = rng.standard_normal(shape[:2] + (int(groups.max()) + 1,))
                e = rng.standard_normal(shape)
                self._queue.append(ndtr(np.sqrt(rho) * zg[..., groups] + np.sqrt(1.0 - rho) * e))
        self._shape = tuple(shape)

    def random(self, size=None):
        if self._queue and size is not None and tuple(np.atleast_1d(size)) == self._shape:
            return self._queue.pop(0)
        return self._rng.random(size)

    def __getattr__(self, name):
        return getattr(self._rng, name)


def corr_groups(site, structure):
    N = site["N"]
    if structure == "common_cause":
        return np.zeros(N, int)
    if site["dom"] == "utility":
        return np.arange(N) // BLOCK
    return np.asarray(site["bay"], int)


def simulate_world_corr(rng, site, R, rho, structure, scen=None, sensors=None):
    g = corr_groups(site, structure)
    shape = (V.T_EPOCHS + 1, R, site["N"])
    return V.simulate_world(_CorrRNG(rng, shape, g, rho), site, R, scen, sensors)


def event_phi(lam, rho):
    """correlation (phi coefficient) of two binary event indicators with marginal probability lam under a Gaussian copula with latent correlation rho"""
    if rho <= 0:
        return 0.0
    c = ndtri(lam)
    p11 = multivariate_normal(mean=[0, 0], cov=[[1, rho], [rho, 1]]).cdf([c, c])
    return float((p11 - lam * lam) / (lam * (1 - lam)))


def latent_rho_from_pairs(p, p11):
    """latent Gaussian correlation that reproduces the joint probability p11 of two indicators with marginal p (bisection)"""
    if p <= 0 or p11 <= p * p:
        return 0.0
    c = ndtri(p)
    lo, hi = 0.0, 0.999
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        v = multivariate_normal(mean=[0, 0], cov=[[1, mid], [mid, 1]]).cdf([c, c])
        lo, hi = (mid, hi) if v < p11 else (lo, mid)
    return 0.5 * (lo + hi)


def estimate_hazard_rho(seed, dom, rho, structure, n_sites=12, R=40):
    """latent correlation of the hazard states within a group, estimated on calibration worlds of the correlated process (labels known on calibration sites)"""
    s1 = s11 = n1 = n11 = 0.0
    for k in range(n_sites):
        rng = V.rng_for(seed, "corr-cal-%s-%s-%g" % (dom, structure, rho), k)
        site = V.make_site(rng, dom)
        w = simulate_world_corr(rng, site, R, rho, structure)
        h = w["h"][1:].astype(float)
        g = corr_groups(site, structure)
        for gg in np.unique(g):
            hm = h[..., g == gg]
            n = hm.shape[-1]
            if n < 2:
                continue
            Sg = hm.sum(-1)
            s1 += hm.sum(); n1 += hm.size
            s11 += (Sg * (Sg - 1)).sum(); n11 += Sg.size * n * (n - 1)
    p = s1 / max(n1, 1); p11 = s11 / max(n11, 1)
    return dict(p=float(p), p11=float(p11), rho_h=float(latent_rho_from_pairs(p, p11)))


def structure_unsafe_bound(P, site):
    """sharp upper bound on P(structure unsafe) given only the member marginals (no dependence assumption): union bound over the critical members and the bays,
    and P(at least k of a bay) <= E[count]/k (attained by some joint distribution with these marginals)"""
    crit, bay = site["crit"], site["bay"]
    kb = int(site.get("kbay", 2))
    s = P[..., crit].sum(-1) if crit.any() else np.zeros(P.shape[:-1])
    for b in range(bay.max() + 1):
        m = (bay == b) & ~crit
        if m.any():
            s = s + np.minimum(1.0, P[..., m].sum(-1) / kb)
    return np.minimum(1.0, s)


def structure_unsafe_copula(P, site, rho, groups):
    """P(structure unsafe) when the member hazards are dependent through a latent Gaussian group variable with correlation rho (conditional independence given the group variable;
    Gauss-Hermite quadrature over it). rho = 0 gives the independence result."""
    if rho <= 1e-6:
        return V.structure_unsafe_prob(P, site)
    c = ndtri(np.clip(P, 1e-12, 1 - 1e-12))
    safe = np.ones(P.shape[:-1])
    for g in np.unique(groups):
        m = groups == g
        sub = dict(crit=site["crit"][m], bay=np.unique(site["bay"][m], return_inverse=True)[1], kbay=site.get("kbay", 2))
        acc = np.zeros(P.shape[:-1])
        for z, wz in zip(GH_Z, GH_W):
            pz = ndtr((c[..., m] - np.sqrt(rho) * z) / np.sqrt(1.0 - rho))
            acc += wz * (1.0 - V.structure_unsafe_prob(pz, sub))
        safe *= np.clip(acc, 0.0, 1.0)
    return 1.0 - safe


def exp_correlated(seed, dom, n_sites, R, par, log):
    lam = V.DOMAINS[dom]["lam_A"]
    out = dict(event_phi={("%g" % r): event_phi(lam, r) for r in CORR_RHO}, configs={})
    structures = ("clustered", "common_cause") if dom == "utility" else ("bay", "common_cause")
    for st in structures:
        for rho in CORR_RHO:
            key = "%s|%g" % (st, rho)
            est = estimate_hazard_rho(seed, dom, rho, st) if dom == "scaffold" else None
            names = ["S1", "D2", "G"] if dom == "utility" else ["S1_I", "D2_I", "D2_B", "D2_C", "G_I", "G_B", "G_C"]
            rows = {m: [] for m in names}
            kept, prev = [], []
            for k in range(n_sites):
                site = V.site_for(seed, dom, k)
                sens = V.sensors_budget("uniform", 0.10, seed, dom)(site, k)
                w = simulate_world_corr(V.world_rng(seed, dom, "e10-%s-%g" % (st, rho), k), site, R, rho, st, None, sens)
                outs = member_outputs(w, site, par)
                Pd, (Pg, nk) = outs[0][0], gate_combine(outs, 5.0)
                Ps1 = V.run_estimator(w, site, par, "S1")[0]
                kept.append(float(nk.mean()))
                if dom == "utility":
                    for m, P in (("S1", Ps1), ("D2", Pd), ("G", Pg)):
                        rows[m].append(evaluate_P(P, w, site, dom))
                    prev.append(float(w["h"].mean()))
                else:
                    g = corr_groups(site, st)
                    rh = est["rho_h"]
                    fI = V.structure_unsafe_prob
                    fB = structure_unsafe_bound
                    fC = (lambda P_, s_, rh=rh, g=g: structure_unsafe_copula(P_, s_, rh, g))
                    truth = V.structure_unsafe_truth(w["h"], site)
                    prev.append(float(truth.mean()))
                    for m, P, f in (("S1_I", Ps1, fI), ("D2_I", Pd, fI), ("D2_B", Pd, fB), ("D2_C", Pd, fC), ("G_I", Pg, fI), ("G_B", Pg, fB), ("G_C", Pg, fC)):
                        rows[m].append(evaluate_P(P, w, site, dom, struct_fn=f, truth=truth))
            out["configs"][key] = dict(structure=st, rho=rho, hazard_rho=est, prevalence=V.ci(prev), retained=V.ci(kept), methods={m: summarise(rows[m]) for m in names})
            log("   correlated %s %s rho=%g" % (dom, st, rho))
    return out


# ----------------------------------------------------------------------------------------------------------------
# E12: planar truss benchmark of the scaffold
# ----------------------------------------------------------------------------------------------------------------
TRUSS = dict(bays=20, lifts=3, bay_w=2.5, lift_h=2.0, E=210e9, A=4.53e-4, I=1.16e-7, fy=235e6, tie_k=5.0e6, tie_cap=10.0e3, node_V=1.0, wind_ratio=0.05, util_target=0.5, u_factor=2.0, k_ground=1e-3)
MTYPES = ("ledger", "standard", "diagonal", "tie")


class Truss:
    """planar pin-jointed truss of one scaffold face: columns 0..bays, rows 0..lifts (row 0 pinned to the ground). Member i (0..239) belongs to bay i // 12; per bay and lift:
    ledger (top of the lift), standard (right column of the bay), diagonal (alternating direction), tie (horizontal restraint of the right node to the facade, idealized in-plane).
    The three standards of column 0 are not monitored and always present. Loads: a vertical load at every node above the ground and a horizontal (wind) load of wind_ratio of it."""

    def __init__(self, cfg=TRUSS):
        c = dict(cfg)
        self.c = c
        nb, nl, bw, lh = c["bays"], c["lifts"], c["bay_w"], c["lift_h"]
        self.nid = lambda i, j: i * (nl + 1) + j
        nn = (nb + 1) * (nl + 1)
        xy = np.array([[i * bw, j * lh] for i in range(nb + 1) for j in range(nl + 1)], float)
        free = np.array([self.nid(i, j) for i in range(nb + 1) for j in range(1, nl + 1)])
        dof = -np.ones((nn, 2), int)
        dof[free] = np.arange(2 * free.size).reshape(-1, 2)
        self.ndof = 2 * free.size
        self.members = []                                         # (type, node a, node b or None for a tie, monitored index or -1)
        for b in range(nb):
            for l in range(1, nl + 1):
                self.members.append(("ledger", self.nid(b, l), self.nid(b + 1, l)))
                self.members.append(("standard", self.nid(b + 1, l - 1), self.nid(b + 1, l)))
                if (b + l) % 2:
                    self.members.append(("diagonal", self.nid(b, l - 1), self.nid(b + 1, l)))
                else:
                    self.members.append(("diagonal", self.nid(b + 1, l - 1), self.nid(b, l)))
                self.members.append(("tie", self.nid(b + 1, l), None))
        self.n_mon = len(self.members)
        for l in range(1, nl + 1):
            self.members.append(("standard", self.nid(0, l - 1), self.nid(0, l)))
        self.mtype = np.array([MTYPES.index(m[0]) for m in self.members[:self.n_mon]])
        self.blocks = []
        caps_t, caps_c = [], []
        for typ, a, b2 in self.members:
            if b2 is None:
                dvec = np.array([1.0, 0.0]); k = c["tie_k"]; L = 0.5
                idx = dof[a]
                ke = k * np.outer(dvec, dvec)
                caps_t.append(c["tie_cap"]); caps_c.append(c["tie_cap"])
                self.blocks.append((idx, ke, dvec, k, None))
            else:
                d = xy[b2] - xy[a]; L = float(np.hypot(*d)); dvec = d / L
                k = c["E"] * c["A"] / L
                idx = np.concatenate([dof[a], dof[b2]])
                v = np.concatenate([-dvec, dvec])
                ke = k * np.outer(v, v)
                caps_t.append(c["A"] * c["fy"]); caps_c.append(min(c["A"] * c["fy"], np.pi ** 2 * c["E"] * c["I"] / L ** 2))
                self.blocks.append((idx, ke, v, k, None))
        self.cap_t, self.cap_c = np.array(caps_t), np.array(caps_c)
        self.K0 = np.eye(self.ndof) * c["k_ground"]
        for idx, ke, _, _, _ in self.blocks:
            ok = idx >= 0
            self.K0[np.ix_(idx[ok], idx[ok])] += ke[np.ix_(ok, ok)]
        F = np.zeros(self.ndof)
        for i in range(nb + 1):
            for j in range(1, nl + 1):
                F[dof[self.nid(i, j), 1]] -= 1.0
                F[dof[self.nid(i, j), 0]] += c["wind_ratio"]
        self.F_unit = F
        u, N = self._solve(self.K0, F)
        util = self._util(N)
        self.scale = c["util_target"] / util[[i for i, m in enumerate(self.members) if m[0] == "standard"]].max()   # load factor: the most used intact standard at util_target
        self.F = F * self.scale
        u0, N0 = self._solve(self.K0, self.F)
        self.u0 = np.abs(u0).max()
        self.util0 = self._util(N0)

    def _solve(self, K, F):
        u = np.linalg.solve(K, F)
        N = np.array([k * (v @ np.where(idx >= 0, u[np.clip(idx, 0, None)], 0.0)) if idx.size == 4 else k * (v @ np.where(idx >= 0, u[np.clip(idx, 0, None)], 0.0))
                      for idx, _, v, k, _ in self.blocks])
        return u, N

    def _util(self, N):
        return np.where(N >= 0, N / self.cap_t, -N / self.cap_c)

    def response(self, removed):
        K = self.K0.copy()
        for i in removed:
            idx, ke, _, _, _ = self.blocks[i]
            ok = idx >= 0
            K[np.ix_(idx[ok], idx[ok])] -= ke[np.ix_(ok, ok)]
        u, N = self._solve(K, self.F)
        util = self._util(N)
        util[list(removed)] = 0.0
        return float(np.abs(u).max() / self.u0), float(util.max())

    def unsafe(self, removed):
        if len(removed) == 0:
            return False
        ur, um = self.response(removed)
        return bool(ur > self.c["u_factor"] or um > 1.0)


def truss_tables(tr):
    n = tr.n_mon
    single = np.array([tr.unsafe([i]) for i in range(n)])
    single_resp = [tr.response([i]) for i in range(n)]
    pairs = []
    for i in range(n):
        if single[i]:
            continue
        for j in range(i + 1, n):
            if not single[j] and tr.unsafe([i, j]):
                pairs.append((i, j))
    A = np.zeros((n, n))
    for i, j in pairs:
        A[i, j] = A[j, i] = 1.0
    return dict(single=single, pairs=pairs, A=A, single_resp=single_resp)


def mech_prob(P, tab):
    """P(unsafe) under independence to second order: 1 - prod_{single-critical}(1 - p_i) * prod_{critical pairs}(1 - p_i p_j); configurations that are unsafe only with three or more
    missing members are ignored in the probability (the truth labels include them)"""
    s = tab["single"]
    lp = np.log(np.clip(1 - P[..., s], 1e-300, None)).sum(-1) if s.any() else 0.0
    Q = P.reshape(-1, P.shape[-1])
    pair = 0.5 * np.einsum("ij,ij->i", Q @ tab["A"], Q).reshape(P.shape[:-1])
    return 1.0 - np.exp(lp - pair)


class MechTruth:
    def __init__(self, tr, tab):
        self.tr, self.tab, self.cache = tr, tab, {}
        self.pairset = set(tab["pairs"])

    def label(self, members):
        key = tuple(sorted(int(i) for i in members))
        if len(key) == 0:
            return False
        if any(self.tab["single"][i] for i in key):
            return True
        if len(key) == 2:
            return key in self.pairset
        if key not in self.cache:
            self.cache[key] = self.tr.unsafe(list(key))
        return self.cache[key]

    def truth(self, h):
        T1, R, N = h.shape
        out = np.zeros((T1, R), bool)
        tt, rr = np.nonzero(h.any(-1))
        for t, r in zip(tt, rr):
            out[t, r] = self.label(np.flatnonzero(h[t, r]))
        return out


def exp_mechanics(seed, n_sites, R, par, log):
    tr = Truss()
    tab = truss_tables(tr)
    mt = MechTruth(tr, tab)
    dom = "scaffold"
    by_type = {MTYPES[k]: dict(n=int((tr.mtype == k).sum()), single_critical=int((tab["single"] & (tr.mtype == k)).sum())) for k in range(4)}
    pair_types = {}
    for i, j in tab["pairs"]:
        key = "-".join(sorted((MTYPES[tr.mtype[i]], MTYPES[tr.mtype[j]])))
        pair_types[key] = pair_types.get(key, 0) + 1
    out = dict(truss=dict(cfg={k: v for k, v in TRUSS.items()}, load_scale=float(tr.scale), u0=float(tr.u0), intact_max_util=float(tr.util0.max()), by_type=by_type,
                          n_single_critical=int(tab["single"].sum()), n_critical_pairs=len(tab["pairs"]), pair_types=pair_types,
                          single_disp_ratio={MTYPES[k]: float(np.median([tab["single_resp"][i][0] for i in range(tr.n_mon) if tr.mtype[i] == k])) for k in range(4)},
                          single_max_util={MTYPES[k]: float(np.median([tab["single_resp"][i][1] for i in range(tr.n_mon) if tr.mtype[i] == k])) for k in range(4)}),
               scenarios={})
    fM = lambda P_, s_: mech_prob(P_, tab)                       # noqa: E731
    for scen in ("nominal", "combined"):
        names = ["S1", "D2", "G", "D2_synthetic_rule"]
        rows = {m: [] for m in names}
        prev, prev_syn = [], []
        for k in range(n_sites):
            site = V.site_for(seed, dom, k)
            sens = V.sensors_budget("uniform", 0.10, seed, dom)(site, k)
            w = V.simulate_world(V.world_rng(seed, dom, "e12-" + scen, k), site, R, V.SCENARIOS[scen], sens)
            truth = mt.truth(w["h"])
            prev.append(float(truth.mean())); prev_syn.append(float(V.structure_unsafe_truth(w["h"], site).mean()))
            Ps1 = V.run_estimator(w, site, par, "S1")[0]
            Pd = V.run_estimator(w, site, par, "D2")[0]
            Pg = V.run_gate(w, site, par)[0]
            rows["S1"].append(evaluate_P(Ps1, w, site, dom, struct_fn=fM, truth=truth))
            rows["D2"].append(evaluate_P(Pd, w, site, dom, struct_fn=fM, truth=truth))
            rows["G"].append(evaluate_P(Pg, w, site, dom, struct_fn=fM, truth=truth))
            rows["D2_synthetic_rule"].append(evaluate_P(Pd, w, site, dom, truth=truth))
        out["scenarios"][scen] = dict(prevalence=V.ci(prev), prevalence_synthetic_rule=V.ci(prev_syn), methods={m: summarise(rows[m]) for m in names})
        log("   mechanics %s" % scen)
    out["truth_cache_size"] = len(mt.cache)
    return out


# ----------------------------------------------------------------------------------------------------------------
# Self-tests
# ----------------------------------------------------------------------------------------------------------------
def selftests_v7(seed=42, verbose=True):
    res = []

    def rec(name, ok, detail):
        res.append(dict(name=name, passed=bool(ok), detail=detail))
        if verbose:
            print("  [%s] %s: %s" % ("PASS" if ok else "FAIL", name, detail))
    par = V.calibrate(seed, "scaffold", 3, 20)
    site = V.make_site(V.rng_for(seed, "st7", 0), "scaffold")
    w = V.simulate_world(V.rng_for(seed, "st7", 1), site, 6, V.SCENARIOS["combined"], np.arange(site["N"]) % 10 == 0)
    outs = member_outputs(w, site, par)
    Pg5, _ = gate_combine(outs, 5.0)
    Pv6 = V.run_gate(w, site, par)[0]
    rec("the configurable gate at delta = 5 reproduces the v6 gate exactly", bool(np.array_equal(Pg5, Pv6)), "max abs diff %.1e" % np.abs(Pg5 - Pv6).max())
    Pinf, _ = gate_combine(outs, np.inf)
    Pns = V.run_gate(w, site, par, select=False)[0]
    rec("delta = infinity equals the gate without selection (fixed worst-case envelope)", bool(np.array_equal(Pinf, Pns)), "max abs diff %.1e" % np.abs(Pinf - Pns).max())
    mono = True
    prevP = None
    for d in DELTAS:
        Pd_, nk = gate_combine(outs, d)
        if prevP is not None and (Pd_ < prevP - 1e-15).any():
            mono = False
        prevP = Pd_
    rec("the gated probability is non-decreasing in delta (nested retained sets), so coverage cannot increase with delta", mono, "checked over %d tolerances" % len(DELTAS))
    Pb = bma(outs)
    Ps = np.stack([o[0] for o in outs])
    rec("model averaging lies between the smallest and the largest alternative", bool((Pb >= Ps.min(0) - 1e-12).all() and (Pb <= Ps.max(0) + 1e-12).all()), "ok")
    # copula: marginal rate preserved and correlation present
    su = V.make_site(V.rng_for(seed, "st7", 2), "utility")
    w0 = simulate_world_corr(V.rng_for(seed, "st7", 3), su, 300, 0.7, "clustered")
    lam = V.DOMAINS["utility"]["lam_A"] + V.DOMAINS["utility"]["lam_U"]
    rate = w0["E"][1:].mean()
    rec("the copula preserves the marginal event rate", abs(rate - lam) / lam < 0.15, "%.5f vs %.5f" % (rate, lam))
    g = corr_groups(su, "clustered")
    E = w0["E"][1:].astype(float)
    same = np.mean([(E[..., g == gg].sum(-1) >= 2).mean() for gg in range(3)])
    wi = V.simulate_world(V.rng_for(seed, "st7", 4), su, 300, None, None)
    Ei = wi["E"][1:].astype(float)
    indep = np.mean([(Ei[..., g == gg].sum(-1) >= 2).mean() for gg in range(3)])
    rec("events are clustered under rho = 0.7 (two or more events in a 10-segment cluster far more often than under independence)", same > 5 * max(indep, 1e-6), "%.5f vs %.5f" % (same, indep))
    # structure probability: copula at rho -> 0 equals independence; bound >= independence
    P = np.clip(V.rng_for(seed, "st7", 5).random((3, 2, site["N"])) * 0.05, 0, 1)
    Pi = V.structure_unsafe_prob(P, site)
    Pc0 = structure_unsafe_copula(P, site, 1e-9, site["bay"])
    Pc1 = structure_unsafe_copula(P, site, 1e-4, site["bay"])
    Pb_ = structure_unsafe_bound(P, site)
    rec("the latent-correlation structure probability tends to independence as rho -> 0", bool(np.abs(Pc1 - Pi).max() < 1e-3 and np.allclose(Pc0, Pi)), "max abs diff %.1e" % np.abs(Pc1 - Pi).max())
    rec("the dependence-free bound is never below the independence probability", bool((Pb_ >= Pi - 1e-12).all()), "min margin %.2e" % (Pb_ - Pi).min())
    # copula structure probability against Monte Carlo of the latent model (one bay)
    tiny = dict(crit=np.array([1, 0, 0, 0, 0, 0], bool), bay=np.zeros(6, int), kbay=2)
    pp = np.array([[0.05, 0.1, 0.2, 0.1, 0.05, 0.15]])
    rng = V.rng_for(seed, "st7", 6)
    zg = rng.standard_normal(400000)[:, None]
    zz = np.sqrt(0.5) * zg + np.sqrt(0.5) * rng.standard_normal((400000, 6))
    hh = zz < ndtri(pp)
    mc = V.structure_unsafe_truth(hh, tiny).mean()
    an = float(structure_unsafe_copula(pp, tiny, 0.5, np.zeros(6, int))[0])
    rec("the latent-correlation structure probability agrees with Monte Carlo of the same model", abs(mc - an) < 0.004, "%.4f vs %.4f" % (an, mc))
    # truss
    tr = Truss()
    ur, um = tr.response([])
    rec("the intact truss is stable and the most used standard is at the target utilization", bool(abs(ur - 1) < 1e-9 and abs(tr.util0[[i for i, m in enumerate(tr.members) if m[0] == 'standard']].max() - TRUSS["util_target"]) < 1e-9),
        "util %.3f" % tr.util0.max())
    diag_tie = [i for i in range(tr.n_mon) if tr.mtype[i] in (2, 3)]
    ur2, _ = tr.response(diag_tie)
    rec("removing every diagonal and tie leaves a mechanism (displacement grows without bound)", ur2 > 1e3, "displacement ratio %.1e" % ur2)
    tab = dict(single=np.zeros(tr.n_mon, bool), A=np.zeros((tr.n_mon, tr.n_mon)))
    tab["single"][[1, 5]] = True
    tab["A"][10, 20] = tab["A"][20, 10] = 1.0
    Pq = np.zeros((1, 1, tr.n_mon)); Pq[..., [1, 5, 10, 20]] = [0.1, 0.2, 0.3, 0.4]
    exact = 1 - (0.9 * 0.8) * (1 - 0.12)
    approx = float(mech_prob(Pq, tab)[0, 0])
    rec("second-order mechanics probability on a toy table", abs(approx - exact) < 0.01, "%.4f vs %.4f (exact)" % (approx, exact))
    dt = np.array([[0], [1], [1], [0], [1]], np.int8); trt = np.array([[False], [False], [True], [False], [False]])
    hm = holds_metrics(dt, trt)
    rec("cost-of-abstention counts on a toy sequence", abs(hm["verify_per_1000"] - 600) < 1e-9 and abs(hm["verify_entries_per_1000"] - 400) < 1e-9 and abs(hm["held_safe_per_1000"] - 400) < 1e-9,
        "verify %.0f, entries %.0f, safe holds %.0f per 1000" % (hm["verify_per_1000"], hm["verify_entries_per_1000"], hm["held_safe_per_1000"]))
    return res


# ----------------------------------------------------------------------------------------------------------------
# Driver
# ----------------------------------------------------------------------------------------------------------------
def reproduce(args):
    t0 = time.time()
    os.makedirs(args.out, exist_ok=True)

    def log(s):
        print(s, flush=True)
    seed = args.seed
    ns, R = (4, 20) if args.quick else (24, 60)
    res = {"meta": dict(software="SubSurface_v7.py", version=VERSION, command=" ".join(["python"] + sys.argv), seed=seed, python=sys.version.split()[0], numpy=np.__version__, quick=bool(args.quick),
                        n_test_sites=ns, worlds_per_site=R, epochs=V.T_EPOCHS, survey_interval=V.DELTA, depends_on="SubSurface_v6.py 2.1.0 and SubSurface_MC.py (unchanged)"),
           "settings": dict(deltas=[dkey(d) for d in DELTAS], window=WINDOW, alpha_rc=ALPHA_RC, block=BLOCK, corr_rho=list(CORR_RHO), truss=TRUSS)}
    log("1/6 self-tests")
    res["selftests"] = selftests_v7(seed)
    pars = {dom: V.calibrate(seed, dom, 4 if args.quick else 10, 20 if args.quick else 40) for dom in V.DOMAINS}
    res["calibration"] = pars
    log("2/6 calibrated thresholds")
    res["thresholds"] = {dom: calibrate_thresholds(seed, dom, pars[dom], 4 if args.quick else 10, 20 if args.quick else 40) for dom in V.DOMAINS}
    log("3/6 E9/E11/E13 gate tolerance, cost of abstention, published decision rules")
    res["gate_policies"] = {dom: exp_gate_policies(seed, dom, ns, R, pars[dom], res["thresholds"][dom], log) for dom in V.DOMAINS}
    log("4/6 E10 correlated hazards")
    res["correlated"] = {dom: exp_correlated(seed, dom, max(4, ns // 2), max(20, R // 2), pars[dom], log) for dom in V.DOMAINS}
    log("5/6 E12 mechanics-derived scaffold criterion")
    res["mechanics"] = exp_mechanics(seed, ns, R, pars["scaffold"], log)
    res["meta"]["runtime_s"] = round(time.time() - t0, 1)
    with open(os.path.join(args.out, "results_v7.json"), "w", encoding="utf-8") as fh:
        json.dump(S.jsonable(res), fh, indent=1)
    log("6/6 results_v7.json written (%.1f s)" % (time.time() - t0))
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--demo", action="store_true")
    ap.add_argument("--reproduce", action="store_true")
    ap.add_argument("--out", default="results_v7")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    if a.demo:
        r = selftests_v7(a.seed)
        print("%d of %d self-tests passed" % (sum(x["passed"] for x in r), len(r)))
        sys.exit(0 if all(x["passed"] for x in r) else 1)
    if a.reproduce:
        reproduce(a)
        return
    ap.print_help()


if __name__ == "__main__":
    main()
