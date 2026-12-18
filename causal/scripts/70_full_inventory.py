# -*- coding: utf-8 -*-
import os

from docx import Document

NEWCHAT = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6"
SRC = os.path.join(NEWCHAT, "HCC_SCI_Manuscript_Meta_Revised_20261216.docx")
OUT = os.path.join(NEWCHAT, "hcc-ecology-reproducible", "causal", "results",
                   "manuscript_inventory.txt")

d = Document(SRC)
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
lines = []
for i, p in enumerate(d.paragraphs):
    img = ' [IMG]' if p._p.findall('.//{%s}blip' % A) else ''
    t = p.text
    lines.append(f"{i:3d} | {p.style.name:12s}{img} | {t}")
lines.append("")
lines.append("=== TABLES: %d ===" % len(d.tables))
for ti, t in enumerate(d.tables):
    lines.append(f"TBL{ti}: {len(t.rows)} rows x {len(t.columns)} cols | "
                 "hdr=" + " / ".join(c.text for c in t.rows[0].cells))
with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("wrote", OUT, "paras", len(d.paragraphs), "tables", len(d.tables))
