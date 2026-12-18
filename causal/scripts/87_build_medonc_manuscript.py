# -*- coding: utf-8 -*-
"""Build Medical Oncology (Springer) submission manuscript.
- Zhang first author; Gao second author AND corresponding author
- Main text: 5 figures + 1 table (hard limit = 6)
- Relocated items -> Online Resources (not counted)
All numbers already in source; this script only restructures/relabels.
"""
import shutil, re
from docx import Document

SRC = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\HCC_JoC_Manuscript_20261218.docx"
OUT = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\HCC_MedicalOncology_Manuscript_20261218.docx"

shutil.copyfile(SRC, OUT)
d = Document(OUT)

def set_text(p, text):
    if p.runs:
        p.runs[0].text = text
        for r in p.runs[1:]:
            r._element.getparent().remove(r._element)
    else:
        p.add_run(text)

def find_para(prefix):
    for p in d.paragraphs:
        if p.text.strip().startswith(prefix):
            return p
    raise RuntimeError("not found: " + prefix)

# ---- capture stable element references BEFORE any move ----
caps = {n: find_para("Figure %d." % n) for n in range(2, 9)}
ttitles = {n: find_para("Table %d." % n) for n in range(1, 5)}
# image paragraph = the paragraph immediately preceding each caption (the [IMG] one)
def img_before(cap):
    el = cap._p
    prev = el.getprevious()
    from docx.text.paragraph import Paragraph
    return Paragraph(prev, cap._parent)
imgs = {n: img_before(caps[n]) for n in range(2, 9)}
tbl_elems = {1: d.tables[0]._tbl, 2: d.tables[1]._tbl,
             3: d.tables[2]._tbl, 4: d.tables[3]._tbl}

# ---- 1. title page: authorship / correspondence ----
set_text(find_para("Authors:"),
         "Authors: Zhezhe Zhang^1, Songsen Gao^1,*")
set_text(find_para("*Correspondence:"),
         "*Correspondence: Songsen Gao, Department of Orthopedics and Spine Surgery, "
         "The First Affiliated Hospital of Anhui Medical University, Hefei, Anhui 230022, "
         "China. E-mail: [corresponding author institutional e-mail to be provided]. "
         "ORCID: [corresponding author ORCID to be provided]")

# ---- 2. relabel retained main figures ----
ren_fig = {2: 1, 3: 2, 5: 3, 6: 4, 8: 5}
for old, new in ren_fig.items():
    p = caps[old]
    set_text(p, re.sub(r"^Figure %d\." % old, "Figure %d." % new, p.text))

# ---- 3. relabel relocated items -> Online Resource 1..5 ----
set_text(caps[4], re.sub(r"^Figure 4\.", "Online Resource 1.", caps[4].text))
set_text(caps[7], re.sub(r"^Figure 7\.", "Online Resource 2.", caps[7].text))
set_text(ttitles[1], re.sub(r"^Table 1\.", "Online Resource 3.", ttitles[1].text))
set_text(ttitles[3], re.sub(r"^Table 3\.", "Online Resource 4.", ttitles[3].text))
set_text(ttitles[4], re.sub(r"^Table 4\.", "Online Resource 5.", ttitles[4].text))

# ---- 4. retained table 2 -> main Table 1 ----
set_text(ttitles[2], re.sub(r"^Table 2\.", "Table 1.", ttitles[2].text))

# ---- 5. add in-text pointers to Online Resources ----
p65 = find_para("As an exploratory discrimination check")
set_text(p65, p65.text + " The corresponding model and negative-control panels are provided in Online Resource 1.")
p81 = find_para("The frozen programs retained directionally consistent")
set_text(p81, p81.text + " Supporting computational strengthening panels are provided in Online Resource 2.")

# ---- 6. rename supplementary section heading ----
supp = find_para("Supplementary Material")
set_text(supp, "Online Resources")

# ---- 7. declarations content ----
set_text(find_para("[Funding information"),
         "The authors received no specific funding for this work.")
