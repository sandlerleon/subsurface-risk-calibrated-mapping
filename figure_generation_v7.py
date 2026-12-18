# -*- coding: utf-8 -*-
"""Figures 40-45 (revision experiments E9-E13; fig45 = E13 at matched coverage) from results_v7.json (written by SubSurface_v7.py --reproduce).

    python figure_generation_v7.py --results results_v7/results_v7.json --out results_v7/figures
"""
import argparse
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker  # noqa: E402
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import SubSurface_v6 as V6  # noqa: E402
import SubSurface_v7 as V7  # noqa: E402

C = dict(blue="#0072B2", orange="#E69F00", green="#009E73", red="#D55E00", purple="#CC79A7", sky="#56B4E9", black="#222222", grey="#8c8c8c", yellow="#F0E442")
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.labelsize": 8, "axes.titlesize": 8.2, "legend.fontsize": 6.8, "xtick.labelsize": 7, "ytick.labelsize": 7,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.7, "figure.dpi": 150, "savefig.dpi": 300, "lines.linewidth": 1.3})
DL = {"utility": "Underground utilities (element level)", "scaffold": "Industrial scaffolding (structure level)"}
SC_ORDER = ["nominal", "silent_sensor_failures", "erroneous_permits", "event_rate_and_bursts", "weak_survey", "combined"]
SC_SHORT = {"nominal": "Nominal", "silent_sensor_failures": "Unflagged\nfailures", "erroneous_permits": "Erroneous\npermits", "event_rate_and_bursts": "3x rate,\nbursts",
            "weak_survey": "Weak\nsurvey", "combined": "Combined"}
SC_COL = {"nominal": C["black"], "silent_sensor_failures": C["sky"], "erroneous_permits": C["purple"], "event_rate_and_bursts": C["orange"], "weak_survey": C["green"], "combined": C["red"]}


def panel(ax, s, dx=-0.16):
    ax.text(dx, 1.05, s, transform=ax.transAxes, fontsize=10, fontweight="bold", va="bottom")


def save(fig, out, name):
    p = os.path.join(out, name + ".png")
    fig.savefig(p, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return p


MINCOV = 0.5   # % of decisions; a conditional risk among fewer released decisions is not shown


def mv(x):
    return np.nan if x is None or x[0] is None else x[0]


def hv(x):
    return 0.0 if x is None or x[1] is None else x[1]


# ----------------------------------------------------------------------------------------------------------------
def fig_tolerance(R, out):
    D = [V7.dkey(d) for d in V7.DELTAS]
    xl = ["0", "1", "2.5", "5", "7.5", "10", "20", "∞"]
    x = np.arange(len(D))
    fig, axs = plt.subplots(2, 2, figsize=(7.4, 5.2))
    for j, dom in enumerate(("utility", "scaffold")):
        GP = R["gate_policies"][dom]
        for sc in SC_ORDER:
            cov = np.array([mv(GP[sc]["G_" + d]["dec"]["coverage"]) for d in D]) * 100
            rk = np.array([mv(GP[sc]["G_" + d]["dec"]["cond_risk"]) for d in D]) * 100
            rk[cov < MINCOV] = np.nan
            ls = "-" if sc in ("nominal", "weak_survey", "combined", "event_rate_and_bursts") else ":"
            axs[0, j].plot(x, cov, ls, marker="o", ms=3, color=SC_COL[sc], label=SC_SHORT[sc].replace("\n", " "))
            axs[1, j].plot(x, rk, ls, marker="o", ms=3, color=SC_COL[sc])
        axs[0, j].set_title(DL[dom])
        axs[0, j].set_ylabel("Decision coverage (%)")
        axs[1, j].set_ylabel("Conditional risk among released (%)")
        axs[1, j].axhline(5.0, color=C["grey"], lw=0.7, ls="--")
        axs[1, j].text(len(D) - 1, 5.2, "criterion 5%", fontsize=6.3, color=C["grey"], ha="right", va="bottom")
        for i in (0, 1):
            axs[i, j].set_xticks(x); axs[i, j].set_xticklabels(xl)
            axs[i, j].axvline(3, color=C["grey"], lw=0.5, ls=":")
        axs[1, j].set_xlabel("Model-rejection tolerance δ (log-likelihood units)")
        axs[1, j].set_yscale("log"); axs[1, j].set_ylim(0.1, 40)
        axs[1, j].yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: "%g" % v))
    h, l = axs[0, 0].get_legend_handles_labels()
    fig.legend(h, l, frameon=False, loc="lower center", ncol=6, fontsize=6.6)
    for a, s in zip(axs.ravel(), "abcd"):
        panel(a, s)
    fig.tight_layout(rect=[0, 0.05, 1, 1])
    return save(fig, out, "fig40_gate_tolerance")


