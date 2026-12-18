# -*- coding: utf-8 -*-
# Export every paragraph (index, style, text) and every table to a plain-text
# working file for the rewrite. Read-only against the source manuscript.
import sys
from docx import Document

SRC = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\HCC_SCI_Manuscript_Meta_Revised_20261216.docx"
OUT = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\hcc-ecology-reproducible\causal\results\fulltext_export.txt"

doc = Document(SRC)
lines = []
for i, p in enumerate(doc.paragraphs):
    style = p.style.name if p.style is not None else "?"
    txt = p.text.replace("\n", " ")
    lines.append(f"[{i}] <{style}> {txt}")

lines.append("\n\n========== TABLES ==========")
for ti, tbl in enumerate(doc.tables):
    lines.append(f"\n--- TABLE {ti} ({len(tbl.rows)}x{len(tbl.columns)}) ---")
    for r in tbl.rows:
        cells = [c.text.strip().replace("\n", " ") for c in r.cells]
        lines.append(" | ".join(cells))

with open(OUT, "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines))
print("paragraphs:", len(doc.paragraphs), "tables:", len(doc.tables))
print("written:", OUT)
