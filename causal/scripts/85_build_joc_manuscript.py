# -*- coding: utf-8 -*-
from docx import Document

SRC = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\HCC_SCI_Manuscript_Final_20261218.docx"
OUT = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6\HCC_JoC_Manuscript_20261218.docx"

d = Document(SRC)

# Grab stable paragraph object references before any insertion
title = d.paragraphs[0]
authors = d.paragraphs[2]
intro_h = d.paragraphs[11]          # "Introduction" Heading 1
bulk_h = d.paragraphs[19]           # "Bulk transcriptomic cohorts" Heading 2
contrib = d.paragraphs[148]         # Author contributions
ack = d.paragraphs[154]             # Acknowledgements

# 1. Title -> Title Case (each word capitalized per JoC); run stays bold
title.runs[0].text = ("A Primary Lipid-Mediated Immune-Exclusion Axis And A Heterogeneous "
                      "LCN2/SPP1/CAF Stromal State In Hepatocellular Carcinoma")

# 2. Author order: Zhang first (corresponding), Gao second
authors.runs[0].text = "Authors: Zhezhe Zhang^1,*, Songsen Gao^1"

# 3. Abbreviations section before Introduction
intro_h.insert_paragraph_before("Abbreviations", style="Heading 1")
abbr_text = ("HCC: hepatocellular carcinoma; TCGA-LIHC: The Cancer Genome Atlas Liver Hepatocellular "
              "Carcinoma; CLCA: Chinese Liver Cancer Atlas; TME: tumor microenvironment; PFI: "
              "progression-free interval; OS: overall survival; RFS: recurrence-free survival; MVI: "
              "microvascular invasion; HR: hazard ratio; OR: odds ratio; CI: confidence interval; FDR: "
              "false discovery rate; GO: Gene Ontology; KEGG: Kyoto Encyclopedia of Genes and Genomes; "
              "WGCNA: weighted gene co-expression network analysis; PPI: protein-protein interaction; "
              "scRNA: single-cell RNA sequencing; CAF: cancer-associated fibroblast; TAM: tumor-associated "
              "macrophage; TLS: tertiary lymphoid structure; ECM: extracellular matrix; MR: Mendelian "
              "randomization; AUC: area under the curve; NRI: net reclassification index; IDI: integrated "
              "discrimination improvement; APC: article processing charge.")
intro_h.insert_paragraph_before(abbr_text, style="Normal")

# 4. AI-use disclosure in Methods (after study-design text, before Bulk heading)
ai_text = ("Use of artificial intelligence. During manuscript preparation, the authors used a generative AI "
           "assistant (Doubao) to support language editing and code debugging. The tool was not used to "
           "generate, fabricate or select any scientific data or results. All AI-assisted text and code were "
           "independently reviewed and verified by the authors, who take full responsibility for the accuracy "
           "and integrity of the work.")
bulk_h.insert_paragraph_before(ai_text, style="Normal")

# 5. Author contributions (Zhang first)
contrib.runs[0].text = ("Zhezhe Zhang conceived and designed the study, performed the bioinformatic and "
                        "statistical analyses, interpreted the results and drafted the manuscript. Songsen Gao "
                        "curated and preprocessed the datasets, contributed to the bioinformatic analyses and "
                        "critically revised the manuscript. Both authors meet the four ICMJE authorship "
                        "criteria, approved the final version and agree to be accountable for all aspects of "
                        "the work.")

# 6. Acknowledgements with AI disclosure
ack.runs[0].text = ("The authors thank the public data platforms and consortia that made this work possible, "
                    "including TCGA/GDC, the Chinese Liver Cancer Atlas (GSA), the Gene Expression Omnibus and "
                    "the supporting single-cell and spatial transcriptomics studies. A generative AI assistant "
                    "was used for language editing and code debugging; all AI-assisted content was verified by "
                    "the authors, who retain full responsibility. Any additional acknowledgements will be added "
                    "before publication.")

d.save(OUT)
print("SAVED:", OUT)
print("paragraphs:", len(d.paragraphs), "tables:", len(d.tables))
