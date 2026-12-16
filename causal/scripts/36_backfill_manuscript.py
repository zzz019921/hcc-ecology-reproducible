# -*- coding: utf-8 -*-
"""
Backfill Stage A real results into the Upgraded manuscript and save a new file.
Adds Methods subsections, a Results subsection with Figure 11, its legend,
Supplementary Table S6, and expanded Limitations. Every number is taken from
the real result tables; nothing is estimated or fabricated.
"""
import os
from docx import Document
from docx.shared import Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

HERE = os.path.dirname(os.path.abspath(__file__))
CAUSAL = os.path.dirname(HERE)
REPO = os.path.dirname(CAUSAL)
MAIN = os.path.dirname(REPO)
SRC = r"C:\Users\26476\Desktop\HCC_SCI_Manuscript_Upgraded.docx"
FIG = os.path.join(CAUSAL, "results", "figure_stageA",
                   "Figure11_stageA_panels.png")
DST = os.path.join(MAIN, "HCC_SCI_Manuscript_StageA_20261216.docx")

doc = Document(SRC)


def find_anchor(prefix):
    for p in doc.paragraphs:
        if p.text.strip().startswith(prefix):
            return p
    raise RuntimeError("anchor not found: " + prefix)


def add_before(anchor, text, style="Normal"):
    p = anchor.insert_paragraph_before(text)
    p.style = doc.styles[style]
    return p


# ---------------- Methods ----------------
m_anchor = find_anchor("Data provenance and software versions")
methods = [
    ("Independent time-to-event validation (GSE14520)", "Heading 2"),
    ("To test whether the two dominant programs carry prognostic information "
     "outside the discovery cohorts without re-selecting features, we froze the "
     "LIPID_EXCLUSION and LCN2_BARRIER definitions and applied them to the "
     "publicly available GSE14520 HCC cohort (Roessler et al., 2010; Affymetrix "
     "GPL3921; predominantly HBV-associated). Probes were mapped to gene "
     "symbols, multi-probe genes were averaged on the log2 scale, and only "
     "tumor samples were retained (n=225; 221 with complete survival). Program "
     "scores were recomputed with the identical rank-based procedure used for "
     "the bulk cohorts; DGAT2 lacked a platform probe, so the lipid core set "
     "was intersected to the six available genes. Univariate Cox models for "
     "recurrence-free survival (RFS) and overall survival (OS) were followed "
     "by multivariable models adjusted for age, sex, and TNM stage. "
     "Proportional-hazards assumptions were checked with scaled Schoenfeld "
     "residuals.", "Normal"),
    ("Reference-based spatial deconvolution (RCTD)", "Heading 2"),
    ("Cell-type composition of the 17 GSE281759 Visium regions was estimated "
     "with spacexr/RCTD (full mode). A reference was built from GSE125449 by "
     "merging the two single-cell sets, removing unclassified cells and cells "
     "with fewer than 100 UMIs, and aligning shared genes, yielding 9,752 cells "
     "across seven annotated types (B cell, CAF, HPC-like, Malignant cell, "
     "T cell, TAM, TEC). Per-spot type weights were merged across regions and "
     "joined to the program scores on region and barcode. We computed Spearman "
     "correlations between each program and the weights of its predicted "
     "constituent cell types, contrasted top- versus bottom-quartile spots, "
     "aggregated correlations at the patient level, and performed "
     "leave-one-patient-out (LOPO) sensitivity runs.", "Normal"),
    ("Independent single-cell replication (GSE149614)", "Heading 2"),
    ("Program cell-type assignment was independently assessed in GSE149614 "
     "(10 patients; 71,915 cells; six annotated types). The raw count matrix "
     "was normalized to log1p counts per 10,000 (logCP10K), and each program "
     "was scored as the mean logCP10K of its member genes. We then tested "
     "whether the lipid program was highest in Hepatocyte cells and whether "
     "the FABP5 and SLC7A11 programs were highest in Myeloid cells, both "
     "globally and per patient.", "Normal"),
    ("Treatment-response spatial cohort (GSE238264)", "Heading 2"),
    ("To relate the programs to immunotherapy response, we analyzed "
     "GSE238264, a seven-patient Visium cohort of neoadjuvant cabozantinib "
     "plus nivolumab (four responders, three non-responders). After confirming "
     "gene coverage, per-spot FABP5_TAM, LCN2_BARRIER, and LIPID_CORE scores "
     "were computed as mean logCP10K. Because the patient is the independent "
     "experimental unit, response groups were compared on patient-mean scores "
     "using an exact two-sided Mann-Whitney test; within-patient standardized "
     "spot distributions were used only for descriptive support.", "Normal"),
]
for text, style in methods:
    add_before(m_anchor, text, style)

