# -*- coding: utf-8 -*-
"""Change-aware manuscript, part 5: Discussion, Conclusions, declarations, appendices, references."""
HD("9. Discussion: model validity, failure modes and transferability")
HD("9.1 What the simulations show", 2)
P("**Demonstrated within the models.** (i) A map that is not updated for what can have changed since it was made becomes unreliable at a rate that the change process determines, and a decision layer that tracks the hazard state recursively can predict that rate for its own decisions (Sections 6.2 and 7.2). "
  "(ii) Work records are valuable as context and dangerous as explanation: using them to modulate the probability of change and the share of authorized events reduced the undetected hazardous states, and suppressing matched changes multiplied them (Sections 6.3 and 7.3). "
  "(iii) Continuous point sensors on a small share of the elements added little to periodic surveys, and where they were placed mattered more than whether the placement was optimized (Sections 6.4, 6.5 and 7.4). "
  "(iv) A gate over the model alternatives that the surveys have not rejected lowered risk under departures from the assumed change process and survey, but mainly by releasing fewer decisions; at the gate’s coverage the ungated estimator was close to it where the departure was a faster change process (Section 8.2). "
  "(v) In the survey evidence layer, a more elaborate spatial model was less reliable than a simpler one when its geometry assumption failed, the probabilities it attached to released segments could understate the observed risk by two orders of magnitude, and an unflagged sensor failure defeated every policy (Section 6.1). "
  "(vi) The scaffold conclusions on dynamic estimation did not depend on one definition of an unsafe structure: the dynamic estimator had the lower matched-coverage risk under all sixteen definitions tested, although the size of the advantage varied by a factor of about three (Section 8.4).", align="justify")
P("**Suggested, conditionally on the models resembling reality.** A monitoring system that supports safety decisions should publish with each decision the age and coverage of the evidence behind it, treat work records as probabilistic context and report the hazard probability and the authorization probability separately, "
  "and be run beside a model whose disagreement with it is a warning. The architecture should not be judged by the accuracy of its estimate but by the risk of the decisions it supports at the coverage at which they are taken.", align="justify")
P("**Not established.** Whether any of the sensor models, change processes or reporting probabilities resembles a real utility corridor or scaffold; whether a real work-permit system has the record, delay and misattribution characteristics assumed; whether the hazard of the synthetic scaffold criterion corresponds to the structural hazard of a real scaffold; "
  "whether the change processes of real infrastructure are independent across elements (the bursts of Section 8.2 are one departure, not a model of reality); and any result in a specific plant, country or network. The numbers are properties of the simulators.", align="justify")
HD("9.2 Model validity and the role of abstention", 2)
P("The gate is one answer to the question of when a model has become invalid. Its likelihood-based rejection makes an alternative that the surveys contradict stop constraining the decision, and keeps the others in force. Two features of the results qualify it. "
  "First, it can only reject what the surveys reveal: silent failures of sensors that the surveys do not cover, or misattributed work records, leave the surveyed predictive likelihood unchanged. Second, its benefit is bought in abstention: a scaffold that is not released for use, "
  "or a segment that must be verified by a trial pit. A policy has to be judged on the risk–coverage curve and on the cost of the decisions it declines to take.", align="justify")
P(GATE_COST_DISCUSSION, align="justify", new=True)
P("The result that a more complex spatial model can be less reliable than a simpler one when its assumptions are wrong, and the result that a change-aware estimator is more reliable than a static one when the change process is as assumed, are not in conflict. "
  "They are two instances of the same principle: the reliability of a decision is conditional on the validity of the model that supports it, and a method should be evaluated both where its assumptions hold and where they do not.", align="justify")
HD("9.3 Transferability", 2)
P("The framework is stated for elements with a hidden hazard state, observed asynchronously, with records of work. It transfers to other infrastructure whose state changes between observations: a pipeline whose wall thickness is surveyed periodically and monitored at a few points, a temporary works structure, a rail track. "
  "What transfers is the method: the decision, not the estimate, as the object of analysis; the observation age and coverage as explicit variables; the work record as context; and the evaluation at matched coverage against static and domain-specific baselines under single and combined failures. What does not transfer is any number.", align="justify")
