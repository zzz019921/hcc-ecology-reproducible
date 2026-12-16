# -*- coding: utf-8 -*-
"""View the Upgraded-only section around the post-review figure."""
from docx import Document

path = r"C:\Users\26476\Desktop\HCC_SCI_Manuscript_Upgraded.docx"
d = Document(path)
for i in range(224, min(240, len(d.paragraphs))):
    p = d.paragraphs[i]
    style = p.style.name if p.style else ""
    has_img = "IMG" if p._p.findall(".//{http://schemas.openxmlformats.org/drawingml/2006/main}blip") else ""
    print(f"[{i}] {style} {has_img}: {p.text.strip()[:120]}")
