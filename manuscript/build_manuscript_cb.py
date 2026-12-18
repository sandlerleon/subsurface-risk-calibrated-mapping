# -*- coding: utf-8 -*-
"""Build the REVISED change-aware reliability manuscript (RESS JRESS-D-26-08135, revision 1).
    python build_manuscript_cb.py          -> out/Manuscript_R1.docx         (clean)
    python build_manuscript_cb.py --marked -> out/Manuscript_R1_marked.docx  (text new or changed in the revision highlighted in yellow)
(parts: cb_p1.py ... cb_p5.py, cb_new.py; numbers: cb_numbers.py; results_v6.json and results_v7.json)"""
import json
import os
import re
import sys

from docx.shared import Pt
from docx.enum.text import WD_COLOR_INDEX

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..")))
import docx_helpers as H  # noqa: E402
from common_ress import *  # noqa: E402,F401,F403
import common_ress as K  # noqa: E402
import SubSurface_v5 as W5  # noqa: E402
import SubSurface_v6 as W6  # noqa: E402
import SubSurface_v7 as W7  # noqa: E402
import refs_v7  # noqa: E402,F401
MARKED = "--marked" in sys.argv
RELEASE_PREV, RELEASE = RELEASE, "v2.2.0"   # revision 1 release
SW, PP = K.ZEN["software_2.2.0"]["doi"], K.ZEN["publication_v9"]["doi"]   # reserved Zenodo versions of revision 1
R7 = json.load(open(os.environ.get("R7_PATH") or os.path.join(K.ROOT, "results_v7", "results_v7.json"), encoding="utf-8"))
FIG7 = os.environ.get("FIG7_PATH") or os.path.join(K.ROOT, "results_v7", "figures")

TITLE = "Change-Aware Reliability-Gated Sensor Fusion: Risk-Bounded Decisions Under Infrastructure Modifications and Model Uncertainty"
H.AUTO_MATH = False
doc = H.new_document(size=11, line=1.5)
H.page_numbers_and_line_numbers(doc, line_numbers=True)
WORDS = {"body": 0}
BODY = [False]
SUPP = []
MAIN_FIGS = ("fig20_", "fig23_", "fig26_", "fig31_", "fig32_", "fig33_", "fig34_", "fig35_", "fig36_", "fig37_", "fig38_", "fig39_", "fig40_", "fig41_", "fig42_", "fig43_")


def FIGX(doc_, path, w, cap=None, alt=None):
    if os.path.basename(path).startswith(MAIN_FIGS):
        H.figure(doc_, path, w, cap, alt)
    else:
        SUPP.append(dict(path=path, width=w, caption=cap))


def FIGN(doc_, path, w, cap=None, alt=None):
    """figure added in the revision: caption highlighted in the marked version"""
    FIGX(doc_, path, w, cap, alt)
    if MARKED and os.path.basename(path).startswith(MAIN_FIGS) and cap:
        _mark(doc_.paragraphs[-1])


def _mark(p):
    if MARKED:
        for r in p.runs:
            r.font.highlight_color = WD_COLOR_INDEX.YELLOW
    return p


def P(text, new=False, **kw):
    if BODY[0]:
        WORDS["body"] += len(re.sub(r"[*_^{}]", "", text).split())
    p = H.para(doc, text, **kw)
    return _mark(p) if new else p


def HD(text, lvl=1, new=False):
    h = H.heading(doc, text, lvl)
    return _mark(h) if new else h


def BUL(text, new=False):
    b = H.bullet(doc, text)
    return _mark(b) if new else b


def TAB(rows, new=False, **kw):
    t = H.table(doc, rows, **kw)
    if new:
        for row in t.rows:
            for c in row.cells:
                for p in c.paragraphs:
                    _mark(p)
    return t


def CAP(text, new=False, **kw):
    c = H.caption(doc, text, **kw)
    return _mark(c) if new else c


