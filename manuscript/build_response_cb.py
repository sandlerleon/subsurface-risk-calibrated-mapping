# -*- coding: utf-8 -*-
"""Response to the reviewer, RESS JRESS-D-26-08135 revision 1.   python build_response_cb.py -> out/Response_to_Reviewers_R1.docx (+ .txt with one block per comment for the Elsevier reply boxes)"""
import json
import os
import sys

from docx.shared import Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..")))
import docx_helpers as H  # noqa: E402
from common_ress import *  # noqa: E402,F401,F403
import common_ress as K  # noqa: E402
import SubSurface_v6 as W6  # noqa: E402
import SubSurface_v7 as W7  # noqa: E402

H.AUTO_MATH = False
R7 = json.load(open(os.path.join(K.ROOT, "results_v7", "results_v7.json"), encoding="utf-8"))
exec(open(os.path.join(HERE, "cb_numbers.py"), encoding="utf-8").read())
TITLE = "Change-Aware Reliability-Gated Sensor Fusion: Risk-Bounded Decisions Under Infrastructure Modifications and Model Uncertainty"
TT = R7["mechanics"]["truss"]
_n15 = int(np.ceil(1.96 ** 2 * 0.01 * 0.99 / 0.005 ** 2))

COMMENTS = [
    ("All results rely entirely on synthetic simulation environments. Although the authors discuss field test requirements, add more concrete feasibility discussion about how to transfer the CARGSF pipeline toward real sensor/work permit datasets for practical infrastructure monitoring.",
     ["I agree that the transfer to real data deserved a concrete treatment, and I have added a new Section 9.5, “Practical deployment and data integration”.",
      "It lists the five record streams the pipeline needs (asset register, periodic surveys, point-sensor events with their diagnostic logs, work records, verification outcomes). A new Table 9 maps each stream to its source in the two domains (for example, GIS segments, GPR/EM survey records, excavation orders and trial pits for utilities; the scaffold design or BIM model, inspection sweeps, alteration permits and tags, and inspection findings for scaffolds) and to its role in the estimator.",
      "It names the three properties of real records that matter more than any simulation parameter: identifiers that do not match the map (so the rate of misattributed records must be measured by audit, not assumed), late, duplicated or untimed records (which must be reconciled before the epoch grid is built), and sensor health, which must come from diagnostic logs because an unflagged failure is the one failure the method cannot detect.",
      f"It sets out a four-stage transfer: retrospective replay of historical records to estimate the event, record and detection parameters; site calibration with a frozen release rule; shadow operation, in which every recommendation is compared with an independent verification (the field version of the predicted-against-observed check of Fig. 5b); and supervised use. It also states the size of the shadow stage: confirming a conditional risk of 1% to within ±0.5% needs about {_n15:,} independently verified released decisions, and more when decisions within a site are correlated.",
      "Finally, it identifies a public dataset that can begin the first stage for the survey evidence layer: ter Huurne et al. (2024, Data in Brief), 125 GPR surveying activities at thirteen construction sites in the Netherlands with trial-trench ground truth (CC0). It also states plainly that this dataset cannot test the change-aware layer, because it does not include repeated surveys, modifications or permits, and that I know of no public dataset that does. The conclusions now point to this staged validation, and the limitations (Section 9.4) are unchanged in substance: no field validation is claimed."]),
    ("The log likelihood rejection threshold (value 5) for model alternative filtering is fixed. Perform supplementary sensitivity tests on this key hyper parameter, and analyse how threshold shifts change trade offs between decision coverage and conditional unsafe decision risk.",
     ["I thank the reviewer for this suggestion and have added experiment E9 (new Section 8.5, Fig. 13, Supplementary Table S18).",
      "Section 4.4 now defines the gate for a general tolerance δ, with the retained set ℳ_t(δ), and states and explains a monotonicity property: a larger δ retains a superset of alternatives, so the gated hazard probability cannot decrease and the coverage cannot increase. Section 4.4 also notes that this property does not extend to the observed risk, which is why the relation was measured rather than assumed.",
      "δ was varied over 0, 1, 2.5, 5, 7.5, 10, 20 and ∞ in all six scenarios, and a rolling-window version of the likelihood (the last two surveys) was added.",
      f"In the utility domain, coverage fell monotonically with δ (nominal: {g7(UT,'nominal','G_0','coverage')}% at δ = 0, {g7(UT,'nominal','G_5','coverage')}% at δ = 5, {g7(UT,'nominal','G_20','coverage')}% at δ = 20), and the conditional risk fell with it ({g7(UT,'nominal','G_0',d=2)}%, {g7(UT,'nominal','G_5',d=2)}%, {g7(UT,'nominal','G_20',d=2)}%). So δ moves the gate along a risk–coverage curve rather than picking a unique optimum, and δ = 5 is one point on that curve.",
      f"In the scaffold domain the gate was insensitive to any δ ≥ 1 because the surveys rarely reject an alternative. Keeping only the best-fitting model (δ = 0) was the most dangerous setting there: {g7(SF,'combined','G_0')}% risk under the combined failures, against {g7(SF,'combined','D2')}% for the ungated estimator.",
      "The rolling window changed the results by only a few tenths of a percentage point.",
      "The text now recommends choosing δ by the cost of the abstention it buys (see comment 4), and the limitations no longer describe the value as untested."]),
    ("The estimator assumes statistical independence across infrastructure elements. Further discuss potential performance degradation when facing realistic correlated hazard events (e.g., group wise structural damage, spatially clustered modifications).",
     ["I agree that this needed more than discussion, and I have added experiment E10 (new Section 8.6, Fig. 14, Supplementary Table S19).",
      "Modification events were generated with a Gaussian copula that keeps the marginal event rate fixed and varies the latent correlation ρ from 0 to 0.9 within two kinds of group. The first is spatial clusters (ten adjacent utility segments, or one scaffold bay: group-wise damage). The second is the whole site (a common cause such as a works campaign or a storm).",
      "For the scaffold, where decisions concern a structure, two structure probabilities that do not assume independence were added. One is a dependence-free bound (union and Markov bounds) that is valid for any dependence. The other is a latent-correlation estimator whose correlation is estimated on calibration sites and integrated by Gauss–Hermite quadrature; it is checked against direct simulation in the self-tests.",
      f"In the utility domain, element-level risk was nearly unchanged (D2 {k7(UT,'clustered',0,'D2',d=2)}% at ρ = 0 and {k7(UT,'common_cause',0.9,'D2',d=2)}% under a common cause at ρ = 0.9), because element-level decisions depend on the marginal hazard. The degradation appeared between sites instead: the 90th percentile of per-site risk rose from {100*k7tail(UT,'common_cause',0,'D2'):.1f}% to {100*k7tail(UT,'common_cause',0.9,'D2'):.1f}% for D2 and from {100*k7tail(UT,'common_cause',0,'S1'):.1f}% to {100*k7tail(UT,'common_cause',0.9,'S1'):.1f}% for static fusion.",
      f"In the scaffold, strong bay-wise dependence made the independence assumption non-conservative at the structure level (D2 risk {k7(SF,'bay',0,'D2_I',d=2)}% at ρ = 0 and {k7(SF,'bay',0.9,'D2_I',d=2)}% at ρ = 0.9). The latent-correlation estimator reduced the risk by withholding more, and the bound kept the risk below 2% at about 5% coverage. The gate stayed at or below about 1.9% throughout.",
      "The limitation in Section 9.4 and the conclusions now state these findings, including the practical rule that a structure-level decision under suspected clustering should either estimate the dependence or use a dependence-free bound."]),
    ("The reliability gate reduces risk mainly via abstaining from releasing decisions. Quantify the practical operational cost brought by low coverage outputs, e.g., extra manual inspection workload, to enrich practical oriented discussion.",
     ["I thank the reviewer for this suggestion. The original manuscript stated the cost without quantifying it; the new experiment E11 (Section 8.7, Fig. 15, Supplementary Table S20) quantifies it.",
      "For every policy the decisions are counted per 1000 decision units as withheld units that were not hazardous (inspections that find nothing), entries into verification (a lower bound on inspections), escalations, unsafe releases, and, for utilities, site visits batched per block of ten segments.",
      f"In the nominal utility world the gate withheld {c7(UT,'nominal','G_5','held_safe_per_1000')} non-hazardous segment-months per 1000 against {c7(UT,'nominal','D2','held_safe_per_1000')} for D2, and released {c7(UT,'nominal','G_5','unsafe_per_1000',1)} hazardous ones against {c7(UT,'nominal','D2','unsafe_per_1000',1)}. Because the extra holds fall mostly in blocks that already need a visit, batched visits rose only from {c7(UT,'nominal','D2','visits_per_1000')} to {c7(UT,'nominal','G_5','visits_per_1000')}.",
      f"The ratio of extra unnecessary holds to avoided unsafe releases gives the break-even cost ratio between an unsafe release and an unnecessary inspection. It was {BE[(UT,'nominal')]:.0f} in the nominal utility world, {BE[(UT,'weak_survey')]:.1f} under the weak survey and {BE[(UT,'combined')]:.1f} under the combined failures, and {BE[(SF,'nominal')]:.0f} and {BE[(SF,'combined')]:.1f} for the scaffold.",
      "The Discussion (Section 9.2) now uses these numbers. Under mismatch the gate pays off whenever a hazardous release costs more than a handful of inspections; in the nominal world it does so only for serious consequences. For minor hazards the ungated estimator or a smaller tolerance would be preferred. The text also notes that the counts are an upper bound for a system that learns from its own inspections."]),
    ("The unsafe structure definition for scaffolding is purely synthetic, without real structural mechanics support. Clarify boundary conditions when extrapolating scaffold domain conclusions, and avoid over generalising engineering safety claims. [The comment continues with four suggested references on wearable and flexible sensors (Dong et al., Lab Chip 2025; Dong et al., IEEE/ASME TMECH 2026; Gai et al., Light Sci. Appl. 2026; and a 2025 Science Advances article on an insect-wing-inspired membrane).]",
     ["I agree, and I have made two changes.",
      f"First, experiment E12 (new Section 8.8, Fig. 16, Supplementary Table S21) replaces the member-count rule with labels from a structural model. The model is a planar pin-jointed truss of 20 bays and 3 lifts with 48.3 × 3.2 mm steel tubes, yield and Euler capacities, ties as springs to the façade, vertical plus 5% horizontal loads, and limit criteria on utilization, displacement and mechanism formation. In it, {TT['n_single_critical']} members are critical alone (standards and ledgers, never ties or diagonals) and {TT['n_critical_pairs']} pairs are critical. The prevalence of unsafe structure-epochs halved compared with the synthetic rule, but the ordering of the methods (H1) held: the matched-coverage risk ratio of static fusion to the dynamic estimator was {mkcurve('nominal','S1',0.3)/mkcurve('nominal','D2',0.3):.1f} (nominal) and {mkcurve('combined','S1',0.3)/mkcurve('combined','D2',0.3):.1f} (combined). Deciding with the synthetic rule while the structure followed the truss was worse in both coverage and risk, which shows why the criterion should come from a structural analysis of the actual scaffold.",
      "Second, the boundary conditions are now stated explicitly in the Scope (Section 1), in Section 8.8 and in the limitations (Section 9.4). The scaffold results support comparisons of decision layers given a criterion. They support no statement about load capacity, member sizing, coupler behavior (semi-rigid and imperfect, with a reference to Chandrangsu and Rasmussen, 2011), out-of-plane or global stability, dynamic or wind loading, foundations, or compliance with a scaffold standard, and they must not be extrapolated to a structure whose critical members have not been identified by a competent structural assessment. The highlights, abstract and conclusions were reworded accordingly.",
      "On the suggested references: I read them with interest. They concern flexible and wearable sensing hardware (dual-modal tactile sensing for grasping, triboelectric/piezoelectric nanogenerators for gesture recognition, graphene laser transfer printing, and an insect-wing-inspired membrane). This manuscript studies the decision layer that sits on top of any sensor, and it neither models nor evaluates sensing hardware, so I could not find a place where citing them would support a statement in the paper. I have therefore not added them, and I hope the reviewer will find this reasonable."]),
    ("Briefly compare against robust decision-making and reject-option (selective) probabilistic monitoring approaches from the literature. [paraphrased; please check against the wording in the review system]",
     ["I thank the reviewer for this suggestion. I have both extended the related work and added a quantitative comparison.",
      "Section 2.4 now discusses selective classification and risk–coverage curves (Chow; El-Yaniv and Wiener; Geifman and El-Yaniv), split-conformal and risk-controlling thresholds (Bates et al.; Angelopoulos et al.), Bayesian model averaging (Hoeting et al.), robust Bayesian analysis (Berger) and robust dynamic programming (Iyengar; Nilim and El Ghaoui). It also explains where the gate sits among them: a supremum over a set of models, as in robust rules, but a set pruned online by the survey likelihood, without the averaging that lets a well-fitting alternative dilute a hazardous one, and without the exchangeability assumption of calibration-based abstention.",
      "Experiment E13 (new Section 8.9, Table 8, Supplementary Fig. S15 and Table S18) runs four of these rules on identical evidence: Bayesian model averaging, a fixed worst-case envelope, a calibrated reject option, and a risk-controlling threshold with a site-level upper confidence bound, both calibrated on separate nominal sites at α = 1%.",
      f"In the nominal world all rules were close and the calibrated rules met their target. When the survey degraded, the calibrated rules kept thresholds on probabilities that had lost their calibration (CRO: {g7(UT,'weak_survey','CRO')}% risk at {g7(UT,'weak_survey','CRO','coverage',d=0)}% coverage), whereas the gate and model averaging fell to about 3–4%.",
      f"Model averaging was close to the gate where the surveys were informative, but it diluted the hazardous alternatives where they were not: scaffold, faster change process, {g7(SF,'event_rate_and_bursts','BMA')}% for averaging against {g7(SF,'event_rate_and_bursts','G_5')}% for the gate. The fixed envelope released almost nothing in the utility domain.",
      "The text states that the gate is not uniformly better than averaging, and that no rule met the criterion at a useful coverage under the combined failures."]),
]

