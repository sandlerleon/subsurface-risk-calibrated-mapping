# -*- coding: utf-8 -*-
"""Numbers, abstract and highlights of the change-aware manuscript (exec'd inside the builders' namespaces: needs R5, R6, W6)."""
import numpy as np

UT, SF = "utility", "scaffold"
DOMN = {UT: "underground utilities", SF: "industrial scaffolding"}
G6 = W6.CGRID


def m6(x, d=1, s=100.0):
    return "n/a" if x is None or x[0] is None else ("%." + str(d) + "f") % (s * x[0])


def ci6(x, d=1, s=100.0):
    if x is None or x[0] is None:
        return "n/a"
    h = "" if x[1] is None else " ± " + ("%." + str(d) + "f") % (s * x[1])
    return ("%." + str(d) + "f") % (s * x[0]) + h


def v6(x):
    return np.nan if x is None or x[0] is None else x[0]


def cvx(rec, key, c):
    """risk at released coverage c from a curve record"""
    j = int(np.argmin(np.abs(G6 - c)))
    return rec[key][j]


def lvl(dom):
    """curve key and label of the decision level used for matched-coverage comparisons"""
    return ("s_curve", "structure") if dom == SF else ("curve", "element")


def ratio_at(dom, a, b, c, exp="transfer"):
    key, _ = lvl(dom)
    src = R6[exp][dom]["methods"] if exp == "dynamic_vs_static" else R6[exp][dom]
    ra, rb = v6(cvx(src[a], key, c)), v6(cvx(src[b], key, c))
    return ra / rb, ra, rb


def ehv(dom, exp, m, k, d=1, s=100.0, sub=None):
    rec = R6[exp][dom][m] if sub is None else R6[exp][dom][sub][m]
    return m6(rec["element"][k], d, s)


def stv(dom, exp, m, k, d=1, s=100.0, sub=None):
    rec = R6[exp][dom][m] if sub is None else R6[exp][dom][sub][m]
    return m6(rec["structure"][k], d, s)


# ---- headline numbers used in the abstract and the conclusions -----------------------------------------------------
H1_UT = ratio_at(UT, "S1", "D2", 0.30)
H1_SF = ratio_at(SF, "S1", "D2", 0.30)
PERM = {d: R6["permits"][d]["methods"] for d in (UT, SF)}
SUPP_MISS = {d: PERM[d]["D1"]["change_valid_permit"]["hazard_missed"] for d in (UT, SF)}
CTX_MISS = {d: PERM[d]["D2"]["change_valid_permit"]["hazard_missed"] for d in (UT, SF)}
NOW_MISS = {d: PERM[d]["D0"]["change_valid_permit"]["hazard_missed"] for d in (UT, SF)}
REGIME = {k: v["S0"]["unsafe_prob"][0] / max(v["D2"]["unsafe_prob"][0], 1e-9) for k, v in R6["regime"].items()}

ABSTRACT_TEXT = (
    "Monitoring must support safety decisions while the monitored structure changes between observations, instruments fail, work records are incomplete and models are imperfect. "
    "This simulation study proposes change-aware reliability-gated sensor fusion and evaluates it on excavation clearance above buried utilities and on continued use of an industrial scaffold. "
    "A hidden-Markov estimator tracks a latent hazard state from asynchronous point sensors, periodic surveys and work records; authorization is contextual evidence, never proof of safety; "
    "a decision is released only if the highest hazard probability over the model alternatives that the surveys have not rejected meets a risk criterion, which is conditional on the assumed alternatives and not a guarantee. "
    "At matched decision coverage, dynamic estimation lowered the conditional unsafe-decision risk by a factor of %.1f (utilities) and %.1f (scaffolds) relative to static-state fusion, and its predicted risk tracked the observed risk as survey age grew. "
    "Suppressing permit-matched changes left a hazardous, unflagged state after %s%% and %s%% of the changes made under a valid permit, against %s%% and %s%% when permits were used as context. "
    "Point sensors added little to periodic surveys, and risk-optimized placement was not consistently better than simple rules. "
    "The gate lowered the risk under combined failures by abstaining rather than by better inference, and no method was reliable against every failure mode. "
    "The scaffold advantage held under 16 definitions of an unsafe structure. "
"Results are conditional on the simulated environments, are not validated against field data, and the scaffold criterion is synthetic."
) % (H1_UT[0], H1_SF[0], m6(SUPP_MISS[UT], 0), m6(SUPP_MISS[SF], 0), m6(CTX_MISS[UT], 0), m6(CTX_MISS[SF], 0))