# ------------------------------------------------------------------------------------------------ static survey layer (SubSurface_v5) accessors
ST = R5["scenario_study"]
SCN = ST["scenarios"]
DEC = R5["decomposition"]
GSA = R5["gsa"]
GM = R4["geometry_mismatch"]["levels"]
PN = {"P1": "P1_fixed", "P2": "P2_quality", "P3": "P3_exp_loss", "P4": "P4_robust_theta", "P5": "P5_robust_theta_struct", "P6": "P6_robust_exp_loss", "P7": "P7_robust_swath",
      "B1": "B1_fusion_fixed", "B2": "B2_1d_framework", "B5": "B5_oracle", "RCf": "RC_fusion", "RC1": "RC_1d_blind", "RCn": "RC_nominal", "RCq": "RC_quality", "RCr": "RC_robust"}


def q(sc, pol_, key="cond_risk", d=1, scale=100.0):
    v = SCN[sc]["policies"][PN.get(pol_, pol_)][key]
    return ("%." + str(d) + "f") % (scale * v[0])


def qv(sc, pol_, key="cond_risk"):
    return SCN[sc]["policies"][PN.get(pol_, pol_)][key][0]


SM = DEC["structural_models"]
ES = {p: [DEC["by_policy"][p][m]["epistemic_share"] for m in SM] for p in DEC["by_policy"]}


# ------------------------------------------------------------------------------------------------ change-aware layer (SubSurface_v6) accessors
exec(open(os.path.join(HERE, "cb_numbers.py"), encoding="utf-8").read())
DY = R6["dynamic_vs_static"]


def m6c(x, k, d, s=100.0):
    """as m6, but a coverage that would be shown as 0% (below 1%) gets one decimal so that a small positive coverage is not mistaken for none"""
    if k == "coverage" and d == 0 and x is not None and x[0] is not None and 0 < s * x[0] < 1.0:
        d = 1
    return m6(x, d, s)


def E1(dom, m, k, d=1, s=100.0, level="element"):
    return m6c(DY[dom]["methods"][m][level][k], k, d, s)


def AGE(dom, m, key, a, d=2, s=100.0):
    return m6(DY[dom]["by_age"][m][key][a], d, s)


def PE(dom, m, case, key, d=0, s=100.0):
    return m6(PERM[dom][m][case][key], d, s)


def PEA(dom, m, key, d=0, s=100.0):
    return m6(PERM[dom][m]["attribution"][key], d, s)


def HY(dom, name, k, m="D2", d=1, s=100.0, level="element"):
    rec = R6["hybrid"][dom][name]["methods"][m]
    return m6(rec[level][k], d, s)


def HYD(dom, name, k, m="D2", d=1, s=100.0):
    return m6(R6["hybrid"][dom][name]["methods"][m]["delay"][k], d, s)


def PL(dom, frac, strat, k, d=2, s=100.0):
    return m6(R6["placement"][dom][frac][strat]["element"][k], d, s)


def PLD(dom, frac, strat, k, d=0, s=100.0):
    return m6(R6["placement"][dom][frac][strat]["delay"][k], d, s)


def TR(dom, m, k, d=1, s=100.0, level=None):
    rec = R6["transfer"][dom][m]
    level = level or ("structure" if dom == SF else "element")
    return m6c(rec[level][k], k, d, s)


def CB(dom, sc, m, k, d=1, s=100.0, level=None):
    rec = R6["combined_failures"][dom][sc][m]
    level = level or ("structure" if dom == SF else "element")
    return m6c(rec[level][k], k, d, s)


def CBr(dom, sc, a, b, c):
    """risk of method a at the coverage of method b (matched-coverage comparison) in a scenario; returns (risk_a_at_cov_b, cov_b)"""
    key, _ = lvl(dom)
    recb = R6["combined_failures"][dom][sc][b]
    covb = v6(recb["structure"]["coverage"] if dom == SF else recb["element"]["coverage"])
    j = int(np.argmin(np.abs(G6 - max(covb, G6[0]))))
    return v6(R6["combined_failures"][dom][sc][a][key][j]), covb


def AB(dom, sc, var, k, d=1, s=100.0, level=None):
    rec = R6["ablation"][dom][sc][var]
    level = level or ("structure" if dom == SF else "element")
    return m6c(rec[level][k], k, d, s)


for _part in ("cb_p1.py", "cb_p2.py", "cb_p3.py", "cb_p4.py", "cb_p5.py"):
    try:
        exec(compile(open(os.path.join(HERE, _part), encoding="utf-8").read(), _part, "exec"))
    except Exception:
        print("ERROR in", _part)
        raise
