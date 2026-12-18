# -*- coding: utf-8 -*-
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUT = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\HCC_JoC_Cover_Letter_20261218.docx"

doc = Document()
st = doc.styles["Normal"]
st.font.name = "Times New Roman"
st.font.size = Pt(12)

def para(text="", align=None, bold=False, space_after=10):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    return p

para("December 18, 2026")
para("The Editor-in-Chief", space_after=0)
para("Journal of Cancer", space_after=0)
para("Ivyspring International Publisher", space_after=14)

para("Re: Submission of an original research article for consideration in the Journal of Cancer", bold=True)

para("Dear Editor,")

para("We are pleased to submit our original research article entitled \u201cA Primary Lipid-Mediated "
     "Immune-Exclusion Axis and a Heterogeneous LCN2/SPP1/CAF Stromal State in Hepatocellular "
     "Carcinoma\u201d for consideration as a research paper in the Journal of Cancer.")

para("Hepatocellular carcinoma (HCC) remains a leading cause of cancer death, and immune exclusion is a "
     "major barrier to effective immunotherapy. Most current studies describe immune barriers as a single "
     "cold-tumor state or as single-marker events. We instead asked whether these barriers are organized as "
     "distinct, spatially organized ecological states.")

para("Using an integrated, fully reproducible computational framework, we combined bulk transcriptomics "
     "(TCGA-LIHC and the Chinese Liver Cancer Atlas), spatial transcriptomics (paired Visium sections and a "
     "17-region multi-region cohort), single-cell data, multi-cohort time-to-event validation, Mendelian "
     "randomization and external CRISPR dependency data. The results separate a primary lipid-mediated "
     "immune-exclusion axis from a secondary, heterogeneous LCN2/SPP1/CAF stromal state, and show that the "
     "two axes track different clinical endpoints. We report the negative causal and incremental-prediction "
     "results transparently and position the work as hypothesis-generating.")

para("We believe this study fits the scope of the Journal of Cancer because it addresses cancer biology, "
     "tumor immunology and bioinformatics, and offers a transferable framework for studying compartmentalized "
     "immune barriers across solid tumors. All analysis code is archived with a Zenodo DOI to support "
     "replication.")

para("This manuscript is original, has not been published previously and is not under consideration "
     "elsewhere. All authors meet the four ICMJE authorship criteria, have read and approved the final "
     "manuscript and agree to be accountable for the work. The authors declare no competing interests. The "
     "study used de-identified public datasets and required no new ethics approval or patient consent; the "
     "relevant ethics statement is included in the manuscript.")

para("As requested, we suggest five potential reviewers with relevant expertise and no conflict of interest. "
     "Their details are listed below; the final choice rests with the editors.", space_after=6)

reviewers = [
    ("Jian-Hua Luo, MD, PhD", "Professor of Pathology, University of Pittsburgh School of Medicine, Pittsburgh, PA, USA",
     "luoj@upmc.edu", "HCC spatial transcriptomics and molecular carcinogenesis"),
    ("Jinze Li, PhD", "Associate Professor, Suzhou Institute of Biomedical Engineering and Technology, Chinese Academy of Sciences, Suzhou, China",
     "lijz@sibet.ac.cn", "HCC CAF niches; spatial and single-cell genomics"),
    ("Sulai Liu, MD", "Professor, Hunan Provincial People's Hospital (First Affiliated Hospital of Hunan Normal University), Changsha, China",
     "liusulai@hunnu.edu.cn", "HCC boundary niche, hypoxia and tumor immunity"),
    ("Lunxiu Qin, MD, PhD", "Professor, Fudan University, Shanghai, China",
     "qinlx@fudan.edu.cn", "HCC metastasis and tumor microenvironment"),
    ("Liye Zhang, PhD", "ShanghaiTech University, Shanghai, China",
     "zhangly@shanghaitech.edu.cn", "HCC multi-omics and metastatic evolution"),
]
for i, (name, aff, email, field) in enumerate(reviewers, 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.add_run("%d. %s" % (i, name)).bold = True
    para("   %s" % aff, space_after=0)
    para("   Email: %s" % email, space_after=0)
    para("   Expertise: %s" % field, space_after=8)

para("Thank you for your time and consideration. We look forward to your response.")
para("Sincerely,", space_after=18)

para("Zhezhe Zhang", bold=True, space_after=0)
para("Department of Orthopedics and Spine Surgery, The First Affiliated Hospital of Anhui Medical University, "
     "Hefei, Anhui 230022, China", space_after=0)
para("Email: 18705603681@163.com", space_after=0)
para("ORCID: 0009-0008-0663-0771", space_after=0)

doc.save(OUT)
print("SAVED:", OUT)