HD("9.4 Limitations and what field validation would need", 2)
for t in (
    "**No external validation.** The sensor models, the change processes and the work-record model are assumed. For the utility domain no published detection dataset was reproduced; for the scaffold there is no external check. A comparison with measured data in both domains is the necessary next step, and further synthetic experiments cannot replace it.",
    "**Synthetic scaffold criterion and its boundary conditions.** Hazard labels for the scaffold come from a simple, monotone criterion (Sections 7 and 8.4) or from a planar pin-jointed truss with assumed loads, tube properties, tie stiffness and limit criteria (Section 8.8); neither is a structural assessment. "
    "What the scaffold results support is a comparison of decision layers given a criterion: that tracking modifications and using permits as context lowers the risk of the decisions taken on the evidence, and that the gate abstains under mismatch. They do not support any statement about the load capacity of a scaffold, the sizing of its members, "
    "the behavior of real couplers, which are semi-rigid and imperfect " + C("chandrangsu11") + ", out-of-plane and global stability, dynamic or wind loading, foundations, or compliance with a scaffold standard, and no conclusion should be extrapolated to a structure whose critical members have not been identified by a competent structural assessment.",
    "**Independence and simple change processes.** The estimators treat elements as independent and the events as a memoryless process; real removals are clustered and correlated with schedules. The burst scenario and the correlated and common-cause processes of Section 8.6 are departures with assumed forms (a Gaussian copula within a cluster, a bay or a site), not models of real work schedules, and the latent-correlation structure probability was calibrated on worlds with the same dependence (scenario-matched), which a deployment would have to replace with paired verification data from the site.",
    "**Calibration data.** The estimators are calibrated on simulated nominal worlds with known event labels; in practice the labels are unknown, and the event rates and record characteristics would have to be learned from the data and from audits.",
    "**Placement and gate parameters.** The risk-optimized placement uses 40 training worlds per site and the gate uses six alternatives; the rejection tolerance of 5 in log-likelihood was not tuned, and Section 8.5 shows how coverage and risk change with it. The gate bounds a modeled hazard probability over a finite, assumed set of alternatives (Section 4.4); it is not a guarantee, and the true process may lie outside the set.",
    "**Coverage and cost.** The risks are reported with the coverage, and Section 8.7 counts the holds, inspections and unsafe releases behind them; the inspections are counted without feeding their findings back into the estimator, the break-even ratios are in withheld decision-unit equivalents rather than measured inspection costs (batching, repeat visits, delay and mobilization are not costed), no money values are attached, and the costs of nodes and surveys are assumptions in node equivalents.",
    "**Reliability is conditional.** All figures are conditional decision reliability in the simulated environments; they do not include human factors, procedures or the consequences of a decision. No claim is made about hardware, certification for hazardous areas or deployment.",
):
    BUL(t, new=any(w in t for w in ("Section 8.5", "Section 8.6", "Section 8.7", "Section 8.8", "scenario-matched", "decision-unit")))
P("A field test would need, for the utility domain, a controlled corridor with known and changing utilities in at least two soils, surveyed repeatedly with GPR and EM and recorded with work orders, with trial pits as ground truth; for the scaffold, instrumented scaffolds with recorded and deliberately unrecorded modifications and an independent structural assessment of the resulting states. "
  "In both, the estimator would be calibrated on part of the data and its predicted risk compared with the observed risk on the rest, with a deliberately unflagged sensor fault and a deliberately wrong work record.", align="justify")

HD("9.5 Practical deployment and data integration", 2, new=True)
P("The estimator and the gate need five streams of records, each keyed by an element identifier and a time: an asset register that defines the elements and their observability; periodic survey records; point-sensor events with the diagnostic logs that say whether a sensor was healthy; work records; and verification outcomes that serve as ground truth. "
  "Table 9 maps them to the two domains. The output for each element and decision time is the release, verify or escalate recommendation together with the quantities that justify it: the hazard probability, the authorization probability of the last reported change, the age and coverage of the evidence and the alternatives that the gate retained.", align="justify", new=True)
CAP("**Table 9.** Inputs of the pipeline and their sources in the two domains (illustrative; the record systems differ between operators).", keep_next=True, new=True)
TAB([["Input", "Underground utilities", "Industrial scaffolding", "Role in the estimator"],
     ["Element identity", "GIS segment of the utility map", "Member of the scaffold design or BIM model", "Index of the hidden state; observability"],
     ["Periodic survey", "GPR/EM survey records with georeferencing", "Inspection or vision sweep of the visible members", "State reading (detection and false-alarm probabilities)"],
     ["Point sensors and health", "Continuous monitors; diagnostic logs", "Tilt, clamp-proximity or strain sensors; battery, link and calibration logs", "Event reports; flagged failures carry no evidence"],
     ["Work records", "Excavation, repair and installation orders", "Scaffold alteration permits and tags", "Context: event and authorization probabilities"],
     ["Evidence age", "Date of the last verified survey", "Date of the last competent-person inspection", "Drives the predicted growth of risk (Fig. 5)"],
     ["Ground truth", "Trial pits, exposed utilities, strike reports", "Inspection findings, structural assessment", "Calibration and audit of predicted risk"],
     ["Output", "Release for mechanical excavation, verify, hand-dig", "Continue use, inspect, close the scaffold", "Recommendation with its evidence"]], new=True, widths=[1.2, 1.9, 1.9, 1.7], size=7.4)
