# -*- coding: utf-8 -*-
"""Split the standalone Online Resources file into three separate files:
 (1) Title page, (2) all SI figures, (3) all SI tables.
Each SI file carries the required header block. Images rebuilt from embedded blobs;
tables copied cell-by-cell. No data or numbers are changed.
"""
import io
from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn
from PIL import Image as PILImage

SRC = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\HCC_MedicalOncology_Online_Resources_20261218.docx"
BASE = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6"
OUT_TITLE = BASE + r"\HCC_MedicalOncology_Title_Page_20261218.docx"
OUT_FIG = BASE + r"\HCC_MedicalOncology_SI_Figures_20261218.docx"
OUT_TBL = BASE + r"\HCC_MedicalOncology_SI_Tables_20261218.docx"
TITLE = ("A Primary Lipid-Mediated Immune-Exclusion Axis and a Heterogeneous "
         "LCN2/SPP1/CAF Stromal State in Hepatocellular Carcinoma")

src = Document(SRC)

def new_doc():
    d = Document()
    d.styles["Normal"].font.name = "Times New Roman"
    d.styles["Normal"].font.size = Pt(11)
    return d

doc_title, doc_fig, doc_tbl = new_doc(), new_doc(), new_doc()

def add_plain(d, text, bold=False):
    p = d.add_paragraph()
    r = p.add_run(text); r.bold = bold
    return p

def header_block(d, kind):
    add_plain(d, kind, bold=True)
    d.add_paragraph("Article: " + TITLE)
    d.add_paragraph("Journal: Medical Oncology (Springer)")
    d.add_paragraph("Authors: Zhezhe Zhang; Songsen Gao")
    d.add_paragraph("Corresponding author: Songsen Gao, Department of Orthopedics and Spine "
                    "Surgery, The First Affiliated Hospital of Anhui Medical University, Hefei, "
                    "Anhui 230022, China. E-mail: [institutional e-mail to be provided]")

def has_img(p):
    return bool(p._p.findall(".//" + qn("a:blip")))

def img_blob(p):
    blip = p._p.find(".//" + qn("a:blip"))
    rid = blip.get(qn("r:embed"))
    return src.part.related_parts[rid].blob

def add_image(d, blob):
    w = PILImage.open(io.BytesIO(blob)).width / 96.0
    if w > 6.3:
        w = 6.3
    d.add_picture(io.BytesIO(blob), width=Inches(w))

def copy_table(src_tbl, d):
    t = d.add_table(rows=len(src_tbl.rows), cols=len(src_tbl.columns))
    try:
        t.style = "Table Grid"
    except Exception:
        pass
    for i, row in enumerate(src_tbl.rows):
        for j, cell in enumerate(row.cells):
            if j < len(t.columns):
                t.cell(i, j).text = cell.text
    return t

src_tbl_map = {t._tbl: t for t in src.tables}

# header blocks for the two SI files
header_block(doc_fig, "Supplementary Figures (Online Resources)")
header_block(doc_tbl, "Supplementary Tables (Online Resources)")

region = "header"
for child in src.element.body.iterchildren():
    if child.tag == qn("w:p"):
        p = next(x for x in src.paragraphs if x._p is child)
        txt = p.text.strip()
        if txt.startswith("Part I"):
            region = "part1"
            doc_fig.add_heading("Part I. Main-text items relocated to Online Resources", level=1)
            doc_tbl.add_heading("Part I. Main-text items relocated to Online Resources", level=1)
            continue
        if txt.startswith("Part II"):
            region = "part2"
            doc_tbl.add_heading("Part II. Supplementary tables (S1-S9)", level=1)
            continue
        if txt.startswith("Part III"):
            region = "part3"
            doc_fig.add_heading("Part III. Supplementary figures", level=1)
            continue

        if region == "header":
            # preserve original title-page block verbatim
            if txt:
                add_plain(doc_title, txt, bold=(txt.startswith("Online Resources")))
        elif region == "part1":
            if has_img(p):
                add_image(doc_fig, img_blob(p))
            elif txt.startswith(("Online Resource 1.", "Online Resource 2.")):
                doc_fig.add_paragraph(txt)
            elif txt.startswith(("Online Resource 3.", "Online Resource 4.",
                                "Online Resource 5.")):
                doc_tbl.add_paragraph(txt)
            elif p.style.name == "Heading 2":
                continue
            elif txt:
                doc_tbl.add_paragraph(txt)
        elif region == "part2":
            if p.style.name == "Heading 3":
                doc_tbl.add_heading(txt, level=3)
            elif txt:
                doc_tbl.add_paragraph(txt)
        elif region == "part3":
            if has_img(p):
                add_image(doc_fig, img_blob(p))
            elif txt:
                doc_fig.add_paragraph(txt)
    elif child.tag == qn("w:tbl"):
        copy_table(src_tbl_map[child], doc_tbl)

doc_title.save(OUT_TITLE)
doc_fig.save(OUT_FIG)
doc_tbl.save(OUT_TBL)
print("saved 3 files")
print("title paragraphs:", len(doc_title.paragraphs))
print("fig: images", len(doc_fig.inline_shapes), "paragraphs", len(doc_fig.paragraphs))
print("tbl: tables", len(doc_tbl.tables), "paragraphs", len(doc_tbl.paragraphs))
