# -*- coding: utf-8 -*-
"""Selective merge of the Rubriq language edit of revision 1 into the built manuscripts.

    python rubriq_r1_merge.py      (after build_manuscript_cb.py and build_manuscript_cb.py --marked)

rubriq_r1/Manuscript_R1_clean.docx is the version sent to Rubriq, rubriq_r1/Manuscript_R1_clean_rub.docx the edited one. Every word-level edit is
accepted except those listed in REJECT (meaning changed, grammar broken, reference titles or author lists altered, CRediT terms, table notation).
The accepted edits are applied run by run to out/Manuscript_R1.docx and out/Manuscript_R1_marked.docx, so formatting, highlighting and equations are
kept, and the results are written to out/Manuscript_R1_final.docx and out/Manuscript_R1_marked_final.docx. The script stops if a built paragraph no
longer matches the version that was sent to Rubriq.
"""
import difflib
import os
import re
import sys

import docx
from docx.oxml.ns import qn

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "rubriq_r1")

# (paragraph index, removed words, inserted words); None as the paragraph's only entry rejects every edit of that paragraph
REJECT = {
    13: [("", "and"), ("8);", "8).")],                                     # breaks the enumeration (i)-(v)
    14: [("beside", "in addition to")],                                    # changes the meaning
    48: [("are", "is the")],                                               # W_t are events
    52: [("not,", "not")],                                                 # ambiguous without the comma
    75: [("the", ""), ("is", "are")],                                      # "which" refers to the assumption, not the rates
    107: [("them", "")],                                                   # the analyses vary the parameters
    110: [("introduced,", "introduced")],                                  # the scenarios belong to the analysis, not to the change
    147: [("one;", "rule;")],
    161: [("either", "")],
    182: [("showed", "was shown")],
    205: [("that", "of"), ("rules", "rule"), ("threshold", "thresholds")],  # garbled
    212: [("explanation:", "explanations:")],
    216: None,                                                             # garbled ("an alternative in that ... keep")
    218: None,                                                             # paired commas removed
    220: [("works", "work")],                                              # "temporary works" is the technical term
    235: [("more and", "increasingly")],
    254: None,                                                             # CRediT taxonomy terms
    333: None, 358: None, 359: None, 360: None, 362: None, 363: None, 365: None, 367: None,   # references: titles, author lists, agency names
}
REJECT_TABLES = {6}                                                        # "n/a / 0" notation of Table 7
REJECT_TABLE_CAPTION = {200: None}
REJECT.update(REJECT_TABLE_CAPTION)


def toks(s):
    return re.findall(r"\S+|\s+", s)


def merged_text(i, old, new):
    rules = REJECT.get(i, [])
    if rules is None:
        return old
    a, b = toks(old), toks(new)
    out = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            out += a[i1:i2]
            continue
        key = ("".join(a[i1:i2]).strip(), "".join(b[j1:j2]).strip())
        out += a[i1:i2] if key in rules else b[j1:j2]
    return "".join(out)


def text_nodes(p_el):
    return [t for t in p_el.iter(qn("w:t"))]


def splice(p_el, old, new):
    """apply the token-level difference old -> new to the w:t nodes of a paragraph, keeping run formatting"""
    nodes = text_nodes(p_el)
    if "".join(n.text or "" for n in nodes) != old:
        raise SystemExit("paragraph text does not match the version sent to Rubriq:\n" + old[:120])
    a, b = toks(old), toks(new)
    edits = []
    pos = 0
    starts = [0]
    for t in a:
        pos += len(t)
        starts.append(pos)
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal":
            edits.append((starts[i1], starts[i2], "".join(b[j1:j2])))
    for s, e, rep in reversed(edits):
        off = 0
        spans = []
        for n in nodes:
            L = len(n.text or "")
            spans.append((n, off, off + L))
            off += L
        first = True
        for n, o0, o1 in spans:
            inside = (o0 <= s < o1) if s < e else (o0 < s <= o1 or (s == 0 and o0 == 0))
            if first and inside:
                txt = n.text or ""
                n.text = txt[:s - o0] + rep + (txt[e - o0:] if e <= o1 else "")
                n.set(qn("xml:space"), "preserve")
                first = False
                if e <= o1:
                    break
            elif not first and o0 < e:
                txt = n.text or ""
                n.text = txt[min(e, o1) - o0:]
                n.set(qn("xml:space"), "preserve")
                if e <= o1:
                    break
        if first:
            raise SystemExit("could not place an edit at offset %d" % s)


def merge(target, out):
    base = docx.Document(os.path.join(SRC, "Manuscript_R1_clean.docx"))
    rub = docx.Document(os.path.join(SRC, "Manuscript_R1_clean_rub.docx"))
    doc = docx.Document(target)
    pb, pr, pt = base.paragraphs, rub.paragraphs, doc.paragraphs
    assert len(pb) == len(pr) == len(pt), (len(pb), len(pr), len(pt))
    n = 0
    for i, (x, y, p) in enumerate(zip(pb, pr, pt)):
        if x.text != y.text:
            m = merged_text(i, x.text, y.text)
            if m != x.text:
                splice(p._p, x.text, m)
                n += 1
    nt = 0
    for ti, (tb, tr, tt) in enumerate(zip(base.tables, rub.tables, doc.tables)):
        if ti in REJECT_TABLES:
            continue
        for rb, rr, rt in zip(tb.rows, tr.rows, tt.rows):
            for cb, cr, ct in zip(rb.cells, rr.cells, rt.cells):
                for qb, qr, qt in zip(cb.paragraphs, cr.paragraphs, ct.paragraphs):
                    if qb.text != qr.text:
                        splice(qt._p, qb.text, qr.text)
                        nt += 1
    doc.save(out)
    print("%s: %d paragraphs and %d table cells edited" % (os.path.basename(out), n, nt))


if __name__ == "__main__":
    o = os.path.join(HERE, "out")
    merge(os.path.join(o, "Manuscript_R1.docx"), os.path.join(o, "Manuscript_R1_final.docx"))
    merge(os.path.join(o, "Manuscript_R1_marked.docx"), os.path.join(o, "Manuscript_R1_marked_final.docx"))
    sys.exit(0)