HL = [
    "Change-aware fusion tracks hazard states that evolve between observations.",
    "Work permits are used as context, not as proof that a change is safe.",
    "Suppressing permit-matched changes left many hazardous changes unflagged.",
    "A reliability gate lowers risk under mismatch mainly by abstaining.",
    "Benefits are tested on two infrastructure problems, in simulation only.",
]
for _t in HL:
    assert len(_t) <= 85, (len(_t), _t)


# ---- E8: sensitivity of the scaffold conclusions to the structural hazard definition (SubSurface_v6 2.1.0) ------------
SD = R6.get("structure_definitions")
SD_KEYS = [(cs, kb) for cs in W6.STRUCT_CRIT for kb in W6.STRUCT_K]
SD_BENCH = (0.20, 2)


def sdrec(scen, cs, kb):
    return SD[scen][W6.struct_key(cs, kb)]


def sd_risk(scen, cs, kb, m, c):
    return v6(cvx(sdrec(scen, cs, kb)["methods"][m], "s_curve", c))


def sd_ratio(scen, cs, kb, a, b, c=0.30):
    ra, rb = sd_risk(scen, cs, kb, a, c), sd_risk(scen, cs, kb, b, c)
    return ra / rb if (np.isfinite(ra) and np.isfinite(rb) and rb > 0) else np.nan


def sd_dominates(scen, cs, kb, a, b, covs=(0.1, 0.2, 0.3, 0.4, 0.5)):
    """True if method b has a lower mean risk than a at every matched coverage in covs where both are defined (and at least three are defined); None if undefined"""
    d = [(sd_risk(scen, cs, kb, a, c), sd_risk(scen, cs, kb, b, c)) for c in covs]
    d = [(x, y) for x, y in d if np.isfinite(x) and np.isfinite(y)]
    if len(d) < 3:
        return None
    return all(y < x for x, y in d)


if SD is not None:
    SDN = {}
    for _scen in ("nominal", "combined"):
        for _a in ("S1", "SSI"):
            rr = [sd_ratio(_scen, cs, kb, _a, "D2") for cs, kb in SD_KEYS]
            dom_ = [sd_dominates(_scen, cs, kb, _a, "D2") for cs, kb in SD_KEYS]
            SDN[(_scen, _a)] = dict(ratios=rr, n_def=sum(np.isfinite(x) for x in rr), n_dom=sum(1 for x in dom_ if x), n_eval=sum(1 for x in dom_ if x is not None),
                                    rmin=float(np.nanmin(rr)), rmed=float(np.nanmedian(rr)), rmax=float(np.nanmax(rr)))
    # gate under the combined failure: native thresholds, structure level
    _g = []
    for cs, kb in SD_KEYS:
        gs, ds = sdrec("combined", cs, kb)["methods"]["G"]["structure"], sdrec("combined", cs, kb)["methods"]["D2"]["structure"]
        _g.append((v6(gs["cond_risk"]), v6(ds["cond_risk"]), v6(gs["coverage"]), v6(ds["coverage"])))
    SDG = dict(n=len(_g), n_lower_cov=sum(1 for a, b, c, d in _g if c < d), n_lower_risk=sum(1 for a, b, c, d in _g if np.isfinite(a) and np.isfinite(b) and a < b),
               n_risk_def=sum(1 for a, b, c, d in _g if np.isfinite(a) and np.isfinite(b)), cov_max=max(c for a, b, c, d in _g))
    SDP = [v6(sdrec("nominal", cs, kb)["unsafe_share"]) for cs, kb in SD_KEYS]