def fig_correlation(R, out):
    fig, axs = plt.subplots(2, 2, figsize=(7.4, 5.2))
    rhos = V7.CORR_RHO
    CU = R["correlated"]["utility"]["configs"]
    for st, ls in (("clustered", "-"), ("common_cause", "--")):
        for m, col in (("S1", C["orange"]), ("D2", C["blue"]), ("G", C["red"])):
            rk = [mv(CU["%s|%g" % (st, r)]["methods"][m]["dec"]["cond_risk"]) * 100 for r in rhos]
            tl = [(CU["%s|%g" % (st, r)]["methods"][m]["tail"]["p90"] or np.nan) * 100 for r in rhos]
            lab = {"S1": "Static-state fusion", "D2": "Dynamic (D2)", "G": "Gated"}[m] if st == "clustered" else None
            axs[0, 0].plot(rhos, rk, ls, marker="o", ms=3, color=col, label=lab)
            axs[0, 1].plot(rhos, tl, ls, marker="o", ms=3, color=col)
    axs[0, 0].set_title(DL["utility"]); axs[0, 1].set_title("Utilities: 90th percentile over simulated worlds")
    axs[0, 0].set_ylabel("Conditional risk (%)"); axs[0, 1].set_ylabel("World-level conditional risk, P90 (%)")
    axs[0, 0].legend(frameon=False, fontsize=6.0, ncol=3, loc="center", title="solid: 10-segment clusters; dashed: site-wide", title_fontsize=6.0)
    CS = R["correlated"]["scaffold"]["configs"]
    for m, col, lab in (("D2_I", C["blue"], "D2, independence"), ("D2_C", C["green"], "D2, latent correlation"), ("D2_B", C["purple"], "D2, dependence-free bound"),
                        ("S1_I", C["orange"], "Static fusion, independence")):
        for st, ls in (("bay", "-"), ("common_cause", "--")):
            rk = [mv(CS["%s|%g" % (st, r)]["methods"][m]["dec"]["cond_risk"]) * 100 for r in rhos]
            cv = [mv(CS["%s|%g" % (st, r)]["methods"][m]["dec"]["coverage"]) * 100 for r in rhos]
            axs[1, 0].plot(rhos, rk, ls, marker="o", ms=3, color=col, label=lab if st == "bay" else None)
            axs[1, 1].plot(rhos, cv, ls, marker="o", ms=3, color=col)
    axs[1, 0].set_title("Scaffold (structure level): risk"); axs[1, 1].set_title("Scaffold (structure level): coverage")
    axs[1, 0].set_ylabel("Conditional risk (%)"); axs[1, 1].set_ylabel("Decision coverage (%)")
    h, l = axs[1, 0].get_legend_handles_labels()
    fig.legend(h, l, frameon=False, loc="lower center", ncol=4, fontsize=6.4, title="Panels c, d - solid: bay groups; dashed: site-wide", title_fontsize=6.4)
    for a in axs[1]:
        a.set_xlabel("Latent correlation ρ of the modification events")
    for a in axs[0]:
        a.set_xlabel("Latent correlation ρ of the modification events")
    for a, s in zip(axs.ravel(), "abcd"):
        panel(a, s)
    fig.tight_layout(rect=[0, 0.08, 1, 1])
    return save(fig, out, "fig41_correlated_hazards")


def fig_cost(R, out):
    meth = [("D2", "Dynamic (D2)", C["blue"]), ("G_5", "Gated (δ = 5)", C["red"]), ("BMA", "Model averaging", C["green"]), ("CRO", "Calibrated reject option", C["purple"])]
    fig, axs = plt.subplots(2, 2, figsize=(7.6, 5.4))
    w = 0.2
    x = np.arange(len(SC_ORDER))
    for i, dom in enumerate(("utility", "scaffold")):
        GP = R["gate_policies"][dom]
        for k, (m, lab, col) in enumerate(meth):
            hs = [mv(GP[sc][m]["cost"]["held_safe_per_1000"]) for sc in SC_ORDER]
            us = [mv(GP[sc][m]["cost"]["unsafe_per_1000"]) for sc in SC_ORDER]
            axs[i, 0].bar(x + (k - 1.5) * w, hs, w, color=col, label=lab)
            axs[i, 1].bar(x + (k - 1.5) * w, us, w, color=col)
        unit = "segment-months" if dom == "utility" else "scaffold-days"
        axs[i, 0].set_ylabel("Withheld, not hazardous\n(per 1000 %s)" % unit)
        axs[i, 1].set_ylabel("Unsafe releases\n(per 1000 %s)" % unit)
        axs[i, 0].set_title(DL[dom] + ": cost of abstention")
        axs[i, 1].set_title(DL[dom] + ": unsafe releases")
        for a in axs[i]:
            a.set_xticks(x); a.set_xticklabels([SC_SHORT[s] for s in SC_ORDER], fontsize=6.3)
    axs[0, 0].legend(frameon=False, fontsize=6.2, loc="upper left")
    for a, s in zip(axs.ravel(), "abcd"):
        panel(a, s)
    fig.tight_layout()
    return save(fig, out, "fig42_abstention_cost")