P("Three properties of real records matter more than any parameter of the simulation. Records refer to assets by identifiers that do not always match the map, so the rate at which a work record is attached to the wrong element is a quantity to be measured by auditing a sample of records against the work actually done, not assumed; "
  "records arrive late, are duplicated or lack a time, which the estimator absorbs only through the width of the permit window, so time stamps must be reconciled before the epoch grid is built; and sensor health must come from diagnostic logs, because an unflagged failure is the one failure that no part of the method can detect (Sections 6.1 and 8.2).", align="justify", new=True)
_n15 = int(np.ceil(1.96 ** 2 * 0.01 * 0.99 / 0.005 ** 2))
P("A transfer would proceed in four stages. (i) **Retrospective replay** of historical records with known outcomes, to estimate the event rates, the record and misattribution rates and the survey detection probabilities that the simulation assumes. "
  "(ii) **Site calibration** on part of those records and a frozen release rule. (iii) **Shadow operation**, in which the system recommends but does not control excavation or access, and each recommendation is compared with an independent verification; this is the field version of the predicted-against-observed check of Fig. 5b. "
  f"(iv) **Supervised use**, in which a competent person receives the recommendation and its evidence and decides. The size of stage (iii) follows from the risk to be verified: confirming a conditional risk of 1% to within ±0.5% (95% normal interval) needs about {_n15:,} independently verified released decisions, "
  "and more when decisions from the same site are correlated, since the site and not the element-epoch is then the independent unit (Section 5.2). During use, the number of retained alternatives and the coverage of the gate are themselves indicators: a gate that abstains more and more signals that the surveys no longer support the nominal model.", align="justify", new=True)
P("Public data can begin the first stage for one layer. A public dataset of 125 GPR surveying activities at thirteen construction sites in the Netherlands, with ground truth from trial trenches, " + C("terhuurne24") + " would allow the detection probabilities of the survey evidence layer to be estimated as a function of utility, depth and ground conditions, with the construction site as the unit of cross-validation; "
  "as described by its authors it consists of single surveying activities with trial-trench ground truth, without repeated surveys of a location, modifications or work permits, and so cannot test the change-aware layer. No public dataset known to the author combines repeated observations, work records and verified outcomes in either domain, and the stages above describe what such a dataset would have to contain.", align="justify", new=True)

HD("9.6 Industrial translation and future research", 2, new=True)
P("The framework is meant as a supplementary decision-reliability layer within existing monitoring and digital-twin systems, not as a replacement for the procedures that govern excavation and temporary works. "
  "Those procedures stay mandatory: in the United States, for example, the estimated location of underground installations must be determined before an excavation is opened and their exact location by safe and acceptable means as the work approaches them (US OSHA, 29 CFR 1926.651), "
  "and a scaffold must be inspected by a competent person before each work shift and after any occurrence that could affect its structural integrity (US OSHA, 29 CFR 1926.451). "
  "A release by the gate is a statement that the evidence supports proceeding under such a procedure, never an authority to skip it; the practical value of the layer lies in ranking where verification is most needed, in recording the evidence behind each decision and in flagging when the evidence no longer supports the model.", align="justify", new=True)
P("The same structure, a hidden hazard state observed periodically, partial continuous monitoring and records of work, appears in pipeline integrity management (corrosion monitoring, periodic wall-thickness or in-line inspection and maintenance records), railway track (track recording and maintenance orders), bridges (structural health monitoring and repair records) and process plants (process sensors and management-of-change records). "
  "These are potential extensions, not results of this study: each would need its own hazard definition, observation likelihoods and verification procedure, established independently of the method.", align="justify", new=True)
