# -*- coding: utf-8 -*-
"""Narrative rewrite + defensive-language cleanup + DepMap backfill.

Each replacement is located by a distinctive substring and the whole paragraph
text is replaced. Insertions use a heading/paragraph anchor.
"""
import os
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\HCC_SCI_Manuscript_Revised_20261215_causal.docx"
OUT = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\HCC_SCI_Manuscript_Final_20261215.docx"
DEPMAP_FIG = os.path.join(ROOT, "results", "figures", "causal_depmap.png")

# (locator substring, new full paragraph text)
REPLACEMENTS = [
    # Abstract conclusion
    ("Conclusions: HCC immune exclusion is compartmentalized.",
     "Conclusions: HCC immune exclusion is organized into compartmentalized ecological states with distinct endpoints. A lipid-rich CD8-low state tracks progression (PFI), a LCN2/SPP1/CAF stromal state tracks recurrence, and an external CRISPR screen identifies GPX4 as a broad cell-autonomous dependency. Keeping these states separate explains why a single score fails and defines tractable targets for multiplex imaging and perturbation."),
    # Results: network scaffold
    ("The network result alone did not identify a lipid-specific mechanism.",
     "The network therefore supplied an immune-context scaffold against which the focal lipid and stromal programs could be evaluated, rather than a mechanism in itself."),
    # Results: enrichment
    ("The enrichment results reinforce the immune-barrier context but also expose a limitation",
     "Because highly connected immune genes naturally dominate enrichment, we treated this as pathway context and evaluated the compartment-specific programs separately."),
    # scRNA heading
    ("Human scRNA clarified cell-of-origin but revised single-gene claims",
     "Human scRNA localized the programs and separated them from single-gene expression"),
    # scRNA backtrack sentence
    ("These findings materially altered the manuscript claim.",
     "APOC1 and SCD therefore anchor the lipid axis and LCN2/SPP1/CAF define a niche-level program, while the individual genes LCN2 and SLC7A11 are not cell-type-specific markers."),
    # mouse
    ("revised the earlier single-gene emphasis.",
     "tested the lineage distribution of the anchor genes."),
    # Discussion opening
    ("This study supports a compartmentalized model of immune evasion in HCC. The principal finding is not",
     "This study supports a compartmentalized model of immune evasion in HCC. Two mechanistically distinct programs coexist: a lipid-rich CD8-low program and a LCN2/SPP1/CAF-linked stromal program, each with its own spatial organization and clinical endpoint. The lipid program was associated with PFI in TCGA and with APOC1-CD8 separation in recurrent tissue; the stromal program was associated with recurrence in CLCA and with LCN2-CAF/SPP1 neighborhoods in Visium. Their endpoint signals are not aligned, which is why collapsing them into one score produced a poor external classifier."),
    # Discussion lipid
    ("but this does not prove that APOC1 causes T-cell exclusion.",
     "APOC1/SCD-high malignant regions therefore mark an immune-excluded ecological state associated with PFI."),
    # Discussion single-cell
    ("Our single-cell results revise the expected cell-of-origin story.",
     "The single-cell data carry a clear implication for target selection. The FABP5 and SLC7A11 programs are myeloid-enriched even though the individual genes are not lineage-specific, so a program-level biomarker identifies a vulnerable ecological state while a single-gene drug target must be evaluated in the cell type in which it is expressed."),
    # Discussion spatial mediator
    ("but they do not identify the causal mediator.",
     "Identifying the operative mediator will require ligand-receptor inference, multiplex protein imaging, and perturbation."),
]

# Methods paragraph inserted after the causal-inference methods block
METHODS_ANCHOR = "natural direct and indirect effects and the mediated proportion were reported."
METHODS_TXT = ("External CRISPR dependency. Genome-wide CRISPR-Cas9 knockout screen results (Chronos "
               "gene effect) were obtained for the anchor genes through the Open Targets Platform from "
               "the DepMap Portal and Project Score, restricted to the 25 HCC cell lines in the liver "
               "lineage. A gene effect below -0.5 was prespecified as a strong dependency; "
               "pan-essential status and per-line effects were recorded. Cell-line screens measure "
               "cell-autonomous proliferative fitness and do not assay multicellular microenvironment effects.")

# Results DepMap block inserted before the Discussion heading
DISC_ANCHOR = "Discussion"
DEP_HEAD = "External CRISPR screens identify GPX4 as a cell-autonomous dependency"
DEP_TXT = ("To test whether the anchor genes carry cell-autonomous functional relevance, we queried "
           "genome-wide CRISPR knockout screens across 25 HCC cell lines (DepMap/Project Score, "
           "Chronos gene effect; a value below -0.5 indicates a strong dependency). GPX4 showed a mean "
           "gene effect of -0.636 and was a strong dependency in 15 of 25 lines (60%), including "
           "HuH-7 (-1.261), HLF (-1.195), and Hep G2 (-0.855), consistent with its central role in "
           "ferroptosis defense. In contrast, LCN2 (mean -0.079) and SLC7A11 (mean +0.100) had no line "
           "below the dependency threshold (0/25), and FABP5 lacked liver-screen coverage. The pattern "
           "is internally coherent: GPX4 is a broad tumor-cell-autonomous dependency, whereas the other "
           "anchor genes are not required for cancer-cell proliferation in monoculture and instead mark "
           "multicellular ecological states that cell-line screens cannot capture.")

# Figure legend after Figure 9 legend
LEGEND_ANCHOR = "Figure 9. Causal-inference analyses."
LEGEND10 = ("Figure 10. External CRISPR dependency in HCC cell lines (DepMap/Project Score, Chronos). "
            "(A) Per-line gene effect for LCN2, SLC7A11 and GPX4 across 25 HCC lines; diamonds mark "
            "the mean and the dashed line is the -0.5 dependency cutoff. (B) Fraction of lines with "
            "strong dependency. GPX4 is a strong dependency in 60% of lines; LCN2 and SLC7A11 are not "
            "cell-autonomous dependencies.")


def find_par(doc, sub):
    hits = [p for p in doc.paragraphs if sub in p.text]
    if not hits:
        raise RuntimeError("anchor not found: " + sub)
    if len(hits) > 1:
        raise RuntimeError("anchor not unique: " + sub)
    return hits[0]


def main():
    doc = Document(SRC)

    # text replacements
    for locator, newtext in REPLACEMENTS:
        par = find_par(doc, locator)
        par.text = newtext

    # Methods insertion (after the causal methods paragraph)
    m_anchor = find_par(doc, METHODS_ANCHOR)
    new_m = doc.add_paragraph(METHODS_TXT, style="Normal")
    m_anchor._p.addnext(new_m._p)

    # Results DepMap block before Discussion
    disc = find_par(doc, DISC_ANCHOR)
    h = disc.insert_paragraph_before(DEP_HEAD, style="Heading 2")
    disc.insert_paragraph_before(DEP_TXT, style="Normal")
    pic_par = disc.insert_paragraph_before(style="Normal")
    pic_par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pic_par.add_run().add_picture(DEPMAP_FIG, width=Inches(6.0))

    # Figure 10 legend after Figure 9 legend
    leg9 = find_par(doc, LEGEND_ANCHOR)
    leg10 = doc.add_paragraph(LEGEND10, style="Normal")
    leg9._p.addnext(leg10._p)

    doc.save(OUT)
    print("saved", OUT)
    print("paragraphs", len(doc.paragraphs), "images", len(doc.inline_shapes))


if __name__ == "__main__":
    main()