def fig_mechanics(R, out):
    tr = V7.Truss()
    tab_single = None
    MR = R["mechanics"]
    fig = plt.figure(figsize=(7.6, 4.3))
    ax0 = fig.add_axes([0.04, 0.70, 0.93, 0.23])
    # schematic: recompute the criticality table only for drawing (cheap for singles; pairs from results if present)
    single = np.array([tr.unsafe([i]) for i in range(tr.n_mon)])
    pairs = MR.get("pairs_list") or V7.truss_tables(tr)["pairs"]
    in_pair = np.zeros(tr.n_mon, bool)
    if pairs:
        for i, j in pairs:
            in_pair[i] = in_pair[j] = True
    nl = tr.c["lifts"]
    xy = {}
    for i in range(tr.c["bays"] + 1):
        for j in range(nl + 1):
            xy[tr.nid(i, j)] = (i * tr.c["bay_w"], j * tr.c["lift_h"])
    for k, (typ, a, b) in enumerate(tr.members):
        mon = k < tr.n_mon
        col = C["red"] if mon and single[k] else (C["orange"] if mon and in_pair[k] else "#9a9a9a")
        lw = 1.6 if mon and (single[k] or in_pair[k]) else 0.7
        if b is None:
            x0, y0 = xy[a]
            ax0.plot([x0, x0 + 0.35], [y0, y0], color=col, lw=lw)
            ax0.plot([x0 + 0.35], [y0], marker="|", color=C["black"], ms=4)
        else:
            (x0, y0), (x1, y1) = xy[a], xy[b]
            ax0.plot([x0, x1], [y0, y1], color=col, lw=lw, ls="-" if typ != "diagonal" else (0, (3, 1.5)))
    for i in range(tr.c["bays"] + 1):
        ax0.plot(i * tr.c["bay_w"], 0, marker="^", color=C["black"], ms=4)
    ax0.set_aspect("equal"); ax0.axis("off")
    ax0.set_title("Planar truss, 20 bays × 3 lifts (ties drawn right of the nodes). Dark orange: unsafe if removed alone; light orange: in an unsafe pair; grey: neither", fontsize=6.6, pad=3)
    panel(ax0, "a", dx=-0.03)
    for j, sc in enumerate(("nominal", "combined")):
        ax = fig.add_axes([0.08 + 0.49 * j, 0.11, 0.39, 0.48])
        S = MR["scenarios"][sc]["methods"]
        for m, col, lab in (("S1", C["orange"], "Static-state fusion"), ("D2", C["blue"], "Dynamic (D2)")):
            y = np.array([mv(v) for v in S[m]["curve"]]) * 100
            ax.plot(V6.CGRID * 100, y, color=col, label=lab)
        for m, col, mk, lab in (("G", C["red"], "o", "Gated (operating point)"), ("D2", C["blue"], "s", "D2 (operating point)"), ("D2_synthetic_rule", C["purple"], "D", "D2 with the synthetic rule")):
            ax.plot(mv(S[m]["dec"]["coverage"]) * 100, mv(S[m]["dec"]["cond_risk"]) * 100, marker=mk, color=col, ls="none", ms=5, label=lab)
        prev = mv(MR["scenarios"][sc]["prevalence"]) * 100
        ax.axhline(prev, color=C["grey"], lw=0.6, ls=":")
        ax.text(2, prev, "prevalence", fontsize=6.0, color=C["grey"], va="bottom")
        ax.set_xlabel("Structure-days released (%)"); ax.set_ylabel("Conditional risk, mechanics labels (%)")
        ax.set_title({"nominal": "Nominal world", "combined": "Combined failures"}[sc])
        if j == 1:
            ax.legend(frameon=False, fontsize=6.0, loc="lower right")
        panel(ax, "bc"[j])
    return save(fig, out, "fig43_mechanics_benchmark")


