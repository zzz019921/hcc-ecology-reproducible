# -*- coding: utf-8 -*-
"""Build Medical Oncology (Springer) cover letter, signed by corresponding author Gao."""
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUT = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\HCC_MedicalOncology_Cover_Letter_20261218.docx"
TITLE = ("A Primary Lipid-Mediated Immune-Exclusion Axis and a Heterogeneous "
         "LCN2/SPP1/CAF Stromal State in Hepatocellular Carcinoma")

d = Document()
normal = d.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(11)

def add(text, bold=False, space_after=8):
    p = d.add_paragraph()
    r = p.add_run(text)
    r.bold = bold
    p.paragraph_format.space_after = Pt(space_after)
    return p

add("December 18, 2026", space_after=14)
add("The Editor-in-Chief")
add("Medical Oncology")
add("Springer", space_after=14)
add("Re: Submission of an original research article for consideration in Medical Oncology",
    bold=True, space_after=12)
add("Dear Editor,")

add("We are pleased to submit our original research article entitled \u201c" + TITLE +
    "\u201d for consideration as an Original Article in Medical Oncology.")

add("Hepatocellular carcinoma (HCC) remains a leading cause of cancer death, and immune "
    "exclusion is a major barrier to effective immunotherapy. Most current studies describe "
    "immune barriers as a single cold-tumor state or as single-marker events. We instead asked "
    "whether these barriers are organized as distinct, spatially organized ecological states.")

add("Using an integrated, fully reproducible computational framework, we combined bulk "
    "transcriptomics (TCGA-LIHC and the Chinese Liver Cancer Atlas), spatial transcriptomics "
    "(paired Visium sections and a 17-region multi-region cohort), single-cell data, "
    "multi-cohort time-to-event validation, Mendelian randomization and external CRISPR "
    "dependency data. The results separate a primary lipid-mediated immune-exclusion axis from "
    "a secondary, heterogeneous LCN2/SPP1/CAF stromal state, and show that the two axes track "
    "different clinical endpoints. We report the negative causal and incremental-prediction "
    "results transparently and position the work as hypothesis-generating. The main text "
    "contains five figures and one table, within the journal limit of six; all additional "
    "figures and tables are provided as separately numbered Online Resources.")

add("We believe this study fits the scope of Medical Oncology because it addresses tumor "
    "biology, the tumor immune microenvironment and clinically relevant prognostic "
    "associations, and offers a transferable framework for studying compartmentalized immune "
    "barriers in solid tumors. All analysis code is archived in a public GitHub repository and "
    "with a Zenodo DOI to support replication.")

add("This manuscript is original, has not been published previously and is not under "
    "consideration elsewhere. All authors meet the four ICMJE authorship criteria, have read "
    "and approved the final manuscript and agree to be accountable for the work. The authors "
    "declare no competing interests. The study used de-identified public datasets and required "
    "no new ethics approval or patient consent; the relevant statements are included in the "
    "manuscript.")

add("As suggested, we propose five potential reviewers with relevant expertise and no "
    "conflict of interest, using institutional e-mail addresses and a mix of countries and "
    "affiliations. The final choice rests with the editors.")

reviewers = [
    ("Jian-Hua Luo, MD, PhD",
     "Professor of Pathology, University of Pittsburgh School of Medicine, Pittsburgh, PA, USA",
     "luoj@upmc.edu", "HCC spatial transcriptomics and molecular carcinogenesis"),
    ("Jinze Li, PhD",
     "Associate Professor, Suzhou Institute of Biomedical Engineering and Technology, "
     "Chinese Academy of Sciences, Suzhou, China",
     "lijz@sibet.ac.cn", "HCC CAF niches; spatial and single-cell genomics"),
    ("Sulai Liu, MD",
     "Professor, Hunan Provincial People's Hospital (First Affiliated Hospital of Hunan Normal "
     "University), Changsha, China",
     "liusulai@hunnu.edu.cn", "HCC boundary niche, hypoxia and tumor immunity"),
    ("Lunxiu Qin, MD, PhD",
     "Professor, Fudan University, Shanghai, China",
     "qinlx@fudan.edu.cn", "HCC metastasis and tumor microenvironment"),
    ("Liye Zhang, PhD",
     "ShanghaiTech University, Shanghai, China",
     "zhangly@shanghaitech.edu.cn", "HCC multi-omics and metastatic evolution"),
]
for n, (name, aff, email, exp) in enumerate(reviewers, start=1):
    add("%d. %s" % (n, name), space_after=2)
    add("   " + aff, space_after=2)
    add("   Email: " + email, space_after=2)
    add("   Expertise: " + exp, space_after=8)

add("Thank you for your time and consideration. We look forward to your response.")
add("Sincerely,", space_after=14)
add("Songsen Gao", bold=True, space_after=2)
add("Corresponding author", space_after=2)
add("Department of Orthopedics and Spine Surgery, The First Affiliated Hospital of Anhui "
    "Medical University, Hefei, Anhui 230022, China", space_after=2)
add("Email: [corresponding author institutional e-mail to be provided]", space_after=2)
add("ORCID: [corresponding author ORCID to be provided]", space_after=2)

d.save(OUT)
print("saved", OUT)
