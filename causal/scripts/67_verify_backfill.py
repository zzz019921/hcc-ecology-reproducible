# -*- coding: utf-8 -*-
from docx import Document

p = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\HCC_SCI_Manuscript_Meta_20261216.docx"
d = Document(p)

print("=== Heading 2 structure ===")
for i, para in enumerate(d.paragraphs):
    if para.style.name == "Heading 2":
        print(i, "|", para.text[:80])

# count images
import zipfile
with zipfile.ZipFile(p) as z:
    imgs = [n for n in z.namelist() if n.startswith("word/media/")]
print("\nmedia files:", len(imgs))

print("\n=== last three tables (S7-S9) ===")
for t in d.tables[-3:]:
    hdr = [c.text for c in t.rows[0].cells]
    print("HDR:", hdr)
    print("rows:", len(t.rows) - 1, "| first data:",
          [c.text for c in t.rows[1].cells])
    print()

print("=== Abstract Results/Conclusions ===")
for para in d.paragraphs:
    if para.text.startswith(("Results:", "Conclusions:")):
        print(para.text[:240], "\n")