def fig_baselines(R, out):
    meth = [("D2", "Dynamic (D2)", C["blue"]), ("BMA", "Model averaging", C["green"]), ("ENV", "Worst-case envelope", C["grey"]), ("CRO", "Calibrated reject option", C["purple"]),
            ("RCP", "Risk-controlling threshold", C["sky"]), ("G_5", "Gated (δ = 5)", C["red"])]
    fig, axs = plt.subplots(2, 2, figsize=(7.6, 5.4))
    w = 0.13
    x = np.arange(len(SC_ORDER))
    for i, dom in enumerate(("utility", "scaffold")):
        GP = R["gate_policies"][dom]
        for k, (m, lab, col) in enumerate(meth):
            rk = np.array([mv(GP[sc][m]["dec"]["cond_risk"]) * 100 for sc in SC_ORDER])
            cv = np.array([mv(GP[sc][m]["dec"]["coverage"]) * 100 for sc in SC_ORDER])
            low = ~(cv >= MINCOV)
            rk[low] = np.nan
            axs[i, 0].bar(x + (k - 2.5) * w, rk, w, color=col, label=lab)
            if low.any():
                axs[i, 0].plot((x + (k - 2.5) * w)[low], np.zeros(low.sum()), ls="none", marker="x", ms=3.5, color=col, mew=1.0)
            axs[i, 1].bar(x + (k - 2.5) * w, cv, w, color=col)
        axs[i, 0].set_ylabel("Conditional risk (%)"); axs[i, 1].set_ylabel("Decision coverage (%)")
        axs[i, 0].set_title(DL[dom] + ": risk"); axs[i, 1].set_title(DL[dom] + ": coverage")
        for a in axs[i]:
            a.set_xticks(x); a.set_xticklabels([SC_SHORT[s] for s in SC_ORDER], fontsize=6.3)
    axs[0, 0].legend(frameon=False, fontsize=6.0, loc="upper left")
    for a, s in zip(axs.ravel(), "abcd"):
        panel(a, s)
    fig.tight_layout()
    return save(fig, out, "fig44_decision_rules")


MC_PANELS = [("utility", "nominal"), ("utility", "weak_survey"), ("utility", "combined"), ("scaffold", "nominal"), ("scaffold", "event_rate_and_bursts"), ("scaffold", "combined")]
MC_TITLE = {"nominal": "nominal", "weak_survey": "weak survey", "combined": "combined failures", "event_rate_and_bursts": "3x rate, bursts"}


def fig_matched(R, out):
    """E13 at matched coverage: risk-coverage curves of the scores (CRO and RCP threshold the D2 probability, so they share its curve) with each rule's operating point"""
    curves = [("D2", "Dynamic D2 (also ranks CRO, RCP)", C["blue"], "-"), ("BMA", "Model averaging", C["green"], "-"), ("ENV", "Worst-case envelope", C["grey"], "-"),
              ("G_0", "Gated, δ = 0", C["orange"], "--"), ("G_5", "Gated, δ = 5", C["red"], "-")]
    ops = [("D2", C["blue"], "s"), ("BMA", C["green"], "^"), ("CRO", C["purple"], "D"), ("G_5", C["red"], "o")]
    fig, axs = plt.subplots(2, 3, figsize=(7.6, 5.0))
    for a, (dom, sc), s in zip(axs.ravel(), MC_PANELS, "abcdef"):
        GP = R["gate_policies"][dom][sc]
        for m, lab, col, ls in curves:
            y = np.array([mv(v) for v in GP[m]["curve"]]) * 100
            a.plot(V6.CGRID * 100, y, color=col, ls=ls, lw=1.1, label=lab)
        for m, col, mk in ops:
            cv, rk = mv(GP[m]["dec"]["coverage"]) * 100, mv(GP[m]["dec"]["cond_risk"]) * 100
            if cv >= MINCOV:
                a.plot(cv, rk, marker=mk, color=col, ls="none", ms=4.5, mec="white", mew=0.6)
        a.set_xlim(0, 60)
        a.set_yscale("log")
        a.yaxis.set_major_locator(matplotlib.ticker.FixedLocator([0.01, 0.03, 0.1, 0.3, 1, 3, 10, 30]))
        a.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: ("%g" % v)))
        a.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        a.set_title(("Utilities, " if dom == "utility" else "Scaffold, ") + MC_TITLE[sc])
        a.set_xlabel(("Segment-months" if dom == "utility" else "Structure-days") + " released (%)")
        if s in "ad":
            a.set_ylabel("Conditional risk (%)")
        panel(a, s, dx=-0.2)
    h, l = axs[0, 0].get_legend_handles_labels()
    from matplotlib.lines import Line2D
    h += [Line2D([], [], marker=mk, color=col, ls="none", ms=4.5) for _, col, mk in ops]
    l += ["Operating point: D2", "Operating point: averaging", "Operating point: CRO", "Operating point: gate (δ = 5)"]
    fig.tight_layout(rect=(0, 0.09, 1, 1))
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=6.4, bbox_to_anchor=(0.5, -0.01))
    return save(fig, out, "fig45_matched_coverage")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="results_v7/results_v7.json")
    ap.add_argument("--out", default="results_v7/figures")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    R = json.load(open(a.results, encoding="utf-8"))
    for fn in (fig_tolerance, fig_correlation, fig_cost, fig_mechanics, fig_baselines, fig_matched):
        print(fn(R, a.out))


if __name__ == "__main__":
    main()