# the abstract states that the dynamic advantage held under all 16 definitions: stop the build if the results ever say otherwise
assert SDN[("nominal", "S1")]["n_dom"] == SDN[("nominal", "S1")]["n_eval"] == 16 and SDN[("combined", "S1")]["n_dom"] == SDN[("combined", "S1")]["n_eval"] == 16, "abstract claim on E8 no longer holds"


# ---- revision experiments E9-E13 (SubSurface_v7 2.2.0, results_v7.json) ----------------------------------------------
GPOL = R7["gate_policies"]
SCN_ALL = ["nominal", "silent_sensor_failures", "erroneous_permits", "event_rate_and_bursts", "weak_survey", "combined"]
DK = [W7.dkey(d) for d in W7.DELTAS]


def g7v(dom, sc, m, k="cond_risk"):
    return v6(GPOL[dom][sc][m]["dec"][k])


def g7(dom, sc, m, k="cond_risk", d=1, s=100.0):
    x = GPOL[dom][sc][m]["dec"][k]
    if k == "coverage" and d == 0 and x[0] is not None and 0 < s * x[0] < 1.0:
        d = 1
    return m6(x, d, s)


def c7v(dom, sc, m, k):
    return v6(GPOL[dom][sc][m]["cost"][k])


def c7(dom, sc, m, k, d=0):
    return m6(GPOL[dom][sc][m]["cost"][k], d, 1.0)


def breakeven(dom, sc, a="G_5", b="D2"):
    """cost ratio c_F / c_V above which policy a (fewer unsafe releases, more holds) has the lower expected cost than b: extra holds of non-hazardous units per avoided unsafe release"""
    dh = c7v(dom, sc, a, "held_safe_per_1000") - c7v(dom, sc, b, "held_safe_per_1000")
    du = c7v(dom, sc, b, "unsafe_per_1000") - c7v(dom, sc, a, "unsafe_per_1000")
    return dh / du if du > 0 else np.nan


def retained(dom, sc, dk):
    return GPOL[dom][sc]["retained"][dk][0]


THR = R7["thresholds"]
CORR = R7["correlated"]


def k7(dom, st, rho, m, k="cond_risk", d=1, s=100.0):
    return m6(CORR[dom]["configs"]["%s|%g" % (st, rho)]["methods"][m]["dec"][k], d, s)


def k7v(dom, st, rho, m, k="cond_risk"):
    return v6(CORR[dom]["configs"]["%s|%g" % (st, rho)]["methods"][m]["dec"][k])


def k7tail(dom, st, rho, m, k="p90"):
    return CORR[dom]["configs"]["%s|%g" % (st, rho)]["methods"][m]["tail"][k]


def k7curve(dom, st, rho, m, c):
    return v6(cvx(CORR[dom]["configs"]["%s|%g" % (st, rho)]["methods"][m], "curve", c))


MECH = R7["mechanics"]


def mk(sc, m, k="cond_risk", d=1, s=100.0):
    return m6(MECH["scenarios"][sc]["methods"][m]["dec"][k], d, s)


def mkv(sc, m, k="cond_risk"):
    return v6(MECH["scenarios"][sc]["methods"][m]["dec"][k])


def mkcurve(sc, m, c):
    return v6(cvx(MECH["scenarios"][sc]["methods"][m], "curve", c))


BE = {(dom, sc): breakeven(dom, sc) for dom in (UT, SF) for sc in ("nominal", "weak_survey", "combined", "event_rate_and_bursts")}
def gcv(dom, sc, m, c):
    """E13 at matched coverage: mean conditional risk (%) of the score of rule m at coverage c"""
    return 100.0 * v6(cvx(GPOL[dom][sc][m], "curve", c))