# ---------------- Results ----------------
r_anchor = find_anchor("Discussion")
results = [
    ("Independent validation, deconvolution, and treatment-response analyses",
     "Heading 2"),
    ("The frozen programs retained directionally consistent prognostic "
     "information in the independent GSE14520 cohort. In univariate models "
     "(n=221), higher scores predicted adverse RFS for both LIPID_EXCLUSION "
     "(HR 1.36, 95% CI 1.12-1.65, p=0.0020) and LCN2_BARRIER (HR 1.26, "
     "1.06-1.50, p=0.0096), with parallel results for OS (LIPID HR 1.40, "
     "p=0.0062; LCN2 HR 1.34, p=0.0072). After adjustment for age, sex, and "
     "TNM stage (n=173), point estimates remained above one but confidence "
     "intervals included the null for all four models (p ranging 0.072 to "
     "0.66), reflecting reduced power and absorption of the program effect by "
     "TNM stage. The LIPID_EXCLUSION OS model violated the proportional-hazards "
     "assumption (Schoenfeld p=0.008), so its hazard ratio should be read as "
     "an average effect.", "Normal"),
    ("Reference-based deconvolution supported the predicted cellular sources "
     "across 27,193 spots. LCN2_BARRIER tracked strongly with CAF (pooled "
     "Spearman rho=0.66) and TAM (rho=0.57), FABP5_TAM with TAM (rho=0.64), "
     "while LIPID_EXCLUSION correlated positively with Malignant-cell weight "
     "(rho=0.19) and negatively with T-cell weight (rho=-0.17). All five "
     "relationships matched their expected direction in four of four patients, "
     "and every direction was preserved under leave-one-patient-out analysis. "
     "Quartile contrasts were concordant: high-LCN2 spots carried roughly "
     "twice the CAF weight of low-LCN2 spots (0.104 vs 0.055), whereas "
     "high-LIPID spots had about one quarter of the T-cell weight (0.0076 vs "
     "0.0293) with higher Malignant-cell weight (0.798 vs 0.606).", "Normal"),
    ("The independent GSE149614 single-cell cohort reproduced the lineage "
     "assignments. All 26 targeted genes were detected. FABP5_TAM and "
     "SLC7A11_MYELOID were highest in Myeloid cells in 10 of 10 patients, and "
     "the lipid program was highest in Hepatocyte cells in 9 of 10 patients; "
     "the single exception (HCC08, which included a portal-vein tumor "
     "thrombus) showed marginally higher lipid scores in myeloid cells. "
     "Globally, mean lipid scores were 1.16 in Hepatocyte versus 0.79 in "
     "Myeloid cells, and FABP5 scores were 1.71 in Myeloid versus 0.66 in "
     "Hepatocyte cells.", "Normal"),
    ("In the treatment-response cohort, FABP5_TAM was higher in all four "
     "responders than in any of the three non-responders, a complete "
     "separation with patient-mean scores of 0.88 versus 0.58 (exact "
     "Mann-Whitney p=0.057, the attainable lower bound for a 4-versus-3 "
     "design). LCN2_BARRIER was directionally higher in responders but "
     "heterogeneous and non-significant (0.57 vs 0.14, p=0.40), whereas "
     "LIPID_CORE did not separate the groups (p=0.63).", "Normal"),
]
for text, style in results:
    add_before(r_anchor, text, style)

# Figure 11 placed before Discussion, centered
fig_p = r_anchor.insert_paragraph_before()
fig_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
fig_p.add_run().add_picture(FIG, width=Inches(6.5))
cap = add_before(r_anchor, "Figure 11. Stage A computational strengthening "
                 "(independent validation, spatial deconvolution, single-cell "
                 "replication, and treatment response).", "Normal")