P("Four directions of research follow from the results. (i) **External validation.** Independently collected data are the first priority: public GPR data with physical ground truth " + C("terhuurne24") + " and experimental structural-health-monitoring benchmarks with reference and damaged states can calibrate individual observation models and test their transfer between sites, "
  "but the change-aware architecture as a whole can only be tested on longitudinal records that join observations, authorized and unauthorized modifications, sensor health and verified outcomes. "
  "(ii) **Closed-loop verification.** In this study a verification decision does not feed its outcome back into the estimator (Section 8.7). Treating each verification as an observation would make the question whether targeted verification reduces later uncertainty and repeated holds without increasing the risk; because verifying only the elements judged risky leaves the released decisions unchecked, independent random audits of released decisions would be needed against verification-selection bias, and they are also what a field estimate of the conditional risk requires. "
  "(iii) **Adaptive model uncertainty and dependence.** The six alternatives and the tolerance are fixed; online learning of event rates, discounted likelihoods, the generation of new alternatives and change-point tests for model validity would aim to tell uncertainty within a valid model from a model that no longer describes the infrastructure, "
  "and dynamic Bayesian networks or hierarchical common-cause models would extend Section 8.6 to dependence that is not known in advance, to be compared with the independence estimator and the dependence-free bound. "
  "(iv) **Inspection scheduling.** The cost analysis of Section 8.7 treats every withheld decision alike; a sequential formulation that minimizes the expected cost of inspections, delay, disruption and failure under a safety constraint and an inspection capacity, for instance by the value of information of each verification " + C("howard66") + " or by robust dynamic programming " + C("iyengar05") + ", "
  "would choose which verification is most informative, and should be compared with simple priority rules on independent test sites. These are testable extensions of the present simulation study, not capabilities it demonstrates.", align="justify", new=True)

HD("10. Conclusions")
P("The reliability of decisions supported by a monitoring system under changing infrastructure states was analysed in simulation on two structurally different problems. The conclusions apply to the models and not to the field.", align="justify")
for t in (
    f"Accounting for modifications and observation age lowered the conditional unsafe-decision risk by a factor of {H1_UT[0]:.1f} (utilities) and {H1_SF[0]:.1f} (scaffold) relative to static-state fusion at matched decision coverage, and the dynamic estimator’s predicted risk followed the observed risk as the time since the last survey grew.",
    f"Work records are context and not explanation: suppressing permit-matched changes left a hazardous, unflagged state after {m6(SUPP_MISS[UT],0)}% and {m6(SUPP_MISS[SF],0)}% of the changes made under a valid record, against {m6(CTX_MISS[UT],0)}% and {m6(CTX_MISS[SF],0)}% when the records were used as evidence.",
    "Continuous point sensors on a small share of the elements added little to periodic surveys, and risk-optimized placement was not consistently better than simple rules; the cadence of the survey and the placement relative to what the survey cannot see mattered more.",
    "A reliability gate over the model alternatives that the surveys have not rejected lowered the risk under mismatch, mainly by releasing fewer decisions, and no method was reliable against every failure mode; an unflagged failure that no survey reveals defeats all of them.",
    f"The abstention has a price that can be stated as a conditional threshold: the gate has the lower expected cost when an unsafe release costs more than about {BE[(UT,'combined')]:.0f} to {BE[(UT,'weak_survey')]:.0f} withheld non-hazardous decision units under mismatch and about {BE[(UT,'nominal')]:.0f} in the nominal utility world; these are decision-unit equivalents, not measured inspection costs. Its tolerance moves it along a risk–coverage curve, and keeping only the best-fitting model is the most dangerous setting where the surveys discriminate weakly.",
    f"A calibrated reject option and a risk-controlling threshold came close to their 1% target in the nominal utility world ({g7(UT,'nominal','CRO',d=2)}% and {g7(UT,'nominal','RCP',d=2)}%) and lost it when the survey degraded, because their calibration assumes that the deployment world resembles the calibration world; model averaging was close to the gate where the surveys were informative and diluted hazardous alternatives where they were not. At matched coverage the gate ranked hazards no better than model averaging or the envelope: its contribution is the choice of operating point.",
    "Correlated modifications left element-level risks nearly unchanged but widened the spread between sites, and made the independence assumption non-conservative for structure-level decisions under strongly bay-clustered damage; a latent-correlation structure probability calibrated on data with the same dependence, or a dependence-free bound, restores conservatism at a loss of coverage.",
    "In the survey evidence layer, a more elaborate spatial model was less reliable than a simpler one when its geometry assumption failed, and the probabilities attached to released decisions understated the observed risk by up to two orders of magnitude; the epistemic part of the variance of unsafe release was 58 to 98% across policies and structures.",
    "The conclusions for the scaffold held under sixteen member-count definitions of an unsafe structure and under labels from a planar truss model, but no criterion used here is a structural assessment of a real scaffold. The simulated performance has not been validated against field data. Validation against measured data, staged as in Section 9.5 and including deliberately wrong work records and unflagged sensor faults, is the necessary next step.",
):
    BUL(t, new=any(w in t for w in ("abstention has a price", "calibrated reject", "Correlated modifications", "planar truss")))
