# -*- coding: utf-8 -*-
"""Build a standalone Medical Oncology Online Resources (SI) docx by merging:
 (I) main-text items relocated to Online Resources (from main manuscript)
 (II) supplementary tables S1-S9 with real data (from supplementary-tables file)
 (III) supplementary figures (from main manuscript)
Images are rebuilt from embedded image blobs; tables are copied cell-by-cell.
"""
import io
from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
from PIL import Image as PILImage

MAN = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\HCC_MedicalOncology_Manuscript_20261218.docx"
SUP = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\HCC_SCI_Supplementary_Tables_20261218.docx"
OUT = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\HCC_MedicalOncology_Online_Resources_20261218.docx"
TITLE = ("A Primary Lipid-Mediated Immune-Exclusion Axis and a Heterogeneous "
         "LCN2/SPP1/CAF Stromal State in Hepatocellular Carcinoma")

man = Document(MAN)
sup = Document(SUP)
out = Document()
out.styles["Normal"].font.name = "Times New Roman"
out.styles["Normal"].font.size = Pt(11)

def para_text(p):
    return p.text.strip()

def has_img(p):
    return bool(p._p.findall(".//" + qn("a:blip")))

def img_blob(doc, p):
    blip = p._p.find(".//" + qn("a:blip"))
    rid = blip.get(qn("r:embed"))
    return doc.part.related_parts[rid].blob

def add_image(doc, blob):
    w = PILImage.open(io.BytesIO(blob)).width / 96.0
    if w > 6.3:
        w = 6.3
    doc.add_picture(io.BytesIO(blob), width=Inches(w))

def copy_table(src, dst):
    t = dst.add_table(rows=len(src.rows), cols=len(src.columns))
    try:
        t.style = "Table Grid"
    except Exception:
        pass
    for i, row in enumerate(src.rows):
        for j, cell in enumerate(row.cells):
            if j < len(t.columns):
                t.cell(i, j).text = cell.text
    return t

def find_p(doc, text):
    return next(p for p in doc.paragraphs if p.text.strip() == text)

# ---- header block required in every SI file ----
h = out.add_paragraph(); r = h.add_run("Online Resources (Supplementary Information)"); r.bold = True
out.add_paragraph("Article: " + TITLE)
out.add_paragraph("Journal: Medical Oncology (Springer)")
out.add_paragraph("Authors: Zhezhe Zhang; Songsen Gao")
out.add_paragraph("Corresponding author: Songsen Gao, Department of Orthopedics and Spine "
                  "Surgery, The First Affiliated Hospital of Anhui Medical University, Hefei, "
                  "Anhui 230022, China. E-mail: [institutional e-mail to be provided]")

man_tbl_map = {t._tbl: t for t in man.tables}

def walk_man_range(start_text, end_text, heading):
    out.add_heading(heading, level=1)
    start_el = find_p(man, start_text)._p
    end_el = find_p(man, end_text)._p
    el = start_el
    while el is not None and el is not end_el:
        if el.tag == qn("w:p"):
            p = next(x for x in man.paragraphs if x._p is el)
            if has_img(p):
                add_image(out, img_blob(man, p))
            else:
                txt = para_text(p)
                if txt:
                    if p.style.name == "Heading 2":
                        out.add_heading(txt, level=2)
                    else:
                        out.add_paragraph(txt)
        elif el.tag == qn("w:tbl"):
            copy_table(man_tbl_map[el], out)
        el = el.getnext()

# Part I
walk_man_range("Main-text items relocated to Online Resources",
               "Supplementary table index",
               "Part I. Main-text items relocated to Online Resources")

# Part II: real supplementary tables
out.add_heading("Part II. Supplementary tables (S1-S9)", level=1)
sup_tbl_map = {t._tbl: t for t in sup.tables}
skip = 0
for child in sup.element.body.iterchildren():
    if child.tag == qn("w:p"):
        p = next(x for x in sup.paragraphs if x._p is child)
        txt = para_text(p)
        if not txt:
            continue
        if txt == "Supplementary Tables" or txt.startswith("A primary lipid-mediated"):
            continue
        if txt.startswith("Table S"):
            out.add_heading(txt, level=3)
        else:
            out.add_paragraph(txt)
    elif child.tag == qn("w:tbl"):
        copy_table(sup_tbl_map[child], out)

# Part III
walk_man_range("Supplementary figures", "Data availability",
               "Part III. Supplementary figures")

out.save(OUT)
print("saved", OUT)
print("paragraphs:", len(out.paragraphs), "tables:", len(out.tables),
      "images:", len(out.inline_shapes))
