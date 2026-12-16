# -*- coding: utf-8 -*-
"""Dump the current manuscript skeleton: index, style, text prefix, tables/images."""
import os

from docx import Document

HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)
P = os.path.join(os.path.dirname(os.path.dirname(CAUSAL)),
                 "HCC_SCI_Manuscript_StageA_20261216.docx")

doc = Document(P)
print("paragraphs:", len(doc.paragraphs), "| tables:", len(doc.tables))
# iterate body elements in order to see where tables sit
from docx.oxml.ns import qn

body = doc.element.body
pi = 0
ti = 0
seq = 0
for child in body.iterchildren():
    tag = child.tag.split('}')[1]
    if tag == 'p':
        para = doc.paragraphs[pi]
        txt = para.text.strip()
        style = para.style.name if para.style else ''
        has_img = bool(para._p.findall('.//' + qn('w:drawing')))
        mark = '[IMG]' if has_img else ''
        if txt or has_img:
            print(f"{pi:3d} P {style:22s} {mark} {txt[:88]}")
        pi += 1
    elif tag == 'tbl':
        t = doc.tables[ti]
        hdr = ' | '.join(c.text.strip() for c in t.rows[0].cells)[:88]
        print(f"      TBL#{ti} rows={len(t.rows)} cols={len(t.columns)} hdr: {hdr}")
        ti += 1
    seq += 1
