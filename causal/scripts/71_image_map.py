# -*- coding: utf-8 -*-
import os

from docx import Document
from docx.oxml.ns import qn

P = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\HCC_SCI_Manuscript_Meta_Revised_20261216.docx"
d = Document(P)
# rId -> media filename
rels = d.part.rels
rid2name = {}
for rid, rel in rels.items():
    if "image" in rel.reltype:
        rid2name[rid] = os.path.basename(rel.target_ref)

order = 0
for i, p in enumerate(d.paragraphs):
    blips = p._p.findall(".//" + qn("a:blip"))
    for b in blips:
        embed = b.get(qn("r:embed"))
        order += 1
        # find nearby caption text (look ahead/behind)
        near = ""
        for j in range(max(0, i - 1), min(len(d.paragraphs), i + 2)):
            if d.paragraphs[j].text.strip():
                near = d.paragraphs[j].text.strip()[:70]
        print(f"{order:2d} para={i:3d} {rid2name.get(embed):14s} | {near}")