GENERAL = ("I thank the reviewer for a careful and constructive report. I have revised the manuscript to address every comment, and the revision adds five analyses, E9 to E13. They were run with new code (SubSurface_v7.py, release v2.2.0), which imports the original estimator, simulator and decision rules unchanged, and a self-test confirms that the gate at the original tolerance reproduces the earlier results exactly. "
           "All results and figures of the original submission are therefore unchanged. The new analyses are presented as robustness analyses added at revision, not as additional hypotheses. "
           "In the marked version of the manuscript, new or changed text is highlighted in yellow.")
SUMMARY = [
    "New Sections 8.5–8.9 (E9 gate tolerance, E10 correlated and common-cause hazards, E11 cost of abstention, E12 truss-derived scaffold criterion, E13 published decision rules), with Figs. 13–16 and Table 8.",
    "New Section 9.5 on deployment and data integration, with Table 9.",
    "Section 2.4 extended (robust and selective decision rules); Section 4.4 generalized to a tolerance δ with a monotonicity property; Section 4.5 adds four baselines; Table 4 lists E9–E13.",
    "Limitations (Section 9.4) rewritten for the scaffold boundary conditions, correlation, tolerance and cost; abstract, highlights, contributions, Table 7 (hypotheses, now Section 8.10), conclusions, data availability and Appendix A updated.",
    "Supplementary Material: new Tables S18–S21 and Fig. S15; ten references added.",
]