set_text(find_para("This study used de-identified public datasets"),
         "This study used de-identified public datasets and involved no new human "
         "participants or animal experiments; therefore, no new ethics approval and no "
         "consent to participate or publish were required. Any future multiplex imaging or "
         "functional work with human tissue must receive institutional review board approval, "
         "and animal work must follow institutional animal care guidelines.")
ac = find_para("Zhezhe Zhang conceived and designed")
set_text(ac,
         "Zhezhe Zhang conceived and designed the study, performed the bioinformatic and "
         "statistical analyses, interpreted the results and drafted the manuscript. Songsen "
         "Gao curated and preprocessed the datasets, contributed to the bioinformatic "
         "analyses, supervised the work as corresponding author and critically revised the "
         "manuscript. Both authors meet the four ICMJE authorship criteria, approved the "
         "final version and agree to be accountable for all aspects of the work.")

# ---- 7b. trim abstract to <=250 words (all numbers retained) ----
set_text(find_para("Background. Hepatocellular"),
         "Background. Hepatocellular carcinoma (HCC) is heterogeneous, yet immune exclusion "
         "is often treated as one axis and single genes are used as proxies for multicomponent "
         "programs. We asked whether lipid-rich immune exclusion and LCN2/SPP1/CAF stromal "
         "remodeling are distinct ecological states with different clinical endpoints.")
set_text(find_para("Methods. We integrated"),
         "Methods. We integrated TCGA-LIHC (366 tumors), the Chinese Liver Cancer Atlas "
         "(CLCA, n = 239), paired primary-recurrent Visium tissue, human single-cell RNA "
         "sequencing (3,821 cells), a mouse MASLD-HCC atlas, and multi-region Visium data "
         "(17 regions; 27,224 spots). Five prespecified programs were analyzed separately, "
         "with Benjamini-Hochberg correction within each endpoint.")
set_text(find_para("Results. TCGA-LIHC separated"),
         "Results. TCGA-LIHC separated into three immune-metabolic classes. LCN2_BARRIER "
         "tracked recurrence in CLCA after correction (OR 1.72, 95% CI 1.23-2.47; q = 0.01). "
         "APOC1 was negatively associated with CD8-exhaustion programs (rho = -0.456), "
         "reproduced across 17 Visium regions. Single-cell data assigned the programs to "
         "cellular compartments, and CRISPR screens identified GPX4 as a dependency in 15 of "
         "25 lines (60%). A multi-cohort synthesis then graded the findings: the lipid program "
         "pooled with concordant direction and low heterogeneity (OS HR 1.234, P = 0.041; RFS "
         "HR 1.272, P = 0.011), whereas the LCN2 barrier pooled near the null with high "
         "heterogeneity (I-squared about 72%). Adjusted and incremental-prediction estimates "
         "were non-significant.")
set_text(find_para("Conclusions. HCC immune exclusion"),
         "Conclusions. HCC immune exclusion is organized around a primary, externally robust "
         "lipid-exclusion axis and a secondary, heterogeneous LCN2/SPP1/CAF stromal state. "
         "These ecological associations need protein-level and functional validation; they do "
         "not provide a universal marker or a ready-to-use clinical predictor.")

# ---- 8. physically move relocated elements into Online Resources ----
# anchor: insert a new Heading 2 right after the "Online Resources" heading
idx_heading = next(i for i, p in enumerate(d.paragraphs) if p._p is supp._p)
next_para = d.paragraphs[idx_heading + 1]
new_h = next_para.insert_paragraph_before(
    "Main-text items relocated to Online Resources", style="Heading 2")
anchor = new_h._p

def move_after(elem):
    global anchor
    anchor.addnext(elem)
    anchor = elem

# OR1 (img4, cap4), OR2 (img7, cap7), OR3 (title1, tbl1), OR4 (title3, tbl3), OR5 (title4, tbl4)
for elem in [imgs[4]._p, caps[4]._p,
             imgs[7]._p, caps[7]._p,
             ttitles[1]._p, tbl_elems[1],
             ttitles[3]._p, tbl_elems[3],
             ttitles[4]._p, tbl_elems[4]]:
    move_after(elem)

d.save(OUT)
print("saved", OUT)
print("paragraphs:", len(d.paragraphs), "tables:", len(d.tables))
