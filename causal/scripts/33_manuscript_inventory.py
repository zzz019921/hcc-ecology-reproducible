# -*- coding: utf-8 -*-
"""Inventory heading structure and size of the two candidate manuscripts."""
import os
from docx import Document

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
MAIN = os.path.dirname(REPO)
DOCS = {
    "Final": os.path.join(MAIN, "HCC_SCI_Manuscript_Final_20261215.docx"),
    "Upgraded": r"C:\Users\26476\Desktop\HCC_SCI_Manuscript_Upgraded.docx",
}

for label, path in DOCS.items():
    if not os.path.exists(path):
        print(label, "MISSING", path)
        continue
    d = Document(path)
    n_img = len(d.inline_shapes)
    n_tbl = len(d.tables)
    print(f"\n######## {label} | paragraphs={len(d.paragraphs)} | "
          f"inline_images={n_img} | tables={n_tbl}")
    for i, p in enumerate(d.paragraphs):
        style = p.style.name if p.style else ""
        txt = p.text.strip()
        if style.startswith("Heading") and txt:
            print(f"  [{i}] {style}: {txt[:90]}")
