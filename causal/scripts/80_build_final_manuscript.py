# -*- coding: utf-8 -*-
# Build the final, submission-ready manuscript. Clean structure, short active
# English, main figures embedded in the text, three-line tables, a concise
# limitations section, and a separate supplementary section. Every numeric value
# is taken from the verified result tables; no value is estimated or invented.
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

PROJ = r"C:\Users\26476\Doubao\chats\2026-12-12\new-chat-6"
MEDIA = os.path.join(PROJ, r"_media_check\unzip\word\media")
FIG = os.path.join(PROJ, r"hcc-ecology-reproducible\causal\results\figures")
META = os.path.join(PROJ, r"hcc-ecology-reproducible\causal\results\meta")
GSEFIG = os.path.join(PROJ, r"hcc-ecology-reproducible\causal\results\gse14520\figures")
OUT = os.path.join(PROJ, "HCC_SCI_Manuscript_Final_20261218.docx")

DARK = RGBColor(0x1F, 0x29, 0x33)
ACCENT = RGBColor(0x1F, 0x4E, 0x79)

doc = Document()

# ---------- page setup ----------
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)
sec.top_margin = sec.bottom_margin = Inches(0.9)
sec.left_margin = sec.right_margin = Inches(0.95)

# ---------- base styles ----------
normal = doc.styles["Normal"]
normal.font.name = "Times New Roman"
normal.font.size = Pt(11)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
pf = normal.paragraph_format
pf.space_after = Pt(7)
pf.line_spacing = 1.12
pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

for lvl, sz in [("Heading 1", 14), ("Heading 2", 12.5), ("Heading 3", 11.5)]:
    st = doc.styles[lvl]
    st.font.name = "Times New Roman"
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    st.font.size = Pt(sz)
    st.font.bold = True
    st.font.color.rgb = DARK
    st.paragraph_format.space_before = Pt(12)
    st.paragraph_format.space_after = Pt(5)
    st.paragraph_format.keep_with_next = True

# ---------- helpers ----------
def h1(t):
    p = doc.add_paragraph(t, style="Heading 1"); return p

def h2(t):
    p = doc.add_paragraph(t, style="Heading 2"); return p

def h3(t):
    p = doc.add_paragraph(t, style="Heading 3"); return p

def body(t):
    p = doc.add_paragraph(t); return p

def bullet(t):
    p = doc.add_paragraph(t, style="List Bullet")
    p.paragraph_format.space_after = Pt(3)
    return p

def figure(path, caption, width=6.3):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8); p.paragraph_format.space_after = Pt(2)
    run = p.add_run(); run.add_picture(path, width=Inches(width))
    c = doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.LEFT
    c.paragraph_format.space_after = Pt(10)
    r = c.add_run(caption); r.font.size = Pt(9.5); r.font.bold = True

def _set_cell_border(cell, **kwargs):
    tc = cell._tc; tcPr = tc.get_or_add_tcPr()
    borders = tcPr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders"); tcPr.append(borders)
    for edge in ("top", "bottom", "left", "right"):
        if edge in kwargs:
            data = kwargs[edge]
            tag = borders.find(qn("w:" + edge))
            if tag is None:
                tag = OxmlElement("w:" + edge); borders.append(tag)
            for k, v in data.items():
                tag.set(qn("w:" + k), v)

def three_line_table(headers, rows, caption, widths=None, fs=9.5):
    cap = doc.add_paragraph(); cap.paragraph_format.space_after = Pt(3)
    rc = cap.add_run(caption); rc.font.bold = True; rc.font.size = Pt(10)
    tbl = doc.add_table(rows=1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = True
    hdr = tbl.rows[0].cells
    none = {"val": "nil"}
    for j, htext in enumerate(headers):
        hdr[j].text = ""
        para = hdr[j].paragraphs[0]; para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = para.add_run(htext); run.font.bold = True; run.font.size = Pt(fs)
    for r in rows:
        cells = tbl.add_row().cells
        for j, val in enumerate(r):
            cells[j].text = ""
            para = cells[j].paragraphs[0]; para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            para.paragraph_format.space_after = Pt(2)
            run = para.add_run(str(val)); run.font.size = Pt(fs)
    # borders: thick top, thin under header, thick bottom; no vertical/inside lines
    n_cols = len(headers); n_rows = len(rows) + 1
    thick = {"val": "single", "sz": "12", "color": "000000"}
    thin = {"val": "single", "sz": "6", "color": "000000"}
    for j in range(n_cols):
        top_cell = tbl.rows[0].cells[j]
        bot_cell = tbl.rows[n_rows - 1].cells[j]
        _set_cell_border(top_cell, top=thick, bottom=thin, left=none, right=none)
        _set_cell_border(bot_cell, bottom=thick, left=none, right=none)
        for i in range(1, n_rows - 1):
            _set_cell_border(tbl.rows[i].cells[j], top=none, bottom=none,
                             left=none, right=none)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)
    return tbl

# ================= TITLE =================
t = doc.add_paragraph(); t.alignment = WD_ALIGN_PARAGRAPH.LEFT
r = t.add_run("A primary lipid-mediated immune-exclusion axis and a heterogeneous "
              "LCN2/SPP1/CAF stromal state in hepatocellular carcinoma")
r.font.size = Pt(17); r.font.bold = True; r.font.color.rgb = DARK
t.paragraph_format.space_after = Pt(10)

sub = doc.add_paragraph(); r = sub.add_run("Running title: Compartmentalized immune barriers in HCC")
r.font.size = Pt(10); r.italic = True

for line in [
    "Authors: Songsen Gao^1, Zhezhe Zhang^1,*",
    "Affiliation: ^1 Department of Orthopedics and Spine Surgery, The First Affiliated Hospital of "
    "Anhui Medical University, Hefei, Anhui 230022, China",
    "*Correspondence: Zhezhe Zhang, Department of Orthopedics and Spine Surgery, The First Affiliated "
    "Hospital of Anhui Medical University, Hefei, Anhui 230022, China. E-mail: 18705603681@163.com. "
    "ORCID: 0009-0008-0663-0771",
    "Keywords: hepatocellular carcinoma; immune exclusion; tumor microenvironment; lipid metabolism; "
    "ecological programs; myeloid reprogramming; cancer-associated fibroblasts; spatial transcriptomics",
]:
    p = doc.add_paragraph(); rr = p.add_run(line); rr.font.size = Pt(10)
    p.paragraph_format.space_after = Pt(3)

# ================= ABSTRACT =================
h1("Abstract")
body("Background. Hepatocellular carcinoma (HCC) is metabolically and immunologically heterogeneous. "
     "Immune exclusion is often treated as one continuous axis, and single genes are used as proxies for "
     "multicomponent programs. We asked whether lipid-rich immune exclusion and LCN2/SPP1/CAF stromal "
     "remodeling are distinct ecological states with different clinical endpoints.")
body("Methods. We integrated TCGA-LIHC (366 analysis-freeze tumors), the Chinese Liver Cancer Atlas "
     "(CLCA, n = 239), paired primary-recurrent Visium tissue, human HCC single-cell RNA sequencing "
     "(3,821 cells), a mouse MASLD-HCC atlas, and multi-region Visium data from four patients (17 regions; "
     "27,224 spots). Five prespecified programs were analyzed separately, and a composite score was tested "
     "only as a negative control. Benjamini-Hochberg correction was applied within each endpoint.")
