# -*- coding: utf-8 -*-
"""References added in the revision (v2.2.0). Bibliographic details checked against Crossref (DOIs), the JMLR page, the NeurIPS proceedings page and arXiv on 2026-12-18."""
import common as K

NEW = [
    dict(key="iyengar05", doi="10.1287/moor.1040.0129", authors=[["Iyengar", "Garud N."]], year=2005, title="Robust Dynamic Programming", journal="Mathematics of Operations Research",
         volume="30", issue="2", pages="257-280", type="journal-article"),
    dict(key="nilim05", doi="10.1287/opre.1050.0216", authors=[["Nilim", "Arnab"], ["El Ghaoui", "Laurent"]], year=2005,
         title="Robust Control of Markov Decision Processes with Uncertain Transition Matrices", journal="Operations Research", volume="53", issue="5", pages="780-798", type="journal-article"),
    dict(key="hoeting99", doi="10.1214/ss/1009212519", authors=[["Hoeting", "Jennifer A."], ["Madigan", "David"], ["Raftery", "Adrian E."], ["Volinsky", "Chris T."]], year=1999,
         title="Bayesian model averaging: a tutorial", journal="Statistical Science", volume="14", issue="4", pages="382-417", type="journal-article"),
    dict(key="berger94", doi="10.1007/BF02562676", authors=[["Berger", "James O."]], year=1994, title="An overview of robust Bayesian analysis", journal="Test", volume="3", issue="1", pages="5-124",
         type="journal-article"),
    dict(key="nelsen06", doi="10.1007/0-387-28678-0", authors=[["Nelsen", "Roger B."]], year=2006, title="An Introduction to Copulas", journal="", volume="", issue="", pages="", type="book-springer"),
    dict(key="chandrangsu11", doi="10.1016/j.jcsr.2010.12.004", authors=[["Chandrangsu", "Taweep"], ["Rasmussen", "Kim J.R."]], year=2011,
         title="Investigation of geometric imperfections and joint stiffness of support scaffold systems", journal="Journal of Constructional Steel Research", volume="67", issue="4", pages="576-584",
         type="journal-article"),
    dict(key="terhuurne24", doi="10.1016/j.dib.2024.110329", authors=[["ter Huurne", "Ramon"], ["olde Scholtenhuis", "Léon"], ["Dorée", "André"]], year=2024,
         title="Ground penetrating radar at work: A realistic perspective on utility surveying in the Netherlands through a comprehensive dataset", journal="Data in Brief", volume="54", issue="",
         pages="110329", type="journal-article"),
    dict(key="geifman17", doi="", url="https://papers.nips.cc/paper_files/paper/2017/hash/4a8423d5e91fda00bb7e46540e2b0cf1-Abstract.html", authors=[["Geifman", "Yonatan"], ["El-Yaniv", "Ran"]],
         year=2017, title="Selective Classification for Deep Neural Networks", journal="", volume="", issue="", pages="", type="proc",
         venue="in: Advances in Neural Information Processing Systems 30 (NIPS 2017)"),
    dict(key="elyaniv10", doi="", url="https://jmlr.org/papers/v11/el-yaniv10a.html", authors=[["El-Yaniv", "Ran"], ["Wiener", "Yair"]], year=2010,
         title="On the Foundations of Noise-free Selective Classification", journal="Journal of Machine Learning Research", volume="11", issue="", pages="1605-1641", type="journal-url"),
    dict(key="angelopoulos22", doi="", url="https://arxiv.org/abs/2208.02814", authors=[["Angelopoulos", "Anastasios N."], ["Bates", "Stephen"], ["Fisch", "Adam"], ["Lei", "Lihua"], ["Schuster", "Tal"]],
         year=2022, title="Conformal Risk Control", journal="", volume="", issue="", pages="", type="preprint", venue="arXiv preprint arXiv:2208.02814"),
]

for r in NEW:
    k = r["key"]
    pseudo = r["doi"].lower() if r["doi"] else "url:" + r["url"]
    rr = dict(r, doi=r["doi"] or pseudo)
    K.BYDOI[pseudo.lower()] = rr
    K.KEYS[k] = pseudo

_orig_ref_line = K.ref_line


def ref_line(key):
    r = K.rec(key)
    if r.get("type") not in ("book-springer", "proc", "journal-url", "preprint"):
        return _orig_ref_line(key)
    names = ["%s, %s" % (fam, K.initials(giv)) for fam, giv in r["authors"]]
    au = ", ".join(names[:-1]) + ", & " + names[-1] if len(names) > 1 else names[0]
    if r["type"] == "book-springer":
        return "%s (%s). *%s*, 2nd ed. Springer Series in Statistics. Springer, New York. https://doi.org/%s" % (au, r["year"], r["title"], r["doi"])
    if r["type"] == "proc":
        return "%s (%s). %s, %s. %s" % (au, r["year"], r["title"], r["venue"], r["url"])
    if r["type"] == "journal-url":
        return "%s (%s). %s. *%s* %s, %s. %s" % (au, r["year"], r["title"], r["journal"], r["volume"], r["pages"], r["url"])
    return "%s (%s). %s. %s. %s" % (au, r["year"], r["title"], r["venue"], r["url"])


K.ref_line = ref_line
