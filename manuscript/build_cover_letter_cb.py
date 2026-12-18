# -*- coding: utf-8 -*-
"""Revision cover letter and highlights, RESS JRESS-D-26-08135 R1.   python build_cover_letter_cb.py -> out/Cover_Letter_R1.docx, out/Highlights_R1.docx"""
import json
import os
import sys

from docx.shared import Pt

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
RELEASE = "v2.2.0"
TITLE = "Change-Aware Reliability-Gated Sensor Fusion: Risk-Bounded Decisions Under Infrastructure Modifications and Model Uncertainty"
exec(open(os.path.join(HERE, "cb_numbers.py"), encoding="utf-8").read())
import usspell  # noqa: E402

os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
d = H.new_document(size=11, line=1.15)
H.para(d, "**Highlights** – " + TITLE, space_after=8)
for t in HL:
    H.bullet(d, t)
usspell.apply(d, stop_at=None)
d.save(os.path.join(HERE, "out", "Highlights_R1.docx"))

doc = H.new_document(size=11, line=1.15)


def para(text, after=6):
    p = doc.add_paragraph()
    H.add_rich(p, text)
    p.paragraph_format.space_after = Pt(after)
    return p


for line in ("Leon Sandler", "The Conscious Machine – Independent Research, Northbrook, Illinois, USA", "sandler.leon@gmail.com", "ORCID: https://orcid.org/0009-0007-4584-808X"):
    para(line, after=0)
para("")
para(os.environ.get("LETTER_DATE", "18 December 2026"))
para("Prof. Marko Čepin\nEditor-in-Chief, Reliability Engineering & System Safety", after=10)
para("Dear Professor Čepin,")
para("Thank you for the opportunity to revise manuscript JRESS-D-26-08135, **“%s.”** I am grateful to the reviewer for a constructive report, and I submit the revised manuscript together with a point-by-point response and a version in which new or changed text is highlighted; the manuscript was also copy-edited for language throughout, and these edits, which change no content, are not highlighted." % TITLE)
para("The revision answers each of the reviewer’s six comments with new analysis rather than discussion alone. Five robustness analyses were added: the sensitivity of the reliability gate to its model-rejection tolerance (E9), correlated and common-cause hazards with a dependence-aware and a dependence-free structure probability (E10), "
     "the operational cost of abstention expressed as withheld decisions, batched visits and a break-even cost ratio (E11), a scaffold benchmark whose hazard labels come from a planar truss model instead of a member-count rule (E12), and a comparison with published robust and selective decision rules on identical evidence, both at their operating thresholds and at matched coverage (E13). "
     "Two new sections describe how the pipeline would be connected to real sensor, survey and work-permit records and validated in stages (Section 9.5), and how it would sit beside mandatory inspection procedures, which other infrastructure it might extend to, and which research must precede field use (Section 9.6). The boundary conditions of the scaffold results are now stated explicitly, and no structural safety claim is made.")
para(f"The main conclusions are unchanged and are now qualified more precisely. The gate pays for its lower risk with abstention: at matched coverage it ranks hazards no better than model averaging, and its contribution is the choice of operating point. "
     f"Under model mismatch it has the lower expected cost when an unsafe release costs more than about {BE[(UT,'combined')]:.0f} to {BE[(UT,'weak_survey')]:.0f} withheld non-hazardous decisions, a conditional threshold in decision-unit equivalents rather than a measured saving. "
     "Calibration-based reject options lost their risk control when the survey degraded, model averaging diluted hazardous alternatives where the surveys could not discriminate, and no rule, the gate included, met the criterion at a useful coverage under the combined failures. "
     "The dynamic estimator kept its advantage under labels derived from a truss model. The new analyses use new code that imports the original estimator unchanged, and the original results are reproduced exactly; all code and results are openly available (release %s at %s, archived on Zenodo)." % (RELEASE, REPO))
para("The reviewer also suggested four references on flexible and wearable sensing hardware. I read them, but they do not bear on the decision layer studied here, which does not model sensing hardware, and I have explained this in the response. "
     "The manuscript remains a simulation study, as it states throughout, and it is not under consideration elsewhere. I am the sole author, have no competing interests and received no funding. The declaration of generative AI use has been updated to include the model used for the revision.")
para("Thank you for considering the revised manuscript.")
para("Sincerely,", after=18)
para("Leon Sandler")
para("The Conscious Machine – Independent Research", after=0)
para("Northbrook, Illinois, USA")
usspell.apply(doc, stop_at=None)
doc.save(os.path.join(HERE, "out", "Cover_Letter_R1.docx"))
print("saved cover letter and highlights; highlight lengths", [len(t) for t in HL])