body("Results. TCGA-LIHC separated into three immune-metabolic classes. LCN2_BARRIER tracked recurrence in "
     "CLCA after correction (OR 1.72, 95% CI 1.23-2.47; q = 0.01). APOC1 was negatively associated with "
     "CD8-exhaustion programs (rho = -0.456), and this pattern reproduced across 17 Visium regions. Human "
     "single-cell data assigned the programs to their cellular compartments, and CRISPR screens identified "
     "GPX4 as a cell-autonomous dependency in 15 of 25 HCC lines (60%). A multi-cohort robustness synthesis "
     "then graded the findings: the lipid program pooled with concordant direction and low heterogeneity "
     "(OS HR 1.234, P = 0.041; RFS HR 1.272, P = 0.011), while the LCN2 barrier pooled near the null with "
     "high heterogeneity (I-squared about 72%). Adjusted and incremental-prediction estimates were "
     "attenuated and non-significant.")
body("Conclusions. HCC immune exclusion is organized around a primary, externally robust lipid-exclusion "
     "axis and a secondary, heterogeneous LCN2/SPP1/CAF stromal state. The results support ecological "
     "associations that need protein-level and functional validation. They do not provide a universal "
     "immune-evasion marker or a ready-to-use clinical predictor.")

# ================= INTRODUCTION =================
h1("Introduction")
body("Hepatocellular carcinoma is a leading cause of cancer death. It develops most often in chronic "
     "hepatitis B or C, alcohol-related liver disease, or metabolic dysfunction-associated steatotic liver "
     "disease [1,2]. Recurrent changes affect TERT, TP53, CTNNB1 and AXIN1, and transcriptional programs "
     "for proliferation, metabolism, immune activation and matrix organization vary widely across tumors "
     "[3-5]. This heterogeneity limits biomarker development and helps explain why only a minority of "
     "patients gain durable benefit from immune checkpoint inhibitors [6].")
body("A simple hot-versus-cold view does not capture the HCC immune microenvironment. Single-cell and "
     "spatial work have described exhausted T cells, tumor-associated macrophage programs, onco-fetal "
     "endothelial and macrophage niches, fibroblast heterogeneity and tertiary lymphoid structures [7-12]. "
     "Intratumoral steatosis has also been linked to weak antitumor immunity and T-cell exhaustion [13]. "
     "These findings place lipid metabolism at the intersection with immune escape, but they do not show "
     "that every lipid-associated state belongs to one axis.")
body("Several mechanisms could produce immune exclusion. Malignant or progenitor-like cells may accumulate "
     "lipid and lose productive antigen-presenting contacts with cytotoxic T cells. Lipid-loaded macrophages "
     "may become immunosuppressive while staying in immune-active regions. Matrix-producing programs may "
     "build a stromal boundary around tumor nests and block T-cell access. Sparse myeloid oxidative-stress "
     "states may support treatment tolerance without forming a dominant niche. Broad ferroptosis-defense "
     "programs may provide a permissive redox background rather than an independent causal pathway.")
body("We therefore tested whether HCC immune barriers are better represented as distinct ecological states "
     "than as one additive risk continuum. We combined bulk discovery, independent clinical validation, "
     "spatial transcriptomics and single-cell localization. Six biologically selected genes-APOC1, SCD, "
     "FABP5, LCN2, SLC7A11 and GPX4-were treated as anchors for larger programs, not as interchangeable "
     "hub genes. We asked three questions: whether a lipid-rich CD8-low state is linked to progression-free "
     "interval; whether a LCN2/SPP1/CAF state is linked to recurrence; and whether one composite score "
     "obscures rather than summarizes these ecosystems.")

# ================= METHODS =================
h1("Methods")

h2("Study design and analytical freeze")
body("The study had five layers: candidate discovery in TCGA-LIHC; independent association testing in "
     "CLCA; spatial characterization in paired primary-recurrent Visium tissue; human and mouse single-cell "
     "localization; and a prespecified negative-control analysis of a composite score. We defined five "
     "programs before external outcome testing. Once the component genes and directions were fixed, the same "
     "definitions were applied to TCGA, CLCA, spatial spots and single-cell data. The work used public, "
     "de-identified data and recruited no new participants.")

h2("Bulk transcriptomic cohorts")
body("TCGA-LIHC served for discovery and clinical association. Expression and clinical annotations came "
     "from the Genomic Data Commons, mapped to HGNC symbols on GRCh38. The current GDC/UCSC Xena repository "
     "holds 371 primary tumors, 50 adjacent normal samples and 3 recurrent samples. After quality control and "
     "survival-availability filtering, the prespecified analysis freeze contained 366 tumors, and all "
     "downstream results refer to that set. The time-to-event endpoint was the progression-free interval "
     "harmonized by the TCGA Pan-Cancer Atlas (Liu et al., Cell 2018), not an unqualified table-derived "
     "field. In the source TCGA-CDR table, 377 LIHC patients comprised 185 events and 192 censored "
     "observations; among the 371 patients with current RNA-seq, 180 had an event and 191 were censored. The "
     "interval runs from diagnosis to the first new-tumor event or death with tumor. Patients alive without "
     "an event and patients who died without tumor are right-censored.")
body("The external cohort was the Chinese Liver Cancer Atlas (Chen et al., Nature 2024; GSA BioProject "
     "PRJCA002666). Of 494 tumors with whole-genome sequencing, 239 had RNA sequencing and were used here. "
     "Raw data sit under controlled studies HRA000169 and HRA001185 and require a Data Access Committee "
     "approval (HDAC000104). Recurrence and microvascular invasion annotations came from the source clinical "
     "table and were not re-derived.")
body("Gene identifiers were mapped to HGNC symbols, and low-expression genes were removed before "
     "differential analysis. DESeq2 was used for counts and limma for normalized matrices. Differential "
     "expression required Benjamini-Hochberg adjusted P < 0.05 and |log2 fold change| > 1.")

h2("WGCNA, PPI and network ranking")
body("High-variance genes entered a signed weighted co-expression network built with biweight "
     "midcorrelation, which is robust to outliers. The soft-threshold power was the smallest value at which "
     "the scale-free topology fit reached 0.90. The adjacency matrix was converted to a topological overlap "
     "matrix, and modules were identified by hierarchical clustering with dynamic tree cut (minimum module "
     "size 30; merge cut height 0.25). Module eigengenes were correlated with the focal programs and "
     "clinical traits. The intersection of differential genes and stable modules produced the candidate set "
     "for protein-protein interaction analysis. STRING networks used a combined score of at least 400, and "
     "isolated nodes were removed. Degree, betweenness, closeness, eigenvector centrality, PageRank, MCC and "
     "MNC were combined in a CytoHubba consensus ranking. Functional annotation used GO biological process, "
     "KEGG and Reactome gene sets, with Benjamini-Hochberg FDR < 0.05 defining significance.")

h2("Immune classification and program definitions")
body("An immune and stromal panel of 2,288 genes covered MCPcounter markers, cytotoxic and exhausted CD8 "
     "states, antigen presentation, tertiary lymphoid structures, myeloid states, CAF/ECM programs, "
     "angiogenesis and lipid metabolism. Rank-based program scores were standardized within each cohort. "
     "K-means clustering of 21 features in TCGA was guided by silhouette width and minimum class size. CLCA "
     "was clustered independently and mapped to TCGA class centroids.")