UNSAFE_CUT = 100.0 * (1 - c7v(UT, 'nominal', 'G_5', 'unsafe_per_1000') / c7v(UT, 'nominal', 'D2', 'unsafe_per_1000'))
VISIT_RISE = 100.0 * (c7v(UT, 'nominal', 'G_5', 'visits_per_1000') / c7v(UT, 'nominal', 'D2', 'visits_per_1000') - 1)
GATE_COST_DISCUSSION = (
    "Section 8.7 puts numbers on that cost. Relative to the ungated estimator, the gate withheld about "
    f"{c7v(UT,'nominal','G_5','held_safe_per_1000') - c7v(UT,'nominal','D2','held_safe_per_1000'):.0f} more non-hazardous segment-months per 1000 in the nominal utility world and avoided about "
    f"{c7v(UT,'nominal','D2','unsafe_per_1000') - c7v(UT,'nominal','G_5','unsafe_per_1000'):.1f} unsafe releases, so it has the lower expected cost only if an unsafe release costs more than about {BE[(UT,'nominal')]:.0f} withheld non-hazardous decision units; "
    f"under the weak survey and the combined failures the ratio fell to {BE[(UT,'weak_survey')]:.1f} and {BE[(UT,'combined')]:.1f}. These ratios are thresholds in withheld decision-unit equivalents, not measured inspection costs: one withheld unit may need no visit of its own or several repeated ones, "
    "and the cost of a verification depends on batching, delay and mobilization. Where an unsafe release is far costlier than a verification, as for a strike on a gas main or the collapse of an altered scaffold, the thresholds found under mismatch are low, and in these simulations the gate would be preferred; where the nominal model holds and consequences are minor, it would not. "
    "Where the operator can say which world it is in, by audits of the records and checks of the sensors, the gate can be relaxed; where it cannot, the cost of the abstention is the price of not knowing.")


# ---- revision 1: abstract and highlights (override) ---------------------------------------------------------------------
ABSTRACT_TEXT = (
    "Monitoring must support safety decisions while the monitored structure changes between observations, instruments fail, work records are incomplete and models are imperfect. "
    "This simulation study proposes change-aware reliability-gated sensor fusion and evaluates it on excavation clearance above buried utilities and on continued use of an industrial scaffold. "
    "A hidden-Markov estimator tracks a latent hazard state from asynchronous point sensors, periodic surveys and work records, using authorization as context, never as proof of safety; "
    "a decision is released only if the highest hazard probability over the model alternatives that the surveys have not rejected meets a risk criterion. "
    "At matched decision coverage, dynamic estimation lowered the conditional unsafe-decision risk by a factor of %.1f (utilities) and %.1f (scaffolds) relative to static-state fusion. "
    "Suppressing permit-matched changes left a hazardous, unflagged state after %s%% and %s%% of the changes made under a valid permit, against %s%% and %s%% when permits were used as context. "
    "Point sensors added little to periodic surveys. The gate lowered risk under mismatch by abstaining, not by better ranking, which paid off when an unsafe release costs more than %.0f to %.0f withheld non-hazardous decisions; "
    "calibrated reject options lost their risk control when the survey degraded, and independence was non-conservative for strongly bay-clustered scaffold damage. "
    "The scaffold advantage held under 16 member-count definitions of an unsafe structure and under labels from a planar truss. "
    "Results are conditional on the simulated environments and are not validated against field data."
) % (H1_UT[0], H1_SF[0], m6(SUPP_MISS[UT], 0), m6(SUPP_MISS[SF], 0), m6(CTX_MISS[UT], 0), m6(CTX_MISS[SF], 0), BE[(UT, "combined")], BE[(UT, "nominal")])

HL = [
    "Change-aware fusion tracks hazard states that evolve between observations.",
    "Work permits are used as context, not as proof that a change is safe.",
    "Reliability gating reduced risk under survey mismatch by limiting coverage.",
    "Calibrated reject options lost risk control when the survey degraded.",
    "Tested on utilities and scaffolds, in simulation only, incl. a truss model.",
]
assert all(len(h) <= 85 for h in HL), [len(h) for h in HL]