P("The study fixes definitions and a protocol for assessing the reliability of change-aware monitoring and shows which assumptions its conclusions rest on. It cannot show field performance.", align="justify")

# =============================================================================================== declarations
HD("Declarations", 1)
P("**CRediT authorship contribution statement.** Leon Sandler: Conceptualization, Methodology, Software, Validation, Formal analysis, Investigation, Visualization, Writing – original draft, Writing – review and editing.", align="justify")
P("**Funding.** This research received no specific grant from any funding agency in the public, commercial or not-for-profit sectors.", align="justify")
P("**Declaration of competing interests.** The author declares that he has no known competing financial interests or personal relationships that could have appeared to influence the work reported in this paper.", align="justify")
P("**Prior dissemination.** Two non-peer-reviewed white papers describing applications of the concept, one for underground utility detection and one for scaffold monitoring, were prepared in response to open innovation challenges on the Wazoku (InnoCentive) platform; neither is a publication. "
  "The numerical results of the first came from simulation code that was not available when this manuscript was prepared, and the simulation was reimplemented. A preprint of this work is available on Zenodo (https://doi.org/" + PP + "). The manuscript is not under consideration elsewhere.", align="justify")
P("**Data and code availability.** All code, configurations, results (results.json, results_v4.json, results_v5.json, results_v6.json, results_v7.json), figure scripts, tests and manuscript builders are available at %s (release %s) and are archived on Zenodo (software: https://doi.org/%s; manuscript preprint: https://doi.org/%s). "
  "Every table and figure is regenerated by the commands in Appendix A. No field data were used." % (REPO, RELEASE, SW, PP), align="justify")
P("**Declaration of generative AI and AI-assisted technologies in the writing process.** During the preparation of this work the author used Claude (Anthropic; Claude Sonnet 5.5 and, for the revision, Claude Opus 5.5, accessed through Claude Code) to help write and run the simulation code, generate figures and draft and edit the text. "
  "The simulation outputs were produced by running the released code with fixed seeds and were not written by the model. After using this tool, the author reviewed and edited the content as needed and takes full responsibility for the content of the publication.", align="justify")
P("**Acknowledgments.** None.", align="justify")

# =============================================================================================== appendices
HD("Appendix A. Reproducing the results", 1)
for line in ("pip install -r requirements.txt", "python SubSurface_MC.py --demo                 # %d self-tests" % len(R["selftests"]), "python SubSurface_MC.py --reproduce --out results --n 500 --blocks 10 --seed 42",
             "python SubSurface_v4.py --demo                 # %d self-tests" % len(R4["selftests"]), "python SubSurface_v4.py --reproduce --out results_v4 --seed 42",
             "python SubSurface_v5.py --demo                 # %d self-tests (survey evidence layer)" % len(R5["selftests"]), "python SubSurface_v5.py --reproduce --out results_v5 --seed 42 --workers 8",
             "python SubSurface_v6.py --demo                 # %d self-tests (change-aware layer)" % len(R6["selftests"]), "python SubSurface_v6.py --reproduce --out results_v6 --seed 42",
             "python SubSurface_v7.py --demo                 # %d self-tests (revision analyses E9-E13)" % len(R7["selftests"]), "python SubSurface_v7.py --reproduce --out results_v7 --seed 42",
             "python figure_generation.py --results results/results.json --out results/figures", "python figure_generation_v4.py --results results_v4/results_v4.json --out results_v4/figures",
             "python figure_generation_v5.py --results results_v5/results_v5.json --out results_v5/figures", "python figure_generation_v6.py --results results_v6/results_v6.json --out results_v6/figures",
             "python figure_generation_v7.py --results results_v7/results_v7.json --out results_v7/figures", "python tests/test_subsurface.py"):
    p = doc.add_paragraph()
    r = p.add_run(line)
    r.font.name = "Courier New"
    r.font.size = Pt(9.5)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