body("Five programs were analyzed separately:")
bullet("LIPID_EXCLUSION: APOC1, SCD, CD36, PLIN2, DGAT2, CYP2E1 and AKR1B10, contrasted with the CD8 "
       "cytotoxic genes CD8A, CD8B, PRF1, GZMA, GZMB and CCL5.")
bullet("FABP5_TAM: FABP5, SPP1, TREM2, APOE, C1QA, C1QB, C1QC, FOLR2, CD163 and MRC1.")
bullet("LCN2_BARRIER: LCN2, SPP1, POSTN, FAP, COL1A1, COL3A1, TGFB1, LOX and MMP2.")
bullet("SLC7A11_MYELOID: SLC7A11, MPO, ELANE, S100A8, S100A9, S100A12, FCGR3B, CSF3R and CXCR2.")
bullet("GPX4_REDOX: GPX4, GCLC, GCLM, GSS, NQO1, TXNRD1 and HMOX1.")
body("The labels are descriptive program names, not lineage declarations. They do not imply that the "
     "eponymous gene is expressed exclusively or predominantly in one cell type. Gene-level expression and "
     "program-level enrichment are reported separately.")
body("Bulk scores used within-sample gene ranks with average ties, raised to the power 0.25, averaged over "
     "available genes and standardized. LIPID_EXCLUSION was the standardized difference between the lipid "
     "core score and the CD8 score. A composite EcoScore was built from TCGA PFI coefficients and applied "
     "unchanged to CLCA as a negative control. Before multivariable modeling, pairwise correlations and the "
     "variance inflation factor were computed. Across 27,224 pooled GSE281759 spots, every variance "
     "inflation factor was below 2.5 (maximum 2.306), and the highest pairwise correlation was 0.671 between "
     "FABP5_TAM and LCN2_BARRIER. A sensitivity analysis removed the shared gene SPP1 and re-estimated the "
     "values, which stayed below the thresholds of 5 and 10.")

h2("Survival and external outcome models")
body("Univariable and multivariable Cox models were used for TCGA PFI and OS. Continuous scores and "
     "clinical variables were standardized so that hazard ratios refer to one standard deviation, and ties "
     "used the Efron method. The five-program models included age, sex, stage and grade. The proportional "
     "hazards assumption was tested with scaled Schoenfeld residuals and a global test. In CLCA, recurrence "
     "and microvascular invasion were modeled by complete-case logistic regression with age, sex and tumor "
     "purity. Firth penalization was prespecified for separation but was not required. Kaplan-Meier curves "
     "and log-rank tests were used for the TME classes. Microvascular invasion was defined histologically as "
     "tumor nests within an endothelial-lined vascular lumen; tumors without an annotation were treated as "
     "missing, not as negative.")

h2("Spatial transcriptomics")
body("The paired ERP182302/E-MTAB-15756 data are FFPE Visium CytAssist sections from post-transplant HCC, "
     "with matched spatial protein measurements. Primary and recurrent material came from patients under "
     "tacrolimus immunosuppression, a setting distinct from resection-recurrent HCC. Feature-barcode matrices "
     "were processed with Space Ranger 2.1.1 on GRCh38. Spots were normalized to 10,000 counts and "
     "log-transformed. Program scores were smoothed across six neighbors and grouped into recurrent niches "
     "by K-means. Bivariate Moran's I and neighborhood enrichment used 499 permutations. These analyses "
     "describe spatial structure and do not establish direct cell-cell contact.")
body("The independent multi-region cohort GSE281759 contains 17 fresh-frozen Visium sections from four "
     "patients: six regions from a non-recurrent patient (including one non-tumor region), five from one "
     "early-recurrent patient, four from a second early-recurrent patient, and a paired primary-recurrent "
     "pair. Matrices were restricted to 27,224 on-tissue spots. Each gene was converted to a percentile rank "
     "across pooled spots, and each program was the mean percentile rank of its fixed members. Global and "
     "local Moran's I with 999 permutations measured autocorrelation and high-high hotspots. Five "
     "sensitivity analyses covered within-region normalization, patient-level aggregation, exclusion of the "
     "non-tumor region, leave-one-patient-out fitting, and alternative region weighting and neighbor "
     "settings. Because only four patients were available, recurrence contrasts were summarized at the "
     "patient level.")

h2("Single-cell and cross-species analyses")
body("GSE125449 supplied human cell-of-origin data. Two author-provided matrices were validated, merged on "
     "18,367 common genes and restricted to hepatocellular carcinoma samples, leaving 3,821 cells with "
     "author labels. Counts were normalized to 10,000 and log-transformed. Expression was summarized by cell "
     "type and by sample-by-cell type to avoid treating cells as independent patients. Cross-species evidence "
     "came from the mouse MASLD-HCC atlas GSE232182. We reprocessed all four samples in scanpy: 40,838 merged "
     "cells yielded 24,298 high-quality cells in ten annotated types. Mouse results were used as orthogonal "
     "localization, not as the basis for human target claims.")

h2("Causal inference and external CRISPR dependency")
body("A prespecified sequence of Mendelian randomization, colocalization and mediation tested whether the "
     "anchor programs had evidence beyond association. Forward cis-MR used independent GTEx Liver eQTL "
     "instruments (n = 208) harmonized to FinnGen release 12 HCC statistics (947 cases, 378,749 controls). "
     "The lead cis-eQTL per gene gave a Wald ratio, with F statistics and Steiger direction tests. Bayesian "
     "colocalization compared eQTL and HCC signals within each cis window; a PP.H4 above 0.8 was "
     "prespecified for a shared causal variant. Counterfactual mediation used g-computation with 1,000 "
     "bootstrap resamples on complete TCGA cases, with the lipid program as exposure, the CD8 program as "
     "mediator and progression-free interval as the outcome. Separately, genome-wide CRISPR Chronos gene "
     "effects from DepMap and Project Score were summarized for the 25 HCC lines in the liver lineage. A gene "
     "effect below -0.5 defined a strong dependency. Cell-line screens measure cell-autonomous fitness and do "
     "not assay multicellular effects.")

h2("Independent validation, deconvolution and treatment response")
body("The frozen LIPID_EXCLUSION and LCN2_BARRIER definitions were applied without re-selection to "
     "GSE14520, a predominantly HBV-associated Affymetrix cohort. Probes were mapped to symbols and "
     "multi-probe genes averaged on the log2 scale; DGAT2 lacked a probe, so the lipid set used six genes. "
     "Univariable Cox models for recurrence-free and overall survival were followed by models adjusted for "
     "age, sex and TNM stage. Cell-type composition of the 17 GSE281759 regions was estimated with "
     "spacexr/RCTD in full mode, using a GSE125449 reference of 9,752 cells across seven types. Program "
     "scores were correlated with cell-type weights and contrasted across quartiles. The independent "
     "GSE149614 single-cell cohort (10 patients; 71,915 cells) tested lineage assignment, and GSE238264, a "
     "seven-patient Visium cohort of neoadjuvant cabozantinib plus nivolumab, was analyzed with an exact "
     "Mann-Whitney test on patient-mean scores.")

