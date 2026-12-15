# -*- coding: utf-8 -*-
"""Replace the seven limitation items with one concise paragraph, save as new file."""
from docx import Document

SRC = r"C:\Users\26476\Desktop\HCC_SCI_Manuscript_Revised_20261213_v2.docx"
DST = r"C:\Users\26476\Desktop\HCC_SCI_Manuscript_Revised_20261215.docx"
doc = Document(SRC)

NEWTEXT = ("Several limitations should be considered. The spatial and single-cell "
"cohorts are small, derive from selected post-transplant donors with author-provided "
"labels, and support hypothesis generation rather than population-level inference, "
"while detection dropout may affect sparse transcripts such as LCN2 and SLC7A11. No "
"new multiplex immunofluorescence or functional experiments were performed, the mouse "
"MASLD-HCC model does not fully recapitulate human HCC heterogeneity, and "
"network-centrality and enrichment are candidate-set-dependent prioritization rather "
"than causal evidence. TCGA and CLCA differ in platform, ethnicity, treatment era, and "
"endpoint, so PFS and recurrence are not interchangeable; because CLCA lacks "
"follow-up times for recurrence-free patients, time-to-event and competing-risk "
"models cannot be fitted and no validated recurrence-prediction model can be claimed. "
"The reported effects are therefore modest, endpoint-specific ecological associations "
"that require confirmation in larger independent cohorts with dedicated imaging and "
"functional validation.")

paras = doc.paragraphs
start = next(i for i, p in enumerate(paras) if p.text.strip() == "Limitations")
body = []
for p in paras[start + 1:]:
    if p.style.name.startswith("Heading"):
        break
    if p.text.strip():
        body.append(p)

if not body:
    raise RuntimeError("no limitation body paragraphs found")

body[0].insert_paragraph_before(NEWTEXT, style="Normal")
for p in body:
    p._element.getparent().remove(p._element)

doc.save(DST)
print("saved", DST, "| replaced", len(body), "items")