P("")
P("SubSurface_v6.py (the change-aware experiments) took %d minutes on one process (Python %s, NumPy %s); SubSurface_v5.py (the survey evidence layer) took %d minutes with eight processes. Every random stream is derived from the seed, an experiment tag and a site or block index, so that results do not depend on the number of processes. "
  "A fresh clone of release v2.1.0, whose code and results are identical to those of %s (which changes the manuscript text only), reproduced results_v6.json exactly (apart from the recorded run time and command line) and its self-tests and tests passed; SubSurface_v5.py and results_v5.json are unchanged from release v1.3.0, whose fresh-clone reproduction of results_v5.json was exact. Each results file records the command, the seed, the library versions, the definitions and every table quoted in this paper." % (
      round(R6["meta"]["runtime_s"] / 60), R6["meta"]["python"], R6["meta"]["numpy"], round(R5["meta"]["runtime_s"] / 60), RELEASE_PREV), align="justify")
P("SubSurface_v7.py (the analyses E9 to E13 added in the revision) imports the estimator, the simulator and the decision rules of SubSurface_v6.py unchanged and took %d minutes on one process. Its %d self-tests check, among others, that the gate at δ = 5 reproduces SubSurface_v6.py exactly, that the retained set and the gated probability are monotone in δ, "
  "that the copula keeps the marginal event rate, that the latent-correlation structure probability agrees with direct simulation and reduces to independence at ρ = 0, that the dependence-free bound is never below the independence value, and that the truss detects a mechanism and the second-order approximation is close to the exact probability in a small case." % (round(R7["meta"]["runtime_s"] / 60), len(R7["selftests"])), align="justify", new=True)

# =============================================================================================== references
HD("References", 1)
for key in ("numpy20", "scipy20", "mpl07"):
    K._note(key)
P("The simulations use NumPy " + C("numpy20") + ", SciPy " + C("scipy20") + " and Matplotlib " + C("mpl07") + " and scikit-learn for the surrogate models of the sensitivity analysis.", align="justify")
for key in ("saltelli10", "sobol01", "mckay79", "jansen99", "borgonovo16", "iooss15", "efron79", "field07", "clopper34", "brown01", "howard66", "gneiting07a", "gneiting07b", "brier50", "oberkampf04"):
    K._note(key)
BODY[0] = False
REFLINES = K.reference_list()
EPA = "US EPA (n.d.). Environmental Geophysics: Ground Penetrating Radar (Table 1, electromagnetic properties of earth materials). U.S. Environmental Protection Agency. https://archive.epa.gov/esd/archive-geophysics/web/html/ground-penetrating_radar.html (accessed 11 October 2026)."
SKL = "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: machine learning in Python. *Journal of Machine Learning Research* 12, 2825–2830."
import unicodedata


def _k(l):
    return unicodedata.normalize("NFKD", l).encode("ascii", "ignore").decode().lower()


OSHA1 = "US OSHA (n.d.). 29 CFR 1926.451, General requirements (Safety and Health Regulations for Construction, Subpart L, Scaffolds). U.S. Occupational Safety and Health Administration. https://www.osha.gov/laws-regs/regulations/standardnumber/1926/1926.451 (accessed 18 December 2026)."
OSHA2 = "US OSHA (n.d.). 29 CFR 1926.651, Specific excavation requirements (Safety and Health Regulations for Construction, Subpart P, Excavations). U.S. Occupational Safety and Health Administration. https://www.osha.gov/laws-regs/regulations/standardnumber/1926/1926.651 (accessed 18 December 2026)."
for extra in (EPA, SKL, OSHA1, OSHA2):
    ix = next((i for i, l in enumerate(REFLINES) if _k(l) > _k(extra)), len(REFLINES))
    REFLINES.insert(ix, extra)
for line in REFLINES:
    p = H.para(doc, line, size=9.5, space_after=3)
    p.paragraph_format.left_indent = Pt(18)
    p.paragraph_format.first_line_indent = Pt(-18)
    p.paragraph_format.line_spacing = 1.1

import usspell
print("US spelling edits:", usspell.apply(doc))
os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
json.dump(SUPP, open(os.path.join(HERE, "out", "supp_figs_cb.json"), "w"), indent=1)
out = os.path.join(HERE, "out", "Manuscript_R1_marked.docx" if MARKED else "Manuscript_R1.docx")
doc.save(out)
print("saved", out)
print("abstract words:", AB_WORDS, "body words (approx, excl. refs/tables):", WORDS["body"], "references:", len(K.USED))