h2("Multi-cohort synthesis, incremental prediction and power")
body("Per-one-standard-deviation Cox hazard ratios from GSE14520, GSE76427 and GSE10141 were combined on "
     "the log scale by inverse-variance random-effects (DerSimonian-Laird) and fixed-effects pooling, with "
     "Cochran Q, tau-squared and I-squared. Because each endpoint rested on only two or three cohorts, "
     "random-effects estimates and I-squared are unstable, so the step is framed as a multi-cohort robustness "
     "synthesis rather than a formal meta-analysis. Hierarchical models added age and sex and then stage. "
     "Incremental prediction over a clinical base model used the Harrell C-index, time-dependent ROC AUC, and "
     "continuous NRI and IDI with perturbation intervals. Required events and achievable power followed the "
     "Schoenfeld sample-size formula. GSE140901 was excluded because its NanoString panel covered the focal "
     "programs poorly (LIPID 1/7; GPX4 0/7).")
body("Continuous variables were compared with Wilcoxon or Kruskal-Wallis tests and categorical variables "
     "with Fisher's exact test. Two-sided P < 0.05 was nominally significant. Analyses used R 4.2.3 and "
     "Python 3.11 with the package versions frozen in requirements.txt; random seeds were fixed.")

# ================= RESULTS =================
h1("Results")

h2("Discovery produced an immune-connected network and distinct modules")
body("Differential expression in TCGA-LIHC yielded 155 genes at FDR < 0.05 and |log2FC| > 1. Combined with "
     "co-expression modules, this produced 179 candidate genes. The STRING network held 179 nodes and 3,470 "
     "edges after isolated nodes were removed. The CytoHubba consensus ranked CD4, IFNG, CD8A, PTPRC, CCL5, "
     "CD86, CCR7, GZMB, CXCL10 and CCR5 at the top, so the candidate set was dominated by lymphocyte "
     "activation, chemokine signaling and antigen presentation. Module-trait analysis separated the "
     "processes: the turquoise module tracked SPP1_TAM (r = 0.706), CD8 exhaustion (r = 0.665) and CAF/ECM "
     "(r = 0.515); the yellow module was dominated by CAF/ECM (r = 0.926); and the green module correlated "
     "with the lipid program (r = 0.515). The network therefore supplied an immune scaffold against which the "
     "focal programs were evaluated, not a mechanism on its own.")
body("Functional enrichment supported immune-barrier biology. GO-BP produced 724 terms, led by leukocyte "
     "cell-cell adhesion (FDR = 5.97e-46), regulation of T-cell activation (7.62e-46) and leukocyte "
     "migration (4.66e-31). KEGG yielded 20 terms, including cytokine-cytokine receptor interaction "
     "(3.46e-17), chemokine signaling (3.36e-12) and antigen processing (1.88e-11). Reactome yielded 56 "
     "terms, with chemokine receptor binding (6.03e-17), interleukin signaling (7.22e-17), CD28 costimulation "
     "(1.72e-10) and PD-1 signaling (1.99e-10). Because highly connected immune genes naturally dominate "
     "enrichment, these results were treated as pathway context (Supplementary Figure S1).")

h2("TCGA resolved into three immune-metabolic classes")
body("K-means clustering of 21 features identified three TME classes. The immune-hot class showed coordinated "
     "cytotoxic, antigen-presentation, TLS and checkpoint activity. The stromal class combined matrix and "
     "endothelial programs with reduced CD8 signal. The lipid-metabolic class had high lipid and low "
     "immune-effector features. Progression-free interval differed across classes (log-rank P = 0.019). "
     "Relative to immune-hot tumors, lipid-metabolic tumors had an HR of 1.64 (95% CI 1.07-2.53; P = 0.023), "
     "and the stromal class had an intermediate HR of 1.13 (0.71-1.78). Overall survival did not differ "
     "significantly, indicating endpoint specificity. Independent clustering of CLCA gave 63 immune-hot, 59 "
     "stromal and 117 lipid-metabolic tumors. Recurrence rates were 40.5%, 46.7% and 44.3% (Fisher P = 0.177), "
     "and microvascular invasion rates were 47.6%, 50.8% and 60.3% (P = 0.310). The class gradient matched "
     "TCGA in direction but did not reach significance in CLCA.")
figure(os.path.join(FIG, "Figure2_tme_classes.png"),
       "Figure 2. TME classes in TCGA-LIHC. (A) Heatmap of scaled immune, stromal and metabolic features. "
       "(B) Kaplan-Meier progression-free interval by class (log-rank P = 0.019).")

h2("The two dominant axes tracked different clinical endpoints")
body("In TCGA, LIPID_EXCLUSION was associated with progression-free interval on univariable analysis "
     "(HR 1.30, 95% CI 1.08-1.57; P = 0.005) and remained independent in the five-program model "
     "(HR 1.28, 1.04-1.56; P = 0.018). The other four programs were not independently associated with the "
     "interval, and no program remained significant in the multivariable overall-survival model (all P > 0.10). "
     "The nominal univariable overall-survival signals for GPX4_REDOX (P = 0.029) and SLC7A11_MYELOID "
     "(P = 0.049) did not persist and are treated as exploratory. In CLCA the pattern switched by endpoint. "
     "LCN2_BARRIER tracked recurrence (OR 1.72, 1.23-2.47; P = 0.002), whereas LIPID_EXCLUSION did not "
     "(OR 0.91, 0.65-1.26; P = 0.560), and no program tracked microvascular invasion after adjustment. The "
     "discordance indicates that the two programs capture different clinical processes.")
figure(os.path.join(MEDIA, "image1.png"),
       "Figure 3. Endpoint-specific clinical associations. Four-panel forest of the five-program estimates "
       "for TCGA PFI and OS, and CLCA recurrence and microvascular invasion, with 95% confidence intervals.")

h2("A single composite score did not generalize")
body("As an exploratory discrimination check, the composite score built from TCGA PFI coefficients did not "
     "meaningfully separate recurrence or microvascular invasion in CLCA. Recurrence AUC was 0.562 "
     "(95% CI 0.479-0.645), microvascular invasion AUC was 0.567 (0.494-0.640), and the recurrence odds "
     "ratio was 0.47 (0.13-1.68; P = 0.252). The failure is informative: LCN2_BARRIER had a positive external "
     "recurrence signal while LIPID_EXCLUSION did not, so combining them attenuated the result. The composite "
     "score was removed from the primary model.")
figure(os.path.join(MEDIA, "image9.png"),
       "Figure 4. Five-program model and negative control. (A) TCGA multivariable PFI and (B) CLCA recurrence "
       "estimates; (C) component independence; (D) components across TME classes.")

h2("Paired Visium tissue showed recurrent stromal and lipid boundaries")
body("The paired primary-recurrent sample contained three niches: immune-exhausted/TLS hotspot, immune-mixed "
     "interface and lipid-myeloid-stromal. Niche proportions were nearly unchanged between primary and "
     "recurrent tissue (8.7% versus 9.1%; 41.9% versus 41.6%; 49.4% versus 49.2%), but the relationships "
     "among programs shifted. The negative LIPID-CD8 association strengthened from Moran's I -0.319 to -0.461, "
     "and the checkpoint-CD8 association rose from 0.163 to 0.462. CAF/ECM-CD8 changed from -0.029 to 0.077, "
     "and SPP1-TAM-CD8 neighborhood enrichment rose from 0.89 to 1.16. At the gene level, recurrent APOC1 was "
     "negatively associated with CD8 exhaustion (-0.456) and checkpoint programs (-0.442). Recurrent LCN2 was "
     "positively associated with CAF/ECM (0.557), SPP1-TAM (0.413) and TLS (0.254). GPX4 was broadly "
     "distributed and positively associated with CAF/ECM (0.366), consistent with a redox background rather "
     "than a discrete niche.")
