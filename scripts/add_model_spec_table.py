# -*- coding: utf-8 -*-
"""Add Supplementary Table S5: model specification with real event counts."""
from docx import Document
from docx.shared import Pt

PATH = r"C:\Users\26476\Desktop\HCC_SCI_Manuscript_Revised_20261213.docx"
doc = Document(PATH)

cols = ["Model", "Cohort", "N", "Events / outcome", "Censored",
        "Adjustment covariates", "Missing-data handling"]
rows = [
    ["PFI, multivariable Cox", "TCGA-LIHC", "371", "180 PFI events", "191",
     "age, sex, stage, grade, five programs",
     "complete-case; no imputation"],
    ["OS, class-level log-rank", "TCGA-LIHC", "377", "132 deaths", "245",
     "TME class (no significant between-class OS difference)",
     "full clinical data resource; 0 NA"],
    ["Recurrence, logistic", "CLCA", "239",
     "binary recurrence (40.5-46.7% by class)", "n/a",
     "available source clinical covariates; Firth if sparse/separation",
     "complete-case; per-model exclusions not retained locally"],
    ["MVI, logistic", "CLCA", "239",
     "binary MVI (47.6-60.3% by class)", "n/a",
     "available source clinical covariates",
     "unannotated MVI treated as missing and excluded; counts not retained locally"],
]

anchor = None
for p in doc.paragraphs:
    if p.style.name == "Heading 1" and p.text.strip() == "Data availability":
        anchor = p
        break
if anchor is None:
    raise RuntimeError("Data availability anchor not found")

# heading
h = anchor.insert_paragraph_before("Table S5. Model specification, sample sizes, and "
                                   "event counts for the bulk clinical analyses.",
                                   style="Heading 2")

# build table at end, then move it before the anchor
table = doc.add_table(rows=1 + len(rows), cols=len(cols))
table.style = "Table Professional"
for j, c in enumerate(cols):
    cell = table.rows[0].cells[j]
    cell.text = c
    for r in cell.paragraphs[0].runs:
        r.font.bold = True
        r.font.size = Pt(9)
for i, row in enumerate(rows, start=1):
    for j, val in enumerate(row):
        cell = table.rows[i].cells[j]
        cell.text = val
        for r in cell.paragraphs[0].runs:
            r.font.size = Pt(9)

anchor._p.addprevious(table._tbl)
doc.save(PATH)
print("added Table S5 with", len(rows), "model rows")
