# -*- coding: utf-8 -*-
"""Update manuscript: four-panel Figure 8, real Table S5, OS detail, limitations."""
from docx import Document
from docx.shared import Inches, Pt

PATH = r"C:\Users\26476\Desktop\HCC_SCI_Manuscript_Revised_20261213.docx"
SAVE_PATH = r"C:\Users\26476\Desktop\HCC_SCI_Manuscript_Revised_20261213_v2.docx"
NEWPNG = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\hcc-ecology-reproducible\results\figures\endpoint_forest.png"
doc = Document(PATH)

def set_text(p, text):
    if p.runs:
        p.runs[0].text = text
        for r in p.runs[1:]:
            r._element.getparent().remove(r._element)
    else:
        p.add_run(text)

# 1) replace the embedded Figure 8 image (P79)
p79 = doc.paragraphs[79]
for r in list(p79.runs):
    r._element.getparent().remove(r._element)
p79.add_run().add_picture(NEWPNG, width=Inches(6.3))

# 2) rebuild Table S5 with real numbers
t = doc.tables[-1]
new_rows = [
    ["PFI, per-program adjusted Cox", "TCGA-LIHC", "342", "162 PFI events", "180",
     "age, sex, stage, grade (each program modeled separately)",
     "24 of 366 excluded for missing age/stage/grade; no imputation"],
    ["OS, per-program adjusted Cox", "TCGA-LIHC", "342", "115 deaths", "227",
     "age, sex, stage, grade",
     "same 24 complete-case exclusions; no program significant after mutual adjustment"],
    ["Recurrence, logistic", "CLCA", "184", "81 recurrences", "103 non-events",
     "age, sex, tumor purity",
     "55 of 239 missing RFS status and excluded; no imputation"],
    ["MVI, logistic", "CLCA", "238", "130 MVI positive", "108 negative",
     "age, sex, tumor purity",
     "1 of 239 missing MVI and excluded; no imputation"],
]
for i, row in enumerate(new_rows, start=1):
    for j, val in enumerate(row):
        cell = t.rows[i].cells[j]
        cell.text = val
        for r in cell.paragraphs[0].runs:
            r.font.size = Pt(9)

# 3) append program-level OS detail to P76
p76 = doc.paragraphs[76]
set_text(p76, p76.text + " For OS, no program remained significant after mutual "
"adjustment; in per-program adjusted models GPX4_REDOX (HR 1.23, 95% CI 1.02-1.49; "
"P=0.029) and SLC7A11_MYELOID (HR 1.19, 95% CI 1.00-1.41; P=0.049) showed nominal "
"associations that did not survive the five-program multivariable model and are "
"treated as exploratory.")

# 4) rewrite Figure 8 legend
LEGEND = ("Figure 8. Endpoint-stratified forest plot of the bulk clinical associations. "
"Per-program adjusted effects with 95% confidence intervals: (A) TCGA PFI hazard "
"ratios and (B) TCGA OS hazard ratios (adjusted for age, sex, stage, grade; n=342); "
"(C) CLCA recurrence odds ratios (n=184) and (D) CLCA MVI odds ratios (n=238) "
"(adjusted for age, sex, tumor purity). Filled markers indicate P<0.05 and open "
"markers non-significant. Only LIPID_EXCLUSION for TCGA PFI and LCN2_BARRIER for CLCA "
"recurrence are robust; the nominal OS associations disappear after mutual "
"adjustment, and no program is associated with CLCA MVI. The composite EcoScore is "
"retained only as a negative control (Figure 3), and AUCs are exploratory "
"discrimination without calibration or clinical-utility analysis.")
for p in doc.paragraphs:
    if p.text.startswith("Figure 8. Endpoint-stratified forest plot") and "95%" in p.text:
        set_text(p, LEGEND)
        break

# 5) refine Limitations Seventh
SEVENTH = ("Seventh, the available data do not support an independent time-to-recurrence "
"analysis. In CLCA, RFS_DAYS is recorded only for the 81 patients with a recurrence "
"event; the 103 recurrence-free patients have no follow-up time, so censoring times "
"cannot be constructed and neither cause-specific Cox nor Fine-Gray competing-risk "
"models can be fitted. Accordingly, this study cannot establish or validate a "
"recurrence prediction model; the reported hazard and odds ratios are modest, "
"endpoint-specific ecological associations rather than clinical risk estimates. A "
"dedicated time-to-event cohort with harmonized follow-up and competing events is "
"required before any clinical prediction model could be claimed.")
for p in doc.paragraphs:
    if p.text.startswith("Seventh,"):
        set_text(p, SEVENTH)
        break

doc.save(SAVE_PATH)
print("manuscript saved to", SAVE_PATH)