figure(os.path.join(FIG, "Figure4_paired_spatial.png"),
       "Figure 5. Paired primary-recurrent spatial architecture. (A) Spatial niche maps. (B) Bivariate spatial "
       "correlations between focus genes and immune or stromal programs.")

h2("Multi-region Visium across four patients reproduced the spatial states")
body("Across 17 sections, 27,224 on-tissue spots passed the tissue mask. Global Moran's I for the six spatial "
     "scores ranged from 0.017 to 0.557, and 99 of 102 region-program pairs were significant at P < 0.05. "
     "LIPID_EXCLUSION was autocorrelated in all 17 regions (0.060-0.489; all P = 0.001). Patient-level "
     "pseudobulk gave LIPID scores of -0.219 in the non-recurrent patient and 0.340, 0.932 and -0.177 in the "
     "recurrent patients. LCN2_BARRIER was the only program higher than the non-recurrent patient in all three "
     "recurrent patients (+0.210, +0.112 and +0.055). Exact 1-versus-3 permutation was not significant for "
     "any program (LIPID P = 0.75; LCN2 P = 0.50), and patient-intercept mixed models attenuated the spot-level "
     "signals. The recurrence evidence is therefore descriptive consistency, not population-level validation. "
     "The paired C004 patient illustrated the heterogeneity: its recurrent region scored below its primary "
     "region for LIPID (-0.794), LCN2 (-0.075) and FABP5 (-0.046), so a simple recurrent-equals-higher rule "
     "does not hold. Across pooled spots, the eponymous single genes correlated only moderately or weakly with "
     "their programs (FABP5 r = 0.532; SLC7A11 r = 0.371; LCN2 r = 0.291), which quantitatively supports the "
     "program framing. Region-level values and the five sensitivity analyses are reported in Supplementary "
     "Figure S2 and Tables S3-S4.")

h2("Human single-cell data localized the programs")
body("The human single-cell analysis included 3,821 cells and 18,367 genes. APOC1 and SCD were highest in "
     "malignant and HPC-like cells, anchoring the lipid axis. The FABP5 and SLC7A11 programs were enriched in "
     "macrophages, while the LCN2 barrier program was enriched in CAF, even though the individual genes were "
     "not lineage-specific. Gene-level expression and program-level enrichment are therefore distinct. The "
     "mouse MASLD-HCC atlas gave the same qualitative localization: Fabp5 was highest in endothelial cells and "
     "Slc7a11 in neutrophils, not in the cells implied by the gene names.")
figure(os.path.join(FIG, "Figure5_human_scrna.png"),
       "Figure 6. Human HCC single-cell localization. (A) Focus-gene dot plot by cell type. (B) Program-score "
       "heatmap, separating gene expression from program enrichment.")

h2("Causal inference and CRISPR screens did not establish microenvironmental causality")
body("Forward cis-MR showed no significant effect of any anchor gene on HCC. The Wald odds ratios were 1.17 "
     "(P = 0.364) for FABP5, 1.02 (P = 0.939) for LCN2, 1.11 (P = 0.475) for SLC7A11 and 0.90 "
     "(P = 0.186) for GPX4. Steiger tests supported the exposure-to-outcome direction but explained very "
     "little variance. Colocalization gave PP.H4 values of 0.018, 0.015, 0.107 and 0.029, all far below 0.8, "
     "so no shared causal variant was identified. Mediation also failed at the first step: the exposure-to-"
     "mediator coefficient was essentially null (-0.021), the indirect-effect hazard ratio was 1.007 and the "
     "mediated proportion was 0.081 with a wide interval spanning zero (-1.472 to 1.707). The external CRISPR "
     "screens did identify one cell-autonomous dependency. GPX4 had a mean gene effect of -0.636 and was a "
     "strong dependency in 15 of 25 lines (60%), including HuH-7, HLF and Hep G2. LCN2 (mean -0.079) and "
     "SLC7A11 (mean +0.100) had no dependent line (0/25). These analyses are shown in Supplementary Figures "
     "S3 and S4.")

h2("Independent validation, deconvolution and treatment response")
body("The frozen programs retained directionally consistent prognostic information in GSE14520. On univariable "
     "analysis, higher scores predicted adverse recurrence-free survival for both LIPID_EXCLUSION "
     "(HR 1.36, 1.12-1.65; P = 0.0020) and LCN2_BARRIER (HR 1.26, 1.06-1.50; P = 0.0096), with parallel "
     "overall-survival results (LIPID HR 1.40, P = 0.0062; LCN2 HR 1.34, P = 0.0072). After adjustment "
     "(n = 173), confidence intervals included the null for all four models (P 0.072-0.66). The LIPID "
     "overall-survival model violated the proportional-hazards assumption (Schoenfeld P = 0.008), so its "
     "hazard ratio is an average effect. RCTD deconvolution across 27,193 spots matched the predicted sources: "
     "LCN2 tracked CAF (rho = 0.66) and TAM (rho = 0.57), FABP5 tracked TAM (rho = 0.64), and LIPID tracked "
     "malignant cells positively (rho = 0.19) and T cells negatively (rho = -0.17). High-LCN2 spots carried "
     "about twice the CAF weight (0.104 versus 0.055), and high-LIPID spots had about one quarter of the "
     "T-cell weight (0.0076 versus 0.0293). The independent GSE149614 cohort reproduced the lineage "
     "assignments in 9-10 of 10 patients. In the treatment cohort, FABP5 was higher in all four responders "
     "than in any non-responder (0.88 versus 0.58; exact P = 0.057, the lower bound for a 4-versus-3 design), "
     "while LCN2 and LIPID did not separate the groups.")
figure(os.path.join(MEDIA, "image4.png"),
       "Figure 7. Stage A computational strengthening. (A) GSE14520 time-to-event forest. (B) RCTD program-"
       "cell-type correlations. (C) GSE149614 program-by-cell-type heatmap. (D) FABP5 by treatment response.")

h2("Multi-cohort robustness synthesis graded the two axes")
body("Pooling the three independent cohorts showed that LIPID_EXCLUSION retained concordant, low-heterogeneity "
     "prognostic information. The random-effects pooled HR was 1.234 (1.009-1.509; P = 0.041; I-squared "
     "12.3%) for overall survival and 1.272 (1.056-1.532; P = 0.011; I-squared 17.5%) for recurrence-free "
     "survival, with fixed-effects estimates giving the same conclusion. LCN2_BARRIER did not pool to a "
     "detectable effect: overall-survival HR 1.008 (0.705-1.440; P = 0.97; I-squared 72.6%; Cochran Q "
     "P = 0.026) and recurrence-free HR 1.099 (P = 0.55; I-squared 71.4%), with GSE14520 positive but the "
     "other two cohorts reversed. After hierarchical adjustment, pooled HRs fell to 1.10-1.14 and none was "
     "significant. Incremental prediction was limited: C-index changes were within about plus or minus 0.02, "
     "AUC changes within plus or minus 0.05, and NRI and IDI were non-significant (smallest P = 0.108). Power "
     "analysis distinguished two reasons for non-significance. The univariable LIPID recurrence-free model "
     "reached about 80% power at 135 events, whereas adjusted models would need roughly 457-885 events. For "
     "LCN2, the observed effect was near the null, so achievable power was only about 0.03-0.20 and a larger "
     "sample would estimate a near-unit HR more precisely rather than reveal a hidden association.")
