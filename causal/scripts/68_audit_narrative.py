# -*- coding: utf-8 -*-
from docx import Document

P = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\HCC_SCI_Manuscript_Meta_20261216.docx"
d = Document(P)
paras = d.paragraphs

print("=== TITLE / first 12 ===")
for i in range(0, 12):
    print(i, "|", paras[i].style.name, "|", paras[i].text[:150])

print("\n=== ABSTRACT block (until first Heading 1) ===")
for i, p in enumerate(paras[:40]):
    if p.text.strip():
        print(i, "|", p.style.name, "|", p.text[:200])

print("\n=== paragraphs mentioning meta / meta-analysis / pooled ===")
for i, p in enumerate(paras):
    t = p.text.lower()
    if "meta-analysis" in t or "meta analysis" in t or "pooled" in t or "pooling" in t:
        print(i, "|", p.style.name, "|", p.text[:200])

print("\n=== prediction / stratif / risk / forecast claims ===")
for i, p in enumerate(paras):
    t = p.text.lower()
    if any(k in t for k in ["predict", "stratif", "prognostic model", "forecast",
                            "patient classification", "clinical utility"]):
        print(i, "|", p.style.name, "|", p.text[:180])

print("\n=== etiology / HBV / HCV / platform / heterogeneity ===")
for i, p in enumerate(paras):
    t = p.text.lower()
    if any(k in t for k in ["etiolog", "hbv", "hcv", "platform", "heterogeneity"]):
        print(i, "|", p.style.name, "|", p.text[:180])