os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
doc = H.new_document(size=11, line=1.15)
H.para(doc, "**Response to the reviewer**", size=14, space_after=2)
H.para(doc, "Manuscript JRESS-D-26-08135: " + TITLE, size=10.5, space_after=2)
H.para(doc, "Reliability Engineering & System Safety. Author: Leon Sandler.", size=10, space_after=10)
H.para(doc, GENERAL, align="justify")
H.para(doc, "**Summary of changes**", space_after=2)
for t in SUMMARY:
    H.bullet(doc, t)
txt = ["RESPONSE TO THE REVIEWER - JRESS-D-26-08135 (one block per comment, for the reply boxes)", "", "GENERAL", GENERAL, ""]
H.para(doc, "**Reviewer 1**", size=12, space_after=4)
for i, (c, rs) in enumerate(COMMENTS, 1):
    p = doc.add_paragraph()
    r = p.add_run("Comment %d. " % i)
    r.bold = True
    r2 = p.add_run(c)
    r2.italic = True
    r2.font.color.rgb = RGBColor(0x33, 0x33, 0x66)
    p.paragraph_format.space_after = Pt(4)
    first = True
    for t in rs:
        H.para(doc, ("**Response.** " if first else "") + t, align="justify")
        first = False
    txt += ["COMMENT %d" % i, "\n\n".join(rs), ""]
import usspell  # noqa: E402
usspell.apply(doc, stop_at=None)
doc.save(os.path.join(HERE, "out", "Response_to_Reviewers_R1.docx"))
open(os.path.join(HERE, "out", "Response_to_Reviewers_R1_reply_boxes.txt"), "w", encoding="utf-8").write("\n".join(txt))
print("saved response")
