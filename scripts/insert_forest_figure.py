# -*- coding: utf-8 -*-
"""Insert the endpoint forest plot as Figure 8 with caption and legend."""
from docx import Document
from docx.shared import Inches
from docx.text.paragraph import Paragraph
from docx.oxml import OxmlElement

PATH = r"C:\Users\26476\Desktop\HCC_SCI_Manuscript_Revised_20261213.docx"
PNG = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\hcc-ecology-reproducible\results\figures\endpoint_forest.png"
doc = Document(PATH)

def para_after(paragraph, text=None, style=None):
    new_el = OxmlElement("w:p")
    paragraph._p.addnext(new_el)
    np = Paragraph(new_el, paragraph._parent)
    if style:
        np.style = style
    if text:
        np.add_run(text)
    return np

CAP = ("Figure 8. Endpoint-stratified forest plot of the bulk clinical associations.")

LEGEND = ("Figure 8. Endpoint-stratified forest plot of the bulk clinical associations. "
"(A) TCGA PFI multivariable hazard ratios and (B) CLCA recurrence odds ratios per one "
"standard deviation of each program score, with 95% confidence intervals. Filled "
"markers indicate P<0.05; open markers are non-significant. TCGA overall survival "
"showed no significant between-class difference and no program was independently "
"associated with CLCA MVI after adjustment, so these null endpoints are stated rather "
"than plotted as point estimates. The composite EcoScore is retained only as a "
"negative control (Figure 3), and AUCs are exploratory discrimination without "
"calibration or clinical-utility analysis.")

# 1) insert caption + image after the CLCA endpoint Results paragraph
p77 = None
for p in doc.paragraphs:
    if p.text.startswith("In CLCA, the pattern differed by endpoint"):
        p77 = p
        break
if p77 is None:
    raise RuntimeError("CLCA endpoint paragraph not found")

cap = para_after(p77, CAP, style="Normal")
img = para_after(cap, style="Normal")
img.add_run().add_picture(PNG, width=Inches(6.3))

# 2) add legend after the Figure 7 legend in the Figure legends section
fig7 = None
for p in doc.paragraphs:
    if p.text.startswith("Figure 7. Multi-region spatial validation"):
        fig7 = p
        break
if fig7 is None:
    raise RuntimeError("Figure 7 legend not found")
para_after(fig7, LEGEND, style="Normal")

doc.save(PATH)
print("inserted Figure 8 image and legend")