figure(os.path.join(META, "Figure_synthesis_forest_2x2.png"),
       "Figure 8. Multi-cohort random-effects robustness synthesis (univariable; k = 2-3). Per-cohort and "
       "pooled hazard ratios for overall and recurrence-free survival.")

# ================= DISCUSSION =================
h1("Discussion")
body("This study reframes HCC immune evasion as ecological compartmentalization rather than additive risk. "
     "Two mechanistically distinct programs recur across bulk, spatial, single-cell and cross-species layers: "
     "a lipid-rich CD8-low state and a LCN2/SPP1/CAF stromal state. Each has its own spatial organization and "
     "clinical endpoint, and neither can be replaced by its eponymous gene. That separation is the central "
     "result. It explains why one composite classifier fails and turns the null composite, causal and "
     "single-gene findings into a coherent statement about what program-level summaries can support.")
body("The APOC1/SCD-high malignant regions mark an immune-excluded state linked to progression. The strongest "
     "evidence is the consistent direction across TCGA, GSE14520 and the multi-cohort synthesis, with low "
     "between-cohort heterogeneity. The LCN2/SPP1/CAF state follows a different logic. LCN2 transcripts were "
     "sparse and not CAF-specific, yet the full barrier program was enriched in CAF and correlated with "
     "SPP1-TAM and TLS programs in recurrent tissue. This fits a secreted, paracrine barrier in which LCN2 is "
     "one part of a wider inflammatory-stromal neighborhood. SPP1 has been linked to fibroblast chemotaxis in "
     "HCC [14], and POSTN-positive CAFs have been associated with immunotherapy efficacy [15]. These data make "
     "the model plausible but do not replace direct perturbation.")
body("FABP5 and SLC7A11 show why program and gene statements must stay separate. The FABP5 program was "
     "enriched in macrophages, but the gene was also present in CAF and endothelial cells, so its therapeutic "
     "meaning depends on which cell type is perturbed. GPX4 behaved as a broad redox background across many "
     "compartments rather than an independent axis, even though the CRISPR screens mark it as a genuine "
     "cell-autonomous vulnerability. The failure of the composite score is itself a useful result: combining "
     "mechanistically distinct programs can obscure opposing associations, and our train-in-one, test-in-"
     "another design gives a clearer interpretation than post hoc score optimization.")
body("The synthesis organizes the two programs as a primary and a secondary state, not two equally strong "
     "markers. Only the lipid program combines across cohorts with concordant direction and low heterogeneity. "
     "Its stronger signal in the HBV-majority cohort raises but does not test etiology dependence, because "
     "platform, treatment era, stage and follow-up differ as well. Resolving that question needs prospective, "
     "etiology-balanced cohorts rather than more retrospective mining. The next step is therefore not another "
     "public dataset. It is multiplex protein imaging and perturbation of the LCN2/SPP1/CAF barrier and the "
     "lipid-T-cell interaction.")

h2("Limitations")
for b in [
    "The spatial and single-cell samples are small (four focal patients and limited cohorts). Spot-level "
    "signals are optimistic relative to the patient-level sample, and detection dropout may affect sparse "
    "transcripts such as LCN2.",
    "No protein-level or functional perturbation was performed. The MR, colocalization and mediation analyses "
    "are null, so the work supports association rather than causality.",
    "Adjusted and incremental-prediction estimates are non-significant. The programs are not validated "
    "patient-stratification or prediction tools.",
    "The LCN2 effect is near the null and heterogeneous, and the k = 2-3 synthesis is unstable. It is a "
    "robustness check, not a formal meta-analysis.",
    "The cohorts differ in platform, etiology, treatment era and endpoint. These factors cannot be fully "
    "separated from biology with the available data.",
]:
    p = doc.add_paragraph(b, style="List Bullet")
    p.paragraph_format.space_after = Pt(3)

h1("Conclusions")
body("HCC immune exclusion is organized into compartmentalized ecological states rather than one continuous "
     "axis. A lipid-rich CD8-low state tracks progression and is the primary program that remains robust "
     "across external cohorts. The LCN2/SPP1/CAF state is linked to recurrence in CLCA (q = 0.01) but pools "
     "near the null and is treated as a heterogeneous secondary state. These associations are modest and "
     "hypothesis-generating, not causal or predictive. Keeping the states separate explains why a composite "
     "score fails and why single-gene proxies mislead. GPX4 stands out as a cell-autonomous target, while the "
     "other anchors mark multicellular programs that need multiplex imaging and perturbation.")

# ================= MAIN TABLES =================
h1("Tables")
three_line_table(
    ["Dataset", "Role", "Sample size", "Main use"],
    [
        ["TCGA-LIHC", "Discovery / PFI", "366 freeze (371 current)", "DEG, WGCNA, classes, PFI"],
        ["CLCA", "External validation", "239 tumors", "Recurrence / MVI"],
        ["E-MTAB-15756", "Spatial discovery", "1 paired patient", "Primary-recurrent niches"],
        ["GSE125449", "Cell of origin", "3,821 cells", "Gene / program localization"],
        ["GSE281759", "Spatial validation", "4 patients / 17 regions", "27,224 spots"],
        ["GSE14520/76427/10141", "TTE synthesis", "3 cohorts", "Cox / robustness"],
        ["GSE232182", "Cross-species", "24,298 QC cells", "Orthogonal localization"],
    ],
    "Table 1. Cohorts and data layers.", fs=9)

three_line_table(
    ["Program", "TCGA PFI HR (95% CI)", "TCGA P", "CLCA recurrence OR (95% CI)", "CLCA P"],
    [
        ["LIPID_EXCLUSION", "1.28 (1.04-1.56)", "0.018", "0.91 (0.65-1.26)", "0.560"],
        ["FABP5_TAM", "0.99 (0.80-1.21)", "0.892", "0.94 (0.68-1.29)", "0.695"],
        ["LCN2_BARRIER", "0.96 (0.80-1.15)", "0.645", "1.72 (1.23-2.47)", "0.002"],
        ["SLC7A11_MYELOID", "1.02 (0.87-1.20)", "0.828", "1.24 (0.91-1.70)", "0.175"],
        ["GPX4_REDOX", "1.05 (0.89-1.24)", "0.576", "0.86 (0.64-1.17)", "0.339"],
    ],
    "Table 2. Multivariable clinical associations of the five programs (per 1 SD).", fs=9)

three_line_table(
    ["Gene / program", "Highest compartment", "Key observation"],
    [
        ["APOC1", "Malignant / HPC-like", "Malignant mean 4.17 (98.6% positive)"],
        ["SCD", "Malignant / HPC-like", "Malignant mean 0.64 (46.3%)"],
        ["FABP5_TAM", "TAM program", "TAM score 1.54; gene also in CAF/TEC"],
        ["LCN2_BARRIER", "CAF program", "CAF score 0.67; transcript sparse"],
        ["SLC7A11_MYELOID", "TAM program", "TAM score 1.67; transcript sparse"],
        ["GPX4_REDOX", "Broad multi-lineage", "Positive in malignant, TAM, HPC, TEC"],
    ],
    "Table 3. Human HCC single-cell localization.", fs=9)