cap.alignment = WD_ALIGN_PARAGRAPH.CENTER

# ---------------- Figure legend ----------------
leg_anchor = find_anchor("Tables")
add_before(leg_anchor,
           "Figure 11. Stage A computational strengthening. (a) GSE14520 "
           "independent time-to-event forest for LIPID_EXCLUSION and "
           "LCN2_BARRIER across RFS and OS, showing univariable (blue) and "
           "age/sex/TNM-adjusted (orange) hazard ratios. (b) Pooled Spearman "
           "correlations between programs and RCTD cell-type weights. (c) "
           "GSE149614 program-by-cell-type mean-score heatmap. (d) "
           "Patient-mean FABP5_TAM by response in GSE238264 (exact "
           "Mann-Whitney p=0.057).", "Normal")

# ---------------- Limitations ----------------
lim_anchor = find_anchor("Validation gaps and prespecified next experiments")
add_before(lim_anchor,
           "The independent GSE14520 associations were statistically "
           "significant only in univariate analyses; after adjustment for TNM "
           "stage they did not remain significant, indicating limited "
           "incremental value beyond stage in that smaller cohort. The "
           "deconvolution and single-cell replication cohorts remain small "
           "(four and ten patients, respectively), and the treatment-response "
           "cohort contains only seven patients, for which the exact test "
           "cannot reach p<0.05; these analyses establish reproducibility of "
           "direction and cellular assignment rather than independent causal "
           "or definitively validated clinical effects.", "Normal")

# ---------------- Supplementary Table S6 ----------------
s_anchor = find_anchor("Data availability")
add_before(s_anchor, "Table S6. Stage A computational validation summary "
           "(real outputs).", "Heading 2")

rows = [
    ("Analysis", "Dataset", "Comparison", "Estimate", "95% CI / p", "Direction"),
    ("Independent TTE", "GSE14520", "RFS, LIPID_EXCLUSION", "HR 1.36",
     "1.12-1.65; p=0.0020", "adverse"),
    ("Independent TTE", "GSE14520", "RFS, LCN2_BARRIER", "HR 1.26",
     "1.06-1.50; p=0.0096", "adverse"),
    ("Independent TTE", "GSE14520", "OS, LIPID_EXCLUSION", "HR 1.40",
     "p=0.0062; PH violated", "adverse"),
    ("Independent TTE", "GSE14520", "OS, LCN2_BARRIER", "HR 1.34",
     "p=0.0072", "adverse"),
    ("Adjusted TTE", "GSE14520", "All four models (n=173)", "HR 1.07-1.25",
     "p=0.072-0.66", "NS"),
    ("Spatial deconvolution", "GSE281759 RCTD", "LCN2_BARRIER vs CAF",
     "rho=0.66", "4/4 patients; LOPO stable", "positive"),
    ("Spatial deconvolution", "GSE281759 RCTD", "LCN2_BARRIER vs TAM",
     "rho=0.57", "4/4 patients", "positive"),
    ("Spatial deconvolution", "GSE281759 RCTD", "LIPID_EXCLUSION vs T cell",
     "rho=-0.17", "4/4 patients", "negative"),
    ("scRNA replication", "GSE149614", "FABP5/SLC7A11 highest in Myeloid",
     "10/10 patients", "26/26 genes", "concordant"),
    ("scRNA replication", "GSE149614", "Lipid highest in Hepatocyte",
     "9/10 patients", "HCC08 exception", "concordant"),
    ("Treatment response", "GSE238264", "FABP5_TAM, R (n=4) vs NR (n=3)",
     "0.88 vs 0.58", "exact p=0.057", "complete separation"),
    ("Treatment response", "GSE238264", "LCN2_BARRIER", "0.57 vs 0.14",
     "p=0.40", "NS"),
]
table = doc.add_table(rows=len(rows), cols=6)
table.style = "Table Professional"
for i, row in enumerate(rows):
    for j, val in enumerate(row):
        table.cell(i, j).text = val
s_anchor._p.addprevious(table._tbl)

doc.save(DST)
print("saved new manuscript:", DST)
print("paragraphs:", len(doc.paragraphs), "| tables:", len(doc.tables),
      "| images:", len(doc.inline_shapes))
