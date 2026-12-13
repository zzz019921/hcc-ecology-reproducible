# -*- coding: utf-8 -*-
"""Add the time-to-recurrence / competing-risk limitation."""
from docx import Document

PATH = r"C:\Users\26476\Desktop\HCC_SCI_Manuscript_Revised_20261213.docx"
doc = Document(PATH)

SEVENTH = ("Seventh, the available data do not include an independent time-to-recurrence "
"endpoint. CLCA recurrence is available only as a binary status at last follow-up, so "
"cause-specific Cox and Fine-Gray competing-risk models cannot be fitted without the "
"underlying recurrence timing and competing-event fields held in the controlled "
"dataset. Accordingly, this study cannot establish or validate a recurrence "
"prediction model; the reported hazard and odds ratios are modest, endpoint-specific "
"ecological associations rather than clinical risk estimates. A dedicated "
"time-to-event cohort with harmonized recurrence timing and competing events is "
"required before any clinical prediction model could be claimed.")

anchor = None
for p in doc.paragraphs:
    if p.style.name == "Heading 1" and p.text.strip() == "Prespecified validation roadmap":
        anchor = p
        break
if anchor is None:
    raise RuntimeError("anchor heading not found")

newp = anchor.insert_paragraph_before(SEVENTH, style="Normal")
doc.save(PATH)
print("inserted limitation before:", anchor.text.strip())