three_line_table(
    ["Patient", "Status", "LIPID_EXCLUSION", "LCN2_BARRIER", "FABP5_TAM"],
    [
        ["A009", "non-recurrent", "-0.219", "baseline", "baseline"],
        ["B013", "recurrent", "+0.340", "+0.210", "higher"],
        ["C004", "recurrent", "+0.932", "+0.055", "lower"],
        ["C008", "recurrent", "-0.177", "+0.112", "higher"],
    ],
    "Table 4. Patient-level recurrence summary (region-equal pseudobulk). Full region-level values (103 rows) "
    "are in Supplementary Table S4.", fs=9)

# ================= SUPPLEMENTARY =================
h1("Supplementary Material")
h2("Supplementary table index")
for s in [
    "Table S1. Data provenance and software versions.",
    "Table S2. TME class definitions and clinical patterns.",
    "Table S3. Sensitivity analyses of the spatial unit of analysis.",
    "Table S4. Full region-level GSE281759 summary (103 region-program rows).",
    "Table S5. Model specification, sample sizes and event counts.",
    "Table S6. Stage A computational validation summary.",
    "Table S7. Random- and fixed-effects robustness synthesis.",
    "Table S8. Incremental prediction over the clinical base model.",
    "Table S9. Observed effects, achievable power and events required.",
]:
    p = doc.add_paragraph(s); p.paragraph_format.space_after = Pt(2)
    p.runs[0].font.size = Pt(10)

h2("Supplementary figures")
def sfig(path, caption):
    figure(path, caption, width=5.7)

sfig(os.path.join(MEDIA, "image14.png"),
     "Figure S1a. GO-BP enrichment of the candidate network.")
sfig(os.path.join(MEDIA, "image15.png"),
     "Figure S1b. KEGG enrichment of the candidate network.")
sfig(os.path.join(FIG, "FigureS1c_reactome_enrichment.png"),
     "Figure S1c. Reactome enrichment of the candidate network.")
sfig(os.path.join(MEDIA, "image17.png"),
     "Figure S2a. Region-by-program heatmap across 17 sections (column z-scores).")
sfig(os.path.join(MEDIA, "image18.png"),
     "Figure S2b. Global Moran's I by region for the six programs.")
sfig(os.path.join(MEDIA, "image19.png"),
     "Figure S2c. Per-spot program maps for the early-recurrent region B0013T2.")
sfig(os.path.join(MEDIA, "image20.png"),
     "Figure S2d. C004 paired primary and recurrent region spot maps.")
sfig(os.path.join(MEDIA, "image21.png"),
     "Figure S2e. FABP5 single-gene expression versus the FABP5_TAM program (r = 0.25).")
sfig(os.path.join(MEDIA, "image5.png"),
     "Figure S2f. Endpoint-specific effects and the distribution of Moran's I across regions.")
sfig(os.path.join(MEDIA, "image2.png"),
     "Figure S3. Causal-inference panels: (A) forward cis-MR, (B) colocalization PP.H4, (C) mediation. All "
     "interpreted as negative.")
sfig(os.path.join(MEDIA, "image3.png"),
     "Figure S4. External CRISPR dependency across 25 HCC lines. GPX4 is a strong dependency in 60% of lines.")
sfig(os.path.join(GSEFIG, "gse14520_validation_forest.png"),
     "Figure S5. GSE14520 independent time-to-event forest for the two programs.")

# ================= STATEMENTS =================
h1("Data availability")
body("Public bulk and spatial data came from TCGA-LIHC (GDC), CLCA (GSA PRJCA002666, controlled access; "
     "HRA000169/HRA001185), E-MTAB-15756 (BioStudies/ENA), GSE125449 and GSE281759 (GEO), and the mouse "
     "atlas GSE232182. Accessions, versions, reference builds and access dates are in Table S1. All code, "
     "derived tables and figure scripts are maintained in the public GitHub repository "
     "(https://github.com/zzz019921/hcc-ecology-reproducible) and are archived on Zenodo "
     "(https://zenodo.org/record/25366492; version DOI 10.5281/zenodo.25366492; concept DOI "
     "10.5281/zenodo.25144956). The archive is stored as numbered parts that merge_parts.py reconstructs. "
     "The controlled CLCA data cannot be redistributed and must be obtained through the GSA process.")

h1("Ethics statement")
body("This study used de-identified public datasets and involved no new human participants or animal "
     "experiments. Any future multiplex imaging or functional work with human tissue must receive institutional "
     "review board approval, and animal work must follow institutional animal care guidelines.")

h1("Author contributions")
body("Songsen Gao conceived the study, performed the bioinformatic and statistical analyses and drafted the "
     "manuscript. Zhezhe Zhang supervised the study, contributed to clinical interpretation and revised the "
     "manuscript. Both authors read and approved the final version.")

h1("Funding")
body("[Funding information to be completed.]")

h1("Competing interests")
body("The authors declare no competing interests.")

h1("Acknowledgements")
body("[Acknowledgements to be completed.]")

# ================= REFERENCES =================
h1("References")
refs = [
    "Llovet JM, Kelley RK, Villanueva A, et al. Hepatocellular carcinoma. Nat Rev Dis Primers. 2021;7:6. doi:10.1038/s41572-020-00240-3.",
    "Vogel A, Meyer T, Sapisochin G, et al. Hepatocellular carcinoma. Lancet. 2022;400(10360):1345-1362. doi:10.1016/S0140-6736(22)01200-4.",
    "Cancer Genome Atlas Research Network. Comprehensive and integrative genomic characterization of hepatocellular carcinoma. Cell. 2017;169(7):1327-1341.e23. doi:10.1016/j.cell.2017.05.046.",
    "Rebouissou S, Nault JC. Advances in molecular classification and precision oncology in hepatocellular carcinoma. J Hepatol. 2020;72(2):215-229. doi:10.1016/j.jhep.2019.08.017.",
    "Craig AJ, von Felden J, Garcia-Lezana T, et al. Tumour evolution in hepatocellular carcinoma. Nat Rev Gastroenterol Hepatol. 2020;17(3):131-152. doi:10.1038/s41575-019-0229-4.",
    "Greten TF, Villanueva A, Korangy F, et al. Biomarkers for immunotherapy of hepatocellular carcinoma. Nat Rev Clin Oncol. 2023;20(7):470-488. doi:10.1038/s41571-023-00816-4.",
    "Zheng C, Zheng L, Yoo JK, et al. Landscape of infiltrating T cells in liver cancer revealed by single-cell sequencing. Cell. 2017;169(7):1342-1356.e16. doi:10.1016/j.cell.2017.05.035.",
    "Zhang Q, He Y, Luo N, et al. Landscape and dynamics of single immune cells in hepatocellular carcinoma. Cell. 2019;179(4):829-845.e20. doi:10.1016/j.cell.2019.10.003.",
    "Sun Y, Wu L, Zhong Y, et al. Single-cell landscape of the ecosystem in early-relapse hepatocellular carcinoma. Cell. 2021;184(2):404-421.e16. doi:10.1016/j.cell.2020.11.041.",
    "Sharma A, Seow JJW, Dutertre CA, et al. Onco-fetal reprogramming of endothelial cells drives immunosuppressive macrophages in hepatocellular carcinoma. Cell. 2020;183(1):63-78.e20. doi:10.1016/j.cell.2020.08.040.",
    "Liu Y, Xun Z, Ma K, et al. Identification of a tumour immune barrier in the HCC microenvironment that determines the efficacy of immunotherapy. J Hepatol. 2023;78(4):770-782. doi:10.1016/j.jhep.2023.01.011.",
    "Jia G, et al. Spatial immune scoring system predicts hepatocellular carcinoma recurrence. Nature. 2025. doi:10.1038/s41586-025-08668-x.",
    "Murai H, Kodama T, Maesaka K, et al. Multiomics identifies the link between intratumor steatosis and the exhausted tumor immune microenvironment in hepatocellular carcinoma. Hepatology. 2023;77(1):67-81. doi:10.1002/hep.32573.",
    "Tong W, et al. Spatial transcriptomics reveals tumor-derived SPP1 induces fibroblast chemotaxis and activation in the hepatocellular carcinoma microenvironment. J Transl Med. 2024;22:304. doi:10.1186/s12967-024-05613-w.",
    "Wang H, et al. POSTN+ cancer-associated fibroblasts determine the efficacy of immunotherapy in hepatocellular carcinoma. J Immunother Cancer. 2024;12:e008721. doi:10.1136/jitc-2023-008721.",
    "Yao F, et al. A targetable LIFR-NF-kappaB-LCN2 axis controls liver tumorigenesis and vulnerability to ferroptosis. Nat Commun. 2021;12:7333. doi:10.1038/s41467-021-27452-9.",
    "Saliari H, et al. Spatial single-cell profiling and neighbourhood analysis reveal the determinants of immune architecture connected to checkpoint inhibitor therapy outcome in hepatocellular carcinoma. Gut. 2025. doi:10.1136/gutjnl-2024-332837.",
    "Qiu X, et al. Spatial single-cell protein landscape reveals vimentin-high macrophages as immune-suppressive in the microenvironment of hepatocellular carcinoma. Nat Cancer. 2024;5:1053-1070. doi:10.1038/s43018-024-00824-y.",
    "Li Z, et al. Presence of onco-fetal neighborhoods in hepatocellular carcinoma is associated with relapse and response to immunotherapy. Nat Cancer. 2024;5:1071-1088. doi:10.1038/s43018-023-00672-2.",
    "Li M, et al. Spatial proteomics of immune microenvironment in nonalcoholic steatohepatitis-associated hepatocellular carcinoma. Hepatology. 2024. doi:10.1097/HEP.0000000000000591.",
    "Guo DZ, et al. Single-cell tumor heterogeneity landscape of hepatocellular carcinoma: unraveling the pro-metastatic subtype and its interaction loop with fibroblasts. Mol Cancer. 2024;23:120. doi:10.1186/s12943-024-02062-3.",
    "Langfelder P, Horvath S. WGCNA: an R package for weighted correlation network analysis. BMC Bioinformatics. 2008;9:559. doi:10.1186/1471-2105-9-559.",
    "Szklarczyk D, et al. The STRING database in 2023. Nucleic Acids Res. 2023;51:D638-D646. doi:10.1093/nar/gkac1000.",
    "Chin CH, Chen SH, Wu HH, et al. CytoHubba: identifying hub objects and sub-networks from complex interactome. BMC Syst Biol. 2014;8 Suppl 4:S11. doi:10.1186/1752-0509-8-S4-S11.",
    "Becht E, Giraldo NA, Lacroix L, et al. Estimating the population abundance of tissue-infiltrating immune and stromal cell populations using gene expression. Genome Biol. 2016;17:218. doi:10.1186/s13059-016-1070-5.",
    "Love MI, Huber W, Anders S. Moderated estimation of fold change and dispersion for RNA-seq data with DESeq2. Genome Biol. 2014;15:550. doi:10.1186/s13059-014-0550-8.",
    "Ritchie ME, Phipson B, Wu D, et al. limma powers differential expression analyses for RNA-sequencing and microarray studies. Nucleic Acids Res. 2015;43:e47. doi:10.1093/nar/gkv007.",
    "Chen EY, Tan CM, Kou Y, et al. Enrichr: interactive and collaborative HTML5 gene list enrichment analysis tool. BMC Bioinformatics. 2013;14:128. doi:10.1186/1471-2105-14-128.",
    "Liu J, Lichtenberg T, Hoadley KA, et al. An integrated TCGA pan-cancer clinical data resource to drive high-quality survival outcome analytics. Cell. 2018;173(2):400-416.e11. doi:10.1016/j.cell.2018.02.052.",
    "Chen L, Zhang C, Xue R, et al. Deep whole-genome analysis of 494 hepatocellular carcinomas. Nature. 2024;627(8004):586-593. doi:10.1038/s41586-024-07054-3.",
    "Ma L, Hernandez MO, Zhao Y, et al. Tumor cell biodiversity drives microenvironmental immune signaling in liver cancer. Cancer Cell. 2019;36(4):418-430.e4. doi:10.1016/j.ccell.2019.08.007.",
    "Seshachalam VP, et al. Multi-region spatial transcriptome analysis reveals cellular networks and pathways associated with hepatocellular carcinoma recurrence after surgical resection. JHEP Rep. 2026;8(5):101790. PMID 41950768.",
    "Li Y, Huan C, Sun H, et al. Spatial transcriptomics and snRNA-seq expose CAF niches orchestrating dual stromal-immune barriers in hepatocellular carcinoma. Adv Sci (Weinh). 2025. doi:10.1002/advs.202514661.",
    "Liu S, Zhou Y, Li G, et al. PLAUR+ neutrophils drive anti-PD-1 therapy resistance in hepatocellular carcinoma. Adv Sci (Weinh). 2025. doi:10.1002/advs.202507167.",
    "Zhu P, Mou L, Lu Y, et al. Integrative single-cell and spatial transcriptomics analysis reveals FLAD1 as a regulator of the immune microenvironment in hepatocellular carcinoma. Front Immunol. 2025. doi:10.3389/fimmu.2025.1680101.",
    "Zhang Z, Sun X, Liu Y, et al. Spatial transcriptome-wide profiling of small cell lung cancer reveals intra-tumoral molecular and subtype heterogeneity. Adv Sci (Weinh). 2024. doi:10.1002/advs.202402716.",
    "Serenari M, Cescon M, Bonatti C, et al. IMAT-HCC model: liver stiffness-enhanced integrated risk stratification for HCC recurrence after resection. JHEP Rep. 2026. doi:10.1016/j.jhepr.2026.101825.",
]
for i, rtext in enumerate(refs, 1):
    p = doc.add_paragraph()
    run = p.add_run(f"{i}. {rtext}")
    run.font.size = Pt(9.5)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.left_indent = Inches(0.28)
    p.paragraph_format.first_line_indent = Inches(-0.28)

doc.save(OUT)
print("SAVED:", OUT)
print("paragraphs:", len(doc.paragraphs), "tables:", len(doc.tables))
